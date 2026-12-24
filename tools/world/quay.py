"""The working edge of the harbour: a steel kerb along the quay wall, bollards, tyre fenders, ladders down to the water,
crane rails, berth numbers, lifebuoys and the clutter of a dock."""
from specials2 import *
from ship import letters
KERB_Y = Mat('#b98a1f', 0.55, 0, 'paintworn'); KERB_K = Mat('#26282a', 0.6, 0, 'paintworn'); IRON = Mat('#2d2b2a', 0.55, 0.6, 'rust'); CAP = Mat('#c08f22', 0.5, 0, 'paintworn'); RBK = Mat('#17181a', 0.85, 0, 'rubber'); CHN = Mat('#5b5049', 0.6, 0.5, 'rust'); RAIL = Mat('#8d8a86', 0.35, 1, 'smooth'); CONC = Mat('#8b8780', 0.9, 0, 'concrete'); TXT = Mat('#cfccc2', 0.8, 0, 'paintworn')
RING = Mat('#d1521c', 0.4, 0, 'plastic'); WT = Mat('#d8d5cb', 0.5, 0, 'paintworn'); RP = Mat('#a08a5e', 0.85, 0, 'fabric'); GR = Mat('#566065', 0.5, 0, 'paintworn'); HATCH = Mat('#8c3d22', 0.55, 0, 'paintworn')
X0 = -1060.0; LADDERS = []
def quay(cell, top, decal, prop, z0=-596.0, z1=648.0, cranes=(-20.0, 96.0, 176.0), clear=((174.0, 189.0),), shed=lambda x, z: False):
    """top(x, z): height of the pavement. The wall stands at x = -1060, water to the west."""
    r = np.random.default_rng(77); seg = 24.0; n = int((z1 - z0) // seg); hz = lambda z: float(top(X0 + 2.0, z)); free = lambda z, m=0.0: not any(a - m < z < b + m for a, b in clear)
    lad = [z for z in np.arange(z0 + 20, z1 - 8, 52.0) if free(z, 2.0)]
    for i in range(n):
        a = z0 + i * seg; c = a + seg / 2; o = cell(X0 + 1.0, c); yr = hz(c); M = Mesh(); W = lambda x, z, y=0.0: (x - X0, c - z, hz(z) - yr + y)     # world x, z and height above the pavement -> mesh space
        # ------------------------------------------------ the kerb: steel box lengths on short feet, yellow and black in turn
        for k in range(8):
            u = a + k * 3.0; v = u + 2.92
            if not free(u + 1.5, 1.5) or any(u - 0.1 < q < v + 0.1 for q in lad): continue
            beam(M, W(X0 + 0.22, u, 0.22), W(X0 + 0.22, v, 0.22), 0.20, KERB_K if (k + i) % 4 == 3 else KERB_Y, 0.18); [M.box(np.array(W(X0 + 0.14, q, 0)) - (0, 0.09, 0), np.array(W(X0 + 0.30, q, 0.15)) + (0, 0.09, 0), 0, KERB_K) for q in (u + 0.4, v - 0.4)]
            o.cbox((X0 + 0.22, hz(u + 1.46) + 0.16, u + 1.46), (0.10, 0.16, 1.46))
        # ------------------------------------------------ bollards
        for z in (a + 6.0, a + 18.0):
            if any(abs(z - q) < 1.2 for q in lad): continue
            p = np.array(W(X0 + 1.0, z)); M.lathe([(0.36, 0.0), (0.36, 0.05), (0.21, 0.09), (0.17, 0.16), (0.155, 0.34)], 14, 'z', p, IRON, caps=False); M.lathe([(0.155, 0.34), (0.27, 0.41), (0.29, 0.47), (0.24, 0.54), (0.0, 0.57)], 14, 'z', p, CAP, caps=False); o.cbox((X0 + 1.0, hz(z) + 0.28, z), (0.22, 0.28, 0.22))
            if r.random() < 0.30 and free(z, 3.0):           # a coil of rope left beside it
                q = p + (0.9, r.uniform(-0.5, 0.5), 0); [M.lathe([(R - 0.055, 0.0), (R + 0.055, 0.0), (R + 0.06, 0.06), (R, 0.10), (R - 0.06, 0.06)], 16, 'z', q + (r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.02), lv * 0.085), RP, caps=False) for lv in range(int(r.integers(2, 5))) for R in ((0.42, 0.30) if lv < 2 else (0.38,))]
        # ------------------------------------------------ truck tyres on chains
        for z in np.arange(a + 3.0, a + seg, 6.0):
            if any(abs(z - q) < 1.1 for q in lad): continue
            for dz, h in ((0.0, -1.55 + r.uniform(-0.12, 0.12)),): p = np.array(W(X0 - 0.17, z + dz, h)); R = 0.56; M.lathe([(R * 0.56, -0.13), (R * 0.90, -0.16), (R, -0.09), (R, 0.09), (R * 0.90, 0.16), (R * 0.56, 0.13)], 16, 'x', p, RBK, caps=False); [M.tube([p + (0.02, s * 0.30, 0.40), np.array(W(X0 + 0.02, z + dz + s * -0.42, 0.02))], 0.022, 3, CHN, False) for s in (-1, 1)]
        # ------------------------------------------------ ladders
        for z in [q for q in lad if a <= q < a + seg]:
            for s in (-1, 1):
                M.tube([W(X0 - 0.14, z + s * 0.24, -hz(z) - 1.6), W(X0 - 0.14, z + s * 0.24, 0.0), W(X0 - 0.10, z + s * 0.27, 0.62), W(X0 + 0.06, z + s * 0.28, 0.92), W(X0 + 0.34, z + s * 0.28, 0.98), W(X0 + 0.56, z + s * 0.28, 0.84), W(X0 + 0.62, z + s * 0.28, 0.0)], 0.028, 6, KERB_Y)
            [M.tube([W(X0 - 0.14, z - 0.24, h), W(X0 - 0.14, z + 0.24, h)], 0.017, 5, KERB_Y, False) for h in np.arange(-hz(z) - 1.3, 0.05, 0.30)]
            LADDERS.append([round(X0, 2), round(hz(z), 2), round(float(z), 2)])
            decal('paint', (X0 + 1.35, z), (0, 1), 1.5, 1.3, (0.62, 0.42, 0.05), 0.75, None)
        # ------------------------------------------------ lifebuoy, shore power
        if i % 3 == 1 and free(c, 3.0):
            p = np.array(W(X0 + 1.7, c)); M.box(p + (-0.05, -0.05, 0), p + (0.05, 0.05, 1.55), 0.01, WT); M.box(p + (0.05, -0.42, 0.72), p + (0.09, 0.42, 1.62), 0.01, RD); M.lathe([(0.21, -0.035), (0.33, -0.05), (0.36, 0.0), (0.33, 0.05), (0.21, 0.035)], 18, 'x', p + (0.16, 0, 1.17), RING, caps=False); [M.box(p + (0.105, dy - 0.045, 1.17 + dh - 0.045), p + (0.222, dy + 0.045, 1.17 + dh + 0.045), 0.01, WT) for dy, dh in ((0.28, 0), (-0.28, 0), (0, 0.28), (0, -0.28))]; o.cbox((X0 + 1.7, hz(c) + 0.8, c), (0.1, 0.8, 0.4))
        if i % 3 == 2 and free(c, 3.0):
            p = np.array(W(X0 + 2.0, c)); M.box(p + (-0.28, -0.55, 0.08), p + (0.28, 0.55, 1.25), 0.02, GR); M.box(p + (-0.34, -0.61, 0), p + (0.34, 0.61, 0.08), 0.01, CONC); M.box(p + (0.28, -0.45, 0.25), p + (0.295, -0.03, 1.12), 0.006, Mat('#48525a', 0.5, 0, 'paintworn')); M.box(p + (0.28, 0.03, 0.25), p + (0.295, 0.45, 1.12), 0.006, Mat('#48525a', 0.5, 0, 'paintworn')); M.box(p + (0.296, -0.30, 0.8), p + (0.30, -0.18, 0.92), 0, KERB_Y); o.cbox((X0 + 2.0, hz(c) + 0.62, c), (0.3, 0.62, 0.58))
        # ------------------------------------------------ paint: a line the crane drivers can see, hatching by the bollards
        for q in range(4): z = a + 3.0 + q * 6.0; decal('paint', (X0 + 2.75, z), (0, 1), 6.0, 0.16, (0.60, 0.40, 0.05), 0.85, None, rep=True)
        # ------------------------------------------------ crane rails on their concrete beams
        if min(cranes) - 44 < c < max(cranes) + 52 and not shed(X0 + 12, c):
            for x in (-1040.5, -1055.5):
                xs = x - X0; e = hz(c) ; h0 = float(top(x, a)) - yr; h1 = float(top(x, a + seg)) - yr; p0 = np.array((xs, c - a, h0)); p1 = np.array((xs, c - a - seg, h1)); beam(M, p0 + (0, 0, 0.004), p1 + (0, 0, 0.004), 1.15, CONC, 0.016); beam(M, p0 + (0, 0, 0.012), p1 + (0, 0, 0.012), 0.11, RAIL, 0.036); [beam(M, p0 + (s * 0.09, 0, 0.010), p1 + (s * 0.09, 0, 0.010), 0.045, KERB_K, 0.012) for s in (-1, 1)]
        # ------------------------------------------------ berth numbers, read from the quay looking out to the ships
        if i % 6 == 2:
            t = 'BERTH %d' % (i // 6 + 1); hh = 1.5; letters(M, t, hh, lambda u, v: W(X0 + 7.2 - v, c - u, 0.018), TXT)
        put(o.trim, kit_arrays(M), (X0, yr, c), 0.0)
    # ---------------------------------------------------- what dockers leave about, clear of the lanes and the gangway
    for z in np.arange(z0 + 9, z1 - 6, 7.3):
        if not free(z, 5.0) or any(abs(z - q) < 2.4 for q in lad) or r.random() > 0.55: continue
        k = ('pallets', 'pallet', 'crate', 'crate', 'barrel', 'spool', 'cone', 'cone', 'tyres', 'boxes', 'planks', 'trash')[int(r.integers(12))]; prop(k, X0 + r.uniform(1.9, 2.5), z, r.uniform(0, 6.28), 1.0, float(top(X0 + 2.2, z)))
    # hatch covers and a spreader frame lying under the cranes
    for z in (132.0, 206.0, 40.0):
        o = cell(X0 + 23.6, z); y = float(top(X0 + 23.6, z)); M = Mesh()
        for lv in range(3): M.box((-3.6 + 0.12 * (lv % 2), -5.2, 0.10 + lv * 0.42), (3.6 + 0.12 * (lv % 2), 5.2, 0.46 + lv * 0.42), 0.02, HATCH if lv != 1 else Mat('#3e4a4d', 0.55, 0, 'paintworn')); [M.box((sx * 2.2 - 0.12, sy * 3.6 - 0.12, lv * 0.42), (sx * 2.2 + 0.12, sy * 3.6 + 0.12, 0.10 + lv * 0.42), 0, WOOD_) for sx in (-1, 1) for sy in (-1, 1)]
        put(o.trim, kit_arrays(M), (X0 + 23.6, y, z), 0.0); o.cbox((X0 + 23.6, y + 0.65, z), (3.7, 0.65, 5.2))
    return LADDERS
WOOD_ = Mat('#6d5a41', 0.8, 0, 'planks')
