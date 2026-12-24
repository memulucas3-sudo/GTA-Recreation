"""Car bodies from design curves. A Shell is a rounded solid given by its plan, section, top line, nose and tail; its four visible faces are cut into
panels (doors, bonnet, glass, lights...) by 2D outlines, triangulated, and lifted back onto the solid with exact surface normals, so reflections stay smooth.
Axes while modelling: l = along the car (front negative), w = out from the centre line, h = up from the road."""
from propkit import *
import shapely, shapely.affinity, shapely.geometry as sg, shapely.ops as so
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from scipy.spatial import Delaunay
from PIL import Image, ImageDraw
import mapbox_earcut as ec
PAINT, PAINT2, KIT, GLASSM, HEAD, TAIL, IND_L, IND_R, REV, PLATE, BEACR, BEACB, SIGNM, IND, BRK = range(15)       # shader material ids (IND resolves to left/right)
BODY, DFL, DFR, DRL, DRR, HOOD, TRUNK, BUMPF, BUMPR, WFL, WFR, WRL, WRR, STEER = range(14)                    # moving parts
def curve(pts, s=0.03):
    p = np.asarray(pts, float); f = PchipInterpolator(p[:, 0], p[:, 1]); x = np.arange(p[0, 0] - 0.4, p[-1, 0] + 0.4, 0.004); y = f(np.clip(x, p[0, 0], p[-1, 0])); d0, d1 = float(f(p[0, 0], 1)), float(f(p[-1, 0], 1))
    y = y + np.where(x < p[0, 0], (x - p[0, 0]) * d0, 0) + np.where(x > p[-1, 0], (x - p[-1, 0]) * d1, 0); y = gaussian_filter1d(y, max(s / 0.004, 0.01), mode='nearest') if s else y; return lambda v: np.interp(v, x, y)
