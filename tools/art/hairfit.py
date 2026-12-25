"""Every haircut is grown on one standard head. Here it is laid onto each head of the game: the skin of both heads is made of the same points,
so the hair moves with the skin below it and keeps its height above it.  python3 hairfit.py [heads] -> build/people/fit/<head>.bin"""
from groom import *
import people, struct, json, glob
OUT = ROOT + '/build/people/fit/'
LIFT = (0.0, 0.0013, 0.0032)                                     # coarser detail levels cut corners, so they lie a little higher
def lods(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
    return h['meta'], [np.frombuffer(b, '<f4', l['hair']['P'][1] // 4, o + l['hair']['P'][0]).reshape(-1, 3).astype(float) for l in h['lods']]
def skin(name):
    d = dict(people.HEADS[name]); return d['sex'], face(name, d['sex'], d['age'], d['race'], d['det'], d.get('muscle', 0.5), d.get('weight', 0.5))
def main(names):
    os.makedirs(OUT, exist_ok=True); S = [Head(0), Head(1)]; cuts = {0: {}, 1: {}}
    for p in sorted(glob.glob(ROOT + '/build/people/hair_*.bin')): m, L = lods(p); cuts[int(m['sex'] > 0.5)][os.path.basename(p)[:-4]] = L
    for name in names or people.HEADS:
        sex, V = skin(name); s = S[int(sex > 0.5)]; c, b = s.cb; A = V[s.F][c]; Q = (A * b).sum(1); NB = H.vnormals(V, H.tris(BG['body'])[0]); N = nz((NB[s.F[c]] * b).sum(1)); T = cKDTree(Q); D = Q - s.Q; few = np.random.default_rng(1).choice(len(Q), 9000, replace=False); Tf = cKDTree(s.Q[few]); hd = {}; blob = b''; worst = 9.0
        for h, L in cuts[int(sex > 0.5)].items():
            R = []
            for l, P in enumerate(L):
                _, _, h0 = s.near(P); d, i = Tf.query(P, 28, workers=2); w = np.exp(-((d - d[:, :1]) / (0.006 + 0.30 * d[:, :1])) ** 2) + 1e-9; X = P + (D[few][i] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
                for _ in range(2):
                    _, j = T.query(X, workers=2); n = N[j]; h1 = ((X - Q[j]) * n).sum(1); want = h0 + LIFT[l] * sm(0.0006, 0.002, h0); k = 1 - sm(0.008, 0.022, h0); X = X + n * np.maximum((want - h1) * k, np.minimum(want, 0.0021 + LIFT[l]) - h1)[:, None]
                worst = min(worst, float((((X - Q[j]) * n).sum(1) - np.minimum(h0, 0.002)).min())); R.append([len(blob), X.size * 4]); blob += X.astype('<f4').tobytes()
            hd[h] = R
        j = json.dumps(hd).encode(); j += b' ' * (-len(j) % 4); open(OUT + 'head_' + name + '.bin', 'wb').write(b'SLF1' + struct.pack('<I', len(j)) + j + blob); print(name, len(hd), 'cuts', len(blob) >> 10, 'KB, lowest point against the wish', round(worst * 1000, 2), 'mm, moved', (np.abs(D).max(0) * 1000).round(1), flush=True)
if __name__ == '__main__': main(sys.argv[1:])
