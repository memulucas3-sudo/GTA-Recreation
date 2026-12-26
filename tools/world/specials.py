"""Hand-designed places: the Calloway garage, paint shops, fuel stations, the mission warehouse, clock tower, pier, lighthouse..."""
from buildings import *
BR = Mat('#7a4334', 0.88, 0, 'brick'); BR2 = Mat('#5f5148', 0.88, 0, 'brick'); CO = Mat('#97928a', 0.9, 0, 'concrete'); ST = Mat('#34393b', 0.5, 0, 'paintworn'); GV = Mat('#9b9e9c', 0.45, 0, 'galv'); WH = Mat('#b7b2a6', 0.55, 0, 'paintworn'); RD = Mat('#8a3a2e', 0.45, 0, 'paintworn'); YL = Mat('#a3823a', 0.5, 0, 'paintworn'); BL = Mat('#1d3f52', 0.5, 0, 'paintworn'); WD = Mat('#7b634a', 0.8, 0, 'planks'); RB = Mat('#1b1b1a', 0.9, 0, 'rubber'); GLW = Mat('#fff1cc', 0.3, 0, 'smooth', 1); COR = Mat('#7f8a8c', 0.5, 0, 'corrugated'); TARM = Mat('#4a4845', 0.95, 0, 'tar')
class Site:
    """Local frame: x right, y back, z up; origin at the front centre on the pavement line, -y faces the street."""
    def __init__(s, o, pos, y, yaw): s.o = o; s.pos = np.array(pos, float); s.y = y; s.yaw = yaw; s.M = Mesh(); s.co, s.si = math.cos(yaw), math.sin(yaw)
    def w(s, x, y, z=0): gz = -y; return np.array([s.pos[0] + x * s.co + gz * s.si, s.y + z, s.pos[1] - x * s.si + gz * s.co])
    def box(s, a, b, m, bev=0.0, col=True): s.M.box(a, b, bev, m); a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2; h = np.abs(b - a) / 2; col and s.o.cbox(s.w(*c), (h[0], h[2], h[1]), s.yaw); return s
    def done(s): put(s.o.trim, kit_arrays(s.M), (s.pos[0], s.y, s.pos[1]), s.yaw)
    def sign(s, n, x, y, z, w, h, emit=0.7): p = s.w(x, y, z); atlas(s.o.atlas, n, p, (s.co, 0, -s.si), (0, 1, 0), w, h, emit)
def tyre(M, x, y, z, r=0.34, w=0.22, flat=True, m=RB):
    if flat: M.lathe([(r * 0.62, 0), (r * 0.95, 0), (r, w * 0.2), (r, w * 0.8), (r * 0.95, w), (r * 0.62, w)], 18, 'z', (x, y, z), m, caps=False); M.lathe([(r * 0.62, w * 0.9), (r * 0.58, w * 0.4), (0.0, w * 0.4)], 18, 'z', (x, y, z), GV, caps=False)
    else: M.lathe([(r * 0.62, 0), (r * 0.95, 0), (r, w * 0.2), (r, w * 0.8), (r * 0.95, w), (r * 0.62, w)], 18, 'y', (x, y, z), m, caps=False)
def shelter_shell(S, W, Dp, Hh, wall, doors, t=0.28, roof=TARM, back=True):
    """Box building with real door openings in the front wall: doors = [(x0, x1, height)]."""
    xs = [-W / 2] + [v for d in doors for v in (d[0], d[1])] + [W / 2]
    for i in range(0, len(xs), 2): S.box((xs[i], 0, -0.6), (xs[i + 1], t, Hh), wall) if xs[i + 1] - xs[i] > 0.01 else None
    for d in doors: S.box((d[0], 0, d[2]), (d[1], t, Hh), wall)
    S.box((-W / 2, 0, -0.6), (-W / 2 + t, Dp, Hh), wall); S.box((W / 2 - t, 0, -0.6), (W / 2, Dp, Hh), wall); S.box((-W / 2, Dp - t, -0.6), (W / 2, Dp, Hh), wall); S.box((-W / 2, 0, Hh - 0.02), (W / 2, Dp, Hh + 0.25), roof); S.box((-W / 2 + t, t, -0.4), (W / 2 - t, Dp - t, 0.02), Mat('#6f6b64', 0.75, 0, 'concrete')); S.box((-W / 2 - 0.15, -0.15, Hh + 0.2), (W / 2 + 0.15, 0.2, Hh + 0.75), CO, 0.02, False); [S.box((x - 0.1, 0, Hh + 0.2), (x + 0.1, Dp, Hh + 0.7), wall, 0, False) for x in (-W / 2 + 0.1, W / 2 - 0.1)]; S.box((-W / 2, Dp - 0.2, Hh + 0.2), (W / 2, Dp, Hh + 0.7), wall, 0, False)
