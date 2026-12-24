"""Hand-designed places: the Calloway garage, paint shops, fuel stations, the mission warehouse, clock tower, pier, lighthouse..."""
from buildings import *
BR = Mat('#7a4334', 0.88, 0, 'brick'); BR2 = Mat('#5f5148', 0.88, 0, 'brick'); CO = Mat('#97928a', 0.9, 0, 'concrete'); ST = Mat('#34393b', 0.5, 0, 'paintworn'); GV = Mat('#9b9e9c', 0.45, 0, 'galv'); WH = Mat('#d2cfc6', 0.55, 0, 'paintworn'); RD = Mat('#a83226', 0.45, 0, 'paintworn'); YL = Mat('#c9962a', 0.5, 0, 'paintworn'); BL = Mat('#1d3f52', 0.5, 0, 'paintworn'); WD = Mat('#7b634a', 0.8, 0, 'planks'); RB = Mat('#1b1b1a', 0.9, 0, 'rubber'); GLW = Mat('#fff1cc', 0.3, 0, 'smooth', 1); COR = Mat('#7f8a8c', 0.5, 0, 'corrugated'); TARM = Mat('#4a4845', 0.95, 0, 'tar')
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
    S = Site(o, pos, y, yaw); W, Dp, Hh = 21.0, 13.0, 5.6; shelter_shell(S, W, Dp, Hh, BR, [(-9.2, -4.6, 4.1), (-3.4, 1.2, 4.1), (3.6, 4.7, 2.3)]); M = S.M
    for x0, x1 in ((-9.2, -4.6), (-3.4, 1.2)): M.box((x0 - 0.18, -0.06, 0), (x0, 0.32, 4.25), 0.01, ST); M.box((x1, -0.06, 0), (x1 + 0.18, 0.32, 4.25), 0.01, ST); M.box((x0 - 0.18, -0.06, 4.1), (x1 + 0.18, 0.4, 4.4), 0.01, ST)
    [M.box((-9.2, 0.12, 2.6 + i * 0.25), (-4.6, 0.2, 2.6 + i * 0.25 + 0.235), 0.02, BL) for i in range(6)]; [M.box((-3.4, 0.12, 3.5 + i * 0.2), (1.2, 0.2, 3.5 + i * 0.2 + 0.18), 0.02, BL) for i in range(3)]
    M.box((3.6, 0.1, 0), (4.7, 0.16, 2.3), 0.01, BL); M.box((3.75, 0.08, 1.2), (4.55, 0.12, 2.1), 0.005, Mat('#2b3a40', 0.1)); M.box((6.0, -0.04, 1.1), (9.4, 0.3, 2.9), 0.01, ST); M.box((6.1, -0.05, 1.2), (9.3, -0.03, 2.8), 0, Mat('#26343a', 0.08)); [M.box((x - 0.03, -0.07, 1.15), (x + 0.03, 0, 2.85), 0, ST) for x in (7.2, 8.25)]
    S.sign('shop44', 0, -0.17, 4.98, 9.6, 1.2, 0.8); S.sign('bill4', -7.7, 12.7, 3.0, 3.0, 1.5, 0.15)
    # interior: two-post lift, benches, tool wall, tyres, lamps, compressor
    for x in (-8.5, -5.3): S.box((x - 0.18, 6.8, 0), (x + 0.18, 7.2, 3.6), RD, 0.02); M.box((x - 0.35, 6.7, 0), (x + 0.35, 7.3, 0.08), 0.01, ST); M.box((min(x, x + (1.1 if x < -7 else -1.1)), 6.92, 0.22), (max(x, x + (1.1 if x < -7 else -1.1)), 7.08, 0.34), 0.01, YL)
    M.box((-8.5, 6.95, 3.5), (-5.3, 7.05, 3.7), 0.01, RD); S.box((-3.2, 11.6, 0), (2.2, 12.6, 0.92), WD, 0.01); M.box((-3.3, 11.5, 0.9), (2.3, 12.7, 0.98), 0.01, Mat('#6a5038', 0.7, 0, 'grain')); M.box((-3.2, 12.66, 1.2), (2.2, 12.71, 2.7), 0, Mat('#8a7a5c', 0.8, 0, 'grain'))
    r = np.random.default_rng(3)
    for i in range(16): x = -3.0 + i * 0.33; l = r.uniform(0.25, 0.6); M.box((x - 0.02, 12.61, 2.5 - l), (x + 0.02, 12.65, 2.5), 0.005, [GV, RD, ST][i % 3]); M.box((x - 0.05, 12.6, 2.5 - l - 0.08), (x + 0.05, 12.65, 2.5 - l), 0.01, GV)
    S.box((2.9, 11.5, 0), (4.1, 12.4, 1.35), RD, 0.02); [M.box((2.95, 11.47, 0.15 + i * 0.2), (4.05, 11.5, 0.31 + i * 0.2), 0.005, Mat('#8f2a20', 0.4, 0, 'paintworn')) for i in range(6)]; [M.box((3.2, 11.44, 0.21 + i * 0.2), (3.8, 11.47, 0.235 + i * 0.2), 0, GV) for i in range(6)]
    [tyre(M, 9.4, 11.6, i * 0.23) for i in range(6)]; [tyre(M, 8.55, 11.9, i * 0.23) for i in range(4)]; S.box((8.2, 11.2, 0), (10.0, 12.4, 1.3), RB, 0) if False else o.cbox(S.w(9.0, 11.8, 0.7), (0.9, 0.7, 0.6), yaw)
    M.lathe([(0, -0.7), (0.3, -0.62), (0.36, -0.5), (0.36, 0.5), (0.3, 0.62), (0, 0.7)], 14, 'x', (6.4, 12.0, 0.75), BL); M.box((6.1, 11.8, 1.1), (6.7, 12.2, 1.5), 0.03, ST); [M.box((6.4 + q * 0.45 - 0.04, 11.75, 0), (6.4 + q * 0.45 + 0.04, 12.25, 0.45), 0, ST) for q in (-1, 1)]
    S.box((3.0, 4.2, 0), (10.2, 4.34, 2.7), Mat('#b7ad97', 0.85, 0, 'smooth')); S.box((3.0, 0.3, 0), (3.14, 2.4, 2.7), Mat('#b7ad97', 0.85, 0, 'smooth')); S.box((3.0, 3.4, 0), (3.14, 4.3, 2.7), Mat('#b7ad97', 0.85, 0, 'smooth')); S.box((6.2, 1.6, 0), (8.6, 2.4, 0.78), Mat('#5b4433', 0.6, 0, 'grain'), 0.01); M.box((7.0, 1.8, 0.78), (7.5, 1.9, 1.15), 0.01, ST); S.box((9.0, 3.4, 0), (10.0, 4.1, 1.9), GV, 0.01)
    for x, yy in ((-6.9, 4.5), (-1.1, 4.5), (-1.1, 9.5), (-6.9, 10.2), (6.8, 2.4)): M.tube([(x, yy, Hh), (x, yy, 4.6)], 0.015, 4, ST); M.lathe([(0.05, 0.3), (0.12, 0.22), (0.34, 0)], 14, 'z', (x, yy, 4.35), Mat('#2d5a4a', 0.4, 0, 'paintworn'), caps=False); M.sphere(0.09, 8, (x, yy, 4.42), mat=GLW)
    [M.box((-9.0 + k * 4.4, 1.0 + i * 2.6, 0.021), (-8.9 + k * 4.4, 2.8 + i * 2.6, 0.026), 0, YL) for k in range(3) for i in range(4)]; S.done(); o.lights.append((*S.w(-4, -3)[[0, 2]], 12, (1.0, 0.8, 0.5), 0.7))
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
        d = (q - p) / np.hypot(*(q - p)); mid = (p + q) / 2; cen = P.mean(0); n = np.array([d[1], -d[0]]); A_, B_ = (p, q) if n @ (mid - cen) > 0 else (q, p); nb = 2 if i % 2 == 0 else 1; wall(o.facade, A_, B_, y - 0.6, y + 4.0, TX['shop_glass'] if i == 0 else TX['render_blank'], nb, 0, 1, np.ones(3) / 1.6, 0.37, y)
    flat(o.trim, sg.Polygon(P), y + 4.0, TARM); ring(o.trim, P[::-1] if not sg.Polygon(P).exterior.is_ccw else P, y + 4.0, [(0, -0.35), (0.15, -0.3), (0.15, 0.25), (0, 0.3)], red); o.cprism(P if sg.Polygon(P).exterior.is_ccw else P[::-1], y - 0.6, y + 4.1); S.done(); o.lights += [(*S.w(x, 7)[[0, 2]], 11, (0.95, 1.0, 0.92), 0.9) for x in (-5, 5)]; return dict(S=S, pumps=[(S.w(x, 7), yaw) for x in (-6.4, -4.6, 4.6, 6.4)], door=S.w(0, 13.2), yaw=yaw)
