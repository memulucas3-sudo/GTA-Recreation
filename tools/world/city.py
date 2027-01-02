"""Assemble Port Maren: ground, kerbs, markings, lots, landmarks, street furniture and AI graphs -> build/world/cells/*.npz"""
import pickle, json, time
from buildings import *
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
import laylite; LY = laylite.load() if laylite.fresh() else __import__('layout')
t0 = time.time(); D = pickle.load(open(os.path.join(BUILD, 'layout.pkl'), 'rb')); nodes, edges, blocks, zone, land, HF, road, road_sharp, rural, xw, deg, PADS, SITES, NOLD, CITY, TOWNS, DESERT = [D[k] for k in ('nodes', 'edges', 'blocks', 'zone', 'land', 'H', 'road', 'road_sharp', 'rural', 'xw', 'deg', 'PADS', 'SITES', 'NOLD', 'CITY', 'TOWNS', 'desert')]
PART = os.environ.get('PART', ''); OLDT = PART in ('', 'old'); COUNTY = PART != 'old'      # PART = one town (alder, cinder, merrin, strip) or a window x0,z0,x1,z1: only that piece is built, for a quick look
WIN = None if not PART or PART == 'old' else sg.box(*TOWNS[PART]['zone'].buffer(130).bounds) if PART in TOWNS else sg.box(*[float(v) for v in PART.split(',')])
def inwin(g): return WIN is None or WIN.intersects(g)
def desert_at(x, z): return ndi.map_coordinates(DESERT, [(np.atleast_1d(np.asarray(z, float)) - Z0) / 6, (np.atleast_1d(np.asarray(x, float)) - X0) / 6], order=1, mode='nearest')
def H(x, z): return LY.sample(HF, x, z)
def split_blocks(bl):                                       # the outer ring touches the port, the promenade and the suburbs: cut it up
    out = []
    for b in bl:
        x0, z0, x1, z1 = b['poly'].bounds
        for q in ([sg.box(-2000, -2000, 2000, 2000)] if max(x1 - x0, z1 - z0) < 900 else [sg.box(-2000, -2000, -600, 2000), sg.box(-600, -2000, 930, 0), sg.box(-600, 0, 930, 2000), sg.box(930, -2000, 2000, 430), sg.box(930, 430, 2000, 2000)]):
            for g in getattr(b['poly'].intersection(q), 'geoms', [b['poly'].intersection(q)]):
                if g.geom_type == 'Polygon' and g.area > 60: c = g.representative_point(); out.append(dict(id=len(out), poly=g, dist=LY.district(c.x, c.y), c=(c.x, c.y)))
    rest = []
    for b in out:                                           # a new road out of town takes a bite: the larger part keeps the number, so the houses of all other blocks stay what they were
        if b['poly'].intersection(D['CUT']).area > 1: q = sorted((t for t in getattr(b['poly'].difference(D['CUT']), 'geoms', [b['poly'].difference(D['CUT'])]) if t.area > 60), key=lambda t: -t.area); b['poly'] = q[0]; rest += [dict(poly=t, dist=b['dist'], c=b['c']) for t in q[1:]]
    for b in rest + new_: b['id'] = len(out); out.append(b)
    return out
new_ = [dict(b, key=i) for i, b in enumerate(blocks[NOLD:])]; new_ = [b for b in new_ if COUNTY and inwin(b['poly'])]
if OLDT: blocks = split_blocks(blocks[:NOLD]); NTOWN = len(blocks) - len(new_)
else: blocks = [dict(b, id=i) for i, b in enumerate(new_)]; NTOWN = 0
TB = blocks[:NTOWN]; NB = blocks[NTOWN:]; TE = [e for e in edges if not e.get('new')] if OLDT else []; NE = [e for e in edges if e.get('new') and inwin(sg.LineString(e['pts']))] if COUNTY else []; ONODE = {n for e in edges if not e.get('new') for n in (e['a'], e['b'])}
rng = np.random.default_rng(2024); MK = json.load(open(os.path.join(ROOT, 'build', 'marks', 'marks.json')))
GL = {n: i for i, n in enumerate(['asphalt', 'asphalt_old', 'sidewalk', 'concrete', 'herring', 'setts', 'grass', 'dry', 'dirt', 'sand', 'rock', 'roof', 'planks', 'field', 'plaza', 'granite'])}; GM = [5, 5, 6, 6, 2.4, 1.6, 2.6, 2.6, 4, 4, 8, 5, 3.6, 6, 4, 3]
class CellOut(Out):
    def __init__(s): super().__init__(); s.ground = Surf(); s.decal = Surf(); s.props = {}
