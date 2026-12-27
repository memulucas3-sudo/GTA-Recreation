"""Every animation in the game. `python3 anims.py [names]` writes build/people/anims.bin (all clips) and a stick-figure sheet."""
import sys, struct
from mocap import *
from multiprocessing import Pool
R_ = {}; ORDER = []
# Every performer wore the head markers a little differently, so each take carries its own constant tilt of the head.
# The average gaze goes back to this many degrees below the horizon, the neck shares the way from the chest, and the living movement stays.
LEVEL = dict(idle=3, idle_b=3, idle_f=2, idle_c=3, idle_old=11, walk=3, walk_f=3, walk_b=3, walk_c=4, walk_quick=2, walk_old=10, walk_drunk=11, walk_hurt=12, jog=2, run=2, sprint=2, back=2, left=2, right=2, crouch=3, sneak=4,
             talk=2, talk_b=3, talk_c=2, listen=3, wave=1, shrug=2, dance=2, dance_b=4, dance_c=1, wipe=16, sweep=24)
def level(c, down=3.0, keep=0.85):
    from scipy.spatial.transform import Rotation as RR
    h, n, j, ch = BI['head'], BI['neck'], BI['jaw'], BI['spine3']; mean = lambda G: (lambda u: u[0] @ u[2])(np.linalg.svd(G.mean(0))); mC, mN, mH = mean(c.G[:, ch]), mean(c.G[:, n]), mean(c.G[:, h]); jaw = np.swapaxes(c.G[:, h], 1, 2) @ c.G[:, j]
    aim = rx(down); mid = mC @ RR.from_rotvec(0.4 * RR.from_matrix(mC.T @ aim).as_rotvec()).as_matrix()
    for b, m, t in ((n, mN, mid), (h, mH, aim)): c.G[:, b] = t @ RR.from_rotvec(keep * RR.from_matrix(m.T @ c.G[:, b]).as_rotvec()).as_matrix()
    c.G[:, j] = c.G[:, h] @ jaw; return c
GAIT = ('walk', 'walk_f', 'walk_b', 'walk_c', 'walk_quick', 'walk_old', 'walk_drunk', 'walk_hurt', 'walk_phone', 'gutwalk', 'jog', 'run', 'sprint', 'back', 'left', 'right', 'sneak')
def anim(f):
    g = f
    if f.__name__ in LEVEL: g = lambda *a, _f=f: level(_f(*a), LEVEL[_f.__name__], 0.62 if _f.__name__.startswith('idle') else 0.85); g.__name__ = f.__name__
    if f.__name__ in GAIT: h = g; g = lambda *a, _h=h: phase(_h(*a)); g.__name__ = f.__name__
    R_[f.__name__] = g; ORDER.append(f.__name__); return g
def add_rot(c, d):
    """Extra local rotation per bone: {bone: (x, y, z) degrees}, applied in the parent's space (parents rest unrotated)."""
    L = c.local()
    for b, e in d.items(): L[:, BI[b]] = Rot.from_euler('xyz', e, degrees=True).as_matrix() @ L[:, BI[b]]
    k = Clip.of(L, c.P.copy()); k.speed, k.dir, k.loop, k.meta = c.speed, c.dir, c.loop, c.meta; return k
def pace(c, k): c.meta['pace'] = k; c.speed *= k; return c                       # plays k times faster than recorded
def still(c, lo, hi, t0, t1):
    k = loop(c, lo, hi, t0, t1, straight=False, tw=4.0); k.speed = 0.0; k.turn(-k.yaw().mean()); return k
def shot(n, a, b, k=1.0, root=True):
    """One-shot: seconds a..b of a capture; root=False keeps the hips over the starting point"""
    c = retarget(n, a, b); c.ground(3)
    if not root: c.P[:, [0, 2]] *= 0.25
    c.meta['pace'] = k; return c
# ------------------------------------------------------------------ standing
@anim
def idle(): return still(retarget('139_02'), 5.0, 7.4, 0.0, 7.7)
@anim
def idle_b(): return still(retarget('137_41', 28, 40), 4.0, 8.0, 0, 12)
@anim
def idle_f(): return still(add_rot(retarget('137_23', 17, 37), {}), 4.0, 9.0, 0, 20)
@anim
def idle_c(): return still(retarget('137_28', 15, 31), 3.0, 7.0, 0, 16)
@anim
def idle_old(): return add_rot(idle(), OLD)
OLD = {'spine1': (9, 0, 0), 'spine2': (9, 0, 0), 'spine3': (8, 0, 0), 'neck': (-4, 0, 0), 'head': (-14, 0, 0), 'uarm_l': (-14, 0, 0), 'uarm_r': (-14, 0, 0)}
# ------------------------------------------------------------------ getting around
@anim
def walk(): return loop(retarget('07_01'), .9, 1.4, vmin=.8)
@anim
def walk_f(): return loop(retarget('113_25'), .9, 1.5, vmin=.7)
@anim
def walk_b(): return loop(retarget('91_23'), .9, 1.6, vmin=.6)
@anim
def walk_c(): return loop(retarget('114_13'), .9, 1.4, vmin=.7)
@anim
def walk_quick(): return loop(retarget('91_17'), .7, 1.2, vmin=1.1)
@anim
def walk_old(): return pace(add_rot(loop(retarget('111_34'), .9, 1.6, vmin=.7), OLD), 0.8)
@anim
def walk_drunk(): return loop(retarget('91_09'), 1.6, 3.2, vmin=.3)
@anim
def walk_hurt(): a, b = loop(retarget('139_19'), .9, 1.8, vmin=.4), None; return add_rot(a, {'spine1': (-9, 0, 0), 'spine2': (-9, 0, 0), 'spine3': (-6, 0, 0)})
@anim
def jog(): return loop(retarget('35_17'), .55, .9, vmin=2.0)
@anim
def run(): return pace(loop(retarget('09_03'), .55, .9, vmin=3.0), 1.12)
@anim
def sprint(): return loop(retarget('127_03'), .5, .85, vmin=2.6)
@anim
def back(): return loop(retarget('143_39'), .8, 1.6, face='back', vmin=.4)
@anim
def left(): c = right(); return mirror(c)
@anim
def right(): c = retarget('141_33'); m = c.P[-1] - c.P[0]; k = loop(c, .8, 1.8, face='left' if m[0] > 0 else 'right', vmin=.3); return k if k.dir < 0 else mirror(k)
@anim
def crouch(): return still(retarget('140_06', 4, 28), 3.0, 6.0, 0, 24)
@anim
def sneak(): return loop(retarget('139_29'), 1.0, 2.0, vmin=.35)
@anim
def swim():
    c = loop(retarget('126_10', 1, 9), 1.0, 2.6, vmin=0, straight=False); c.turn(-c.yaw().mean()); c.P[:, 1] += J[0][1] - c.P[:, 1].mean() - 0.95; c.speed = 1.6; return c
@anim
def tread():
    p = Pose(); s = []
    for k in range(5):
        q = Pose(); a = k / 4 * 2 * np.pi; q.body(rx(10), rx(4), rx(-8)); q.P = J[0] + [0, -0.95 + 0.03 * np.sin(2 * a), 0]; ch = q.Q()[BI['spine3']]
        for sd, ph in (('l', 0), ('r', np.pi)): sx = 1 if sd == 'l' else -1; q.arm(sd, ch + [sx * (0.46 + 0.10 * np.sin(a)), 0.02 + 0.05 * np.cos(a), 0.30 + 0.06 * np.cos(a)], (0.5, -1, -0.4), (sx * 0.6, -0.1, 0.8), (-sx * 0.8, 0, 0.6), OPEN); q.leg(sd, q.P + [sx * 0.13, -0.72 + 0.06 * np.cos(a + ph), 0.22 * np.sin(a + ph)], pitch=-40)
        s.append((k * 0.4, q))
    return keys(s, True)
@anim
def jump(): return shot('16_05', 0.62, 1.42, 1.25, False)
@anim
def fall():
    s = []
    for k in range(5):
        a = k / 4 * 2 * np.pi; q = Pose(); q.body(rx(12), rx(6), rx(6)); q.P = J[0] + [0, 0.0, 0]; ch = q.Q()[BI['spine3']]
        for sd, ph in (('l', 0), ('r', 1.7)): sx = 1 if sd == 'l' else -1; q.arm(sd, ch + [sx * 0.55, 0.16 + 0.12 * np.sin(a + ph), 0.02 + 0.10 * np.cos(a + ph)], (0.3, -1, -0.5), (sx, 0.3, 0.2), (0, 0.2, 1), OPEN); q.leg(sd, q.P + [sx * 0.15, -0.76, 0.10 * np.sin(a + ph) - 0.08], pitch=-25)
        s.append((k * 0.22, q))
    return keys(s, True)
@anim
def land(): return shot('16_05', 1.62, 2.30, 1.2, False)
@anim
def leap(): c = shot('127_25', 0.42, 1.30, 1.0); c.P[:, [0, 2]] = 0; return c
@anim
def roll(): c = shot('127_23', 0.30, 1.95, 1.35); c.turn(-np.degrees(np.arctan2(*(c.P[-1] - c.P[0])[[0, 2]]))); d = c.P[-1, 2] - c.P[0, 2]; c.speed = float(d / (c.T / FPS)); c.P[:, 2] -= np.linspace(0, d, c.T); c.P[:, 0] = 0; return c
@anim
def vault():
    c = shot('127_27', 0.0, None); return c
