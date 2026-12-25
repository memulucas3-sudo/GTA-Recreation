"""Lots -> buildings. Every wall is emitted as whole window bays so facades never get sliced."""
from wmesh import *
import roofkit as rk, fronts as FR, json, shapely, shapely.geometry as sg, shapely.affinity as af, mapbox_earcut as ec
sys.path.insert(0, os.path.join(ROOT, 'tools', 'art'))
TI = json.load(open(os.path.join(ROOT, 'build', 'tiles.json'))); TX = {t['name']: i for i, t in enumerate(TI)}
UVS = json.load(open(os.path.join(ROOT, 'build', 'signs', 'signs.json')))
NSHOP = sum(k.startswith('shop') for k in UVS)
WALL = json.load(open(os.path.join(ROOT, 'build', 'walls.json'))); WI = {w['name']: i for i, w in enumerate(WALL)}; WC = {w['name']: np.array(w['col']) for w in WALL}
# believable paint: greyed by weather, none of it lighter than old plaster
PLASTER = ['#b39a80', '#a5826e', '#b0a485', '#98a093', '#8f9ba1', '#ad9189', '#a89e8a', '#bbb2a0', '#9c8f7d', '#a89474']; HOTEL = ['#b9a997', '#9fada8', '#b3988c', '#b6b0a0', '#94a3a9', '#b5a983', '#a9a498', '#c0bcb0']; CONC = ['#8b877e', '#9a9488', '#7c7a74', '#928d83', '#a29c8f']
PANELC = ['#57736f', '#6f7d86', '#7f6a4c', '#56626a', '#7c8573', '#868a8b', '#6a5a50']; TIN = ['#7f8584', '#687a80', '#7c7568', '#6b7b75', '#5a646b', '#86827a', '#7a5c4c']; HOUSEC = ['#aeaba0', '#8a969c', '#a29a84', '#76837a', '#967868', '#b8b4a8', '#69757f', '#a0867f', '#8c9482']; LIMES = ['#a89c84', '#9c917c', '#b0a48c', '#948b7b']; BRICKP = ['#aaa190', '#8a9393', '#9c8a78', '#7a8076', '#b0aa9e', '#8f6a5c']
RED_, MIX_, BUFF_, DARK_ = ('red', None), ('mixed', None), ('buff', None), ('dark', None)
STY = {  # main tile -> (ground options, claddings (name, paints or None = as photographed), claddings of plain and party walls (None = same as the front), trim colour, cornice kind)
 'brick_sash': (['shop_wood', 'brick_entry', 'shop_glass'], [RED_, MIX_, RED_, BUFF_, ('painted', BRICKP)], None, '#a69c88', 'classic'), 'brick_loft': (['cafe_steel', 'shop_glass', 'cafe_steel'], [MIX_, DARK_, RED_], None, '#454f4a', 'metal'), 'brick_arch': (['shop_wood', 'stone_base', 'brick_entry'], [BUFF_, RED_, MIX_], None, '#a0967f', 'classic'),
 'stucco_shutter': (['shop_wood', 'shutter_mural', 'shop_wood'], [('blotchy', PLASTER), ('fine', PLASTER), ('stained', PLASTER), ('painted', PLASTER)], [None, None, MIX_], '#a79e8c', 'eave'), 'ribbon_concrete': (['shop_glass', 'lobby', 'shop_glass'], [('concrete', CONC), ('soiled', CONC)], [None, MIX_], '#7b7871', 'plain'),
 'precast_grid': (['lobby', 'shop_glass'], [('stone', CONC), ('concrete', CONC)], None, '#9a9486', 'plain'), 'curtain_blue': (['lobby'], [('concrete', ['#5c6165'])], None, '#5c6165', 'glass'), 'curtain_bronze': (['lobby'], [('concrete', ['#3f3a35'])], None, '#33271e', 'glass'),
 'limestone_deco': (['stone_base', 'lobby', 'stone_base'], [('stone', LIMES)], [('ashlar', LIMES)], '#9f957f', 'deco'), 'hotel_slider': (['lobby', 'shop_glass'], [('fine', HOTEL), ('blotchy', HOTEL), ('fine', HOTEL)], None, '#b3aea1', 'plain'), 'panel_block': (['brick_entry', 'shutter_mural'], [('soiled', CONC), ('concrete', CONC)], None, '#7a766e', 'plain'),
 'factory_steel': (['dock_door', 'shutter_mural'], [MIX_, RED_, DARK_], None, '#79746a', 'metal'), 'metal_highwin': (['dock_door'], [('sheet', TIN), ('sheet', TIN), ('oldsheet', TIN)], None, '#4f5352', 'plain'), 'fins_white': (['lobby'], [('concrete', ['#a5a39c'])], None, '#b0afa9', 'glass'), 'deco_eyebrow': (['shop_glass', 'lobby'], [('fine', HOTEL), ('blotchy', HOTEL)], None, '#b9b4a7', 'deco'),
 'mod_spandrel': (['lobby', 'shop_glass'], [('fine', PANELC)], [('concrete', CONC)], '#7f8284', 'glass'), 'brick_grey_modern': (['cafe_steel', 'lobby', 'brick_entry'], [('dark', ['#5d5954', '#4c4a48', '#6b665f']), DARK_], None, '#1d2123', 'plain')}
