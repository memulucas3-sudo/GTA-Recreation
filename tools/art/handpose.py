"""Finger poses for the motion core: resting, open, fist, and for every weapon the fingers closed joint by joint until they touch its model.
Left hand throughout, the right hand is its mirror picture. Writes game/art/people/bones.json (finer bones, poses, axes).     python3 handpose.py"""
import os, sys, json, numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rt
from herohand import Frame, H, nz
from heads import refm, reff
R_ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); F = Frame(refm()); J = F.J; rad = np.radians
RAD = {1: (.0125, .0100, .0088), 2: (.0092, .0082, .0070), 3: (.0092, .0082, .0070), 4: (.0088, .0078, .0068), 5: (.0078, .0066, .0060)}          # bone to skin at the middle of every link
ORDER = [(1, 0), (1, 1), (1, 2)] + [(f, k) for f in (2, 3, 4, 5) for k in range(3)]
def chain(f, r):
    """rotation vectors of the three joints -> joints and tip"""
    R = np.eye(3); P = [J[f][0]]
    for k in range(3): R = R @ Rt.from_rotvec(r[k]).as_matrix(); P.append(P[-1] + R @ (J[f][k + 1] - J[f][k]))
    return np.array(P), R
def flex(f, a, side=0.0, tilt=0.0):
    """side = spread of the straight finger; tilt = a bent finger leans over to its neighbour (round the length of the hand)"""
    r = F.bend[f] * rad(a[0]) + F.back[f] * rad(side)
    if not tilt: return [r, F.bend[f] * rad(a[1]), F.bend[f] * rad(a[2])]
    l = nz(J[f][2] - J[f][1]); return [(Rt.from_rotvec(F.fwd * rad(tilt)) * Rt.from_rotvec(r)).as_rotvec(), (Rt.from_rotvec(F.bend[f] * rad(a[1])) * Rt.from_rotvec(l * rad(tilt))).as_rotvec(), F.bend[f] * rad(a[2])]
def thumb(q):
    """q = opposition round the length of the hand, swing across the palm, roll of the ball, bends of the two joints (degrees)"""
    m = nz(J[1][1] - J[1][0]); R = Rt.from_rotvec(F.fwd * rad(q[0]) * OPP) * Rt.from_rotvec(F.palm * rad(q[1]) * ADD) * Rt.from_rotvec(m * rad(q[2])); return [R.as_rotvec(), F.bend[1] * rad(q[3]), F.bend[1] * rad(q[4])]
_t = lambda ax: (Rt.from_rotvec(ax * 0.3).as_matrix() @ (J[1][1] - J[1][0]) - (J[1][1] - J[1][0]))
OPP = 1.0 if _t(F.fwd) @ F.palm > 0 else -1.0; ADD = 1.0 if _t(F.palm) @ F.side < 0 else -1.0          # positive = in front of the palm / towards the fingers
def links(f, P, n=5, first=0.35): return [(k, P[k] + (P[k + 1] - P[k]) * t) for k in range(3) for t in np.linspace(first if k == 0 else 0.1, 1.0, n)]
def surface(P, I, step=0.0016):
    """points all over a model"""
    T = P[I.reshape(-1, 3)]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; r = np.random.default_rng(1); n = np.maximum(1, np.ceil(a / step ** 2)).astype(int); i = np.repeat(np.arange(len(T)), n); u, v = r.random(len(i)), r.random(len(i)); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; return T[i, 0] + (T[i, 1] - T[i, 0]) * u[:, None] + (T[i, 2] - T[i, 0]) * v[:, None]
def close(f, tree, top=(92, 105, 62), start=(-18, -4, -2), ratio=(1.0, 1.15, 0.55), press=0.0012, side=0.0):
    """bends all joints together; a link that touches stops its own joint and those before it"""
    a = np.array(start, float); free = [True] * 3
    for _ in range(400):
        if not any(free): break
        b = a + np.array([ratio[k] * 0.6 if free[k] else 0 for k in range(3)]); b = np.minimum(b, top); P, _r = chain(f, flex(f, b, side)); hit = -1
        for k, p in links(f, P):
            if tree.query(p)[0] < RAD[f][k] - press: hit = max(hit, k)
        if hit >= 0:
            for k in range(hit + 1): free[k] = False
            continue
        for k in range(3):
            if b[k] >= top[k]: free[k] = False
        a = b
    return a
def wrap_thumb(tree, q0, want=(1.0, 0.6), w=(0.010, 0.010, 0.02, 0.012, 0.012), hold=()):
    """the pad of the thumb and its middle joint lie on the model, without sinking in"""
    q0 = np.array(q0, float)
    def cost(q):
        P, R = chain(1, thumb(q)); L = links(1, P, 4, 0.7); d = np.array([tree.query(p)[0] - RAD[1][k] for k, p in L]); pad = R @ -F.back[1]; tip = P[3] - (P[3] - P[2]) * 0.3
        return np.r_[np.minimum(d + 0.001, 0) * 900, (tree.query(tip)[0] - RAD[1][2]) * 260 * want[0], (tree.query(P[2])[0] - RAD[1][1]) * 120 * want[1], (q - q0) * np.array(w)]
    lo = np.array([-25, -30, -35, -25, -15.0]); hi = np.array([75, 45, 45, 65, 80.0]); return least_squares(cost, np.clip(q0, lo + 1, hi - 1), bounds=(lo, hi), diff_step=0.01).x