class Shell:
    def __init__(s, plan, sec, top, nose, tail, crown=0.04, sweepf=0.2, sweepr=0.14, r=0.06, p=2.4, bottom=0.2, arches=(), flare=0.018, kf=1.0, kr=1.0, mod=None, modt=None, sexp=2.6, cexp=2.2, smooth=0.03):
        s.plan = curve(plan, 0.05); s.lm, s.lM = plan[0][0], plan[-1][0]; sec = sec if isinstance(sec[0][1], (list, tuple)) else [(0.0, sec)]; s.secl = np.array([a for a, _ in sec]); s.secf = [curve(b, 0.012) for _, b in sec]; s.top = curve(top, smooth); s.nose = curve(nose, 0.012); s.tail = curve(tail, 0.012)
        s.crown = curve(crown) if isinstance(crown, (list, tuple)) else (lambda l: crown); s.swf = curve(sweepf, 0.02) if isinstance(sweepf, (list, tuple)) else (lambda h: sweepf); s.swr = curve(sweepr, 0.02) if isinstance(sweepr, (list, tuple)) else (lambda h: sweepr)
        s.r, s.p, s.arches, s.flare, s.kf, s.kr, s.mod, s.modt, s.sexp, s.cexp = r, p, arches, flare, kf, kr, mod, modt, sexp, cexp; s.wn = float(max(b for _, b in plan)); s.bot = curve(bottom, 0.02) if isinstance(bottom, (list, tuple)) else (lambda l: np.full(np.shape(l), bottom) if np.ndim(l) else bottom)
    def W(s, l, h):
        l, h = np.broadcast_arrays(np.asarray(l, float), np.asarray(h, float)); I = np.stack([f(h) for f in s.secf]); k = len(s.secl)
        if k == 1: ins = I[0]
        else: x = np.interp(l, s.secl, np.arange(k)); i = np.clip(x.astype(int), 0, k - 2); t = x - i; t = t * t * (3 - 2 * t); ins = np.take_along_axis(I, i[None], 0)[0] * (1 - t) + np.take_along_axis(I, i[None] + 1, 0)[0] * t
        v = s.plan(l) - ins
        for (c, hc, R) in s.arches: d = np.hypot(l - c, h - hc); v = v + s.flare * np.exp(-((np.maximum(d - R, 0)) / 0.085) ** 1.6)
        return v + s.mod(l, h) if s.mod else v
    def T(s, l, w): v = s.top(l) - s.crown(l) * (np.abs(w) / s.wn) ** s.cexp; return v + s.modt(l, w) if s.modt else v
    def F(s, w, h): return s.nose(h) + s.swf(h) * (np.abs(w) / s.wn) ** s.sexp
    def R(s, w, h): return s.tail(h) - s.swr(h) * (np.abs(w) / s.wn) ** s.sexp
    def g(s, l, w, h):
        a = np.stack(np.broadcast_arrays(w - s.W(l, h), h - s.T(l, w), (s.F(w, h) - l) * s.kf, (l - s.R(w, h)) * s.kr)); q = np.maximum(a + s.r, 0); v = (q ** s.p).sum(0) ** (1 / s.p) - s.r; return np.where(v > -s.r + 1e-9, v, a.max(0))
    def normal(s, l, w, h, e=0.004):
        n = np.stack([s.g(l + e, w, h) - s.g(l - e, w, h), s.g(l, w + e, h) - s.g(l, w - e, h), s.g(l, w, h + e) - s.g(l, w, h - e)], -1); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    def _bis(s, f, a, b, n=34):                                # f(a) < 0 (inside), f(b) > 0 (outside)
        a, b = np.array(a, float), np.array(b, float)
        for _ in range(n): m = (a + b) / 2; o = f(m) > 0; b = np.where(o, m, b); a = np.where(o, a, m)
        return (a + b) / 2
    def side(s, l, h): l = np.asarray(l, float); return s._bis(lambda w: s.g(l, w, h), np.zeros(np.shape(l)), np.full(np.shape(l), s.wn + 0.4))
    def up(s, l, w): l = np.asarray(l, float); lo = np.minimum(s.top(l) - 0.35, s.top(l) - 0.35); return s._bis(lambda h: s.g(l, w, h), lo, np.full(np.shape(l), 4.5))
    def front(s, w, h): w = np.asarray(w, float); return s._bis(lambda l: s.g(l, w, h), np.full(np.shape(w), s.mid(-1)), np.full(np.shape(w), s.lm - 1.5))
    def rear(s, w, h): w = np.asarray(w, float); return s._bis(lambda l: s.g(l, w, h), np.full(np.shape(w), s.mid(1)), np.full(np.shape(w), s.lM + 1.5))
    def mid(s, q): return (s.lm + s.lM) / 2 + q * 0.02
    def _a(s, other, k): return ((s.r ** s.p - np.maximum(other + s.r, 0) ** s.p).clip(0) / k) ** (1 / s.p) - s.r
    def corner(s, q):
        c = s.r * (3 ** (-1 / s.p) - 1); l = (s.lm if q < 0 else s.lM) * 0.9; w = s.wn * 0.85; h = float(s.top(l))
        for _ in range(300):
            w2 = s.W(l, h) + c; h2 = s.T(l, w2) + c; l2 = s.F(w2, h2) - c / s.kf if q < 0 else s.R(w2, h2) + c / s.kr; w, h, l = (0.5 * w + 0.5 * w2), (0.5 * h + 0.5 * h2), (0.5 * l + 0.5 * l2)
        return float(l), float(w), float(h)
    def seams(s, step):
        """Edges where two faces meet at 45 degrees, sampled near `step`; returns 3D polylines (l, w, h)."""
        cf, cr = s.corner(-1), s.corner(1); n = max(3, int((cr[0] - cf[0]) / step) + 1); l = np.linspace(cf[0], cr[0], n); w = np.full(n, s.wn * 0.9); h = s.top(l)
        for _ in range(200): o = np.maximum((s.F(w, h) - l) * s.kf, (l - s.R(w, h)) * s.kr); a = s._a(o, 2); w = 0.5 * w + 0.5 * (s.W(l, h) + a); h = 0.5 * h + 0.5 * (s.T(l, w) + a)
        ST = np.column_stack([l, w, h]); ST[0], ST[-1] = cf, cr; out = [ST]
        for q, c in ((-1, cf), (1, cr)):
            hb = float(s.bot(c[0])); n = max(3, int((c[2] - hb) / step) + 1); h = np.linspace(hb, c[2], n); w = np.full(n, c[1]); l = np.full(n, c[0])
            for _ in range(200):
                a = s._a(h - s.T(l, w), 2); w = 0.5 * w + 0.5 * (s.W(l, h) + a); l = 0.5 * l + 0.5 * (s.F(w, h) - a / s.kf if q < 0 else s.R(w, h) + a / s.kr)
            E = np.column_stack([l, w, h]); E[-1] = c; out.append(E); n = max(3, int(c[1] / step) + 1); w = np.linspace(0, c[1], n); h = np.full(n, c[2]); l = np.full(n, c[0])
            for _ in range(200):
                a = s._a(w - s.W(l, h), 2); h = 0.5 * h + 0.5 * (s.T(l, w) + a); l = 0.5 * l + 0.5 * (s.F(w, h) - a / s.kf if q < 0 else s.R(w, h) + a / s.kr)
            E = np.column_stack([l, w, h]); E[-1] = c; out.append(E)
        return out                                             # ST, SF, TF, SR, TR