@anim
def climb():
    """Hands on a ledge at chest height, body swings up and over (1.1 m)."""
    s = []; L = 1.15
    for t, py, pz, k, w in ((0.0, 0.0, 0.0, 0.0, 0.0), (0.22, -0.10, 0.06, 0.2, 1.0), (0.50, 0.42, 0.16, 0.9, 1.0), (0.78, 0.92, 0.40, 1.2, 0.9), (1.05, 1.10, 0.62, 0.8, 0.2), (1.30, 1.15, 0.74, 0.0, 0.0)):
        q = Pose(); q.body(rx(10 + 34 * w * (py > 0)), rx(8 + 26 * w), rx(-12)); q.P = J[0] + [0, py, pz]
        for sd in 'lr':
            sx = 1 if sd == 'l' else -1; ch = q.Q()[BI['uarm_' + sd]]; hold_ = np.array([sx * 0.22, L + 0.03, 0.42]); rest = ch + [sx * 0.10, -0.50, 0.10]; q.arm(sd, hold_ * w + rest * (1 - w), (0.8, -0.4, -0.5), (0, -0.15 * w - (1 - w), w + 0.1), (-sx, 0.1, 0.1), OPEN)
            up = (k if sd == 'r' else k * 0.55); q.leg(sd, [sx * 0.11, max(0.08 + py - 0.05 + 0.25 * up * (1.2 - up), 0.076) if py < 1.0 else L + 0.076, pz + 0.18 * up - 0.12 * w], pitch=-20 * w)
        s.append((t, q))
    return keys(s)
@anim
def ladder():
    """Opposite hand and foot hold a rung while the other pair reaches for the next one; 0.6 m of ladder a turn, the ladder 0.40 m in front."""
    s = []; T = 0.95; D = 0.60; N = 20; hold_ = 0.62; sm = lambda x: x * x * (3 - 2 * x)
    def at(u):                                               # height of a limb above its lowest hold, and how far it is off the rung
        u %= 1.0
        if u < hold_: return D * hold_ * (1 - u / hold_), 0.0
        w = (u - hold_) / (1 - hold_); return D * hold_ * sm(w), np.sin(np.pi * w)
    for k in range(N + 1):
        u = k / N; sw = np.sin(2 * np.pi * u); q = Pose(); q.body(rx(7) @ ry(4 * sw) @ rz(2.5 * sw), rx(10) @ ry(-6 * sw), rx(-16) @ ry(-3 * sw)); q.P = J[0] + [0.018 * sw, 0.012 * np.cos(4 * np.pi * u), -0.02]
        for sd, ph in (('l', 0.0), ('r', 0.5)):
            sx = 1 if sd == 'l' else -1; h, off = at(u + ph); q.arm(sd, [sx * 0.19, 1.34 + h, 0.33 - 0.07 * off], (0.8, -0.9, -0.5), (-sx * 0.15, 0.55, 0.8), (-sx, 0.1, 0.1), GRIP if off < 0.35 else OPEN)
            h, off = at(u + ph + 0.5); q.leg(sd, [sx * 0.13, 0.12 + h, 0.24 - 0.10 * off], (0.35, 0, 1), pitch=-4 - 10 * off, yaw=6)
        s.append((T * u, q))
    c = keys(s, True, True); c.speed = D / T; return c
# ------------------------------------------------------------------ people being people
@anim
def talk(): return still(retarget('19_08', 1.0, 8.2), 3.5, 6.8, 0, 7.2)
@anim
def talk_b(): return still(retarget('19_08', 10.5, 17.4), 3.5, 6.6, 0, 6.9)
@anim
def talk_c(): return still(retarget('18_08', 8.0, 16.0), 4.0, 7.5, 0, 8.0)
@anim
def listen(): return still(retarget('18_08', 0.5, 8.5), 3.0, 7.0, 0, 8.0)
@anim
def wave(): return shot('141_16', 0.0, 4.4, 1.2, False)
@anim
def shrug(): return shot('141_21', 0.8, 3.4, 1.1, False)
@anim
def point():
    b = Pose.at(idle(), 0); q = b.copy(); q.body(chest=ry(14), head=ry(24)); Q = q.Q(); q.arm('r', Q[BI['uarm_r']] + [-0.18, 0.02, 0.50], (0.2, -1, 0), (-0.3, 0.05, 1), (0, 1, 0), dict(FIST, index1=4, index2=4)); r = q.copy(); return keys([(0, b), (0.35, q), (1.3, r), (1.75, b)])
def phone_arm(c, side='l'):
    """Phone at the ear on top of any clip"""
    d = c.copy()
    for i in range(c.T):
        p = Pose.at(c, i); Q = p.Q(); h = BI['head']; sx = 1 if side == 'l' else -1; H = p.G[h]; ear = Q[h] + H @ np.array([sx * 0.128, 0.028, 0.045]); p.arm(side, ear + H @ np.array([sx * 0.018, -0.105, 0.035]), (0.7, -1, 0.35), H @ np.array([-sx * 0.08, 0.97, -0.16]), H @ np.array([sx * 0.25, -0.12, -1.0]), dict(index1=22, index2=30, grip1=30, grip2=38, thumb=10)); d.G[i] = p.G
    return d
@anim
def phone(): return phone_arm(add_rot(level(still(retarget('18_08', 0.5, 8.5), 3.0, 7.0, 0, 8.0), 1), {'head': (6, 0, -5)}))
@anim
def walk_phone(): return phone_arm(walk_c())
@anim
def text():
    c = idle(); d = c.copy()
    for i in range(c.T):
        p = Pose.at(c, i); p.body(head=p.G[BI['spine3']] @ rx(26)); Q = p.Q(); ch = Q[BI['spine3']]
        for s in 'lr': sx = 1 if s == 'l' else -1; p.arm(s, ch + [sx * 0.075, -0.06, 0.33], (0.8, -1, -0.2), (-sx * 0.45, 0.55, 0.7), (sx * 0.2, 0.75, -0.6), GRIP)
        d.G[i] = p.G
    return d
@anim
def drink(): return shot('79_38', 0.7, 4.0, 1.0, False)
@anim
def scared(): return still(retarget('79_73', 3.0, 6.0), 1.2, 2.8, 0, 3.0)
@anim
def cower():
    q = Pose(); q.P = J[0] + [0, -0.56, -0.06]; q.body(rx(30), rx(62), rx(66)); Q = q.Q(); [q.leg(s, [(0.13 if s == 'l' else -0.13), 0.11, (0.10 if s == 'l' else -0.06)], pitch=-18) for s in 'lr']; h = q.Q()[BI['head']]
    for s in 'lr': sx = 1 if s == 'l' else -1; q.arm(s, h + [sx * 0.09, 0.10, -0.03], (0.8, -0.6, 0.6), (-sx * 0.5, 0.25, -0.75), (0, 0.6, 0.6), OPEN)
    return hold(q, 1.3, 2.2)
@anim
def handsup():
    q = Pose.at(idle(), 0); Q = q.Q(); [q.arm(s, Q[BI['uarm_' + s]] + [(0.17 if s == 'l' else -0.17), 0.36, 0.12], (0.8, -0.5, 0.0), (0.05 if s == 'l' else -0.05, 1, 0), (-1 if s == 'l' else 1, 0, 0.1), OPEN) for s in 'lr']; return hold(q, 1.6, 1.6)
@anim
def cuffed():
    q = Pose.at(idle(), 0); q.body(chest=rx(8), head=rx(16)); Q = q.Q(); [q.arm(s, Q[0] + [(0.05 if s == 'l' else -0.05), 0.02, -0.20], (0.9, 0, -0.6), (-0.5 if s == 'l' else 0.5, -0.8, 0), (0, 0, -1), FIST) for s in 'lr']; return hold(q, 2.4)
def seat(q, H=0.45, knee=0.36, gap=0.14, lean=0, foot=0.0):
    """Hips on a seat H metres high, soles on the floor"""
    q.P = np.array([0, H + 0.075, 0.0]); q.G[0] = rx(lean); [q.leg(s, [(gap if s == 'l' else -gap), 0.076, knee + (foot if s == 'l' else -foot)]) for s in 'lr']; return q
@anim
def sit():
    q = Pose(); q.body(rx(-8), rx(4), rx(2)); seat(q, 0.45, 0.42, 0.15, -8, 0.04); Q = q.Q(); [q.arm(s, (Q[BI['thigh_' + s]] + Q[BI['calf_' + s]]) / 2 + [(-0.02 if s == 'l' else 0.02), 0.095, 0.05], (0.7, -0.6, -0.8), (-0.25 if s == 'l' else 0.25, -0.15, 1), (-0.9 if s == 'l' else 0.9, 0, 0), RELAX) for s in 'lr']; return hold(q, 3.0, 1.2)
@anim
def sit_b():
    q = Pose(); q.body(rx(-4), rx(30), rx(6)); seat(q, 0.45, 0.36, 0.20, -4); Q = q.Q(); [q.arm(s, [(0.05 if s == 'l' else -0.05), 0.60, 0.50], (0.9, -0.4, 0.1), (-0.5 if s == 'l' else 0.5, -0.5, 0.7), (-0.4 if s == 'l' else 0.4, 0.6, 0.2), dict(RELAX, grip1=40)) for s in 'lr']; return hold(q, 3.4, 1.2)