def garage(o, pos, y, yaw):
    S = Site(o, pos, y, yaw); W, Dp, Hh = 21.0, 13.0, 5.6; shelter_shell(S, W, Dp, Hh, BR, [(-9.2, -4.6, 4.1), (-3.4, 1.2, 4.1), (3.6, 4.7, 2.3), (6.1, 9.3, 2.45)]); M = S.M; S.box((6.1, 0, -0.6), (9.3, 0.28, 1.2), BR)
    for x0, x1 in ((-9.2, -4.6), (-3.4, 1.2)): M.box((x0 - 0.18, -0.06, 0), (x0, 0.32, 4.25), 0.01, ST); M.box((x1, -0.06, 0), (x1 + 0.18, 0.32, 4.25), 0.01, ST); M.box((x0 - 0.18, -0.06, 4.1), (x1 + 0.18, 0.4, 4.4), 0.01, ST)
    [M.box((-9.2, 0.12, 2.6 + i * 0.25), (-4.6, 0.2, 2.6 + i * 0.25 + 0.235), 0.02, BL) for i in range(6)]; [M.box((-3.4, 0.12, 3.5 + i * 0.2), (1.2, 0.2, 3.5 + i * 0.2 + 0.18), 0.02, BL) for i in range(3)]
    M.box((3.6, 0.1, 0), (4.7, 0.16, 2.3), 0.01, BL); M.box((3.75, 0.08, 1.2), (4.55, 0.12, 2.1), 0.005, Mat('#2b3a40', 0.1)); M.box((5.95, -0.10, 1.10), (9.45, 0.02, 1.20), 0.012, CO); M.box((5.95, -0.05, 2.45), (9.45, 0.02, 2.62), 0.01, ST); [M.box((x, -0.04, 1.2), (x + 0.1, 0.10, 2.47), 0.006, ST) for x in (6.0, 9.3)]; [M.box((x - 0.025, 0.02, 1.2), (x + 0.025, 0.07, 2.45), 0.004, ST) for x in (6.9, 7.7, 8.5)]; M.box((6.1, 0.02, 2.0), (9.3, 0.07, 2.04), 0.004, ST)
    S.sign('shop44', 0, -0.17, 4.98, 9.6, 1.2, 0.8)
    import garage_in, indoors; L, stain = garage_in.fit_out(S); garage_in.signs(S); indoors.furnish(S, ((-10.24, 0.26, 0.0), (10.24, 12.74, 5.6)), L, 0.8, floor_stain=stain); o.lights.append((*S.w(-4, -3)[[0, 2]], 12, (1.0, 0.8, 0.5), 0.7))
    return dict(S=S, door=S.w(4.15, -1.6), bay=S.w(-1.1, 5.5), inside=S.w(-1.1, 9.0), bench=S.w(-0.5, 10.6), yard=S.w(-6, -7), yaw=yaw, office=S.w(6.5, 3.3))
def paintshop(o, pos, y, yaw, sg_='shop42'):
    S = Site(o, pos, y, yaw); W, Dp, Hh = 9.5, 11.0, 4.9; shelter_shell(S, W, Dp, Hh, Mat('#c9c6bc', 0.7, 0, 'brick'), [(-2.4, 2.4, 3.6)]); M = S.M; c = Mat('#0b5fae', 0.4, 0, 'paintworn'); yl = Mat('#e8bd2a', 0.4, 0, 'paintworn'); M.box((-4.76, -0.03, 0), (-2.5, 0.0, 1.1), 0, c); M.box((2.5, -0.03, 0), (4.76, 0, 1.1), 0, c); M.box((-4.76, -0.035, 1.1), (4.76, -0.01, 1.22), 0, yl)
    for x in (-2.55, 2.55): M.box((x - 0.14, -0.1, 0), (x + 0.14, 0.32, 3.75), 0.01, yl)
    M.box((-2.7, -0.1, 3.6), (2.7, 0.35, 3.85), 0.01, yl); S.sign(sg_, 0, -0.17, 4.55, 6.6, 0.95, 0.9); [M.box((-4.3, 1.5 + i * 1.7, 0.25), (-4.2, 2.6 + i * 1.7, 2.3), 0.01, Mat(h, 0.3, 0, 'paintworn')) for i, h in enumerate(('#c43a2a', '#e2a72a', '#2f8a6a', '#2f5fae', '#7a3a8a'))]
    [M.lathe([(0.0, 0), (0.17, 0), (0.17, 0.4), (0, 0.4)], 12, 'z', (3.9, 2 + i * 0.5, 0.02), Mat(h, 0.35, 0.0, 'paintworn')) for i, h in enumerate(('#c43a2a', '#e2a72a', '#2f8a6a', '#2f5fae', '#d9d6cc', '#222222'))]; [M.box((x - 0.12, 1, 4.4), (x + 0.12, 10, 4.5), 0, GLW) for x in (-1.8, 1.8)]; [M.box((x - 0.05, 0.6, 0.021), (x + 0.05, 10, 0.026), 0, yl) for x in (-2.0, 2.0)]; S.done(); o.lights.append((*S.w(0, -3)[[0, 2]], 9, (0.8, 0.9, 1.0), 0.6)); return dict(S=S, bay=S.w(0, 6.0), door=S.w(0, -2.5), yaw=yaw)
