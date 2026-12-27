# ============================================================ terrain, light maps, map images, AI graphs, per-cell binaries (runs inside city.py)
import struct, shutil, detail
BW = os.path.join(ROOT, 'build', 'world'); OUTD = os.path.join(BW, 'cells' if not PART else 'cells_part'); shutil.rmtree(OUTD, ignore_errors=True); os.makedirs(OUTD); MAPD = os.path.join(BW, 'maps' if not PART else 'maps_part'); os.makedirs(MAPD, exist_ok=True)
JO, IO = int(-HALF - Z0) // int(HSTEP), int(HALF - X0) // int(HSTEP)      # the old square of Port Maren: rows JO.., columns ..IO of the height grid; there the land is a file of 3 m squares, beyond it the game builds it from a 6 m grid (see county.gd)
BUILD[:] = [(g_, B) for p, B in BUILD for g_ in geoms(p)]          # a house cut in two by a road or a yard counts as two
def oldcell(ci, cj): return 0 <= ci < 16 and 0 <= cj < 16
GR = 3.0                                                     # country roads follow the 3 m terrain grid exactly
ground(rural if WIN is None else rural.intersection(WIN), 'asphalt_old', 0.05, lanes=True); [ground(F, 'field' if kd != 'orchard' else 'grass', 0.05, a_) for F, kd, a_ in FIELDS]
flush_ground(); print('ground laid', round(time.time() - t0, 1), 's', len(LEVEL), 'levelled sites', flush=True)
RS = rural.difference(zone)
ax = X0 + HSTEP * np.arange(HRES); az = Z0 + HSTEP * np.arange(HRES); GX, GZ = np.meshgrid(ax, az); wet_ = (GX < -1060) & (GZ > -603) & (GZ < 655); HF[wet_] = np.minimum(HF[wet_], -5.2);          # deep water right up to the quay wall
def within(g, step=192):
    """Which grid points lie in g: tile by tile, so that only the ones near an outline are looked at closely"""
    out = np.zeros(GX.shape, bool); shapely.prepare(g)
    for j in range(0, HRES, 64):
        for i in range(0, HRES, 64):
            q = sg.box(ax[i], az[j], ax[min(i + 63, HRES - 1)], az[min(j + 63, HRES - 1)])
            if not g.intersects(q): continue
            if g.contains(q): out[j:j + 64, i:i + 64] = True
            else: h = g.intersection(q.buffer(3)); shapely.prepare(h); out[j:j + 64, i:i + 64] = shapely.contains_xy(h, GX[j:j + 64, i:i + 64], GZ[j:j + 64, i:i + 64])
    return out
OUT_ = (GX > HALF + 0.1) | (GZ < -HALF - 0.1); inz = within(zone.buffer(-0.6)); HT = HF.copy(); HT[inz] -= 0.7
if OLDT:                                                     # roads and fields of the old square; further out they lie on exactly the same planes as the land and need no trench
    RO = RS.intersection(sg.box(-HALF, -HALF, HALF, HALF)); inr = within(RO.buffer(-0.5)) & ~OUT_; HT[inr & ~inz] -= 0.13; HT[within(RO.buffer(-2.7)) & ~inz & ~OUT_] -= 0.27          # shallow near the edge, so that no ditch shows beside the asphalt
    for F, _, _ in FIELDS: HT[within(F.buffer(-0.5)) & ~OUT_] -= 0.12; HT[within(F.buffer(-3.2)) & ~OUT_] -= 0.18
HT[(GX >= -1060) & (GX < -1057) & (GZ > -600) & (GZ < 652)] = -5.2        # the ground behind the wall is covered by the quay itself
HT = LY.coarse(HT); DE_ = desert_at(GX.ravel(), GZ.ravel()).reshape(GX.shape); gy_, gx_ = np.gradient(HF, HSTEP); SL = np.hypot(gx_, gy_); TN = np.stack([-gx_, np.ones_like(gx_), -gy_], -1); TN /= np.linalg.norm(TN, axis=-1, keepdims=True); nA = NZ.fbm(GX / 110, GZ / 110, 4); nB = NZ.fbm(GX / 28 + 7, GZ / 28, 3); d_sea = ndi.distance_transform_edt(HF > 0) * HSTEP
rock_ = smooth(0.62, 1.02, SL + 0.22 * nB); rock_ = np.maximum(rock_, smooth(2.2, 0.4, HF) * ((GZ < -600) | (GX > 1230) | ((GX < -870) & (GZ < 470)))); sand_ = smooth(6.6, 4.8, HF + 0.7 * nB) * ((GZ > 600) & (GX < 1260)) + smooth(0.4, -1.0, HF); sand_ = np.maximum(np.clip(sand_, 0, 1), np.where(OUT_, smooth(5.0, 3.2, HF + 0.7 * nB), 0) + DE_ * (0.72 + 0.5 * nA)); rock_ = np.maximum(rock_, np.where(OUT_, smooth(0.50, 0.85, SL + 0.22 * nB), 0)); sand_ = np.clip(sand_, 0, 1) * (1 - rock_); dry_ = np.clip(DE_ * 1.2 + smooth(-0.02, 0.34, nA + 0.35 * nB) + smooth(150, 330, HF) * 0.7, 0, 1) * (1 - rock_) * (1 - sand_); DRYB = np.where(DE_ > 0.02, 0.22 + 0.78 * np.clip(DE_, 0, 1), 0.0)
if LAND.get('col') is not None:                              # what county_land.py has sown: bare earth takes the place of the sand, and 'dry' (0.02 ... 0.2) tells which way the furrows run
    cu_ = LAND['cult'] & (HF > 5.7) & (DE_ < 0.2); sand_ = np.where(cu_, LAND['soil'] * (1 - rock_), np.where((DE_ < 0.25) & (HF > 7), 0, sand_)); dry_ = np.where(DE_ > 0.3, dry_, np.where(np.isfinite(LAND['dry']), np.nan_to_num(LAND['dry']), dry_) * (1 - rock_) * (1 - sand_)); DRYB = np.where(cu_ | (LAND['ang'] > 0) & (DE_ < 0.02), 0.02 + 0.18 * LAND['ang'], DRYB)
W4 = np.clip(np.stack([1 - rock_ - sand_ - dry_, dry_, rock_, sand_], -1), 0, 1); W4 /= W4.sum(-1, keepdims=True)
class TerrainSurf(Surf): pass
q_in = inz[:-1, :-1] & inz[1:, :-1] & inz[:-1, 1:] & inz[1:, 1:]
def grid_mesh(j0, i0, n, st, HH, mask=None):
    J, I_ = np.meshgrid(np.arange(j0, j0 + n + 1, st), np.arange(i0, i0 + n + 1, st), indexing='ij'); m = J.shape[0]; P = np.stack([ax[I_], HH[J, I_], az[J]], -1).reshape(-1, 3); idx = np.arange(m * m).reshape(m, m); a, b_, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]; ok = np.ones(a.shape, bool) if mask is None else mask; T = np.stack([np.stack([a, b_, c], -1), np.stack([a, c, d], -1)], 2)[ok].reshape(-1, 3); return P, TN[J, I_].reshape(-1, 3), W4[J, I_].reshape(-1, 4), T
