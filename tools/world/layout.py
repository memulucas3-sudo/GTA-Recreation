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
         'ramp': dict(hw=3.6,  lanes=1, med=0.0, v=14.0, park=False, lw=3.8, oneway=True),
         'trunk':dict(hw=8.7,  lanes=2, med=0.2, v=25.0, park=False, lw=3.6)}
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

# ---------------------------------------------------------------- the county: country roads, a market town, a fishing village and a highway strip
# Everything that belonged to the town comes first and keeps its numbers; whatever follows is marked 'new'.
OLD_E = [e['id'] for e in edges]
def split(name, x, z, key):
    """Break a road where another one is to join it; the road itself stays exactly as it was."""
    e = min((e for e in edges if e['name'] == name), key=lambda e: np.hypot(*(e['pts'] - (x, z)).T).min()); P = e['pts']; k = int(np.clip(np.argmin(np.hypot(*(P - (x, z)).T)), 3, len(P) - 4)); nodes[key] = tuple(float(v) for v in P[k]); b = e['b']; e['pts'], e['b'] = P[:k + 1], key
    OLD_E.append(add_edge(key, b, e['cls'], P[k:], name=e['name'], rural=e['rural'])['id'])
split('Ridge Road', -850, -765, 'W1'); split('Lighthouse Road', 1330, 560, 'L1'); split('Quarry Track', 1090, -930, 'Q1')
TOWNS = {}                                                        # key -> name, middle, half size of the built-up box, ground plane, streets
# named, so that laylite can put them back
def bend_cinder(x, z): return (np.asarray(x, float) + 26 * np.sin((np.asarray(z, float) + 2050) / 235.0) * np.exp(-((np.asarray(x, float) - 3290) / 420.0) ** 2), np.asarray(z, float) * 1.0)
def bend_merrin(x, z): return (np.asarray(x, float) + 7 * np.sin((np.asarray(z, float) - 435) / 60.0), np.asarray(z, float) + 9 * np.cos((np.asarray(x, float) - 2895) / 95.0) - 5)
def bend_strip(x, z): return (np.asarray(x, float) * 1.0, np.asarray(z, float) * 1.0)
def town(key, name, xs, zs, bend, plane, cls, skip=(), rim=(36, 36, 36, 36)):
    """A small street grid with its own bends; rim = how far the built-up ground reaches beyond the outer streets (north, east, south, west)."""
    T = dict(name=name, x=(xs[0], xs[-1]), z=(zs[0], zs[-1]), plane=plane, bend=bend, rim=rim); TOWNS[key] = T; ids = {}
    for x in xs:
        for z in zs:
            if (x, z) not in skip: nodes[(x, z)] = tuple(float(v) for v in bend(x, z)); ids[(x, z)] = 1
    def street(a, b):
        c = cls(a, b)
        if c: n = max(3, int(math.dist(a, b) / 14)); t = np.linspace(0, 1, n + 1); X, Z = bend(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); add_edge(a, b, c[0], np.stack([X, Z], -1), name=c[1], new=True)
    for z in zs: r_ = [x for x in xs if (x, z) in ids]; [street((a, z), (b, z)) for a, b in zip(r_, r_[1:])]
    for x in xs: r_ = [z for z in zs if (x, z) in ids]; [street((x, a), (x, b)) for a, b in zip(r_, r_[1:])]
    q = lambda x, z: tuple(float(v) for v in bend(x, z)); ex = np.linspace(xs[0], xs[-1], 25); ez = np.linspace(zs[0], zs[-1], 17); ring_ = [q(x, zs[0]) for x in ex] + [q(xs[-1], z) for z in ez[1:]] + [q(x, zs[-1]) for x in ex[::-1][1:]] + [q(xs[0], z) for z in ez[::-1][1:-1]]
    core_ = sg.Polygon(ring_).buffer(0) if len(zs) > 1 else sg.LineString(ring_[:25]).buffer(1); x0, z0, x1, z1 = core_.bounds; T['core'] = core_; T['zone'] = core_.buffer(max(rim), join_style='mitre').intersection(sg.box(x0 - rim[3], z0 - rim[0], x1 + rim[1], z1 + rim[2])).simplify(0.15); T['c'] = ((x0 + x1) / 2, (z0 + z1) / 2); T['h'] = ((x1 - x0) / 2 + rim[1], (z1 - z0) / 2 + rim[0])