class Canvas:
    """Painted detail for one projection: height (mm), overlay colour, glow and gloss, drawn three times oversize."""
    SS = 3
    def __init__(s, x0, x1, y0, y1, ppm, flipy=True, mir=0.0): s.mir = mir; s.x0, s.x1, s.y0, s.y1, s.k, s.fy = x0, x1, y0, y1, ppm * s.SS, flipy; s.w = int(math.ceil((x1 - x0) * ppm)); s.h = int(math.ceil((y1 - y0) * ppm)); z = (s.w * s.SS, s.h * s.SS); s.H = Image.new('F', z, 0.0); s.C = Image.new('RGBA', z, (0, 0, 0, 0)); s.E = Image.new('L', z, 0); s.G = Image.new('L', z, 0); s.ppm = ppm; s.pos = (0, 0)
    def px(s, P): P = np.asarray(P, float).reshape(-1, 2); return [((x - s.x0) * s.k, ((s.y1 - y) if s.fy else (y - s.y0)) * s.k) for x, y in P]
    def uv(s, a, b): u = (np.asarray(a) - s.x0) * s.ppm + s.pos[0]; v = ((s.y1 - np.asarray(b)) if s.fy else (np.asarray(b) - s.y0)) * s.ppm + s.pos[1]; return np.column_stack([u, v]) / 1024.0
    def line(s, P, w=0.007, d=-5.0, dark=0.75, closed=False, col=None):
        q = s.px(P); q = q + q[:1] if closed else q; t = max(1, int(round(w * s.k))); ImageDraw.Draw(s.H).line(q, fill=d, width=t, joint='curve'); dark and ImageDraw.Draw(s.G).line(q, fill=int(255 * dark), width=t, joint='curve'); col is not None and ImageDraw.Draw(s.C).line(q, fill=rgba(col), width=t, joint='curve'); return s
    def poly(s, P, d=None, col=None, dark=None, glow=None):
        q = s.px(P)
        if d is not None: ImageDraw.Draw(s.H).polygon(q, fill=d)
        if col is not None: ImageDraw.Draw(s.C).polygon(q, fill=rgba(col))
        if dark is not None: ImageDraw.Draw(s.G).polygon(q, fill=int(255 * dark))
        if glow is not None: ImageDraw.Draw(s.E).polygon(q, fill=int(255 * glow))
        return s
    def disc(s, c, r, d=None, col=None, dark=None, glow=None, asp=1.0): a = np.linspace(0, 2 * pi, 40, endpoint=False); return s.poly(np.column_stack([c[0] + r * np.cos(a) * asp, c[1] + r * np.sin(a)]), d, col, dark, glow)
    def bowl(s, c, r, depth=30.0, glow=1.0, chrome='#d5d9da'):
        """Round reflector with a bulb."""
        for k in np.linspace(1, 0.12, 12): sh = 0.35 + 0.65 * (1 - k) ** 0.7; s.disc(c, r * k, -depth * (1 - k * k), tuple(int(255 * sh * v) for v in (0.86, 0.88, 0.9)), 0.0, glow * (1 - k) ** 0.6)
        return s.disc(c, r * 0.24, -depth * 0.4, '#f4f2e6', 0.0, glow)
    def bars(s, x0, x1, y0, y1, n, vert=False, th=0.4, d=8.0, col='#0c0d0e', bar='#3a3d3f'):
        """Grille: dark opening with n raised bars."""
        s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -14.0, col, 0.0)
        for i in range(n):
            t = (i + 0.5) / n; q = 0.5 * th / n
            s.poly([(x0 + (x1 - x0) * (t - q), y0), (x0 + (x1 - x0) * (t + q), y0), (x0 + (x1 - x0) * (t + q), y1), (x0 + (x1 - x0) * (t - q), y1)] if vert else [(x0, y0 + (y1 - y0) * (t - q)), (x1, y0 + (y1 - y0) * (t - q)), (x1, y0 + (y1 - y0) * (t + q)), (x0, y0 + (y1 - y0) * (t + q))], d - 14, bar)
        return s
    def mesh(s, P, pitch=0.022, col='#0b0c0d', wire='#2c2f31'):
        """Honeycomb-like mesh clipped to polygon P."""
        im = Image.new('L', s.C.size, 0); ImageDraw.Draw(im).polygon(s.px(P), fill=255); a = np.asarray(im) > 0; ys, xs = np.nonzero(a)
        if len(xs) == 0: return s
        k = pitch * s.k; u = xs / k; v = ys / k; t = (np.abs(((u + v) % 1) - 0.5) < 0.17) | (np.abs(((u - v) % 1) - 0.5) < 0.17); C = np.asarray(s.C).copy(); H = np.asarray(s.H).copy(); C[ys, xs] = np.where(t[:, None], np.array(rgba(wire)), np.array(rgba(col))); H[ys, xs] = np.where(t, -6.0, -14.0); s.C = Image.fromarray(C); s.H = Image.fromarray(H); return s
    def mirror(s):
        """Fill the strip beyond the centre line with the mirrored paint, so filtering never shows a seam."""
        n = int(round(s.mir * s.k))
        if n <= 0: return s
        for a in 'HCEG':
            A = np.asarray(getattr(s, a)).copy()
            if not s.fy: A[:n] = A[n:2 * n][::-1]
            else: A[:, :n] = A[:, n:2 * n][:, ::-1]
            setattr(s, a, Image.fromarray(A))
        return s
    def finish(s):
        s.mirror(); S = s.SS; dn = lambda a: a.reshape(s.h, S, s.w, S, -1).mean((1, 3)); H = gaussian_filter(np.asarray(s.H).astype('f4'), 1.1); gx = np.gradient(H, axis=1); gy = np.gradient(H, axis=0); k = s.k / 1000.0 * 0.8; gx, gy = np.clip(gx * k, -1.6, 1.6), np.clip(gy * k, -1.6, 1.6); n = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
        B = np.dstack([0.5 - 0.5 * gx * n, 0.5 + 0.5 * gy * n, 1 - np.asarray(s.G) / 255.0, np.asarray(s.E) / 255.0]); C = np.asarray(s.C).astype('f4') / 255; al = C[..., 3:]; c = dn(C[..., :3] * al); a = dn(al); return np.dstack([np.where(a > 1e-3, c / np.maximum(a, 1e-3), 0), a]), dn(B)