TERR = {}; FAR = {}; FAR2 = {}; N_ = 64; HLOW = ndi.minimum_filter(HF, size=9) - 0.75
LANDC = [(ci, cj) for ci in range(NC) for cj in range(CJ0, CJ0 + NC) if HF[(cj - CJ0) * N_:(cj - CJ0 + 1) * N_ + 1, ci * N_:(ci + 1) * N_ + 1].max() >= -5.0 and (WIN is None or WIN.intersects(sg.box(-HALF + ci * CELL, -HALF + cj * CELL, -HALF + (ci + 1) * CELL, -HALF + (cj + 1) * CELL)))]
for ci, cj in LANDC:
        j0, i0 = (cj - CJ0) * N_, ci * N_; hh = HF[j0:j0 + N_ + 1, i0:i0 + N_ + 1]
        if not oldcell(ci, cj):
            P, N3, W, T = grid_mesh(j0, i0, N_, 2, HT); TERR[(ci, cj)] = Surf(); TERR[(ci, cj)].add(P, N3, P[:, [0, 2]] / 2.6, (0, 0), W, T); far_ = np.where(inz, HF - 0.12, HF)      # (only for finding steps; the game makes its own)
            err = max(np.abs((far_[j0:j0 + 65:8, i0:i0 + 65:8][:-1] + far_[j0:j0 + 65:8, i0:i0 + 65:8][1:]) / 2 - far_[j0 + 4:j0 + 65:8, i0:i0 + 65:8]).max(), np.abs((far_[j0:j0 + 65:8, i0:i0 + 65:8][:, :-1] + far_[j0:j0 + 65:8, i0:i0 + 65:8][:, 1:]) / 2 - far_[j0:j0 + 65:8, i0 + 4:i0 + 65:8]).max()); st_ = 4 if err > 2.2 else 8
            P, N3, W, T = grid_mesh(j0, i0, N_, st_, far_); m = N_ // st_ + 1; idx = np.arange(m * m).reshape(m, m); rim_i = np.r_[idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]; Q = P[rim_i]; k = len(rim_i); cen = np.array([-HALF + (ci + 0.5) * CELL, 0, -HALF + (cj + 0.5) * CELL]); NN = Q - cen; NN[:, 1] = 0; NN /= np.linalg.norm(NN, axis=1, keepdims=True); S_ = FAR2.setdefault((ci // 4, (cj - CJ0) // 4), Surf()); no_ = ci + NC * (cj - CJ0)
            uv_ = lambda A: (A[:, [0, 2]] - (X0, Z0)) / SPAN; S_.add(P, N3, uv_(P), (no_, 0), (1, 1, 1, 1), T); Q2 = Q - (0, 7 if st_ == 8 else 9, 0); S_.add(np.vstack([Q, Q2]), np.vstack([NN, NN]), uv_(np.vstack([Q, Q])), (no_, 0), (1, 1, 1, 1), [t for a in range(k) for t in ((a, (a + 1) % k, k + (a + 1) % k), (a, k + (a + 1) % k, k + a))]); continue
        mask = ~q_in[j0:j0 + N_, i0:i0 + N_] & (np.maximum(np.maximum(hh[:-1, :-1], hh[1:, :-1]), np.maximum(hh[:-1, 1:], hh[1:, 1:])) > -7)
        if (~mask).any() and hh.max() > 0:                                   # solid earth under the streets: wherever a joint gapes there is soil behind it, not sky
            st4 = lambda A: A.reshape(N_ // 4, 4, N_ // 4, 4).any((1, 3)); P, N3, W, T = grid_mesh(j0, i0, N_, 4, HLOW, st4(q_in[j0:j0 + N_, i0:i0 + N_])); u = np.unique(T)
            if len(u): re = np.full(len(P), -1); re[u] = np.arange(len(u)); S_ = TERR.setdefault((ci, cj), Surf()); S_.add(P[u], N3[u], P[u][:, [0, 2]] / 2.6, (0, 0), np.tile((0.1, 0.75, 0.15, 0.0), (len(u), 1)), re[T])
        if mask.any():
            P, N3, W, T = grid_mesh(j0, i0, N_, 1, HT, mask); u = np.unique(T); re = np.full(len(P), -1); re[u] = np.arange(len(u)); S_ = TERR.setdefault((ci, cj), Surf()); S_.add(P[u], N3[u], P[u][:, [0, 2]] / 2.6, (0, 0), W[u], re[T]); cell(-HALF + (ci + 0.5) * CELL, -HALF + (cj + 0.5) * CELL).collide(P[u], re[T])
        P, N3, W, T = grid_mesh(j0, i0, N_, 4, np.where(inz, HF - 0.12, HT)); m = N_ // 4 + 1; idx = np.arange(m * m).reshape(m, m); rim_i = np.r_[idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]; S_ = Surf(); S_.add(P, N3, P[:, [0, 2]] / (2 * HALF) + 0.5, (0, 0), (1, 1, 1, 1), T); Q = P[rim_i]; Q2 = Q - (0, 7, 0); k = len(rim_i); cen = np.array([-HALF + (ci + 0.5) * CELL, 0, -HALF + (cj + 0.5) * CELL]); NN = Q - cen; NN[:, 1] = 0; NN /= np.linalg.norm(NN, axis=1, keepdims=True); S_.add(np.vstack([Q, Q2]), np.vstack([NN, NN]), np.vstack([Q, Q])[:, [0, 2]] / (2 * HALF) + 0.5, (0, 0), (1, 1, 1, 1), [t for a in range(k) for t in ((a, (a + 1) % k, k + (a + 1) % k), (a, k + (a + 1) % k, k + a))]); FAR[(ci, cj)] = S_
print('terrain', round(time.time() - t0, 1), 's', len(TERR), flush=True)
# ------------------------------------------------------------ steps between neighbouring pieces of ground get a face
import seams; from multiprocessing import get_context
def facing(S_):
    P, N_a, I = np.vstack(S_.P), np.vstack(S_.N), np.vstack(S_.I); g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); fl = np.einsum('ij,ij->i', g, N_a[I].sum(1)) > 0; I = I.copy(); I[fl] = I[fl][:, [0, 2, 1]]; return P.astype('f4'), I
SEEN = {k: {n: facing(S_) for n, S_ in (('ground', c.ground), ('facade', c.facade), ('roof', c.roof), ('trim', c.trim), ('room', c.room)) if S_ is not None and S_.n} for k, c in cells.items()}
for k, S_ in TERR.items(): SEEN.setdefault(k, {})['terrain'] = facing(S_)
def steps_of(k):
    q = SEEN[k].get('ground')
    if q is None: return k, []
    sc = seams.Scene([v for a in (-1, 0, 1) for b in (-1, 0, 1) for n, v in SEEN.get((k[0] + a, k[1] + b), {}).items() if n != 'terrain' or True]); return k, seams.runs(seams.cracks(*q, sc))
