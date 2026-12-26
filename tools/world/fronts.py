"""Shop fronts somebody can walk through. buildings.emit() hands over the street-level bays of a house; here it is decided which of them get a
furnished room (tools/world/shops.py), how the painted front is cut so that the real one can take its place, and what is solid."""
from wmesh import *
import json, glob, struct, shapely, shapely.geometry as sg
RD = os.path.join(ROOT, 'build', 'rooms')
KINDS = ['cafe', 'diner', 'bar', 'grocer', 'clothes', 'pharmacy', 'clinic', 'books', 'records', 'guns', 'pawn', 'bank', 'office', 'laundry', 'arcade', 'gym', 'hardware', 'florist', 'flat', 'lobby']
STYLES = ['glass', 'wood', 'steel', 'lobby']; TILE = {'shop_glass': 'glass', 'shop_wood': 'wood', 'cafe_steel': 'steel', 'lobby': 'lobby'}; NAME = {v: k for k, v in TILE.items()}
SIGN = {}
for k_, l_ in dict(cafe=(3, 20, 35), diner=(6, 17, 30, 31, 32, 36, 50, 54, 58), bar=(0, 7, 24, 29, 33, 48, 51, 53), grocer=(2, 11, 38, 40, 49), clothes=(10, 34, 43), pharmacy=(4,), clinic=(26, 46), books=(15,), records=(1,), guns=(41,), pawn=(12, 21, 37, 39), bank=(13,), office=(5, 16, 25, 44, 45, 47, 52, 57, 59), laundry=(9,), arcade=(14, 19), gym=(8, 28), hardware=(23, 27, 42, 55, 56), florist=(22,), flat=(18,)).items():
    for i_ in l_: SIGN[i_] = k_
# painted front in metres of its own tile: what gives way to the real front, and what stays
CUT = dict(glass=(5.0, 4.3, [(0.28, 0.46, 4.72, 3.24), (1.95, 0.0, 3.05, 0.46)], [(0, 0, 0.28, 4.3), (4.72, 0, 5.0, 4.3), (0.28, 3.24, 4.72, 4.3), (0.28, 0, 1.95, 0.46), (3.05, 0, 4.72, 0.46)], 3.77),
           wood=(4.8, 4.3, [(0.36, 0.0, 1.28, 3.32), (1.35, 0.82, 4.5, 3.32)], [(0, 0, 0.36, 4.3), (4.5, 0, 4.8, 4.3), (0.36, 3.32, 4.5, 4.3), (1.28, 0, 1.35, 3.32), (1.35, 0, 4.5, 0.82)], 3.63),
           steel=(5.0, 4.3, [(0.35, 0.62, 3.35, 3.3), (3.55, 0.0, 4.65, 3.3)], [(0, 0, 0.35, 4.3), (4.65, 0, 5.0, 4.3), (0.35, 3.3, 4.65, 4.3), (3.35, 0, 3.55, 3.3), (0.35, 0, 3.35, 0.62)], 3.86),
           lobby=(5.0, 4.6, [(0.4, 0.0, 4.6, 3.72)], [(0, 0, 0.4, 4.6), (4.6, 0, 5.0, 4.6), (0.4, 3.72, 4.6, 4.6)], 4.1))
WAY = dict(glass=(1.98, 3.02, 2.30, 0.75), wood=(0.38, 1.33, 2.46, 0.30), steel=(3.58, 4.62, 2.35, 0.30), lobby=(1.62, 2.50, 2.48, 0.30))      # the way in, room coordinates (5 m wide): x from, to, height, how deep the reveal is
META = {}
def meta(name):
    if name not in META:
        f = os.path.join(RD, name + '.bin'); META[name] = None
        if os.path.exists(f): b = open(f, 'rb'); b.read(4); n = struct.unpack('<I', b.read(4))[0]; META[name] = json.loads(b.read(n))['meta']
    return META[name]