@anim
def sit_phone(): c = sit(); return phone_arm(c)
@anim
def dance(): return still(retarget('113_04', 0.5, 7.0), 2.5, 5.8, 0, 6.5)
@anim
def dance_b(): return still(retarget('111_05', 1.0, 7.6), 2.0, 5.5, 0, 6.6)
@anim
def dance_c(): return still(retarget('141_12', 1.2, 8.6), 1.5, 5.0, 0, 7.4)
@anim
def sweep(): return still(retarget('143_28', 1.6, 7.6), 1.5, 4.5, 0, 6.0)
@anim
def wipe(): return still(retarget('143_26', 2.2, 8.6), 1.5, 4.5, 0, 6.4)
@anim
def fix(): return still(retarget('62_10', 2.4, 13.5), 3.0, 7.0, 0, 11)
@anim
def fix_b(): return still(retarget('62_07', 2.4, 6.4), 1.2, 3.5, 0, 4.0)
@anim
def stretch(): return shot('143_30', 1.0, 6.0, 1.1, False)
@anim
def lean():
    q = Pose.at(idle(), 0); q.body(rx(-9), rx(-9), rx(2)); q.P = J[0] + [0, -0.035, -0.13]; q.leg('l', [0.10, 0.076, 0.14], yaw=6); q.leg('r', [-0.12, 0.28, -0.20], pitch=-34); Q = q.Q(); ch = Q[BI['spine3']]; q.arm('l', ch + [-0.12, -0.03, 0.26], (1, -0.7, 0), (-1, 0.12, 0.1), (0, 0.7, 0.7), RELAX); q.arm('r', ch + [0.10, -0.08, 0.25], (1, -0.7, 0), (1, 0.05, -0.1), (0, 0.8, 0.5), RELAX); return hold(q, 3.4, 1.0)
# ------------------------------------------------------------------ fighting
def guard(tw=-24, crouch_=0.05, lean=8):
    q = Pose(); q.P = J[0] + [0, -crouch_, 0]; q.body(ry(tw), ry(tw) @ rx(lean), rx(6)); q.leg('l', [0.13, 0.076, 0.20], yaw=8); q.leg('r', [-0.15, 0.080, -0.20], yaw=32, pitch=0); Q = q.Q(); n = Q[BI['neck']]; q.arm('l', n + [0.10, -0.06, 0.36], (0.5, -1, 0.2), (-0.35, 0.75, 0.55), (0.2, 0.4, -0.7), FIST); q.arm('r', n + [-0.09, -0.09, 0.22], (0.6, -1, 0.1), (0.35, 0.8, 0.45), (-0.1, 0.4, -0.7), FIST); return q
@anim
def fight(): return hold(guard(), 0.9, 2.6)
def bout(take, a, b, hit, side, tip='hand', k=1.0, m=False, root=True, down=0.0):
    """A blow cut out of a sparring capture: seconds a..b, `hit` = when it lands. Turned so that it lands straight ahead; the travel of the hips goes along as root motion."""
    c = retarget(take, a, b, raw=True); t = BI[tip + '_' + side]; i = int(round((hit - a) * FPS)); Q = c.joints(); d = Q[i, t] - Q[i, 0]; c.turn(-np.degrees(np.arctan2(d[0], d[2]))); c.center(0); [fingers(c, s, FIST) for s in 'lr']; c.ground(3)
    f = c.joints(); f = f[:, t, 2] - f[:, 0, 2]; lo = max(0, i - 5); j = lo + int(np.argmax(f[lo:i + 6])); c = mirror(c) if m else c; c.meta.update(pace=k, hit=round(j / FPS / k, 3), reach=round(float(f[j]), 2), root=root); return c
@anim
def fight(): c = loop(retarget('14_01', 3.0, 5.0, raw=True), 0.9, 1.7, face='keep', straight=False, tw=4.0); c.turn(-34 - c.yaw().mean()); c.speed = 0.0; c.P[:, [0, 2]] *= 0.6; [fingers(c, s, FIST) for s in 'lr']; return c
@anim
def jab(): return bout('17_10', 13.17, 13.72, 13.43, 'l', k=1.1)
@anim
def cross(): return bout('14_01', 21.45, 22.05, 21.77, 'r', k=1.12)
@anim
def jab_b(): return bout('14_02', 31.22, 31.70, 31.47, 'l', k=1.05)
@anim
def cross_b(): return bout('14_02', 31.56, 32.12, 31.8, 'r', k=1.08)
@anim
def hook(): return bout('17_10', 6.82, 7.45, 7.08, 'l', k=1.05)
@anim
def body_r(): return bout('13_17', 19.76, 20.24, 20.0, 'r', k=1.05)
@anim
def body_l(): return bout('13_17', 20.18, 20.66, 20.43, 'l', k=1.05)
@anim
def uppercut(): return bout('13_17', 10.75, 11.42, 11.03, 'r', k=1.1)
@anim
def haymaker(): return bout('17_10', 17.66, 18.62, 18.05, 'r', k=1.12)
@anim
def kick(): return bout('86_06', 26.68, 27.62, 27.17, 'r', 'foot', k=1.12)
@anim
def punt(): return bout('74_05', 1.12, 2.15, 1.55, 'r', 'foot', k=1.15)
@anim
def knee(): return bout('86_06', 51.95, 52.75, 52.23, 'r', 'calf', k=1.15)
@anim
def hammer(): return bout('86_06', 49.55, 50.75, 50.13, 'r', k=1.2)
@anim
def stomp():
    """Heel straight down on somebody lying in front"""
    g = guard(-14, 0.03, 6); base = Pose.at(idle(), 0)
    PY, PZ = ch((0, -.03), (.20, .015), (.36, .03), (.47, -.085), (.60, -.09), (1.0, -.03)), ch((0, 0), (.22, -.02), (.36, .02), (.47, .15), (.60, .16), (1.0, .06)); L = ch((0, 6), (.25, -4), (.38, 4), (.47, 30), (.60, 32), (1.0, 7)); K = ch((0, .0), (.30, 1.0), (.37, 1.0), (.47, 0.0), (1.0, 0.0)); T_ = ch((0, -14), (.3, -4), (.47, 8), (1.0, -14)); HX = ch((0, 0.0), (.32, 1.0), (.47, .2), (1.0, 0.0))
    def f(t):
        q = Pose(); q.P = J[0] + [0.03 * K(t), PY(t), PZ(t)]; q.body(ypr((T_(t) * .5, L(t) * .25, 0)), ypr((T_(t), L(t), 0)), ypr((T_(t) * .3, L(t) * .6 + 14 * (t > .3) * sm(.3, .47, t), 0))); q.leg('l', [0.11, 0.076, -0.02], yaw=10); k = K(t); z = ch((0, -.20), (.30, .26), (.37, .30), (.47, .44), (.62, .44), (.86, -.12), (1.0, -.20))(t); y = 0.076 + .52 * k + (0.10 * np.sin(np.pi * np.clip((t - .62) / .30, 0, 1)) if t > .62 else 0); q.leg('r', [-0.11, y, z], (-.25, 0, 1), pitch=10 * k - 4, yaw=16); Q = q.Q(); C = q.G[BI['spine3']]
        for s in 'lr': sx = 1 if s == 'l' else -1; h = HX(t); q.arm(s, Q[BI['uarm_' + s]] + C @ np.array([sx * (.16 + .20 * h), -.30 + .16 * h, .20 - .16 * h]), (0.8, -0.6, -0.5), (sx * .2, 0.1 - .2 * h, 1), (-sx * .8, .5, 0), FIST)
        return q
    c = puppet(1.0, f); c.meta.update(pace=1.12, hit=round(.47 / 1.12, 3), reach=0.44, root=True); return c
@anim
def block(): q = guard(crouch_=0.09, lean=16); n = q.Q()[BI['neck']]; q.arm('l', n + [0.07, 0.06, 0.24], (0.6, -1, 0.3), (-0.1, 1, 0.0), (0.3, 0, -1), FIST); q.arm('r', n + [-0.07, 0.06, 0.24], (0.6, -1, 0.3), (0.1, 1, 0.0), (-0.3, 0, -1), FIST); return hold(q, 0.9, 2.0)
def reel(T, py, px, pz, pel, chest, head, L, R, arms, k=1.0, root=True):
    """A body thrown about by a blow. Channels of the hips, trunk and head, planted steps, and hands given in the frame of the chest."""
    def f(t):
        q = Pose(); q.P = J[0] + [px(t), py(t), pz(t)]; q.body(ypr(pel(t)), ypr(chest(t)), ypr(head(t)))
        for s, F in (('l', L), ('r', R)): p, up, roll = F(t); q.leg(s, [p[0], 0.076 + up, p[1]], pitch=roll, yaw=p[2])
        Q = q.Q(); C = q.G[BI['spine3']]
        for s in 'lr': sx = 1 if s == 'l' else -1; v = arms(t, s); q.arm(s, Q[BI['uarm_' + s]] + C @ (np.array(v[:3]) * [sx, 1, 1]), (0.8, -0.7, -0.5), C @ np.array([sx * v[3], v[4], v[5]]), C @ np.array([-sx * .6, .5, .5]), RELAX)
        return q
    c = puppet(T, f); c.meta.update(pace=k, root=root); return c