nst = [0, 0.0]; EDGE_ = {i: GL[n] for i, n in enumerate(['concrete', 'concrete', 'granite', 'concrete', 'granite', 'granite', 'dirt', 'dirt', 'dirt', 'sand', 'rock', 'concrete', 'planks', 'dirt', 'granite', 'granite'])}
with get_context('fork').Pool(3) as pool:
    for k, r in pool.imap_unordered(steps_of, [k for k in SEEN if 'ground' in SEEN[k]]):
        c = cells[k]; Lg = np.vstack(c.ground.V)[:, 0]; Ig = SEEN[k]['ground'][1]
        for a, b, t, g, o in r:
            lay = EDGE_[int(Lg[Ig[t][0]]) % 16]; k1 = 1 / GM[lay]; l = float(np.hypot(*(b - a)[[0, 2]])); d = np.array([0, g, 0]); c.ground.quad(a, b, b - d, a - d, o, [(0, 0), (l * k1, 0), (l * k1, g * k1), (0, g * k1)], (lay, 0), (0.8, 0.8, 0.8, 1)); nst[0] += 1; nst[1] += l
            if g > 0.45: c.collide([a, b, b - d, a - d], [(0, 1, 2), (0, 2, 3)] if np.dot(np.cross(b - a, -d), o) < 0 else [(0, 2, 1), (0, 3, 2)])
nsk = 0
for a, c_ in SKIRT:
    l = np.hypot(*(c_ - a)); d = (c_ - a) / max(l, 1e-6); n = np.array([-d[1], d[0]])
    for t0_, t1_ in zip(np.linspace(0, l, int(l / 3) + 2), np.linspace(0, l, int(l / 3) + 2)[1:]):
        p, q = a + d * t0_, a + d * t1_; o_ = (p + q) / 2 + n * 0.5; ya, yb = float(H(*p)) + CURB, float(H(*q)) + CURB; lo = float(LY.sample(HT, *o_))
        if (ya + yb) / 2 - lo > 0.45: cell(*((p + q) / 2)).solid([(p[0], lo - 0.6, p[1]), (q[0], lo - 0.6, q[1]), (q[0], yb, q[1]), (p[0], ya, p[1])], (n[0], 0, n[1])); nsk += 1
print('edges of the town that stand high enough to stop somebody', nsk, flush=True)
del SEEN; print('steps closed', nst[0], round(nst[1]), 'm ', round(time.time() - t0, 1), 's', flush=True)
# ------------------------------------------------------------ maps: the old square at 1.5 m a pixel, the whole county at 3 m
import indoors
L_all = list(lights) + [l for c in [*cells.values(), SHIPO] for l in c.lights]; np.save(os.path.join(BW, 'lights.npy' if not PART else 'lights_part.npy'), np.array([(l[0], l[1], l[2], *l[3], l[4]) for l in L_all], 'f4'))
import lampmap, pickle          # houses and junctions are kept, so that the light can be painted anew without building the towns again: python3 lampmap.py
HPLAN = [(np.array(p.exterior.coords)[:, :2].astype('f4'), float(B.get('top', B.get('y0', 0) + 7)), float(B.get('y0', 0))) for p, B in BUILD]; JUNCT = [tuple(nodes[n_]) for n_ in nodes if len(deg.get(n_, ())) >= 3 and (n_ in ONODE or LY.town_at(*nodes[n_]))]
if not PART: pickle.dump((HPLAN, JUNCT), open(os.path.join(BW, 'houses.pkl'), 'wb')); import tallmap; tallmap.both(HPLAN, os.path.join(BW, 'maps', ''))
GA = [np.asarray(Image.open(os.path.join(ROOT, 'build', 'ground', f'A{i:02d}.png')).convert('RGB').resize((8, 8), Image.BOX)).reshape(-1, 3).mean(0) / 255 for i in range(16)]; DESRT = np.ones((256, 3)); DESRT[7] = DESRT[10] = np.array([1.02, 0.82, 0.66]) ** (1 / 2.2); DESRT[8] = np.array([1.72, 1.50, 1.34]) ** (1 / 2.2); DESRT[9] = np.array([0.97, 0.86, 0.88]) ** (1 / 2.2)      # IRON of world.gdshaderinc, here on sRGB values: what the sun and the iron do to sand and rock in the basin
def patch_(T2, de_):
    """fields and woods on the drawn map: every parcel a little lighter or darker than its neighbour, woods a calm green"""
    c = np.dstack([T2(np.asarray(LAND['col'], 'f4')[..., q]) for q in range(3)]); l = c @ np.array([0.3, 0.55, 0.15]); m = np.median(l); cu = np.clip(T2(np.asarray(LAND['cult'], 'f4')), 0, 1)[..., None]; wo = np.clip(ndi.gaussian_filter(T2(np.asarray(LAND['wood'], 'f4')), 1.5), 0, 1)[..., None]
    k = np.clip((l / max(m, 1e-4)), 0.45, 2.2)[..., None] ** 0.42; warm = np.clip(c[..., 0:1] / np.maximum(c[..., 1:2], 1e-3) - 0.75, -0.3, 0.6); f = k * (1 + warm * np.array([0.42, 0.10, -0.30])); f = 1 + (f - 1) * (0.35 + 0.65 * cu) * (1 - 0.6 * de_)
    return f * (1 - wo) + np.array([0.70, 0.84, 0.78]) * wo
