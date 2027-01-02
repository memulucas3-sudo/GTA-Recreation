"""Motion toolkit: reads CMU motion capture (BVH), moves it onto our skeleton, makes loops, poses limbs by hand (IK) and writes clips.
The motion data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."""
import json, os, re, numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp
from scipy.ndimage import gaussian_filter1d as gf
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); SK = json.load(open(ROOT + '/build/people/skeleton.json')); NAMES = SK['names']; PAR = SK['parents']; J = np.array(SK['m']); JF = np.array(SK['f']); BI = {n: i for i, n in enumerate(NAMES)}; NB = len(NAMES); FPS = 30
nz = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
X, Y, Z_ = np.eye(3); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def frame(d, s):
    """Rotation whose first column is d and whose second column lies towards s."""
    d = nz(d); s = np.broadcast_to(np.asarray(s, float), d.shape); s = nz(s - (s * d).sum(-1, keepdims=True) * d); return np.stack([d, s, np.cross(d, s)], -1)
rx = lambda a: Rot.from_euler('x', a, degrees=True).as_matrix(); ry = lambda a: Rot.from_euler('y', a, degrees=True).as_matrix(); rz = lambda a: Rot.from_euler('z', a, degrees=True).as_matrix()
about = lambda ax, a: Rot.from_rotvec(np.outer(np.atleast_1d(np.radians(a)), nz(ax))).as_matrix().squeeze()
# ------------------------------------------------------------------ rest frames of our own skeleton: direction + a second axis
MIR = np.diag([-1.0, 1, 1]); REST = {}
def _rest():
    j = lambda n: J[BI[n]]
    for s in 'lr':
        u, f = j(f'farm_{s}') - j(f'uarm_{s}'), j(f'hand_{s}') - j(f'farm_{s}'); h = np.cross(u, f) * (1 if s == 'l' else -1); REST[f'uarm_{s}'] = frame(u, h); REST[f'farm_{s}'] = frame(f, h); d = j(f'grip1_{s}') - j(f'hand_{s}'); l = j(f'index1_{s}') - j(f'grip1_{s}'); REST[f'hand_{s}'] = frame(d, l)
        for b, c in ((f'thigh_{s}', f'calf_{s}'), (f'calf_{s}', f'foot_{s}')): REST[b] = frame(j(c) - j(b), X)
        t = (j(f'toe_{s}') - j(f'foot_{s}')) * [1, 0, 1]; REST[f'foot_{s}'] = frame(t, Y); REST[f'toe_{s}'] = REST[f'foot_{s}']
_rest(); PALM = {s: nz(np.cross(REST[f'hand_{s}'][:, 0], REST[f'hand_{s}'][:, 1])) * (1 if s == 'l' else -1) for s in 'lr'}
def curl(s, deg): d = REST[f'hand_{s}'][:, 0]; return about(np.cross(d, PALM[s]), deg)
# ------------------------------------------------------------------ BVH
class BVH:
    def __init__(b, path):
        t = open(path).read().split('MOTION'); b.n, b.p, b.o, b.c = [], [], [], []; st = []; cur = -1
        for l in t[0].split('\n'):
            w = l.split()
            if not w: continue
            if w[0] in ('ROOT', 'JOINT'): b.n.append(w[1]); b.p.append(st[-1] if st else -1); b.o.append([0, 0, 0]); b.c.append([]); cur = len(b.n) - 1
            elif w[0] == 'End': cur = -2
            elif w[0] == '{': st.append(cur if cur != -2 else -2)
            elif w[0] == '}': st.pop()
            elif w[0] == 'OFFSET' and st[-1] >= 0: b.o[st[-1]] = list(map(float, w[1:4]))
            elif w[0] == 'CHANNELS': b.c[st[-1]] = w[2:]
        m = t[1].split('\n', 3); b.m = np.array([list(map(float, l.split())) for l in m[3].split('\n') if l.strip()]); b.o = np.array(b.o); b.i = {n: i for i, n in enumerate(b.n)}
    def fk(b, M):
        T = len(M); R = np.zeros((T, len(b.n), 3, 3)); P = np.zeros((T, len(b.n), 3)); k = 0
        for i, c in enumerate(b.c):
            v = M[:, k:k + len(c)]; k += len(c); r = [q for q in range(len(c)) if 'rot' in c[q]]; seq = ''.join(c[q][0] for q in r); L = Rot.from_euler(seq, v[:, r], degrees=True).as_matrix(); pos = np.array([v[:, q] for q in range(len(c)) if 'pos' in c[q]]).T
            if b.p[i] < 0: R[:, i] = L; P[:, i] = pos if len(pos) else 0
            else: R[:, i] = R[:, b.p[i]] @ L; P[:, i] = P[:, b.p[i]] + np.einsum('tij,j->ti', R[:, b.p[i]], b.o[i])
        return R, P
