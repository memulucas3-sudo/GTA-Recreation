"""Builds game/art/people/motion.bin, the library behind native/motion.cpp: recorded movement with its path over the ground, foot contacts and feet that really stand still.
`python3 motionpack.py` builds everything, `python3 motionpack.py --only name name` a small test library."""
import sys, struct, json, os, numpy as np, mocap
from mocap import *
from scipy.ndimage import median_filter, gaussian_filter1d as gf, binary_closing, binary_opening
from multiprocessing import Pool
F60 = 60; LOOPF, MATCHF, MIRF, STANDF, IDLEF = 1, 2, 4, 8, 16
OUT = ROOT + '/game/art/people/motion.bin'; CACHE = ROOT + '/build/people/moves'; os.makedirs(CACHE, exist_ok=True)
TOE_Y = J[BI['toe_l']][1]; ANK_Y = J[BI['foot_l']][1]
# ------------------------------------------------------------------ path of the figure over the ground
def gfe(x, s):
    """smoothing that keeps going at the ends instead of coming to a stop there"""
    k = min(int(4 * s), len(x) - 1); w = [(k, k)] + [(0, 0)] * (x.ndim - 1); return gf(np.pad(x, w, mode='reflect', reflect_type='odd'), s, axis=0)[k:-k]
def root_of(P, G, sp=7.0, sy=10.0):
    """x, z and heading: the hips, smoothed so far that the sway of single steps stays in the body"""
    f = nz(G[:, 0, :, 2] * [1, 0, 1]); y = np.unwrap(np.arctan2(f[:, 0], f[:, 2])); return np.stack([gfe(P[:, 0], sp), gfe(P[:, 2], sp), gfe(y, sy)], 1)
def contacts(Q, fps=60, vmax=0.42, up=0.035):
    """When the ball of each foot rests on the ground"""
    r = []
    for s in 'lr':
        t = Q[:, BI['toe_' + s]]; v = np.linalg.norm(np.gradient(gf(t, 1.0, axis=0), axis=0), axis=1) * fps; h = t[:, 1] - np.percentile(t[:, 1], 4); on = (v < vmax) & (h < up); on = binary_opening(binary_closing(np.pad(on, 8, mode='edge'), iterations=2), iterations=2)[8:-8]; r.append(on)
    return np.stack(r, 1)
def runs(on):
    e = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]]))); return list(zip(e[::2], e[1::2]))
def reach_ik(G, S, T, up, lo, ft, hint):
    """thigh and shin so that the ankle comes to T; the knee keeps its side. All arrays over time"""
    a = np.linalg.norm(J[lo] - J[up]); b = np.linalg.norm(J[ft] - J[lo]); E = S + np.einsum('tij,j->ti', G[:, up], J[lo] - J[up]); W = E + np.einsum('tij,j->ti', G[:, lo], J[ft] - J[lo]); d = T - S; n = np.clip(np.linalg.norm(d, axis=1), 0.2, (a + b) * 0.9975)[:, None]; d = nz(d); w0 = nz(W - S); pole = E - (S + W) / 2; pole = pole - w0 * (pole * w0).sum(1, keepdims=True); fw = np.einsum('tij,j->ti', G[:, up], np.array([0, 0, 1.0])); fw = fw - w0 * (fw * w0).sum(1, keepdims=True); pole = pole * 6 + nz(fw) * 0.15; pole = pole - d * (pole * d).sum(1, keepdims=True); pole = nz(pole)
    x = (a * a - b * b + n * n) / (2 * n); E2 = S + d * x + pole * np.sqrt(np.maximum(a * a - x * x, 0)); W2 = S + d * n; return arc(nz(E - S), nz(E2 - S)) @ G[:, up], arc(nz(W - E), nz(W2 - E2)) @ G[:, lo]
def arc(a, b):
    c = np.cross(a, b); d = (a * b).sum(1); q = np.concatenate([c, (1 + d)[:, None]], 1); return Rot.from_quat(nz(q)).as_matrix()
def plant_feet(c, on, fps=60, flat=True):
    """Feet that rest on the ground stay exactly where they are; the correction melts away while they are in the air"""
    T = c.T; Q = c.joints(); D = np.zeros((T, 2, 3)); W = np.zeros((T, 2, 3))
    for k, s in enumerate('lr'):
        t = Q[:, BI['toe_' + s]]; R = runs(on[:, k]); X_ = []; V_ = []
        for a, b in R:
            m = t[a:b].mean(0) if b - a < 4 else np.median(t[a:b], 0); m[1] = TOE_Y; X_.append((a, b)); D[a:b, k] = m - t[a:b]
        last = 0
        for i, (a, b) in enumerate(R):                                              # between two contacts: from one correction to the next
            if i == 0: n = np.arange(0, a); D[:a, k] = D[a, k] * (sm(0, 1, 1 - (a - n) / max(a, 1))[:, None] if a > 12 else 1.0)
            e = R[i + 1][0] if i + 1 < len(R) else T; d0 = D[b - 1, k]; d1 = D[e, k] if e < T else np.zeros(3); m = np.arange(b, e); u = sm(0, 1, (m - b + 1) / max(e - b + 1, 1)); D[b:e, k] = d0 * (1 - u)[:, None] + d1 * u[:, None]
        D[:, k] = gf(D[:, k], 1.3, axis=0, mode='nearest')
    c.P[:, 1] += gf(np.minimum(D[:, 0, 1], D[:, 1, 1]) * 0.5 + np.maximum(D[:, 0, 1], D[:, 1, 1]) * 0.5, 5.0, mode='nearest'); Q0 = Q; Q = c.joints(); L = c.G
    for k, s in enumerate('lr'):
        th, ca, fo, to = (BI[n + '_' + s] for n in ('thigh', 'calf', 'foot', 'toe')); toe = Q0[:, to] + D[:, k]; F = L[:, fo].copy()
        if flat:                                                                       # a resting sole lies flat on the ground unless the heel is on its way up
            low = Q0[:, fo, 1] + D[:, k, 1]; w = gf((on[:, k] & (low < ANK_Y + 0.045)).astype(float), 2.0); fwd = F[:, :, 2] * [1, 0, 1]; fwd = nz(fwd); U = np.tile(Y, (T, 1)); X2 = np.cross(U, fwd); flat_ = np.stack([X2, U, fwd], 2); F = blend(F, flat_, w)
        ank = toe - np.einsum('tij,j->ti', F, J[to] - J[fo]); pts = np.array([[0, -ANK_Y, -0.045], [0, -ANK_Y, J[to][2] - J[fo][2]], [0.0, -ANK_Y, J[to][2] - J[fo][2] + 0.045]]); low_ = (ank[:, 1, None] + np.einsum('tj,kj->tk', F[:, 1], pts)).min(1); lift = np.maximum(-0.002 - low_, 0); lift = np.maximum(gf(lift, 1.5, mode='nearest'), lift); ank[:, 1] += lift; S = Q[:, 0] + np.einsum('tij,j->ti', L[:, 0], J[th] - J[0]); rel = np.swapaxes(L[:, fo], 1, 2) @ L[:, to]; a_, b_ = reach_ik(L, S, ank, th, ca, fo, None); L[:, th] = a_; L[:, ca] = b_; L[:, fo] = F; L[:, to] = F @ rel; dn = L[:, to][:, 1, 2]; wd = gf(on[:, k].astype(float), 1.5)[:, None]            # toes stay on the ground while the heel lifts
        zt = L[:, to][:, :, 2]; zf = zt.copy(); zf[:, 1] = zf[:, 1] * (1 - wd[:, 0]); L[:, to] = arc(nz(zt), nz(zf)) @ L[:, to]
    return c