def pictures(x0, z0, span, tag):
    S = 2048; PX_ = S / span; f2 = lambda x, z, k=1: ((x - x0) * PX_ * k, (z - z0) * PX_ * k); q1 = PX_ * 1.5; old_ = tag == ''
    def rast(polys, k=1, mode='L'):
        im = Image.new(mode, (S * k, S * k), 0); d = ImageDraw.Draw(im)
        for g, v in polys:
            for q in geoms(g): d.polygon([f2(*p, k) for p in q.exterior.coords], fill=v); [d.polygon([f2(*p, k) for p in h.coords], fill=0) for h in q.interiors]
        return np.asarray(im)
    al = lampmap.pools(np.array([(l[0], l[1], l[2], *l[3], l[4]) for l in L_all], 'f4'), HPLAN, JUNCT, x0, z0, span, S)
    S1 = int(round(span / 3)); im = Image.new('F', (S1, S1), 0); d = ImageDraw.Draw(im); g1 = lambda x, z: ((x - x0) / 3.0, (z - z0) / 3.0); jo, io = int(round((z0 - Z0) / 3)), int(round((x0 - X0) / 3))
    for p, B in BUILD: d.polygon([g1(*q) for q in p.exterior.coords], fill=float(B.get('top', B.get('y0', 0) + 7)))
    bt = np.asarray(im); h1 = np.maximum(HF[jo:jo + S1, io:io + S1], 0.0).astype('f4'); topo = np.maximum(bt, h1); svf = np.zeros_like(h1); nd = 12
    for a in range(nd):
        an = 2 * math.pi * a / nd; mx = np.zeros_like(h1)
        for st in (1, 2, 3, 4, 6, 8, 11, 15, 21, 30): dx, dz = int(round(math.cos(an) * st)), int(round(math.sin(an) * st)); sh = np.roll(np.roll(topo, -dz, 0), -dx, 1); mx = np.maximum(mx, (sh - h1 - 1.0) / (math.hypot(dx, dz) * 3.0))
        svf += 1 / (1 + np.maximum(mx, 0) ** 2)
    svf /= nd; svf = np.where(bt > 0, np.nan, svf); w = np.isfinite(svf).astype('f4'); v = np.nan_to_num(svf); num, den_ = ndi.gaussian_filter(v, 1.1), ndi.gaussian_filter(w, 1.1); svf = np.where(den_ > 0.02, num / np.maximum(den_, 0.02), 0.75); svf = np.asarray(Image.fromarray(svf.astype('f4')).resize((S, S), Image.BICUBIC)).clip(0, 1).copy()
    for R1 in indoors.ROOMS:
        q_ = np.array([f2(*v) for v in R1['poly']]); a0, a1 = q_.min(0) + 0.5, q_.max(0) - 0.5
        if a0.min() > 0 and a1.max() < S: svf[int(a0[1]):int(a1[1]) + 1, int(a0[0]):int(a1[0]) + 1] = R1['sky']
    tr_ = np.zeros((S, S), 'f4'); md = np.hypot(*np.mgrid[-6:7, -6:7])
    for c in cells.values():
        for k_, l in c.props.items():
            if not k_.startswith('tree'): continue
            for p in l:
                i, j = (int(v_) for v_ in f2(p[0], p[2])); R_ = 2.6 * p[4] * PX_ * (0.8 if 'pine' in k_ or 'spruce' in k_ or 'cypress' in k_ else 1.25); q = 6
                if q <= i < S - q and q <= j < S - q: tr_[j - q:j + q + 1, i - q:i + q + 1] = np.maximum(tr_[j - q:j + q + 1, i - q:i + q + 1], np.clip(1.25 - md / R_, 0, 1))
    svf *= 1 - 0.35 * ndi.gaussian_filter(tr_, 1.2 * q1); lamp = np.dstack([np.clip(al / lampmap.TOP, 0, 1) ** 0.5, svf]); Image.fromarray((lamp * 255 + 0.5).astype('uint8'), 'RGBA').save(MAPD + f'/lamp{tag}.png'); print('lamp map', tag or 1, round(time.time() - t0, 1), 's', len(L_all), 'lights', flush=True)
    u2 = np.clip((np.arange(S) + 0.5) / PX_ / HSTEP + jo, 0, HRES - 1); u1 = np.clip((np.arange(S) + 0.5) / PX_ / HSTEP + io, 0, HRES - 1); MG = np.meshgrid(u2, u1, indexing='ij'); T2 = lambda F: ndi.map_coordinates(F, MG, order=1); W2 = np.dstack([T2(W4[..., q]) for q in range(4)]); de_ = T2(DE_)[..., None]; sat = sum(W2[..., q, None] * GA[l] * (1 if q < 2 else 1 - de_ + de_ * DESRT[l]) for q, l in enumerate((6, 7, 10, 9)))
    if LAND.get('col') is not None: al_ = T2(LAND['alp'])[..., None]; sat = sat * (1 - al_) + np.dstack([T2(LAND['col'][..., q]) for q in range(3)]) * al_
    lay_im = Image.new('L', (S * 2, S * 2), 255); d = ImageDraw.Draw(lay_im)
    for (ci, cj), c in cells.items():
        a = None if old_ and not oldcell(ci, cj) else c.ground.arrays()
        if a is None: continue
        P, I_, L_, up = a['P'], a['I'], a['V'][:, 0], a['N'][:, 1]
        rim_ = (L_[I_[:, 0]] < 16) & (a['C'][I_][:, :, 3].min(1) < 0.996)      # borders of bare earth: there the land shows its own colour
        for t in I_[(up[I_[:, 0]] > 0.5) & ~rim_]: d.polygon([f2(P[q, 0], P[q, 2], 2) for q in t], fill=int(L_[t[0]]) % 16)
    Ls = np.asarray(lay_im); lut = np.array(GA + [np.zeros(3)] * 240); cc = lut[Ls]; m2 = (Ls < 255).astype('f4')[..., None]; box = lambda A: (A[::2, ::2] + A[1::2, ::2] + A[::2, 1::2] + A[1::2, 1::2]) / 4; cc, m2 = box(cc * np.where(np.isin(Ls, (7, 8, 9, 10))[..., None], 1 - np.repeat(np.repeat(de_, 2, 0), 2, 1) * (1 - DESRT[Ls]), 1.0) * m2), box(m2); sat = sat * (1 - m2) + cc; nz2 = NZ.fbm(*[g / 9 / q1 for g in np.meshgrid(np.arange(S), np.arange(S))], 3); sat *= (1 + 0.07 * nz2)[..., None]; sat = sat * (1 - tr_[..., None] * 0.9) + tr_[..., None] * 0.9 * np.array([0.17, 0.235, 0.115]) * (1 + 0.25 * nz2[..., None]); hp = T2(HF); sat = np.where((hp < 0.2)[..., None], sat * np.array([0.55, 0.68, 0.7]), sat); Image.fromarray((np.clip(sat, 0, 1) * 255 + 0.5).astype('uint8')).save(MAPD + f'/sat{tag}.png')
    gm = rast([(g_ if old_ else g_.buffer(-1.4), int(255 * k)) for g_, k in LAWN]); tg = np.clip(W2[..., 0] + 0.75 * W2[..., 1], 0, 1) * (hp > 2.6) * (1 - 0.75 * de_[..., 0]); zm = rast([(zone, 255)]) > 0; rm = rast([(RS.buffer(0.9), 255)] + [(F.buffer(1), 255) for F, k, _ in FIELDS if k != 'orchard'], 4).reshape(S, 4, S, 4).max((1, 3)) > 0; dens = np.where(zm, gm / 255.0, np.where(rm, 0, tg)); dens = np.where(rast([(sg.Point(v_[0], v_[1]).buffer({'farm': 14, 'quarry': 50, 'light': 6, 'lookout': 16}[k]), 255) for k, v_ in PADS.items()] + [(q, 255) for q in BARE]) > 0, dens * 0.12, dens); solidm = rast([(p, 255) for p, _ in BUILD]) > 0; dens[solidm] = 0; kind_ = np.where(zm, 0.0, np.clip(W2[..., 1] + 0.25, 0, 1)); low_ = zm * 1.0
    if LAND.get('col') is not None: ne_ = lambda A: A[np.clip(MG[0] + 0.5, 0, HRES - 1).astype(int), np.clip(MG[1] + 0.5, 0, HRES - 1).astype(int)]; cu_ = ne_(LAND['cult']) & ~zm & ~rm; dens = np.where(cu_, np.nan_to_num(ne_(LAND['dens'])) * (dens > 0.05), dens * np.where(zm, 1, 1 - 0.6 * ne_(LAND['wood']))); low_ = np.where(cu_, ne_(LAND['short']), low_); kind_ = np.where(cu_, np.nan_to_num(ne_(LAND['dry'])), kind_)
    near_ = ndi.distance_transform_edt(dens < 0.06, return_distances=False, return_indices=True); low_, kind_ = low_[tuple(near_)], kind_[tuple(near_)]      # where nothing grows the other two channels follow the nearest grass: the packer (blocks of 4 x 4) can then keep 'nothing' and 'something' apart
    Image.fromarray((np.dstack([dens, low_, kind_]) * 255).astype('uint8')).save(MAPD + f'/grass{tag}.png')
    # stylised map for the phone and minimap
    K = 2; im = Image.new('RGB', (S * K, S * K), (52, 78, 92)); d = ImageDraw.Draw(im); pg = lambda g, col: [(d.polygon([f2(*p, K) for p in q.exterior.coords], fill=col)) for q in geoms(g)]; GRN, HSE = ('suburb', 'villas', 'village', 'close', 'ranch'), ('house',)
    land_px = np.asarray(Image.fromarray(((hp > 0.0) * 255).astype('uint8')).resize((S * K, S * K), Image.BICUBIC)) > 127; base = np.asarray(im).copy(); sh_ = np.clip(1 + 0.55 * (T2(gx_) + T2(gy_)), 0.72, 1.25); hil = (np.array([98, 108, 86]) * (1 - de_) + np.array([134, 112, 82]) * de_) * sh_[..., None]; hil = hil * patch_(T2, de_) if LAND.get('col') is not None else hil; hil = np.asarray(Image.fromarray(np.clip(hil, 0, 255).astype('uint8')).resize((S * K, S * K), Image.BICUBIC)); base[land_px] = hil[land_px]; im = Image.fromarray(base); d = ImageDraw.Draw(im); pg(zone, (74, 76, 78))
    for g in geoms(R) + geoms(RS): d.polygon([f2(*p, K) for p in g.exterior.coords], fill=(196, 194, 186)); [d.polygon([f2(*p, K) for p in h.coords], fill=(92, 93, 92)) for h in g.interiors]
    # the land between country roads is a hole in the road net, not town
    for g in geoms(RS):
        for h in g.interiors:
            m_ = Image.new('L', (S * K, S * K), 0); ImageDraw.Draw(m_).polygon([f2(*p, K) for p in h.coords], fill=255); im.paste(Image.fromarray(base), (0, 0), m_)
    d = ImageDraw.Draw(im); pg(zone, (74, 76, 78)); [d.polygon([f2(*p, K) for p in g.exterior.coords], fill=(196, 194, 186)) for g in geoms(R)]; [d.line([f2(*p, K) for p in e['pts']], fill=(196, 194, 186), width=max(int(e['hw'] * 2 * PX_ * K), 3)) for e in edges if e['rural']]
    if OLDT: pg(land.intersection(sg.box(-560, 700, 1280, 1100)).difference(zone), (150, 138, 108))
    [pg(b['poly'], (92, 93, 92) if b['dist'] not in GRN else (94, 102, 86)) for b in blocks]; [pg(q, (84, 108, 78)) for q, _ in LAWN if q.area > 250]
    if OLDT: pg(parkP, (78, 112, 74)); pg(pond, (60, 92, 108)); [d.line([f2(*q, K) for q in p_], fill=(150, 146, 130), width=max(int(3 * PX_ * K), 1)) for p_ in paths]
    [pg(p, (124, 122, 116) if B['main'] not in HSE else (120, 112, 102)) for p, B in BUILD]
    for e in edges:
        if e['cls'] in ('blvd', 'ave', 'trunk'): d.line([f2(*p, K) for p in e['pts']], fill=(226, 214, 176), width=max(int(e['hw'] * 1.5 * PX_ * K), 3))
    if OLDT: d.line([f2(*p, K) for p in XP], fill=(232, 160, 78), width=int(17 * PX_ * K)); d.rectangle([*f2(PX - 9, PZ, K), *f2(PX + 9, PZ + 205, K)], fill=(170, 150, 116)); d.rectangle([*f2(PX - 22, PZ + 161, K), *f2(PX + 22, PZ + 205, K)], fill=(170, 150, 116))
    im.resize((S, S), Image.LANCZOS).save(MAPD + f'/map{tag}.png'); print('map images', tag or 1, round(time.time() - t0, 1), 's', flush=True)