def _arms(*k): f = ch(*k); return lambda t, s: f(t)
REST_ = (.10, -.50, .10, .0, -1, .25)
@anim
def hit_f():
    """Fist in the face: the head goes first, the shoulders follow, one step back"""
    return reel(.80, ch((0, -.01), (.12, -.05), (.34, -.075), (.80, -.01)), ch((0, 0), (.3, -.03), (.8, -.02)), ch((0, 0), (.10, -.03), (.32, -.20), (.55, -.27), (.80, -.28)), ch((0, (0, 0, 0)), (.12, (6, -8, 0)), (.35, (14, -4, 0)), (.8, (0, 0, 0))), ch((0, (0, 4, 0)), (.13, (18, -20, 5)), (.36, (12, -6, 3)), (.55, (3, 12, 0)), (.8, (0, 5, 0))), ch((0, (0, 0, 0)), (.07, (30, -38, 12)), (.20, (26, -30, 9)), (.45, (6, 20, 2)), (.8, (0, 4, 0))), Foot(.11, .06, 6, (.34, .56, .12, -.20, 8)), Foot(-.12, -.06, 14, (.06, .30, -.15, -.38, 24)), _arms((0, REST_), (.14, (.34, -.32, .18, .3, -.4, .8)), (.34, (.26, -.26, .30, .0, .2, 1)), (.8, REST_)))
@anim
def hit_l():
    """Hooked on the left cheek: spun round to the right"""
    return reel(.86, ch((0, -.01), (.15, -.06), (.38, -.09), (.86, -.01)), ch((0, 0), (.14, -.05), (.40, -.17), (.86, -.20)), ch((0, 0), (.3, -.08), (.86, -.12)), ch((0, (0, 0, 0)), (.16, (-22, 0, 4)), (.42, (-34, 4, 0)), (.86, (0, 0, 0))), ch((0, (0, 4, 0)), (.14, (-40, 4, 14)), (.36, (-52, 16, 10)), (.62, (-18, 12, 0)), (.86, (0, 5, 0))), ch((0, (0, 0, 0)), (.07, (-52, -8, 26)), (.18, (-72, 4, 22)), (.5, (-30, 20, 5)), (.86, (0, 4, 0))), Foot(.11, .06, 6, (.36, .62, -.06, -.02, 4)), Foot(-.12, -.06, 14, (.05, .32, -.38, -.16, 30)), _arms((0, REST_), (.15, (.42, -.24, .10, .5, -.2, .6)), (.38, (.30, -.30, .24, .1, .0, 1)), (.86, REST_)))
@anim
def hit_r(): return mirror_meta(hit_l())
def mirror_meta(c): d = mirror(c); d.meta = dict(c.meta); return d
@anim
def hit_g():
    """Fist in the stomach: folds up over it, arms round the belly, half a step back"""
    return reel(1.15, ch((0, -.01), (.12, -.03), (.34, -.17), (.70, -.15), (1.15, -.02)), ch((0, 0), (1.15, 0)), ch((0, 0), (.10, -.05), (.30, -.24), (.6, -.27), (1.15, -.26)), ch((0, (0, 0, 0)), (.12, (0, 16, 0)), (.34, (4, 26, 0)), (.72, (4, 22, 0)), (1.15, (0, 2, 0))), ch((0, (0, 4, 0)), (.12, (0, 34, 0)), (.34, (6, 64, 3)), (.72, (4, 52, 0)), (1.15, (0, 8, 0))), ch((0, (0, 0, 0)), (.10, (0, 8, 0)), (.34, (4, 58, 0)), (.72, (0, 30, 0)), (1.15, (0, 4, 0))), Foot(.11, .06, 6, (.30, .52, .15, -.10, 10)), Foot(-.12, -.06, 14, (.05, .28, -.17, -.32, 24)), _arms((0, REST_), (.14, (.10, -.42, .30, -.6, -.3, .5)), (.32, (-.02, -.44, .20, -1, -.1, .1)), (.80, (-.02, -.44, .20, -1, -.1, .1)), (1.15, REST_)))
@anim
def hit_b():
    """Struck from behind: pitched forward, catches it with a long step"""
    return reel(.90, ch((0, -.01), (.14, -.05), (.36, -.13), (.90, -.01)), ch((0, 0), (.9, .01)), ch((0, 0), (.10, .07), (.34, .36), (.60, .46), (.9, .48)), ch((0, (0, 0, 0)), (.14, (0, 8, 0)), (.36, (0, 14, 0)), (.9, (0, 0, 0))), ch((0, (0, 4, 0)), (.10, (0, -8, 0)), (.32, (4, 44, 0)), (.60, (0, 22, 0)), (.9, (0, 5, 0))), ch((0, (0, 0, 0)), (.07, (0, -30, 0)), (.30, (0, 34, 0)), (.60, (0, 6, 0)), (.9, (0, 3, 0))), Foot(.11, .06, 6, (.05, .32, .13, .58, 6, .14)), Foot(-.12, -.06, 14, (.36, .66, -.12, .42, 12)), _arms((0, REST_), (.14, (.30, -.34, -.22, .3, -.6, -.6)), (.36, (.22, -.36, .34, .1, -.3, 1)), (.9, REST_)))
@anim
def stagger():
    """Reeling back over several steps after a heavy blow, just about staying up"""
    return reel(1.75, ch((0, -.01), (.16, -.06), (.50, -.13), (.95, -.11), (1.35, -.08), (1.75, -.04)), ch((0, 0), (.4, .05), (.8, -.07), (1.2, .03), (1.75, 0)), ch((0, 0), (.10, -.07), (.40, -.42), (.80, -.86), (1.2, -1.12), (1.75, -1.18)), ch((0, (0, 0, 0)), (.14, (10, -10, 0)), (.50, (-12, 4, 4)), (.95, (12, 6, -4)), (1.75, (0, 0, 0))), ch((0, (0, 4, 0)), (.14, (22, -26, 6)), (.42, (6, 2, 8)), (.80, (-14, 26, -8)), (1.25, (10, 24, 6)), (1.75, (0, 10, 0))), ch((0, (0, 0, 0)), (.07, (30, -44, 12)), (.22, (22, -32, 14)), (.60, (-4, 30, -6)), (1.1, (-8, 36, 8)), (1.75, (0, 14, 0))), Foot(.11, .06, 6, (.28, .52, .20, -.62, 14, .10), (.86, 1.10, .13, -1.16, 8, .08)), Foot(-.12, -.06, 14, (.05, .27, -.16, -.46, 24, .10), (.56, .82, -.22, -.98, 22, .10), (1.18, 1.42, -.14, -1.30, 22, .06)), _arms((0, REST_), (.16, (.46, -.16, .12, .6, .1, .6)), (.45, (.50, -.10, .02, .9, .2, .1)), (.85, (.34, -.30, .22, .3, -.2, .8)), (1.25, (.38, -.26, .14, .5, -.2, .6)), (1.75, REST_)))
@anim
def stun():
    """Out on their feet: swaying, chin on the chest, arms hanging. Open to one last blow"""
    a = 2 * np.pi / 2.6; w = lambda t, n=1, ph=0.0: np.sin(n * a * t + ph)
    c = reel(2.6, lambda t: -.085 + .02 * w(t, 2), lambda t: .065 * w(t), lambda t: .04 * w(t, 1, 1.4) + .02 * w(t, 2, .3), lambda t: (6 * w(t, 1, .8), 6 + 3 * w(t, 2, 1), 4 * w(t, 1, .4)), lambda t: (12 * w(t, 1, .3), 26 + 7 * w(t, 1, 2.2), 8 * w(t, 1, -.4)), lambda t: (16 * w(t, 1, -.4), 46 + 10 * w(t, 1, 1.4), 14 * w(t, 1, -1.0)), Foot(.17, .05, 14), Foot(-.18, -.07, 22), lambda t, s: (.10 + .03 * w(t, 1, 1), -.50, .06 + .10 * w(t, 1, -1.2), .0, -1, .3), root=False); c.loop = True; return c
@anim
def gutwalk(): return loop(retarget('91_26'), 1.2, 2.6, vmin=.2)
@anim
def crawl():
    """Shot or beaten to the ground: drags the body along on the forearms"""
    T = 1.7; V = 0.40; a = 2 * np.pi
    def f(t):
        u = t / T; w = np.sin(a * u); q = Pose(); q.P = np.array([.02 * w, .17 + .012 * np.sin(2 * a * u), 0.0]); q.body(ypr((7 * w, 84, 0)) @ ry(6 * w), ypr((-9 * w, 66, 0)) @ ry(-8 * w), ypr((-6 * w, 34 + 8 * np.sin(2 * a * u), 6 * w)))
        for s, ph in (('l', 0.0), ('r', .5)):
            sx = 1 if s == 'l' else -1; k = (u + ph) % 1.0; S = q.Q()[BI['uarm_' + s]]
            if k < .62: z = .50 - V * T * k; y = .045
            else: m = (k - .62) / .38; e = m * m * (3 - 2 * m); z = .50 - V * T * .62 * (1 - e); y = .045 + .11 * np.sin(np.pi * m)
            q.arm(s, [sx * (.20 + .05 * np.sin(np.pi * k)), y, S[2] + z - .10], (1, .10, -.5), (-sx * .25, -.05, 1), (-sx * .9, .1, -.2), RELAX)
            k = (u + ph + .5) % 1.0; d = .5 + .5 * np.sin(a * k); hip = q.Q()[BI['thigh_' + s]]; q.leg(s, [hip[0] + sx * (.04 + .12 * d), .06, hip[2] - .80 + .24 * d], (1, -.05, .5), pitch=0); [q.G.__setitem__(BI[n + '_' + s], q.G[BI['calf_' + s]] @ rx(-42)) for n in ('foot', 'toe')]
        return q
    c = puppet(T, f, True); c.speed = V; return c
def flat():
    """Level on the back, feet towards +z"""
    q = Pose(); q.G[0] = rx(-90); q.P = np.array([0, .115, 0]); q.body(rx(-90), rx(-86), rx(-74)); [q.leg(s, q.Q()[BI['thigh_' + s]] * [1, 0, 1] + [(.06 if s == 'l' else -.10), .075, .80], (.4, 1, 0)) for s in 'lr']; return q