# ------------------------------------------------------------------ posture
def mean_rot(R): u, _, v = np.linalg.svd(R.mean(0)); return u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v
def stance():
    """How our people stand when nothing is going on"""
    p = Pose(); p.P = J[0] + [0, -0.010, 0.0]; p.body(rx(2), rx(1.5), rx(2)); Q = p.Q(); p.G[BI['spine1']] = rx(0.0); p.G[BI['spine2']] = rx(-2.0); p.G[BI['spine3']] = rx(1.0); p.G[BI['neck']] = rx(9.0); p.G[BI['head']] = rx(2.0); p.G[BI['jaw']] = rx(2.0)
    for s in 'lr':
        sx = 1 if s == 'l' else -1; p.G[BI['clav_' + s]] = rz(-3 * sx); Q = p.Q(); S = Q[BI['uarm_' + s]]; p.arm(s, S + [sx * 0.060, -0.530, 0.040], (0.35, -0.15, -1), (sx * -0.06, -1, 0.16), (-sx * 0.42, 0.05, 0.9), HANG); p.leg(s, [sx * 0.105, ANK_Y, -0.012], (0.12, 0, 1), 0, 9)
    return p
HANG = dict(index1=22, index2=30, grip1=32, grip2=42, thumb=10)
if __name__ == '__main__' and '--stance' in sys.argv:
    c = Clip(stance().G[None], stance().P[None]); stick({'stance side': c}, '/tmp/claude-0/s/204506615364/scratchpad/stance.png', n=1); print(c.joints()[0][[BI[k] for k in ('uarm_l', 'farm_l', 'hand_l', 'foot_l', 'toe_l')]].round(3))
# ------------------------------------------------------------------ takes: name, from, to (seconds), who uses it, how
MEN, WOMEN, OLD, DRUNK, HURT, CROUCH, SNEAK, GUARD, SIDE, CASUAL, CARRY, PHONE, RUN, GUT, HE = (1 << i for i in range(15))          # RUN on top of the others: only while somebody runs or is about to
SUBJ = {}                                                       # performer -> standing frames that tell how he wears his markers
def neutral(sub):
    """How this performer stands: mean rotation of every bone (facing +z) over moments of quiet standing, and how far his hips are in front of his ankles"""
    if sub in SUBJ: return SUBJ[sub]
    f = f'{CACHE}/n_{sub}.npz'
    if not os.path.exists(f):
        import glob; mocap.FPS = 60; acc = []; dz = []
        for p in sorted(glob.glob(f'/opt/src/cmu/data/{int(sub):03d}/*.bvh'))[:60]:
            n = os.path.basename(p)[:-4]
            try: c = retarget(n, raw=True, hands=1.0)
            except Exception: continue
            Q = c.joints(); q = Q[:, [BI[k] for k in ('hand_l', 'hand_r', 'head', 'toe_l', 'toe_r', 'pelvis')]]; v = np.linalg.norm(np.gradient(gf(q, 3.0, axis=0), axis=0), axis=2).max(1) * 60; up = Q[:, BI['head'], 1] > np.percentile(Q[:, BI['head'], 1], 60) - 0.03; low = np.maximum(Q[:, BI['hand_l'], 1], Q[:, BI['hand_r'], 1]) < Q[:, 0, 1] + 0.05; feet = np.linalg.norm((Q[:, BI['toe_l']] - Q[:, BI['toe_r']])[:, [0, 2]], axis=1) < 0.42; ok = np.flatnonzero((v < 0.13) & up & low & feet)
            if len(ok) < 12: continue
            y = c.yaw()[ok]; R = np.stack([ry(-a) for a in y]); acc.append(mean_rot_all(R[:, None] @ c.G[ok])); d = (Q[ok][:, [BI['thigh_l'], BI['thigh_r']]].mean(1) - Q[ok][:, [BI['foot_l'], BI['foot_r']]].mean(1)); dz.append(np.einsum('tij,tj->ti', R, d)[:, 2].mean())
        np.savez(f, G=np.array(acc) if acc else np.zeros((0, NB, 3, 3)), dz=np.median(dz) if dz else np.nan)
    A = np.load(f); SUBJ[sub] = (mean_rot_all(A['G']), float(A['dz'])) if len(A['G']) else None; return SUBJ[sub]
def mean_rot_all(G): u, _, v = np.linalg.svd(G.mean(0)); d = np.linalg.det(u @ v); D = np.tile(np.eye(3), (len(d), 1, 1)); D[:, 2, 2] = d; return u @ D @ v
POST = dict(pelvis=0.8, spine1=0.85, spine2=0.85, spine3=0.85, neck=1.0, head=1.0, clav=0.8, uarm=0.75, farm=0.7, hand=0.9, foot=1.0)
def posture(c, sub, k=1.0):
    N = neutral(sub); 
    dz = 0.13 if N is None else N[1]; back = max(dz - 0.045, 0.0) * k; A0 = {q: c.joints()[:, BI['foot_' + q]] for q in 'lr'}; y = np.radians(gfe(c.yaw(), 8)); c.P[:, 0] -= np.sin(y) * back; c.P[:, 2] -= np.cos(y) * back; legs_to(c, A0)                    # hips over the feet
    if N is None: return c
    N = N[0]
    S = stance().G; L0 = c.G.copy(); F = {b: np.swapaxes(L0[:, PAR[i]], 1, 2) @ L0[:, i] for i, b in enumerate(NAMES) if PAR[i] >= 0}
    for i, n in enumerate(NAMES):
        b = n[:-2] if n[-2:] in ('_l', '_r') else n; w = POST.get(b, 0) * k
        if b in ('thumb', 'index1', 'index2', 'grip1', 'grip2', 'jaw', 'toe'): c.G[:, i] = c.G[:, PAR[i]] @ F[n]; continue
        if b == 'foot':                                         # only the tilt of the sole, not where the toes point
            f = N[i][:, 2] * [1, 0, 1]; yw = np.degrees(np.arctan2(f[0], f[2])); T = ry(yw)
        else: T = S[i]
        if w: c.G[:, i] = c.G[:, i] @ Rot.from_rotvec(w * Rot.from_matrix(N[i].T @ T).as_rotvec()).as_matrix()
    return c