def warehouse(o, pos, y, yaw, W=34.0, Dp=46.0, Hh=9.0):
    """Drive-through dock shed with a mezzanine; the story uses its interior."""
    S = Site(o, pos, y, yaw); M = S.M; t = 0.25; dw = 4.5; wl = Mat('#6f8088', 0.5, 0, 'corrugated'); S.box((-W / 2, 0, -0.6), (W / 2, Dp, 0.03), Mat('#837e75', 0.8, 0, 'concrete'))
    for yy in (0, Dp - t): S.box((-W / 2, yy, 0), (-dw, yy + t, Hh), wl); S.box((dw, yy, 0), (W / 2, yy + t, Hh), wl); S.box((-dw, yy, 5.4), (dw, yy + t, Hh), wl); [M.box((x - 0.2, yy - 0.08, 0), (x + 0.2, yy + t + 0.08, 5.5), 0.01, YL) for x in (-dw, dw)]; M.box((-dw - 0.2, yy - 0.1, 5.4), (dw + 0.2, yy + t + 0.1, 5.8), 0.01, YL)
    for x in (-W / 2, W / 2 - t): S.box((x, 0, 0), (x + t, Dp, Hh), wl)
    rise = 3.4
    for s in (-1, 1):
        A = [(s * (W / 2 + 0.5), -0.5, Hh - 0.1), (s * (W / 2 + 0.5), Dp + 0.5, Hh - 0.1), (0, Dp + 0.5, Hh + rise), (0, -0.5, Hh + rise)]; M.add(A, [(0, 1, 2, 3), (3, 2, 1, 0)], False, Mat('#6b7273', 0.55, 0, 'corrugated')); o.collide([S.w(*p) for p in A], [(0, 1, 2), (0, 2, 3)])
    for yy in (0.1, Dp - 0.1): M.add([(-W / 2, yy, Hh), (W / 2, yy, Hh), (0, yy, Hh + rise)], [(0, 1, 2), (2, 1, 0)], False, wl)
    n = 7
    for i in range(n):
        yy = 2 + i * (Dp - 4) / (n - 1)
        for x in (-W / 2 + 0.5, W / 2 - 0.5): S.box((x - 0.18, yy - 0.18, 0), (x + 0.18, yy + 0.18, Hh), ST, 0)
        [M.tube([(s * (W / 2 - 0.4), yy, Hh - 0.4), (0, yy, Hh + rise - 0.45)], 0.12, 4, ST) for s in (-1, 1)]; M.tube([(-W / 2 + 0.4, yy, Hh - 0.4), (W / 2 - 0.4, yy, Hh - 0.4)], 0.08, 4, ST); [M.tube([(k * 4.0, yy, Hh - 0.4), (k * 4.0 + 2.0, yy, Hh - 0.4 + (rise - 0.1) * (1 - abs(k * 4.0 + 2.0) / (W / 2)))], 0.05, 4, ST) for k in range(-4, 4)]
        if i % 2 == 0: [(M.lathe([(0.06, 0.4), (0.2, 0.32), (0.42, 0)], 12, 'z', (x, yy + 1, 6.6), GV, caps=False), M.sphere(0.16, 8, (x, yy + 1, 6.66), mat=GLW), M.tube([(x, yy + 1, 7), (x, yy + 1, Hh)], 0.015, 3, ST)) for x in (-8, 8)]
    # mezzanine office with stairs on the right
    S.box((8, Dp - 12, 3.4), (W / 2 - t, Dp - t, 3.65), Mat('#8a8378', 0.7, 0, 'planks')); [S.box((x - 0.12, yy - 0.12, 0), (x + 0.12, yy + 0.12, 3.4), ST) for x in (8.2,) for yy in (Dp - 11.8, Dp - 6, Dp - 0.6)]; n = 16; [S.box((8.4 + 0, Dp - 12 - (n - i) * 0.3, i * 3.65 / n), (10.2, Dp - 12 - (n - i - 1) * 0.3, (i + 1) * 3.65 / n), ST) for i in range(n)]
    [M.box((8.0, yy - 0.02, 3.65), (8.05, yy + 0.02, 4.7), 0, YL) for yy in np.arange(Dp - 11.9, Dp - 0.5, 1.2)]; M.box((7.98, Dp - 12, 4.65), (8.07, Dp - t, 4.72), 0, YL); o.cbox(S.w(8.02, Dp - 6, 4.2), (0.04, 0.55, 6), yaw); S.box((12, Dp - 4.2, 3.65), (15, Dp - 3.2, 4.45), Mat('#5b4433', 0.6, 0, 'grain'), 0.01); M.box((13.2, Dp - 3.9, 4.45), (13.7, Dp - 3.5, 4.51), 0.01, Mat('#7b1f1a', 0.6, 0, 'leather')); S.box((10.6, Dp - 1.2, 3.65), (12.0, Dp - 0.4, 5.6), GV, 0.01)
    for k in range(4):                                       # pallet racking
        yy = 7 + k * 6.5
        if yy + 5 > Dp - 13: continue
        for z in (0.1, 2.2, 4.3): S.box((-W / 2 + 1.0, yy, z), (-W / 2 + 2.4, yy + 5, z + 0.1), Mat('#b5592a', 0.5, 0, 'paintworn'), 0, z < 3)
        for z in (0.1, 2.2): [M.box((-W / 2 + 1.1, yy + 0.2 + q * 1.6, z + 0.1), (-W / 2 + 2.3, yy + 1.5 + q * 1.6, z + 0.1 + 0.9 + 0.3 * ((q + k) % 3)), 0.01, Mat(['#a58457', '#8d6f49', '#b89868'][(q + k) % 3], 0.85, 0, 'planks')) for q in range(3)]
        [M.box((-W / 2 + x, yy + q, 0), (-W / 2 + x + 0.1, yy + q + 0.1, 5.4), 0, BL) for x in (1.0, 2.3) for q in (0, 4.9)]
    S.sign('shop47', 0, -0.12, 7.0, 11, 1.4, 0.8); S.done(); o.lights += [(*S.w(0, yy)[[0, 2]], 16, (1.0, 0.9, 0.7), 0.5) for yy in (-4, 10, 24, 38, 50)]; return dict(S=S, front=S.w(0, -8), centre=S.w(0, 23), office=S.w(13.4, Dp - 6, 3.65), stairs=S.w(9.3, Dp - 18), back=S.w(0, Dp + 6), yaw=yaw)