cells = {}
def cell(x, z):
    k = (int(np.clip((x + HALF) // CELL, 0, NC - 1)), int(np.clip((z + HALF) // CELL, CJ0, CJ0 + NC - 1)))
    if k not in cells: cells[k] = CellOut()
    return cells[k]
TWIN = dict(rock_l='rock_m', rock_s='rock_t', rockd='rocke'); SEAT = dict(rock_l=1.5, rock_m=1.5, rock_s=0.6, rock_t=0.6, rockd=1.6, rocke=1.5)
def prop(kind, x, z, yaw=0.0, sc=1.0, y=None, tint=(1, 1, 1), extra=0.0):
    if kind in TWIN and math.sin(x * 12.9898 + z * 78.233) > 0: kind = TWIN[kind]                    # every second rock has the other shape
    if y is None and kind in SEAT: q = SEAT[kind] * sc; h = [float(H(x + a, z + b)) for a, b in ((q, 0), (-q, 0), (0, q), (0, -q))]; y = 0.4 * float(H(x, z)) + 0.6 * min(h)      # and sits in the slope, not on it
    cell(x, z).props.setdefault(kind, []).append((x, float(H(x, z)) if y is None else y, z, yaw, sc, *tint, extra))
    if kind == 'stall': lights.append((x, z, 5.5, (1.0, 0.78, 0.50), 0.62))                    # the bulb under the awning
solid = []                                                  # (polygon) things props must not stand in
lights = []                                                 # x, z, radius, rgb, strength
def nrm(x, z): e = 2.0; g = np.stack([-(H(x + e, z) - H(x - e, z)) / (2 * e), np.ones_like(np.asarray(x, float)), -(H(x, z + e) - H(x, z - e)) / (2 * e)], -1); return g / np.linalg.norm(g, axis=-1, keepdims=True)

GR = 8.0; LEVEL = []; _LV = None                              # LEVEL: sites that were levelled; the ground follows the 3 m height grid exactly round them
LATE = []                                                    # whatever lies on the earth is built last, when all sites have been levelled
def late(f):
    def w(*a, **k): LATE.append((f, a, k, GR))
    return w
def flush_ground():
    global GR, _LV
    _LV = shapely.union_all([q.buffer(7.0, join_style='mitre') for q in LEVEL]) if LEVEL else sg.Polygon(); shapely.prepare(_LV); keep = GR
    for f, a, k, g in LATE: GR = g; f(*a, **k)
    GR = keep; LATE.clear()
def pieces(poly):
    """Clip a polygon to the lattice (8 m, 3 m next to levelled sites); yields (vertices, triangles)."""
    if GR > 3.5 and _LV is not None and not _LV.is_empty and poly.intersects(_LV): yield from cut_up(poly.intersection(_LV), 3.0); yield from cut_up(poly.difference(_LV), GR)
    else: yield from cut_up(poly, GR)
def cut_up(poly, GR):
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type != 'Polygon' or g.area < 0.02: continue
        x0, z0, x1, z1 = g.bounds; ix = np.arange(math.floor((x0 + HALF) / GR), math.ceil((x1 + HALF) / GR)); iz = np.arange(math.floor((z0 + HALF) / GR), math.ceil((z1 + HALF) / GR)); A, B = np.meshgrid(ix, iz); A = A.ravel() * GR - HALF; B = B.ravel() * GR - HALF; bx = shapely.box(A, B, A + GR, B + GR); shapely.prepare(g); full = shapely.contains_properly(g, bx); hit = shapely.intersects(g, bx) & ~full
        for a, b in zip(A[full], B[full]): yield np.array([(a, b), (a + GR, b), (a + GR, b + GR), (a, b + GR)]), np.array([(0, 1, 2), (0, 2, 3)])
        for q in shapely.intersection(g, bx[hit]):
            for p in getattr(q, 'geoms', [q]):
                if p.geom_type != 'Polygon' or p.area < 1e-3: continue
                rs = [np.array(p.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in p.interiors]; V = np.vstack(rs); yield V, ec.triangulate_float64(V, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3)
def lattice_cuts(a, b):
    """Points where the segment a-b crosses the lattice the neighbouring ground is cut by, so that kerbs and ground share their corners."""
    def cross(p, q, G):
        t = [0.0, 1.0]
        for k in (0, 1):
            d = q[k] - p[k]
            if abs(d) > 1e-6: i = np.arange(math.ceil((min(p[k], q[k]) + HALF) / G), math.floor((max(p[k], q[k]) + HALF) / G) + 1); t += [float(v) for v in ((i * G - HALF) - p[k]) / d]
        t = np.unique(np.round([v for v in t if 0 <= v <= 1], 6)); return [p + (q - p) * v for v in t]
    a, b = np.asarray(a, float), np.asarray(b, float)
    if GR < 3.5 or _LV is None or _LV.is_empty or not sg.LineString([a, b]).intersects(_LV): return cross(a, b, GR)
    L_ = sg.LineString([a, b]); r = []
    for G, g in ((3.0, L_.intersection(_LV)), (GR, L_.difference(_LV))):
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'LineString' and q.length > 1e-4: r += cross(*[np.array(c) for c in (q.coords[0], q.coords[-1])], G)
    d = (b - a) / max(np.hypot(*(b - a)), 1e-9); r = sorted(r, key=lambda p: (p - a) @ d); return [p for i, p in enumerate(r) if i == 0 or np.hypot(*(p - r[i - 1])) > 0.004]
RCLS = ['blvd', 'ave', 'st', 'lane', 'rural', 'hwy', 'ramp', 'trunk']; _RI = None
def on_road(V, I):
    """Splits a piece of road by the street it belongs to: (corners, triangles, kind of road 1-8, distance to the right of its middle line, how far out of the junctions 0-1). Wheel tracks and oil are drawn from that (ground.gdshader)."""
    global _RI
    if _RI is None:
        Q, J, S_ = [], [], []
        for n, e in enumerate(TE + NE):
            if e['elev'] is not None: continue
            P = e['pts']; s0 = 0.0; L_ = float(np.hypot(*np.diff(P, axis=0).T).sum())
            for a, b in zip(P, P[1:]):
                l = float(np.hypot(*(b - a)))
                if l < 1e-3: continue
                t = (np.arange(max(1, int(l / 2))) + 0.5) / max(1, int(l / 2)); Q.append(a + (b - a) * t[:, None]); J += [len(S_)] * len(t); S_.append((RCLS.index(e['cls']) + 1, *a, *((b - a) / l), s0, L_, trims.get((e['id'], 0), 0) if len(deg.get(e['a'], ())) > 2 else -99, trims.get((e['id'], 1), 0) if len(deg.get(e['b'], ())) > 2 else -99, e['hw'])); s0 += l
        _RI = (cKDTree(np.vstack(Q)), np.array(J), np.array(S_, float))
    T, J, S_ = _RI; m = V[I].mean(1); d, j = T.query(m, k=8); g = J[j]; best = g[np.arange(len(m)), np.argmin(d / S_[g, 9], axis=1)]
    for q in np.unique(best):
        F = I[best == q]; u, inv = np.unique(F, return_inverse=True); X = V[u]; r, ax, az, vx, vz, s0, L_, ta, tb, hw = S_[q]; dx, dz = X[:, 0] - ax, X[:, 1] - az; s = s0 + dx * vx + dz * vz; sd = np.clip(dz * vx - dx * vz, -24, 24)
        yield X, inv.reshape(-1, 3), int(r), sd, np.clip((s - ta - 0.5) / 6, 0, 1) * np.clip((L_ - tb - 0.5 - s) / 6, 0, 1)
@late
def ground(poly, layer, lift=0.0, ang=0.0, shade=1.0, walk=True, hfn=None, lanes=False, core=None, fade=1.5):      # core: only a border round that patch; its fourth colour falls from 1 to 0 over "fade" metres, and it slopes down to the land
    k = 1 / GM[GL[layer]]; c, s = math.cos(ang), math.sin(ang)
    for V, I in pieces(poly):
        if lanes:
            m = V.mean(0); o = cell(*m)
            for V2, I2, rd, sd, us in on_road(V, I): x, z = V2[:, 0], V2[:, 1]; P = np.column_stack([x, H(x, z) + lift, z]); o.ground.add(P, nrm(x, z), np.column_stack([x * c + z * s, -x * s + z * c]) * k, np.column_stack([np.full(len(x), GL[layer] + 16.0 * rd), sd]), np.column_stack([np.full((len(x), 3), shade), us]), I2); o.collide(P, I2)
            continue
        m = V.mean(0); o = cell(*m); x, z = V[:, 0], V[:, 1]; k4 = 1.0 if core is None else 1.0 - np.clip(shapely.distance(core, shapely.points(V)) / fade, 0, 1); y = (H(x, z) if hfn is None else hfn(x, z)) + (lift if core is None else 0.004 + (lift - 0.004) * k4); P = np.column_stack([x, y, z]); o.ground.add(P, nrm(x, z), np.column_stack([x * c + z * s, -x * s + z * c]) * k, (GL[layer], 0), (shade, shade, shade, 1) if core is None else np.column_stack([np.full((len(x), 3), shade), k4]), I)
        if walk: o.collide(P, I)
SKIRT = []                                                      # outer edges of the built-up ground; solid where they stand high enough (see city_export)
@late
def vwall(P, y0fn, y1fn, layer, shade=1.0, coll=True):
    """Vertical strip along polyline P facing its right-hand side."""
    for a, b in zip(P, P[1:]):
        L_ = np.hypot(*(b - a)); C_ = lattice_cuts(a, b)
        for p, q in zip(C_, C_[1:]):
            d = (b - a) / max(L_, 1e-6); N = (-d[1], 0, d[0]); o = cell(*(p + q) / 2); k = 1 / GM[GL[layer]]; ya, yb, yc, yd = y0fn(*p), y0fn(*q), y1fn(*q), y1fn(*p); l = np.hypot(*(q - p))
            o.ground.quad((p[0], ya, p[1]), (q[0], yb, q[1]), (q[0], yc, q[1]), (p[0], yd, p[1]), N, [(0, (yd - ya) * k), (l * k, (yc - yb) * k), (l * k, 0), (0, 0)], (GL[layer], 0), (shade, shade, shade, 1))
            if coll: o.solid([(p[0], ya, p[1]), (q[0], yb, q[1]), (q[0], yc, q[1]), (p[0], yd, p[1])], N)
@late
def quaywall(a, c):
    """The harbour's edge: rough granite blocks from the quay down to the sea floor, facing the right-hand side of a -> c"""
    a, c = np.asarray(a, float), np.asarray(c, float); d = (c - a) / max(np.hypot(*(c - a)), 1e-6); N = (-d[1], 0, d[0]); C_ = lattice_cuts(a, c); s = 0.0; k = 1 / 3.2
    for p, q in zip(C_, C_[1:]):
        o = cell(*(p + q) / 2); l = np.hypot(*(q - p)); yp, yq = float(H(*p)) + CURB, float(H(*q)) + CURB; P = np.array([(p[0], -7, p[1]), (q[0], -7, q[1]), (q[0], yq, q[1]), (p[0], yp, p[1])], float)
        o.facade.add(P, N, [(s * k, (yp + 7) * k), ((s + l) * k, (yq + 7) * k), ((s + l) * k, 0), (s * k, 0)], (TX['render_blank'] + 64 * WI['blocks'], 0.31), np.column_stack([np.tile(srgb('#7d7567'), (4, 1)), [0, 0, 0.2, 0.2]]), [(0, 1, 2), (0, 2, 3)]); o.solid([tuple(v) for v in P], N); s += l
@late
def decal(kind, c, d, l, w, col=(1, 1, 1), a=1.0, yf=None, lift=0.016, split=6.0, rep=False):
    """Oriented decal centred at c, long axis d; subdivided so it hugs the terrain."""
    u0, v0, u1, v1 = MK[kind]; d = np.asarray(d, float); s = np.array([-d[1], d[0]]); n = max(1, int(math.ceil(l / split))); c = np.asarray(c, float)
    for i in range(n):
        p = [c + d * (l * (t - 0.5)) + s * (w * q) for t, q in ((i / n, -0.5), ((i + 1) / n, -0.5), ((i + 1) / n, 0.5), (i / n, 0.5))]; m = (p[0] + p[2]) / 2; o = cell(*m); f = yf or (lambda x, z: float(H(x, z)))
        if rep: ua, ub = u0, u0 + (u1 - u0) * min(1, l / n / 8.0)
        else: ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        o.decal.quad(*[(q[0], f(*q) + lift, q[1]) for q in p], (0, 1, 0), [(ua, v1), (ub, v1), (ub, v0), (ua, v0)], (0, 0), (*col, a))
@late
def decalV(kind, c, d, l, w, **k):
    """Same but the image's vertical axis runs along d (arrows)."""
    u0, v0, u1, v1 = MK[kind]; d = np.asarray(d, float); s = np.array([-d[1], d[0]]); c = np.asarray(c, float); p = [c - d * l / 2 - s * w / 2, c - d * l / 2 + s * w / 2, c + d * l / 2 + s * w / 2, c + d * l / 2 - s * w / 2]; o = cell(*c); f = k.get('yf') or (lambda x, z: float(H(x, z))); o.decal.quad(*[(q[0], f(*q) + 0.016, q[1]) for q in p], (0, 1, 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], (0, 0), (*k.get('col', (0.92, 0.92, 0.9)), k.get('a', 0.85)))

# ============================================================ street polygons
SWALK = {'downtown': 4.4, 'midtown': 3.8, 'oldquay': 3.3, 'beach': 4.4, 'northside': 3.5, 'industrial': 2.8, 'port': 2.2, 'suburb': 2.6, 'mainst': 2.7, 'village': 1.7, 'strip': 2.4, 'close': 2.0, 'oldcity': 2.1, 'villas': 2.0, 'casino': 6.0, 'wells': 3.4, 'ranch': 2.2}
hw_pts = next(e for e in edges if e['cls'] == 'hwy'); XP = hw_pts['pts']; XL = hw_pts['elev']; XH = LY.CLASS['hwy']['hw']
ramp = so_ramp = shapely.union_all([sg.LineString(XP[i:i + 2]).buffer(XH + 0.4, cap_style='flat') for i in range(len(XP) - 1) if min(XL[i], XL[i + 1]) < 4.7]).buffer(0.3)
xshadow = sg.LineString(XP).buffer(XH + 1.2, cap_style='flat')
R = road.difference(ramp)
if WIN is not None: R = R.intersection(WIN)
RB = R.buffer(0.35); shapely.prepare(RB)
def is_road(x, z): return shapely.contains_xy(RB, x, z)
for b in blocks:
    p = b['poly'].difference(ramp)
    if p.is_empty: continue
    p = p.buffer(0); sw = SWALK[b['dist']]; mr = p.minimum_rotated_rectangle.exterior.coords; e = np.diff(np.array(mr)[:3], axis=0); e = e[np.argmax(np.hypot(*e.T))]; b['ang'] = math.atan2(e[1], e[0]); b['sw'] = sw
    for g in getattr(p, 'geoms', [p]):
        for ri, r_ in enumerate([g.exterior] + list(g.interiors)):      # kerbs, quay walls, outer skirts
            C = np.array(sg.polygon.orient(sg.Polygon(r_), -1 if ri else 1).exterior.coords)[::-1]
            for a, c in zip(C, C[1:]):
                l = np.hypot(*(c - a))
                if l < 1e-3: continue
                m = (a + c) / 2; d = (c - a) / l; out = m + np.array([-d[1], d[0]]) * 0.25
                if is_road(*out): vwall([a, c], lambda x, z: float(H(x, z)) - 0.12, lambda x, z: float(H(x, z)) + CURB, 'granite', 1.0, False)
                elif not land.contains(sg.Point(m + np.array([-d[1], d[0]]) * 2.0)): quaywall(a, c)
                else: vwall([a, c], lambda x, z: float(H(x, z)) - 1.8, lambda x, z: float(H(x, z)) + CURB, 'concrete', 0.8, False); SKIRT.append((a, c))
    rim_ = p.difference(p.buffer(-0.32)); ground(rim_, 'granite', CURB, b['ang']); inner = p.buffer(-sw, join_style='mitre'); walk = p.buffer(-0.32).difference(inner); ground(walk, {'oldquay': 'plaza', 'downtown': 'sidewalk', 'beach': 'plaza', 'mainst': 'plaza', 'close': 'plaza', 'oldcity': 'plaza', 'casino': 'plaza', 'wells': 'concrete', 'ranch': 'concrete'}.get(b['dist'], 'sidewalk'), CURB, b['ang'], {'industrial': 0.94, 'port': 0.94, 'casino': 1.08, 'wells': 1.04}.get(b['dist'], 1.0)); b['inner'] = inner; b['used'] = []
print('ground', round(time.time() - t0, 1), 's', flush=True)
# ============================================================ node trims / signals / markings
def edge_dir(e, end):
    P = e['pts']; d = (P[1] - P[0]) if end == 0 else (P[-2] - P[-1]); return d / np.hypot(*d)
E = {e['id']: e for e in edges}; trims = {}; sig = {}; rng2 = np.random.default_rng(2025)      # rng2: the dice of everything that is new, so that the old town never changes
for n, L_ in deg.items():
    if len(L_) < 2: continue
    for i in L_:
        e = E[i]; end = 0 if e['a'] == n else 1; d = edge_dir(e, end); t = 0
        for j in L_:
            if j == i: continue
            f = E[j]; g = edge_dir(f, 0 if f['a'] == n else 1); si = abs(d[0] * g[1] - d[1] * g[0]); co = d @ g
            if si < 0.35: t = max(t, 2.0 if co < 0 else 14); continue
            t = max(t, (f['hw'] + e['hw'] * abs(co)) / si)
        trims[(i, end)] = min(t + 1.5, 26)
    big = [E[i] for i in L_ if E[i]['cls'] in ('ave', 'blvd')]
    if isinstance(n, tuple) and len(L_) >= 3 and (n in ONODE or LY.town_at(*nodes[n]) == 'cinder') and (len(big) >= 2 or sum(E[i]['cls'] == 'st' for i in L_) >= 4 and LY.district(*nodes[n]) in ('downtown', 'midtown')): sig[n] = round(float((rng if n in ONODE else rng2).random()) * 40, 1)
def along(e, s):
    P = e['pts']; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.clip(s, 0, d[-1]); i = min(np.searchsorted(d, s, side='right') - 1, len(P) - 2); t = (s - d[i]) / (d[i + 1] - d[i]); v = (P[i + 1] - P[i]) / (d[i + 1] - d[i]); return P[i] + (P[i + 1] - P[i]) * t, v
def roadway(own):
    """The roadway of the streets for which own(e) holds, cut straight across where their junctions begin; a junction is theirs when at least half of the width that meets there is. Road works end in a saw cut, never in an arc"""
    from shapely.ops import substring; S_ = {}, {}; w = {}
    for e in edges:
        if e['elev'] is not None: continue
        o = bool(own(e)); L_ = float(np.hypot(*np.diff(e['pts'], axis=0).T).sum()); t = [trims.get((e['id'], k), 0) if len(deg.get(e[n], ())) > 2 else 0 for k, n in enumerate('ab')]
        for n in 'ab': q = w.setdefault(e[n], [0.0, 0.0, 0.0]); q[0] += e['hw']; q[1] += e['hw'] * o; q[2] = max(q[2], t['ab'.index(n)])
        if L_ - sum(t) > 0.5: S_[o][e['id']] = substring(sg.LineString(e['pts']), t[0], L_ - t[1]).buffer(e['hw'] + 6, cap_style='flat')
    J_ = [sg.Point(*nodes[n]).buffer(q[2] + 6) for n, q in w.items() if len(deg.get(n, ())) > 2 and q[1] >= q[0] * 0.499]
    return shapely.union_all([*S_[1].values(), shapely.union_all(J_).difference(shapely.union_all([*S_[0].values()]))])
mid_ = lambda e: e['pts'][len(e['pts']) // 2]
cobbled = lambda e: bool(e.get('new')) and not e['rural'] and TOWNS['alder']['core'].buffer(9).contains(sg.Point(mid_(e)))
setts = shapely.union_all([roadway(lambda e: not e.get('new') and e['cls'] == 'st' and LY.district(*mid_(e)) == 'oldquay' and e['a'][0] == e['b'][0]), roadway(cobbled)])
old = roadway(lambda e: LY.district(*mid_(e)) in ('oldquay', 'industrial', 'port', 'northside', 'mainst', 'village', 'wells', 'ranch', 'villas'))
ground(R.intersection(setts), 'setts', lanes=True); R2 = R.difference(setts); ground(R2.intersection(old), 'asphalt_old', lanes=True); ground(R2.difference(old), 'asphalt', lanes=True)
def elen(e): return float(np.hypot(*np.diff(e['pts'], axis=0).T).sum())
WHITE_, YEL = (0.93, 0.92, 0.88), (0.85, 0.6, 0.12)
def stripe(e, off, s0, s1, w=0.12, col=WHITE_, dash=None, yf=None, a=0.9):
    s = s0
    while s < s1 - 0.2:
        q = min(s + (dash[0] if dash else 7.0), s1); p, v = along(e, (s + q) / 2); r_ = np.array([-v[1], v[0]]); decal('paint', p + r_ * off, v, q - s, w, col, a, yf, rep=True); s = q + (dash[1] if dash else 0)
xy = cKDTree(XP); 
def deck(x, z): d_, i = xy.query((x, z)); i0 = max(0, min(i, len(XP) - 2)); a, b_ = XP[i0], XP[i0 + 1]; v = b_ - a; t = float(np.clip(np.dot((x, z) - a, v) / (v @ v), -1, 1)); t = t if t >= 0 or i0 == 0 else t; j = i0 if t >= 0 else i0 - 1; t = t if t >= 0 else 1 + t; j = max(j, 0); c = XP[j] + (XP[j + 1] - XP[j]) * t; return float(H(*c) + XL[j] + (XL[j + 1] - XL[j]) * t)
MANH = []; rng3 = np.random.default_rng(303)                    # and this one for marks that came later still
shapely.prepare(rural)
def rural_y(x, z): return float(H(x, z)) + (0.05 if rural.contains(sg.Point(x, z)) else 0.0)      # the asphalt of a country road lies 5 cm above the land, and so must its paint
def lane_mid(e, q):
    """The middle of the lane nearest to q metres right of the middle line."""
    c0 = {'st': 1.95, 'lane': 1.9, 'rural': 2.15, 'ramp': 0.0}.get(e['cls']); c0 = [c0] if c0 is not None else [e['med'] + 0.35 + e['lw'] * (i + 0.5) for i in range(2)]; return (1 if q >= 0 else -1) * min(c0, key=lambda c: abs(c - abs(q)))
for e in TE + NE:
    L_ = elen(e); ta = trims.get((e['id'], 0), 0); tb = trims.get((e['id'], 1), 0); e['ta'], e['tb'], e['len'] = ta, tb, L_; cl = e['cls']; hw = e['hw']; yf = deck if e['elev'] is not None else rural_y if e['rural'] else None; s0, s1 = ta + 4.6, L_ - tb - 4.6; urban = isinstance(e['a'], tuple) and isinstance(e['b'], tuple) and not e['rural']; rg_ = rng2 if e.get('new') else rng; old_ = cobbled(e)      # no paint on old setts
    if e['elev'] is not None: s0, s1 = 0, L_
    if s1 - s0 < 3: continue
    if cl in ('st', 'lane', 'rural') and not old_: stripe(e, -0.1, s0, s1, 0.1, YEL, None if cl == 'rural' else (3, 5) if cl == 'lane' else None, yf); stripe(e, 0.1, s0, s1, 0.1, YEL, (4, 6) if cl == 'rural' else (3, 5) if cl == 'lane' else None, yf)
    if cl == 'rural': [stripe(e, q * (hw - 0.55), s0, s1, 0.13, yf=yf) for q in (-1, 1)]
    if cl == 'trunk': [stripe(e, q * (hw - 0.9), s0, s1, 0.16, yf=yf) for q in (-1, 1)]
    if cl in ('ave', 'trunk'): [stripe(e, q, s0, s1, 0.11, YEL, None, yf) for q in (-0.13, 0.13)]
    if cl in ('ave', 'blvd', 'hwy', 'trunk'):
        for q in (-1, 1): stripe(e, q * (e['med'] + 0.35 + e['lw']), s0, s1, 0.13, WHITE_, (3, 6), yf)
    if cl in ('hwy',): [stripe(e, q * o_, s0, s1, 0.15, c, None, yf) for q in (-1, 1) for o_, c in ((e['med'] + 0.35, YEL), (hw - 1.1, WHITE_))]
    if cl == 'st' and urban and not old_:                    # parking bays
        s = s0 + 5
        while s < s1 - 11:
            for q in (-1, 1): p, v = along(e, s); r_ = np.array([-v[1], v[0]]); decal('paint', p + r_ * q * (hw - 1.15), r_, 2.1, 0.1, WHITE_, 0.75, rep=True)
            s += 6.4
    if e['elev'] is None and urban and not old_:
        for end, t in ((0, ta), (1, tb)):
            n = e['a'] if end == 0 else e['b']
            if len(deg[n]) < 3: continue
            s = t + 2.0; s = s if end == 0 else L_ - s; p, v = along(e, s); v = v if end == 0 else -v; r_ = np.array([-v[1], v[0]]); k = int((2 * hw - 0.8) / 1.0)      # v points away from the junction
            if cl != 'lane': [decal('paint', p + r_ * ((i + 0.5) * (2 * hw - 0.8) / k - hw + 0.4), v, 2.6, 0.48, WHITE_, 0.85, rep=True) for i in range(k)]
            c, v2 = along(e, (t + 4.2) if end == 0 else L_ - t - 4.2); w = hw - 0.3 - e['med']; decal('paint', c - r_ * (e['med'] + w / 2) * 1.0, r_, w, 0.42, WHITE_, 0.9, rep=True)          # stop bar, incoming side
            for ln in range(2 if cl in ('ave', 'blvd') else 1):      # and where the first cars wait, oil
                if rng3.random() < 0.72: c, v2 = along(e, (t + rng3.uniform(5.8, 7.6)) if end == 0 else L_ - t - rng3.uniform(5.8, 7.6)); decal('stain0', c - r_ * abs(lane_mid(e, 1.0 if not ln else 99.0)), v, rng3.uniform(2.4, 3.6), rng3.uniform(1.1, 1.6), a=0.85)
            if cl in ('ave', 'blvd') and L_ > 60:
                for ln in range(2): c, _ = along(e, (t + 11) if end == 0 else L_ - t - 11); decalV(('ar_l' if ln == 0 else 'ar_sr'), c - r_ * (e['med'] + 0.35 + e['lw'] * (ln + 0.5)), -v, 4.2, 1.7)
    if e['elev'] is None:                                    # wear and ironwork
        for _ in range(int(L_ / 15)):
            p, v = along(e, rg_.uniform(ta, max(L_ - tb, ta + 1))); r_ = np.array([-v[1], v[0]]); q = rg_.uniform(-hw * 0.75, hw * 0.75); k = rg_.random()
            if k < 0.16 and urban: decal('manhole', p + r_ * q, v, 0.8, 0.8); MANH.append([round(float(p[0] + r_[0] * q), 2), round(float(p[1] + r_[1] * q), 2)])
            elif k < 0.4 and not old_:                       # cracks, most of them already closed with tar
                j = int(rg_.integers(2)); f_ = (k - 0.16) / 0.24
                if f_ < 0.22: decalV('crack0', p + r_ * q, v, 4.4, 4.4, a=0.85, yf=yf)
                elif f_ < 0.40 and cl != 'ave': decal('crack1', p + r_ * lane_mid(e, q), v, 3.6, 2.6, a=0.8, yf=yf)
                elif f_ < 0.82: decalV('tar%d' % j, p + r_ * q, v, 4.6, 3.1, a=0.95, yf=yf)
            elif k < 0.72:                                   # oil where engines drip, a dried-up puddle in the gutter
                j = int(rg_.integers(2)); l_, w_ = rg_.uniform(1.5, 4), rg_.uniform(1.2, 2.4)
                if j: decal('stain0', p + r_ * lane_mid(e, q), v, l_ * 1.2, min(w_, 1.7), a=0.75, yf=yf)
                elif abs(q) > hw * 0.4: decal('stain1', p + r_ * np.sign(q) * (hw - w_ * 0.55 - 0.1), v, l_, w_, a=0.8, yf=yf)
            elif k < 0.86 and urban and not old_: decal('patch', p + r_ * q, v, rg_.uniform(1.8, 5), rg_.uniform(1.4, 2.6), a=0.9, yf=yf)
        if urban and cl != 'lane':
            for q in (-1, 1): p, v = along(e, min(ta + 7, L_ / 2)); r_ = np.array([-v[1], v[0]]); decal('drain', p + r_ * q * (hw - 0.4), v, 0.95, 0.7)
print('markings', round(time.time() - t0, 1), 's  signals', len(sig), flush=True)
for f_, w_ in (('city_base.py', True), ('city_lots.py', OLDT), ('city_street.py', OLDT), ('city_county.py', COUNTY), ('city_export.py', True)):
    q_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), f_)
    if f_ == 'city_export.py' and os.environ.get('KEEP'):      # the towns stand: write them from a copy of this process, so that a mistake in the writing part can be put right and tried again without building everything anew
        import sys, traceback
        while True:
            sys.stdout.flush(); pid = os.fork()
            if pid == 0:
                try: exec(compile(open(q_).read(), f_, 'exec')); sys.stdout.flush(); os._exit(0)
                except BaseException: traceback.print_exc(); print('EXPORT FAILED - waiting for a corrected', f_, flush=True); sys.stderr.flush(); os._exit(1)
            if os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]) == 0: break
            was = os.path.getmtime(q_); t_ = time.time()
            while os.path.getmtime(q_) == was and time.time() - t_ < 2400: time.sleep(1)
            if os.path.getmtime(q_) == was: raise SystemExit(1)
            print('once more', flush=True)
        break
    if f_ == 'city_export.py' and os.environ.get('HOOK'): exec(compile(open(os.environ['HOOK']).read(), 'hook', 'exec'))      # for looking at what the towns came out like without writing anything
    if w_ and os.path.exists(q_): exec(compile(open(q_).read(), f_, 'exec'))