ALD = (480.0, -2960.0)                                            # Aldermoor: an old walled city, streets in rings and spokes round the minster on its hill
def polar(r, a): a = np.radians(a); return ALD[0] + np.asarray(r) * np.sin(a), ALD[1] - np.asarray(r) * np.cos(a)      # a = degrees, 0 = north, clockwise
def ring1(a): t = np.radians(a); return 1 / np.sqrt((np.sin(t) / 98) ** 2 + (np.cos(t) / 74) ** 2)
def ring2(a): t = np.radians(a); return 186 + 13 * np.sin(2 * t + 1.0) + 7 * np.sin(5 * t + 0.4)
def ring3(a): t = np.radians(a); return 318 + 19 * np.sin(3 * t + 0.5) + 9 * np.sin(5 * t + 2.0)
def aldermoor():
    T = dict(name='Aldermoor', plane=lambda x, z: 30 + 15.5 * np.exp(-(((x - ALD[0]) / 172) ** 2 + ((z - ALD[1]) / 150) ** 2)) - 0.010 * (z - ALD[1]) - 0.004 * (x - ALD[0]), rim=(40,) * 4); TOWNS['alder'] = T
    SPOKE = {0: ('North Gate Street', 1, 'st'), 47: ('Weaver Lane', 0, 'lane'), 91: ('East Gate Street', 1, 'st'), 134: ('Cornmarket', 1, 'lane'), 180: ('Minster Street', 1, 'st'), 227: ('Tanner Lane', 0, 'lane'), 268: ('West Gate Street', 1, 'st'), 316: ('Scholars Walk', 1, 'lane')}
    MID = {23: 'Orchard Row', 70: 'Candle Lane', 157: 'Smithy Lane', 204: 'Well Lane', 292: 'Vicars Row', 338: 'Bell Lane'}
    def node(r, a): x, z = polar(r, a); k = (int(round(float(x))), int(round(float(z)))); nodes[k] = (float(x), float(z)); return k
    I1 = {a: node(ring1(a), a) for a, q in SPOKE.items() if q[1]}; I2 = {a: node(ring2(a), a) for a in sorted({*SPOKE, *MID})}; I3 = {a: node(ring3(a), a) for a in sorted({*SPOKE, *MID})}
    def ring(I, R, cls, name):
        A = sorted(I)
        for a, b in zip(A, A[1:] + [A[0] + 360]): t = np.linspace(a, b, max(4, int(float(R(a)) * np.radians(b - a) / 7))); add_edge(I[a], I[b % 360], cls, np.stack(polar(R(t), t), -1), name=name, new=True)
    ring(I1, ring1, 'lane', 'Minster Close'); ring(I2, ring2, 'lane', 'Shambles Ring'); ring(I3, ring3, 'st', 'Wall Road')
    def spoke(a, p, q, r0, r1, cls, name, bow): t = np.linspace(0, 1, max(4, int((r1 - r0) / 8))); r = r0 + (r1 - r0) * t; add_edge(p, q, cls, np.stack(polar(r, a + np.degrees(bow * np.sin(math.pi * t) / r)), -1), name=name, new=True)
    for k, (a, (nm, inn, c)) in enumerate(SPOKE.items()):
        if inn: spoke(a, I1[a], I2[a], ring1(a), ring2(a), c, nm, 5.0 * (-1) ** k)
        spoke(a, I2[a], I3[a], ring2(a), ring3(a), c, nm, 6.5 * (-1) ** (k + 1))
    for k, (a, nm) in enumerate(MID.items()): spoke(a, I2[a], I3[a], ring2(a), ring3(a), 'lane', nm, 7.0 * (-1) ** k)
    an = np.arange(0, 360, 3.0); T['core'] = sg.Polygon(np.stack(polar(ring3(an), an), -1)).buffer(0); T['zone'] = T['core'].buffer(44).simplify(0.2); x0, z0, x1, z1 = T['zone'].bounds; T['c'] = ((x0 + x1) / 2, (z0 + z1) / 2); T['h'] = ((x1 - x0) / 2, (z1 - z0) / 2); T['round'] = 1; T['cuts'] = sorted({*SPOKE, *MID}); T['gate'] = {k: I3[a] for k, a in (('N', 0), ('E', 91), ('S', 180), ('W', 268))}
aldermoor(); GATE = TOWNS['alder']['gate']
CWX = {2860: 'Derrick Street', 3000: 'Wellhead Street', 3145: 'Sidewinder Avenue', 3290: 'Ember Boulevard', 3435: 'Comet Avenue', 3575: 'Agave Street', 3715: 'Yucca Street'}; CWZ = {-2390: 'Mesa Street', -2280: 'Saltpan Street', -2165: 'Lucky Street', -2050: 'Cinder Avenue', -1935: 'Copperhead Street', -1825: 'Dry Creek Street', -1730: 'Basin Street'}
def cinder_cls(a, b):                                       # Cinder Wells: wide, dead straight streets, big lots, one long boulevard full of light
    if frozenset((a, b)) in {frozenset(q) for q in (((2860, -2390), (2860, -2280)), ((3575, -1935), (3575, -1825)), ((3000, -1825), (3000, -1730)), ((3435, -2280), (3575, -2280)), ((3575, -2390), (3575, -2280)))}: return None
    if a[0] == b[0]: return {3290: 'blvd', 3000: 'ave'}.get(a[0], 'st'), CWX[a[0]]
    return {-2050: 'ave'}.get(a[1], 'st'), CWZ[a[1]]
town('cinder', 'Cinder Wells', list(CWX), list(CWZ), bend_cinder, lambda x, z: 44 + 0.006 * (x - 3290) - 0.007 * (z + 2050), cinder_cls, rim=(46, 46, 46, 46))
MCN = {330: 'High Row', 400: 'Net Loft Lane', 470: 'Chapel Hill', 540: 'Quay Street'}; MCA = {2760: 'Cliff Road', 2850: 'Cooper Steps', 2940: 'Cove Road', 3030: 'Headland Road'}
town('merrin', 'Merrin Cove', [2760, 2850, 2940, 3030], [330, 400, 470, 540], bend_merrin,
     lambda x, z: 3.2 + 14 * smooth(552, 280, z) + 0.004 * (x - 2895), lambda a, b: None if frozenset((a, b)) in {frozenset(q) for q in (((2850, 330), (2850, 400)), ((2940, 400), (2940, 470)))} else (('st' if a[1] == b[1] == 540 else 'lane'), MCN[a[1]] if a[1] == b[1] else MCA[a[0]]), rim=(34, 34, 15, 34))