def pose(fing, th): r = [Rt.from_rotvec(v) for v in thumb(th)]; return r + [Rt.from_rotvec(v) for f in (2, 3, 4, 5) for v in flex(f, *fing[f])]
def palm_skin():
    """the skin in front of the bones of the palm, from the finished hand of the men"""
    import struct
    b = open(R_ + '/build/people/hands_jude.bin', 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; S = json.loads(b[8:8 + n])['lods'][-1]; s = S[[k for k in S if not k.startswith('shape')][0]]; g = lambda k, t, w: np.frombuffer(b, t, s[k][1] // np.dtype(t).itemsize, 8 + n + s[k][0]).reshape(-1, w)
    P, B, W, I = g('P', '<f4', 3).astype('f8'), g('B', '<i4', 4), g('W', '<f4', 4), g('I', '<i4', 3); w = (W * (B == 10)).sum(1); T = I[(w[I] > 0.45).all(1)]; N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; m = np.abs(N @ F.palm) > 0.5; X = surface(P, T[m].reshape(-1)); q = (X - F.wr) @ F.palm; return X[(q > 0.003) & ((X - F.wr) @ F.fwd > 0.02)]
def make_fist():
    """fingers side by side, their tips pressed into the palm"""
    t = cKDTree(palm_skin()); fs = (2, 3, 4, 5); q0 = np.array([[80, 96, 50, 0.0], [82, 98, 52, 0.0], [84, 98, 52, 0.0], [84, 96, 50, 0.0]])
    def cost(q):
        q = q.reshape(4, 4); C = {f: chain(f, flex(f, q[i, :3], 0.0, q[i, 3]))[0] for i, f in enumerate(fs)}; r = []
        for i, f in enumerate(fs):
            P = C[f]; mid = (P[1] + P[2]) / 2; tip = P[3] - (P[3] - P[2]) * 0.25; r += [(t.query(tip)[0] - RAD[f][2] + 0.0025) * 420, (t.query(P[2])[0] - RAD[f][1] - 0.004) * 120, ((P[2] - P[1]) @ F.palm) * 25, ((P[3] - P[2]) @ F.side) * 60, ((P[2] - P[1]) @ F.side) * 30]
            if i < 3: g = C[fs[i + 1]]; r += [(np.linalg.norm(mid - (g[1] + g[2]) / 2) - (RAD[f][1] + RAD[fs[i + 1]][1]) * 0.97) * 340, ((P[1] - g[1]) @ F.palm) * 40]
        return np.r_[r, ((q - q0) * [.010, .010, .014, .012]).ravel()]
    lo = np.tile([60, 70, 30, -20.0], 4); hi = np.tile([98, 108, 74, 20.0], 4); s = least_squares(cost, q0.ravel(), bounds=(lo, hi), diff_step=0.01); q = s.x.reshape(4, 4)
    for i, f in enumerate(fs): FIST[f] = (tuple(q[i, :3]), 0.0, q[i, 3]); P = chain(f, flex(f, *FIST[f]))[0]; print('fist finger', f, q[i].round(0), 'tip to palm mm', round((t.query(P[3] - (P[3] - P[2]) * 0.25)[0] - RAD[f][2]) * 1000, 1), 'place', ((P - F.wr) @ np.array([F.fwd, F.side, F.palm]).T * 1000).round(0).tolist())
def fist_thumb():
    """across the middle links of index and middle finger"""
    g = {f: chain(f, flex(f, *FIST[f]))[0] for f in (2, 3)}; c2, c3 = (g[2][1] + g[2][2]) / 2, (g[3][1] * 0.6 + g[3][2] * 0.4); up = F.palm; ip, tip = c2 + up * 0.0175 + F.side * 0.004, c3 + up * 0.0165 - F.side * 0.003
    def cost(q):
        P, R = chain(1, thumb(q)); return np.r_[(P[2] - ip) * 180, (P[3] - tip) * 220, (R @ F.back[1] - nz(up + 0.25 * F.side)) * 0.8, q * 0.006]
    s = min((least_squares(cost, q0, bounds=([-20, -40, -60, -20, -15], [95, 70, 60, 70, 85])) for q0 in ([40, 10, 0, 20, 30], [60, 20, 20, 30, 40], [30, 30, -20, 40, 20])), key=lambda s: s.cost); P, R = chain(1, thumb(s.x)); print('fist thumb', s.x.round(0), 'off mm', round(np.linalg.norm(P[2] - ip) * 1000, 1), round(np.linalg.norm(P[3] - tip) * 1000, 1)); return s.x
REST = {2: ((14, 20, 10), -1.0), 3: ((20, 24, 12), 0.0), 4: ((24, 27, 14), 1.0), 5: ((26, 28, 14), 3.0)}; OPEN = {2: ((-6, -4, -2), 2.0), 3: ((-4, -3, -2), 0.0), 4: ((-4, -3, -2), -2.0), 5: ((-5, -4, -2), -5.0)}; FIST = {2: ((78, 92, 48), 0.0), 3: ((80, 92, 48), 0.0), 4: ((82, 92, 46), 0.0), 5: ((84, 90, 44), 0.0)}
CUP = {2: ((38, 52, 24), 0.0), 3: ((44, 56, 28), 0.0), 4: ((48, 58, 30), 0.0), 5: ((50, 58, 30), 2.0)}
WHEEL = {2: ((52, 62, 32), 0.0), 3: ((56, 66, 36), 0.0), 4: ((58, 66, 36), 0.0), 5: ((58, 64, 34), 0.0)}
import re
SEAT = {m[0]: [float(x) for x in m[1].split(',')] for m in re.findall(r'"(\w+)": Vector3\(([^)]*)\)', open(R_ + '/game/combat/arms.gd').read().split('const SEAT')[1].split('\n')[0])}
TRIG = {'pistol': (.022, .024), 'revolver': (.018, .027), 'smg': (.024, .022), 'shotgun': (.028, .018), 'rifle': (.028, .020), 'marksman': (.022, .014), 'launcher': (.028, .024)}          # arms.py: trigger(M, forward, up)
def on_trigger(at, across):
    """the pad of the index finger in front of the trigger; at = place, across = direction from right to left through the guard"""
    def cost(q):
        P, _ = chain(2, flex(2, q[:3], q[3])); m = (P[2] + P[3]) / 2; return np.r_[(m - at) * 260, (nz(P[3] - P[2]) - across) * 0.55, (q - np.array([18, 48, 26, 0])) * np.array([.006, .006, .010, .03])]
    return least_squares(cost, [18, 48, 26, 0], bounds=([-20, 0, 0, -12], [70, 95, 60, 12])).x
def main():
    make_fist(); ft = fist_thumb(); names, Q = ['open', 'rest', 'fist', 'cup', 'wheel'], [pose(OPEN, (-6, -10, 0, -8, -10)), pose(REST, (10, 8, 6, 4, 8)), pose(FIST, ft), pose(CUP, (22, 0, 5, 8, 14)), pose(WHEEL, (32, 6, 5, 18, 26))]; at = {}
    G = json.load(open(R_ + '/build/people/grips.json')); AX = json.load(open(R_ + '/build/people/gripax.json'))
    for n, g in G.items():
        I = np.array(g['i']); gun = n in ('pistol', 'revolver', 'smg', 'shotgun', 'rifle', 'marksman', 'launcher')
        for h in ('r', 'l'):
            if h not in g: continue
            P = np.array(g[h]).reshape(-1, 3) * ([-1, 1, 1] if h == 'r' else [1, 1, 1]) + F.wr; X = surface(P, I); t = cKDTree(X); near = cKDTree(X[(X - F.wr) @ F.fwd < 0.165]); fg = {}
            for f in (2, 3, 4, 5):
                if h == 'r' and gun and f == 2:
                    b = np.array(AX[n]).reshape(3, 3); q = on_trigger(F.wr + np.array(AX['palm']) + b.T @ (np.array(SEAT[n]) * [-1, 1, 1] + [0.0, TRIG[n][1] - 0.014, TRIG[n][0] + 0.0135]), b[0]); fg[f] = (q[:3], float(q[3])); continue
                a = close(f, near if h == 'r' and gun else t)          # the magazine in front of the hand does not count
                fg[f] = (a, 0.0)
            q = wrap_thumb(t, (32, 4, 5, 16, 22) if h == 'r' else (18, -12, 0, 8, 12)); names.append(f'{n}_{h}'); Q.append(pose(fg, q)); print(names[-1], {f: a.round(0).astype(int).tolist() for f, (a, _) in fg.items()}, 'thumb', q.round(0).astype(int).tolist())
    J_ = dict(extra=[], hands=names, q=[]); D = {'m': refm(), 'f': reff()}; idx = {b[0]: i for i, b in enumerate(H.BONES + H.XB)}
    for b, p, jn in H.XB:
        m, f = (np.asarray(H.joint(D[s], jn), float) for s in 'mf'); m = m + [(-0.024 if b.endswith('_l') else 0.024), -0.008, 0]; J_['extra'].append([b, idx[p], *m.round(5).tolist(), *f.round(5).tolist()])
    for p in Q:
        for r in p: q = r.as_quat(); q = q if q[3] >= 0 else -q; J_['q'] += q.round(5).tolist()
    json.dump(J_, open(R_ + '/game/art/people/bones.json', 'w')); print(len(names), 'poses', len(J_['q']) // 4, 'turns', len(J_['extra']), 'bones')
if __name__ == '__main__': main()
