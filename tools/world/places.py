# ============================================================ single places along the roads of the county (runs inside layout.py; city_county.py builds what stands on them)
def spot(kind, name, road, x, z, off, W, D, soft=30, up=0.0, turn=0.0, **k):
    """site() with a look first: nothing on other roads, in a town, in the sea or on another site."""
    global H
    keep = H.copy(); n = len(SITES); S = site(kind, name, road, x, z, off, W, D, soft, up, turn, **k); q = S['poly']; x0, z0, x1, z1 = q.bounds; i0, i1, j0, j1 = int((x0 - X0) // HSTEP), int((x1 - X0) // HSTEP) + 2, int((z0 - Z0) // HSTEP), int((z1 - Z0) // HSTEP) + 2; m = shapely.contains_xy(q, GX[j0:j1, i0:i1], GZ[j0:j1, i0:i1]); d = (keep[j0:j1, i0:i1] - S['y'])[m]; bad = []
    for e in edges:
        if e['elev'] is None and e['name'] != road and sg.LineString(e['pts']).distance(q) < e['hw'] + 4: bad.append('road ' + e['name'])
        if e['name'] == road and sg.LineString(e['pts']).distance(q) < e['hw'] + min(off, 2.0) - 0.6: bad.append('own road')
    if town_at(S['x'], S['z'], 6.0): bad.append('town')
    bad += ['site ' + s['name'] for s in SITES[:-1] if s['poly'].distance(q) < 6]
    if keep[j0:j1, i0:i1].min() < 2.0: bad.append('sea')
    if np.abs(d).max() > 9: bad.append('cut %.0f fill %.0f' % (d.max(), -d.min()))
    if bad: print('  NOT BUILT', kind, name, round(S['x']), round(S['z']), sorted(set(bad))); H = keep; del SITES[n:]; return None
    return S
# farms: house, barn, yard, silo; the fields lie behind and beside the yard
for nm_, rd_, x_, z_, kd_ in (('Penrose Farm', 'West Cliff Road', -300, -2660, 'wheat'), ('Cloverley Farm', 'North Road', 380, -3560, 'corn'), ('Longacre', 'Route 9', 1700, -2790, 'wheat'), ('Northend Farm', 'North Road', 1450, -4070, 'cabbage'), ('Tolland Farm', 'Cliff Road', 1880, 610, 'corn'), ('Headland Farm', 'Headland Road', 3440, 520, 'cabbage'), ('Abbey Grange', 'Abbey Road', 960, -2800, 'orchard')):
    spot('farm', nm_, rd_, x_, z_, 9, 66, 56, 34, crop=kd_)
spot('farm', 'Moorgate Ranch', 'Moor Road', 2675, -1530, 9, 66, 56, 34, crop='dry')
# single houses
for i_, (rd_, x_, z_) in enumerate((('West Cliff Road', -700, -2460), ('West Cliff Road', -900, -1600), ('West Cliff Road', -480, -2590), ('Beacon Pass', 420, -1570), ('Beacon Pass', 460, -2200), ('Cliff Road', 1620, 520), ('Cliff Road', 2250, 700), ('Cove Road', 2870, 40), ('Cove Road', 2870, -150), ('Headland Road', 3200, 490), ('Headland Road', 3780, 300), ('Headland Road', 3850, -250), ('Fell Road', 3600, -3200), ('North Road', 560, -3820), ('North Road', 2000, -4090), ('North Road', 2500, -3750), ('North Road', 420, -3420), ('Sawmill Road', 2500, -2350), ('West Gate Road', -60, -2820), ('Abbey Road', 1130, -2720), ('Route 9', 900, -2570))): spot('cottage', 'cottage %d' % i_, rd_, x_, z_, 6, 26, 26, 22, seed=i_)
# Harrow Cross: a few houses, an inn and a filling station where the roads meet
for k_, nm_, rd_, x_, z_, o_, w_, d_ in (('inn', "The Drover's Rest", 'Route 9', 2577, -2599, 8, 30, 30), ('store', 'Harrow Stores', 'Route 9', 2215, -2760, 8, 20, 22), ('fuel', 'Beacon Stop', 'Route 9', 2440, -2650, 5, 30, 26), ('chapel', 'Harrow Chapel', 'North Road', 2310, -2800, 7, 30, 36), ('cottage', 'hx1', 'North Road', 2270, -2850, 6, 24, 24), ('cottage', 'hx2', 'North Road', 2215, -2900, 6, 24, 24), ('cottage', 'hx3', 'Route 9', 2160, -2770, 7, 24, 24), ('cottage', 'hx4', 'Route 9', 2110, -2720, 7, 24, 24), ('cottage', 'hx5', 'Route 9', 2500, -2680, 7, 24, 24)): spot(k_, nm_, rd_, x_, z_, o_, w_, d_, 24, seed=len(SITES))
# larger things
def field(kind, name, x, z, L, W, ang, soft, **k):
    c, s = math.cos(ang), math.sin(ang); q = sg.Polygon([(x + i * L / 2 * c - j * W / 2 * s, z + i * L / 2 * s + j * W / 2 * c) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); U = np.linspace(-L / 2, L / 2, 40); V = np.linspace(-W / 2, W / 2, 7); u, v = np.meshgrid(U, V); h = float(np.median(sample(H, x + u * c - v * s, z + u * s + v * c))); level(q, h, soft); SITES.append(dict(kind=kind, name=name, x=x, z=z, y=h, yaw=-ang, W=L, D=W, poly=q, n=(-s, c), front=(x, z), **k))
def lone(kind, name, x, z, r=6.0, **k): SITES.append(dict(kind=kind, name=name, x=x, z=z, y=float(sample(H, x, z)), yaw=0.0, W=2 * r, D=2 * r, poly=sg.Point(x, z).buffer(r), free=True, **k))
field('airfield', 'Kestrel Field', 840, -2360, 700, 92, 0.0, 60)
spot('sawmill', 'Northside Sawmill', 'North Road', 902, -4008, 10, 80, 60, 34)
spot('camp', 'Tolland Bay Camp', 'Cliff Road', 2080, 690, 10, 70, 50, 30)
spot('dish', 'Moorhead Relay', 'Moor Road', 2360, -1440, 12, 44, 40, 30)
for x_, z_ in ((2588, -1666), (2470, -1536), (2350, -1590), (2203, -1501), (3244, -1410), (3421, -1400), (3590, -1405)): lone('wind', 'Moor wind farm', x_, z_, 7.0)
spot('stones', 'The Nine Sisters', 'Cove Road', 2700, 120, 40, 40, 40, 30)
spot('ruin', 'St. Bride ruin', 'Headland Road', 3920, 60, 14, 34, 34, 26)
for nm_, rd_, x_, z_, o_ in (('Pass View', 'Beacon Pass', 350, -1710, 3), ('Cliff View', 'West Cliff Road', -970, -1040, 3), ('Badlands View', 'Route 9', 3860, -1150, 4), ('Basin View', 'Fell Road', 3330, -3120, 3), ('North Strand View', 'North Road', 1850, -4150, 3), ('Sound View', 'Headland Road', 3860, 180, 3)): spot('view', nm_, rd_, x_, z_, o_, 34, 14, 22)
# in the desert
spot('derricks', 'Wellhead Field', 'Salt Flat Road', 2740, -2110, 14, 90, 70, 30); spot('trailers', 'Dry Creek Park', 'Moor Road', 3120, -1610, 10, 110, 52, 30); spot('fuel', 'Beacon Stop', 'Moor Road', 3420, -1580, 6, 30, 26, 24); spot('scrap', 'Basin Breakers', 'Sawmill Road', 2700, -1800, 12, 60, 54, 30); spot('chapel', 'Mission of the Wells', 'Fell Road', 3862, -2639, 8, 34, 40, 28, desert=1)
print('places', len(SITES), {k: sum(s['kind'] == k for s in SITES) for k in sorted({s['kind'] for s in SITES})}, flush=True)