NTINT = dict(brick_sash=6, brick_loft=6, brick_arch=6, stucco_shutter=8, ribbon_concrete=6, precast_grid=6, curtain_blue=1, curtain_bronze=1, limestone_deco=3, hotel_slider=6, panel_block=6, factory_steel=6, metal_highwin=4, fins_white=1, deco_eyebrow=6, mod_spandrel=6, brick_grey_modern=3)
def clad(opt, k, j=1.0):
    """(cladding index, linear colour) for one option; k = a number in 0..1 that picks the paint"""
    n, pal = opt; c = WC[n] if pal is None else srgb(pal[int(k * 997) % len(pal)]); return WI[n], np.clip(c * j, 0, 1)
MIX = {'downtown': ['curtain_blue', 'curtain_bronze', 'fins_white', 'precast_grid', 'limestone_deco', 'mod_spandrel', 'limestone_deco', 'precast_grid'], 'midtown': ['brick_loft', 'brick_sash', 'brick_arch', 'ribbon_concrete', 'deco_eyebrow', 'brick_grey_modern', 'mod_spandrel', 'precast_grid', 'brick_sash', 'brick_loft'], 'oldquay': ['brick_sash', 'brick_arch', 'stucco_shutter', 'brick_loft', 'stucco_shutter', 'factory_steel', 'brick_sash'],
       'beach': ['hotel_slider', 'deco_eyebrow', 'deco_eyebrow', 'stucco_shutter', 'hotel_slider'], 'northside': ['panel_block', 'brick_sash', 'panel_block', 'ribbon_concrete', 'brick_grey_modern'], 'industrial': ['factory_steel', 'metal_highwin', 'factory_steel', 'brick_loft'], 'port': ['metal_highwin', 'factory_steel'], 'suburb': ['brick_sash']}
HMIX = {'downtown': (12, 40), 'midtown': (4, 10), 'oldquay': (3, 5), 'beach': (5, 13), 'northside': (6, 13), 'industrial': (1, 3), 'port': (1, 2)}

def ccw(poly):
    P = np.array(sg.polygon.orient(poly, 1).exterior.coords)[:-1]; return P
def wall(S, A, B, y0, y1, layer, nu, v0, v1, tint, seed, ya, uoff=0):
    """tint = (cladding index, linear colour of the wall)"""
    d = B - A; L_ = np.hypot(*d); n = np.array([d[1], 0, -d[0]]) / L_; a = lambda y: min(max((y - ya) / 20, 0), 1); layer = layer + 32 * tint[0]; tint = tint[1]
    S.add([(B[0], y1, B[1]), (A[0], y1, A[1]), (A[0], y0, A[1]), (B[0], y0, B[1])], n, [(uoff, v0), (uoff + nu, v0), (uoff + nu, v1), (uoff, v1)], (layer, seed), [(*tint, a(y1)), (*tint, a(y1)), (*tint, a(y0)), (*tint, a(y0))], [(0, 1, 2), (0, 2, 3)])
def ring(S, P, y, prof, mat, mask=None, ao=1.0):
    """Sweep an (outset, height) moulding round a footprint with mitred corners."""
    n = len(P); d = np.roll(P, -1, 0) - P; L_ = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); d = d / L_; nr = np.stack([d[:, 1], -d[:, 0]], -1); pn = np.roll(nr, 1, 0); m = (nr + pn) / np.maximum(1 + np.sum(nr * pn, 1, keepdims=True), 0.35); prof = np.asarray(prof, float); lay = (mat.layer, mat.rough + (1 if mat.metal > 0.5 else 0)); k = 1 / KIT_M[mat.layer]; s = 0
    for i in range(n):
        j = (i + 1) % n; l = L_[i, 0]
        if (mask is None or mask[i]) and l > 0.05:
            pl = 0
            for (o0, h0), (o1, h1) in zip(prof, prof[1:]):
                seg = math.hypot(o1 - o0, h1 - h0); q = np.array([nr[i, 0] * (h1 - h0), -(o1 - o0), nr[i, 1] * (h1 - h0)]) / max(seg, 1e-9); a0, a1, b0, b1 = P[i] + m[i] * o0, P[i] + m[i] * o1, P[j] + m[j] * o0, P[j] + m[j] * o1
                S.quad((a0[0], y + h0, a0[1]), (b0[0], y + h0, b0[1]), (b1[0], y + h1, b1[1]), (a1[0], y + h1, a1[1]), q, [(s * k, pl * k), ((s + l) * k, pl * k), ((s + l) * k, (pl + seg) * k), (s * k, (pl + seg) * k)], lay, (*mat.col, ao)); pl += seg
        s += l
def flat(S, poly, y, mat, ao=1.0, N=(0, 1, 0)):
    k = 1 / KIT_M[mat.layer]
    for g in getattr(poly, 'geoms', [poly]):
        if g.is_empty or g.area < 0.05: continue
        rs = [np.array(g.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in g.interiors]; V = np.vstack(rs); I = ec.triangulate_float64(V, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3); S.add(np.column_stack([V[:, 0], np.full(len(V), y), V[:, 1]]), N, V * k, (mat.layer, mat.rough), (*mat.col, ao), I)
def yawof(n): return math.atan2(n[0], n[1])          # rotate local +z (front) onto outward normal
def atlas(S, name, c, right, up, w, h, emit, mirror=False):
    u0, v0, u1, v1, _ = UVS[name]; r = np.asarray(right, float) * w / 2; u = np.asarray(up, float) * h / 2; c = np.asarray(c, float); n = np.cross(right, up)
    S.quad(c - r + u, c + r + u, c + r - u, c - r - u, n, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 0), (1, 1, 1, emit))