@anim
def lie_hurt():
    """On the back, holding the wound, knees drawing up and letting go"""
    b = flat(); a = 2 * np.pi / 3.2
    def f(t):
        q = b.copy(); w = np.sin(a * t); v = np.sin(2 * a * t + .6); q.body(ry(0) @ rx(-90) @ ry(7 * w), rx(-84 + 4 * v) @ ry(13 * w), rx(-66 + 8 * v) @ ry(30 * w)); Q = q.Q()
        for s, ph in (('l', 0.0), ('r', 1.7)): sx = 1 if s == 'l' else -1; u = .5 + .5 * np.sin(a * t + ph); hip = Q[BI['thigh_' + s]]; q.leg(s, [hip[0] + sx * .07, .075, hip[2] + .78 - .34 * u], (.30, 1, 0), pitch=6)
        Q = q.Q(); C = q.G[BI['spine2']]; m = Q[BI['spine2']] + C @ np.array([.02, -.06, .13])
        for s in 'lr': sx = 1 if s == 'l' else -1; q.arm(s, m + C @ np.array([sx * .055, .03 * sx, .02]), (1, .35, -.3), C @ np.array([-sx, -.15, -.1]), C @ np.array([0, 1, 0]), RELAX)
        return q
    return puppet(3.2, f, True)
@anim
def up_back(): return shot('139_18', 1.3, 4.9, 1.7)
@anim
def up_front(): return shot('140_01', 1.4, 4.9, 1.7)
@anim
def lie_back(): c = shot('139_18', 1.2, 1.4); return hold(Pose.at(c, 0), 2.0, 0.6)
@anim
def shove(): 
    b = Pose.at(idle(), 0); w = guard(-6, 0.05, 2); Q = w.Q(); n = Q[BI['neck']]; [w.arm(s, n + [(0.15 if s == 'l' else -0.15), -0.16, 0.18], (0.9, -0.6, -0.4), (0, 0.9, 0.4), (-0.9 if s == 'l' else 0.9, 0, 0), OPEN) for s in 'lr']; h = guard(-2, 0.09, 24).move([0, 0, 0.12]); n = h.Q()[BI['neck']]; [h.arm(s, n + [(0.12 if s == 'l' else -0.12), -0.13, 0.54], (0.7, -0.8, 0), (0, 0.85, 0.5), (-0.9 if s == 'l' else 0.9, 0, 0), OPEN) for s in 'lr']; return keys([(0, b), (0.14, w), (0.27, h), (0.36, h), (0.72, b)])
# ------------------------------------------------------------------ weapons: the right hand's grip points along the barrel
def stance(pitch=0.0, tw=-22, crouch_=0.04):
    q = Pose(); q.P = J[0] + [0, -crouch_, 0]; k = pitch * 0.45; q.body(ry(tw * 0.6), ry(tw) @ rx(5 - k), rx(4 - pitch * 0.85)); q.leg('l', [0.14, 0.076, 0.16], yaw=10); q.leg('r', [-0.15, 0.076, -0.16], yaw=34); return q
def gun_hands(q, pitch, reach=0.50, drop=-0.045, two=True, x=-0.01):
    d = rx(-pitch) @ Z_; u = rx(-pitch) @ Y; e = q.Q()[BI['head']] + [0, 0.045, 0.03]; w = e + d * reach + u * drop + X * x; q.arm('r', w, (0.55, -1, 0.0), d, u, GRIP)
    if two: q.arm('l', w + d * 0.012 + X * 0.045 - u * 0.036, (0.7, -1, 0.05), d * 0.75 - X * 0.62 + u * 0.05, u * 0.9 + X * 0.1, dict(index1=52, index2=50, grip1=56, grip2=56, thumb=10))
    return q
def cup(q, at, d, u, handle=False):
    """Left palm at a point of a long gun: from below round the fore-end, or round an upright handle"""
    f = nz(d * 0.80 - X * 0.60) if handle else nz(-X * 0.80 + d * 0.45 + u * 0.30); t = u if handle else nz(d * 0.85 + X * 0.35); t = nz(t - f * (t @ f)); n = np.cross(f, t); return q.arm('l', at - f * 0.080 - n * 0.026, (0.55, -1, 0.0), f, t, dict(index1=46, index2=44, grip1=52, grip2=50, thumb=12))
def rifle_hands(q, pitch, back_=0.165):
    d = rx(-pitch) @ Z_; u = rx(-pitch) @ Y; q.body(head=rx(8 - pitch * 0.85) @ rz(-13)); e = q.Q()[BI['head']] + [0, 0.045, 0.03]; w = e + d * back_ - u * 0.140 - X * 0.098; q.arm('r', w, (0.95, -0.75, -0.2), d, u, GRIP); return cup(q, w + d * 0.37 + X * 0.026, d, u)
def tube_hands(q, pitch, back_=0.10):
    d = rx(-pitch) @ Z_; u = rx(-pitch) @ Y; e = q.Q()[BI['head']] + [0, 0.045, 0.03]; w = e + d * back_ - u * 0.215 - X * 0.190; q.arm('r', w, (0.9, -0.9, -0.2), d, u, GRIP); return cup(q, w + d * 0.33 + X * 0.026, d, u, True)
@anim
def aim(): return hold(gun_hands(stance(0), 0), 1.6, 0.6)
@anim
def raim(): return hold(rifle_hands(stance(0, -38), 0), 1.6, 0.6)
@anim
def aimp():
    """Pitch sweep, seeked by the game: 0 s = 55 degrees down, 0.5 level, 1.0 = 55 up"""
    return keys([(0.25 * i, gun_hands(stance(p), p)) for i, p in enumerate((-55, -27.5, 0, 27.5, 55))], lin=True)
@anim
def raimp(): return keys([(0.25 * i, rifle_hands(stance(p, -38), p)) for i, p in enumerate((-55, -27.5, 0, 27.5, 55))], lin=True)
@anim
def tubep(): return keys([(0.25 * i, tube_hands(stance(p, -30), p)) for i, p in enumerate((-55, -27.5, 0, 27.5, 55))], lin=True)
@anim
def carry():
    """Long gun held low across the body while moving"""
    q = Pose.at(idle(), 0); q.body(chest=ry(-12) @ rx(4), head=np.eye(3)); ch = q.Q()[BI['spine3']]; d = nz(np.array([0.80, -0.42, 0.42])); u = nz(np.array([0.35, 0.90, 0.2])); w = ch + [-0.16, -0.20, 0.23]; q.arm('r', w, (0.9, -0.8, -0.5), d, u, GRIP); q.arm('l', w + d * 0.30 + [0.0, -0.02, 0.03], (0.8, -1, -0.2), (-0.5, 0.35, 0.6), d, GRIP); return hold(q, 1.8, 0.8)
@anim
def shoot(): a = gun_hands(stance(0), 0); b = gun_hands(stance(0), 7, 0.465, -0.02); return keys([(0, a), (0.04, b), (0.20, a)])
@anim
def rshoot(): a = rifle_hands(stance(0, -38), 0); b = rifle_hands(stance(0, -38), 2.5, 0.145); return keys([(0, a), (0.035, b), (0.14, a)])
@anim
def reload():
    a = gun_hands(stance(0), 0); q = stance(-8); e = q.Q()[BI['head']]; w = e + [-0.05, -0.20, 0.33]; q.arm('r', w, (0.8, -1, 0), (0.25, 0.35, 0.9), (0.35, 0.9, -0.2), GRIP); p1 = q.copy().arm('l', e + [0.16, -0.62, 0.12], (0.6, -0.6, -0.8), (0, -0.9, 0.3), (0, 0.2, 1), GRIP); p2 = q.copy().arm('l', w + [0.045, -0.12, 0.03], (0.6, -1, 0), (-0.7, 0.6, 0.3), (0.2, 0.2, 0.9), GRIP); p3 = q.copy().arm('l', w + [0.04, -0.05, 0.03], (0.6, -1, 0), (-0.7, 0.6, 0.3), (0.2, 0.2, 0.9), GRIP); p4 = q.copy().arm('l', w + [0.03, 0.07, 0.05], (0.9, -0.6, 0), (-0.9, -0.1, 0.1), (0, 0.4, 0.9), GRIP); p5 = q.copy().arm('l', w + [0.03, 0.07, -0.05], (0.9, -0.6, 0), (-0.9, -0.1, 0.1), (0, 0.4, 0.9), GRIP); return keys([(0, a), (0.25, p2), (0.5, p1), (0.7, p1), (0.95, p2), (1.08, p3), (1.2, p4), (1.32, p5), (1.6, a)])
@anim
def rreload():
    a = rifle_hands(stance(0, -38), 0); q = stance(-10, -20); e = q.Q()[BI['head']]; w = e + [-0.13, -0.24, 0.20]; d = nz(np.array([0.30, 0.18, 0.92])); q.arm('r', w, (0.9, -0.8, -0.3), d, (0.35, 0.92, -0.2), GRIP); m = w + d * 0.17 - [0, 0.10, 0]; mk = lambda t, dd=(-0.6, 0.7, 0.3), l=(0.2, 0.1, 0.95): q.copy().arm('l', t, (0.7, -1, 0), dd, l, GRIP); return keys([(0, a), (0.28, mk(m)), (0.45, mk(m - [0, 0.12, 0])), (0.72, mk(e + [0.17, -0.62, 0.10], (0, -0.9, 0.3))), (0.92, mk(e + [0.17, -0.62, 0.10], (0, -0.9, 0.3))), (1.25, mk(m - [0, 0.10, 0])), (1.40, mk(m)), (1.62, mk(w + d * 0.12 + [0.05, 0.06, 0], (-0.9, 0, 0.2))), (1.74, mk(w + d * 0.02 + [0.05, 0.06, 0], (-0.9, 0, 0.2))), (2.05, a)])