town('strip', 'Nine Mile', [2050, 2300, 2550], [-400], bend_strip, lambda x, z: 31 + 0.004 * (x - 2300), lambda a, b: ('ave', 'Route 9')); TOWNS['strip'].update(core=sg.LineString([(2050, -400), (2550, -400)]).buffer(1), zone=sg.box(2056, -480, 2544, -322), c=(2300, -401), h=(250, 80))
for k_, x_, z_ in (('J1', 2790, -445), ('J2', 3850, -700), ('J3', 3820, -2620), ('J4', 2350, -2690), ('J5', 3900, -1480), ('J6', 3300, -2662), ('J7', 3310, -1540), ('J8', 3921, -2030), ('J9', 2640, -1990), ('J0', 1330, -2602), ('HX', 478, -2555), ('MR', 2600, -1500), ('HV', -110, -2538), ('W2', -975, -2050), ('N1', 1050, -4120), ('N2', 2440, -3900)): named(k_, x_, z_)
def road9(a, b, via, name='Route 9'): add_edge(a, b, 'trunk', catmull([nodes[a]] + list(via) + [nodes[b]], 8.0), name=name, rural=True, new=True, slope=0.075)
def country(a, b, via, name, cls='rural', **k): add_edge(a, b, cls, catmull([nodes[a]] + list(via) + [nodes[b]], 8.0), name=name, rural=True, new=True, **k)
road9((1100, -580), (2050, -400), [(1260, -572), (1430, -525), (1600, -465), (1780, -420), (1930, -402)])
road9((2550, -400), 'J1', [(2670, -408)]); road9('J1', 'J2', [(3000, -535), (3230, -560), (3480, -500), (3700, -540)]); road9('J2', 'J5', [(3945, -900), (3975, -1150), (3930, -1330)]); road9('J5', 'J8', [(3872, -1720)]); road9('J8', 'J3', [(3962, -2300), (3915, -2490)])
road9('J3', 'J6', [(3640, -2712)]); road9('J6', 'J4', [(3040, -2590), (2720, -2602)]); road9('J4', 'J0', [(2050, -2745), (1700, -2700)]); road9('J0', 'HX', [(950, -2562), (700, -2556)])
country('HX', GATE['S'], [(481, -2590)], 'Minster Street'); country(GATE['E'], 'J0', [(880, -2938), (1010, -2890), (1140, -2780), (1240, -2680)], 'Abbey Road'); country(GATE['W'], 'HV', [(60, -2925), (-60, -2850), (-130, -2700)], 'West Gate Road'); country('HX', 'HV', [(250, -2570)], 'West Cliff Road'); country('HV', 'W2', [(-360, -2555), (-650, -2480), (-860, -2300)], 'West Cliff Road'); country('W2', 'W1', [(-1010, -1860), (-965, -1660), (-905, -1470), (-960, -1260), (-945, -1040), (-880, -870)], 'West Cliff Road')
country('R1', 'HX', [(292, -1325), (325, -1450), (425, -1570), (385, -1710), (270, -1830), (320, -1985), (455, -2110), (450, -2260), (380, -2400), (425, -2510)], 'Beacon Pass')
country('L1', (2760, 470), [(1450, 520), (1610, 565), (1800, 610), (2010, 665), (2250, 640), (2470, 545), (2630, 480)], 'Cliff Road'); country((2940, 330), 'J1', [(2925, 210), (2830, 60), (2865, -120), (2790, -300)], 'Cove Road')
country((3030, 470), 'J2', [(3190, 440), (3440, 505), (3690, 430), (3850, 210), (3790, -40), (3865, -290), (3895, -500)], 'Headland Road')
country('Q1', 'MR', [(1125, -1060), (1235, -1185), (1400, -1250), (1570, -1330), (1760, -1420), (2010, -1400), (2300, -1485)], 'Moor Road'); country('MR', 'J7', [(2900, -1450)], 'Moor Road'); country('J7', 'J5', [(3600, -1475)], 'Moor Road'); road9((3290, -1730), 'J7', [(3300, -1640)], 'Ember Boulevard'); road9('J6', (3290, -2390), [(3278, -2560), (3266, -2470)], 'Ember Boulevard'); road9((3715, -2050), 'J8', [(3810, -2046)], 'Cinder Avenue'); country((2860, -2050), 'J9', [(2760, -2040)], 'Salt Flat Road')
country('MR', 'J9', [(2545, -1700), (2628, -1860)], 'Sawmill Road'); country('J9', 'J4', [(2520, -2200), (2420, -2450)], 'Sawmill Road'); country('J3', 'J4', [(3895, -2840), (3800, -3080), (3590, -3240), (3330, -3190), (3060, -3330), (2790, -3230), (2640, -2990), (2480, -2810)], 'Fell Road')
country(GATE['N'], 'N1', [(462, -3420), (505, -3700), (720, -3960)], 'North Road'); country('N1', 'N2', [(1450, -4060), (1850, -4130), (2210, -4060)], 'North Road'); country('N2', 'J4', [(2500, -3630), (2360, -3330), (2210, -3050), (2230, -2850)], 'North Road')

# ---------------------------------------------------------------- land and districts
NEWC = catmull([(-1150, -1400), (-1190, -1700), (-1120, -2000), (-1230, -2350), (-1190, -2700), (-1060, -2960), (-700, -3040), (-350, -3120), (-600, -3230), (-1050, -3300), (-1200, -3500), (-1150, -3800), (-950, -4100), (-600, -4280), (-100, -4330), (500, -4380), (1100, -4340), (1700, -4400), (2300, -4330), (2900, -4380), (3500, -4250), (3950, -4000), (4200, -3600), (4280, -3100), (4200, -2600), (4330, -2100), (4250, -1600), (4350, -1100), (4200, -600), (4100, -150), (4180, 300), (3950, 700), (3600, 900), (3200, 840), (3060, 660), (2895, 605), (2740, 660), (2620, 830), (2400, 980), (2050, 1060), (1800, 960), (1640, 900), (1520, 910)], 22.0)
_d = np.gradient(NEWC, axis=0); _d /= np.hypot(*_d.T)[:, None]; _t = np.minimum(np.arange(len(NEWC)), np.arange(len(NEWC))[::-1]); _k = smooth(2, 14, _t) * (0.25 + 0.75 * smooth(180, 420, np.hypot(NEWC[:, 0] - 2895, NEWC[:, 1] - 605)))       # frayed by the sea, but not in the harbour
NEWC = NEWC + np.stack([-_d[:, 1], _d[:, 0]], -1) * (_k * (62 * NZ.fbm(NEWC[:, 0] / 210 + 3, NEWC[:, 1] / 210 - 8, 4) + 14 * NZ(NEWC[:, 0] / 37, NEWC[:, 1] / 37)))[:, None]
coast = [(-1150, -1400), (-1195, -1150), (-1130, -920), (-1085, -760), (-1105, -660), (-1060, -600), (-1060, 652), (-640, 652), (-628, 700), (-575, 795), (-440, 822), (-300, 838), (0, 862), (300, 852), (600, 824), (850, 802), (1050, 835), (1180, 905), (1290, 985), (1400, 1035), (1480, 985)] + [tuple(p) for p in NEWC[::-1][:-1]]
land = sg.Polygon(coast).buffer(0); land = max(getattr(land, 'geoms', [land]), key=lambda g: g.area)
grid_out = []
for z in (-580,): grid_out += [warp(x, z) for x in np.linspace(-900, 1100, 60)]
grid_out += [warp(1100, z) for z in np.linspace(-580, 470, 30)] + [warp(1100, 470), warp(950, 590), warp(950, 700)]
grid_out += [warp(x, 700) for x in np.linspace(950, -520, 50)] + [warp(-520, 640), (-640, 640), (-900, 590), (-900, -580)]
core = sg.Polygon([(float(a), float(b)) for a, b in grid_out]).buffer(0)
port = sg.box(-1060, -600, -560, 652)
zone = so.unary_union([core.buffer(42, join_style='mitre').intersection(sg.box(-2000, -2000, 2000, 690)), core.buffer(17, join_style='mitre'), port]).intersection(land)
zone = zone.difference(sg.box(-700, 652, -560, 1000)).buffer(0)
if zone.geom_type == 'MultiPolygon': zone = max(zone.geoms, key=lambda g: g.area)
CITY = zone.simplify(0.2); zone = so.unary_union([CITY] + [t['zone'].intersection(land.buffer(-1.0)) for t in TOWNS.values()])      # the town proper, and all built-up ground