class Out:
    """Where a building writes: facade walls, kit trim, atlas quads, collision."""
    def __init__(s): s.facade = Surf(); s.trim = Surf(); s.atlas = Surf(); s.cp = []; s.ci = []; s.cn = 0; s.lights = []; s.fence = Surf(); s.roof = Surf(); s.room = Surf()
    def collide(s, P, I): s.cp.append(np.asarray(P, 'f8').reshape(-1, 3)); s.ci.append(np.asarray(I, int).reshape(-1, 3) + s.cn); s.cn += len(s.cp[-1])
    def cbox(s, c, h, yaw=0):
        """A box that stops whatever comes from outside."""
        q = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * h; co, si = math.cos(yaw), math.sin(yaw); q = q @ np.array([[co, 0, si], [0, 1, 0], [-si, 0, co]]).T + np.asarray(c); s.collide(q, [(0, 3, 1), (0, 2, 3), (4, 7, 6), (4, 5, 7), (0, 5, 4), (0, 1, 5), (2, 7, 3), (2, 6, 7), (0, 6, 2), (0, 4, 6), (1, 7, 5), (1, 3, 7)])
    def solid(s, V, n, F=((0, 1, 2), (0, 2, 3))):
        """Collision faces that stop whatever comes from the side n points to."""
        V = np.asarray(V, float); n = np.asarray(n, float); s.collide(V, [t if np.dot(-np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]), n) > 0 else (t[0], t[2], t[1]) for t in F])
    def cprism(s, P, y0, y1, ph=0.0):
        """Hollow block over a footprint; ph = height of a parapet round the roof."""
        if ph > 0:
            n = len(P); d = np.roll(P, -1, 0) - P; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); nr = np.stack([d[:, 1], -d[:, 0]], -1); pn = np.roll(nr, 1, 0); Q = P - 0.28 * (nr + pn) / np.maximum(1 + np.sum(nr * pn, 1, keepdims=True), 0.35); t = y1 + ph
            for i in range(n):
                j = (i + 1) % n
                if np.hypot(*(P[j] - P[i])) < 0.6: continue
                (ax, az), (bx, bz), (cx, cz), (ex, ez) = P[i], P[j], Q[j], Q[i]; s.solid([(ex, y1, ez), (cx, y1, cz), (cx, t, cz), (ex, t, ez)], (-nr[i, 0], 0, -nr[i, 1])); s.solid([(ax, t, az), (bx, t, bz), (cx, t, cz), (ex, t, ez)], (0, 1, 0)); s.solid([(ax, y1, az), (bx, y1, bz), (bx, t, bz), (ax, t, az)], (nr[i, 0], 0, nr[i, 1]))
        n = len(P); V = np.vstack([np.column_stack([P[:, 0], np.full(n, y), P[:, 1]]) for y in (y0, y1)]); I = [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]; T = ec.triangulate_float64(P.astype('f8'), np.array([n], dtype=np.uint32)).reshape(-1, 3); s.collide(V, I + [tuple(t + n) for t in T])

def rooftop(o, poly, y, r, kind, tall):
    inn = poly.buffer(-1.6)
    if inn.is_empty: return
    if inn.geom_type != 'Polygon': inn = max(inn.geoms, key=lambda g: g.area)
    a = inn.area; x0, z0, x1, z1 = inn.bounds; used = []
    def place(name, rad, *arg, n=1, tint=None):
        for _ in range(n):
            for t in range(12):
                p = (r.uniform(x0, x1), r.uniform(z0, z1))
                if inn.contains(sg.Point(p).buffer(rad * 0.8)) and all(math.hypot(p[0] - q[0], p[1] - q[1]) > rad + q[2] for q in used): 
                    used.append((*p, rad)); A_ = rk.get(name, *arg); yw = r.integers(0, 4) * math.pi / 2 + ROT[0]; put(o.trim, A_, (p[0], y, p[1]), yw, tint=tint)
                    if name in ('stair', 'tank', 'ac', 'duct', 'skylight'): lo, hi = A_['P'].min(0), A_['P'].max(0); c = (lo + hi) / 2; co, si = math.cos(yw), math.sin(yw); o.cbox((p[0] + c[0] * co + c[2] * si, y + c[1], p[1] - c[0] * si + c[2] * co), (hi - lo) / 2 * 0.94, yw)
                    break
    e = np.array(poly.minimum_rotated_rectangle.exterior.coords); ROT = [-math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0])]
    if a > 25: place('stair', 2.4)
    if kind == 'old' and a > 60 and r.random() < 0.4: place('tank', 2.2)
    if a > 30: place('ac', 1.4, n=int(np.clip(a / 130, 1, 4)))
    if a > 90: place('duct', 3.0)
    place('vent', 0.4, n=int(np.clip(a / 60, 1, 4)))
    if r.random() < 0.3 and a > 40: place('dish', 0.8)
    if kind == 'old' and r.random() < 0.3 and a > 50: place('skylight', 1.9)
    if tall and r.random() < 0.55: place('mast', 0.6)