def armed(c, ax, two=True, sweet=0.46):
    """Puts a bat or a bar into the hands of a recorded movement: ax(seconds) = where it points; the left hand follows just below the right one"""
    def f(t):
        i = min(int(round(t * FPS)), c.T - 1); q = Pose.at(c, i); Q = q.Q(); w = Q[BI['hand_r']].copy(); u = nz(ax(t))
        for s, o in (('r', 0.0), ('l', -0.09)):
            if s == 'l' and not two: continue
            S, E = Q[BI['uarm_' + s]], Q[BI['farm_' + s]]; g = w + u * o; e = nz(g - E); q.arm(s, g, (E - (S + g) / 2) * [1 if s == 'l' else -1, 1, 1], nz(e - u * (e @ u)), u, FIST)
        return q
    k = puppet((c.T - 1) / FPS, f); k.meta.update(c.meta); k.loop = c.loop
    if c.meta.get('hit'): i = int(round(c.meta['hit'] * c.meta['pace'] * FPS)); tip = k.joints()[i, BI['hand_r']] + nz(ax(i / FPS)) * sweet - k.P[i]; k.turn(-np.degrees(np.arctan2(tip[0], tip[2]))); k.meta['reach'] = round(float(np.hypot(tip[0], tip[2])), 2)
    return k
@anim
def swing():
    """A full swing of the bat with both hands, from a batter's swing"""
    c = bout('124_07', 2.28, 3.28, 2.80, 'r', k=1.15); h = c.meta['hit'] * 1.15; return armed(c, ch((0, (-.30, .88, -.30)), (h - .20, (-.42, .70, -.58)), (h - .10, (-.94, .30, -.22)), (h, (-.12, .30, .95)), (h + .08, (.82, .24, .50)), (h + .20, (.72, .42, -.55)), (1.0, (.30, .78, -.55))))
@anim
def club():
    """Bar or wrench in one hand, over the shoulder and across"""
    c = bout('17_10', 17.66, 18.62, 18.05, 'r', k=1.15); h = c.meta['hit'] * 1.15; return armed(c, ch((0, (-.10, .90, .30)), (h - .20, (-.35, .75, -.55)), (h - .09, (-.60, .70, .10)), (h, (-.10, .42, .90)), (h + .09, (.72, -.20, .62)), (h + .24, (.70, .10, .65)), (.96, (.05, .85, .5))), False)
@anim
def bat_ready(): return hold(Pose.at(swing(), 0), 1.0, 2.2)
@anim
def chop():
    """Straight down with both hands on somebody lying on the ground"""
    T = 1.04; g = stance(0, -20, 0.05)
    PY, PZ = ch((0, -.04), (.32, -.01), (.50, -.17), (.62, -.18), (T, -.04)), ch((0, 0), (.30, -.04), (.50, .10), (.64, .11), (T, .02)); CE = ch((0, (-18, 6, 0)), (.32, (-30, -14, 0)), (.50, (2, 52, 0)), (.62, (4, 56, 0)), (T, (-18, 8, 0))); HE = ch((0, (-4, 12, 0)), (.32, (-4, 14, 0)), (.50, (0, 58, 0)), (T, (-4, 14, 0)))
    HA = ch((0, (-.12, 1.18, .30)), (.16, (-.16, 1.40, .20)), (.34, (-.06, 1.92, -.02)), (.43, (0, 1.40, .50)), (.50, (.01, .74, .64)), (.62, (.02, .70, .62)), (.84, (-.08, 1.02, .40)), (T, (-.12, 1.18, .30))); AX = ch((0, (-.2, .9, .2)), (.18, (-.1, .85, -.5)), (.36, (0, .35, -.94)), (.44, (0, .72, .70)), (.50, (0, -.42, .90)), (.62, (0, -.36, .93)), (.86, (-.1, .6, .75)), (T, (-.2, .9, .2)))
    def f(t):
        q = Pose(); q.P = J[0] + [0, PY(t), PZ(t)]; e = CE(t); q.body(ypr((e[0] * .5, e[1] * .42, 0)), ypr(e), ypr(HE(t))); q.leg('l', [.17, .076, .17], yaw=12); q.leg('r', [-.17, .08, -.17], yaw=32); Q = q.Q(); u = nz(AX(t)); w = HA(t)
        for s, o in (('r', 0.0), ('l', -0.09)): S = Q[BI['uarm_' + s]]; z = w + u * o; e_ = nz(z - S); q.arm(s, z, (.9, -.35, .1), nz(e_ - u * (e_ @ u)), u, FIST)
        return q
    c = puppet(T, f); c.meta.update(pace=1.15, hit=round(.50 / 1.15, 3), reach=1.0, root=True); return c
@anim
def throw():
    a = Pose.at(idle(), 0); b = stance(0, -58, 0.05); ch = b.Q()[BI['spine3']]; b.arm('r', ch + [-0.34, 0.30, -0.18], (0.8, -0.2, -0.6), (-0.2, 0.9, -0.3), (0.2, 0.3, 0.9), GRIP); b.arm('l', ch + [0.22, 0.14, 0.46], (0.7, -0.8, 0), (0, 0.1, 1), (0, 1, 0), OPEN); c = stance(0, 32, 0.06).move([0, -0.02, 0.08]); ch = c.Q()[BI['spine3']]; c.arm('r', ch + [0.02, 0.24, 0.54], (0.8, -0.5, 0.2), (0.1, 0.2, 1), (0.6, 0.8, 0), OPEN); c.arm('l', ch + [0.28, -0.24, 0.05], (0.8, -0.4, -0.8), None, None, RELAX); e = c.copy(); ch = e.Q()[BI['spine3']]; e.arm('r', ch + [0.16, -0.18, 0.36], (0.8, -0.8, 0), (0.4, -0.6, 0.6), (0.6, 0.5, 0.3), RELAX); return keys([(0, a), (0.28, b), (0.44, c), (0.58, e), (0.95, a)])
# ------------------------------------------------------------------ vehicles: hips at the seat point, floor 0.30 m below it for cars
def car_seat(steer=0.0, hands='both', lean=-14, foot=0.0):
    q = Pose(); q.P = np.array([0, 0.0, 0.0]); q.body(rx(lean), rx(lean * 0.7) @ ry(steer * 0.06), rx(-2) @ ry(steer * 0.12)); q.leg('l', [0.17, -0.27, 0.62], (0.25, 1, 0.3), pitch=22); q.leg('r', [-0.09, -0.26 + 0.02 * foot, 0.66 + 0.02 * foot], (0.10, 1, 0.3), pitch=26 - 10 * foot); c = np.array([0, 0.35, 0.47]); R = rx(-24) @ rz(-steer)
    for s, a in (('l', 58), ('r', -58)):
        sx = 1 if s == 'l' else -1; o = R @ np.array([np.sin(np.radians(a)) * 0.175, np.cos(np.radians(a)) * 0.175, 0]); g = c + o; tan = nz(np.cross(rx(-24) @ Z_, o)) * -sx; q.arm(s, g - rx(-24) @ Z_ * 0.075 + nz(o) * 0.02, (0.75, -0.9, -0.1), nz(-nz(o) * 0.55 + rx(-24) @ Z_ * 0.75), tan, FIST if hands == 'both' else RELAX)
    return q
@anim
def drive(): return hold(car_seat(), 2.4, 0.7)
@anim
def wheel():
    """Steering sweep: 0 s = full left, 1 s = full right"""
    return keys([(0.125 * i, car_seat(a)) for i, a in enumerate((-100, -75, -50, -25, 0, 25, 50, 75, 100))], lin=True)
@anim
def ride():
    q = car_seat(); Q = q.Q(); [q.arm(s, (Q[BI['thigh_' + s]] + Q[BI['calf_' + s]]) / 2 + [(-0.01 if s == 'l' else 0.01), 0.09, 0.02], (0.6, -0.5, -0.9), (-0.2 if s == 'l' else 0.2, -0.1, 1), (-0.9 if s == 'l' else 0.9, 0.1, 0), RELAX) for s in 'lr']; return hold(q, 2.8, 0.9)
def bike_seat(lean=26, steer=0.0):
    q = Pose(); q.P = np.zeros(3); q.body(rx(lean * 0.55), rx(lean), rx(-4)); [q.leg(s, [(0.20 if s == 'l' else -0.20), -0.42, 0.06], (0.35, 0.3, 1), pitch=-6) for s in 'lr']; R = ry(-steer); c = np.array([0, 0.24, 0.52])
    for s in 'lr': sx = 1 if s == 'l' else -1; q.arm(s, c + R @ np.array([sx * 0.31, 0.02, -0.06]), (0.8, -0.5, -0.4), (-sx * 0.15, -0.25, 1), (-sx, 0.05, 0), FIST)
    return q