def town_at(x, z, m=8.0):
    for k, t in TOWNS.items():
        if abs(x - t['c'][0]) < t['h'][0] + m and abs(z - t['c'][1]) < t['h'][1] + m: return k
def district(x, z):
    t = town_at(x, z)
    if t == 'alder': r_, a_ = math.hypot(x - ALD[0], z - ALD[1]), math.degrees(math.atan2(x - ALD[0], ALD[1] - z)) % 360; return 'close' if r_ < ring1(a_) else 'oldcity' if r_ < ring3(a_) else 'villas'
    if t == 'cinder': return 'casino' if abs(x - 3290 - float(TOWNS[t]['bend'](3290, z)[0]) + 3290) < 120 else 'wells' if x < 3150 and z > -2290 else 'ranch'
    if t == 'merrin': return 'mainst' if z > 498 else 'village'
    if t: return t
    if x < -640 and z > -120: return 'port'
    if x < -540 and z <= -120: return 'industrial'
    if z > 560: return 'beach'
    if x > 600: return 'suburb'
    if -345 < x < 345 and -335 < z < 215: return 'downtown'
    if x < -250 and z > 40: return 'oldquay'
    if z < -335: return 'northside'
    return 'midtown'

# ---------------------------------------------------------------- terrain
ax = X0 + HSTEP * np.arange(HRES); az = Z0 + HSTEP * np.arange(HRES); GX, GZ = np.meshgrid(ax, az)      # row = z, col = x
OLD_SQ = (GX < HALF) & (GZ > -HALF)
def raster(poly):
    im = Image.new('L', (HRES, HRES), 0); dr = ImageDraw.Draw(im)
    for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
        dr.polygon([((x - X0) / HSTEP, (z - Z0) / HSTEP) for x, z in g.exterior.coords], fill=1)
        for h in g.interiors: dr.polygon([((x - X0) / HSTEP, (z - Z0) / HSTEP) for x, z in h.coords], fill=0)
    return np.asarray(im).astype(bool)
def hcity(x, z):
    h = 3.6 + 12.5 * smooth(560, -640, z) + 7 * smooth(560, 1100, x)
    h = h + 15 * np.exp(-((x - 930) ** 2 + (z + 170) ** 2) / (2 * 190.0 ** 2)) + 7 * np.exp(-((x + 330) ** 2 + (z + 330) ** 2) / (2 * 150.0 ** 2))
    p = smooth(-560, -690, x); h = h * (1 - p) + 3.2 * p + p * 5.5 * smooth(-60, -560, z)
    for t in TOWNS.values(): w = 1 - smooth(20, 420, np.hypot(np.maximum(np.abs(x - t['c'][0]) - t['h'][0], 0), np.maximum(np.abs(z - t['c'][1]) - t['h'][1], 0))); h = h * (1 - w) + t['plane'](x, z) * w
    return h
land_m = raster(land); zone_m = raster(zone)
d_in = ndi.distance_transform_edt(land_m) * HSTEP; d_out = ndi.distance_transform_edt(~land_m) * HSTEP
d_city = ndi.distance_transform_edt(~zone_m) * HSTEP
base = hcity(GX, GZ)
def lump(x, z, a, b=None, ang=0.0): u, v = GX - x, GZ - z; c, s = math.cos(ang), math.sin(ang); return np.exp(-(((u * c + v * s) / a) ** 2 + ((-u * s + v * c) / (b or a)) ** 2))      # soft oval mask
# uplift and relief region by region, carved by weather: the ridge behind the town, the moor to the east, the farming vale in the north, mountains in the far corner
sway = NZ.fbm(GX / 640 + 8.3, GZ / 640 - 2.9, 3); W1, W2, W3 = worn(NZ, GX / 1050 + 4.3, GZ / 1050 - 9.1, 8, 0.8), worn(NZ, GX / 430 - 2.7, GZ / 430 + 6.4, 7, 0.6), 1 - np.abs(worn(NZ, GX / 780 + 1.9, GZ / 780 + 3.3, 7, 0.55)) * 1.5
ridge = smooth(-640, -1290, GZ) * (1 - smooth(-1560, -2330, GZ + 260 * sway)) * (1 - 0.6 * smooth(1250, 2150, GX + 200 * sway)); moor = smooth(1130, 1500, GX) * smooth(520, 60, GZ) * (1 - 0.6 * smooth(1600, 2300, GX + 250 * sway)); vale = smooth(-1900, -2380, GZ) * (1 - smooth(2300, 3000, GX)); mtn = lump(3300, -3450, 800, 520, 0.12); nw = lump(-420, -3900, 640, 270); mid = lump(1480, -3560, 560, 280, -0.2); hump = 0.0 * GX; head = lump(3650, 480, 420, 260); gap = np.clip(lump(1700, -480, 700, 170) + 0.9 * lump(1400, -1270, 360, 110, 0.12) + 0.95 * lump(2250, -2680, 640, 230) + 0.8 * lump(3250, -2610, 620, 150) + 0.7 * lump(3250, -500, 620, 160), 0, 1)
up_ = (14 + 58 * ridge + 22 * moor - 9 * vale + 105 * mtn + 52 * nw + 26 * mid + 24 * hump + 12 * head) * (1 - 0.75 * gap) + 14 * lump(392, -1345, 200)
rel = (40 + 62 * ridge + 26 * moor - 24 * vale + 130 * mtn + 44 * nw + 34 * mid + 26 * hump + 16 * head) * (1 - 0.8 * gap); crest = (58 * ridge + 24 * moor + 170 * mtn + 52 * nw + 26 * mid + 20 * hump) * (1 - 0.8 * gap)
calm = np.exp(-(ndi.distance_transform_edt(~raster(so.unary_union([sg.LineString(e['pts']).buffer(3.5) for e in edges if e['rural']]))) * HSTEP / 200) ** 2); rel = rel * (1 - 0.62 * calm); crest = crest * (1 - 0.62 * calm)      # roads look for the easy way through
# the dry basin of Cinder Wells: a flat floor, flat-topped hills with steep sides round it, a few lonely towers of rock
DES = (3310.0, -2060.0); d_des = np.hypot(GX - DES[0], GZ - DES[1]) + 150 * sway; dn_ = NZ.fbm(GX / 520 + 3, GZ / 520 - 8, 5); desert = (1 - smooth(1050, 1560, d_des + 420 * dn_)) * smooth(2180, 2680, GX + 160 * sway + 620 * dn_); flat_ = desert * (1 - smooth(-2560, -2900, GZ + 90 * sway))
up_ = up_ * (1 - flat_) + 23 * flat_; rel = rel * (1 - 0.86 * flat_); crest = crest * (1 - flat_); mesa_ = NZ.fbm(GX / 330 + 11, GZ / 330 - 4, 4) - 0.62 * calm + 0.16 * smooth(700, 1050, d_des); up_ = up_ + flat_ * smooth(560, 700, d_des) * (30 * smooth(0.02, 0.075, mesa_) + 21 * smooth(0.20, 0.25, mesa_))
for x_, z_, r_, h_ in ((2745, -2290, 34, 62), (2690, -2425, 20, 44), (2772, -1770, 38, 54), (4056, -2160, 44, 70), (4040, -1890, 27, 46), (4000, -2440, 36, 52), (2950, -2505, 27, 50), (3585, -2540, 34, 60), (2560, -2080, 30, 38)):
    d_ = np.hypot(GX - x_, GZ - z_) + 9 * NZ(GX / 17, GZ / 17) + 7 * W2; up_ = up_ + h_ * (0.66 * (1 - smooth(r_, r_ + 13, d_)) + 0.34 * (1 - smooth(r_, r_ * 3.1, d_)))
