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
def anim(f):
    g = f
    if f.__name__ in LEVEL: g = lambda *a, _f=f: level(_f(*a), LEVEL[_f.__name__], 0.62 if _f.__name__.startswith('idle') else 0.85); g.__name__ = f.__name__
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
        p = Pose.at(c, i); Q = p.Q(); h = BI['head']; sx = 1 if side == 'l' else -1; H = p.G[h]; ear = Q[h] + H @ np.array([sx * 0.128, 0.028, 0.045]); p.arm(side, ear + H @ np.array([sx * 0.018, -0.105, 0.035]), (0.7, -1, 0.35), H @ np.array([-sx * 0.10, 0.97, -0.10]), H @ np.array([sx * 0.30, 0.1, 1.0]), dict(index1=22, index2=30, grip1=30, grip2=38, thumb=10)); d.G[i] = p.G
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
def strike(side, tw, target, body_=0.0, fwd=0.10, up=(0, 1, 0), d=(0, 0, 1), wind=None, t=(0.10, 0.20, 0.42), pole=(0.7, -0.8, 0)):
    g = guard(); w = g.copy(); w.body(chest=ry(-24 - tw * 0.35) @ rx(8), head=rx(6)); Q = w.Q(); n = Q[BI['neck']]; sx = 1 if side == 'l' else -1
    if wind is not None: w.arm(side, n + np.array(wind), pole, d, up, FIST)
    h = g.copy(); h.move([0, -0.02, fwd]); h.G[0] = ry(-24 + tw * 0.5); h.body(chest=ry(-24 + tw) @ rx(12 + body_), head=rx(4)); h.leg('l', [0.13, 0.076, 0.22], yaw=8); h.leg('r', [-0.15, 0.095, -0.17], yaw=18, pitch=-16); n = h.Q()[BI['neck']]; h.arm(side, n + np.array(target), pole, d, up, FIST); o = 'r' if side == 'l' else 'l'; h.arm(o, n + [-sx * 0.07, -0.07, 0.19], (0.6, -1, 0.1), (sx * 0.3, 0.85, 0.4), (0, 0.4, -0.7), FIST); return keys([(0, g), (t[0], w), (t[1], h), (t[1] + 0.05, h), (t[2], g)])
@anim
def jab(): return strike('l', 20, (0.0, -0.02, 0.56), up=(-1, 0.1, 0), t=(0.05, 0.13, 0.34))
@anim
def cross(): return strike('r', 58, (0.06, -0.02, 0.58), up=(1, 0.1, 0), wind=(-0.16, -0.10, 0.06), t=(0.10, 0.20, 0.46))
@anim
def hook(): return strike('l', -34, (-0.10, -0.02, 0.36), d=(-1, 0, 0.35), up=(0, 1, 0), wind=(0.30, -0.10, 0.12), t=(0.14, 0.26, 0.54), pole=(1, -0.1, 0), fwd=0.14)
@anim
def uppercut(): return strike('r', 48, (0.0, 0.10, 0.40), body_=-14, d=(0.1, 0.95, 0.3), up=(0.9, 0, 0), wind=(-0.14, -0.38, 0.10), t=(0.13, 0.25, 0.55), pole=(0.3, -1, 0.1))
@anim
def kick(): return shot('143_24', 4.3, 5.9, 1.55, False)
@anim
def block(): q = guard(crouch_=0.09, lean=16); n = q.Q()[BI['neck']]; q.arm('l', n + [0.07, 0.06, 0.24], (0.6, -1, 0.3), (-0.1, 1, 0.0), (0.3, 0, -1), FIST); q.arm('r', n + [-0.07, 0.06, 0.24], (0.6, -1, 0.3), (0.1, 1, 0.0), (-0.3, 0, -1), FIST); return hold(q, 0.9, 2.0)
def flinch(chest, head, dp):
    b = Pose.at(idle(), 0); q = b.copy(); q.move(dp); q.body(chest=chest, head=head); q.leg('l', [0.12, 0.076, 0.06]); q.leg('r', [-0.13, 0.076, -0.12], yaw=12); Q = q.Q(); [q.arm(s, Q[BI['uarm_' + s]] + [(0.16 if s == 'l' else -0.16), -0.36, 0.22], (0.8, -0.7, -0.4), (0, -0.4, 1), (-0.8 if s == 'l' else 0.8, 0.5, 0), RELAX) for s in 'lr']; return keys([(0, b), (0.09, q), (0.16, q), (0.48, b)])