def legs_to(c, A0):
    Q = c.joints()
    for q in 'lr': th, ca, fo = BI['thigh_' + q], BI['calf_' + q], BI['foot_' + q]; c.G[:, th], c.G[:, ca] = reach_ik(c.G, Q[:, th], A0[q], th, ca, fo, None)
def taller(c, on=None, k=0.35, fps=60, loop=False, least=6.0):
    """The hip joints sit a little wrong in the recordings: the supporting leg stays bent by some 30 degrees, somebody walking or waiting upright nearly stretches it.
    The hips rise until it bends no more than that (k: share of the surplus that stays); the feet stay exactly where they are"""
    T = c.T; Q = c.joints(); A0 = {q: Q[:, BI['foot_' + q]].copy() for q in 'lr'}; L_ = np.linalg.norm(J[BI['calf_l']] - J[BI['thigh_l']]) + np.linalg.norm(J[BI['foot_l']] - J[BI['calf_l']]); want = np.full((T, 2), np.inf); lim = np.full(T, np.inf)
    for i, q in enumerate('lr'):
        h = Q[:, BI['thigh_' + q]] - A0[q]; r2 = h[:, 0] ** 2 + h[:, 2] ** 2; f = 2 * np.degrees(np.arccos(np.clip(np.sqrt(r2 + h[:, 1] ** 2) / L_, 0, 1))); g = np.where(f > least, least + (f - least) * k, f); up = lambda x: np.sqrt(np.maximum((L_ * x) ** 2 - r2, 0)) - h[:, 1]
        m = np.ones(T, bool) if on is None else on[:, i]; want[m, i] = up(np.cos(np.radians(g / 2)))[m]; lim = np.minimum(lim, up(0.9965))
    w = want.min(1); ok = np.isfinite(w); t = np.arange(T)
    if ok.sum() < 5: return c
    w = np.minimum(np.interp(t, t[ok], w[ok]), lim); w, l3 = (np.tile(w, 3), np.tile(lim, 3)) if loop else (w, lim)
    for _ in range(3): w = np.minimum(gf(w, 0.075 * fps, mode='nearest'), l3 + 0.001)
    w = gf(w, 0.03 * fps, mode='nearest'); w = w[T:2 * T] if loop else w; c.P[:, 1] += np.maximum(w, -0.004); legs_to(c, A0); return c
ARMS_ = [i for i, n in enumerate(NAMES) if n[:4] in ('uarm', 'farm', 'hand', 'thum', 'inde', 'grip')]
def bow(c, want):
    """The same person cannot stand upright in one take and stoop in the next: the trunk gets the lean `want` (degrees, on average); the arms keep hanging, the eyes keep looking ahead"""
    Q = c.joints(); y = np.radians(gfe(c.yaw(), 8)); f = np.stack([np.sin(y), 0 * y, np.cos(y)], 1); u = Q[:, BI['neck']] - Q[:, 0]; d = want - float(np.degrees(np.arctan2((u * f).sum(1), u[:, 1])).mean()); left = np.stack([np.cos(y), 0 * y, -np.sin(y)], 1)
    part = {'pelvis': 0.0, 'spine1': 0.35, 'spine2': 0.75, 'spine3': 1.2, 'neck': 0.8, 'head': 0.35, 'jaw': 0.35}
    for i, n in enumerate(NAMES):
        k = 0.2 if i in ARMS_ else 1.2 if n[:4] == 'clav' else part.get(n, 0.0)
        if k: c.G[:, i] = Rot.from_rotvec(left * np.radians(d * k)).as_matrix() @ c.G[:, i]
    return c
def arms(c, want=33.0, most=1.75):
    """Some performers walk with their arms glued to the body: their own swing, made as wide as that of the others"""
    Q = c.joints(); y = np.radians(gfe(c.yaw(), 8)); f = np.stack([np.sin(y), 0 * y, np.cos(y)], 1); L = c.local(); G0 = c.G.copy()
    for s in 'lr':
        v = Q[:, BI['hand_' + s]] - Q[:, BI['uarm_' + s]]; w = np.ptp(np.percentile(np.degrees(np.arctan2((v * f).sum(1), -v[:, 1])), [5, 95])); g = float(np.clip(want / max(w, 1.0), 1.0, most))
        if g < 1.05: continue
        for b, k in (('uarm_', g), ('farm_', 1 + (g - 1) * 0.6)):
            i = BI[b + s]; M = mean_rot(L[:, i]); L[:, i] = M @ Rot.from_rotvec(Rot.from_matrix(M.T @ L[:, i]).as_rotvec() * k).as_matrix()
    d = Clip.of(L, c.P); c.G[:, ARMS_] = d.G[:, ARMS_]; return c
def level(c, side=8.0, nod=19.0):
    """Performers stretch their necks between takes: nobody who waits lets the head hang on the shoulder. Leaning and nodding stay as they are while small and never go beyond the limits"""
    H = c.G[:, BI['head']]; X, F = H[:, :, 0], H[:, :, 2]; roll = np.arcsin(np.clip(X[:, 1], -1, 1)); nick = np.arcsin(np.clip(-F[:, 1], -1, 1)); s_, n_ = np.radians(side), np.radians(nod); a = -(roll - s_ * np.tanh(roll / s_)); b = -(nick - n_ * np.tanh(nick / n_)); flat = np.stack([F[:, 2], np.zeros(c.T), -F[:, 0]], -1); flat /= np.maximum(np.linalg.norm(flat, axis=1, keepdims=True), 1e-6)
    turn = lambda k: (Rot.from_rotvec(F * (a * k)[:, None]) * Rot.from_rotvec(flat * (b * k)[:, None])).as_matrix()
    A_ = turn(1.0); B_ = turn(0.45); c.G[:, BI['head']] = A_ @ c.G[:, BI['head']]; c.G[:, BI['jaw']] = A_ @ c.G[:, BI['jaw']]; c.G[:, BI['neck']] = B_ @ c.G[:, BI['neck']]; return c
def live(c):
    """some recordings stand dead still at an end, in the middle of a stride: the stretch in which somebody really moves"""
    m = np.abs(np.diff(c.joints(), axis=0)).max((1, 2)) * 60 > 0.004; w = np.where(m)[0]
    if len(w) == 0: return 0, c.T
    i, j = w[0], w[-1] + 1; return (i + 5 if i > 3 else 0), (j - 6 if j < c.T - 4 else c.T)