amp = up_ + rel * W1 + (2.5 + 0.26 * rel) * W2 + crest * np.clip(W3, -0.4, 1) + 5 * smooth(20, 240, d_city) * NZ.fbm(GX / 330, GZ / 330, 5)
nat = base + smooth(0, 260, d_city) * np.maximum(amp, -9)
cove = np.clip(lump(2895, 600, 300, 230) + lump(1250, -4330, 380) + lump(-620, -3120, 330, 200) + lump(4260, -1600, 420, 300) + lump(2230, 1010, 260, 200) + lump(4180, -3080, 260), 0, 1) * (1 - OLD_SQ)          # sandy bays: the land comes down to them gently
beach = np.where(d_in < 95, 0.0 + 3.3 * smooth(0, 95, d_in) ** 0.85, 3.3)
cliff = np.clip(smooth(-640, -760, GZ) + smooth(1240, 1330, GX), 0, 1) * (1 - cove); frayed = NZ.fbm(GX / 120 - 6, GZ / 120 + 2, 4); d_c = d_in + 13 * NZ(GX / 74, GZ / 74) * smooth(0, 25, d_in); hc_ = 30 + 26 * NZ.fbm(GX / 420 + 5, GZ / 420, 3)      # rocky coast rises faster
shore = beach + cliff * smooth(5, 8 + 1.15 * hc_, d_c) * hc_ + np.maximum(d_in - 60, 0) * ((1 - cove) * (0.8 * cliff + 3.0 * (1 - cliff) * (d_in > 95)) + 0.13 * cove) * (1 + 0.75 * frayed) + cove * 6 * smooth(70, 200, d_in) * (frayed + 0.4)
H = np.minimum(nat, shore)
H = np.maximum(H, 2.9 * smooth(10, 90, d_in) + 1.4 * smooth(110, 200, d_in))                  # no hollow inland lies below the sea
H = np.where(land_m, H, -np.minimum(0.045 * d_out + 0.0006 * d_out ** 2, 16))
H = ndi.gaussian_filter(H, 1.0)
H = np.where(ndi.binary_dilation(zone_m, iterations=2), base, H)
# keep a soft shoulder between streets and countryside
k = np.exp(-d_city / 14.0) * (d_city > 6) * (d_in > 30) * (GZ < 640); H = H * (1 - k) + base * k

def sample(F, x, z):
    u = np.clip((np.asarray(x, float) - X0) / HSTEP, 0, HRES - 1.001); v = np.clip((np.asarray(z, float) - Z0) / HSTEP, 0, HRES - 1.001)
    i = u.astype(int); j = v.astype(int); fu = u - i; fv = v - j
    return (F[j, i] * (1 - fu) + F[j, i + 1] * fu) * (1 - fv) + (F[j + 1, i] * (1 - fu) + F[j + 1, i + 1] * fu) * fv
