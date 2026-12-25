"""Street plan, districts, terrain and lots for Port Maren (all original)."""
import numpy as np, pickle, os, sys, math
import shapely, shapely.geometry as sg, shapely.ops as so
from shapely import affinity
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from common import *

rng = np.random.default_rng(7411)
NZ = Noise(5)

# ---------------------------------------------------------------- streets
gx = [-900, -770, -640, -520, -410, -300, -200, -100, 0, 100, 200, 300, 410, 530, 660, 800, 950, 1100]
gz = [-580, -470, -370, -280, -190, -100, -10, 80, 170, 260, 360, 470, 590, 700]
def warp(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    k = smooth(-760, -560, x)                       # the port stays square
    return (x + k * (18 * np.sin(z / 310 + 0.6) + 10 * np.sin(x / 270 + z / 420)),
            z + k * (22 * np.sin(x / 420 + 1.1) + 9 * np.sin(x / 190 - z / 330)))

#        half width, lanes per direction, median half, speed limit m/s, parking
CLASS = {'blvd': dict(hw=10.2, lanes=2, med=1.6, v=15.5, park=False, lw=3.6),
         'ave':  dict(hw=7.6,  lanes=2, med=0.0, v=14.0, park=False, lw=3.5),
         'st':   dict(hw=6.1,  lanes=1, med=0.0, v=11.0, park=True,  lw=3.6),
         'lane': dict(hw=4.0,  lanes=1, med=0.0, v=9.5,  park=False, lw=3.4),
         'rural':dict(hw=4.6,  lanes=1, med=0.0, v=17.0, park=False, lw=3.7),
         'hwy':  dict(hw=9.6,  lanes=2, med=0.7, v=23.0, park=False, lw=3.7),
         'ramp': dict(hw=3.6,  lanes=1, med=0.0, v=14.0, park=False, lw=3.8, oneway=True)}
def ave_class(x): return {-300: 'blvd', 0: 'blvd', -640: 'ave', 300: 'ave', 660: 'ave', 950: 'st'}.get(x, 'st' if x < 700 else 'lane')
def st_class(z, x):
    c = {-470: 'ave', -190: 'ave', 80: 'blvd', 360: 'ave', 700: 'blvd'}.get(z, 'st')
    if x > 660 and c == 'st': c = 'lane'
    return c

nodes = {}; edges = []         # node: id -> (x, z);  edge: dict
def nid(i, j): return (gx[i], gz[j])
def exists(x, z):
    if z == 700 and x < -520: return False
    if (x, z) == (200, -100): return False          # Lantern Park
    if x == -770 and 80 <= z <= 590: return False    # container yards
    if x == 1100 and z in (590, 700): return False
    if (x, z) in ((800, -280), (800, 260), (950, 80), (1100, 170), (1100, -370)): return False   # longer suburban blocks
    return True
removed = set()
def rm(a, b): removed.add(frozenset((a, b)))
for _x in (-770, 950): rm((_x, -580), (_x, -470))          # the expressway ramps land here
for i, x in enumerate(gx):
    for j, z in enumerate(gz):
        if exists(x, z): nodes[(x, z)] = tuple(float(v) for v in warp(x, z))
def add_edge(a, b, cls, pts, **kw):
    e = dict(id=len(edges), a=a, b=b, cls=cls, pts=np.asarray(pts, float), **CLASS[cls]); e.update(kw); e.setdefault('elev', None); e.setdefault('oneway', False); e.setdefault('rural', cls == 'rural'); edges.append(e); return e
def grid_edge(a, b, cls):
    n = max(3, int(np.hypot(a[0] - b[0], a[1] - b[1]) / 22)); t = np.linspace(0, 1, n + 1)
    X, Z = warp(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); add_edge(a, b, cls, np.stack([X, Z], -1))
for j, z in enumerate(gz):                          # east-west
    row = [x for x in gx if (x, z) in nodes]
    for a, b in zip(row, row[1:]):
        if z == -100 and a == 100 and b == 300: continue
        if a <= -900 and b >= -640 and z not in (80, 360, 590): continue
        if a <= -640 and b > -640 and z in (170, 470) : continue
        grid_edge((a, z), (b, z), st_class(z, 0.5 * (a + b)))
for i, x in enumerate(gx):                          # north-south
    col = [z for z in gz if (x, z) in nodes]
    for a, b in zip(col, col[1:]):
        if x == 200 and a == -190 and b == -10: continue
        if x == -770 and b > 80: continue
        if frozenset(((x, a), (x, b))) in removed: continue
        grid_edge((x, a), (x, b), ave_class(x))

def named(name, x, z): nodes[name] = (float(x), float(z)); return name
def rural(a, b, via, cls='rural', name=''):
    add_edge(a, b, cls, catmull([nodes[a]] + list(via) + [nodes[b]], 8.0), name=name)
named('R1', 330, -1235); named('R2', 95, -1150); named('LOOK', 372, -1322); named('FARM', -480, -905); named('HEAD', 1392, 905); named('QUARRY', 1210, -980); named('RQ', 985, -905)
rural((950, -580), 'RQ', [(985, -700), (1040, -800)], name='Ridge Road')
rural('RQ', 'R1', [(860, -985), (700, -1050), (590, -1150), (610, -1270), (500, -1330), (420, -1270)], name='Ridge Road')
rural('RQ', 'QUARRY', [(1090, -930)], name='Quarry Track')
rural('R1', 'LOOK', [(352, -1280)], name='Beacon Spur')
rural('R1', 'R2', [(215, -1190)], name='Ridge Road')
rural('R2', 'FARM', [(-60, -1215), (-220, -1170), (-330, -1050)], name='Ridge Road')
rural('FARM', (-900, -580), [(-640, -860), (-800, -800), (-900, -700)], name='Ridge Road')
rural((0, -580), 'R2', [(12, -700), (-52, -820), (20, -950), (110, -1050)], name='Orchard Road')
rural((1100, 360), 'HEAD', [(1230, 420), (1330, 560), (1300, 720)], name='Lighthouse Road')

# Elevated expressway: deck height above the street plan
def expressway():
    W0 = named('W0', -835, -524); E0 = named('E0', 1026, -524)
    pts = catmull([nodes['W0'], (-640, -527), (-420, -520), (-200, -512), (0, -508), (210, -518), (420, -536), (640, -533), (840, -522), nodes['E0']], 8.0)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; L = d[-1]
    lift = 8.6 * smooth(20, 165, d) * smooth(20, 165, L - d)
    add_edge('W0', 'E0', 'hwy', pts, elev=lift, name='Route 9')
    return pts, lift
XP, XL = expressway()
add_edge((-900, -580), 'W0', 'ave', resample(np.array([nodes[(-900, -580)], nodes['W0']]), 10), name='Route 9')
add_edge('E0', (1100, -580), 'ave', resample(np.array([nodes['E0'], nodes[(1100, -580)]]), 10), name='Route 9')

NAMES_AVE = {-900: 'Quayside Way', -770: 'Foundry Avenue', -640: 'Anchor Avenue', -520: 'Tallow Street', -410: 'Chandler Street', -300: 'Mariner Boulevard', -200: 'Gannet Street', -100: 'Exchange Street', 0: 'Meridian Boulevard', 100: 'Lantern Street', 200: 'Larkspur Street', 300: 'Cassia Avenue', 410: 'Orrery Street', 530: 'Juniper Street', 660: 'Fairlie Avenue', 800: 'Wren Lane', 950: 'Hollis Street', 1100: 'Ridgeback Lane'}
NAMES_ST = {-580: 'North Verge', -470: 'Viaduct Avenue', -370: 'Kiln Street', -280: 'Bellwether Street', -190: 'Assembly Avenue', -100: 'Copper Street', -10: 'Ledger Lane', 80: 'Harbour Boulevard', 170: 'Saffron Street', 260: 'Ropewalk', 360: 'Pilot Avenue', 470: 'Driftwood Street', 590: 'Cormorant Street', 700: 'Strand Boulevard'}
for e in edges:
    if 'name' not in e or not e['name']:
        a, b = e['a'], e['b']; e['name'] = NAMES_AVE[a[0]] if a[0] == b[0] else NAMES_ST[a[1]]

# ---------------------------------------------------------------- land and districts
coast = [(-1190, -1800), (-1150, -1400), (-1195, -1150), (-1130, -920), (-1085, -760), (-1105, -660), (-1060, -600), (-1060, 652), (-640, 652), (-628, 700), (-575, 795), (-440, 822), (-300, 838), (0, 862), (300, 852), (600, 824), (850, 802), (1050, 835), (1180, 905), (1290, 985), (1400, 1035), (1480, 985), (1520, 910), (1800, 890), (1800, -1800)]
land = sg.Polygon(coast)
grid_out = []
for z in (-580,): grid_out += [warp(x, z) for x in np.linspace(-900, 1100, 60)]
grid_out += [warp(1100, z) for z in np.linspace(-580, 470, 30)] + [warp(1100, 470), warp(950, 590), warp(950, 700)]
grid_out += [warp(x, 700) for x in np.linspace(950, -520, 50)] + [warp(-520, 640), (-640, 640), (-900, 590), (-900, -580)]
core = sg.Polygon([(float(a), float(b)) for a, b in grid_out]).buffer(0)
port = sg.box(-1060, -600, -560, 652)
zone = so.unary_union([core.buffer(42, join_style='mitre').intersection(sg.box(-2000, -2000, 2000, 690)), core.buffer(17, join_style='mitre'), port]).intersection(land)
zone = zone.difference(sg.box(-700, 652, -560, 1000)).buffer(0)
if zone.geom_type == 'MultiPolygon': zone = max(zone.geoms, key=lambda g: g.area)
zone = zone.simplify(0.2)

def district(x, z):
    if x < -640 and z > -120: return 'port'
    if x < -540 and z <= -120: return 'industrial'
    if z > 560: return 'beach'
    if x > 600: return 'suburb'
    if -345 < x < 345 and -335 < z < 215: return 'downtown'
    if x < -250 and z > 40: return 'oldquay'
    if z < -335: return 'northside'
    return 'midtown'

# ---------------------------------------------------------------- terrain
ax = -HALF + HSTEP * np.arange(HRES); GX, GZ = np.meshgrid(ax, ax)      # row = z, col = x
def raster(poly):
    im = Image.new('L', (HRES, HRES), 0); dr = ImageDraw.Draw(im)
    for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
        dr.polygon([((x + HALF) / HSTEP, (z + HALF) / HSTEP) for x, z in g.exterior.coords], fill=1)
        for h in g.interiors: dr.polygon([((x + HALF) / HSTEP, (z + HALF) / HSTEP) for x, z in h.coords], fill=0)
    return np.asarray(im).astype(bool)
def hcity(x, z):
    h = 3.6 + 12.5 * smooth(560, -640, z) + 7 * smooth(560, 1100, x)
    h = h + 15 * np.exp(-((x - 930) ** 2 + (z + 170) ** 2) / (2 * 190.0 ** 2)) + 7 * np.exp(-((x + 330) ** 2 + (z + 330) ** 2) / (2 * 150.0 ** 2))
    p = smooth(-560, -690, x); return h * (1 - p) + 3.2 * p + p * 5.5 * smooth(-60, -560, z)
land_m = raster(land); zone_m = raster(zone)
d_in = ndi.distance_transform_edt(land_m) * HSTEP; d_out = ndi.distance_transform_edt(~land_m) * HSTEP
d_city = ndi.distance_transform_edt(~zone_m) * HSTEP
base = hcity(GX, GZ)
hills = smooth(-650, -1400, GZ); east = smooth(1130, 1560, GX) * smooth(520, 100, GZ)
rid = NZ.ridge(GX / 700 + 3.1, GZ / 700 + 1.7, 4); roll = NZ.fbm(GX / 330, GZ / 330, 5)
amp = 185 * hills * (0.25 + 0.95 * rid ** 1.6) + 120 * east * (0.3 + 0.9 * rid ** 1.5) + 16 * smooth(20, 240, d_city) * (roll + 0.35)
rim = smooth(1330, 1536, np.maximum(np.abs(GX) * (GX > 0), -GZ)) * 95 * (0.6 + rid)
nat = base + smooth(0, 260, d_city) * (amp + rim * smooth(0, 200, d_in))
beach = np.where(d_in < 95, 0.0 + 3.3 * smooth(0, 95, d_in) ** 0.85, 99)
cliff = smooth(-640, -760, GZ) + smooth(1240, 1330, GX)                  # rocky coast rises faster
shore = beach + np.clip(cliff, 0, 1) * smooth(4, 70, d_in) * 40
H = np.minimum(nat, np.where(d_in < 95, shore, 1e9))
H = np.where(land_m, H, -np.minimum(0.045 * d_out + 0.0006 * d_out ** 2, 16))
H = ndi.gaussian_filter(H, 1.0)
H = np.where(ndi.binary_dilation(zone_m, iterations=2), base, H)
# keep a soft shoulder between streets and countryside
k = np.exp(-d_city / 14.0) * (d_city > 6) * (d_in > 30) * (GZ < 640); H = H * (1 - k) + base * k

def sample(F, x, z):
    u = np.clip((np.asarray(x, float) + HALF) / HSTEP, 0, HRES - 1.001); v = np.clip((np.asarray(z, float) + HALF) / HSTEP, 0, HRES - 1.001)
    i = u.astype(int); j = v.astype(int); fu = u - i; fv = v - j
    return (F[j, i] * (1 - fu) + F[j, i + 1] * fu) * (1 - fv) + (F[j + 1, i] * (1 - fu) + F[j + 1, i + 1] * fu) * fv
samp_p, samp_h, samp_w = [], [], []
# Country roads are graded as one network: the natural height wherever possible, but nowhere steeper than SLOPE, at every junction the same height
# for all roads that meet there, and exactly the height of the streets as soon as they reach the town.
SLOPE = 0.12
def grade_roads(E, slope=SLOPE):
    G = []; acc = {}
    for e in E:
        P = e['pts']; h = np.maximum(sample(H, P[:, 0], P[:, 1]), 2.2); d = np.linalg.norm(np.diff(P, axis=0), axis=1)
        for _ in range(3): h2 = ndi.gaussian_filter1d(h, 5, mode='nearest'); h2[0], h2[-1] = h[0], h[-1]; h = h2
        fx = np.array([zone.buffer(5).contains(sg.Point(q)) for q in P]) | np.array([isinstance(e['a'], tuple)] + [False] * (len(P) - 2) + [isinstance(e['b'], tuple)]); h = np.where(fx, hcity(P[:, 0], P[:, 1]), h); G.append((e, h, d * slope, fx))
        for nd, q in ((e['a'], 0), (e['b'], -1)): acc.setdefault(nd, []).append(h[q])
    node = {n: float(np.mean(v)) for n, v in acc.items()}
    def sweep(X, N, sg_):                                 # sg_ = 1: lowest cone over the data, -1: highest cone under it
        f = np.minimum if sg_ > 0 else np.maximum; X = [x.copy() for x in X]; N = dict(N)
        for _ in range(40):
            ch = 0.0
            for (e, _, l, _), x in zip(G, X):
                x[0] = f(x[0], N[e['a']]); x[-1] = f(x[-1], N[e['b']])
                for q in range(1, len(x)): x[q] = f(x[q], x[q - 1] + sg_ * l[q - 1])
                for q in range(len(x) - 2, -1, -1): x[q] = f(x[q], x[q + 1] + sg_ * l[q])
                for nd, v in ((e['a'], x[0]), (e['b'], x[-1])): ch = max(ch, abs(N[nd] - f(N[nd], v))); N[nd] = float(f(N[nd], v))
            if ch < 1e-6: break
        return X, N
    big = 1e6; tn = {n for n in node if isinstance(n, tuple)}
    up, nu = sweep([np.where(fx, h, big) for _, h, _, fx in G], {n: v if n in tn else big for n, v in node.items()}, 1); lo, nl = sweep([np.where(fx, h, -big) for _, h, _, fx in G], {n: v if n in tn else -big for n, v in node.items()}, -1)
    D = [np.clip(h, l, u) for (_, h, _, _), l, u in zip(G, lo, up)]; ND = {n: float(np.clip(v, nl[n], nu[n])) for n, v in node.items()}
    A, NA = sweep(D, ND, 1); B, NB = sweep(D, ND, -1); X = [(a + b_) / 2 for a, b_ in zip(A, B)]; N = {n: (NA[n] + NB[n]) / 2 for n in ND}
    for _ in range(70):
        nb = {}
        for (e, _, _, fx), x in zip(G, X):
            x[0], x[-1] = N[e['a']], N[e['b']]; nb.setdefault(e['a'], []).append(x[1]); nb.setdefault(e['b'], []).append(x[-2]); y = x.copy(); y[1:-1] = 0.5 * x[1:-1] + 0.25 * (x[:-2] + x[2:]); x[:] = np.where(fx, x, y)
        N = {n: v if n in tn else 0.5 * v + 0.5 * float(np.mean(nb[n])) for n, v in N.items()}
    A, NA = sweep(X, N, 1); B, NB = sweep(X, N, -1); X = [(a + b_) / 2 for a, b_ in zip(A, B)]; N = {n: (NA[n] + NB[n]) / 2 for n in N}
    for (e, h, l, _), x in zip(G, X): x[0], x[-1] = N[e['a']], N[e['b']]; e['grade'] = x; print('  %-16s climbs %5.1f to %5.1f m, steepest %4.1f %%, off the natural ground by up to %.0f m' % (e['name'], x[0], x[-1], 100 * slope * np.abs(np.diff(x) / l).max(), np.abs(x - h).max()))
grade_roads([e for e in edges if e['cls'] == 'rural'])
for e in edges:
    if 'grade' in e:
        Q = resample(np.column_stack([e['pts'], e['grade']]), 1.5); samp_p.append(Q[:, :2]); samp_h.append(Q[:, 2])
SP = np.vstack(samp_p); SH = np.hstack(samp_h); tree = cKDTree(SP)
dist, idx = tree.query(np.stack([GX.ravel(), GZ.ravel()], -1), k=6, distance_upper_bound=175)
ok = np.isfinite(dist); w = np.where(ok, 1 / np.maximum(dist, 0.5) ** 2, 0); hh = np.where(ok, SH[np.minimum(idx, len(SH) - 1)], 0)
near = np.where(w.sum(1) > 0, (w * hh).sum(1) / np.maximum(w.sum(1), 1e-9), 0).reshape(H.shape); dd = np.where(np.isfinite(dist[:, 0]), dist[:, 0], 1e3).reshape(H.shape)
# the deeper the cut, the wider its sides
b = 1 - smooth(8.5, 34 + 2.1 * np.minimum(np.abs(near - H), 60), dd); b = np.where(zone_m, 0, b); H = H * (1 - b) + near * b
# flat pads for landmarks out of town
def pad(x, z, r, h=None, soft=26):
    global H
    d = np.hypot(GX - x, GZ - z); t = (1 - smooth(r, r + soft, d)) * smooth(9, 24, dd); hv = float(sample(H, x, z)) if h is None else h; H = H * (1 - t) + hv * t; return hv
PADS = {}
PADS['lookout'] = (392, -1345, pad(392, -1345, 20, float(sample(H, *nodes['LOOK']))))
PADS['farm'] = (-520, -950, pad(-520, -950, 34, float(sample(H, *nodes['FARM'])), 48))
PADS['quarry'] = (1265, -1010, pad(1265, -1010, 46, float(sample(H, *nodes['QUARRY']))))
PADS['light'] = (1412, 938, pad(1412, 938, 20, float(sample(H, *nodes['HEAD']))))
def height(x, z): return sample(H, x, z)

# ---------------------------------------------------------------- polygons
ground_edges = [e for e in edges if e['elev'] is None]
def road_shape(es, r):
    g = [sg.LineString(e['pts']).buffer(e['hw'], cap_style='flat', join_style='round') for e in es]
    deg = {}
    for e in es:
        for nd in (e['a'], e['b']): deg.setdefault(nd, []).append(e['hw'])
    g += [sg.Point(nodes[n]).buffer(max(h) * (1.0 if len(h) > 1 else 0.98)) for n, h in deg.items()]
    u = so.unary_union(g); return u.buffer(r, quad_segs=6).buffer(-r, quad_segs=6) if r else u
city_edges = [e for e in ground_edges if not e['rural']]
road_round = road_shape(city_edges, 5.0); road_sharp = road_shape(city_edges, 0)
rural_poly = road_shape([e for e in ground_edges if e['rural']], 7.0).difference(zone)
stub = road_shape([e for e in ground_edges if e['rural']], 0).intersection(zone)      # country road mouths inside town
road_round = so.unary_union([road_round, stub.buffer(0.01)]).buffer(3, quad_segs=5).buffer(-3, quad_segs=5).intersection(zone)
road_sharp = so.unary_union([road_sharp, stub])
xw = sg.LineString(XP).buffer(CLASS['hwy']['hw'] + 1.0, cap_style='flat')
blocks = []
for g in zone.difference(road_round).geoms:
    if g.area < 60: continue
    c = g.representative_point(); d = district(c.x, c.y); sharp = zone.difference(road_sharp)
    blocks.append(dict(id=len(blocks), poly=g.simplify(0.05), dist=d, c=(c.x, c.y)))
deg = {}
for e in edges:
    for nd in (e['a'], e['b']): deg.setdefault(nd, []).append(e['id'])
if __name__ == '__main__':
    print('nodes', len(nodes), 'edges', len(edges), 'blocks', len(blocks), 'zone km2', round(zone.area / 1e6, 2), 'land km2', round(land.intersection(sg.box(-HALF, -HALF, HALF, HALF)).area / 1e6, 2))
    print('road km', round(sum(sg.LineString(e['pts']).length for e in edges) / 1000, 1), 'height', H.min().round(1), H.max().round(1))
    from collections import Counter; print(Counter(b['dist'] for b in blocks))
    pickle.dump(dict(nodes=nodes, edges=edges, blocks=blocks, zone=zone, land=land, H=H, road=road_round, road_sharp=road_sharp, rural=rural_poly, xw=xw, deg=deg, PADS=PADS), open(os.path.join(BUILD, 'layout.pkl'), 'wb'))
    S = 1024; im = Image.new('RGB', (S, S)); f = lambda x, z: ((x + HALF) / (2 * HALF) * S, (z + HALF) / (2 * HALF) * S)
    gy, gx_ = np.gradient(H, HSTEP); sh = np.clip(0.65 + 0.9 * (-gx_ - gy), 0.2, 1.3); hn = np.clip(H / 200, 0, 1)
    rgb = np.stack([90 + 110 * hn, 125 + 40 * hn, 70 + 80 * hn], -1) * sh[..., None]; rgb[H < 0] = (40, 80, 120)
    im = Image.fromarray(np.clip(rgb[:1024, :1024], 0, 255).astype('uint8')); dr = ImageDraw.Draw(im)
    col = dict(port=(120, 110, 100), industrial=(140, 120, 90), beach=(230, 200, 140), suburb=(130, 170, 110), downtown=(110, 130, 180), oldquay=(180, 110, 90), northside=(150, 130, 160), midtown=(170, 160, 140))
    for bl in blocks: dr.polygon([f(*p) for p in bl['poly'].exterior.coords], fill=col[bl['dist']], outline=(60, 60, 60))
    for g in getattr(rural_poly, 'geoms', [rural_poly]): dr.polygon([f(*p) for p in g.exterior.coords], fill=(60, 60, 60))
    for g in getattr(xw, 'geoms', [xw]): dr.polygon([f(*p) for p in g.exterior.coords], fill=(230, 90, 60))
    im.save(os.path.join(BUILD, 'plan.png'))