def rgba(c):
    if isinstance(c, str): c = tuple(int(c[i:i + 2], 16) for i in range(1, len(c), 2))
    return tuple(int(v) for v in c) + ((255,) if len(c) == 3 else ())
class Region:
    def __init__(s, poly, part=None, mat=None, gap=False, surf='body', gid=0, col=None, rough=None, prio=0, z=0.0): s.poly, s.part, s.mat, s.gap, s.surf, s.gid, s.col, s.rough, s.z = poly, part, mat, gap, surf, gid, col, rough, z
class Patch:
    VIEW = {'S': (0, 2), 'T': (0, 1), 'F': (1, 2), 'R': (1, 2)}
    def __init__(s, sh, view, cv, seam): s.sh, s.view, s.cv, s.regs, s.creases = sh, view, cv, [], []; s.seam = np.asarray(seam); i, j = s.VIEW[view]; s.B2 = s.seam[:, [i, j]]; s.dom = sg.Polygon(s.B2)
    def region(s, poly, **k): poly = poly if hasattr(poly, 'geom_type') else sg.Polygon(poly); r = Region(poly.buffer(0), **k); s.regs.append(r); return r
    def lift(s, Q):
        a, b = Q[:, 0], Q[:, 1]
        if s.view == 'S': return np.column_stack([a, s.sh.side(a, b), b])
        if s.view == 'T': return np.column_stack([a, b, s.sh.up(a, b)])
        return np.column_stack([(s.sh.front if s.view == 'F' else s.sh.rear)(a, b), a, b])
    def lift_all(s, Q):
        """Surface points; vertices on the outline follow the shared 3D seam exactly."""
        P = s.lift(Q); B = s.B2; n = len(B)
        for k, q in enumerate(Q):
            A = B; C = np.roll(B, -1, 0); d = C - A; t = np.clip(((q - A) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); e = np.hypot(*(A + d * t[:, None] - q).T); i = int(np.argmin(e))
            if e[i] < 1e-5 and not (s.view != 'S' and s.seam[i][1] < 1e-6 and s.seam[(i + 1) % n][1] < 1e-6): P[k] = s.seam[i] * (1 - t[i]) + s.seam[(i + 1) % n] * t[i]
        return P
    def mesh(s, step, keep=lambda r: True):
        """-> list of (region or None, 2D points, triangles)."""
        regs = [r for r in s.regs if keep(r)]; D = s.dom.buffer(0); L_ = [sg.LinearRing(s.B2)]
        for r in regs:
            c = r.poly.intersection(D)
            for g in getattr(c, 'geoms', [c]):
                if g.geom_type == 'Polygon' and g.area > 1e-5: L_ += [sg.LineString(g.exterior.coords)] + [sg.LineString(h.coords) for h in g.interiors]
        L_ += [sg.LineString(c).intersection(D) for c in s.creases]; U = shapely.set_precision(so.unary_union(L_), 1e-6); U = so.linemerge(U) if U.geom_type != 'LineString' else U; E = D.exterior; out = []
        for c in getattr(U, 'geoms', [U]):
            if c.length < 1e-6: continue
            m = c.interpolate(0.5, True)
            if E.distance(m) < 1e-5 and E.distance(c.interpolate(0.21, True)) < 1e-5: out.append(c); continue
            C = np.asarray(c.coords); keepi = [0]
            for i in range(1, len(C) - 1):
                u, v = C[i] - C[i - 1], C[i + 1] - C[i]; an = abs(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v))
                if an > 0.42: keepi.append(i)
            keepi.append(len(C) - 1); P = [C[0]]
            for i, j in zip(keepi, keepi[1:]):
                sub = sg.LineString(C[i:j + 1]); k = max(1, int(round(sub.length / step)), 3 if (j == len(C) - 1 and i == 0 and c.is_ring) else 1); P += [np.array(sub.interpolate(q / k, True).coords[0]) for q in range(1, k)] + [C[j]]
            out.append(sg.LineString(P))
        res = []
        for f in so.polygonize(so.unary_union(out)):
            if f.area < 1e-6 or not D.buffer(1e-4).contains(f.representative_point()): continue
            rp = f.representative_point(); R_ = None
            for r in regs:
                if r.poly.contains(rp): R_ = r
            Q, T = s.tri(f, step); res.append((R_, Q, T))
        return res
    @staticmethod
    def tri(f, step):
        rings = [np.asarray(f.exterior.coords)[:-1]] + [np.asarray(h.coords)[:-1] for h in f.interiors]; B = np.vstack(rings); x0, y0, x1, y1 = f.bounds; G = [(x0 + step * (i + 0.5 * (j % 2)), y0 + step * 0.87 * j) for j in range(1, int((y1 - y0) / (step * 0.87)) + 1) for i in range(0, int((x1 - x0) / step) + 2)]; inn = f.buffer(-0.42 * step)
        if G and not inn.is_empty: G = np.array(G); G = G[shapely.contains_xy(inn, G[:, 0], G[:, 1])]
        else: G = np.zeros((0, 2))
        Q = np.vstack([B, G]) if len(G) else B
        try: T = Delaunay(Q).simplices
        except Exception: T = np.zeros((0, 3), int)
        if len(T): c = Q[T].mean(1); T = T[shapely.contains_xy(f, c[:, 0], c[:, 1])]; a = Q[T[:, 1]] - Q[T[:, 0]]; b = Q[T[:, 2]] - Q[T[:, 0]]; ar = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; T = np.where((ar < 0)[:, None], T[:, [0, 2, 1]], T); ok = abs(np.abs(ar).sum() / 2 - f.area) < 0.004 * f.area + 1e-6
        else: ok = False
        if not ok: ends = np.cumsum([len(r) for r in rings]).astype(np.uint32); Q = B; T = ec.triangulate_float64(B, ends).reshape(-1, 3).astype(int); a = Q[T[:, 1]] - Q[T[:, 0]]; b = Q[T[:, 2]] - Q[T[:, 0]]; ar = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; T = np.where((ar < 0)[:, None], T[:, [0, 2, 1]], T); T = T[np.abs(ar) > 1e-9]
        return Q, T