def emit(o, B, H, party, r):
    """B: dict(poly, main, floors, gopt, clad?, seed, tiers?)"""
    P = ccw(B['poly']); st = STY[B['main']]; mi = TX[B['main']]; fw, fh = TI[mi]['w'], TI[mi]['h']; g = B.get('ground') or st[0][r.integers(len(st[0]))]; gi = TX[g]; gw, gh = TI[gi]['w'], TI[gi]['h']; hs = H(P[:, 0], P[:, 1]); y0 = B.get('y0') or float(np.mean(hs)) + 0.15
    r.integers(NTINT[B['main']]); r.uniform(0.93, 1.05); seed = B['seed']; q_ = np.random.default_rng(int(seed * 1e9) + 17)      # its own dice: the layout of the city does not hang on the paint
    k_ = q_.random(); jit = q_.uniform(0.84, 1.08); opt = B.get('clad') or st[1][q_.integers(len(st[1]))]; tint = clad(opt, k_, jit); bo = st[2][q_.integers(len(st[2]))] if st[2] else None; btint = clad(bo, k_, jit) if bo else (tint[0], tint[1] * 0.92); gst = clad(('stone', LIMES), k_, jit); found = clad(('soiled', ['#625f58', '#6b665c', '#57554f']), k_)
    bl = TX['render_blank']; trim = Mat(st[3], 0.75, 0, 'stone' if st[4] in ('classic', 'deco', 'eave') else ('galv' if st[4] in ('metal', 'glass') else 'concrete')); ya = y0 - 0.15
    n = len(P); E = [(P[i], P[(i + 1) % n]) for i in range(n)]; fronts = []
    kinds = [party(a, b) for a, b in E]                   # 'street', 'rear' or 'party'
    base = float(hs.min()) - 1.6
    B['y0'] = y0; B['gh'] = gh
    bays = []; ways = {}; low = 'shutter_plain' if B['main'] in ('stucco_shutter', 'panel_block', 'factory_steel', 'metal_highwin') else ('brick_entry' if B['main'] in ('brick_sash', 'brick_loft', 'brick_arch', 'brick_grey_modern') else 'stone_base')
    for ei, ((a, b), k) in enumerate(zip(E, kinds)):
        L_ = np.hypot(*(b - a))
        if L_ < 0.2: continue
        nor = np.array([(b - a)[1], -(b - a)[0]]) / L_
        if k != 'street' or L_ < gw * 0.55: wall(o.facade, a, b, base, y0, TX['render_blank'], max(L_ / 3.2, 0.2), 0, (y0 - base) / 3.2, found, seed, ya); wall(o.facade, a, b, y0, y0 + gh, bl, max(1, round(L_ / 3.2)) if L_ > 1.6 else L_ / 3.2, 0, gh / 3.3, btint, seed, ya); continue
        nb = max(1, int(round(L_ / gw))); alt = st[0]
        for q in range(nb):
            v = FR.Bay(a + (b - a) * (q / nb), a + (b - a) * ((q + 1) / nb), nor); lay = gi; v.k = q; v.i = len(bays); v.edge = ei; v.y0 = y0; v.mid = q == nb // 2; v.si = v.awn = v.blade = None; v.first = False; v.kind = None; bays.append(v)
            if q % 3 == 2 and len(alt) > 1 and g not in ('lobby', 'dock_door') and nb > 2 and not (B.get('sign') and v.mid): lay = TX[alt[(alt.index(g) + 1) % len(alt)]] if g in alt else gi
            v.nm = TI[lay]['name']
            if v.nm == 'shutter_mural' and (seed * 91.7 + q * 0.381) % 1.0 < 0.7: v.nm = 'shutter_plain'
            if v.nm in ('shop_glass', 'shop_wood', 'cafe_steel'):
                s = B.get('sign'); v.first = s is not None and v.mid; v.si = s if v.first else f'shop{int(r.integers(0, 41)):02d}'
                if r.random() < 0.42 and v.nm != 'cafe_steel': v.awn = [('#6e302a', '#b3a98f'), ('#2c4640', '#b3a98f'), ('#34465a', '#b0ada2'), ('#8f6632', '#c0b496'), ('#2d2d2b', '#2d2d2b')][r.integers(5)]
                if r.random() < 0.2: v.blade = int(r.integers(8))
                v.kind = 'flat' if v.first and B.get('poi') == 'home' else FR.SIGN[int(v.si[4:])]; v.kind = 'office' if v.kind == 'flat' and not v.first else v.kind; ok = [s_ for s_ in FR.have(v.kind) if s_ != 'lobby']; v.style = FR.TILE[v.nm] if FR.TILE[v.nm] in ok else ok[int(v.si[4:]) % len(ok)]
            elif v.nm == 'lobby' and v.mid: v.kind = 'lobby'; v.style = 'lobby'
    FR.choose(bays, B['poly'], H, r); fr_ = min(max(seed % 1.0, 0.08), 0.92); yt = y0 + gh
    for v in bays:
        a, b, nor = v.A, v.B, v.n; c = (a + b) / 2; yaw = yawof(nor); right = v.R; yf = v.yb if v.room else y0; bw = v.w
        if v.first and not v.room: print('  no room behind', v.si, 'at %.0f %.0f, bay %.2f m:' % (*c, bw), v.why, 'depth of the house %.1f' % (B['poly'].area / max(L_, 1) if False else B['poly'].minimum_rotated_rectangle.length / 2), flush=True)
        if v.nm in ('shop_glass', 'shop_wood', 'cafe_steel') and not v.room and not v.first: v.nm = low; v.si = None
        wall(o.facade, a, b, base, yf, TX['render_blank'], max(bw / 3.2, 0.2), 0, (yf - base) / 3.2, found, seed, ya)
        if v.room:
            w_, h_, holes, stay, sy = FR.CUT[v.style]; lay = TX[FR.NAME[v.style]]; sd = 1 + FR.KINDS.index(v.kind) + fr_; hv = [FR.pic(o.facade, v, q_, lay, yf, yt, tint, sd, ya, v.k) for q_ in holes]; [FR.pic(o.facade, v, q_, lay, yf, yt, tint, sd, ya, v.k) for q_ in stay]
            if yt - yf - h_ > 0.01: wall(o.facade, a, b, yf + h_, yt, bl, bw / 3.2, 0, (yt - yf - h_) / 3.3, tint, seed, ya)
            nm_ = f'{v.kind}_{v.style}'; x0_, x1_, hd_, _ = FR.WAY[v.style]; ways.setdefault(v.edge, []).append((v, x0_ * bw / 5, x1_ * bw / 5, yf, hd_)); FR.inside(o, v, nm_); v.rec = FR.record(o, v, nm_, v.si, hv, '')
        else: wall(o.facade, a, b, y0, yt, TX[v.nm], 1, 0, 1, gst if v.nm == 'stone_base' else tint, 32 + fr_ if v.nm == 'lobby' else (seed if v.si is None else 1 + FR.KINDS.index(v.kind) + fr_), ya, v.k)      # the whole number says which room lies behind the glass; 31 = blinds
        if v.si is not None:
            sy = min(yf + FR.CUT[v.style][4], yt - 0.06 - min(bw * 0.86, 4.6) / 8 * 0.53); off = {'glass': 0.03, 'wood': 0.1, 'steel': 0.05}[v.style]; w = min(bw * 0.86, 4.6)
            p = c + nor * off; atlas(o.atlas, v.si, (p[0], sy, p[1]), (right[0], 0, right[1]), (0, 1, 0), w, w / 8 * 1.05, 0.55); fronts.append((c, nor, v.si, v)); o.lights.append((c[0] + nor[0] * 2.2, c[1] + nor[1] * 2.2, 9.0, [(1.0, 0.82, 0.58), (1.0, 0.90, 0.74), (0.88, 0.95, 1.0)][int(v.si[4:]) % 3], 0.75))
            if v.awn and v.style != 'steel': p = c + nor * 0.02; put(o.trim, rk.get('awning', round(bw * 0.9, 1), *v.awn), (p[0], sy - 0.42, p[1]), yaw)
            if v.blade is not None:
                p = a + nor * 0.75 + (b - a) * 0.02; bn = f'blade{v.blade}'; atlas(o.atlas, bn, (p[0], yt + 1.6, p[1]), (nor[0], 0, nor[1]), (0, 1, 0), 0.8, 3.2, 1.0); atlas(o.atlas, bn, (p[0], yt + 1.6, p[1]), (-nor[0], 0, -nor[1]), (0, 1, 0), 0.8, 3.2, 1.0); m = Mesh(); m.box((-0.05, -1.2, -0.05), (0.05, 0.05, 0.05), 0, rk.BLK); put(o.trim, kit_arrays(m), (p[0] - nor[0] * 0.7, yt + 2.9, p[1] - nor[1] * 0.7), yaw); put(o.trim, kit_arrays(m), (p[0] - nor[0] * 0.7, yt + 0.3, p[1] - nor[1] * 0.7), yaw)
        elif v.nm == 'lobby': (fronts.append((c, nor, None, v)) if v.mid else None); o.lights.append((c[0] + nor[0] * 2.4, c[1] + nor[1] * 2.4, 9.5, (1.0, 0.93, 0.8), 0.70 if v.mid else 0.45))
        elif v.nm in ('brick_entry', 'stone_base'): fronts.append((c, nor, None, v)); o.lights.append((c[0] + nor[0] * 1.4, c[1] + nor[1] * 1.4, 6.5, (1.0, 0.75, 0.45), 0.55))
    B['bays'] = bays
    # belt course over the street level
    ring(o.trim, P, y0 + gh - 0.02, [(0, 0), (0.14, 0.05), (0.14, 0.2), (0.05, 0.28), (0, 0.28)], trim, [k == 'street' for k in kinds])
    y = y0 + gh + (0.22 if st[4] in ('classic', 'deco') else 0); poly = B['poly']; tiers = B.get('tiers') or [(0, B['floors'])]; prev = None
    for ti_, (ins, fl) in enumerate(tiers):
        pl = poly if ins == 0 else poly.buffer(-ins, join_style='mitre')
        if pl.is_empty or pl.area < 40: break
        if pl.geom_type != 'Polygon': pl = max(pl.geoms, key=lambda q: q.area)
        pl = pl.simplify(0.2); Q = ccw(pl); top = y + fl * fh; m = len(Q)
        for i in range(m):
            a, b = Q[i], Q[(i + 1) % m]; L_ = np.hypot(*(b - a)); k = party(a, b) if ins == 0 else 'street'
            if L_ < 0.2: continue
            if k == 'party' or L_ < fw * 0.5: wall(o.facade, a, b, y, top, bl, max(1, round(L_ / 3.2)) if L_ > 1.6 else L_ / 3.2, 0, fl * fh / 3.3, btint, seed, ya)
            else:
                nb = max(1, int(round(L_ / fw))); wall(o.facade, a, b, y, top, mi, nb, 0, fl, tint, seed + ti_ * 0.013, ya); nor = np.array([(b - a)[1], -(b - a)[0]]) / L_; bw = L_ / nb
                if B['main'] == 'hotel_slider' and k == 'street':
                    if nb >= 3 and (seed * 7.3) % 1.0 < 0.6:           # one long balcony per floor
                        A = rk.get('balcony_long', round(L_ - 1.0, 1), nb); c = (a + b) / 2; [put(o.trim, A, (c[0], y + f * fh + 0.05, c[1]), yawof(nor)) for f in range(fl)]
                    else:
                        A, A2 = (rk.get(n_, round(min(bw * 0.7, 3.2), 1)) for n_ in ('balcony', 'balcony_hi'))
                        for f in range(fl):
                            for q in range(nb):
                                t = (q + 0.5 + (0.0595)) / nb; c = a + (b - a) * t; put(o.trim, A if f < 3 else A2, (c[0], y + f * fh + 0.05, c[1]), yawof(nor))
                if B['main'] in ('brick_sash', 'brick_loft', 'brick_arch') and k == 'street' and L_ > 8 and r.random() < 0.3:
                    c = a + (b - a) * ((nb // 2 + 0.5) / nb); A, A2 = rk.get('escape', round(fh, 2)), rk.get('escape_hi', round(fh, 2)); [put(o.trim, A if f < 3 else A2, (c[0] + nor[0] * 0.02, y + f * fh + 0.45, c[1] + nor[1] * 0.02), yawof(nor)) for f in range(fl)]
                if B['main'] == 'limestone_deco' and k == 'street':
                    for f in range(6, fl, 7): ring(o.trim, np.array([a, b]), y + f * fh - 0.12, [(0, 0), (0.22, 0.06), (0.22, 0.2), (0, 0.26)], trim, [True, False])
        cr = {'classic': [(0, -0.75), (0.08, -0.72), (0.1, -0.4), (0.32, -0.3), (0.55, -0.05), (0.6, 0.12), (0, 0.16)], 'metal': [(0, -0.9), (0.12, -0.85), (0.12, -0.3), (0.42, -0.1), (0.42, 0.06), (0, 0.1)], 'eave': [(0, -0.2), (0.6, -0.1), (0.66, 0.02), (0, 0.12)], 'deco': [(0, -1.1), (0.1, -1.0), (0.1, -0.7), (0.18, -0.65), (0.18, -0.3), (0.26, -0.25), (0.26, 0.05), (0, 0.08)], 'plain': [(0, -0.12), (0.1, -0.1), (0.1, 0.05), (0, 0.06)], 'glass': [(0, -0.06), (0.06, -0.05), (0.06, 0.04), (0, 0.05)]}[st[4]]
        ring(o.trim, Q, top, cr, trim); ph = 1.05 if st[4] != 'glass' else 1.3; ring(o.trim, Q, top, [(0, 0.0), (0, ph), (-0.28, ph), (-0.28, 0)], trim, ao=0.9); flat(o.roof, pl.buffer(-0.02, join_style='mitre'), top + 0.02, Mat('#5b5853' if r.random() < 0.6 else '#8a857b', 0.95, 0, 'tar'), 0.85)
        if ti_ == 0 and ways:                               # doorways: the street level is made of single walls
            o.cprism(Q, y0 + gh, top, ph); [FR.shell(o, *e_, base, y0 + gh, ways.get(i, [])) for i, e_ in enumerate(E) if np.hypot(*(e_[1] - e_[0])) > 0.01]
        else: o.cprism(Q, base if ti_ == 0 else y - 0.5, top, ph)
        prev = (pl, top); y = top
    pl, top = prev; tall = B['floors'] > 14; B['top'] = top; rooftop(o, pl, top + 0.02, r, 'old' if st[4] in ('classic', 'metal') else 'new', tall)
    if tall:                                                # mechanical crown, sometimes a spire
        c = pl.centroid; s = math.sqrt(pl.area); cr = pl.buffer(-s * 0.2, join_style='mitre')
        if not cr.is_empty and cr.geom_type == 'Polygon':
            Q = ccw(cr.simplify(0.3)); h = 5.5
            for i in range(len(Q)): a, b = Q[i], Q[(i + 1) % len(Q)]; L_ = np.hypot(*(b - a)); wall(o.facade, a, b, top, top + h, TX['metal_siding'], max(1, round(L_ / 3)), 0, h / 3, (WI['sheet'], srgb('#6d7070')), seed, ya)
            o.cprism(Q, top - 0.2, top + h); flat(o.roof, cr, top + h, rk.TAR); ring(o.trim, Q, top + h, [(0, -0.2), (0.25, -0.1), (0.25, 0.12), (0, 0.15)], trim)
            if B['main'] == 'limestone_deco': put(o.trim, rk.get('tower_crown', round(s * 0.24), 22), (c.x, top + h, c.y), 0.4)
            elif r.random() < 0.6: put(o.trim, rk.get('mast'), (c.x, top + h, c.y), 0)
    elif B.get('billboard'):
        k = max((q for q in range(n) if kinds[q] == 'street'), key=lambda q: np.hypot(*(E[q][1] - E[q][0])), default=None)
        if k is not None and np.hypot(*(E[k][1] - E[k][0])) > 10: a, b = E[k]; d = (b - a) / np.hypot(*(b - a)); nor = np.array([d[1], -d[0]]); c = (a + b) / 2 - nor * 1.6; put(o.trim, rk.get('billboard'), (c[0], top, c[1]), yawof(nor)); p = c + nor * 0.07; atlas(o.atlas, f'bill{r.integers(8)}', (p[0], top + 3.65, p[1]), (-d[0], 0, -d[1]), (0, 1, 0), 9.0, 4.5, 0.7)
    B['fronts'] = fronts; return B

def house(o, c, yaw, w, d, H, r):
    """Detached house: two gabled volumes, porch, garage, chimney."""
    ca, sa = math.cos(yaw), math.sin(yaw); rot = lambda x, z: np.array([c[0] + x * ca + z * sa, c[1] - x * sa + z * ca]); st = int(r.integers(1, 3)); fh = 2.9; seed = r.random(); y0 = float(H(*c)) + 0.45; r.integers(8); q_ = np.random.default_rng(int(seed * 1e9) + 17); col = clad(('boards', HOUSEC), q_.random(), q_.uniform(0.88, 1.06)); ya = y0 - 0.45; roof = Mat(['#4a4542', '#5f4a40', '#3d4448', '#6b5a4b'][r.integers(4)], 0.92, 0, 'shingle'); wh = Mat('#d6d3c9', 0.6, 0, 'grain')
    if r.random() < 0.3: tiles = ('render_blank', 'brick_sash'); col = clad([RED_, MIX_, BUFF_, ('painted', BRICKP)][int(q_.integers(4))], q_.random(), q_.uniform(0.88, 1.06))
    else: tiles = ('clapboard', 'clapboard_window')
    plan = []
    def vol(x0, x1, z0, z1, fl, front, gable, sides=True):
        cs = [rot(x0, z1), rot(x1, z1), rot(x1, z0), rot(x0, z0)]; plan.append(sg.Polygon(cs)); top = y0 + fl * fh                      # front-left, front-right, back-right, back-left
        for i, (a, b) in enumerate(((cs[1], cs[0]), (cs[2], cs[1]), (cs[3], cs[2]), (cs[0], cs[3]))):
            L_ = np.hypot(*(b - a)); nb = max(1, round(L_ / 3.2)); wall(o.facade, a, b, y0 - 1.6, y0, TX['render_blank'], nb, 0, 0.5, (WI['blocks'], srgb('#6f695e')), seed, ya)
            for f in range(fl):
                for q in range(nb):
                    A, B_ = a + (b - a) * q / nb, a + (b - a) * (q + 1) / nb; t = tiles[1] if (i == 0 or (q + i + f) % 2 == 0) else tiles[0]
                    if i == 0 and f == 0 and front: t = front[min(nb - 1 - q, len(front) - 1)] or t
                    wall(o.facade, A, B_, y0 + f * fh, y0 + (f + 1) * fh, TX[t], 1, 0, 1, col, seed, ya, q)
        ov = 0.45; rise = (z1 - z0 if gable == 'x' else x1 - x0) * 0.5 * 0.62; k = 1 / 2.0
        if gable == 'x':                                    # ridge runs along x
            zm = (z0 + z1) / 2; sl = math.hypot(rise, (z1 - z0) / 2); e = ov * rise / ((z1 - z0) / 2); R = [(x0 - ov, zm), (x1 + ov, zm)]; eav = [[(x0 - ov, z1 + ov), (x1 + ov, z1 + ov)], [(x1 + ov, z0 - ov), (x0 - ov, z0 - ov)]]; gb = [((x0, z0), (x0, zm), (x0, z1)), ((x1, z1), (x1, zm), (x1, z0))]
        else: xm = (x0 + x1) / 2; sl = math.hypot(rise, (x1 - x0) / 2); e = ov * rise / ((x1 - x0) / 2); R = [(xm, z0 - ov), (xm, z1 + ov)]; eav = [[(x0 - ov, z0 - ov), (x0 - ov, z1 + ov)], [(x1 + ov, z1 + ov), (x1 + ov, z0 - ov)]]; gb = [((x1, z0), (xm, z0), (x0, z0)), ((x0, z1), (xm, z1), (x1, z1))]
        rr = [(*rot(*R[0]), top + rise), (*rot(*R[1]), top + rise)]
        for q, ev in enumerate(eav):
            a, b = rot(*ev[0]), rot(*ev[1]); r0, r1 = (rr[0], rr[1]) if q == 0 else (rr[1], rr[0]); A3, B3, C3, D3 = np.array([a[0], top - e, a[1]]), np.array([b[0], top - e, b[1]]), np.array([r1[0], r1[2], r1[1]]), np.array([r0[0], r0[2], r0[1]]); N = np.cross(B3 - A3, D3 - A3); N = N / np.linalg.norm(N); N = N if N[1] > 0 else -N; l = np.linalg.norm(B3 - A3); s_ = np.linalg.norm(D3 - A3); up = np.array([0, 0.14, 0])
            for off, nn, mt in ((up, N, roof), (up * 0, -N, wh)): (o.roof if nn[1] > 0 else o.trim).quad(A3 + off, B3 + off, C3 + off, D3 + off, nn, [(0, s_ * k), (l * k, s_ * k), (l * k, 0), (0, 0)], (mt.layer, mt.rough), (*mt.col, 0.95 if nn[1] > 0 else 0.6))
            o.trim.quad(A3, B3, B3 + up, A3 + up, np.array([N[0], 0, N[2]]), [(0, 0), (l, 0), (l, 0.14), (0, 0.14)], (wh.layer, wh.rough), (*wh.col, 1)); o.solid([A3 + up, B3 + up, C3 + up, D3 + up], (0, 1, 0))
            for p, q_ in ((A3, D3), (B3, C3)): nn = np.cross(q_ - p, up); nn = nn / np.linalg.norm(nn); cc = (A3 + B3) / 2 - p; nn = nn if np.dot(nn, cc) < 0 else -nn; o.trim.quad(p, q_, q_ + up * 1.2, p + up * 1.2, nn, [(0, 0), (s_, 0), (s_, 0.2), (0, 0.2)], (wh.layer, wh.rough), (*wh.col, 1))
        for tri in gb:
            p = [rot(*t) for t in tri]; T = np.array([(p[0][0], top, p[0][1]), (p[1][0], top + rise, p[1][1]), (p[2][0], top, p[2][1])]); N = np.cross(T[1] - T[0], T[2] - T[0]); N = N / np.linalg.norm(N); cen = rot((x0 + x1) / 2, (z0 + z1) / 2); N = N if np.dot(N, T[1] - np.array([cen[0], T[1][1], cen[1]])) > 0 else -N; L_ = np.linalg.norm(T[2] - T[0]); o.facade.add(T, N, [(0, 0), (L_ / 6, -rise / fh), (L_ / 3, 0)], (TX[tiles[0]] + 32 * col[0], seed), (*col[1], 0.2), [(0, 1, 2)]); o.solid(T, N, ((0, 1, 2),))
        o.cprism(np.array(cs)[::-1] if sg.Polygon(cs).exterior.is_ccw is False else np.array(cs), y0 - 1.6, top)
    gs = r.random() < 0.65; mw = w - (5.2 if gs else 0); x0 = -w / 2; flip = -1 if r.random() < 0.5 else 1
    if flip < 0: _r = rot; rot = lambda x, z: _r(x, z)
    nb = max(1, round(mw / 3.2)); fr = [None] * nb; fr[nb // 2] = 'house_door'; vol(x0, x0 + mw, -d / 2, d / 2, st, fr, 'x')
    if gs: vol(x0 + mw, w / 2, -d / 2 + 0.5, d / 2 + 0.6, 1, ['house_garage'], 'z')
    if st == 2 and r.random() < 0.5 and mw > 7: vol(x0 + 0.3, x0 + 0.3 + mw * 0.42, d / 2 - 0.5, d / 2 + 1.5, 2, None, 'z')
    p = rot(x0 + mw * 0.8, -d * 0.12); put(o.trim, rk.get('chimney'), (p[0], y0 + st * fh + d * 0.22, p[1]), yaw)
    M = Mesh(); pw = 2.6; px = x0 + (nb // 2 + 0.5) * mw / nb; con = Mat('#99948a', 0.9, 0, 'concrete'); M.box((-pw / 2, -1.7, -0.5), (pw / 2, 0, 0.0), 0, con, skip='zY'); M.box((-0.7, -2.1, -0.5), (0.7, -1.7, -0.15), 0, con, skip='zY'); [M.box((x - 0.07, -1.6, 0), (x + 0.07, -1.46, 2.5), 0, wh, skip='zZ') for x in (-pw / 2 + 0.12, pw / 2 - 0.12)]; M.box((-pw / 2 - 0.15, -1.85, 2.5), (pw / 2 + 0.15, 0.02, 2.62), 0, wh, skip='Y'); M.add([(-pw / 2 - 0.2, -1.95, 2.62), (pw / 2 + 0.2, -1.95, 2.62), (pw / 2 + 0.2, 0, 3.1), (-pw / 2 - 0.2, 0, 3.1)], [(0, 1, 2, 3)], False, roof); [M.box((s * pw / 2 - 0.03, -1.6, 0.85), (s * pw / 2 + 0.03, 0, 0.92), 0, wh, skip='yY') for s in (-1, 1)]; [M.box((s * pw / 2 - 0.02, -1.5 + i * 0.3, 0), (s * pw / 2 + 0.02, -1.46 + i * 0.3, 0.86), 0, wh, skip='zZyY') for s in (-1, 1) for i in range(5)]
    p = rot(px, d / 2 + (0 if True else 0)); put(o.trim, kit_arrays(M), (p[0], y0, p[1]), yaw); o.cbox((*rot(px, d / 2 + 0.85)[:1], y0 - 0.25, rot(px, d / 2 + 0.85)[1]), (pw / 2, 0.25, 0.85), yaw); q = rot(px, d / 2 + 2.4); o.lights.append((q[0], q[1], 4.5, (1.0, 0.8, 0.5), 0.45)); gx = rot((x0 + mw + w / 2) / 2, d / 2 + 0.6) if gs else None
    return dict(door=rot(px, d / 2 + 2.6), garage=gx, y0=y0, plan=shapely.union_all(plan))