def fuel(o, pos, y, yaw):
    """Forecourt: canopy, pumps are props; kiosk with a real shopfront."""
    S = Site(o, pos, y, yaw); M = S.M; red = Mat('#0f6a4a', 0.4, 0, 'paintworn'); S.box((-9, 3.0, 4.9), (9, 11.0, 5.75), WH, 0.03, False); M.box((-9.05, 2.95, 5.05), (9.05, 11.05, 5.45), 0, red); [S.box((x - 0.2, 7 - 0.2, 0), (x + 0.2, 7 + 0.2, 4.9), WH, 0.02) for x in (-5.5, 5.5)]; [M.box((x - 0.55, yy - 0.55, 4.86), (x + 0.55, yy + 0.55, 4.905), 0, GLW) for x in (-6.5, -2.2, 2.2, 6.5) for yy in (5, 9)]; [S.box((x - 1.9, 6.45, 0), (x + 1.9, 7.55, 0.16), CO, 0.04) for x in (-5.5, 0, 5.5) if x]; S.sign('shop40', 0, 2.93, 5.33, 5.2, 0.62, 1.0)
    c = [S.w(x, yy)[[0, 2]] for x, yy in ((-5, 14.5), (5, 14.5), (5, 20), (-5, 20))]; P = np.array(c); a = 0
    for i, (p, q) in enumerate(zip(P, np.roll(P, -1, 0))):
        d = (q - p) / np.hypot(*(q - p)); mid = (p + q) / 2; cen = P.mean(0); n = np.array([d[1], -d[0]]); A_, B_ = (p, q) if n @ (mid - cen) > 0 else (q, p); nb = 2 if i % 2 == 0 else 1; wall(o.facade, A_, B_, y - 0.6, y + 4.0, TX['shop_glass'] if i == 0 else TX['render_blank'], nb, 0, 1, (WI['fine'], srgb('#a9a59a')), 0.37, y)
    flat(o.trim, sg.Polygon(P), y + 4.0, TARM); ring(o.trim, P[::-1] if not sg.Polygon(P).exterior.is_ccw else P, y + 4.0, [(0, -0.35), (0.15, -0.3), (0.15, 0.25), (0, 0.3)], red); o.cprism(P if sg.Polygon(P).exterior.is_ccw else P[::-1], y - 0.6, y + 4.1); S.done(); o.lights += [(*S.w(x, 7)[[0, 2]], 11, (0.95, 1.0, 0.92), 0.9) for x in (-5, 5)]; return dict(S=S, pumps=[(S.w(x, 7), yaw) for x in (-6.4, -4.6, 4.6, 6.4)], door=S.w(0, 13.2), yaw=yaw)