def have(kind): return [s for s in STYLES if meta(f'{kind}_{s}')]
SHOPS = []; TAKEN = []                                       # every room of the city; the ground they stand on
DEPTH = 7.92
class Bay:
    """One bay of a house front: O = its left end seen from the street, R = to the right, n = out into the street"""
    def __init__(s, A, B, nor): s.A, s.B = A, B; s.O = np.asarray(B, float); s.w = float(np.hypot(*(A - B))); s.R = (A - B) / s.w; s.n = np.asarray(nor, float); s.room = None; s.style = None; s.why = 'beside another'
    def at(s, x, y, z): p = s.O + s.R * x - s.n * y; return (p[0], z, p[1])
    def rect(s, x0, y0, x1, y1): return sg.Polygon([s.at(x, y, 0)[::2] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
def choose(bays, poly, H, rng, wide=False):
    """Which bays get a room: shops of the story first, then those that stand in the way of the fewest others"""
    C = []
    for b in bays:
        if b.style is None: continue
        w = CUT[b.style][0]; kx = b.w / 5.0
        if not 0.80 <= b.w / w <= 1.32: b.why = 'width'; continue
        q = b.rect(0.10 * kx, 0.04, b.w - 0.10 * kx, DEPTH)
        if not poly.buffer(0.03, join_style='mitre').contains(q) and q.difference(poly).area > (0.10 if b.first else 0.015): b.why = 'sticks out %.2f m2' % q.difference(poly).area; continue
        if any(q.intersection(t).area > (0.08 if wide else 0.02) for t in TAKEN if t.distance(q) < 0.01): b.why = 'taken'; continue
        x0, x1 = WAY[b.style][:2]; e = [float(H(*b.at(x * kx, -0.30, 0)[::2])) + 0.15 for x in (x0, (x0 + x1) / 2, x1)]
        if max(e) - min(e) > 0.12 or any(float(H(*b.at(x * kx, 7.0, 0)[::2])) + 0.15 - e[1] > 1.2 for x in (0.5, 2.5, 4.5)): b.why = 'slope'; continue
        b.yb = max(e) + 0.015; b.q = q
        if not -1.05 < b.yb - b.y0 < (0.78 if b.first else 0.50): b.why = 'height %.2f' % (b.yb - b.y0); continue
        C.append(b)
    for f in [b for b in bays if b.first and not any(b is c for c in C)]:          # the shop of a place on the map moves next door if its own bay is unfit
        T = sorted((c for c in C if not c.first and c.kind != 'lobby' and [s for s in have(f.kind) if s != 'lobby']), key=lambda c: abs(c.i - f.i))
        if T:
            c = T[0]; print('  ', f.si, 'moves', c.i - f.i, 'bays:', f.why, flush=True)
            for k in ('first', 'si', 'kind', 'blade'): u, v = getattr(c, k), getattr(f, k); setattr(c, k, v); setattr(f, k, u)
            for b in (c, f): ok = [s for s in have(b.kind) if s != 'lobby']; b.style = b.style if b.style in ok else ok[0]
        elif any(c.first for c in C): f.first = False                             # the same sign already hangs over a real door round the corner
    near = {id(b): [c for c in C if c is not b and c.q.intersection(b.q).area > 0.02] for b in C}; free = set(id(b) for b in C)
    for b in sorted(C, key=lambda b: (not b.first, len(near[id(b)]), b.i)):
        if id(b) in free: b.room = True; TAKEN.append(b.q); free -= {id(b)} | {id(c) for c in near[id(b)]}
def pic(S, b, rect, tile, yb, ytop, tint, seed, ya, uoff):
    """A piece of the painted front; rect in metres of its tile, cut off at ytop"""
    w, h = CUT[b.style][:2]; e = 0.003; x0, z0, x1, z1 = rect; x0, x1 = max(x0 - e, 0), min(x1 + e, w); z0, z1 = max(z0 - e, 0), min(z1 + e, h, ytop - yb)
    if z1 - z0 < 0.01: return S.n
    k = b.w / w; a = lambda y: min(max((y - ya) / 20, 0), 1); P = [b.at(x0 * k, 0, yb + z1), b.at(x1 * k, 0, yb + z1), b.at(x1 * k, 0, yb + z0), b.at(x0 * k, 0, yb + z0)]; v = S.n
    S.add(P, (b.n[0], 0, b.n[1]), [(uoff + x0 / w, 1 - z1 / h), (uoff + x1 / w, 1 - z1 / h), (uoff + x1 / w, 1 - z0 / h), (uoff + x0 / w, 1 - z0 / h)], (tile + 64 * tint[0], seed), [(*tint[1], a(P[0][1]))] * 2 + [(*tint[1], a(P[2][1]))] * 2, [(0, 1, 2), (0, 2, 3)]); return v
def plate(o, V, n):
    """A flat convex piece of collision whose solid side looks along n"""
    V = np.asarray(V, float); g = np.cross(V[1] - V[0], V[2] - V[0]); I = [(0, i, i + 1) for i in range(1, len(V) - 1)]; o.collide(V, I if np.dot(-g, n) > 0 else [t[::-1] for t in I])
def shell(o, a, b, base, top, ways):
    """The outer wall of a house along one edge, with doorways; ways = (Bay, x0, x1, floor, height)"""
    d = b - a; L_ = float(np.hypot(*d)); d = d / L_; n = np.array([d[1], 0, -d[0]])
    def f(s0, s1, y0, y1):
        if s1 - s0 > 0.005 and y1 - y0 > 0.005: p, q = a + d * s0, a + d * s1; plate(o, [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], n)
    W = []; s = 0.0
    for q, x0, x1, fl, h in ways: t = [float((np.array(q.at(x, 0, 0))[[0, 2]] - a) @ d) for x in (x0, x1)]; W.append((min(t), max(t), fl, h))
    for s0, s1, fl, h in sorted(W): f(s, s0, base, top); f(s0, s1, base, fl); f(s0, s1, fl + h, top); s = s1
    f(s, L_, base, top)
def inside(o, b, name):
    """Everything solid in a room: floor, ceiling, walls, the reveal of the door, furniture"""
    M = meta(name); k = b.w / 5.0; H_ = M['h']; y = b.yb; x0, x1, hd, dp = WAY[b.style]; x0 *= k; x1 *= k; X0, X1 = 0.12 * k, 4.88 * k; Y0, Y1 = 0.30, 7.80; n3 = np.array([b.n[0], 0, b.n[1]]); r3 = np.array([b.R[0], 0, b.R[1]]); up = np.array([0, 1.0, 0])
    A = lambda q: [b.at(*p) for p in q]
    plate(o, A([(x0, -0.02, y), (x1, -0.02, y), (x1, Y0, y), (x0, Y0, y)]), up); plate(o, A([(X0, Y0, y), (X1, Y0, y), (X1, Y1, y), (X0, Y1, y)]), up); plate(o, A([(X0, Y0, y + H_), (X1, Y0, y + H_), (X1, Y1, y + H_), (X0, Y1, y + H_)]), -up)
    plate(o, A([(X0, Y0, y - 0.3), (X0, Y1, y - 0.3), (X0, Y1, y + H_), (X0, Y0, y + H_)]), r3); plate(o, A([(X1, Y0, y - 0.3), (X1, Y1, y - 0.3), (X1, Y1, y + H_), (X1, Y0, y + H_)]), -r3); plate(o, A([(X0, Y1, y - 0.3), (X1, Y1, y - 0.3), (X1, Y1, y + H_), (X0, Y1, y + H_)]), n3)
    for a_, b_, c_, d_ in ((X0, x0, 0, H_), (x1, X1, 0, H_), (x0, x1, hd, H_)): plate(o, A([(a_, Y0, y + c_), (b_, Y0, y + c_), (b_, Y0, y + d_), (a_, Y0, y + d_)]), -n3)
    for x, s in ((x0, 1), (x1, -1)): plate(o, A([(x, 0, y - 0.3), (x, dp, y - 0.3), (x, dp, y + hd), (x, 0, y + hd)]), r3 * s)
    plate(o, A([(x0, 0, y + hd), (x1, 0, y + hd), (x1, dp, y + hd), (x0, dp, y + hd)]), -up); yaw = math.atan2(b.n[0], b.n[1])
    if dp > 0.31:
        for x in (x0, x1): c = b.at(x + (-0.035 if x == x0 else 0.035), (Y0 + dp) / 2, y + H_ / 2); o.cbox(c, (0.034, H_ / 2, (dp - Y0) / 2 + 0.01), yaw)
    for q in M['solid']:
        if q[5] - q[2] < 0.05 or q[2] > 1.9: continue
        c = b.at((q[0] + q[3]) / 2 * k, (q[1] + q[4]) / 2, y + (q[2] + q[5]) / 2); o.cbox(c, (max((q[3] - q[0]) / 2 * k, 0.01), (q[5] - q[2]) / 2, max((q[4] - q[1]) / 2, 0.01)), yaw)
def record(o, b, name, sign, holes, poi):
    kind, style = name.rsplit('_', 1); SHOPS.append(dict(o=o, p=[round(float(v), 3) for v in b.at(0, 0, b.yb)], yaw=round(math.atan2(b.n[0], b.n[1]), 4), w=round(b.w, 3), style=STYLES.index(style), kind=KINDS.index(kind), sign=-1 if sign is None else int(sign[4:]), hole=[int(v) for v in holes], poi=poi or '')); return SHOPS[-1]
def table(cells):
    """For the game: [x, y, z, yaw, width, style, kind, sign, cell x, cell z, first vertex of what gives way, how many quads, name of the place]"""
    K_ = {id(c): k for k, c in cells.items()}; return [[*s['p'], s['yaw'], s['w'], s['style'], s['kind'], s['sign'], *K_[id(s['o'])], s['hole'][0], len(s['hole']), s['poi']] for s in SHOPS]
def tell(BUILD):
    import collections
    V = [v for _, B in BUILD for v in B.get('bays', []) if v.style]; print('walk-in rooms', len(SHOPS), 'of', len(V), 'shop bays; without:', dict(collections.Counter(v.why.split()[0] for v in V if not v.room)), flush=True)