def faces(sh, cvs, step, cuts=(), bottom=True):
    """The four patches of a shell with shared, pre-sampled outlines. cuts = wheel arches (l, h, radius)."""
    ST, SF, TF, SR, TR = sh.seams(step); lo = lambda E: E[::-1]; lf, lr = SF[0, 0], SR[0, 0]; n = max(3, int((lr - lf) / step) + 1); lb = np.linspace(lr, lf, n)[1:-1]; hb = sh.bot(lb); base = np.column_stack([lb, sh.side(lb, hb), hb]); S3 = np.vstack([SF, ST[1:], SR[::-1][1:], base])
    if cuts:                                                   # carve the arches out of the side outline
        P = sg.Polygon(S3[:, [0, 2]]).buffer(0); keep = {(round(a, 6), round(b, 6)): i for i, (a, b) in enumerate(S3[:, [0, 2]])}
        for c, hc, R in cuts: k = max(10, int(pi * R / step)); an = np.linspace(-0.35, pi + 0.35, k + 5); arc = [(c + R * cos(t), hc + R * sin(t)) for t in an] + [(c - R * 0.95, -1), (c + R * 0.95, -1)]; P = P.difference(sg.Polygon(arc))
        P = P if P.geom_type == 'Polygon' else max(P.geoms, key=lambda g: g.area); C = np.asarray(P.exterior.coords)[:-1]; out = []
        for a, b in C: i = keep.get((round(a, 6), round(b, 6))); out.append(S3[i] if i is not None else (a, float(sh.side(np.array([a]), np.array([b]))[0]), b))
        S3 = np.array(out)
    T3 = np.vstack([TF, ST[1:], TR[::-1][1:]]); hf, hr = SF[0, 2], SR[0, 2]; k = max(2, int(SF[0, 1] / step)); w = np.linspace(0, SF[0, 1], k + 1)[:-1]; bf = np.column_stack([sh.front(w, np.full(k, hf)), w, np.full(k, hf)]); w = np.linspace(0, SR[0, 1], k + 1)[:-1]; br = np.column_stack([sh.rear(w, np.full(k, hr)), w, np.full(k, hr)]); F3 = np.vstack([bf, SF, TF[::-1][1:]]); R3 = np.vstack([br, SR, TR[::-1][1:]])
    def spine(A, B, v):                                        # points down the centre line, so the middle of every panel follows the curve too
        k = max(2, int(np.linalg.norm(A - B) / step) + 1); t = np.linspace(0, 1, k + 1)[1:-1]; z = np.zeros(len(t))
        if v == 'T': l = A[0] + (B[0] - A[0]) * t; return np.column_stack([l, z, sh.up(l, z)])
        h = A[2] + (B[2] - A[2]) * t; return np.column_stack([(sh.front if v == 'F' else sh.rear)(z, h), z, h])
    T3 = np.vstack([T3, spine(T3[-1], T3[0], 'T')]); F3 = np.vstack([F3, spine(F3[-1], F3[0], 'F')]); R3 = np.vstack([R3, spine(R3[-1], R3[0], 'R')])
    return {v: Patch(sh, v, cvs[v], q) for v, q in (('S', S3), ('T', T3), ('F', F3), ('R', R3))}