SRC = {'pelvis': 'Hips', 'spine1': 'LowerBack', 'spine2': 'Spine', 'spine3': 'Spine1', 'neck': 'Neck', 'head': 'Head'}
for s, S in (('l', 'Left'), ('r', 'Right')): SRC.update({f'clav_{s}': S + 'Shoulder', f'uarm_{s}': S + 'Arm', f'farm_{s}': S + 'ForeArm', f'hand_{s}': S + 'Hand', f'thigh_{s}': S + 'UpLeg', f'calf_{s}': S + 'Leg', f'foot_{s}': S + 'Foot', f'toe_{s}': S + 'ToeBase'})
_cache = {}
def load(n):
    if n not in _cache: s, _ = n.split('_'); _cache[n] = BVH(f'/opt/src/cmu/data/{int(s):03d}/{n}.bvh')
    return _cache[n]
class Clip:
    """G: world rotation of every bone (T, NB, 3, 3); P: pelvis position (T, 3) for the male skeleton."""
    def __init__(c, G, P): c.G, c.P = G, P; c.speed = 0.0; c.dir = 0.0; c.loop = False; c.meta = {}
    T = property(lambda c: len(c.G))
    def copy(c): d = Clip(c.G.copy(), c.P.copy()); d.speed, d.dir, d.loop, d.meta = c.speed, c.dir, c.loop, dict(c.meta); return d
    def local(c): return np.stack([c.G[:, i] if PAR[i] < 0 else np.swapaxes(c.G[:, PAR[i]], 1, 2) @ c.G[:, i] for i in range(NB)], 1)
    @staticmethod
    def of(L, P):
        G = np.empty_like(L)
        for i in range(NB): G[:, i] = L[:, i] if PAR[i] < 0 else G[:, PAR[i]] @ L[:, i]
        return Clip(G, P)
    def joints(c, J_=J):
        Q = np.zeros((c.T, NB, 3)); Q[:, 0] = c.P
        for i in range(1, NB): Q[:, i] = Q[:, PAR[i]] + np.einsum('tij,j->ti', c.G[:, PAR[i]], J_[i] - J_[PAR[i]])
        return Q
    def soles(c):
        """Lowest height of heels and balls of the feet, per frame and foot."""
        Q = c.joints(); r = []
        for s in 'lr': f, t = BI['foot_' + s], BI['toe_' + s]; a = J[f]; heel = np.array([a[0], 0, a[2] - 0.045]) - a; ball = np.array([J[t][0], 0, J[t][2]]) - J[t]; tip = ball + REST['foot_' + s][:, 0] * 0.07; r.append(np.minimum((Q[:, f] + np.einsum('tij,j->ti', c.G[:, f], heel))[:, 1], np.minimum((Q[:, t] + np.einsum('tij,j->ti', c.G[:, t], ball))[:, 1], (Q[:, t] + np.einsum('tij,j->ti', c.G[:, t], tip))[:, 1])))
        return np.array(r).T
    def ground(c, q=5, each=False):
        h = c.soles().min(1); c.P[:, 1] -= gf(h, 3) if each else np.percentile(h, q); return c
    def plant(c):
        """Speed measured from the foot on the ground, so that feet do not slide."""
        if c.speed < 0.15: return c
        Q = c.joints(); h = c.soles(); v = []
        for k, s in enumerate('lr'): f = Q[:, BI['toe_' + s]] * 0.6 + Q[:, BI['foot_' + s]] * 0.4; w = np.gradient(f, axis=0)[:, [0, 2]] * FPS; v += list(w[(h[:, k] < h[:, k].min() + 0.03)])
        if len(v) > 3: m = np.median(np.array(v), 0); c.speed = float(np.linalg.norm(m))
        return c
    def cut(c, a, b): d = c.copy(); d.G, d.P = d.G[a:b], d.P[a:b]; return d
    def turn(c, deg, about_=None): R = ry(deg); o = np.zeros(3) if about_ is None else about_; c.G = R @ c.G; c.P = (c.P - o) @ R.T + o; return c
    def yaw(c): f = c.G[:, 0, :, 2]; return np.degrees(np.unwrap(np.arctan2(f[:, 0], f[:, 2])))
    def center(c, k=0): c.P = c.P - [c.P[k, 0], 0, c.P[k, 2]]; return c
    def smooth(c, s):
        q = Rot.from_matrix(c.G.reshape(-1, 3, 3)).as_quat().reshape(c.T, NB, 4); q = align(q); q = gf(q, s, axis=0, mode='nearest'); c.G = Rot.from_quat(nz(q).reshape(-1, 4)).as_matrix().reshape(c.T, NB, 3, 3); c.P = gf(c.P, s, axis=0, mode='nearest'); return c
    def resample(c, n):
        """n frames over the same motion."""
        t = np.linspace(0, c.T - 1, n); G = np.empty((n, NB, 3, 3))
        for b in range(NB): G[:, b] = Slerp(np.arange(c.T), Rot.from_matrix(c.G[:, b]))(t).as_matrix()
        d = c.copy(); d.P = np.stack([np.interp(t, np.arange(c.T), c.P[:, k]) for k in range(3)], 1); d.G = G; d.speed = c.speed * (c.T - 1) / max(n - 1, 1); return d
    def set(c, bone, G): c.G[:, BI[bone]] = G; return c