def take(n, a=0, b=None, tilt=1.0):
    mocap.FPS = 60; c = retarget(n, a, b, hands=1.0); i, j = live(c)
    if j - i < c.T: c = retarget(n, a + i / 60, a + j / 60, hands=1.0)
    sub = n.split('_')[0]; posture(c, sub, tilt); c.ground(4); Q = c.joints(); v = np.linalg.norm(np.gradient(gf(c.P, 6, axis=0)[:, [0, 2]], axis=0), axis=1) * 60; on = contacts_(Q, v); plant_feet(c, on); return c, on
def contacts_(Q, v, fps=60):
    r = []
    for s in 'lr':
        t = Q[:, BI['toe_' + s]]; w = np.linalg.norm(np.gradient(gf(t, 0.9, axis=0), axis=0), axis=1) * fps; base = np.percentile(t[:, 1], 4); lo = -gf(-np.minimum.accumulate(t[:, 1]) * 0 + 0, 1); h = t[:, 1] - base; on = (w < np.maximum(0.42, 0.23 * v)) & (h < 0.035 + 0.008 * v); on = binary_opening(binary_closing(np.pad(on, 8, mode='edge'), iterations=2), iterations=2)[8:-8]; r.append(on)
    return np.stack(r, 1)
def unwind(G, P, root):
    """world pose -> pose inside the moving figure"""
    s, o = np.sin(-root[:, 2]), np.cos(-root[:, 2]); x, z = P[:, 0] - root[:, 0], P[:, 2] - root[:, 1]; hip = np.stack([x * o + z * s, P[:, 1], -x * s + z * o], 1); R = Rot.from_rotvec(np.outer(-root[:, 2], Y)).as_matrix(); L = np.stack([G[:, i] if PAR[i] < 0 else np.swapaxes(G[:, PAR[i]], 1, 2) @ G[:, i] for i in range(NB)], 1); L[:, 0] = R @ G[:, 0]; return L, hip
def quat16(L):
    q = Rot.from_matrix(L.reshape(-1, 3, 3)).as_quat().reshape(-1, NB, 4); q = align(q); return np.round(q * 32767).astype('<i2')
def entry(name, c, on, tags, flags, fps=60, cost=0.0, cyc=0, root=None, speed=0.0, trim=(0, 0)):
    root = root_of(c.P, c.G) if root is None else root; L, hip = unwind(c.G, c.P, root); a, b = trim[0], c.T - trim[1]; return dict(name=name, q=quat16(L)[a:b], hip=hip[a:b].astype('<f4'), root=root[a:b].astype('<f4'), con=(on[a:b, 0].astype('u1') | (on[a:b, 1].astype('u1') << 1)), fps=fps, flags=flags, tags=tags, cost=cost, cyc=cyc, speed=speed)
UPRIGHT = 'idle_b idle_c idle_f walk walk_f walk_b walk_c walk_quick walk_phone listen phone smoke'.split()
def old_clips():
    """the clips the game already has (30 frames a second)"""
    d = open(ROOT + '/build/people/anims.bin', 'rb').read(); hn = struct.unpack('<I', d[4:8])[0]; h = json.loads(d[8:8 + hn]); base = 8 + hn; r = []
    for c in h['clips']:
        n = c['frames']; q = np.frombuffer(d, '<f4', n * NB * 4, base + c['q']).reshape(n, NB, 4); p = np.frombuffer(d, '<f4', n * 3, base + c['p']).reshape(n, 3) + 0; L = Rot.from_quat(q.reshape(-1, 4)).as_matrix().reshape(n, NB, 3, 3); hip = p.copy()
        k = Clip.of(L, hip); Q = k.joints(); low = np.stack([Q[:, BI['toe_' + s], 1] for s in 'lr'], 1) < 0.05; sp = c['speed']; dr = np.radians(c['dir']); vel = np.array([np.sin(dr), 0, np.cos(dr)]) * sp / 30
        w = np.linalg.norm(np.stack([np.gradient(Q[:, BI['toe_' + s]], axis=0) + vel for s in 'lr'], 1), axis=2) * 30; on = low & (w < 0.55); root = np.zeros((n, 3))
        if c['name'] in UPRIGHT: taller(k, on, 0.4, 30, bool(c['loop'])); level(k, 10.0, 24.0); q = align(Rot.from_matrix(k.local().reshape(-1, 3, 3)).as_quat().reshape(-1, NB, 4)); hip = k.P.copy()
        r.append(dict(name=c['name'], q=np.round(q * 32767).astype('<i2'), hip=hip.astype('<f4'), root=root.astype('<f4'), con=(on[:, 0].astype('u1') | (on[:, 1].astype('u1') << 1)), fps=30, flags=LOOPF if c['loop'] else 0, tags=0, cost=0.0, cyc=0, speed=sp, dir=c['dir'], pace=c['pace'], hit=c['hit'], reach=c['reach']))
    return r
def curls():
    A = np.tile([1.0, 0, 0], (NB, 1))
    for s in 'lr':
        d = REST['hand_' + s][:, 0]; ax = nz(np.cross(d, PALM[s]))
        for b in ('thumb', 'index1', 'index2', 'grip1', 'grip2'): A[BI[f'{b}_{s}']] = ax
    return A
