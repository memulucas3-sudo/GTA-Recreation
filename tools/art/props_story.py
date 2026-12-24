"""Props that only the story uses: the printing press, loan papers, fuel tanks, safe boxes, a crate with a surprise, a fallen beam."""
from propkit import *
from props_yard import pal_, HAZ, CARD
ENA = Mat('#5f7d74', 0.36, 0, 'paintworn'); ENL = Mat('#c9cdbd', 0.4, 0, 'paintworn'); PAPER = Mat('#e6e0cf', 0.95, 0, 'smooth', var=0.05); INK = Mat('#23262b', 0.9, 0, 'smooth'); REDP = Mat('#a82a1f', 0.45, 0, 'paintworn'); SOOT = Mat('#1a1715', 0.95, 0, 'rust'); LEDG = Mat('#38e070', 0.3, 0, 'plastic', 1.0); LEDR = Mat('#ff3a28', 0.3, 0, 'plastic', 1.0)
def sheets(M, w, d, z0, h, at=(0, 0), mat=PAPER, k=5, seed=1):
    r = np.random.default_rng(seed); s = h / k
    for i in range(k): dx, dy = r.uniform(-0.006, 0.006, 2); M.box((at[0] - w / 2 + dx, at[1] - d / 2 + dy, z0 + i * s), (at[0] + w / 2 + dx, at[1] + d / 2 + dy, z0 + (i + 1) * s - 0.0015), 0, mat)
def printed(M, w, d, z, at=(0, 0), up=4, across=3):
    """rows of small print, a heading and a red stamp on every form"""
    for a in range(across):
        for b in range(up):
            x0 = at[0] - w / 2 + (a + 0.08) * w / across; x1 = at[0] - w / 2 + (a + 0.92) * w / across; y0 = at[1] - d / 2 + (b + 0.08) * d / up; ht = 0.84 * d / up
            M.box((x0, y0 + ht * 0.86, z), (x0 + (x1 - x0) * 0.62, y0 + ht * 0.95, z + 0.0008), 0, INK, skip='z')
            for q in range(6): M.box((x0, y0 + ht * (0.72 - q * 0.10), z), (x0 + (x1 - x0) * (0.98 if q % 3 else 0.8), y0 + ht * (0.735 - q * 0.10) + 0.003, z + 0.0008), 0, INK, skip='z')
            M.box((x0 + (x1 - x0) * 0.6, y0 + ht * 0.02, z), (x0 + (x1 - x0) * 0.92, y0 + ht * 0.13, z + 0.001), 0, REDP, skip='z')