if OLDT: pictures(-HALF, -HALF, 2 * HALF, '')
if COUNTY: pictures(X0, Z0, SPAN, '2')
HF[JO:, :IO + 1].astype('<f4').tofile(MAPD + '/height.f32'); HT[JO:, :IO + 1].astype('<f4').tofile(MAPD + '/height_t.f32')
# the land outside the old square: heights every 6 m, how far it lies below the pavements inside a town, what it is made of
HF[::2, ::2].astype('<f4').tofile(MAPD + '/county_h.f32'); np.clip((HF - HT)[::2, ::2] * 100 + 0.5, 0, 255).astype('u1').tofile(MAPD + '/county_low.u8'); W6 = W4[::2, ::2] * 255; (W6 + 0.5).astype('u1').tofile(MAPD + '/county_w.u8')
(np.clip(DRYB[::2, ::2], 0, 1) * 255 + 0.5).astype('u1').tofile(MAPD + '/county_dry.u8'); HSH = HF.copy()
if True:                                                     # in front of a harbour wall the water is deep at once: without this the sea shader takes the slope of the height field for a beach and paints surf ten metres wide
    xs_, zs_ = np.meshgrid(X0 + np.arange(HRES) * HSTEP, Z0 + np.arange(HRES) * HSTEP); low_ = HF < 9.0; inl_ = np.ones(HF.shape, bool); shapely.prepare(land); inl_[low_] = shapely.contains_xy(land, xs_[low_], zs_[low_]); twn_ = zone.buffer(8); shapely.prepare(twn_); nearw_ = ndi.binary_dilation(~inl_, iterations=3) & inl_; wal_ = np.zeros(HF.shape, bool); wal_[nearw_] = shapely.contains_xy(twn_, xs_[nearw_], zs_[nearw_])
    d_, ij_ = ndi.distance_transform_edt(~inl_, return_indices=True); q_ = ~inl_ & (d_ < 34) & wal_[tuple(ij_)] & (ndi.maximum_filter(HF, 5)[tuple(ij_)] > 1.8); HSH[q_] = np.minimum(HSH[q_], -5.0); print('water in front of harbour walls', int(q_.sum() * HSTEP * HSTEP), 'm2', flush=True)
Image.fromarray((np.clip((HSH[::2, ::2][:1024, :1024] + 6) / 8, 0, 1) * 255 + 0.5).astype('uint8')).save(MAPD + '/shore2.png'); o_ = int(round((-1536 - Z0) / HSTEP)); Image.fromarray((np.clip((HSH[o_:o_ + 1024, :1024] + 6) / 8, 0, 1) * 255 + 0.5).astype('uint8')).save(MAPD + '/shore.png')
import occlude; _ov, _oi = occlude.build(list(cells.values()), HF, X0, Z0, HSTEP); _ov.tofile(MAPD + '/occ_v.f32'); _oi.tofile(MAPD + '/occ_i.i32')
_ld = [[int(HF[j * 64:j * 64 + 65, i * 64:i * 64 + 65].max() > -5.0) for i in range(NC)] for j in range(NC)]; np.array(_ld, 'u1').tofile(MAPD + '/county_land.u8')
# ------------------------------------------------------------ traffic lanes
LANES = []; into = {}; outof = {}
def ypt(e, p, q): return float(deck(*p)) if e['elev'] is not None else float(H(*q))          # p = on the middle of the road, q = in the lane
for e in TE + NE:
    n_ = e['lanes']; L_ = float(np.hypot(*np.diff(e['pts'], axis=0).T).sum()); ta = trims.get((e['id'], 0), 0); tb = trims.get((e['id'], 1), 0); ta = min(ta + 4.6, L_ * 0.42) if ta > 2.5 else ta; tb = min(tb + 4.6, L_ * 0.42) if tb > 2.5 else tb; S_ = np.linspace(ta, L_ - tb, max(2, int(math.ceil((L_ - ta - tb) / 7.0)) + 1))
    for dr_ in (1, -1):
        for ln in range(n_):
            off = {'st': 1.95, 'lane': 1.9, 'rural': 2.15, 'ramp': 0}.get(e['cls'], e['med'] + 0.35 + e['lw'] * (ln + 0.5)); pts = []
            for s in (S_ if dr_ > 0 else S_[::-1]): p, v = along(e, s); r_ = np.array([-v[1], v[0]]) * dr_; q = p + r_ * off; pts.append((q[0], ypt(e, p, q), q[1]))
            k = len(LANES); nt, nf = (e['b'], e['a']) if dr_ > 0 else (e['a'], e['b']); LANES.append(dict(p=np.array(pts), e=e['id'], ln=ln, nl=n_, v=e['v'], to=nt, frm=nf, cls=e['cls'])); into.setdefault(nt, []).append(k); outof.setdefault(nf, []).append(k)