def close_(e):
    """a repeating clip whose end does not quite meet its start: half of the difference goes into the last part, half into the first"""
    q = Rot.from_quat(e['q'].reshape(-1, 4) / 32767.0).as_quat().reshape(e['q'].shape); n = len(q); m = max(min(n // 3, int(0.7 * e['fps'])), 2); d = (Rot.from_quat(q[0]) * Rot.from_quat(q[-1]).inv()).as_rotvec(); h = e['hip'][0] - e['hip'][-1]
    if np.degrees(np.linalg.norm(d, axis=1)).max() < 1.0 and np.linalg.norm(h) < 0.004: return
    x = np.arange(n); s = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); w = 0.5 * s((x - (n - 1 - m)) / m) - 0.5 * s((m - x) / m)
    for b in range(q.shape[1]): q[:, b] = (Rot.from_rotvec(np.outer(w, d[b])) * Rot.from_quat(q[:, b])).as_quat()
    e['q'] = np.round(align(q) * 32767).astype('<i2'); e['hip'] = (e['hip'] + np.outer(w, h)).astype('<f4')
def write(E_, path=OUT):
    for e in E_:
        if e['flags'] & LOOPF and not e['cyc'] and 'share' not in e: close_(e)
    own = [e for e in E_ if 'share' not in e]; at = {}; nf = sum(len(e['con']) for e in own); o = [struct.pack('<4i', 0x31564f4d, NB, len(E_), nf), np.array(PAR, '<i4').tobytes(), J.astype('<f4').tobytes(), JF.astype('<f4').tobytes(), curls().astype('<f4').tobytes()]; f = 0
    for e in own: at[id(e['con'])] = f; f += len(e['con'])
    for e in E_: o.append(struct.pack('<iifIffIi', at[id(e['con'])], len(e['con']), e['fps'], e['flags'], e['speed'], e['cost'], e['tags'], e['cyc']))
    for k in ('hip', 'root', 'q', 'con'): o += [e[k].tobytes() for e in own]
    b = b''.join(o); j = json.dumps(dict(clips=[{**{k: e[k] for k in ('name', 'speed', 'dir', 'pace', 'hit', 'reach', 'tags', 'cyc', 'fps') if k in e}, 'loop': 1 if e['flags'] & LOOPF else 0} for e in E_])).encode(); b += b'\0' * (-len(b) % 4); open(path, 'wb').write(b + j + struct.pack('<I', len(j)) + b'MOVJ'); print(len(E_), 'clips', nf, 'frames', round(len(b) / 1e6, 2), 'MB')
def clip30(name, c, loop=None, tags=0, fps=30, flags=0, cost=0.0, **k):
    """a finished clip in place; loop=None finds out by itself whether it comes back to its start"""
    L = c.local(); e = np.degrees(Rot.from_matrix((np.swapaxes(L[0], 1, 2) @ L[-1])).magnitude()).max(); lp = e < 6 if loop is None else loop; Q = c.joints(); on = np.zeros((c.T, 2), bool)
    for i, s in enumerate('lr'): t = Q[:, BI['toe_' + s]]; w = np.linalg.norm(np.gradient(t, axis=0), axis=1) * fps; on[:, i] = (t[:, 1] < TOE_Y + 0.035) & (w < 0.35)
    return dict(name=name, q=quat16(L), hip=c.P.astype('<f4'), root=np.zeros((c.T, 3), '<f4'), con=(on[:, 0].astype('u1') | (on[:, 1].astype('u1') << 1)), fps=fps, flags=(LOOPF if lp else 0) | flags, tags=tags, cost=cost, cyc=0, speed=k.pop('speed', 0.0), dir=k.pop('dir', 0.0), pace=1.0, hit=k.pop('hit', 0.0), reach=k.pop('reach', 0.0))
def job_m(n):
    import m2m
    try: mocap.FPS = 30; c = m2m.load(n); c.ground(3); return clip30(n, c, True if n in ('climb-ladder', 'swim-fwd') else None), None
    except Exception: import traceback; return None, n + ' ' + traceback.format_exc()[-300:]
def job(t):
    try:
        n, a, b, tags, flags = t[:5]; c, on = take(n, a, b)
        if not tags & (RUN | CROUCH): taller(c, on, 0.6 if tags & (HURT | GUT | OLD) and not tags & MEN else 0.5 if tags & (DRUNK | SIDE) else 0.25)
        if flags & (IDLEF | STANDF): level(c)
        if tags == OLD: bow(c, 6.5)
        if tags in (MEN, OLD) and not flags & (IDLEF | STANDF): arms(c)
        return entry(t[5] if len(t) > 5 else n, c, on, tags, flags, trim=(3, 3)), None
    except Exception: import traceback; return None, t[0] + ' ' + traceback.format_exc()[-400:]
R = lambda s, a, b: [f'{s}_{i:02d}' for i in range(a, b + 1)]
# clips made by hand (Mesh2Motion, CC0): acting, blows, falls, climbing, weapons; the name in the game starts with m_
HAND = '''angry chest-open clapping climb-ladder climbup-1m-rm confused consume crawl-rm death-a death-b death-c death-d defend dizzy dodge-back dodge-left dodge-right fighting-idle fighting-left-jab fighting-right-jab
fixing-kneeling freefall greeting grenade-throw hammering head-nod hit-chest hit-head hit-knockback idle-foldarms idle-hurt idle-listening idle-rail idle-talking idle-talkingphone insult interact jump-start jump-air jump-land jump-running
kick-front kick-side kick-roundhouse kneel knock land-three-point laytoidle ledge-climb-up ledge-hang open-door overhandthrow pick-up pickup-table pistol-reload pistol-idle pistol-aim-neutral punch-cross punch-jab push reject
rifle-idle rifle-reload roll salute sit-ground-idle sitting-enter sitting-exit sitting-idle sitting-talking swim-fwd swim-idle texting-walk throw-ball tired-hunched crouch-idle weapon-block tired-kneeling kick-breach victory weapon-draw yes driving'''.split()
IDLES = ['113_21', '111_28', '77_02@0.2-7.8', '40_11@0-5.5', '18_08@1.7-10.3']                     # people standing at ease: weight shifts, looking about, both feet stay where they are
IDLES_ = [('137_41@2.4-10.7', HE), ('137_41@34.2-43', HE), ('137_23@31-37.7', WOMEN)]                     # legs apart and hands on the hips; arms crossed, a look at the watch
FIDGETS = ['40_10@2.6-11.4', '40_10@28.6-38.2', '40_11@0-14.4', '40_11@37.6-44.4', '137_28@0-8.2', '137_28@10.8-22.0', '137_28@25.6-30.9']                     # impatient waiting, a half step every second: only at a red light; not the stretches with the hands behind the hips or bent over
SIDES = R(69, 34, 67) + ['143_39', '143_40', '127_13', '127_14'] + R(40, 2, 3)          # backwards and sideways while looking elsewhere: aiming, guarding, squaring up
WALKS = ['104_02', '104_19', '104_22', '104_27', '104_35', '104_39', '105_29', '105_57', '105_62', '105_17', '105_22'] + R(16, 11, 34) + R(69, 20, 33) + ['69_13', '69_16', '69_17', '69_18', '69_19', '16_47', '16_58', '113_22', '113_09', '38_04@0-40']
RUNS = ['143_42', '143_01', '143_02', '143_03', '77_12', '77_13', '104_04', '104_06', '104_08', '104_09', '104_10', '104_37', '104_48', '104_53', '104_54', '104_55', '104_56', '104_57', '16_08'] + R(16, 35, 46) + R(16, 48, 57) + R(127, 6, 12) + ['127_04', '127_15', '127_16', '127_17', '127_18', '127_19', '127_20', '128_02', '128_03', '128_05', '128_06', '128_07', '128_08']
FAST = {'143_42': (1.25, 1.5), '77_10': (1.2, 1.4), '38_04': (1.3,), '113_22': (1.3, 1.6), '113_09': (1.3,), '104_30': (1.25,), '104_31': (1.25,), '69_16': (1.4,), '69_17': (1.4,), '69_18': (1.4,), '69_19': (1.4,), '69_13': (1.4,), '104_56': (1.2,), '104_57': (1.2,), '127_17': (1.2,), '127_18': (1.2,)}
# walks of their own: drunk, a hurt leg, a hand on the belly, old and careful, low behind cover
STYLES = [('105_09', DRUNK), ('137_14', DRUNK), ('105_24', HURT), ('105_25', HURT), ('105_26', GUT), ('105_21', OLD), ('105_18', OLD), ('105_10', OLD)] + [(n, CROUCH) for n in ('136_09', '136_10', '136_11', '136_12', '77_14', '139_32', '139_33')]
def slim(e):
    """walking needs no 60 pictures a second: every other one"""
    if e['fps'] != 60 or 'share' in e: return e
    return {**e, 'q': e['q'][::2].copy(), 'hip': e['hip'][::2].copy(), 'root': e['root'][::2].copy(), 'con': e['con'][::2].copy(), 'fps': 30}
def hop(t):
    """a real jump in place: while both feet are off the ground the height of the flight is taken out, the body of the game flies by itself. hit = the foot leaves the ground, reach = it lands"""
    name, n, a, b, i, j = t
    try:
        c, on = take(n, a, b); Q = c.joints(); t0 = np.minimum(Q[:, BI['toe_l'], 1], Q[:, BI['toe_r'], 1]); mid = int(((i + j) / 2 - a) * 60); u = mid
        while u > 0 and t0[u] > TOE_Y + 0.035: u -= 1
        d = mid
        while d < c.T - 1 and t0[d] > TOE_Y + 0.030: d += 1
        e = entry(name, c, on, 0, 0); x = np.clip((np.arange(c.T) - u) / 60, 0, (d - u) / 60); e['hip'][:, 1] -= (0.5 * 9.81 * x * ((d - u) / 60 - x)).astype('<f4'); e['hit'] = u / 60; e['reach'] = d / 60; return e, None
    except Exception: import traceback; return None, name + ' ' + traceback.format_exc()[-400:]
def climb(t):
    """climbing on the spot: the way up and ahead goes into the path (x, z and, in place of the heading, the height of the lower foot), the body of the game is moved along it"""
    name, src, t0, t1, top = t
    try:
        import m2m
        mocap.FPS = 30; c = m2m.load(src); c.ground(3); i, j = int(t0 * 30), min(int(t1 * 30) + 1, c.T); e = clip30(name, c, False); Q = c.joints()[i:j]; low = np.minimum(Q[:, BI['toe_l'], 1], Q[:, BI['toe_r'], 1]) - TOE_Y; low = np.maximum.accumulate(np.maximum(low, 0)); low = gfe(low, 1.0) if len(low) > 12 else low; low = np.clip(low, 0, None); z = gfe(Q[:, 0, 2], 1.6)
        for k in ('q', 'hip', 'root', 'con'): e[k] = e[k][i:j].copy()
        e['hip'][:, 1] -= low.astype('<f4'); e['hip'][:, 2] -= z.astype('<f4'); e['root'][:, 1] = z - z[0]; e['root'][:, 2] = low; e['reach'] = top; e['con'][:] = 0; return e, None
    except Exception: import traceback; return None, name + ' ' + traceback.format_exc()[-400:]
CLIMBS = [('vault', 'climbup-1m-rm', 0.0, 0.64, 1.04), ('ledge', 'ledge-climb-up', 0.0, 2.7, 2.38)]
HOPS = [('hop_run', '127_25', 0.0, 1.9, 0.53, 1.10), ('hop_run_b', '127_28', 0.0, 1.8, 0.52, 1.00), ('hop_far', '127_22', 0.0, 2.2, 0.67, 1.13), ('hop', '143_06', 3.2, 5.6, 4.03, 4.58), ('hop_b', '105_37', 0.0, 2.4, 0.80, 1.22), ('hop_turn', '105_55', 1.5, 3.8, 2.20, 2.70)]
def quicker(E_):
    """the same take performed quicker: shares its frames, only the clock runs faster"""
    r = []
    for e in E_:
        for k in FAST.get(e['name'], ()): r.append({**e, 'name': '%s*%d' % (e['name'], round(k * 100)), 'fps': e['fps'] * k, 'share': e['name'], 'cost': e['cost'] + 0.25})
    return r
def span_(n):
    if '@' not in n: return n, 0, None
    a, b = n.split('@'); b = b.split('-'); return a, float(b[0]), float(b[1]) if len(b) > 1 else None
def low(n, a, b, secs=5.2):
    """waiting low behind cover: the still crouch at the start of a recorded crouch walk, swaying softly to and fro between two moments of it"""
    c, on = take(n); T = int(secs * 30); u = 60 * (a + (b - a) * (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(T) / T))); i = np.clip(u.astype(int), 0, c.T - 2); f = (u - i)[:, None]; G = c.G[i] * (1 - f)[..., None, None] + c.G[i + 1] * f[..., None, None]; U, _, V = np.linalg.svd(G); d = Clip(U @ V, c.P[i] * (1 - f) + c.P[i + 1] * f)
    d.turn(-float(np.degrees(root_of(c.P, c.G)[int(60 * (a + b) / 2), 2]))); d.P[:, [0, 2]] -= d.P[:, [0, 2]].mean(0); mocap.FPS = 30; d.ground(4); return d