def warehouse(o, pos, y, yaw, W=34.0, Dp=46.0, Hh=9.0):
    """Drive-through dock shed with a mezzanine; the story uses its interior."""
    S = Site(o, pos, y, yaw); M = S.M; t = 0.25; dw = 4.5; wl = Mat('#8a979b', 0.5, 0, 'corrugated', 0, 0.06); S.box((-W / 2, 0, -0.6), (W / 2, Dp, 0.03), Mat('#6a6862', 0.72, 0, 'concrete', 0, 0.10))
    # what the years leave on a dock floor: cast in bays, lanes for the forklifts, oil, tyre marks, patches
    r_ = np.random.default_rng(9); jt = Mat('#26251f', 0.95, 0, 'tar'); ln = Mat('#94803f', 0.85, 0, 'paintworn', 0, 0.3); [M.box((-W / 2 + 0.3, yy - 0.012, 0.03), (W / 2 - 0.3, yy + 0.012, 0.0325), 0, jt) for yy in np.arange(5.75, Dp - 1, 5.75)]; [M.box((x - 0.012, 0.3, 0.03), (x + 0.012, Dp - 0.3, 0.0325), 0, jt) for x in (-11.33, -5.67, 0.0, 5.67, 11.33)]
    for x in (-5.2, 5.2):
        yy = 0.6
        while yy < Dp - 1.6: q_ = r_.uniform(1.2, 3.4); M.box((x - 0.06, yy, 0.03), (x + 0.06, min(yy + q_, Dp - 0.6), 0.034), 0, ln); yy += q_ + (r_.uniform(0.1, 0.9) if r_.random() < 0.6 else 0.02)
    for yy in (0, Dp - t): S.box((-W / 2, yy, 0), (-dw, yy + t, Hh), wl); S.box((dw, yy, 0), (W / 2, yy + t, Hh), wl); S.box((-dw, yy, 5.4), (dw, yy + t, Hh), wl); [M.box((x - 0.2, yy - 0.08, 0), (x + 0.2, yy + t + 0.08, 5.5), 0.01, YL) for x in (-dw, dw)]; M.box((-dw - 0.2, yy - 0.1, 5.4), (dw + 0.2, yy + t + 0.1, 5.8), 0.01, YL)
    for x in (-W / 2, W / 2 - t): S.box((x, 0, 0), (x + t, Dp, Hh), wl)
    rise = 3.4; LP = []
    for s in (-1, 1):
        A = [(s * (W / 2 + 0.5), -0.5, Hh - 0.1), (s * (W / 2 + 0.5), Dp + 0.5, Hh - 0.1), (0, Dp + 0.5, Hh + rise), (0, -0.5, Hh + rise)]; M.add(A, [(0, 1, 2, 3), (3, 2, 1, 0)], False, Mat('#6b7273', 0.55, 0, 'corrugated')); o.solid([S.w(*p) for p in A], (0, 1, 0))
    for yy in (0.1, Dp - 0.1): M.add([(-W / 2, yy, Hh), (W / 2, yy, Hh), (0, yy, Hh + rise)], [(0, 1, 2), (2, 1, 0)], False, wl)
    n = 7
    for i in range(n):
        yy = 2 + i * (Dp - 4) / (n - 1)
        for x in (-W / 2 + 0.5, W / 2 - 0.5): S.box((x - 0.18, yy - 0.18, 0), (x + 0.18, yy + 0.18, Hh), ST, 0)
        [M.tube([(s * (W / 2 - 0.4), yy, Hh - 0.4), (0, yy, Hh + rise - 0.45)], 0.12, 4, ST) for s in (-1, 1)]; M.tube([(-W / 2 + 0.4, yy, Hh - 0.4), (W / 2 - 0.4, yy, Hh - 0.4)], 0.08, 4, ST); [M.tube([(k * 4.0, yy, Hh - 0.4), (k * 4.0 + 2.0, yy, Hh - 0.4 + (rise - 0.1) * (1 - abs(k * 4.0 + 2.0) / (W / 2)))], 0.05, 4, ST) for k in range(-4, 4)]
        if i % 2 == 0: [(M.lathe([(0.06, 0.4), (0.2, 0.32), (0.42, 0)], 12, 'z', (x, yy + 1, 6.6), GV, caps=False), M.sphere(0.16, 8, (x, yy + 1, 6.66), mat=GLW), M.tube([(x, yy + 1, 7), (x, yy + 1, Hh)], 0.015, 3, ST), LP.append(dict(p=(x, yy + 1, 6.55), k=17.0, col=(1.0, 0.86, 0.66), r=0.25))) for x in (-8, 8)]
    # mezzanine office with stairs on the right
    S.box((8, Dp - 12, 3.4), (W / 2 - t, Dp - t, 3.65), Mat('#8a8378', 0.7, 0, 'planks')); [S.box((x - 0.12, yy - 0.12, 0), (x + 0.12, yy + 0.12, 3.4), ST) for x in (8.2,) for yy in (Dp - 11.8, Dp - 6, Dp - 0.6)]; n = 16
    # steel stairs: grating treads between two channels, a rail on either side; solid like a flight of steps
    y0_ = Dp - 12 - n * 0.3; gr = Mat('#4a4f52', 0.5, 0, 'galv', 0, 0.1); rh = 3.65 / n
    for i in range(n):
        a_, b_ = np.array((8.4, y0_ + i * 0.3, max(0.0, (i - 1) * rh))), np.array((10.2, y0_ + (i + 1) * 0.3, (i + 1) * rh)); o.cbox(S.w(*((a_ + b_) / 2)), ((b_ - a_)[0] / 2, (b_ - a_)[2] / 2, (b_ - a_)[1] / 2), yaw); zt = (i + 1) * rh; yb = y0_ + i * 0.3
        M.box((8.44, yb - 0.03, zt - 0.035), (10.16, yb + 0.27, zt - 0.004), 0, gr); M.box((8.44, yb - 0.035, zt - 0.05), (10.16, yb - 0.012, zt), 0, YL); [M.box((x_, yb - 0.02, zt - 0.075), (x_ + 0.012, yb + 0.26, zt - 0.035), 0, ST) for x_ in (8.9, 9.3, 9.7)]
    for x_ in (8.36, 10.16): M.prism([(y0_ - 0.12, 0.0), (y0_ + 0.22, 0.0), (Dp - 12, 3.40), (Dp - 12, 3.65), (Dp - 12.12, 3.69), (y0_ - 0.12, 0.24)], 0.07, 'x', (x_, 0, 0), ST)
    for x_ in (8.40, 10.20):
        for h_, w_ in ((0.98, 0.024), (0.52, 0.016)): M.tube([(x_, y0_ - 0.05, rh + h_ - 0.05), (x_, Dp - 12, 3.65 + h_)], w_, 6, YL)
        [M.tube([(x_, y0_ + q_ * 0.96 + 0.05, (q_ * 3.2 + 0.6) * rh), (x_, y0_ + q_ * 0.96 + 0.05, (q_ * 3.2 + 0.6) * rh + 1.0)], 0.02, 6, YL) for q_ in range(6)]
    # the open front of the gallery gets a rail as well
    [M.tube([(10.24, Dp - 11.97, 3.65 + h_), (W / 2 - t, Dp - 11.97, 3.65 + h_)], w_, 6, YL) for h_, w_ in ((1.02, 0.024), (0.55, 0.016))]; [M.tube([(x_, Dp - 11.97, 3.65), (x_, Dp - 11.97, 4.67)], 0.02, 6, YL) for x_ in np.linspace(10.24, W / 2 - t - 0.06, 6)]; M.box((10.24, Dp - 11.99, 3.65), (W / 2 - t, Dp - 11.95, 3.76), 0, YL); o.cbox(S.w((10.24 + W / 2 - t) / 2, Dp - 11.97, 4.2), ((W / 2 - t - 10.24) / 2, 0.55, 0.04), yaw)
    [M.box((8.0, yy - 0.02, 3.65), (8.05, yy + 0.02, 4.7), 0, YL) for yy in np.arange(Dp - 11.9, Dp - 0.5, 1.2)]; M.box((7.98, Dp - 12, 4.65), (8.07, Dp - t, 4.72), 0, YL); o.cbox(S.w(8.02, Dp - 6, 4.2), (0.04, 0.55, 6), yaw); S.box((12, Dp - 4.2, 3.65), (15, Dp - 3.2, 4.45), Mat('#5b4433', 0.6, 0, 'grain'), 0.01); M.box((13.2, Dp - 3.9, 4.45), (13.7, Dp - 3.5, 4.51), 0.01, Mat('#7b1f1a', 0.6, 0, 'leather')); S.box((10.6, Dp - 1.2, 3.65), (12.0, Dp - 0.4, 5.6), GV, 0.01)
    for k in range(4):                                       # pallet racking
        yy = 7 + k * 6.5
        if yy + 5 > Dp - 13: continue
        for z in (0.1, 2.2, 4.3): S.box((-W / 2 + 1.0, yy, z), (-W / 2 + 2.4, yy + 5, z + 0.1), Mat('#b5592a', 0.5, 0, 'paintworn'), 0, z < 3)
        for z in (0.1, 2.2): [M.box((-W / 2 + 1.1, yy + 0.2 + q * 1.6, z + 0.1), (-W / 2 + 2.3, yy + 1.5 + q * 1.6, z + 0.1 + 0.9 + 0.3 * ((q + k) % 3)), 0.01, Mat(['#a58457', '#8d6f49', '#b89868'][(q + k) % 3], 0.85, 0, 'planks')) for q in range(3)]
        [M.box((-W / 2 + x, yy + q, 0), (-W / 2 + x + 0.1, yy + q + 0.1, 5.4), 0, BL) for x in (1.0, 2.3) for q in (0, 4.9)]
    import indoors; LP += [dict(p=(12.6, Dp - 6, 6.6), k=16.0, col=(1.0, 0.78, 0.48), r=0.2)]; M.lathe([(0.04, 0.24), (0.12, 0.18), (0.30, 0)], 14, 'z', (12.6, Dp - 6, 6.6), BL, caps=False); M.sphere(0.09, 8, (12.6, Dp - 6, 6.68), mat=GLW); M.tube([(12.6, Dp - 6, 6.8), (12.6, Dp - 6, Hh)], 0.012, 3, ST); indoors.furnish(S, lambda c: abs(c[0]) < W / 2 - t + 0.02 and t - 0.02 < c[1] < Dp - t + 0.02 and 0.0 < c[2] < Hh - 0.04 + (rise) * (1 - abs(c[0]) / (W / 2 + 0.5)) - 0.02, LP, 1.5, plan=(-W / 2, 0, W / 2, Dp, Hh - 0.5), sky_in=0.45)
    S.sign('shop47', 0, -0.12, 7.0, 11, 1.4, 0.8); o.lights += [(*S.w(0, yy)[[0, 2]], 16, (1.0, 0.9, 0.7), 0.5) for yy in (-4, 10, 24, 38, 50)]; return dict(S=S, front=S.w(0, -8), centre=S.w(0, 23), office=S.w(13.4, Dp - 6, 3.65), stairs=S.w(9.3, Dp - 18), back=S.w(0, Dp + 6), yaw=yaw)