samp_p, samp_h, samp_w = [], [], []
# Country roads are graded as one network: the natural height wherever possible, but nowhere steeper than SLOPE, at every junction the same height
# for all roads that meet there, and exactly the height of the streets as soon as they reach the town.
SLOPE = 0.12
def grade_roads(E, slope=SLOPE, held={}):
    G = []; acc = {}
    for e in E:
        P = e['pts']; h = np.maximum(sample(H, P[:, 0], P[:, 1]), 2.2); d = np.linalg.norm(np.diff(P, axis=0), axis=1)
        for _ in range(3): h2 = ndi.gaussian_filter1d(h, 5, mode='nearest'); h2[0], h2[-1] = h[0], h[-1]; h = h2
        fx = np.array([zone.buffer(5).contains(sg.Point(q)) for q in P]) | np.array([isinstance(e['a'], tuple)] + [False] * (len(P) - 2) + [isinstance(e['b'], tuple)]); h = np.where(fx, hcity(P[:, 0], P[:, 1]), h); h[0], h[-1] = held.get(e['a'], h[0]), held.get(e['b'], h[-1]); G.append((e, h, d * e.get('slope', slope), fx))
        for nd, q in ((e['a'], 0), (e['b'], -1)): acc.setdefault(nd, []).append(h[q])
    node = {n: held.get(n, float(np.mean(v))) for n, v in acc.items()}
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
    big = 1e6; tn = {n for n in node if isinstance(n, tuple) or n in held}
    up, nu = sweep([np.where(fx, h, big) for _, h, _, fx in G], {n: v if n in tn else big for n, v in node.items()}, 1); lo, nl = sweep([np.where(fx, h, -big) for _, h, _, fx in G], {n: v if n in tn else -big for n, v in node.items()}, -1)
    D = [np.clip(h, l, u) for (_, h, _, _), l, u in zip(G, lo, up)]; ND = {n: float(np.clip(v, nl[n], nu[n])) for n, v in node.items()}
    A, NA = sweep(D, ND, 1); B, NB = sweep(D, ND, -1); X = [(a + b_) / 2 for a, b_ in zip(A, B)]; N = {n: (NA[n] + NB[n]) / 2 for n in ND}
    for _ in range(70):
        nb = {}
        for (e, _, _, fx), x in zip(G, X):
            x[0], x[-1] = N[e['a']], N[e['b']]; nb.setdefault(e['a'], []).append(x[1]); nb.setdefault(e['b'], []).append(x[-2]); y = x.copy(); y[1:-1] = 0.5 * x[1:-1] + 0.25 * (x[:-2] + x[2:]); x[:] = np.where(fx, x, y)
        N = {n: v if n in tn else 0.5 * v + 0.5 * float(np.mean(nb[n])) for n, v in N.items()}
    A, NA = sweep(X, N, 1); B, NB = sweep(X, N, -1); X = [(a + b_) / 2 for a, b_ in zip(A, B)]; N = {n: (NA[n] + NB[n]) / 2 for n in N}
    for (e, h, l, _), x in zip(G, X): x[0], x[-1] = N[e['a']], N[e['b']]; e['grade'] = x; print('  %-16s climbs %5.1f to %5.1f m, steepest %4.1f %%, from %.0f m below to %.0f m above the land' % (e['name'], x[0], x[-1], 100 * e.get('slope', slope) * np.abs(np.diff(x) / l).max(), (h - x).max(), (x - h).max()))
    return N
HELD = grade_roads([e for e in edges if e['cls'] == 'rural' and not e.get('new')]); grade_roads([e for e in edges if e['rural'] and e.get('new')], held={k: v for k, v in HELD.items() if isinstance(k, str)})
for e in edges:
    if 'grade' in e:
        Q = resample(np.column_stack([e['pts'], e['grade']]), 1.5); samp_p.append(Q[:, :2]); samp_h.append(Q[:, 2]); samp_w.append(np.where((Q[:, 0] < HALF) & (Q[:, 1] > -HALF), e['hw'] + 3.9, e['hw'] + 7.6))       # half the width that has to be flat
SP = np.vstack(samp_p); SH = np.hstack(samp_h); SW = np.hstack(samp_w); tree = cKDTree(SP)
dist, idx = tree.query(np.stack([GX.ravel(), GZ.ravel()], -1), k=6, distance_upper_bound=175, workers=-1)
ok = np.isfinite(dist); w = np.where(ok, 1 / np.maximum(dist, 0.5) ** 2, 0); hh = np.where(ok, SH[np.minimum(idx, len(SH) - 1)], 0)
near = np.where(w.sum(1) > 0, (w * hh).sum(1) / np.maximum(w.sum(1), 1e-9), 0).reshape(H.shape); dd = np.where(np.isfinite(dist[:, 0]), dist[:, 0], 1e3).reshape(H.shape)
# Further from the road its height is averaged over a growing neighbourhood, so the banks of two roads that meet melt into each other instead of forming a crease.
cn, ch = np.zeros(H.shape), np.zeros(H.shape); jj, ii = np.clip(((SP[:, 1] - Z0) / HSTEP).round().astype(int), 0, HRES - 1), np.clip(((SP[:, 0] - X0) / HSTEP).round().astype(int), 0, HRES - 1); np.add.at(cn, (jj, ii), 1.0); np.add.at(ch, (jj, ii), SH); lev = []
for sg_ in (5, 10, 20, 38): a_, b_ = ndi.gaussian_filter(cn, sg_, truncate=4.5), ndi.gaussian_filter(ch, sg_, truncate=4.5); lev.append(np.where(a_ > 1e-12, b_ / np.maximum(a_, 1e-12), near))
for (d0, d1), L_ in zip(((14, 34), (34, 70), (70, 120), (120, 175)), lev): t = smooth(d0, d1, dd); near = near * (1 - t) + L_ * t
# the deeper the cut, the wider its sides
fr = SW[np.minimum(idx[:, 0], len(SW) - 1)].reshape(H.shape); b = 1 - smooth(fr, fr + 16 + 1.75 * np.minimum(np.abs(near - H), 80), dd); b = np.where(zone_m, 0, b); rough = 4 * b * (1 - b) * np.minimum(np.abs(near - H), 30) * 0.30 * NZ.fbm(GX / 46, GZ / 46, 4) * smooth(fr + 4, fr + 26, dd); H = H * (1 - b) + near * b + rough
# flat pads for landmarks out of town
def pad(x, z, r, h=None, soft=26):
    global H
    d = np.hypot(GX - x, GZ - z); t = (1 - smooth(r, r + soft, d)) * smooth(9, 24, dd); hv = float(sample(H, x, z)) if h is None else h; H = H * (1 - t) + hv * t; return hv
PADS = {}
PADS['lookout'] = (392, -1345, pad(392, -1345, 20, float(sample(H, *nodes['LOOK']))))
PADS['farm'] = (-520, -950, pad(-520, -950, 34, float(sample(H, *nodes['FARM'])), 48))
PADS['quarry'] = (1265, -1010, pad(1265, -1010, 46, float(sample(H, *nodes['QUARRY']))))
PADS['light'] = (1412, 938, pad(1412, 938, 20, float(sample(H, *nodes['HEAD']))))
# ---------------------------------------------------------------- places along the country roads: every one stands on level ground beside its road
SITES = []
def road_at(name, x, z):
    e = min((e for e in edges if e['name'] == name and 'grade' in e), key=lambda e: np.hypot(*(e['pts'] - (x, z)).T).min()); P = e['pts']; k = int(np.clip(np.argmin(np.hypot(*(P - (x, z)).T)), 1, len(P) - 2)); v = P[k + 1] - P[k - 1]; return P[k], v / np.hypot(*v), float(e['grade'][k]), e