def ducked(c, name, tags):
    """waiting down low, with the feet in several places"""
    r = []
    for i, (f, w) in enumerate(((0, 0), (0.10, 0.0), (-0.10, 0.0), (0.2, 0.0), (-0.2, 0.0), (0, 0.08))):
        d = c.copy(); Q = d.joints(); A0 = {q: Q[:, BI['foot_' + q]] + np.array([sx * w / 2, 0, sx * f / 2]) for q, sx in (('l', 1), ('r', -1))}; legs_to(d, A0); r.append(clip30(f'{name}{i}', d, True, tags, flags=MATCHF | MIRF | STANDF, cost=-0.2))
    return r
def stances(c, name, tags, cost=0.0):
    """one way of standing with the feet in several places, so that whoever comes to a halt finds one that needs no shuffling"""
    r = []
    for i, (f, w) in enumerate(((0, 0), (0.09, 0.0), (-0.09, 0.0), (0.17, 0.02), (-0.17, 0.02), (0, 0.07), (0, -0.05))):
        d = c.copy(); Q = d.joints(); A0 = {}
        for q, sx in (('l', 1), ('r', -1)): A0[q] = Q[:, BI['foot_' + q]] + np.array([sx * w / 2, 0, sx * f / 2])
        L_ = np.linalg.norm(J[BI['calf_l']] - J[BI['thigh_l']]) + np.linalg.norm(J[BI['foot_l']] - J[BI['calf_l']]); rise = 9.0            # stand up straight: the longer leg nearly stretched
        for q in 'lr': h = Q[:, BI['thigh_' + q]] - A0[q]; rise = min(rise, float((np.sqrt((0.9962 * L_) ** 2 - h[:, 0] ** 2 - h[:, 2] ** 2) - h[:, 1]).min()))
        d.P[:, 1] += rise; legs_to(d, A0); e = clip30(f'{name}{i}', d, True, tags, flags=MATCHF | MIRF | STANDF, cost=cost); r.append(e)
    return r