def align(q):
    q = q.copy(); d = np.sum(q[1:] * q[:-1], -1); f = np.cumprod(np.where(d < 0, -1.0, 1.0), 0); q[1:] *= f[..., None]; return q
def blend(A, B, w):
    """Rotation matrices A -> B by weight w (broadcast over the leading axes)."""
    a, b = Rot.from_matrix(A.reshape(-1, 3, 3)), Rot.from_matrix(B.reshape(-1, 3, 3)); w = np.broadcast_to(w, A.shape[:-2]).reshape(-1); return (a * Rot.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix().reshape(A.shape)
RELAX = dict(index1=18, index2=26, grip1=26, grip2=34, thumb=6); FIST = dict(index1=62, index2=70, grip1=70, grip2=74, thumb=34); GRIP = dict(index1=22, index2=30, grip1=60, grip2=66, thumb=22); OPEN = dict(index1=4, index2=6, grip1=6, grip2=8, thumb=0)
def fingers(c, side, K, w=None):
    for b, a in K.items(): i = BI[f'{b}_{side}']; c.G[:, i] = c.G[:, PAR[i]] @ curl(side, a * (0.55 if b == 'thumb' else 1.0))
    return c
def steady(c, bones=('neck', 'head', 'toe_l', 'toe_r', 'hand_l', 'hand_r'), lim=26.0):
    """A joint that turns faster than anybody can (degrees in a 60th of a second) has lost its markers: the frames around are filled from both sides"""
    from scipy.ndimage import binary_dilation
    from scipy.spatial.transform import Slerp
    k = 60.0 / FPS; L = c.local(); hit = False; kids = {}
    for n in bones:
        i = BI[n]; w = np.degrees(Rot.from_matrix(np.swapaxes(L[:-1, i], 1, 2) @ L[1:, i]).magnitude()); q = np.r_[False, w > lim * k]; bad = q | np.r_[q[1:], False]
        if not bad.any(): continue
        bad = binary_dilation(bad, iterations=max(int(round(4 / k)), 1)); g = np.flatnonzero(~bad)
        if len(g) < 2: continue
        L[:, i] = np.where(bad[:, None, None], Slerp(g, Rot.from_matrix(L[g, i]))(np.clip(np.arange(len(L)), g[0], g[-1])).as_matrix(), L[:, i]); hit = True
    if hit: c.G = Clip.of(L, c.P).G
    return c
def sound_feet(c):
    """Some takes have mixed-up markers at the feet: a foot lies upside down for a whole take or turns over for a few frames in every swing.
    Rolled feet are rolled back, frames that no ankle could do are filled from both sides"""
    from scipy.ndimage import binary_dilation
    from scipy.spatial.transform import Slerp
    sw = lambda M: np.swapaxes(M, 1, 2); roll = rz(180.0); k = 60.0 / FPS
    for s in 'lr':
        ca, fo, to = (BI[n + '_' + s] for n in ('calf', 'foot', 'toe')); L = sw(c.G[:, ca]) @ c.G[:, fo]; T = sw(c.G[:, fo]) @ c.G[:, to]; far = lambda R: np.linalg.norm(Rot.from_matrix(R).as_rotvec(degrees=True) * [0.7, 1.0, 1.0], axis=1)
        A = L @ roll; turn = far(A) < far(L); L = np.where(turn[:, None, None], A, L)
        for _ in range(2):
            r = Rot.from_matrix(L).as_rotvec(degrees=True); m = np.median(r, 0); bad = (r[:, 0] < -58) | (r[:, 0] > 56) | (np.abs(r[:, 1] - m[1] * 0.5) > 44) | (np.abs(r[:, 2] - m[2] * 0.5) > 38); w = np.degrees(Rot.from_matrix(sw(L[:-1]) @ L[1:]).magnitude()); q = w > 24 * k; bad[:-1] |= q; bad[1:] |= q
            if not bad.any(): break
            bad = binary_dilation(bad, iterations=max(int(round(2 / k)), 1)); g = np.flatnonzero(~bad)
            if len(g) < 2: L[:] = Rot.from_rotvec(np.array([8.0, 0, 8.0 if s == 'l' else -8.0]), degrees=True).as_matrix(); break
            L = np.where(bad[:, None, None], Slerp(g, Rot.from_matrix(L[g]))(np.clip(np.arange(len(L)), g[0], g[-1])).as_matrix(), L)
        c.meta['feet_' + s] = float(bad.mean()); c.G[:, fo] = c.G[:, ca] @ L; c.G[:, to] = c.G[:, fo] @ T
    return c
def retarget(name, a=0.0, b=None, hands=0.6, sway=None, raw=False):
    """Seconds a..b of a capture as a Clip at 30 frames per second, standing on the ground, starting at the origin and facing +z."""
    v = load(name); M = v.m; R0, P0 = v.fk(M[:1]); hz = 60 if name[:3] in ('141', '142', '143') else 120; step = hz // FPS; f0 = max(1, int(a * hz)); f1 = len(M) if b is None else min(len(M), int(b * hz)); R, P = v.fk(M[f0:f1:step]); D = R @ np.swapaxes(R0, 2, 3); G = np.zeros((len(R), NB, 3, 3)); G[:] = np.eye(3)
    for i, n in enumerate(NAMES):
        if n not in SRC: G[:, i] = G[:, PAR[i]]; continue
        s = v.i[SRC[n]]; d = D[:, s]; k = n[:-2]
        if k in ('uarm', 'farm', 'hand', 'thigh', 'calf', 'foot', 'toe'):
            S = 'Left' if n[-1] == 'l' else 'Right'; ch = {'uarm': 'ForeArm', 'farm': 'Hand', 'hand': 'HandIndex1', 'thigh': 'Leg', 'calf': 'Foot', 'foot': 'ToeBase', 'toe': 'ToeBase'}[k]; c = v.i[S + ch]; q = P0[0, c] - P0[0, s]; q = q if np.linalg.norm(q) > 1e-3 else P0[0, s] - P0[0, v.p[s]]; sx = 1 if n[-1] == 'l' else -1
            if k in ('uarm', 'farm'): sec = np.array([0, -0.86, 0.5])
            elif k == 'hand': sec = Z_
            elif k in ('thigh', 'calf'): sec = X
            else: q, sec = q * [1, 0, 1], Y
            Qb = frame(q, sec) @ REST[n].T; d = d @ Qb
        G[:, i] = d
    c = Clip(G, np.zeros((len(R), 3))); hl = [np.linalg.norm(v.o[v.i[q]]) for q in ('LeftLeg', 'LeftFoot')]; mine = np.linalg.norm(J[BI['calf_l']] - J[BI['thigh_l']]) + np.linalg.norm(J[BI['foot_l']] - J[BI['calf_l']]); k = mine / sum(hl); hip = 0.5 * (P[:, v.i['LeftUpLeg']] + P[:, v.i['RightUpLeg']]) * k; c.P = hip - np.einsum('tij,j->ti', c.G[:, 0], 0.5 * (J[BI['thigh_l']] + J[BI['thigh_r']]) - J[0])
    for s in 'lr':
        i = BI['hand_' + s]; p = PAR[i]; c.G[:, i] = blend(c.G[:, p], c.G[:, i], hands); fingers(c, s, RELAX)
    sound_feet(c); steady(c); c.smooth(0.8)
    if raw: return c.ground()                     # stays where the take had it: for scenes with two performers
    c.turn(-c.yaw()[:3].mean()); c.center(); c.ground(); return c
def loop(c, lo, hi, t0=None, t1=None, face=None, straight=True, fade=8, tw=1.0, vmin=0.0):
    """Best cycle between lo and hi seconds long inside t0..t1; ends meet exactly, travels along +z (or keeps facing `face`), returned in place with its speed."""
    a0 = int((t0 or 0) * FPS); a1 = int((t1 or c.T / FPS) * FPS); L = c.local(); q = Rot.from_matrix(L[:, [BI[n] for n in ('pelvis', 'spine2', 'uarm_l', 'uarm_r', 'farm_l', 'farm_r', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r')]].reshape(-1, 3, 3)).as_rotvec().reshape(c.T, -1); yaw = c.yaw(); G0 = np.stack([ry(-y) for y in yaw]) @ c.G[:, 0]; q[:, :3] = Rot.from_matrix(G0).as_rotvec(); f = np.hstack([q, np.gradient(q, axis=0) * 6, (c.P[:, 1:2] - c.P[:, 1].mean()) * 8]); best = (1e9, 0, 0)
    for n in range(int(lo * FPS), int(hi * FPS) + 1):
        for s in range(a0, min(a1, c.T) - n - 1):
            if vmin and np.linalg.norm((c.P[s + n] - c.P[s])[[0, 2]]) / (n / FPS) < vmin: continue
            d = ((f[s] - f[s + n]) ** 2).sum() + 0.002 * abs(yaw[s + n] - yaw[s]) ** 1.5 * tw
            if d < best[0]: best = (d, s, n)
    d, s, n = best; g = c.cut(s, s + n + 1); g.turn(-g.yaw()[:n].mean() if face is None else 0); dr = (g.P[-1] - g.P[0]) * [1, 0, 1]
    if straight and np.linalg.norm(dr) > 0.3:
        ang = np.degrees(np.arctan2(dr[0], dr[2])); want = {None: 0, 'back': 180, 'left': 90, 'right': -90}[face]
        if face is None: g.turn(-ang)
        else: g.turn(want - ang)
        dr = (g.P[-1] - g.P[0]) * [1, 0, 1]
    g.speed = float(np.linalg.norm(dr) / (n / FPS)); g.dir = float(np.degrees(np.arctan2(dr[0], dr[2]))) if g.speed > 0.05 else 0.0; t = np.arange(n + 1)[:, None] / n; g.P = g.P - g.P[0] * [1, 0, 1] - dr * t; mis = g.P[-1] - g.P[0]; g.P = g.P - mis * sm(0, 1, t); g.P -= g.P[:-1].mean(0) * [1, 0, 1]
    L = g.local(); err = Rot.from_matrix((np.swapaxes(L[-1], 1, 2) @ L[0]).reshape(-1, 3, 3)).as_rotvec(); w = sm(0, 1, np.arange(n + 1) / n)                                    # spread the small mismatch over the cycle
    for i in range(n + 1): L[i] = L[i] @ Rot.from_rotvec(err * w[i]).as_matrix()
    k = Clip.of(L, g.P); k.speed, k.dir, k.loop = g.speed, g.dir, True; k.ground(8); k.plant(); k.meta['fit'] = round(float(d), 3); return k
def splice(low, up, bones=('spine1',), w=1.0, spine=0.5):
    """Lower body of `low` with the arms, head and part of the spine of `up` (repeated or stretched to fit)."""
    n = low.T; u = up if up.T == n else (up.resample(n) if not up.loop else Clip(up.G[np.arange(n) % (up.T - 1)], up.P[np.arange(n) % (up.T - 1)])); A, B = low.local(), u.local(); W = np.zeros(NB)
    for i, nm in enumerate(NAMES):
        if nm.startswith(('clav', 'uarm', 'farm', 'hand', 'thumb', 'index', 'grip')): W[i] = w
        elif nm in ('spine1', 'spine2', 'spine3', 'neck', 'head'): W[i] = spine * w
    L = blend(A, B, W[None, :]); c = Clip.of(L, low.P.copy()); c.speed, c.dir, c.loop = low.speed, low.dir, low.loop; return c
def mirror(c):
    S = [BI[n[:-1] + {'l': 'r', 'r': 'l'}[n[-1]]] if n[-2:] in ('_l', '_r') else i for i, n in enumerate(NAMES)]; d = c.copy(); d.G = MIR @ c.G[:, S] @ MIR; d.P = c.P * [-1, 1, 1]; d.dir = -c.dir; return d
# ------------------------------------------------------------------ posing by hand
class Pose:
    """One hand-made pose. Rotations are world rotations relative to standing straight."""
    def __init__(p, base=None): p.G = np.tile(np.eye(3), (NB, 1, 1)) if base is None else base.G.copy(); p.P = J[0].copy() if base is None else base.P.copy()
    @staticmethod
    def at(c, i): q = Pose(); q.G = c.G[i].copy(); q.P = c.P[i].copy(); return q
    def Q(p): return Clip(p.G[None], p.P[None]).joints()[0]
    def body(p, pelvis=None, chest=None, head=None, twist=0.0):
        """pelvis, chest, head: rotation matrices in world space; the spine bends evenly between pelvis and chest."""
        old = p.G.copy(); a = p.G[0] if pelvis is None else pelvis; c = p.G[BI['spine3']] if chest is None else chest; p.G[0] = a
        for n, w in (('spine1', 0.33), ('spine2', 0.66), ('spine3', 1.0)): p.G[BI[n]] = blend(a[None], c[None], w)[0]
        h = c if head is None else head; p.G[BI['neck']] = blend(c[None], h[None], 0.5)[0]; p.G[BI['head']] = h; p.G[BI['jaw']] = h
        for i, n in enumerate(NAMES):
            if n[-2:] in ('_l', '_r'): t = 0 if n[:-2] in ('thigh', 'calf', 'foot', 'toe') else BI['spine3']; p.G[i] = p.G[t] @ old[t].T @ old[i]
        return p
    def clav(p, s, up=0.0, fwd=0.0): sx = 1 if s == 'l' else -1; i = BI['clav_' + s]; n = p.G[BI['spine3']] @ rz(up * sx) @ ry(-fwd * sx); d = n @ p.G[i].T; [p.G.__setitem__(BI[k + '_' + s], d @ p.G[BI[k + '_' + s]]) for k in ('uarm', 'farm', 'hand', 'thumb', 'index1', 'index2', 'grip1', 'grip2')]; p.G[i] = n; return p
    def limb(p, a, b, c, target, pole, flip):
        Q = p.Q(); S = Q[BI[a]]; l1 = np.linalg.norm(J[BI[b]] - J[BI[a]]); l2 = np.linalg.norm(J[BI[c]] - J[BI[b]]); t = np.asarray(target, float) - S; D = np.clip(np.linalg.norm(t), 0.05, (l1 + l2) * 0.9985); u = nz(t); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = np.sqrt(max(l1 * l1 - x * x, 0)); o = nz(np.asarray(pole, float) - u * (np.asarray(pole, float) @ u)); E = S + u * x + o * h; W = S + u * D; hinge = np.cross(E - S, W - E) * flip; hinge = hinge if np.linalg.norm(hinge) > 1e-6 else np.cross(o, u) * flip; p.G[BI[a]] = frame(E - S, hinge) @ REST[a].T; p.G[BI[b]] = frame(W - E, hinge) @ REST[b].T; return p
    def arm(p, s, target, pole=(0, -1, -0.3), d=None, l=None, K=None, twist=True):
        """Hand joint to `target`; elbow towards pole; fingers point along d, the index side of the palm along l."""
        pole = np.array(pole, float) * [1 if s == 'l' else -1, 1, 1]; p.limb(f'uarm_{s}', f'farm_{s}', f'hand_{s}', target, pole, 1 if s == 'l' else -1); h = BI['hand_' + s]; p.G[h] = p.G[PAR[h]] if d is None else frame(np.array(d, float), np.array(l, float)) @ REST['hand_' + s].T; c = Clip(p.G[None], p.P[None]); fingers(c, s, K or RELAX); p.G = c.G[0]; return p
    def leg(p, s, target, pole=(0, 0, 1), pitch=0.0, yaw=0.0, toe=0.0):
        """Ankle joint to `target`; foot pitched (toes up +) and turned out."""
        sx = 1 if s == 'l' else -1; p.limb(f'thigh_{s}', f'calf_{s}', f'foot_{s}', target, np.array(pole, float) * [sx, 1, 1], 0); i = BI['thigh_' + s]; Q = p.Q(); K_, A_ = Q[BI['calf_' + s]], Q[BI['foot_' + s]]; S = Q[i]; bend = np.cross(K_ - S, A_ - K_); px = p.G[0] @ X; hx = bend if np.linalg.norm(bend) > 0.002 else px; hx = hx if hx @ px > -0.6 * np.linalg.norm(hx) else -hx; p.G[i] = frame(K_ - S, hx) @ REST['thigh_' + s].T; p.G[BI['calf_' + s]] = frame(A_ - K_, hx) @ REST['calf_' + s].T; f = ry(yaw * sx) @ rx(-pitch); p.G[BI['foot_' + s]] = f; p.G[BI['toe_' + s]] = f @ rx(-toe); return p
    def move(p, d): p.P = p.P + d; return p
    def copy(p): return Pose(p)
def keys(seq, loop_=False, lin=False):
    """[(seconds, pose)] -> Clip, eased between poses"""
    t = np.array([a for a, _ in seq]) * FPS; n = int(round(t[-1])) + 1; f = np.arange(n); G = np.empty((n, NB, 3, 3)); A = np.array([q.G for _, q in seq]); Pk = np.array([q.P for _, q in seq]); P = np.empty((n, 3))
    from scipy.interpolate import PchipInterpolator
    P[:] = PchipInterpolator(t, Pk, axis=0)(np.clip(f, t[0], t[-1])) if len(seq) > 1 else Pk[0]
    L = np.stack([Clip(a[None], np.zeros((1, 3))).local()[0] for a in A]); k = np.clip(np.searchsorted(t, f, 'right') - 1, 0, max(len(seq) - 2, 0))
    if len(seq) == 1: O = np.repeat(L, n, 0)
    else: w = np.clip((f - t[k]) / np.maximum(t[k + 1] - t[k], 1e-6), 0, 1); O = blend(L[k], L[k + 1], (w if lin else w * w * (3 - 2 * w))[:, None])
    c = Clip.of(O, P); c.loop = loop_; return c
def hold(pose, sec=2.0, breathe=1.0, seed=0):
    """Living pose: slow breathing in chest and shoulders."""
    n = int(sec * FPS) + 1; t = np.arange(n) / (n - 1) * 2 * np.pi; c = Clip(np.repeat(pose.G[None], n, 0), np.repeat(pose.P[None], n, 0)); L = c.local()
    for b, ax, a, ph in (('spine2', X, -0.9, 0), ('spine3', X, -1.1, 0.2), ('neck', X, 1.4, 0.3), ('head', Y, 1.6, 1.1), ('clav_l', Z_, 0.9, 0.4), ('clav_r', Z_, -0.9, 0.4)): L[:, BI[b]] = L[:, BI[b]] @ Rot.from_rotvec(np.outer(np.radians(a * breathe) * np.sin(t + ph) * (0.5 if b == 'head' else 1), ax)).as_matrix()
    d = Clip.of(L, c.P); d.loop = True; return d
# ------------------------------------------------------------------ moving a figure by channels: everything flows, feet stay where they are put
def ch(*k):
    """A channel through (time, value) pairs: passes through every value and only comes to rest where it turns round"""
    from scipy.interpolate import PchipInterpolator
    t = np.array([a for a, _ in k], float); v = np.array([b for _, b in k], float)
    if len(k) == 1: return lambda x: v[0]
    f = PchipInterpolator(t, v, axis=0); return lambda x: f(min(max(x, t[0]), t[-1]))
def ypr(e): return ry(e[0]) @ rx(e[1]) @ rz(e[2])                # turn (left +), bend forward +, tilt
class Foot:
    """Where a foot stands: start (x, z, turned out) and then steps (lift, set down, x, z, turn[, height])"""
    def __init__(f, x, z, yaw=0.0, *steps): f.s, f.st = (x, z, yaw), steps
    def __call__(f, t):
        p = np.array(f.s, float); lift = 0.0; roll = 0.0
        for q in f.st:
            to = np.array(q[2:5], float)
            if t >= q[1]: p = to; continue
            if t > q[0]: u = (t - q[0]) / (q[1] - q[0]); e = u * u * (3 - 2 * u); p = p + (to - p) * e; lift = (q[5] if len(q) > 5 else 0.12) * np.sin(np.pi * u) ** 0.8; roll = -34 * np.sin(np.pi * min(u * 1.5, 1.0)) * (1 - u) + 14 * np.sin(np.pi * u) * u
            break
        return p, lift, roll
def puppet(T, fn, loop_=False):
    """fn(seconds) -> Pose, for every frame"""
    q = [fn(i / FPS) for i in range(int(round(T * FPS)) + 1)]; c = Clip(np.array([a.G for a in q]), np.array([a.P for a in q])); c.loop = loop_; return c
def phase(c):
    """Rolls a walking loop so that it begins with the left foot striking the ground: every gait then changes into any other in step"""
    d = np.array([np.sin(np.radians(c.dir)), 0, np.cos(np.radians(c.dir))]); Q = c.joints(); n = c.T - 1; f = ((Q[:n, BI['foot_l']] - Q[:n, BI['foot_r']]) @ d); k = int(np.argmax(gf(f, 1.0, mode='wrap'))); r = (np.arange(n + 1) + k) % n; e = c.copy(); e.G = c.G[r]; e.P = c.P[r]; return e
def quats(c):
    q = Rot.from_matrix(c.local().reshape(-1, 3, 3)).as_quat().reshape(c.T, NB, 4); return align(q)
def stick(clips, path, n=8, W=170, H=230, side=True, s=100):
    """Quick stick-figure strips: one row per clip"""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W * n, H * len(clips)), 'white'); d = ImageDraw.Draw(im)
    for r, (nm, c) in enumerate(clips.items()):
        Q = c.joints()
        for k in range(n):
            i = int(round(k * (c.T - 1) / max(n - 1, 1))); q = Q[i] - (Q[i][0] * [1, 0, 1] if W < 140 else 0); o = (W * k + W / 2, H * r + H - 18); v = (np.array([q[:, 0] * 0.45 + q[:, 2] * 0.9, q[:, 1]]).T if side else np.array([-q[:, 0], q[:, 1]]).T); d.line([(W * k, o[1]), (W * k + W, o[1])], fill='#bbb')
            for b in range(1, NB): a_, b_ = v[PAR[b]], v[b]; d.line([(o[0] + a_[0] * s, o[1] - a_[1] * s), (o[0] + b_[0] * s, o[1] - b_[1] * s)], fill='#c33' if NAMES[b].endswith('_l') else ('#36c' if NAMES[b].endswith('_r') else '#222'), width=3)
            h = v[BI['head']]; d.ellipse([o[0] + h[0] * s - 9, o[1] - h[1] * s - 22, o[0] + h[0] * s + 9, o[1] - h[1] * s - 2], outline='#222', width=2)
        d.text((4 + W * 0, H * r + 2), f'{nm} {c.T / FPS:.2f}s v={c.speed:.2f} {c.meta.get("fit", "")}', fill='black')
    im.save(path)