class Car:
    """Collects finished surfaces: shell patches (mirrored) and kit-built extras."""
    def __init__(s, name): s.name = name; s.S = {}; s.piv = {}; s.pts = []
    def put(s, surf, P, N, U, mat, rough, metal, col, part, I, gid=0):
        q = s.S.setdefault(surf, dict(P=[], N=[], U=[], V=[], C=[], X=[], I=[], n=0)); m = len(P); pv = s.piv.get(part, (0, 0, 0)); q['P'].append(P); q['N'].append(N); q['U'].append(U); q['V'].append(np.column_stack([np.full(m, mat + 32 * part), np.broadcast_to(np.clip(rough, 0.02, 0.98) + metal, (m,))])); q['C'].append(np.column_stack([np.sqrt(np.clip(np.broadcast_to(col, (m, 3)), 0, 1)), np.ones(m)])); q['X'].append(np.column_stack([np.tile(np.asarray(pv, float), (m, 1)), np.full(m, float(gid))])); q['I'].append(np.asarray(I, int).reshape(-1, 3) + q['n']); q['n'] += m
    def patch(s, pt, step, mats, parts, keep=lambda r: True, glass='glass', nparts=True):
        """mats: default (mat, rough, metal, col) for bare panels; parts: maps a region part id for the right-hand side."""
        for r, Q, T in pt.mesh(step, keep):
            P3 = pt.lift_all(Q); N3 = pt.sh.normal(P3[:, 0], P3[:, 1], P3[:, 2]); U = pt.cv.uv(Q[:, 0], Q[:, 1]); mat, rough, metal, col = mats; part = 0; surf = 'body'; gid = 0
            if r is not None and r.mat == 'hole': continue
            if r is not None:
                part = r.part or 0; gid = r.gid; surf = r.surf if r.surf != 'glass' else glass
                if r.mat is not None: mat, rough, metal, col = r.mat
                if r.z: P3 = P3 + N3 * r.z
            for sd in (1, -1):
                p = parts.get(part, part) if sd < 0 else part; mt = (IND_L if sd > 0 else IND_R) if mat == IND else mat; p = p if nparts else 0
                X = np.column_stack([P3[:, 1] * sd, P3[:, 2], -P3[:, 0]]); N = np.column_stack([N3[:, 1] * sd, N3[:, 2], -N3[:, 0]]); f = X[T]; c = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); I = T if (c * N[T[:, 0]]).sum() < 0 else T[:, ::-1]; s.put(surf, X, N, U, mt, rough, metal, srgb(col), p, I, gid + (8 if sd < 0 and gid in (3, 4, 5) else 0))
    def kit(s, M, part=0, surf='body', gid=0):
        if not M.f: return
        A = arrays(M, ao=False); fl = np.floor(A['V'][:, 0] / 16 + 1e-6); m = np.where(fl == 31, PAINT, np.where(fl > 0, fl, KIT)); q = s.S.setdefault(surf, dict(P=[], N=[], U=[], V=[], C=[], X=[], I=[], n=0)); n = len(A['P']); r = A['V'][:, 1]; r = np.where(r >= 2, r - 2, r); q['P'].append(A['P']); q['N'].append(A['N']); q['U'].append(A['U'] * 0 + (2.0, 2.0) if not getattr(M, 'keepuv', 0) else A['U']); q['V'].append(np.column_stack([m + 32 * part, r])); q['C'].append(A['C']); q['X'].append(np.column_stack([np.tile(np.asarray(s.piv.get(part, (0, 0, 0)), float), (n, 1)), np.full(n, float(gid))])); q['I'].append(np.asarray(A['I'], int).reshape(-1, 3) + q['n']); q['n'] += n
    def quad(s, c, w, h, right, up, uv, mat=PLATE, part=0, rough=0.4, col='#ffffff'):
        c, r, u = (np.asarray(v, float) for v in (c, right, up)); P = np.array([c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2]); n = np.cross(r, u); u0, v0, u1, v1 = uv; f = np.cross(P[1] - P[0], P[2] - P[0]); s.put('body', P, np.tile(n, (4, 1)), np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)]), mat, rough, 0, srgb(col), part, [(0, 2, 1), (0, 3, 2)] if f @ n > 0 else [(0, 1, 2), (0, 2, 3)])
    def arrays(s, ao=True, rays=22):
        from mathutils.bvhtree import BVHTree; from mathutils import Vector
        S = {k: {a: np.vstack(q[a]) for a in 'PNUVCXI'} for k, q in s.S.items()}
        if ao:
            V = np.vstack([v['P'] for v in S.values()]); I = []; o = 0
            for k, v in S.items():
                if k != 'glass': I.append(v['I'] + o)
                o += len(v['P'])
            bvh = BVHTree.FromPolygons(V.tolist(), np.vstack(I).tolist()); g = np.random.default_rng(1).standard_normal((rays, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True)
            for k, v in S.items():
                if k == 'glass': continue
                key = {}; a = np.ones(len(v['P']))
                for i, (p, n) in enumerate(zip(v['P'], v['N'])):
                    q = (round(p[0], 3), round(p[1], 3), round(p[2], 3), round(n[0], 1), round(n[1], 1), round(n[2], 1))
                    if q in key: a[i] = key[q]; continue
                    d = g + n * 1.02; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); o_ = Vector(p + n * 0.008); hit = 0.0
                    for e in d:
                        t = bvh.ray_cast(o_, Vector(e), 0.9)[3]
                        if t is not None: hit += 1 - (t / 0.9) ** 0.6 * 0.75
                        elif e[1] < 0: hit += 0.55 * max(0.0, 1 - p[1] / (-e[1]) / 2.2)
                    a[i] = key[q] = max(0.12, 1 - hit / rays * 1.05)
                v['C'][:, 3] = a
        return S
def write_car(path, L, meta):
    """SLC1: per level, per surface arrays P N U V X as float32, C as rgba8, I as int32."""
    blob = bytearray(); H = dict(lods=[], meta=meta)
    for S in L:
        d = {}
        for k, v in S.items():
            e = dict(n=len(v['P']), i=v['I'].size)
            for a in 'PNUVXCI':
                b = ((np.clip(v[a], 0, 1) * 255 + 0.5).astype('u1') if a == 'C' else v[a].astype('<i4' if a == 'I' else '<f4')).tobytes(); blob += b'\0' * (-len(blob) % 4); e[a] = [len(blob), len(b)]; blob += b
            d[k] = e
        H['lods'].append(d)
    h = json.dumps(H).encode(); h += b' ' * (-len(h) % 4); os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(b'SLC1' + struct.pack('<I', len(h)) + h + bytes(blob))