TURN = []
def dirs(P, end): d_ = P[-1] - P[-2] if end else P[1] - P[0]; d_ = d_[[0, 2]]; return d_ / max(np.hypot(*d_), 1e-6)
for n, inn in into.items():
    for a in inn:
        A = LANES[a]; da = dirs(A['p'], 1); A['next'] = []; opts = [b_ for b_ in outof.get(n, []) if LANES[b_]['e'] != A['e']] or outof.get(n, [])
        for b_ in opts:
            B = LANES[b_]; db = dirs(B['p'], 0); cr = da[0] * db[1] - da[1] * db[0]; dt_ = da @ db; kind = 0 if dt_ > 0.75 else (1 if cr > 0 else 2) if dt_ > -0.85 else 3        # + = right in x/z with z down
            if kind == 0 and A['nl'] == B['nl'] and A['ln'] != B['ln']: continue
            if kind == 0 and A['nl'] > B['nl'] and A['ln'] == 0 and B['nl'] == 1 and len(opts) > 2: pass
            if kind == 1 and (A['ln'] != A['nl'] - 1 or B['ln'] != B['nl'] - 1): continue
            if kind == 2 and (A['ln'] != 0 or B['ln'] != 0): continue
            if kind == 3 and len(opts) > 1: continue
            p0, p1 = A['p'][-1], B['p'][0]; D_ = np.linalg.norm(p1 - p0); m = max(3, int(D_ / 2.5) + 1); t = np.linspace(0, 1, m)[:, None]; k = D_ * (0.55 if kind in (1, 2) else 0.33); c0, c1 = p0 + np.array([da[0], 0, da[1]]) * k, p1 - np.array([db[0], 0, db[1]]) * k; Q = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c0 + 3 * (1 - t) * t ** 2 * c1 + t ** 3 * p1; Q[1:-1, 1] = H(Q[1:-1, 0], Q[1:-1, 2]); A['next'].append((b_, kind, len(TURN))); TURN.append(Q)
nosink = sum(1 for l in LANES if not l.get('next')); nid_ = {n: i for i, n in enumerate(nodes)}
# whatever stands on a lane or in the sweep of a turn has to go
_ln = np.vstack([l['p'][:-1] * (1 - t) + l['p'][1:] * t for l in LANES for t in (0, .2, .4, .6, .8)] + TURN); _lk = cKDTree(_ln[:, [0, 2]]); _off = []
for c_ in cells.values():
    for k_, L in c_.props.items():
        if not k_.startswith(('tree', 'lamp', 'sign', 'pole', 'bench', 'hydrant', 'bin', 'planter', 'bollard')): continue
        keep = []
        for q in L:
            d_, i_ = _lk.query((q[0], q[2])); (keep if d_ > 1.25 or abs(_ln[i_][1] - q[1]) > 2.0 else _off).append(q if d_ > 1.25 or abs(_ln[i_][1] - q[1]) > 2.0 else (k_, round(q[0]), round(q[2])))
        L[:] = keep
print('taken off the lanes:', _off)
_dk = cKDTree(np.array([c for c, _ in DOORS] or [(9e9, 9e9)])); _dn = np.array([n for _, n in DOORS]); _off = []
for c_ in cells.values():
    for k_, L in c_.props.items():
        if not k_.startswith(('aboard', 'bin', 'bench', 'box', 'cafe', 'crate', 'plant', 'pot', 'pole', 'tree', 'hydrant', 'trash', 'scooter', 'milk', 'wheelie', 'news', 'vending', 'mail', 'bollard', 'barrel', 'pallet', 'trolley', 'sign', 'util', 'phone', 'park', 'bike')): continue
        keep = []
        for q in L:
            hit = False
            for i_ in _dk.query_ball_point((q[0], q[2]), 2.0): v_ = np.array([q[0], q[2]]) - _dk.data[i_]; hit |= -0.2 < v_ @ _dn[i_] < 1.7 and abs(v_ @ np.array([_dn[i_][1], -_dn[i_][0]])) < 0.95
            (_off if hit else keep).append((k_, round(q[0]), round(q[2])) if hit else q)
        L[:] = keep
print('taken out of doorways:', _off)
# ------------------------------------------------------------ pavements
PN = []; PE = []; rings = []
def padd(p, y): PN.append((float(p[0]), float(y), float(p[1]))); return len(PN) - 1
def roundring(R, step=7.0, dev=0.18):
    """Points along a ring at most a step apart, closer round the corners, so that no straight piece cuts through the corner of a house."""
    D_ = LY.resample(R, 0.5)[:-1]; n_ = len(D_); k = int(step / 0.5); out = []; i = 0
    while i < n_:
        out.append(D_[i]); j = i + 1
        while j < min(i + k, n_):
            a, b = D_[i], D_[(j + 1) % n_]; d = b - a; l = np.hypot(*d); q = D_[i + 1:j + 1] - a
            if l > 1e-6 and np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]).max() / l > dev: break
            j += 1
        i = j
    return np.array(out)
for b in blocks:
    p = b['poly'].difference(ramp).buffer(0); sw = b.get('sw', 3)
    for g in geoms(p.buffer(-sw * 0.58)):
        C = roundring(np.array(g.simplify(0.15).exterior.coords))
        if len(C) < 4: continue
        ids = [padd(c, hy(*c)) for c in C]; PE += [(ids[i], ids[(i + 1) % len(ids)], 0, 0) for i in range(len(ids))]
if OLDT:
    FC_ = np.array(lp(0, -0.12), float); RG_ = [padd(c, hy(*c)) for c in [FC_ + 6.8 * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]]; PE += [(RG_[i], RG_[(i + 1) % 14], 0, 0) for i in range(14)]      # round the fountain, not through it
    for p_ in paths:
        C = [np.asarray(c, float) for c in LY.resample(np.asarray(p_), 6.0) if parkP.contains(sg.Point(c))]; run_ = []
        for c in C + [None]:
            if c is not None and np.hypot(*(c - FC_)) > 9.6: run_.append(padd(c, hy(*c))); continue
            if run_:
                PE += [(a, d, 0, 0) for a, d in zip(run_, run_[1:])]
                for e_ in {run_[0], run_[-1]}:
                    q_ = np.array(PN[e_])[[0, 2]]
                    if np.hypot(*(q_ - FC_)) < 17: PE.append((e_, min(RG_, key=lambda i: np.hypot(*(np.array(PN[i])[[0, 2]] - q_))), 0, 0))
            run_ = []
    ids = [padd((PX + (5.5 if i % 2 else -5.5), PZ + 4 + i * 9.0), py_) for i in range(22)]; PE += [(a, c, 0, 0) for a, c in zip(ids, ids[1:])]; KT = cKDTree(np.array(PN)[:, [0, 2]]); base_n = len(PN)
    for x in (ids[0],): d_, i_ = KT.query(np.array(PN[x])[[0, 2]], k=8); [PE.append((x, int(q), 0, 0)) for q in i_ if q < ids[0]][:2]