def archring(w, h, t, n=12):
    """Outline (x, z) of a round-arched frame: inner half width w, springing at h, t wide"""
    a = [math.pi * q / n for q in range(n + 1)]; return [(-w - t, 0), (-w - t, h)] + [(-(w + t) * math.cos(q), h + (w + t) * math.sin(q)) for q in a[1:-1]] + [(w + t, h), (w + t, 0), (w, 0), (w, h)] + [(w * math.cos(q), h + w * math.sin(q)) for q in a[1:-1]] + [(-w, h), (-w, 0)]
def archleaf(w, h, n=10): return [(-w, 0)] + [(-w * math.cos(math.pi * q / n), h + w * math.sin(math.pi * q / n)) for q in range(n + 1)] + [(w, 0)]
def clocktower(o, x, z, y):
    S = Site(o, (x, z), y, 0.0); M = S.M; c = Mat('#8f8268', 0.86, 0, 'stone', 0, 0.10); c2 = Mat('#a3977c', 0.84, 0, 'stone', 0, 0.08); dk = Mat('#6b6252', 0.9, 0, 'stone', 0, 0.08); g = Mat('#4b6f62', 0.62, 0, 'galv'); wd = Mat('#3a2719', 0.62, 0, 'planks', 0, 0.15); lv = Mat('#2b2a26', 0.8, 0, 'planks')
    S.box((-3.12, -3.12, -1), (3.12, 3.12, 5), dk, 0); S.box((-3.42, -3.42, -1), (3.42, 3.42, 0.55), dk, 0.06); M.box((-3.34, -3.34, 0.55), (3.34, 3.34, 0.72), 0.06, c)
    for q in range(8): zz = 0.74 + q * 0.53; M.box((-3.2, -3.2, zz), (3.2, 3.2, zz + 0.49), 0.045, c if q % 2 else c2)
    M.box((-3.36, -3.36, 4.98), (3.36, 3.36, 5.12), 0.04, c2); M.box((-3.52, -3.52, 5.12), (3.52, 3.52, 5.34), 0.08, c2); S.box((-2.6, -2.6, 5.34), (2.6, 2.6, 19), BR, 0); M.box((-2.95, -2.95, 5.34), (2.95, 2.95, 5.75), 0.12, c)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for q in range(17): zz = 5.75 + q * 0.779; e = 0.43 if q % 2 else 0.30; M.box((sx * 2.42 - e, sy * 2.42 - e, zz), (sx * 2.42 + e, sy * 2.42 + e, zz + 0.74), 0.03, c if (q + (sx > 0) + (sy > 0)) % 2 else c2)
            M.box((sx * 2.4 - 0.3, sy * 2.4 - 0.3, 24.4), (sx * 2.4 + 0.3, sy * 2.4 + 0.3, 25.9), 0.05, c); M.lathe([(0.34, 25.9), (0.36, 26.02), (0.16, 26.2), (0.20, 26.42), (0.12, 26.62), (0, 26.7)], 8, 'z', (sx * 2.4, sy * 2.4, 0), c2, False)
    for z_ in (9.4, 13.9): M.box((-2.78, -2.78, z_), (2.78, 2.78, z_ + 0.26), 0.06, c2)
    M.box((-2.95, -2.95, 18.55), (2.95, 2.95, 18.8), 0.05, c); M.box((-3.2, -3.2, 19.05), (3.2, 3.2, 19.5), 0.1, c2); M.box((-2.8, -2.8, 19.5), (2.8, 2.8, 24), 0.06, c); M.box((-3.05, -3.05, 23.78), (3.05, 3.05, 24.02), 0.06, c2); M.box((-3.25, -3.25, 24.02), (3.25, 3.25, 24.42), 0.1, c2)
    for ax in range(4):
        R_ = rotm('z', 90 * ax); T = Mesh(); T.box((-1.35, -4.0, -0.4), (1.35, -3.4, 0.24), 0.02, c2); T.box((-1.2, -3.72, 0.24), (1.2, -3.4, 0.48), 0.02, c2); T.prism(archring(0.82, 2.15, 0.30), 0.20, 'y', (0, -3.36, 0.72), c2, bevel=0.02); T.prism(archleaf(0.83, 2.15), 0.05, 'y', (0, -3.25, 0.72), wd); T.box((-0.012, -3.262, 0.74), (0.012, -3.25, 3.6), 0, lv); T.box((-0.17, -3.42, 3.62), (0.17, -3.2, 4.08), 0.03, c); [T.box((s_ * 0.5 - 0.26, -3.275, 1.05 + 1.0 * r_), (s_ * 0.5 + 0.18, -3.25, 1.12 + 1.0 * r_), 0, lv) for s_ in (-1, 1) for r_ in (0, 1)]; T.cyl(0.035, 0.05, 8, (0.12, -3.31, 1.75), 'y', mat=g)
        [T.box((-3.0 + 0.4 * q, -3.12, 18.8), (-2.8 + 0.4 * q, -2.8, 19.05), 0, c) for q in range(15)]
        for z_, h_ in ((6.6, 1.35), (10.6, 1.75), (15.2, 1.75)): T.prism(archring(0.42, h_, 0.17, 8), 0.16, 'y', (0, -2.74, z_), c2); T.prism(archleaf(0.43, h_, 8), 0.02, 'y', (0, -2.625, z_), lv); T.box((-0.68, -2.82, z_ - 0.16), (0.68, -2.58, z_), 0.03, c2); [T.box((-0.42, -2.70, z_ + 0.10 + 0.2 * q), (0.42, -2.63, z_ + 0.16 + 0.2 * q), 0, wd, R=None) for q in range(int((h_ + 0.25) / 0.2))]
        M.merge(T, R_)
    for ax in range(4):
        R_ = rotm('z', 90 * ax); T = Mesh(); T.lathe([(0, 0), (1.55, 0), (1.55, 0.06), (0, 0.06)], 32, 'y', (0, -2.86, 21.8), Mat('#f3ecd6', 0.4, 0, 'smooth', 1)); T.lathe([(1.5, 0), (1.72, 0), (1.72, 0.14), (1.5, 0.14)], 32, 'y', (0, -2.95, 21.8), g); [T.box((math.sin(k * math.pi / 6) * 1.32 - 0.04, -2.92, 21.8 + math.cos(k * math.pi / 6) * 1.32 - 0.1), (math.sin(k * math.pi / 6) * 1.32 + 0.04, -2.87, 21.8 + math.cos(k * math.pi / 6) * 1.32 + 0.1), 0, ST) for k in range(12)]; T.box((-0.05, -2.97, 21.7), (0.05, -2.92, 22.95), 0, ST); T.box((0, -2.97, 21.75), (0.85, -2.93, 21.85), 0, ST, R=rotm('y', 25)); M.merge(T, R_)
    M.lathe([(4.2, 24.4), (2.4, 28.2), (1.0, 32.0), (0.15, 35.4), (0.05, 38.2)], 4, 'z', (0, 0, 0), g, False, False, R=rotm('z', 45)); S.done(); return S