@anim
def bike(): return hold(bike_seat(), 2.0, 0.6)
@anim
def bars(): return keys([(0.25 * i, bike_seat(26, a)) for i, a in enumerate((-30, -15, 0, 15, 30))], lin=True)
@anim
def get_in():
    """Left-hand door. Origin = where the hips end up on the seat; starts beside the car (+x), facing it: door, right leg, duck, sit, left leg, door shut."""
    o = car_seat(); F = JF_; H = J[0][1]; T = 1.72
    PX, PY, PZ = ch((0, .96), (.28, .99), (.52, .84), (.78, .46), (1.0, .10), (1.18, .0)), ch((0, F + H - .02), (.30, F + H - .04), (.56, F + H - .16), (.80, F + .56), (1.02, .035), (1.14, -.012), (1.28, 0)), ch((0, .10), (.28, -.07), (.60, -.08), (.95, -.03), (1.15, 0))
    PE = ch((0, (-108, 0, 0)), (.26, (-100, 4, 0)), (.50, (-66, 8, 0)), (.78, (-26, 6, 6)), (1.02, (-6, -6, 4)), (1.25, (0, -14, 0))); CE = ch((0, (-110, 5, 0)), (.22, (-112, 10, 0)), (.46, (-74, 22, 0)), (.74, (-30, 40, 8)), (.98, (-10, 20, 6)), (1.24, (4, -6, 0)), (1.40, (8, -8, -4)), (1.66, (0, -10, 0))); HE = ch((0, (-100, 8, 0)), (.3, (-84, 18, 0)), (.60, (-40, 38, 0)), (.86, (-12, 36, 8)), (1.10, (0, 4, 0)), (1.34, (26, 4, 0)), (1.66, (0, -2, 0)))
    FL = Foot(1.00, -.04, -108, (.16, .36, 1.00, -.14, -70, .05), (.92, 1.28, .17, .62, 8, .26)); FR = Foot(.90, .20, -112, (.38, .78, -.08, .62, -6, .30)); lift = {'l': ch((0, 0), (1.05, 0), (1.28, .17)), 'r': ch((0, 0), (.50, 0), (.78, .17))}
    LH = ch((0, (.98, F + .52, .02)), (.14, (.76, F + .92, -.22)), (.24, (.82, F + .92, -.18)), (.46, (1.12, F + .95, .36)), (.80, (1.0, F + 1.0, .46)), (1.02, (.52, .36, .44)), (1.22, (.62, .16, .40)), (1.44, (.42, .18, .38)), (1.68, (.27, .33, .40))); RH = ch((0, (1.02, F + .52, .28)), (.36, (.86, F + .62, .30)), (.62, (.40, .42, .40)), (.84, (.04, .46, .42)), (1.3, (-.10, .43, .42)), (1.68, (-.13, .41, .42)))
    def f(t):
        q = Pose(); q.P = np.array([PX(t), PY(t), PZ(t)]); q.body(ypr(PE(t)), ypr(CE(t)), ypr(HE(t)))
        for s, Ft in (('l', FL), ('r', FR)): sx = 1 if s == 'l' else -1; p, up, roll = Ft(t); e = float(lift[s](t)); q.leg(s, [p[0], F + .076 + max(up, e), p[1]], tuple(ry(p[2]) @ np.array([.12, .35 * e / .17, 1.0]) * [sx, 1, 1]), pitch=roll); i = [BI[k + '_' + s] for k in ('foot', 'toe')]; q.G[i] = ry(p[2]) @ rx(-roll - 24 * e / .17)
        for s, h in (('l', LH), ('r', RH)): sx = 1 if s == 'l' else -1; w = h(t); S = q.Q()[BI['uarm_' + s]]; q.arm(s, w, (.8, -.8, -.1), nz(w - S) + q.G[BI['spine3']] @ np.array([0, 0, .4]), (0, 1, .2), GRIP if t > .1 else RELAX)
        return q
    c = puppet(T, f); w = sm(1.36, T, np.arange(c.T) / FPS); O = Clip(o.G[None], o.P[None]).local(); return Clip.of(blend(c.local(), np.repeat(O, c.T, 0), w[:, None]), c.P)
@anim
def get_out(): c = get_in(); d = Clip(c.G[::-1].copy(), c.P[::-1].copy()); d.meta['pace'] = 1.25; return d
@anim
def get_in_r(): return mirror(get_in())
@anim
def get_out_r(): c = mirror(get_in()); d = Clip(c.G[::-1].copy(), c.P[::-1].copy()); d.meta['pace'] = 1.25; return d
JF_ = -0.44                                   # the street, seen from the seat
def _feet(q, t, L, R, F=JF_):
    for sd, Ft in (('l', L), ('r', R)): p, up, roll = Ft(t); q.leg(sd, [p[0], F + 0.076 + up, p[1]], tuple(ry(p[2]) @ Z_ * [1 if sd == 'l' else -1, 1, 1]), pitch=roll); i = [BI[k + '_' + sd] for k in ('foot', 'toe')]; q.G[i] = ry(p[2]) @ rx(-roll)
    return q
@anim
def jack_v():
    """Dragged out from behind the wheel. Origin = hips on the seat; sees it coming, is grabbed, comes out head first under the roof and is flung towards the back of the car."""
    o = car_seat(); T = 1.98
    PX, PY, PZ = ch((0, 0), (.42, -.03), (.62, -.05), (.80, .06), (1.0, .36), (1.22, .76), (1.45, 1.08), (1.70, 1.30), (T, 1.46)), ch((0, 0), (.6, .01), (.82, .05), (1.0, .10), (1.22, .20), (1.45, .32), (1.70, .33), (T, .22)), ch((0, 0), (.62, -.02), (.9, -.02), (1.22, -.14), (1.45, -.42), (1.70, -.86), (T, -1.34))
    PE = ch((0, (0, -14, 0)), (.62, (-8, -10, 4)), (.85, (22, 6, -12)), (1.05, (58, 24, -8)), (1.25, (92, 34, 0)), (1.50, (128, 36, 0)), (1.75, (152, 40, 0)), (T, (160, 58, 0)))
    CE = ch((0, (0, -10, 0)), (.30, (14, -8, 0)), (.55, (6, -12, 10)), (.70, (18, 4, -8)), (.88, (52, 38, -16)), (1.08, (78, 62, -6)), (1.28, (100, 60, 0)), (1.55, (138, 48, 6)), (1.78, (158, 58, 0)), (T, (166, 84, 0)))
    HE = ch((0, (0, -2, 0)), (.18, (52, -4, 0)), (.42, (68, -8, 6)), (.60, (50, -14, 10)), (.74, (36, 26, -14)), (.92, (64, 58, -10)), (1.12, (92, 62, 0)), (1.35, (112, 30, 0)), (1.6, (146, 26, 0)), (T, (166, 60, 0)))
    FL = Foot(.17, .62, 14, (.74, 1.06, .74, .16, 70, .24), (1.24, 1.50, 1.28, -.62, 150, .10), (1.66, 1.92, 1.48, -1.62, 160, .16)); FR = Foot(-.09, .66, -8, (.90, 1.28, .82, -.22, 100, .26), (1.44, 1.72, 1.22, -1.16, 156, .12))
    AR = {'l': ch((0, (.27, .33, .40)), (.22, (.30, .30, .38)), (.46, (.34, .46, .22)), (.66, (.40, .48, .16)), (.86, (.66, .40, .16))), 'r': ch((0, (-.13, .41, .42)), (.24, (-.02, .40, .38)), (.48, (.24, .44, .30)), (.66, (.34, .42, .28)), (.88, (.62, .30, .26)))}
    TA = ch((0, 0.0), (.80, 0.0), (1.02, 1.0)); lift = ch((0, .17), (.74, .17), (1.0, .02), (1.2, 0.0))
    def f(t):
        q = Pose(); q.P = np.array([PX(t), PY(t), PZ(t)]); q.body(ypr(PE(t)), ypr(CE(t)), ypr(HE(t)))
        for s, Ft in (('l', FL), ('r', FR)):
            p, up, roll = Ft(t); y = JF_ + .076 + max(up, lift(t) if t < (1.06 if s == 'l' else 1.28) else 0.0); q.leg(s, [p[0], y, p[1]], tuple(ry(p[2] * min(t / .9, 1.0)) @ np.array([.1, .35, 1.0]) * [1 if s == 'l' else -1, 1, 1]), pitch=roll); i = [BI[k + '_' + s] for k in ('foot', 'toe')]; q.G[i] = ry(p[2]) @ rx(-roll - 24 * (1 - sm(.7, 1.0, t)))
        Q = q.Q(); C = q.G[BI['spine3']]
        for s in 'lr':
            sx = 1 if s == 'l' else -1; free = Q[BI['uarm_' + s]] + C @ np.array([sx * .20, -.16 + .06 * np.sin(9 * t + sx), .36]); k = float(TA(t)); w = AR[s](t) * (1 - k) + free * k
            q.arm(s, w, (.8, -.7, -.1), C @ np.array([-sx * .1, .35 * (1 - k), 1]), C @ np.array([-sx * .4, .9, 0]), FIST if t < .16 else OPEN)
        return q
    c = puppet(T, f); w = 1 - sm(0, .22, np.arange(c.T) / FPS); L, O = c.local(), Clip(o.G[None], o.P[None]).local(); c2 = Clip.of(blend(L, np.repeat(O, c.T, 0), w[:, None]), c.P); c2.meta.update(pace=1.12, seat=True, hit=round(1.92 / 1.12, 3)); return c2