if COUNTY and YARDW:                                          # ways through squares, yards and churchyards, tied to the pavement at both ends
    K0_ = cKDTree(np.array(PN)[:, [0, 2]])
    for w_ in YARDW:
        C = np.array([np.asarray(q, float)[:2] for q in w_]); C = C[np.r_[True, np.hypot(*np.diff(C, axis=0).T) > 0.05]]
        if len(C) < 2: continue
        o_ = [C[0]]
        for a_, c_ in zip(C, C[1:]): n_ = max(1, int(math.ceil(np.hypot(*(c_ - a_)) / 7.0))); o_ += [a_ + (c_ - a_) * (q + 1) / n_ for q in range(n_)]
        ids = [padd(c, hy(*c)) for c in o_]; PE += [(a_, c_, 0, 0) for a_, c_ in zip(ids, ids[1:])]
        for q in (ids[0], ids[-1]):
            d_, i_ = K0_.query(np.array(PN[q])[[0, 2]])
            if d_ < 9.0: PE.append((q, int(i_), 0, 0))
if not len(PN): PN.append((X0 + 5.0, 0.0, Z0 + 5.0)); PN.append((X0 + 5.0, 0.0, Z0 + 9.0)); PE.append((0, 1, 0, 0))      # (a test window without a single pavement)
KT = cKDTree(np.array(PN)[:, [0, 2]])
for n, L_ in deg.items():
    if len(L_) < 3 or not isinstance(n, tuple): continue
    for i in L_:
        e = E[i]
        if e['elev'] is not None or e['rural'] or 'len' not in e: continue
        end = 0 if e['a'] == n else 1; s = trims[(i, end)] + 2.0; p, v = along(e, s if end == 0 else e.get('len', 50) - s); r_ = np.array([-v[1], v[0]]); q = []
        for sg_ in (-1, 1): d_, k = KT.query(p + r_ * sg_ * (e['hw'] + 1.4)); q.append(int(k) if d_ < 7 else -1)
        if min(q) >= 0 and q[0] != q[1]: ax2 = 0 if abs(v[1]) > abs(v[0]) else 1; PE.append((q[0], q[1], 1, (sig[n] + 100 * ax2) if n in sig else -1))
DU = {}                                                     # merge duplicate park/pavement joints
Pn = np.array(PN); pr2 = cKDTree(Pn[:, [0, 2]]).query_pairs(2.6); PE += [(a, c, 0, 0) for a, c in pr2]
# ---- nobody walks through a wall: points inside a house step out of it, blocked stretches go round the obstacle or are dropped
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
_ho = [q for q, _ in BUILD]; _ht = shapely.STRtree(_ho); _cp = [np.vstack(c.cp)[np.vstack(c.ci)].reshape(-1, 3) for c in cells.values() if c.cp]; _cp = np.vstack(_cp); _R = RayMeshIntersector(trimesh.Trimesh(_cp, np.arange(len(_cp)).reshape(-1, 3), process=False, validate=False)); _in = 0
def inside_(p): g_ = sg.Point(p[0], p[1]); return next((int(i) for i in _ht.query(g_) if _ho[i].buffer(0.3).contains(g_)), -1)
for k in range(len(PN)):
    i = inside_((PN[k][0], PN[k][2]))
    if i >= 0: e_ = _ho[i].buffer(0.75, join_style='mitre').exterior; q = e_.interpolate(e_.project(sg.Point(PN[k][0], PN[k][2]))); PN[k] = (q.x, PN[k][1], q.y); _in += 1
def hits(A, B):                                              # first wall between points A and B (n x 3), looked at from both ends and at three heights
    out = {}
    for h_ in (0.55, 1.0, 1.5):
        for P0, P1 in ((A, B), (B, A)):
            D_ = P1 - P0; L_ = np.linalg.norm(D_, axis=1); ii = np.flatnonzero(L_ > 0.05)
            if not len(ii): continue
            loc, ir, _t = _R.intersects_location(P0[ii] + (0, h_, 0), D_[ii] / L_[ii, None], multiple_hits=False); w = np.linalg.norm(loc - P0[ii][ir] - (0, h_, 0), axis=1) < L_[ii][ir]
            for q_, l_ in zip(ii[ir[w]], loc[w]): out.setdefault(int(q_), l_)
    return out
_pn = np.array(PN); _bl = hits(_pn[[q[0] for q in PE]], _pn[[q[1] for q in PE]]); _drop = set(); _round = 0; _new = []
for k, at in _bl.items():
    a, b_, f_, ph = PE[k]; A_, B_ = _pn[a], _pn[b_]; d_ = (B_ - A_)[[0, 2]]; l_ = np.hypot(*d_); t_ = np.array([-d_[1], d_[0]]) / max(l_, 1e-6); _drop.add(k); best = None
    for w_ in (0.8, 1.3, 2.0, 2.8, 3.6):
        for sd in (-1, 1):
            for u_ in (at[[0, 2]], (A_ + B_)[[0, 2]] / 2):
                m_ = u_ + t_ * sd * w_
                if best is None and inside_(m_) < 0 and not is_road(*m_):
                    M_ = np.array([[m_[0], hy(*m_), m_[1]]])
                    if not hits(A_[None], M_) and not hits(M_, B_[None]): best = m_
    if best is not None: c_ = padd(best, hy(*best)); _new += [(a, c_, f_, ph), (c_, b_, f_, ph)]; _round += 1
PE = [q for k, q in enumerate(PE) if k not in _drop] + _new; print('pavements: points moved out of houses', _in, 'blocked', len(_bl), 'led round', _round, 'dropped', len(_bl) - _round, flush=True)
print('graphs: lanes', len(LANES), 'turns', len(TURN), 'dead', nosink, 'walk nodes', len(PN), 'walk edges', len(PE), flush=True)
def b64(a, t): import base64; return base64.b64encode(np.asarray(a, t).tobytes()).decode()
lane_pts = np.vstack([l['p'] for l in LANES] or [np.zeros((0, 3))]); lo_ = np.r_[0, np.cumsum([len(l['p']) for l in LANES])]; turn_pts = np.vstack(TURN or [np.zeros((0, 3))]); to_ = np.r_[0, np.cumsum([len(t) for t in TURN])]; nx_ = [(k, *t) for k, l in enumerate(LANES) for t in l.get('next', [])]; no_ = np.zeros(len(LANES) + 1, int)
for t in nx_: no_[t[0] + 1] += 1
CLS = ['blvd', 'ave', 'st', 'lane', 'rural', 'hwy', 'ramp', 'trunk']; names = sorted({e['name'] for e in edges}); json.dump(dict(lane_pts=b64(lane_pts, '<f4'), lane_off=b64(lo_, '<i4'), lane_info=b64([(l['e'], l['ln'], l['nl'], nid_[l['to']], nid_[l['frm']], CLS.index(l['cls']), names.index(E[l['e']]['name']), int(l['v'] * 10)) for l in LANES], '<i4'), next_off=b64(np.cumsum(no_), '<i4'), next=b64([(t[1], t[2], t[3]) for t in nx_], '<i4'), turn_pts=b64(turn_pts, '<f4'), turn_off=b64(to_, '<i4'), node=b64([(*nodes[n], sig.get(n, -1.0)) for n in nodes], '<f4'), names=names, walk=b64(PN, '<f4'), walk_e=b64(PE, '<f4')), open(MAPD + '/graph.json', 'w'))
_pp = np.array([(p[0], p[2]) for c in cells.values() for k_, l in c.props.items() if not k_.startswith(('litter', 'weed', 'leaf', 'paper', 'cone')) for p in l]); _pt = cKDTree(_pp); _n0 = len(PARK)
def _free(p):                                                # no lamp post through a parked car
    q = _pp[_pt.query_ball_point((p[0], p[1]), 2.7)] - np.array((p[0], p[1])); c_, s_ = math.cos(p[2]), math.sin(p[2]); return not len(q) or not np.any((np.abs(q[:, 0] * c_ - q[:, 1] * s_) < 1.12) & (np.abs(q[:, 0] * s_ + q[:, 1] * c_) < 2.55))