def lighthouse(o, x, z, y):
    S = Site(o, (x, z), y, 0.0); M = S.M; w = Mat('#dcd9d0', 0.6, 0, 'paintworn'); r = Mat('#9e2b22', 0.5, 0, 'paintworn'); rf = lambda h: 3.6 - 1.4 * (h / 22) ** 0.8; hs = np.linspace(0, 22, 11); M.lathe([(4.4, -3), (4.2, 0.6), (3.7, 0.8)], 28, mat=CO, caps=False)
    for i in range(10): M.lathe([(rf(hs[i]), hs[i] + 0.6), (rf(hs[i + 1]), hs[i + 1] + 0.6)], 28, mat=r if i in (2, 3, 6, 7) else w, caps=False)
    M.lathe([(2.2, 22.4), (3.1, 22.7), (3.1, 23.0), (0, 23.0)], 28, mat=ST, caps=False); [M.tube([(math.cos(a) * 3.0, math.sin(a) * 3.0, 23), (math.cos(a) * 3.0, math.sin(a) * 3.0, 24.1)], 0.03, 4, ST) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]; M.tube([(math.cos(a) * 3.0, math.sin(a) * 3.0, 24.1) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.035, 4, ST, closed=True); M.lathe([(1.5, 23), (1.5, 23.9)], 16, mat=r, caps=False); M.lathe([(1.45, 23.9), (1.45, 26.2)], 12, mat=Mat('#cfe6ea', 0.06), caps=False, smooth=False); [M.tube([(math.cos(a) * 1.47, math.sin(a) * 1.47, 23.9), (math.cos(a) * 1.47, math.sin(a) * 1.47, 26.2)], 0.035, 4, ST) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]; M.sphere(0.6, 12, (0, 0, 25), mat=GLW); M.lathe([(1.75, 26.2), (1.2, 27.2), (0.25, 27.8), (0.18, 28.4), (0, 28.5)], 16, mat=r, caps=False)
    [M.box((-0.35, -rf(h) - 0.18, h), (0.35, -rf(h) + 0.3, h + 1.1), 0.03, Mat('#26343a', 0.1)) for h in (6, 12, 18)]; M.box((-0.6, -4.0, 0.6), (0.6, -3.3, 2.9), 0.03, Mat('#3b2a1e', 0.6, 0, 'planks')); S.done(); an = np.linspace(0, 2 * math.pi, 12, endpoint=False); o.cprism(np.stack([x + np.cos(an) * 4.2, z + np.sin(an) * 4.2], -1), y - 3, y + 23, occ=False); return S
def construction(o, poly, y, ang):
    """Half-finished concrete frame you can climb, with a tower crane."""
    c = poly.centroid; S = Site(o, (c.x, c.y), y, -ang); M = S.M; nx, ny, fh = 4, 3, 3.6; W, Dp = 24.0, 18.0; fl = 5
    for f in range(fl + 1):
        z = f * fh
        if f: x1 = W / 2 if f < 4 else 2.0; S.box((-W / 2, -Dp / 2, z - 0.25), (x1, Dp / 2 - 3.2, z), CO, 0.01); S.box((-W / 2 + 3.0, Dp / 2 - 3.2, z - 0.25), (x1, Dp / 2, z), CO, 0.01)
        if f == fl: S.box((-W / 2 + 1.4, Dp / 2 - 1.3, z - 0.25), (-W / 2 + 3.0, Dp / 2, z), CO, 0.01)          # landing at the head of the last flight
        if f < fl:
            for i in range(nx + 1):
                for j in range(ny + 1):
                    x, yy = -W / 2 + 0.35 + i * (W - 0.7) / nx, -Dp / 2 + 0.35 + j * (Dp - 0.7) / ny
                    if f >= 4 and x > 2: continue
                    S.box((x - 0.25, yy - 0.25, z), (x + 0.25, yy + 0.25, z + fh - 0.25), CO, 0.015)
                    if f == fl - 1: [M.tube([(x + a, yy + b, z + fh - 0.3), (x + a, yy + b, z + fh + 0.9)], 0.014, 4, rk.RUST) for a in (-0.15, 0.15) for b in (-0.15, 0.15)]
            n = 12; [S.box((-W / 2 + 0.1 + (1.3 if f % 2 else 0), Dp / 2 - 3.2 + 0.0 + (i if f % 2 == 0 else n - 1 - i) * 0.26, z + i * fh / n), (-W / 2 + 1.4 + (1.3 if f % 2 else 0), Dp / 2 - 3.2 + ((i if f % 2 == 0 else n - 1 - i) + 1) * 0.26, z + (i + 1) * fh / n), CO) for i in range(n)]
        if 0 < f < fl: [M.box((-W / 2 + i * 3.0 - 0.03, -Dp / 2 - 0.03, z), (-W / 2 + i * 3.0 + 0.03, -Dp / 2 + 0.03, z + 1.1), 0, YL) for i in range(9)]; [M.box((-W / 2, -Dp / 2 - 0.02, z + q), (W / 2, -Dp / 2 + 0.02, z + q + 0.05), 0, YL) for q in (0.55, 1.05)]
    cx, cy = W / 2 + 6, 2.0; k = 0.9; top = 44; S.box((cx - 2.2, cy - 2.2, -0.5), (cx + 2.2, cy + 2.2, 0.8), CO, 0.03); o.cbox(S.w(cx, cy, 20), (k, 22, k), S.yaw)
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): M.box((cx + a * k - 0.08, cy + b * k - 0.08, 0), (cx + a * k + 0.08, cy + b * k + 0.08, top), 0, YL)
    for i in range(int(top / 1.8)):
        z = i * 1.8; s = 1 if i % 2 else -1; [M.tube([(cx - k * s, cy + b * k, z), (cx + k * s, cy + b * k, z + 1.8)], 0.045, 4, YL, False) for b in (-1, 1)]; [M.tube([(cx + a * k, cy - k * s, z), (cx + a * k, cy + k * s, z + 1.8)], 0.045, 4, YL, False) for a in (-1, 1)]
    M.box((cx - 1.3, cy - 1.3, top), (cx + 1.3, cy + 1.3, top + 1.2), 0.03, YL); M.box((cx + 1.0, cy - 2.6, top + 0.2), (cx + 2.4, cy - 1.0, top + 2.3), 0.05, WH); M.box((cx + 1.1, cy - 2.65, top + 1.0), (cx + 2.3, cy - 2.6, top + 2.0), 0, Mat('#26343a', 0.1)); J = 38
    for (yy, z) in ((-0.6, 1.4), (0.6, 1.4), (0, 2.8)): M.box((cx - J, cy + yy - 0.06, top + z - 0.06), (cx + 13, cy + yy + 0.06, top + z + 0.06), 0, YL)
    for i in range(int((J + 13) / 1.7)): x = cx - J + i * 1.7; [M.tube([(x, cy + b, top + 1.4), (x + 0.85, cy, top + 2.8), (x + 1.7, cy + b, top + 1.4)], 0.04, 3, YL, False) for b in (-0.6, 0.6)]
    M.tube([(cx, cy, top + 2), (cx, cy, top + 8)], 0.2, 5, YL); [M.tube([(cx, cy, top + 8), (cx + q, cy, top + 2.8)], 0.04, 4, ST) for q in (-J * 0.65, 11)]; M.box((cx + 9.5, cy - 1.1, top - 1.2), (cx + 12.5, cy + 1.1, top + 1.3), 0.03, CO); M.tube([(cx - 24, cy, top + 1.3), (cx - 24, cy, top - 16)], 0.03, 4, ST); M.box((cx - 25.6, cy - 0.5, top - 17), (cx - 22.4, cy + 0.5, top - 16.6), 0.02, rk.RUST); S.done(); return S