# ------------------------------------------------------------------ people in conversation: a body that really stands and listens, arms of somebody telling a story
ARMB = {q: [BI[f'{b}_{q}'] for b in ('clav', 'uarm', 'farm', 'hand', 'thumb', 'index1', 'index2', 'grip1', 'grip2')] for q in 'lr'}
SPINE_ = [BI[k] for k in ('spine1', 'spine2', 'spine3')]; HEAD_ = [BI['neck'], BI['head']]; SWAP = [BI[n[:-2] + ('_r' if n.endswith('_l') else '_l')] if n[-2:] in ('_l', '_r') else i for i, n in enumerate(NAMES)]
s01 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def other_side(L): M_ = np.diag([-1.0, 1, 1]); return M_ @ L[:, SWAP] @ M_
def ring_(T, parts, fade):
    """pieces of movement one after the other, each overlapping the next, the last one the first: goes round without a seam"""
    A = np.zeros((T,) + parts[0].shape[1:]); done = np.zeros(T, bool); p = 0
    for L in parts:
        n = len(L); k = np.arange(n)
        for a, b, up in ((0, n - fade, True), (n - fade, n, False)):
            j = k[a:b]; ix = (p + j) % T; old = done[ix]; w = s01(0, 1, j / fade) if up else s01(0, 1, (n - 1 - j) / fade); A[ix[~old]] = L[j[~old]]
            if old.any(): A[ix[old]] = blend(A[ix[old]], L[j[old]], w[old][:, None])
            done[ix] = True
        p += n - fade
    return A
def chat(t):
    """name, (standing take, from), gestures [(take, from, to, mirrored)], how much of them, further wishes"""
    name, (bn, b0), seg, amp, o = t
    try:
        fade = 26; parts, hts = [], []
        for n, a, b, mir in seg:
            c, _ = take(n, a, b); L = c.local(); Q = c.joints(); h = np.stack([Q[:, BI['hand_' + q], 1] - Q[:, BI['uarm_' + q], 1] for q in 'lr'], 1)
            if mir: L, h = other_side(L), h[:, ::-1]
            m = mean_rot_all(L); d = np.swapaxes(np.broadcast_to(m, L.shape), 2, 3) @ L          # trunk and head: only what belongs to the gesture, not the walking
            for i in SPINE_ + HEAD_: v = Rot.from_matrix(d[:, i]).as_rotvec(); L[:, i] = Rot.from_rotvec(gfe(v, 20 if i in SPINE_ else 5) * (0.6 if i in SPINE_ else 0.55)).as_matrix()
            parts.append(L); hts.append(h)
        T = sum(len(L) - fade for L in parts) if parts else int(o['secs'] * 60); F = 60; B, _ = take(bn, b0, b0 + (T + F + 8) / 60)
        if B.T < T + F: raise ValueError('standing take too short: %d of %d' % (B.T, T + F))
        Q = B.joints(); y = B.yaw(); f = Q[:, [BI['foot_l'], BI['foot_r']]]; B.turn(-float(np.median(y))); Q = B.joints(); f = Q[:, [BI['foot_l'], BI['foot_r']]]; A = np.median(f, 0); wide = np.linalg.norm((A[0] - A[1])[[0, 2]]); k = min(1.0, 0.27 / wide); mid = A.mean(0)
        L, P = B.local(), B.P.copy(); w = s01(0, 1, np.arange(F) / F); L[:F] = blend(L[T:T + F], L[:F], w[:, None]); P[:F] = P[T:T + F] * (1 - w[:, None]) + P[:F] * w[:, None]; L, P = L[:T], P[:T]
        for i in SPINE_ + [0] + HEAD_: L[:, i] = blend(np.broadcast_to(mean_rot_all(L[:, i][:, None])[0], L[:, i].shape), L[:, i], o.get('calm', 0.8))
        hb = np.stack([Q[:, BI['hand_' + q], 1] - Q[:, BI['uarm_' + q], 1] for q in 'lr'], 1)[:B.T]; rest = L.copy()
        for q, i in (('l', 0), ('r', 1)):                                                      # hanging arms of the one who stands
            low = hb[:T, i] < -0.49; m = mean_rot_all(L[low]) if low.sum() > 20 else mean_rot_all(L)
            wl = gfe(low.astype(float), 10)
            for b in ARMB[q]: rest[:, b] = blend(np.broadcast_to(m[b], L[:, b].shape), L[:, b], wl * 0.8)
        if o.get('arms'):                                                                      # a pose of the arms from elsewhere (folded, on the hips)
            import m2m
            mocap.FPS = 30; g = m2m.load(o['arms']); mocap.FPS = 60; gl = mean_rot_all(g.local())
            for b in ARMB['l'] + ARMB['r']: rest[:, b] = np.broadcast_to(gl[b], rest[:, b].shape) @ (np.swapaxes(np.broadcast_to(mean_rot_all(rest[:, b][:, None])[0], rest[:, b].shape), 1, 2) @ rest[:, b])
        for b in ARMB['l'] + ARMB['r']: L[:, b] = rest[:, b]
        if parts:
            G = ring_(T, parts, fade); H_ = ring_(T, [np.repeat(np.eye(3)[None, None], len(h), 0) for h in hts], fade); h = np.zeros((T, 2)); W_ = np.zeros(T); p = 0
            for q in hts: n = len(q); ix = (p + np.arange(n)) % T; u = np.minimum(s01(0, 1, np.arange(n) / fade), s01(0, 1, (n - 1 - np.arange(n)) / fade)) + 1e-3; np.add.at(h, ix, q * u[:, None]); np.add.at(W_, ix, u); p += n - fade
            h /= W_[:, None]
            for q, i in (('l', 0), ('r', 1)):
                g = np.tile(s01(-0.50, -0.41, h[:, i]), 3); g = gfe(g, 9)[T:2 * T] * amp
                for b in ARMB[q]: L[:, b] = blend(L[:, b], G[:, b], g)
            for b in SPINE_ + HEAD_: L[:, b] = L[:, b] @ blend(np.broadcast_to(np.eye(3), G[:, b].shape), G[:, b], np.full(T, 1.0))
        if o.get('lean'): L[:, SPINE_[1]] = rx(o['lean']) @ L[:, SPINE_[1]]
        g_ = Clip.of(L, P).G; hd, nk, ch = BI['head'], BI['neck'], SPINE_[2]; m = mean_rot_all(g_[:, hd][:, None])[0]; I_ = np.broadcast_to(np.eye(3), (T, 3, 3)); H2 = blend(I_, m.T @ g_[:, hd], np.full(T, 0.7)); N2 = blend(g_[:, ch], H2, np.full(T, 0.55)); L[:, nk] = np.swapaxes(g_[:, ch], 1, 2) @ N2; L[:, hd] = np.swapaxes(N2, 1, 2) @ H2          # the head upright, looking ahead
        P[:, [0, 2]] = (P[:, [0, 2]] - mid[[0, 2]]) * [k, 1]; P[:, 0] = np.mean(P[:, 0]) * 0.5 + (P[:, 0] - np.mean(P[:, 0])) * o.get('sway', 1.0); A[:, [0, 2]] = (A[:, [0, 2]] - mid[[0, 2]]) * [k, 1]; c = Clip.of(L, P); A0 = {'l': np.tile(A[0], (T, 1)), 'r': np.tile(A[1], (T, 1))}; Q = c.joints(); L_ = np.linalg.norm(J[BI['calf_l']] - J[BI['thigh_l']]) + np.linalg.norm(J[BI['foot_l']] - J[BI['calf_l']]); drop = np.zeros(T)
        for q in 'lr': u = Q[:, BI['thigh_' + q]] - A0[q]; drop = np.maximum(drop, u[:, 1] - np.sqrt(np.maximum((0.995 * L_) ** 2 - u[:, 0] ** 2 - u[:, 2] ** 2, 0)))
        c.P[:, 1] -= gfe(np.tile(drop, 3), 6)[T:2 * T]; legs_to(c, A0); taller(c, None, 0.25, loop=True); level(c, 11.0, 22.0); c = Clip(c.G[::2].copy(), c.P[::2].copy()); return clip30(name, c, True), None
    except Exception: import traceback; return None, name + ' ' + traceback.format_exc()[-500:]