@anim
def jack_a():
    """The one who does the dragging: door open, both hands into the jacket, back and round, and lets go. Ends where getting in begins."""
    V = jack_v(); VQ = V.joints(); F = JF_; T = 2.45; H = J[0][1]
    PX, PY, PZ = ch((0, .96), (.25, .99), (.50, 1.02), (.70, 1.02), (1.0, 1.22), (1.25, 1.42), (1.55, 1.46), (1.85, 1.30), (T, .96)), ch((0, H - .02), (.30, H - .04), (.55, H - .13), (.72, H - .15), (.95, H - .12), (1.25, H - .14), (1.55, H - .10), (1.85, H - .05), (T, H - .02)), ch((0, .10), (.28, -.04), (.55, -.10), (1.0, -.06), (1.3, .06), (1.6, .10), (T, .10))
    PE = ch((0, (-100, 0, 0)), (.3, (-96, 6, 0)), (.6, (-92, 18, 0)), (.75, (-92, 16, 0)), (1.0, (-94, -12, 0)), (1.25, (-118, -8, 0)), (1.5, (-158, 6, 0)), (1.72, (-178, 10, 0)), (2.1, (-150, 2, 0)), (T, (-108, 0, 0)))
    CE = ch((0, (-104, 5, 0)), (.18, (-112, 10, 0)), (.38, (-96, 20, 0)), (.58, (-88, 52, 0)), (.74, (-88, 50, 0)), (.92, (-92, 10, 0)), (1.12, (-104, -24, 0)), (1.35, (-150, -8, 4)), (1.56, (-196, 18, 6)), (1.74, (-214, 26, 4)), (2.1, (-160, 8, 0)), (T, (-110, 6, 0)))
    HE = ch((0, (-94, 8, 0)), (.4, (-88, 26, 0)), (.6, (-86, 44, 0)), (.92, (-84, 18, 0)), (1.2, (-100, 14, 0)), (1.5, (-160, 26, 0)), (1.8, (-190, 30, 0)), (2.1, (-140, 10, 0)), (T, (-100, 8, 0)))
    FL = Foot(1.00, -.03, -100, (.30, .52, .86, -.22, -96, .08), (.86, 1.10, 1.24, -.10, -110, .07), (1.40, 1.62, 1.52, -.02, -168, .07), (1.92, 2.16, 1.02, -.04, -110, .08)); FR = Foot(.94, .22, -104, (.10, .30, 1.06, .12, -100, .06), (.78, 1.0, 1.46, .16, -112, .08), (1.18, 1.42, 1.40, .30, -160, .07), (2.12, 2.36, .92, .20, -110, .08))
    grab = lambda i, s: VQ[i, BI['uarm_l' if s == 'l' else 'spine3']] + V.G[i, BI['spine3']] @ (np.array([.03, -.10, .06]) if s == 'l' else np.array([-.02, .07, .16]))
    door = {'l': ch((0, (.90, F + .60, -.12)), (.16, (.74, F + .92, -.24)), (.24, (.80, F + .92, -.20)), (.44, (.98, F + .90, .10)), (.52, (.80, F + .95, .02)))}
    def f(t):
        q = Pose(); q.P = np.array([PX(t), F + PY(t), PZ(t)]); q.body(ypr(PE(t)), ypr(CE(t)), ypr(HE(t))); _feet(q, t, FL, FR); Q = q.Q(); C = q.G[BI['spine3']]; i = min(int(round(t * FPS)), V.T - 1)
        for s in 'lr':
            sx = 1 if s == 'l' else -1; S = Q[BI['uarm_' + s]]; rest = S + C @ np.array([sx * .12, -.50, .10]); g = grab(i, s); k = float(sm(.42 if s == 'r' else .50, .64, t) * (1 - sm(1.60, 1.74, t))); a = rest if s == 'r' or t > 1.0 else (door['l'](t) * (1 - sm(.0, .1, t) * 0) * float(sm(0, .12, t)) + rest * (1 - float(sm(0, .12, t))))
            fol = S + C @ np.array([sx * .10, -.02, .52]); a = a if t < 1.6 else fol * (1 - float(sm(1.80, 2.15, t))) + rest * float(sm(1.80, 2.15, t)); w = a * (1 - k) + g * k; d = nz(w - S); q.arm(s, w, (.8, -.7, -.1), d * .8 + C @ np.array([0, 0, .5]), C @ np.array([-sx * .5, .85, 0]), GRIP if (s == 'l' and .12 < t < .46) else (FIST if k > .6 else RELAX))
        return q
    c = puppet(T, f); c.meta.update(pace=1.12, seat=True, hit=round(1.68 / 1.12, 3)); return c
# ------------------------------------------------------------------ odds and ends
@anim
def pickup():
    b = Pose.at(idle(), 0); q = Pose(); q.P = J[0] + [0, -0.44, -0.08]; q.body(rx(30), rx(54), rx(30)); q.leg('l', [0.13, 0.076, 0.14]); q.leg('r', [-0.13, 0.12, -0.22], pitch=-34); Q = q.Q(); q.arm('r', [-0.10, 0.10, 0.36], (0.6, 0.2, -0.6), (0, -0.9, 0.3), (0.3, 0, 1), GRIP); q.arm('l', (Q[BI['thigh_l']] + Q[BI['calf_l']]) / 2 + [0.02, 0.11, 0.03], (0.8, 0, -0.6), (-0.3, -0.2, 1), (-1, 0, 0), RELAX); return keys([(0, b), (0.42, q), (0.58, q), (1.05, b)]).ground(2, True)
@anim
def use():
    b = Pose.at(idle(), 0); q = b.copy(); q.body(chest=ry(14) @ rx(8), head=rx(12)); q.arm('r', q.Q()[BI['uarm_r']] + [0.10, -0.12, 0.48], (0.7, -0.9, 0), (0.1, 0.1, 1), (0.3, 0.9, 0), dict(FIST, index1=8, index2=8)); return keys([(0, b), (0.30, q), (0.62, q), (0.95, b)])
@anim
def give():
    b = Pose.at(idle(), 0); q = b.copy(); q.body(chest=ry(10) @ rx(6), head=rx(6)); q.arm('r', q.Q()[BI['uarm_r']] + [0.12, -0.24, 0.42], (0.7, -0.9, -0.2), (0.15, 0.1, 1), (0.95, 0.2, 0), dict(RELAX, thumb=16)); return keys([(0, b), (0.32, q), (0.95, q), (1.30, b)])
@anim
def smoke():
    b = Pose.at(idle_c(), 0); b.body(head=np.eye(3)); Q = b.Q(); m = Q[BI['head']] + [-0.02, -0.03, 0.115]; lo = b.copy().arm('r', Q[BI['uarm_r']] + [0.02, -0.34, 0.32], (0.7, -0.9, -0.3), (0.3, 0.5, 0.8), (0.4, 0.8, -0.2), RELAX); hi = b.copy().arm('r', m + [-0.085, -0.094, 0.068], (0.7, -1, 0.2), (0.62, 0.75, -0.2), (0.3, 0.2, -0.9), dict(RELAX, index1=10, index2=14)); return (lambda c: (setattr(c, 'loop', True), c)[1])(keys([(0, lo), (1.8, lo), (2.4, hi), (3.4, hi), (4.0, lo), (5.6, lo)]))
@anim
def drag(): return shot('16_05', 0.62, 1.0, 1.0, False)
del R_['drag'], R_['vault']; ORDER = [n for n in ORDER if n in R_]
# ------------------------------------------------------------------ export
def make(n):
    try: c = R_[n](); return n, c, None
    except Exception as e: import traceback; return n, None, traceback.format_exc()
def way(c):
    """Takes the travel of the hips out of a clip: what is left sways in place, and the game moves the whole person along the way instead"""
    w = gf(c.P[:, [0, 2]], 2.0, axis=0, mode='nearest'); w -= w[0]; c.P = c.P.copy(); c.P[:, [0, 2]] -= w; return w
def export(C):
    H, B, o = [], [], 0
    for n, c in C.items():
        w = way(c) if c.meta.get('root') else None; q = quats(c).astype('<f4'); p = (c.P - (J[0] if c.meta.get('seat') else 0)).astype('<f4') if not c.meta.get('seat') else c.P.astype('<f4'); h = dict(name=n, frames=c.T, loop=bool(c.loop), speed=round(float(c.speed), 3), dir=round(float(c.dir), 1), pace=c.meta.get('pace', 1.0), hit=c.meta.get('hit', 0.0), reach=c.meta.get('reach', 0.0), q=o, p=o + q.nbytes); B += [q.tobytes(), p.tobytes()]; o += q.nbytes + p.nbytes
        if w is not None: w = w.astype('<f4'); h['w'] = o; B.append(w.tobytes()); o += w.nbytes
        H.append(h)
    h = json.dumps(dict(fps=FPS, bones=NAMES, clips=H)).encode(); h += b' ' * (-len(h) % 4); open(ROOT + '/build/people/anims.bin', 'wb').write(b'SLA1' + struct.pack('<I', len(h)) + h + b''.join(B)); print(len(H), 'clips', round(o / 1e6, 1), 'MB')
if __name__ == '__main__':
    want = sys.argv[1:] or ORDER
    with Pool(4) as p: R = p.map(make, want, chunksize=1)
    for n, c, e in R:
        if e: print('FAILED', n, e.strip().split('\n')[-1], e.strip().split('\n')[-3].strip()[:140])
    C = {n: c for n, c, e in R if c is not None}; print('; '.join(f'{n} {c.T / FPS / c.meta.get("pace", 1):.2f}s' + (f' v{c.speed:.2f}' if c.speed else '') for n, c in C.items()))
    if not sys.argv[1:]: export(C)
    K = list(C.items()); m = int(os.environ.get('N', 10))
    for i in range(0, len(K), 14): stick(dict(K[i:i + 14]), f'/tmp/claude-0/s/204506615364/scratchpad/an{i // 14}.png', n=m, W=112, H=132, s=58)