def pier(o_at, x, z0, z1, y, H):
    """Timber pleasure pier running south from the boardwalk; the big wheel is a separate animated scene."""
    o = o_at(x, z0); S = Site(o, (x, z0), y, 0.0); M = S.M; L_ = z1 - z0; pl = Mat('#8a765d', 0.85, 0, 'planks'); w = 9.0
    def seg(a, b, ww, cx=0): S.box((cx - ww, -b, -0.35), (cx + ww, -a, 0.0), pl, 0)
    seg(0, L_, w); seg(L_ - 44, L_, 22)
    for i in range(int(L_ / 7)): [M.tube([(sx * (w - 0.8), -3 - i * 7, -0.3), (sx * (w - 0.8), -3 - i * 7, -9)], 0.22, 7, Mat('#5b4a38', 0.9, 0, 'grain'), False) for sx in (-1, 0, 1)]
    for i in range(6): [M.tube([(sx * 21, -(L_ - 42) - i * 8, -0.3), (sx * 21, -(L_ - 42) - i * 8, -9)], 0.25, 7, Mat('#5b4a38', 0.9, 0, 'grain'), False) for sx in (-1, -0.5, 0.5, 1)]
    def rail(p, q):
        p, q = np.array(p, float), np.array(q, float); l = np.hypot(*(q - p)); n = max(1, int(l / 1.8)); d = (q - p) / l; a = math.degrees(math.atan2(d[1], d[0]))
        for i in range(n + 1): c = p + (q - p) * i / n; M.box((c[0] - 0.05, c[1] - 0.05, 0), (c[0] + 0.05, c[1] + 0.05, 1.05), 0.008, WH)
        for z in (0.35, 0.68, 1.02): M.tube([(*p, z), (*q, z)], 0.028, 4, WH, False)
        c = (p + q) / 2; hx, hy = abs(q - p) / 2 + 0.05; o.cbox(S.w(c[0], c[1], 0.55), (hx, 0.55, hy), 0)
    e = -(L_ - 44); [rail((s * (w - 0.1), 0), (s * (w - 0.1), e)) for s in (-1, 1)]; [rail((s * (w - 0.1), e), (s * 21.9, e)) for s in (-1, 1)]; [rail((s * 21.9, e), (s * 21.9, -L_)) for s in (-1, 1)]; rail((-21.9, -L_), (21.9, -L_)); 
    for i, (sx, yy, n, cc) in enumerate(((-1, -26, 'shop35', '#8a5a5e'), (1, -40, 'shop32', '#8b5a41'), (-1, -58, 'shop30', '#8f7a4c'), (1, -72, 'shop19', '#5c6470'))):
        cx = sx * 6.4; S.box((cx - 1.9, yy - 2, 0), (cx + 1.9, yy + 2, 1.05), Mat(cc, 0.6, 0, 'planks'), 0.02); S.box((cx + sx * 1.6, yy - 2, 1.05), (cx + sx * 1.9, yy + 2, 2.9), Mat(cc, 0.6, 0, 'planks'), 0.01); [M.box((cx + a * 1.8 - 0.06, yy + b * 1.9 - 0.06, 1), (cx + a * 1.8 + 0.06, yy + b * 1.9 + 0.06, 2.9), 0, WH) for a in (-1, 1) for b in (-1, 1)]; M.box((cx - 2.3, yy - 2.4, 2.9), (cx + 2.3, yy + 2.4, 3.05), 0.02, WH); p = S.w(cx - sx * 2.32, yy, 3.4); atlas(o.atlas, n, p, (0, 0, sx * 1.0), (0, 1, 0), 4.4, 0.62, 1.0); M.box((cx - sx * 2.25 - 0.04, yy - 2.25, 3.05), (cx - sx * 2.25 + 0.04, yy + 2.25, 3.75), 0, ST); o.lights.append((x + cx - sx * 3, z0 - yy, 7, (1.0, 0.7, 0.5), 0.7))
    S.done(); return dict(wheel=(x, y, z1 - 22))