def clocktower(o, x, z, y):
    S = Site(o, (x, z), y, 0.0); M = S.M; c = Mat('#b9ab8e', 0.82, 0, 'stone'); g = Mat('#4f7f70', 0.45, 0, 'galv'); S.box((-3.2, -3.2, -1), (3.2, 3.2, 5), c, 0.12); M.box((-3.5, -3.5, 5), (3.5, 3.5, 5.4), 0.1, c); S.box((-2.6, -2.6, 5.4), (2.6, 2.6, 19), BR, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): M.box((sx * 2.45 - 0.35, sy * 2.45 - 0.35, 5.4), (sx * 2.45 + 0.35, sy * 2.45 + 0.35, 19), 0.05, c); M.box((sx * 2.4 - 0.3, sy * 2.4 - 0.3, 24.4), (sx * 2.4 + 0.3, sy * 2.4 + 0.3, 25.9), 0.05, c)
    for z_ in (9, 13): M.box((-2.75, -2.75, z_), (2.75, 2.75, z_ + 0.3), 0.05, c)
    M.box((-3.1, -3.1, 19), (3.1, 3.1, 19.6), 0.12, c); M.box((-2.8, -2.8, 19.6), (2.8, 2.8, 24), 0.06, c); M.box((-3.2, -3.2, 24), (3.2, 3.2, 24.5), 0.12, c)
    for ax in range(4):
        R_ = rotm('z', 90 * ax); T = Mesh(); T.lathe([(0, 0), (1.55, 0), (1.55, 0.06), (0, 0.06)], 32, 'y', (0, -2.86, 21.8), Mat('#f3ecd6', 0.4, 0, 'smooth', 1)); T.lathe([(1.5, 0), (1.72, 0), (1.72, 0.14), (1.5, 0.14)], 32, 'y', (0, -2.95, 21.8), g); [T.box((math.sin(k * math.pi / 6) * 1.32 - 0.04, -2.92, 21.8 + math.cos(k * math.pi / 6) * 1.32 - 0.1), (math.sin(k * math.pi / 6) * 1.32 + 0.04, -2.87, 21.8 + math.cos(k * math.pi / 6) * 1.32 + 0.1), 0, ST) for k in range(12)]; T.box((-0.05, -2.97, 21.7), (0.05, -2.92, 22.95), 0, ST); T.box((0, -2.97, 21.75), (0.85, -2.93, 21.85), 0, ST, R=rotm('y', 25)); T.box((-0.55, -2.68, 7), (0.55, -2.55, 11.5), 0.02, Mat('#1f2a2e', 0.15)); T.box((-0.55, -2.68, 13.6), (0.55, -2.55, 17.6), 0.02, Mat('#1f2a2e', 0.15)); T.box((-0.9, -3.26, 0), (0.9, -3.1, 3.2), 0.05, Mat('#3b2a1e', 0.6, 0, 'planks')); M.merge(T, R_)
    M.lathe([(4.2, 24.4), (2.4, 28.2), (1.0, 32.0), (0.15, 35.4), (0.05, 38.2)], 4, 'z', (0, 0, 0), g, False, False, R=rotm('z', 45)); S.done(); return S