@anim
def hit_f(): return flinch(rx(-18) @ ry(14), rx(-26) @ ry(20), [0, -0.04, -0.09])
@anim
def hit_b(): return flinch(rx(26) @ ry(-10), rx(4), [0, -0.05, 0.12])
@anim
def hit_l(): return flinch(ry(-30) @ rz(-10), ry(-44) @ rz(-14), [-0.06, -0.04, -0.03])
@anim
def stun():
    s = []
    for k in range(5): a = k / 4 * 2 * np.pi; q = Pose.at(idle(), 0); q.P = J[0] + [0.05 * np.sin(a), -0.09, 0.03 * np.cos(a)]; q.body(chest=rx(20 + 5 * np.cos(a)) @ rz(6 * np.sin(a)), head=rx(30) @ rz(12 * np.sin(a))); q.leg('l', [0.17, 0.076, 0.07], yaw=12); q.leg('r', [-0.17, 0.076, -0.08], yaw=16); Q = q.Q(); [q.arm(sd, Q[BI['uarm_' + sd]] + [(0.10 if sd == 'l' else -0.10), -0.46, 0.10 + 0.04 * np.sin(a)], (0.6, -0.5, -1), None, None, RELAX) for sd in 'lr']; s.append((k * 0.4, q))
    return keys(s, True)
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
@anim
def swing():
    """Bat or bar, right to left"""
    def g(tw, w, d, u, dx=0.0): q = stance(0, tw, 0.05); ch = q.Q()[BI['spine3']]; q.arm('r', ch + np.array(w), (0.8, -0.8, 0), d, u, FIST); q.arm('l', ch + np.array(w) + nz(np.array(u)) * -0.09, (0.8, -0.8, 0), d, u, FIST); return q
    a = g(-20, (-0.10, 0.0, 0.34), (0.3, 0.3, 0.9), (0.1, 0.95, -0.3)); b = g(-62, (-0.26, 0.24, 0.12), (0.2, 0.5, 0.8), (-0.55, 0.7, -0.5)); c = g(6, (0.05, 0.10, 0.52), (0.6, -0.1, 0.8), (-0.75, 0.15, 0.65)); e = g(52, (0.36, 0.0, 0.32), (0.9, -0.2, 0.1), (0.35, -0.1, 0.9)); return keys([(0, a), (0.20, b), (0.32, c), (0.42, e), (0.78, a)])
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
    """Left-hand door. Origin = where the hips end up on the seat; starts beside the car (+x), facing it."""
    s = []; o = car_seat(); st = Pose.at(idle(), 0)
    def at(yaw, pos, lean=0.0, hd=0.0): q = Pose(); q.body(ry(yaw), ry(yaw) @ rx(lean), ry(yaw + hd) @ rx(lean * 0.4)); q.P = np.array(pos, float); return q
    F = -0.44; a = at(-125, (0.95, F + 0.97, 0.12)); a.leg('l', [1.04, F + 0.076, 0.00], yaw=0); a.leg('r', [0.98, F + 0.076, 0.26]); 
    def feet(q, l, r, yaw, ly=0.076, ry_=0.076): q.leg('l', [l[0], F + ly, l[1]], tuple(ry(yaw) @ Z_ * [1, 1, 1])); q.leg('r', [r[0], F + ry_, r[1]], tuple(ry(yaw) @ Z_ * [-1, 1, 1])); i = [BI[k + '_' + d] for k in ('foot', 'toe') for d in 'lr']; q.G[i] = ry(yaw); return q
    def hang(q, sides='lr'): Q = q.Q(); [q.arm(d, Q[BI['uarm_' + d]] + q.G[BI['spine3']] @ np.array([(0.13 if d == 'l' else -0.13), -0.50, 0.08]), (0.5, -0.4, -1), None, None, RELAX) for d in sides]; return q
    a = hang(feet(at(-125, (0.96, F + 0.97, 0.10)), (1.00, -0.02), (0.90, 0.20), -125)); b = feet(at(-110, (0.94, F + 0.96, 0.06), 8), (0.96, -0.05), (0.90, 0.17), -110); hang(b, 'r'); b.arm('l', [0.80 - 0.12, F + 0.95, -0.20], (0.8, -0.8, 0), (-1, 0, -0.2), (0, 0.2, 1), GRIP); c = feet(at(-80, (0.92, F + 0.95, -0.06), 10), (0.98, -0.16), (0.86, 0.10), -80); hang(c, 'r'); c.arm('l', [1.10, F + 0.95, 0.42], (0.8, -0.8, 0), (0.2, 0, 1), (0, 0.3, 1), GRIP)
    d = feet(at(-40, (0.66, F + 0.86, -0.02), 26, -10), (0.86, 0.04), (0.42, 0.34), -40, 0.076, 0.20); hang(d, 'r'); d.arm('l', [0.80, F + 1.05, 0.52], (0.8, -0.8, 0), (0, 0.2, 1), (0, 1, 0), GRIP); e = feet(at(-14, (0.22, F + 0.52, 0.0), 14, -4), (0.74, 0.36), (-0.02, 0.62), -10, 0.076, 0.17); hang(e, 'r'); e.arm('l', [0.62, F + 0.95, 0.46], (0.8, -0.8, 0), (0.1, 0.2, 1), (0, 1, 0), GRIP); f = o.copy(); f.leg('l', [0.40, -0.18, 0.56], (0.3, 1, 0.3), pitch=10); f.arm('l', [0.56, 0.32, 0.34], (0.8, -0.6, 0), (0.6, 0, 0.7), (0, 1, 0), GRIP); g = o.copy(); g.arm('l', [0.40, 0.26, 0.36], (0.8, -0.8, 0), (0.6, 0, 0.7), (0, 1, 0), GRIP); return keys([(0, a), (0.22, b), (0.50, c), (0.82, d), (1.15, e), (1.45, f), (1.75, g), (2.05, o)])