@reg
def press():
    M = Mesh(); M.box((-2.45, -0.62, 0), (2.45, 0.62, 0.10), 0.012, IRON); [M.box((x - 0.09, y - 0.09, -0.02), (x + 0.09, y + 0.09, 0.02), 0.004, STEEL) for x in (-2.3, -0.8, 0.8, 2.3) for y in (-0.68, 0.68)]
    for u, x in enumerate((-0.72, 0.72)):                      # two printing units
        prof = [(-0.56, 0.10), (0.56, 0.10), (0.56, 1.18), (0.47, 1.52), (0.30, 1.66), (-0.34, 1.66), (-0.50, 1.50), (-0.56, 1.2)]
        for s in (-1, 1): M.prism(prof, 0.075, 'y', (x, s * 0.545 - 0.0375, 0), ENA, bevel=0.012); bolts(M, [(x + a, s * 0.545 + (0.0375 if s > 0 else -0.0475), z) for a, z in ((-0.48, 0.2), (0.48, 0.2), (-0.48, 1.1), (0.48, 1.1), (0.0, 1.58))], 0.016, 0.01, 'y', STEEL)
        for (cx, cz, r, m) in ((-0.10, 0.52, 0.20, CHROME), (0.14, 0.86, 0.19, RUB), (-0.14, 1.18, 0.17, CHROME), (0.18, 1.26, 0.075, INK), (0.30, 1.16, 0.055, RUB), (0.33, 1.34, 0.065, INK), (0.12, 1.42, 0.06, CHROME), (-0.34, 0.86, 0.085, RUB)):
            M.cyl(r, 1.0, 26 if r > 0.1 else 14, (x + cx, -0.5, cz), 'y', mat=m, bevel=0.006)
        for s in (-1, 1):                                      # gears and bearing caps on the outside
            for (cx, cz, r) in ((-0.10, 0.52, 0.11), (0.14, 0.86, 0.10), (-0.14, 1.18, 0.095)): M.cyl(r, 0.028, 18, (x + cx, 0.583 if s > 0 else -0.611, cz), 'y', mat=STEEL, bevel=0.005); M.cyl(r * 0.45, 0.02, 12, (x + cx, 0.611 if s > 0 else -0.631, cz), 'y', mat=BRASS)
        rbox(M, 1.02, 1.03, 1.655, 1.78, 0.05, 0.02, ENL, (x, 0)); M.box((x - 0.40, -0.40, 1.78), (x + 0.36, 0.40, 1.80), 0.004, STEEL); M.box((x + 0.44, -0.46, 1.30), (x + 0.62, 0.46, 1.36), 0.008, STEEL); M.prism([(0.44, 1.36), (0.64, 1.36), (0.70, 1.52), (0.67, 1.52), (0.60, 1.39), (0.44, 1.39)], 0.92, 'y', (x, -0.46, 0), STEEL)
        rod(M, (x - 0.42, -0.66, 1.0), (x - 0.42, -0.66, 1.45), 0.013, CHROME); [rod(M, (x - 0.42, -0.58, z), (x - 0.42, -0.66, z), 0.011, CHROME) for z in (1.0, 1.45)]
        c = [Mat('#1d1f24', 0.4, 0, 'paintworn'), REDP][u]; [M.cyl(0.075, 0.13, 16, (x - 0.24 + 0.18 * k, 0.22 - 0.1 * (k % 2), 1.80), mat=[c, ENL, c][k], bevel=0.005) for k in range(3)]; M.cyl(0.07, 0.004, 16, (x - 0.24, 0.22, 1.931), mat=INK)
    # sheets running between the units
    for x0, z0, x1, z1 in ((-1.62, 1.02, -0.90, 0.98), (-0.55, 0.72, 0.52, 0.72), (0.92, 0.72, 1.5, 0.95)): M.add([(x0, -0.36, z0), (x1, -0.36, z1), (x1, 0.36, z1), (x0, 0.36, z0)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, PAPER)
    # feeder: pile of blank paper on a lift, suction head
    M.box((-2.36, -0.52, 0.10), (-1.52, 0.52, 0.20), 0.01, IRON); [M.box((-2.36, y - 0.04, 0.20), (-1.52, y + 0.04, 0.27), 0.004, PINE) for y in (-0.38, 0, 0.38)]; sheets(M, 0.72, 0.92, 0.27, 0.72, (-1.94, 0), k=7, seed=4)
    for s in (-1, 1): M.box((-2.42, s * 0.56 - 0.03, 0.10), (-2.34, s * 0.56 + 0.03, 1.52), 0.006, ENA); M.box((-1.50, s * 0.56 - 0.03, 0.10), (-1.42, s * 0.56 + 0.03, 1.30), 0.006, ENA); rod(M, (-2.38, s * 0.56, 1.46), (-1.46, s * 0.56, 1.24), 0.022, STEEL, 8); rod(M, (-2.30, s * 0.50, 0.15), (-2.30, s * 0.50, 1.4), 0.014, CHROME, 8)
    rod(M, (-1.80, -0.56, 1.32), (-1.80, 0.56, 1.32), 0.024, CHROME, 10); M.box((-1.92, -0.30, 1.16), (-1.70, 0.30, 1.30), 0.012, ENL); [M.lathe([(0.012, 0.10), (0.012, 0.03), (0.032, 0)], 10, at=(-1.80, y, 1.06), mat=RUB, caps=False) for y in (-0.24, -0.08, 0.08, 0.24)]; rods(M, [(-1.76, 0.2, 1.3), (-1.7, 0.28, 1.45), (-1.3, 0.44, 1.5), (-1.22, 0.5, 1.3)], 0.014, BLACK, 7)
    # delivery: hood with chain rails, finished pile, forms printed on the top sheet
    for s in (-1, 1): M.prism([(1.36, 0.95), (2.46, 1.10), (2.46, 1.34), (2.36, 1.42), (1.7, 1.42), (1.36, 1.25)], 0.04, 'y', (0, s * 0.56 - 0.02, 0), ENA, bevel=0.006); M.box((2.38, s * 0.56 - 0.03, 0.10), (2.46, s * 0.56 + 0.03, 1.12), 0.006, ENA)
    M.prism([(1.70, 1.42), (2.36, 1.42), (2.46, 1.34), (2.46, 1.31), (2.35, 1.39), (1.70, 1.39)], 1.10, 'y', (0, -0.55, 0), ENL); [rod(M, (x, -0.54, 1.20), (x, 0.54, 1.20), 0.012, CHROME, 8) for x in (1.62, 1.86, 2.1, 2.34)]
    M.box((1.50, -0.52, 0.10), (2.34, 0.52, 0.20), 0.01, IRON); [M.box((1.52, y - 0.04, 0.20), (2.32, y + 0.04, 0.27), 0.004, PINE) for y in (-0.38, 0, 0.38)]; sheets(M, 0.72, 0.92, 0.27, 0.46, (1.92, 0), k=5, seed=9); printed(M, 0.72, 0.92, 0.7285, (1.92, 0))
    # console on an arm, step, motor, belt guard, cables
    rod(M, (0.0, -0.66, 0.1), (0.0, -0.66, 0.98), 0.03, STEEL, 10); M.prism([(-0.80, 0.94), (-0.62, 0.94), (-0.62, 1.20), (-0.70, 1.26), (-0.86, 1.02)], 0.52, 'x', (-0.26, 0, 0), ENL, bevel=0.01)
    N = np.array([0, -0.832, 0.555]); T = np.array([0, 0.555, 0.832]); [M.cyl(0.018, 0.014, 10, tuple(np.array([-0.17 + 0.085 * i, -0.79, 1.118]) + T * (0.05 - 0.09 * j) + N * 0.002), 'z', mat=[LEDG, LEDR, BLACK, HAZ, STEEL][(i + j * 2) % 5], R=rotm('x', 56)) for i in range(5) for j in range(2)]
    M.box((-1.30, -1.06, 0.18), (1.30, -0.70, 0.22), 0.006, GALV); [M.box((x - 0.03, y - 0.03, 0), (x + 0.03, y + 0.03, 0.18), 0, IRON) for x in (-1.2, 0, 1.2) for y in (-1.0, -0.76)]; [M.box((-1.28, -1.055 + 0.07 * k, 0.22), (1.28, -1.045 + 0.07 * k, 0.226), 0, STEEL) for k in range(5)]
    M.cyl(0.17, 0.42, 18, (-0.2, 0.86, 0.34), 'x', mat=ENA, bevel=0.02); [M.box((-0.14 + 0.05 * k, 0.68, 0.16), (-0.12 + 0.05 * k, 1.04, 0.52), 0, ENA) for k in range(6)]; M.box((-0.26, 0.68, 0.0), (0.26, 1.04, 0.18), 0.01, IRON); M.prism([(0.24, 0.2), (0.34, 0.2), (0.34, 1.05), (0.24, 1.05)], 0.36, 'y', (0, 0.64, 0), HAZ, bevel=0.03)
    rods(M, [(-0.22, 0.9, 0.5), (-0.5, 0.95, 0.62), (-1.2, 0.8, 0.3), (-1.9, 0.72, 0.06), (-2.5, 0.6, 0.02)], 0.016, BLACK, 7)
    Q = Mesh(); Q.box((-2.45, -0.62, 0), (2.45, 0.62, 0.1), 0, IRON); [Q.box((x - 0.56, -0.58, 0.1), (x + 0.56, 0.58, 1.78), 0, ENA) for x in (-0.72, 0.72)]; Q.box((-2.3, -0.46, 0.1), (-1.5, 0.46, 0.99), 0, PAPER); Q.box((1.5, -0.46, 0.1), (2.46, 0.5, 0.73), 0, PAPER); Q.box((1.4, -0.58, 1.1), (2.46, 0.58, 1.42), 0, ENL); Q.box((-2.42, -0.58, 1.2), (-1.44, 0.58, 1.45), 0, ENA)
    return Prop(M, 'fix', 4200, 'metal', 70, low=Q, col=[[0, 0.9, 0, 1.35, 0.9, 0.62], [-1.93, 0.75, 0, 0.52, 0.75, 0.58], [1.93, 0.72, 0, 0.55, 0.72, 0.58]])
@reg
def papers():
    M = Mesh(); pal_(M); r = np.random.default_rng(3)
    for l in range(4):
        for i in range(3):
            for j in range(2):
                if l == 3 and (i, j) in ((2, 0), (1, 1)): continue
                x, y = -0.385 + 0.385 * i + r.uniform(-0.008, 0.008), -0.245 + 0.49 * j + r.uniform(-0.008, 0.008); z = 0.147 + l * 0.165; sheets(M, 0.36, 0.465, z, 0.158, (x, y), k=3, seed=int(r.integers(99))); M.box((x - 0.03, y - 0.236, z - 0.001), (x + 0.03, y + 0.236, z + 0.161), 0.001, [REDP, Mat('#2f5f86', 0.8, 0, 'smooth')][(i + l) % 2]); 
                if l == 3 or (l == 2 and (i, j) in ((2, 0), (1, 1))): printed(M, 0.34, 0.44, z + 0.1605, (x, y), 1, 1)
    for k in range(9): a = r.uniform(-60, 60); M.box((-0.105, -0.148, 0), (0.105, 0.148, 0.0012), 0, PAPER, R=rotm('z', a) @ rotm('x', r.uniform(-4, 4)), at=(0.38 + r.uniform(-0.1, 0.1), -0.25 + r.uniform(-0.08, 0.08), 0.645 + 0.003 * k))
    [M.box((-0.105, -0.148, 0), (0.105, 0.148, 0.0012), 0, PAPER, R=rotm('z', a), at=(x, y, 0.002 + 0.001 * i)) for i, (x, y, a) in enumerate(((0.9, -0.3, 20), (0.78, -0.55, -40), (-0.75, -0.62, 75), (1.05, 0.2, 10), (0.2, -0.85, -15)))]
    Q = Mesh(); Q.box((-0.6, -0.5, 0), (0.6, 0.5, 0.14), 0, PINE); Q.box((-0.57, -0.48, 0.14), (0.57, 0.48, 0.72), 0, PAPER); return Prop(M, 'fix', 420, 'wood', 60, low=Q, col=[[0, 0.38, 0, 0.6, 0.38, 0.5]])
def tankbase(M, burnt=False):
    c = SOOT if burnt else IRON; g = SOOT if burnt else GALV; k = SOOT if burnt else CONC
    [M.prism([(-0.95, 0.0), (0.95, 0.0), (0.95, 0.42), (0.78, 0.98), (0.55, 0.72), (0.28, 0.60), (-0.28, 0.60), (-0.55, 0.72), (-0.78, 0.98), (-0.95, 0.42)], 0.34, 'x', (x - 0.17, 0, 0), k, bevel=0.02) for x in (-1.55, 1.55)]
    M.box((-2.5, -0.09, 0.0), (2.5, 0.09, 0.14), 0.006, c)
    rods(M, [(1.9, -0.55, 0.92), (1.9, -0.62, 0.45), (1.9, -0.95, 0.40), (2.3, -1.12, 0.40), (2.9, -1.12, 0.40)], 0.055, g, 10); M.cyl(0.10, 0.16, 12, (2.35, -1.12, 0.40), 'x', mat=c, bevel=0.01); M.cyl(0.10, 0.02, 12, (2.88, -1.12, 0.40), 'x', mat=c)
    rod(M, (2.43, -1.12, 0.46), (2.43, -1.12, 0.64), 0.012, c); M.tube([(2.43 + 0.1 * cos(a), -1.12 + 0.1 * sin(a), 0.64) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.011, 6, SOOT if burnt else REDP, False, True); [rod(M, (2.43 - 0.1 * cos(a), -1.12 - 0.1 * sin(a), 0.64), (2.43 + 0.1 * cos(a), -1.12 + 0.1 * sin(a), 0.64), 0.007, SOOT if burnt else REDP) for a in (0, pi / 2)]
@reg
def fueltank():
    M = Mesh(); w = Mat('#d5d3c8', 0.42, 0, 'paintworn'); L, R_, z = 2.15, 1.05, 1.72; dome = [(0, -0.42), (0.35, -0.40), (0.66, -0.33), (0.88, -0.20), (1.0, -0.04)]
    prof = [(r * R_, -L + d) for r, d in dome] + [(R_, x) for x in (-L + 0.04, -1.15, -0.02, 0.02, 1.15, L - 0.04)] + [(r * R_, L - d) for r, d in dome[::-1]]; M.lathe(prof, 36, 'x', (0, 0, z), w, caps=False)
    [M.lathe([(R_ + 0.002, x - 0.05), (R_ + 0.022, x - 0.045), (R_ + 0.022, x + 0.045), (R_ + 0.002, x + 0.05)], 36, 'x', (0, 0, z), STEEL, caps=False) for x in (-1.55, 1.55)]; M.lathe([(R_ + 0.004, -0.42), (R_ + 0.005, 0.42)], 36, 'x', (0, 0, z), REDP, caps=False); [M.lathe([(R_ + 0.001, x - 0.008), (R_ + 0.007, x), (R_ + 0.001, x + 0.008)], 36, 'x', (0, 0, z), w, caps=False) for x in (-1.15, 1.15, -L + 0.02, L - 0.02)]
    tankbase(M); M.cyl(0.34, 0.16, 20, (0.55, 0, z + R_ - 0.02), mat=w, bevel=0.012); M.cyl(0.38, 0.035, 20, (0.55, 0, z + R_ + 0.14), mat=STEEL, bevel=0.006); bolts(M, [(0.55 + 0.34 * cos(a), 0.34 * sin(a), z + R_ + 0.175) for a in np.arange(0, 6.28, 0.785)], 0.018, 0.014)
    rods(M, [(-0.6, 0.0, z + R_ - 0.02), (-0.6, 0, z + R_ + 0.55), (-0.6, 0.12, z + R_ + 0.68), (-0.6, 0.26, z + R_ + 0.62)], 0.045, GALV, 10); M.cyl(0.05, 0.10, 12, (-0.05, 0.0, z + R_ - 0.01), mat=BRASS); M.cyl(0.075, 0.05, 16, (-0.05, 0.0, z + R_ + 0.09), 'z', mat=CHROME)
    # walkway, rail and ladder at the front
    M.box((-1.7, -0.36, z + R_ + 0.02), (1.25, 0.36, z + R_ + 0.05), 0.004, GALV, skip='z') if False else None; [M.box((-1.75, y - 0.02, z + R_ - 0.02), (1.3, y + 0.02, z + R_ + 0.03), 0.004, GALV) for y in (-0.42, -0.28, 0.28, 0.42)]
    for x in (-1.75, -0.72, 0.30, 1.30): rod(M, (x, -0.45, z + R_ - 0.08), (x, -0.45, z + R_ + 0.95), 0.019, HAZ, 8)
    for h in (0.5, 0.95): rod(M, (-1.75, -0.45, z + R_ + h), (1.30, -0.45, z + R_ + h), 0.019, HAZ, 8)
    for x in (-1.45, -1.0): rods(M, [(x, -1.32, 0.0), (x, -1.32, z + 0.1), (x, -1.05, z + R_ - 0.25), (x, -0.5, z + R_ + 0.02), (x, -0.46, z + R_ + 0.95)], 0.021, HAZ, 8)
    [rod(M, (-1.45, -1.32, h), (-1.0, -1.32, h), 0.013, STEEL, 6) for h in np.arange(0.3, z + 0.1, 0.29)]; [rod(M, (-1.45, -1.32 + t * 0.8, z + 0.1 + t * 0.95), (-1.0, -1.32 + t * 0.8, z + 0.1 + t * 0.95), 0.013, STEEL, 6) for t in (0.3, 0.62, 0.92)]
    # warning diamond and data plate on the front
    P = np.array([(0, 0.26), (0.26, 0), (0, -0.26), (-0.26, 0)]); [M.prism([(x * s + 1.05, y * s) for x, y in P], 0.006, 'y', (0, -R_ - 0.028 - e, z + 0.05), m) for s, e, m in ((1.0, 0, Mat('#d9d6cc', 0.5)), (0.92, 0.004, Mat('#c8261c', 0.5)))]
    M.prism([(1.05 - 0.05, -0.10), (1.05 + 0.05, -0.10), (1.05 + 0.075, -0.02), (1.05 + 0.03, 0.06), (1.05 + 0.02, 0.0), (1.05 - 0.005, 0.12), (1.05 - 0.045, 0.02), (1.05 - 0.075, 0.03), (1.05 - 0.08, -0.05)], 0.006, 'y', (0, -R_ - 0.040, z + 0.05), Mat('#f4f1e8', 0.5)); M.box((0.55, -R_ - 0.012, z - 0.55), (0.85, -R_ + 0.2, z - 0.37), 0.004, Mat('#d9b23a', 0.45, 0, 'paintworn'), skip='y') if False else None
    Q = Mesh(); Q.lathe([(0, -L - 0.4), (0.7 * R_, -L - 0.3), (R_, -L), (R_, L), (0.7 * R_, L + 0.3), (0, L + 0.4)], 14, 'x', (0, 0, z), w, caps=False); Q.lathe([(R_ + 0.01, -0.42), (R_ + 0.01, 0.42)], 14, 'x', (0, 0, z), REDP, caps=False); [Q.box((x - 0.17, -0.9, 0), (x + 0.17, 0.9, 0.8), 0, CONC) for x in (-1.55, 1.55)]
    [Q.box((-1.75, -0.47, z + R_ + h - 0.02), (1.3, -0.43, z + R_ + h + 0.02), 0, HAZ) for h in (0.5, 0.95)]; return Prop(M, 'fix', 9000, 'metal', 260, low=Q, col=[[0, z, 0, L + 0.3, R_ * 0.92, R_ * 0.92], [0, 0.45, 0, 1.75, 0.45, 0.9]])
@reg
def fueltank_x():                                             # the same tank after it has gone up
    M = Mesh(); tankbase(M, True); L, R_, z = 2.15, 1.05, 1.72; n, m = 56, 34; g = np.random.default_rng(8); A = np.linspace(0, 2 * pi, n + 1)[:-1]; X = np.linspace(-L, L, m + 1); import opensimplex; q = opensimplex.OpenSimplex(4)
    col = [Mat('#4a352a', 0.93, 0, 'rust'), Mat('#5a4030', 0.92, 0, 'rust'), Mat('#57504a', 0.9, 0, 'rust'), Mat('#211c1a', 0.98, 0, 'rust')]
    def pt(a, x):
        up = max(0.0, math.cos(a)); h = q.noise2(a * 1.1, x * 0.8); f = up ** 1.3 * max(0, 1 - (x / 1.9) ** 2) * (0.75 + 0.5 * h); r = R_ * (1 + 0.55 * f + 0.05 * q.noise2(a * 3, x * 2.2)); return (x * (1 + 0.05 * f), r * math.sin(a) * (1 + 0.35 * f), z + r * math.cos(a) * (1 - 0.30 * f) - 0.12 * (1 - abs(x) / L))
    P = [pt(a, x) for x in X for a in A]; F, W = [], []
    for i in range(m):
        for j in range(n):
            a = A[j]; x = (X[i] + X[i + 1]) / 2; up = math.cos(a); tear = up * 1.25 * (1 - (x / 1.95) ** 2) + 0.36 * q.noise2(a * 3.1, x * 2.7) + 0.2 * q.noise2(a * 8, x * 7)
            if tear > 0.62: continue
            k = 3 if tear > 0.30 or q.noise2(a * 0.9 + 5, x * 0.7) > 0.18 else 0; f = (i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n); F.append((f, k)); 
    for k in range(4): fs = [f for f, c in F if c == k]; M.add(P, fs, True, col[k]); M.add([(x, y * 0.985, z + (h - z) * 0.985) for x, y, h in P], [f[::-1] for f in fs], True, col[3])
    for s in (-1, 1): M.lathe([(r * R_, s * (L + (0.42 - 0.42 * (r ** 2.2)))) for r in (0, 0.35, 0.66, 0.88, 0.99)][::s], 24, 'x', (0, 0, z - 0.02), col[0], caps=False)
    for k in range(16): a = g.uniform(0, 6.28); d = g.uniform(1.2, 3.0); w = g.uniform(0.15, 0.5); M.box((-w, -w * 0.6, 0), (w, w * 0.6, 0.012), 0, col[int(g.integers(4))], R=rotm('z', g.uniform(0, 180)) @ rotm('x', g.uniform(-14, 14)), at=(d * cos(a) * 1.2, d * sin(a), 0.05))
    return Prop(M, 'fix', 3000, 'metal', 220, col=[[0, 1.2, 0, L + 0.2, 1.0, 0.95]])
@reg
def safeboxes():
    M = Mesh(); c = Mat('#7d8688', 0.4, 0, 'paintworn'); d = Mat('#a9adab', 0.34, 1, 'galv'); W, D, z0, rows, cols = 1.16, 0.62, 0.2, 6, 4; rh, cw = 0.215, 0.27
    M.box((-W / 2, -D / 2 + 0.03, z0), (W / 2, D / 2, z0 + rows * rh + 0.06), 0.01, c); r = np.random.default_rng(6)
    for i in range(rows):
        for j in range(cols):
            x0 = -W / 2 + 0.04 + j * cw; zz = z0 + 0.035 + i * rh; gone_ = (i, j) in ((3, 1), (1, 2))
            if gone_: M.box((x0, -D / 2 + 0.002, zz), (x0 + cw - 0.012, -D / 2 + 0.03, zz + rh - 0.012), 0, BLACK); M.box((x0 + 0.01, -D / 2 - 0.28, zz + 0.01), (x0 + cw - 0.022, -D / 2 + 0.02, zz + rh - 0.05), 0.004, Mat('#59605f', 0.5, 0, 'galv')); M.box((x0 + 0.03, -D / 2 - 0.26, zz + rh - 0.055), (x0 + cw - 0.04, -D / 2, zz + rh - 0.045), 0.0, [PAPER, BRASS][j % 2]); M.box((x0 + cw - 0.02, -D / 2 - 0.23, zz), (x0 + cw - 0.008, -D / 2 + 0.02, zz + rh - 0.012), 0.002, d)
            else: M.box((x0, -D / 2, zz), (x0 + cw - 0.012, -D / 2 + 0.03, zz + rh - 0.012), 0.005, d); [M.cyl(0.014, 0.007, 10, (x0 + cw * u, -D / 2 - 0.007, zz + rh * 0.42), 'y', mat=BRASS) for u in (0.36, 0.60)]; M.box((x0 + cw * 0.3, -D / 2 - 0.004, zz + rh * 0.66), (x0 + cw * 0.66, -D / 2 + 0.002, zz + rh * 0.82), 0.001, Mat('#1f2426', 0.5)); [M.box((x0 + cw * (0.36 + 0.09 * k), -D / 2 - 0.006, zz + rh * 0.69), (x0 + cw * (0.36 + 0.09 * k) + 0.011, -D / 2, zz + rh * 0.79), 0, ENL) for k in range(3)]
    M.box((-W / 2 - 0.03, -D / 2, 0.13), (W / 2 + 0.03, D / 2 + 0.02, 0.2), 0.008, IRON); [wheel(M, 0.065, 0.035, (sx * (W / 2 - 0.08) - 0.0175, sy * (D / 2 - 0.08), 0.065), rim=STEEL, n=12) for sx in (-1, 1) for sy in (-1, 1)]; rods(M, [(W / 2, 0.22, 0.5), (W / 2 + 0.12, 0.22, 0.55), (W / 2 + 0.14, 0.22, 1.05), (W / 2 + 0.14, -0.2, 1.05), (W / 2 + 0.12, -0.2, 0.55), (W / 2, -0.2, 0.5)], 0.015, CHROME, 8)
    M.merge(parcel_(), rotm('z', 12), (-0.25, 0.05, z0 + rows * rh + 0.06)); Q = Mesh(); Q.box((-W / 2, -D / 2, 0.05), (W / 2, D / 2, z0 + rows * rh + 0.06), 0, d); return Prop(M, 'fix', 300, 'metal', 60, low=Q)
def parcel_(): B = Mesh(); rbox(B, 0.34, 0.22, 0, 0.11, 0.02, 0.006, Mat('#5a4632', 0.6, 0, 'leather')); B.box((-0.03, -0.115, 0.03), (0.03, -0.108, 0.08), 0.002, BRASS); rods(B, [(-0.07, 0, 0.11), (-0.06, 0, 0.15), (0.06, 0, 0.15), (0.07, 0, 0.11)], 0.008, BRASS, 6); return B
@reg
def guncrate():
    M = Mesh(); w = Mat('#7d8a55', 0.8, 0, 'planks'); o = grainv(Mat('#6d7a48', 0.8, 0, 'grain')); L, W, H_ = 1.5, 0.52, 0.42; g = np.random.default_rng(2)
    for s in (-1, 1): [M.box((-L / 2, s * W / 2 - 0.012, 0.05 + k * 0.125), (L / 2, s * W / 2 + 0.012, 0.165 + k * 0.125), 0.003, w) for k in range(3)]; [M.box((s * L / 2 - 0.012, -W / 2, 0.05 + k * 0.125), (s * L / 2 + 0.012, W / 2, 0.165 + k * 0.125), 0.003, w) for k in range(3)]; [M.box((x - 0.035, s * W / 2 + (0.012 if s > 0 else -0.034), 0.0), (x + 0.035, s * W / 2 + (0.034 if s > 0 else -0.012), H_ + 0.01), 0.003, o) for x in (-0.6, 0, 0.6)]; rods(M, [(s * (L / 2 + 0.012), -0.12, 0.28), (s * (L / 2 + 0.05), -0.1, 0.22), (s * (L / 2 + 0.05), 0.1, 0.22), (s * (L / 2 + 0.012), 0.12, 0.28)], 0.011, Mat('#8a7350', 0.95, 0, 'fabric'), 7)
    M.box((-L / 2, -W / 2, 0.03), (L / 2, W / 2, 0.055), 0, w); h = Mat('#c7a65a', 0.98, 0, 'fabric')
    for _ in range(150): x, y = g.uniform(-0.70, 0.70), g.uniform(-0.22, 0.22); a = g.uniform(0, pi); l = g.uniform(0.05, 0.12); z = 0.24 + g.uniform(0, 0.05); M.tube([(x - l * cos(a), y - l * sin(a) * 0.6, z), (x, y, z + g.uniform(0.01, 0.045)), (x + l * cos(a), y + l * sin(a) * 0.6, z)], 0.0035, 3, h, False)
    M.box((-0.72, -0.24, 0.05), (0.72, 0.24, 0.24), 0, h); B = Mesh(); [B.box((-L / 2, -0.012 + 0.0, 0.002 + k * 0.14), (L / 2, 0.012, 0.136 + k * 0.14), 0.003, w) for k in range(4)]; [B.box((x - 0.035, -0.034, 0.02), (x + 0.035, -0.012, 0.54), 0.003, o) for x in (-0.6, 0.6)]; B.box((-0.42, -0.0135, 0.2), (0.42, -0.0122, 0.36), 0, Mat('#e2dfd4', 0.8), skip=''); [B.box((-0.36 + 0.1 * k, -0.0145, 0.24), (-0.31 + 0.1 * k, -0.0130, 0.32), 0, INK) for k in range(8)]; M.merge(B, rotm('x', -16), (0, W / 2 + 0.20, 0.0))
    return Prop(M, 'fix', 60, 'wood', 60, col=[[0, 0.21, 0, 0.75, 0.21, 0.27]])
@reg
def beam():                                                  # roof timbers that came down in the fire
    M = Mesh(); g = np.random.default_rng(5); ch = Mat('#1c1815', 0.98, 0, 'grain'); em = Mat('#ff5a14', 0.8, 0, 'rust', 1.0); hot = Mat('#4a2a1c', 0.95, 0, 'grain')
    for (p, q, w, h) in (((-2.3, -0.3, 0.12), (2.2, 0.25, 0.75), 0.16, 0.22), ((-1.6, 0.5, 0.1), (1.7, -0.55, 0.5), 0.10, 0.16), ((-0.6, -0.7, 0.08), (0.5, 0.75, 0.42), 0.09, 0.12)):
        p, q = np.array(p), np.array(q); n = 9; d = q - p; L = np.linalg.norm(d); d /= L; s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); u = np.cross(s, d); R = []
        for i in range(n + 1): t = i / n; k = 1 - 0.35 * abs(sin(t * 9 + L)) * g.uniform(0.3, 1); c = p + d * L * t; R.append(np.array([c + s * a * w * 0.5 * k * g.uniform(0.85, 1.1) + u * b * h * 0.5 * k * g.uniform(0.85, 1.1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
        loft(M, R, ch, smooth=False); [M.box((-0.03, -0.006, -0.02), (0.05, 0.006, 0.02), 0, em if g.random() < 0.7 else hot, R=rotm('z', math.degrees(math.atan2(d[1], d[0]))), at=tuple(p + d * L * t + s * w * 0.47 * o + u * h * g.uniform(-0.3, 0.3))) for t in g.uniform(0.08, 0.92, 9) for o in (-1, 1)]
    for _ in range(34): a, r = g.uniform(0, 6.28), g.uniform(0.2, 1.7); s = g.uniform(0.04, 0.14); M.box((-s, -s * 0.5, -s * 0.3), (s, s * 0.5, s * 0.3), 0.004, [ch, hot, ch, em][int(g.integers(4))], R=rotm('z', g.uniform(0, 180)) @ rotm('x', g.uniform(-30, 30)), at=(r * cos(a) * 1.2, r * sin(a) * 0.6, s * 0.25))
    return Prop(M, 'fix', 200, 'wood', 60, col=[[0, 0.35, 0, 2.1, 0.35, 0.45]])
if __name__ == '__main__': run([n for n in REG if REG[n].__module__ == '__main__'] if len(sys.argv) < 2 else sys.argv[1:])
