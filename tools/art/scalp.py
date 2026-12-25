"""How far every point of a head lies inside the hairline, in millimetres, written into the head parts (meta.scalp, one list per detail level).
The game sinks and darkens the scalp there when hair is worn, so that no skin ever pokes through: python3 scalp.py [heads]"""
import sys, json, struct, numpy as np
from heads import *
import people
def field(name, P):
    d = dict(people.HEADS[name]); k = {a: b for a, b in d.items() if a not in ('sex', 'age', 'race', 'det', 'muscle', 'weight')}; V = face(name, d['sex'], d['age'], d['race'], d['det'], d.get('muscle', 0.5), d.get('weight', 0.5)); T = cache('topo', topo); ears = V[T['v'][T['ear']]]; out = []
    from scipy.spatial import cKDTree; te = cKDTree(ears); el = H.joint(V, 'joint-l-eye')
    for p in P: h = np.asarray(hairline(V, p, p * 0, k), float); h = np.where(te.query(p)[0] < 0.004, -0.05, h); h = np.where((p[:, 2] > el[2] - 0.004) & (p[:, 1] < el[1] + 0.02), -0.05, h); out.append(np.clip(np.round(h * 1000), -9, 40).astype(int).tolist())
    return out
def patch(name):
    f = ROOT + f'/build/people/head_{name}.bin'; b = open(f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); base = 8 + n; P = []
    for l in h['lods']: o, c = l['body']['P']; P.append(np.frombuffer(b, '<f4', c // 4, base + o).reshape(-1, 3).astype(float))
    h['meta']['scalp'] = field(name, P); j = json.dumps(h).encode(); j += b' ' * (-len(j) % 4); open(f, 'wb').write(b[:4] + struct.pack('<I', len(j)) + j + b[base:]); s = np.array(h['meta']['scalp'][0]); print(name, 'points', len(s), 'under hair', int((s > 4).sum()), flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or people.HEADS: patch(n)