PARK = [p for p in PARK if _free(p)]; print('parking spots', _n0, '->', len(PARK), flush=True)
json.dump(dict(movers=[[q[0], *[round(float(v), 3) for v in q[1:]]] for q in globals().get('MOVERS', [])], shops=__import__('fronts').table(cells), manholes=MANH, ladders=LADD, rooms=[[round(min(p[0] for p in r_['poly']), 2), round(min(p[1] for p in r_['poly']), 2), round(max(p[0] for p in r_['poly']), 2), round(max(p[1] for p in r_['poly']), 2), round(r_['y'], 2), round(r_['h'], 2), *r_['col']] for r_ in indoors.ROOMS], poi=POI, park=[[round(p[0], 2), round(float(H(p[0], p[1])) + (0 if is_road(p[0], p[1]) else CURB), 2), round(p[1], 2), round(p[2], 3), p[3]] for p in PARK], floats=FLOATS, houses=[[round(v, 2) for v in h] for h in HOUSES], pumps=PADK, districts=['downtown', 'midtown', 'oldquay', 'beach', 'northside', 'industrial', 'port', 'suburb'], names_st=LY.NAMES_ST, names_ave=LY.NAMES_AVE, sites=[[s_['kind'], s_['name'], round(s_['x'], 1), round(s_['y'], 2), round(s_['z'], 1), round(s_['yaw'], 3), s_['W'], s_['D']] for s_ in SITES]), open(MAPD + '/places.json', 'w'))
# ------------------------------------------------------------ binaries: header json + raw arrays, positions relative to the cell centre
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(LY.__file__)), '..', 'art')); from unfight import settle
def dump(path, surfs, extra=None, org=(0, 0, 0)):
    hd = dict(s={}, x={}); blob = []; off = 0
    def w(a): global _o; nonlocal off; b_ = a.tobytes(); b_ += b'\0' * (-len(b_) % 4); blob.append(b_); r = (off, len(b_)); off += len(b_); return r
    for nm, S_ in surfs.items():
        a = S_.arrays(nm in ('trim', 'roof', 'facade'), nm in ('trim', 'roof', 'ground', 'terrain', 'room')) if S_ is not None else None
        if a is None or not len(a['I']): continue
        up_ = None
        if nm == 'ground':                                     # raised roads throw a shadow, everything lying on the earth does not
            m_ = a['P'][a['I']].mean(1); g_ = lambda v, v0: np.clip(np.round((v - v0) / 3.0).astype(int), 0, HRES - 1); up_ = a['I'][m_[:, 1] - HF[g_(m_[:, 2], Z0), g_(m_[:, 0], X0)] > 1.6]
        a['P'] = (a['P'] - np.asarray(org, 'f4')).astype('<f4')
        if nm in ('trim', 'facade', 'roof', 'room'): a['P'] = settle(a['P'], a['N'], a['I'], 0.0015 if nm == 'room' else 0.005)[0].astype('<f4')      # positions are stored in steps of 3 mm
        for k, q in enumerate(detail.quarters(a) if nm == 'trim' else [a]):
            d = hd['s'][nm + (str(k) if nm == 'trim' else '')] = dict(n=len(q['P']), i=len(q['I']) * 3, P=w(q['P']), N=w(q['N'].astype('<f4')), U=w(q['U'].astype('<f4')), V=w(q['V'].astype('<f4')), C=w(q['C']), I=w(q['I'].astype('<i4')))
            if up_ is not None and len(up_): d['S'] = [w(up_.astype('<i4'))]
            if 'L' in q: d['L'] = [[key, *w(l.astype('<i4'))] for key, l in q['L']]; d['S'] = [w(l.astype('<i4')) for l in q['S']]
    for nm, a in (extra or {}).items(): hd['x'][nm] = [*w(a), list(a.shape)]
    h = json.dumps(hd).encode(); h += b' ' * (-len(h) % 4); open(path, 'wb').write(struct.pack('<4sI', b'SLT1', len(h)) + h + b''.join(blob))
KN = sorted({k for c in cells.values() for k in c.props}); json.dump(KN, open(MAPD + '/kinds.json', 'w')); tot = 0
for (ci, cj) in sorted(set(cells) | set(FAR)):
    c = cells.get((ci, cj)); org = (-HALF + (ci + 0.5) * CELL, 0, -HALF + (cj + 0.5) * CELL); ex = {}
    if c is not None:
        if c.cn: V_, I_ = np.vstack(c.cp), np.vstack(c.ci); a_, b_, c_ = V_[I_[:, 0]], V_[I_[:, 1]], V_[I_[:, 2]]; k = np.linalg.norm(np.cross(b_ - a_, c_ - a_), axis=1) > 1e-4; ex['col'] = (V_[I_[k]].reshape(-1, 3) - np.array(org)).astype('<f4')
        for k_, l in c.props.items(): A = np.array(l, 'f8'); A[:, 0] -= org[0]; A[:, 2] -= org[2]; ex['p:' + k_] = A.astype('<f4')
    dump(f'{OUTD}/c_{ci}_{cj}.bin', dict(facade=c.facade, roof=c.roof, ground=c.ground, decal=c.decal, trim=c.trim, room=c.room, atlas=c.atlas, terrain=TERR.get((ci, cj)) if oldcell(ci, cj) else None, far=FAR.get((ci, cj))) if c is not None else dict(terrain=TERR.get((ci, cj)), far=FAR.get((ci, cj))), ex, org); tot += os.path.getsize(f'{OUTD}/c_{ci}_{cj}.bin')
for (gi, gj), S_ in FAR2.items(): dump(f'{OUTD}/far_{gi}_{gj}.bin', dict(far=S_), None, (X0 + (gi + 0.5) * 4 * CELL, 0, Z0 + (gj + 0.5) * 4 * CELL))
if OLDT: _v, _i = np.vstack(SHIPO.cp), np.vstack(SHIPO.ci); dump(f'{OUTD}/ship.bin', dict(trim=SHIPO.trim, room=SHIPO.room, atlas=SHIPO.atlas), {'col': (_v[_i].reshape(-1, 3) - np.array(SHIP_AT)).astype('<f4'), **{'p:' + k_: (np.array(l, 'f8') - (*SHIP_AT, 0, 0, 0, 0, 0, 0)).astype('<f4') for k_, l in SHIPO.props.items()}}, SHIP_AT)      # a piece of her own: she can go down
print('export', round(time.time() - t0, 1), 's', len(os.listdir(OUTD)), 'cells', round(tot / 1e6, 1), 'MB raw', flush=True)