CHATS = [('talk', ('18_08', 2.6), [('138_13', 0.0, 3.6, False), ('138_42', 0.0, 3.5, False), ('138_46', 0.0, 2.6, True)], 0.95, {}),
         ('talk_b', ('113_21', 0.2), [('138_33', 0.0, 6.4, False), ('138_46', 0.0, 2.6, False)], 0.95, dict(sway=0.6)),
         ('talk_c', ('111_28', 5.0), [('138_27', 0.0, 7.0, False), ('138_49', 0.0, 2.4, True)], 0.95, dict(sway=0.7)),
         ('talk_d', ('18_08', 4.0), [('138_14', 1.3, 3.5, False), ('138_16', 0.0, 2.4, False), ('138_41', 0.0, 2.5, True), ('138_13', 0.0, 3.6, True)], 1.0, {}),
         ('talk_e', ('111_28', 5.6), [('138_39', 0.0, 2.1, False), ('138_54', 1.5, 4.2, False), ('138_18', 0.0, 2.5, True), ('138_39', 2.8, 4.8, True)], 1.0, dict(sway=0.7)),
         ('talk_x', ('113_21', 0.6), [('18_11', 2.0, 6.0, False), ('19_11', 3.0, 7.0, False)], 1.0, dict(lean=5, sway=0.4)),
         ('hear', ('18_08', 2.6), [], 1.0, dict(secs=7.6)), ('hear_b', ('113_21', 0.2), [], 1.0, dict(secs=9.2, arms='idle-foldarms', sway=0.6)), ('hear_c', ('111_28', 5.0), [], 1.0, dict(secs=9.2, sway=0.8)), ('hear_d', ('77_02', 0.2), [], 1.0, dict(secs=6.4, sway=0.7))]
if __name__ == '__main__' and '--men' in sys.argv:
    import m2m
    T_ = [span_(n) + (MEN, MATCHF | MIRF) for n in WALKS] + [span_(n) + (MEN | RUN, MATCHF | MIRF) for n in RUNS] + [span_(n) + (MEN | WOMEN | OLD, MATCHF | MIRF | IDLEF, n.replace('@', '.')) for n in IDLES] + [span_(n) + (CASUAL, MATCHF | MIRF | IDLEF, 'f' + n.replace('@', '.')) for n in FIDGETS] + [span_(n) + (t, MATCHF | MIRF | IDLEF, n.replace('@', '.')) for n, t in IDLES_] + [span_(n) + (SIDE, MATCHF | MIRF) for n in SIDES] + [span_(n) + (t, MATCHF | MIRF) for n, t in STYLES]
    with Pool(4) as p: p.map(neutral, sorted({t[0].split('_')[0] for t in T_})); Rr = p.map(job, T_, chunksize=1); Hr = p.map(job_m, HAND, chunksize=4)
    with Pool(4) as p: Jr = p.map(hop, HOPS, chunksize=1) + p.map(climb, CLIMBS, chunksize=1); Cr = p.map(chat, CHATS, chunksize=1)
    for e, x in Rr + Hr + Jr + Cr:
        if x: print(x[-300:])
    HC = [{**e, 'name': 'm_' + e['name']} for e, x in Hr if e]
    mocap.FPS = 30; c = m2m.load('idle-subtle'); c.ground(3); E_ = [e if e['tags'] & RUN else slim(e) for e, x in Rr if e]; kk = [low('136_10', 0.1, 1.5), low('136_12', 0.9, 1.7)]; mocap.FPS = 30; write(E_ + quicker(E_) + stances(c, 'stand', MEN | OLD | HURT | SIDE | CASUAL | DRUNK | GUT, -0.2) + ducked(kk[0], 'duck', CROUCH) + ducked(kk[1], 'ducb', CROUCH) + HC + [e for e, x in Jr + Cr if e] + [e for e in old_clips() if e['name'] not in {e_['name'] for e_, x in Cr if e_}], OUT)
if __name__ == '__main__' and '--test' in sys.argv:
    k = sys.argv.index('--test'); MM = [x[2:] for x in sys.argv[k + 1:] if x.startswith('m:')]; T_ = [(x.split('@')[0], *(map(float, x.split('@')[1].split('-')) if '@' in x else (0, None)), MEN, MATCHF | MIRF) for x in sys.argv[k + 1:] if not x.startswith('m:')]
    subs = sorted({t[0].split('_')[0] for t in T_})
    with Pool(4) as p: p.map(neutral, subs); R = p.map(job, T_, chunksize=1) + p.map(job_m, MM, chunksize=4)
    for e, x in R:
        if x: print(x)
    write([e for e, x in R if e] + old_clips(), OUT)