@anim
def get_out(): c = get_in(); d = Clip(c.G[::-1].copy(), c.P[::-1].copy()); d.meta['pace'] = 1.25; return d
@anim
def get_in_r(): return mirror(get_in())
@anim
def get_out_r(): c = mirror(get_in()); d = Clip(c.G[::-1].copy(), c.P[::-1].copy()); d.meta['pace'] = 1.25; return d
@anim
def yank():
    """Dragging a driver out: played by the one outside; the victim uses `dragged`."""
    a = Pose.at(idle(), 0); b = guard(-10, 0.10, 24); n = b.Q()[BI['neck']]; [b.arm(s, n + [(0.10 if s == 'l' else -0.10), -0.24, 0.50], (0.8, -0.7, 0), (0, -0.1, 1), (-0.7 if s == 'l' else 0.7, 0.6, 0), FIST) for s in 'lr']; c = guard(46, 0.08, 4); n = c.Q()[BI['neck']]; [c.arm(s, n + [0.20 + (0.10 if s == 'l' else -0.10), -0.34, 0.26], (0.8, -0.7, 0), (0.6, -0.4, 0.6), (-0.5 if s == 'l' else 0.7, 0.6, 0), FIST) for s in 'lr']; return keys([(0, a), (0.28, b), (0.44, b), (0.80, c), (1.15, a)])
@anim
def dragged():
    o = car_seat(); b = o.copy(); b.body(chest=rz(-24) @ rx(4), head=rz(-34)); b.move([0.10, 0.03, 0]); [b.arm(s, b.Q()[BI['neck']] + [0.20, -0.12 + (0.1 if s == 'l' else -0.1), 0.24], (0.7, -0.7, 0), (0.7, 0.4, 0.4), (0, 0.8, 0), OPEN) for s in 'lr']; c = Pose(); c.body(rz(-46) @ rx(8), rz(-64), rz(-54)); c.P = np.array([0.74, -0.10, 0.10]); c.leg('l', [0.44, -0.36, 0.34]); c.leg('r', [0.14, -0.20, 0.44]); [c.arm(s, c.Q()[BI['uarm_' + s]] + [0.30, -0.24 if s == 'l' else -0.02, 0.18], (0, 1, 0), (0.8, -0.5, 0), (0, 0, 1), OPEN) for s in 'lr']; d = c.copy(); d.body(rz(-84) @ rx(4), rz(-88), rz(-70)); d.P = np.array([1.32, -0.30, 0.10]); d.leg('l', [0.52, -0.36, 0.20]); d.leg('r', [0.50, -0.20, 0.40]); return keys([(0, o), (0.25, b), (0.62, c), (0.95, d)])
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
    b = Pose.at(idle_c(), 0); b.body(head=np.eye(3)); Q = b.Q(); m = Q[BI['head']] + [-0.02, -0.03, 0.115]; lo = b.copy().arm('r', Q[BI['uarm_r']] + [0.02, -0.34, 0.32], (0.7, -0.9, -0.3), (0.3, 0.5, 0.8), (0.4, 0.8, -0.2), RELAX); hi = b.copy().arm('r', m + [-0.085, -0.115, 0.055], (0.7, -1, 0.2), (0.62, 0.75, -0.2), (0.3, 0.2, -0.9), dict(RELAX, index1=10, index2=14)); return (lambda c: (setattr(c, 'loop', True), c)[1])(keys([(0, lo), (1.8, lo), (2.4, hi), (3.4, hi), (4.0, lo), (5.6, lo)]))
@anim
def drag(): return shot('16_05', 0.62, 1.0, 1.0, False)
del R_['drag'], R_['vault']; ORDER = [n for n in ORDER if n in R_]
# ------------------------------------------------------------------ export
def make(n):
    try: c = R_[n](); return n, c, None
    except Exception as e: import traceback; return n, None, traceback.format_exc()
def export(C):
    H, B, o = [], [], 0
    for n, c in C.items():
        q = quats(c).astype('<f4'); p = (c.P - (J[0] if c.meta.get('seat') else 0)).astype('<f4'); H.append(dict(name=n, frames=c.T, loop=bool(c.loop), speed=round(float(c.speed), 3), dir=round(float(c.dir), 1), pace=c.meta.get('pace', 1.0), q=o, p=o + q.nbytes)); B += [q.tobytes(), p.tobytes()]; o += q.nbytes + p.nbytes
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