def site(kind, name, road, x, z, off, W, D, soft=30, up=0.0, turn=0.0, **k):
    """A W x D yard whose front edge lies `off` metres from the kerb of `road`, on the side of (x, z) and as near to it as the road allows; the front looks at the road."""
    p, v, h, e = road_at(road, x, z); n = np.array([-v[1], v[0]]); n = n if n @ (np.array([x, z], float) - p) > 0 else -n; f = p + n * (e['hw'] + off); c = f + n * D / 2; q = sg.Polygon([f + v * W / 2, f - v * W / 2, f - v * W / 2 + n * D, f + v * W / 2 + n * D])
    S = dict(kind=kind, name=name, x=float(c[0]), z=float(c[1]), y=h + up, yaw=math.atan2(-n[0], -n[1]) + turn, W=W, D=D, front=tuple(map(float, f)), n=tuple(map(float, -n)), poly=q, road=tuple(map(float, p)), hw=e['hw'], off=off, **k); level(q, h + up, soft); SITES.append(S); return S
def level(q, h, soft):
    global H
    x0, z0, x1, z1 = q.buffer(soft + 12).bounds; i0, i1, j0, j1 = int((x0 - X0) // HSTEP), int((x1 - X0) // HSTEP) + 2, int((z0 - Z0) // HSTEP), int((z1 - Z0) // HSTEP) + 2; X, Z = GX[j0:j1, i0:i1], GZ[j0:j1, i0:i1]; m = 6.5 if (X > HALF).any() or (Z < -HALF).any() else 3.3
    d = shapely.distance(q, shapely.points(X, Z)); t = (1 - smooth(m, m + soft, d)) * np.where(d <= m, 1.0, smooth(9, 24, dd[j0:j1, i0:i1])); t = np.where(zone_m[j0:j1, i0:i1], 0, t); H[j0:j1, i0:i1] = H[j0:j1, i0:i1] * (1 - t) + h * t
def coarse(F):
    """Outside the town's square the land is drawn with a 6 m grid; give the heights in between exactly the values such a grid shows (quads split along (0,0)-(1,1))."""
    F = F.copy(); J = int(-HALF - Z0) // int(HSTEP); I = int(HALF - X0) // int(HSTEP); A = F.copy(); A[1::2, 0::2] = (F[0:-2:2, 0::2] + F[2::2, 0::2]) / 2; A[0::2, 1::2] = (F[0::2, 0:-2:2] + F[0::2, 2::2]) / 2; A[1::2, 1::2] = (F[0:-2:2, 0:-2:2] + F[2::2, 2::2]) / 2
    F[:J + 1] = A[:J + 1]; F[:, I:] = A[:, I:]; return F
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places.py')): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places.py')).read())
H = coarse(H)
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
city_edges = [e for e in ground_edges if not e['rural']]; country_edges = [e for e in ground_edges if e['rural']]; TZ = so.unary_union([t['zone'] for t in TOWNS.values()])
rural_poly = road_shape(country_edges, 7.0).difference(zone)
def streets(es, stubs, where):                              # streets of one place with the mouths of its country roads, corners rounded
    a = road_shape(es, 5.0); st = road_shape(stubs, 0).intersection(where) if stubs else sg.Polygon(); return so.unary_union([a, st.buffer(0.01)]).buffer(3, quad_segs=5).buffer(-3, quad_segs=5).intersection(where), so.unary_union([road_shape(es, 0), st])
was, was_sharp = streets([e for e in city_edges if not e.get('new')], [e for e in country_edges if not e.get('new')], CITY)
now, now_sharp = streets([e for e in city_edges if not e.get('new')], country_edges, CITY)
twn, twn_sharp = streets([e for e in city_edges if e.get('new')], [e for e in country_edges if e.get('new')], zone.intersection(TZ))
road_round = so.unary_union([was, now, twn]); road_sharp = so.unary_union([was_sharp, now_sharp, twn_sharp]); cutaway = now.difference(was).buffer(0)
xw = sg.LineString(XP).buffer(CLASS['hwy']['hw'] + 1.0, cap_style='flat')
blocks = []
def block(g, d=None): c = g.representative_point(); blocks.append(dict(id=len(blocks), poly=g.simplify(0.05), dist=d or district(c.x, c.y), c=(c.x, c.y)))
for g in CITY.difference(was).geoms:                        # the town's blocks in their old order; what the new roads take away from them is cut out in city.py, so that all keep their numbers
    if g.area < 60: continue
    c = g.representative_point(); d = district(c.x, c.y)
    block(g, d)
NOLD = len(blocks)
for k, t in TOWNS.items():                                  # small places: the strip round the streets is cut into its four sides
    x0, z0, x1, z1 = t['core'].bounds; m = 400; rest = t['zone'].intersection(land.buffer(-1.0)).difference(twn); cr = t['core']
    wedge = lambda a, b: sg.Polygon([ALD] + [tuple(map(float, polar(900.0, v))) for v in np.linspace(a, b, 9)])
    for q in ([sg.box(x0 - m, z0 - m, x1 + m, z1 + m)] if k == 'strip' else [cr] + [wedge(a, b).difference(cr) for a, b in zip(t['cuts'], t['cuts'][1:] + [t['cuts'][0] + 360])] if t.get('round') else [cr, sg.Polygon([(x0 - m, z0 - m), (x1 + m, z0 - m), (x1 + 1, z0 + 6), (x0 - 1, z0 + 6)]).difference(cr), sg.Polygon([(x0 - m, z1 + m), (x1 + m, z1 + m), (x1 + 1, z1 - 6), (x0 - 1, z1 - 6)]).difference(cr), sg.Polygon([(x0 - m, z0 - m), (x0 - 1, z0 + 6), (x0 - 1, z1 - 6), (x0 - m, z1 + m)]).difference(cr), sg.Polygon([(x1 + m, z0 - m), (x1 + 1, z0 + 6), (x1 + 1, z1 - 6), (x1 + m, z1 + m)]).difference(cr)]):
        for g in getattr(rest.intersection(q), 'geoms', [rest.intersection(q)]):
            if g.geom_type == 'Polygon' and g.area > 60: block(g)