def lighthouse(o, x, z, y):
    S = Site(o, (x, z), y, 0.0); M = S.M; w = Mat('#dcd9d0', 0.6, 0, 'paintworn'); r = Mat('#9e2b22', 0.5, 0, 'paintworn'); rf = lambda h: 3.6 - 1.4 * (h / 22) ** 0.8; hs = np.linspace(0, 22, 11); M.lathe([(4.4, -3), (4.2, 0.6), (3.7, 0.8)], 28, mat=CO, caps=False)
    for i in range(10): M.lathe([(rf(hs[i]), hs[i] + 0.6), (rf(hs[i + 1]), hs[i + 1] + 0.6)], 28, mat=r if i in (2, 3, 6, 7) else w, caps=False)
    M.lathe([(2.2, 22.4), (3.1, 22.7), (3.1, 23.0), (0, 23.0)], 28, mat=ST, caps=False); [M.tube([(math.cos(a) * 3.0, math.sin(a) * 3.0, 23), (math.cos(a) * 3.0, math.sin(a) * 3.0, 24.1)], 0.03, 4, ST) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]; M.tube([(math.cos(a) * 3.0, math.sin(a) * 3.0, 24.1) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.035, 4, ST, closed=True); M.lathe([(1.5, 23), (1.5, 23.9)], 16, mat=r, caps=False); M.lathe([(1.45, 23.9), (1.45, 26.2)], 12, mat=Mat('#cfe6ea', 0.06), caps=False, smooth=False); [M.tube([(math.cos(a) * 1.47, math.sin(a) * 1.47, 23.9), (math.cos(a) * 1.47, math.sin(a) * 1.47, 26.2)], 0.035, 4, ST) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]; M.sphere(0.6, 12, (0, 0, 25), mat=GLW); M.lathe([(1.75, 26.2), (1.2, 27.2), (0.25, 27.8), (0.18, 28.4), (0, 28.5)], 16, mat=r, caps=False)
    [M.box((-0.35, -rf(h) - 0.18, h), (0.35, -rf(h) + 0.3, h + 1.1), 0.03, Mat('#26343a', 0.1)) for h in (6, 12, 18)]; M.box((-0.6, -4.0, 0.6), (0.6, -3.3, 2.9), 0.03, Mat('#3b2a1e', 0.6, 0, 'planks')); S.done(); an = np.linspace(0, 2 * math.pi, 12, endpoint=False); o.cprism(np.stack([x + np.cos(an) * 4.2, z + np.sin(an) * 4.2], -1), y - 3, y + 23); return S
def construction(o, poly, y, ang):
    """Half-finished concrete frame you can climb, with a tower crane."""
    c = poly.centroid; S = Site(o, (c.x, c.y), y, -ang); M = S.M; nx, ny, fh = 4, 3, 3.6; W, Dp = 24.0, 18.0; fl = 5
    for f in range(fl + 1):
        z = f * fh
        if f: x1 = W / 2 if f < 4 else 2.0; S.box((-W / 2, -Dp / 2, z - 0.25), (x1, Dp / 2 - 3.2, z), CO, 0.01); S.box((-W / 2 + 3.0, Dp / 2 - 3.2, z - 0.25), (x1, Dp / 2, z), CO, 0.01)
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
    for i, (sx, yy, n, cc) in enumerate(((-1, -26, 'shop35', '#d1477a'), (1, -40, 'shop32', '#c65a2a'), (-1, -58, 'shop30', '#d9a020'), (1, -72, 'shop19', '#7a3fb0'))):
        cx = sx * 6.4; S.box((cx - 1.9, yy - 2, 0), (cx + 1.9, yy + 2, 1.05), Mat(cc, 0.6, 0, 'planks'), 0.02); S.box((cx + sx * 1.6, yy - 2, 1.05), (cx + sx * 1.9, yy + 2, 2.9), Mat(cc, 0.6, 0, 'planks'), 0.01); [M.box((cx + a * 1.8 - 0.06, yy + b * 1.9 - 0.06, 1), (cx + a * 1.8 + 0.06, yy + b * 1.9 + 0.06, 2.9), 0, WH) for a in (-1, 1) for b in (-1, 1)]; M.box((cx - 2.3, yy - 2.4, 2.9), (cx + 2.3, yy + 2.4, 3.05), 0.02, WH); p = S.w(cx - sx * 2.32, yy, 3.4); atlas(o.atlas, n, p, (0, 0, sx * 1.0), (0, 1, 0), 4.4, 0.62, 1.0); M.box((cx - sx * 2.25 - 0.04, yy - 2.25, 3.05), (cx - sx * 2.25 + 0.04, yy + 2.25, 3.75), 0, ST); o.lights.append((x + cx - sx * 3, z0 - yy, 7, (1.0, 0.7, 0.5), 0.7))
    S.done(); return dict(wheel=(x, y, z1 - 22))
