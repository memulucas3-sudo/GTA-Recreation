"""Where every top hides the skin of neck and chest: the composer leaves the skin out there. -> build/people/under.json: 24 directions round the neck (atan2(x, z), from the back), each with 24 heights of 15 mm from 0.18 m below the neck joint upwards as bits"""
import glob, json
from sewing import *
import herohead as HH
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from skins import OUT_, read_
def main():
    U = {}; pts = {}
    for x in (0, 1):
        V = body(x); B = HH.Body(V, WT); f = BG['body']; c = HH.parts(V)[3]; F = np.array([q for i in c for q in ((f[i][0][0], f[i][0][1], f[i][0][2]), (f[i][0][0], f[i][0][2], f[i][0][3]))]); t = np.unique(F); X = V[F]; r = np.random.default_rng(2); a = r.random((len(F), 40, 2)); a = np.where(a.sum(-1, keepdims=True) > 1, 1 - a, a); P = X[:, None, 0] + a[..., :1] * (X[:, 1] - X[:, 0])[:, None] + a[..., 1:] * (X[:, 2] - X[:, 0])[:, None]; N = np.repeat(nz(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]))[:, None], 40, 1); P, N = P.reshape(-1, 3), N.reshape(-1, 3); o = V[:, :][t].mean(0); N *= np.sign(((P - [0, 0, V[t][:, 2].mean()]) * N * [1, 0, 1]).sum(-1, keepdims=True) + 1e-9); pts[x] = (P, N, joints(x)['neck'])
    g = np.random.default_rng(4).standard_normal((160, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True)
    for p in sorted(glob.glob(OUT_ + '*.bin')):
        n = os.path.basename(p)[:-4]
        if n == 'anims': continue
        m, L = read_(n)
        if m.get('kind') != 'top' or m.get('crew'): continue
        P, N, nk = pts[int(m['sex'] > 0.5)]; d = L[0]['body']; sc = rs.EmbreeScene(); TriangleMesh(sc, d['P'][d['I']].astype('f4')); TriangleMesh(sc, body(int(m['sex'] > 0.5))[H.tris(BG['body'])[0]].astype('f4')); D = nz(g[None] + N[:, None] * 1.01); O = np.repeat(P[:, None] + N[:, None] * 0.001, len(g), 1); h = np.asarray(sc.run(O.reshape(-1, 3).astype('f4'), D.reshape(-1, 3).astype('f4'))).reshape(len(P), -1); free = (h < 0).mean(1); see = free > 0.03; a = np.clip(((np.arctan2(P[:, 0], P[:, 2] - nk[2]) + np.pi) / (2 * np.pi) * 24).astype(int), 0, 23); y = np.clip(((P[:, 1] - nk[1] + 0.18) / 0.015).astype(int), 0, 23); bad = np.zeros((24, 24), bool); bad[a[see], y[see]] = True; wide = bad.copy()
        for q in (-1, 1): wide |= np.roll(bad, q, 0)
        w2 = wide.copy(); w2[:, 1:] |= wide[:, :-1]; w2[:, :-1] |= wide[:, 1:]; has = np.zeros((24, 24), bool); has[a, y] = True; hide = has & ~w2
        for k in range(24):          # further down than the skin of this body reaches: hidden as well when the lowest bit of it is hidden
            b = np.flatnonzero(has[k])
            if len(b) and hide[k, b[0]]: hide[k, :b[0]] = True
        U[n] = [int(sum(1 << b for b in range(24) if hide[k, b])) for k in range(24)]; print(f'{n} {1 - w2[a, y].mean():.2f}', end=' | ')
    json.dump(U, open(OUT_ + 'under.json', 'w'))
if __name__ == '__main__': main()