def adopt(blocks, first, zone, land, road):                 # where a street curves, the cuts above leave a strip between it and the block: every such strip goes to the block it shares the longest border with
    lost = zone.intersection(land.buffer(-1.0)).difference(road).difference(so.unary_union([b['poly'] for b in blocks[first:]]).buffer(0.02)); n = 0
    for g in getattr(lost, 'geoms', [lost]):
        if g.geom_type != 'Polygon' or g.area < 3 or g.buffer(-0.12).is_empty: continue
        w = [(b['poly'].intersection(g.buffer(0.15)).area, i) for i, b in enumerate(blocks[first:], first) if b['poly'].distance(g) < 0.1]
        if not w or max(w)[0] < 0.05: continue
        b = blocks[max(w)[1]]; u = so.unary_union([b['poly'], g.buffer(0.03, join_style='mitre')]).difference(road).buffer(0); u = max(getattr(u, 'geoms', [u]), key=lambda q: q.area); b['poly'] = u.simplify(0.05); n += 1
    return n
print('strips given to their blocks', adopt(blocks, NOLD, so.unary_union([t['zone'] for t in TOWNS.values()]), land, so.unary_union([twn, rural_poly])))
deg = {}
for e in edges:
    for nd in (e['a'], e['b']): deg.setdefault(nd, []).append(e['id'])
def radius(P):                                              # tightest bend of a road, m
    a, b_, c = P[:-2], P[1:-1], P[2:]; A = np.abs((b_[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b_[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2; return float((np.linalg.norm(b_ - a, axis=1) * np.linalg.norm(c - b_, axis=1) * np.linalg.norm(c - a, axis=1) / np.maximum(4 * A, 1e-6)).min())
if __name__ == '__main__':
    import laylite; laylite.save(dict(globals()))
    from collections import Counter
    print('nodes', len(nodes), 'edges', len(edges), 'blocks', len(blocks), 'of them old', NOLD, 'zone km2', round(zone.area / 1e6, 2), 'land km2', round(land.area / 1e6, 2), 'sites', len(SITES))
    print('road km', round(sum(sg.LineString(e['pts']).length for e in edges) / 1000, 1), 'new', round(sum(sg.LineString(e['pts']).length for e in edges if e.get('new')) / 1000, 1), 'height', H.min().round(1), H.max().round(1)); print(Counter(b['dist'] for b in blocks))
    print('bends', ' '.join('%s %.0f' % (e['name'], radius(e['pts'])) for e in edges if e.get('new') and e['rural']))
    pickle.dump(dict(nodes=nodes, edges=edges, blocks=blocks, zone=zone, land=land, H=H, road=road_round, road_sharp=road_sharp, rural=rural_poly, xw=xw, deg=deg, PADS=PADS, SITES=SITES, NOLD=NOLD, CITY=CITY, CUT=cutaway, TOWNS={k: {q: v for q, v in t.items() if q in ('name', 'core', 'zone', 'c', 'h', 'x', 'z', 'round', 'cuts', 'gate')} for k, t in TOWNS.items()}, desert=desert[::2, ::2].astype('f4')), open(os.path.join(BUILD, 'layout.pkl'), 'wb'))
    S = 2048; f = lambda x, z: ((x - X0) / SPAN * S, (z - Z0) / SPAN * S); gy, gx_ = np.gradient(H, HSTEP); sh = np.clip(0.72 + 1.1 * (-gx_ - gy), 0.25, 1.4); hn = np.clip(H / 260, 0, 1); sl = np.hypot(gx_, gy)
    rgb = np.stack([96 + 110 * hn + 60 * (sl > 0.75), 128 + 50 * hn - 10 * (sl > 0.75), 72 + 90 * hn + 40 * (sl > 0.75)], -1) * sh[..., None]; rgb = rgb * (1 - 0.75 * desert[..., None]) + 0.75 * desert[..., None] * np.stack([200 - 20 * (sl > 0.75), 150 - 50 * (sl > 0.75), 100 - 40 * (sl > 0.75)], -1) * sh[..., None]; rgb[H < 0] = (40, 80, 120); rgb[(H >= 0) & (H < 2.6)] = (205, 185, 135)
    im = Image.fromarray(np.clip(rgb[:S, :S], 0, 255).astype('uint8')); dr = ImageDraw.Draw(im)
    col = dict(port=(120, 110, 100), industrial=(140, 120, 90), beach=(230, 200, 140), suburb=(130, 170, 110), downtown=(110, 130, 180), oldquay=(180, 110, 90), northside=(150, 130, 160), midtown=(170, 160, 140), mainst=(196, 120, 86), village=(150, 185, 120), strip=(190, 170, 120), close=(120, 190, 120), oldcity=(178, 108, 84), villas=(150, 176, 130), casino=(236, 120, 190), wells=(222, 170, 96), ranch=(214, 190, 140))
    for bl in blocks: dr.polygon([f(*p) for p in bl['poly'].exterior.coords], fill=col[bl['dist']], outline=(60, 60, 60))
    for e in edges: e['rural'] and dr.line([f(*p) for p in e['pts']], fill=(40, 40, 40) if e['cls'] != 'trunk' else (20, 20, 20), width=int(2 * e['hw'] / 3) + 1)
    for g in getattr(xw, 'geoms', [xw]): dr.polygon([f(*p) for p in g.exterior.coords], fill=(230, 90, 60))
    for t in SITES: dr.polygon([f(*p) for p in t['poly'].exterior.coords], outline=(255, 235, 60)); dr.text(f(t['x'] + 12, t['z'] - 8), t['name'] or t['kind'], fill=(255, 255, 255))
    for t in TOWNS.values(): dr.text(f(t['c'][0] - 60, t['c'][1] - t['h'][1] - 40), t['name'], fill=(255, 255, 160))
    im.save(os.path.join(BUILD, 'plan.png'))
