"""Clothes, shoes and bare limbs of Port Maren. `python3 wardrobe.py tee_m jeans_m` builds the named parts."""
from cloth import *
PARTS = {}
def part(f): PARTS[f.__name__] = f; return f
def pattern(er=lambda y: 0.03, el=0.02, sr=0.06, sl=0.04, ytop=1.40):
    """Flat pattern: torso er wider and el longer, sleeves sr wider and sl longer than the body-hugging start shape."""
    def f(g, P):
        aw = np.clip(g.armw(), 0, 1); T = P.copy(); y = P[:, 1]; z0 = np.interp(y, g.B.ys, g.B.z0); k = (1 - aw); T[:, 0] += P[:, 0] * er(y) * k; T[:, 2] += (P[:, 2] - z0) * er(y) * k; T[:, 1] -= np.maximum(ytop - y, 0) * el * k; t, b, r, C, ax = g.B.arm_at(P); d = r * (sr * sm(0.0, 0.10, t))[:, None] + ax * (np.maximum(t, 0) * sl)[:, None]; d[:, 0] *= np.sign(P[:, 0]); return T + d * aw[:, None]
    return f
def legpattern(rr=0.05, ln=0.05, ytop=0.95):
    def f(g, P): T = P.copy(); a, cx, cz = g.B.leg_at(P); s = np.sign(P[:, 0]); y = P[:, 1]; k = sm(g.B.crotch + 0.06, g.B.crotch - 0.08, y); T[:, 0] += (P[:, 0] - s * cx) * rr * k; T[:, 2] += (P[:, 2] - cz) * rr * k; T[:, 1] -= np.maximum(ytop - y, 0) * ln; return T
    return f
crew = lambda f, s, b: (lambda a: np.where(np.abs(a) < pi_ / 2, lerp(f, s, sm(0, 1, np.abs(a) / (pi_ / 2))), lerp(s, b, sm(0, 1, np.abs(a) / (pi_ / 2) - 1))))
def neckring(yn): return lambda P, a: yn(a) - P[:, 1]
def edge_pin(g, where, soft=0.025):
    """1 on the open edge chosen by where(P), fading over `soft` metres"""
    b = np.nonzero(border(g.F, len(g.P)))[0]; b = b[where(g.P[b])]; d, _ = cKDTree(g.P[b]).query(g.P); return sm(soft, soft * 0.15, d)
curve = lambda f, a0, a1, n=24: [(a, f(a * pi_ / 2)) for a in np.linspace(a0, a1, n)]
curveb = lambda f, a0, a1, n=24: [(a, f(np.arctan2(np.sin(a * pi_ / 2 + pi_), np.cos(a * pi_ / 2 + pi_)))) for a in np.linspace(a0, a1, n)]
def M(s): return s > 0.5
def Y(sex, y):
    """Heights are given for the male body; women's land on the same landmarks."""
    if M(sex): return y
    a, b = body_(1), body_(0); xs = [0, a.an[1], a.kn[1], a.crotch, a.hip[1], a.sh[1], a.neck[1], 1.7]; ys = [0, b.an[1], b.kn[1], b.crotch, b.hip[1], b.sh[1], b.neck[1], 1.7 - a.neck[1] + b.neck[1]]; return float(np.interp(y, xs, ys))
# ------------------------------------------------------------------ tops
def tee(name, sex, long=False, loose=1.0, art=None, neck=None, cuff=None, hem=0.925):
    y = lambda v: Y(sex, v); g = Garment(name, sex, y1=y(1.60), y0=y(hem - 0.02)); yn = neck or crew(y(1.508), y(1.584), y(1.594)); cuff = (g.B.arm - 0.01) if long else (cuff or g.B.l1 * 0.84); g.cut(hem=y(0.985), neck=neckring(yn), cuff=cuff); g.skirt(y(hem), lambda yy, a: 1.05 + 0.02 * loose, 2, 0.5)
    g.shape(lambda g, a, yy, aw, t: (0.008 + 0.026 * loose * sm(y(1.36), y(1.08), yy) * (1 - 0.6 * sm(y(0.99), y(0.95), yy))) * (1 - aw) + aw * (0.008 + 0.018 * loose * sm(0.02, cuff, t)), pattern(lambda v: 0.004 * loose, 0.025, 0.02 * loose, 0.06 if long else 0.03), lambda g: edge_pin(g, lambda P: P[:, 1] > y(1.48))); g.run(frames=26, stiff=22, bend=30.0, mass=0.38, sym=lambda g: g.armw()); p = g.paint
    for c, cv in (('front', curve(yn, -1.12, 1.12)), ('back', curveb(yn, -1.12, 1.12))): q = [(a, v - 0.019) for a, v in cv]; p.poly(c, cv + q[::-1], h=0.5); p.dark(c, q, 1.6, 0.35); p.stitch(c, [(a, v - 0.004) for a, v in q], 0.44); [p.line(c, [(a, v), (a, v - 0.018)], 0.35, h=-0.25) for a, v in [(x, np.interp(x, [i[0] for i in cv], [i[1] for i in cv])) for x in np.linspace(-1.1, 1.1, 90)]]
    for c in ('front', 'back'): b = [(-1.12, y(hem) + 0.022), (1.12, y(hem) + 0.022)]; p.stitch(c, b, 0.42); p.stitch(c, [(a, v - 0.005) for a, v in b], 0.42); p.dark(c, [(a, v - 0.014) for a, v in b], 2, 0.12)
    b = [(-1.1, cuff - 0.022), (1.1, cuff - 0.022)]; p.stitch('sleeve', b, 0.42); p.dark('sleeve', b, 1.6, 0.18)
    if art: art(g, p, y)
    return g
def finish_tee(g, hem=0.925, **k): return g.finish((1500, 520, 170), **{**dict(weave=0.022), **k}).write(arms='arms', cover=Y(g.sex, hem))
@part
def tee_m(): finish_tee(tee('tee_m', 1))
# ------------------------------------------------------------------ trousers
def trousers(name, sex, waist=1.045, hem=None, fit=1.0, flare=1.0, denim=True, belt='#3a2517', stack=0.06, bend=50.0, col=0.5):
    y = lambda v: Y(sex, v); g = Garment(name, sex, 'bottom', y1=y(waist) + 0.012, y0=(hem or 0.03) - 0.01, slot=BOT); g.hem = hem or 0.11; B = g.B; cza = np.interp(0.12, B.ly, B.lz); g.keep(lambda g: y(waist) - g.P[:, 1])
    g.keep(lambda g: (g.P[:, 1] - hem) if hem else g.P[:, 1] - (0.075 + 0.42 * (g.P[:, 2] - cza)).clip(0.03, 0.14)); yy_ = [0.0, 0.12, 0.30, B.kn[1], B.kn[1] + 0.15, B.crotch, y(1.0), y(1.06)]; ez = np.maximum(np.array([0.026 * flare, 0.022 * flare, 0.016, 0.014, 0.012, 0.010, 0.008, 0.007]) * fit, [0, 0, 0, 0, 0, 0, 0.004, 0.0065])
    g.shape(lambda g, a, yy, aw, t: np.interp(yy, yy_, ez), legpattern(0.0, stack), lambda g: edge_pin(g, lambda P: P[:, 1] > y(waist) - 0.05, 0.05)); t = np.unique(TF); V = B.V[t] + H.vnormals(B.V, TF)[t] * np.where(B.V[t][:, 1] < 0.11, 0.012, 0)[:, None]; g.run(frames=28, stiff=36, bend=bend, mass=0.6, col=[(V, np.searchsorted(t, TF))], sym=lambda g: np.ones(len(g.P))); p = g.paint; yw = y(waist); fl = lambda a: a
    wb = yw - 0.038
    for c in ('front', 'back'):
        for v in (wb, yw - 0.003): p.stitch(c, [(-1.12, v), (1.12, v)], '#a97c44' if denim else 0.42, tint=0 if denim else 1)
        p.seam(c, [(-1.12, wb - 0.003), (1.12, wb - 0.003)], 1.0, 1.0); p.seam(c, [(1.0, wb), (1.0, 0.0)], 1.2, 0.8)
        if denim: [p.stitch(c, [(q, wb), (q, B.crotch - 0.35)], '#a97c44', tint=0) for q in (0.955,)]
        hy = (hem or 0.075) + 0.016; p.stitch(c, [(-1.12, hy), (1.12, hy)], '#a97c44' if denim else 0.42, tint=0 if denim else 1); p.dark(c, [(-1.12, hy - 0.006), (1.12, hy - 0.006)], 3, 0.18)
    pk = [(0.30, wb - 0.004), (0.36, wb - 0.045), (0.56, wb - 0.075), (0.98, wb - 0.085)] if denim else [(0.42, wb - 0.004), (0.92, wb - 0.155)]; p.seam('front', pk, 1.2, 1.6); p.stitch('front', [(a - 0.03, v - 0.006) for a, v in pk], '#a97c44' if denim else 0.42, tint=0 if denim else 1); p.shade('front', pk + [(0.98, wb)], 0.16, 3)
    fx = -0.32; p.seam('front', [(fx, wb), (fx, B.crotch + 0.03)], 1.4, 1.2); p.stitch('front', [(fx + 0.13, wb), (fx + 0.13, B.crotch + 0.075), (fx + 0.03, B.crotch + 0.04)], '#a97c44' if denim else 0.42, tint=0 if denim else 1); p.seam('back', [(fx, wb), (fx, B.crotch)], 1.2, 1.0)
    if denim: p.seam('back', [(-0.32, wb - 0.055), (1.0, wb - 0.030)], 1.1, 0.9); p.stitch('back', [(-0.32, wb - 0.061), (1.0, wb - 0.036)], '#a97c44', tint=0)
    b0 = [(0.02, wb - 0.075), (0.64, wb - 0.062), (0.62, wb - 0.195), (0.33, wb - 0.222), (0.05, wb - 0.200), (0.02, wb - 0.075)]
    if denim: p.poly('back', b0, h=1.1); p.dark('back', b0, 1.6, 0.35); q = np.array(b0); m = q[:5].mean(0); p.stitch('back', (m + (q - m) * 0.90).tolist(), '#a97c44', tint=0); p.stitch('back', [(0.06, wb - 0.13), (0.2, wb - 0.145), (0.33, wb - 0.125), (0.47, wb - 0.14), (0.62, wb - 0.12)], '#a97c44', tint=0)
    else: p.seam('back', [(0.08, wb - 0.085), (0.58, wb - 0.072)], 1.6, 1.4)
    if denim:                                                       # wear: thighs, knees, seat, hem edge, whiskers
        p.shade('front', [(-0.35, B.crotch - 0.02), (0.55, B.crotch - 0.02), (0.40, B.kn[1] + 0.12), (-0.30, B.kn[1] + 0.12)], 0.20, 16, True); p.shade('front', [(-0.45, B.kn[1] + 0.07), (0.5, B.kn[1] + 0.07), (0.45, B.kn[1] - 0.10), (-0.4, B.kn[1] - 0.10)], 0.17, 12, True); p.shade('back', [(0.0, B.crotch + 0.07), (0.7, B.crotch + 0.07), (0.6, B.crotch - 0.08), (0.0, B.crotch - 0.08)], 0.14, 12, True); [p.shade('front', [(-0.30, B.crotch + 0.045 - i * 0.018), (0.45, B.crotch + 0.075 - i * 0.030), (0.45, B.crotch + 0.069 - i * 0.030), (-0.30, B.crotch + 0.040 - i * 0.018)], 0.20, 1.6, True) for i in range(5)]
    for a in (0.12, 0.72): p.poly('front', [(a, yw), (a + 0.05, yw), (a + 0.05, wb - 0.012), (a, wb - 0.012)], h=1.0); p.dark('front', [(a, yw), (a, wb - 0.012), (a + 0.05, wb - 0.012), (a + 0.05, yw)], 0.9, 0.3)
    if belt: belt_(g, yw - 0.019, belt)
    return g
def belt_(g, y, col, wide=0.032, buckle='#b8b2a4', off=0.0045, rect=(408, 470, 508, 486)):
    p = g.paint; p.poly('px', [(406, 462), (511, 462), (511, 494), (406, 494)], col=col, tint=0, rough=0.5); p.line('px', [(406, 471.5), (511, 471.5)], 0.6, col=np.clip(hexc(col) * 1.5, 0, 1).mean(), tint=0); p.line('px', [(406, 484.5), (511, 484.5)], 0.6, col=np.clip(hexc(col) * 1.5, 0, 1).mean(), tint=0); p.poly('px', [(407, 497), (437, 497), (437, 511), (407, 511)], col=buckle, tint=0, rough=0.28); p.poly('px', [(412, 500), (432, 500), (432, 508), (412, 508)], col=np.clip(hexc(buckle) * 0.45, 0, 1).mean(), tint=0, h=-1.5)
    n = 30; A = np.linspace(0, 4, n + 1); R = [[], [], [], []]
    for a in A:
        for k, (dy, o) in enumerate(((wide / 2, 0.001), (wide / 2 * 0.92, off), (-wide / 2 * 0.92, off), (-wide / 2, 0.001))): q, nn = g.on(a if a <= 2 else a - 4, y + dy, o); R[k].append(q)
    R = np.array(R); R[:, -1] = R[:, 0]; g.strip(R, rect, flip=True)
    if buckle:
        P = []; 
        for dy in (0.021, -0.021):
            for a in (-0.085, 0.085): P.append(g.on(a, y + dy, off + 0.005)[0])
        P = np.array(P); c = P.mean(0); b = np.array([g.on(a, y + dy, 0.0)[0] for dy in (0.021, -0.021) for a in (-0.085, 0.085)]); V = np.vstack([P, b]); F = [(0, 2, 3), (0, 3, 1), (4, 0, 1), (4, 1, 5), (2, 6, 7), (2, 7, 3), (4, 6, 2), (4, 2, 0), (1, 3, 7), (1, 7, 5)]; U = np.array([(408, 498), (436, 498), (408, 510), (436, 510)] * 2) / Z; F = np.array(F); X = V[F]; q = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); F = F if (q[0] @ g.on(0, y)[1]) > 0 else F[:, [0, 2, 1]]; g.add(V[F].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), U[F].reshape(-1, 2))
@part
def jeans_m(): trousers('jeans_m', 1).finish((1400, 480, 150), worn=1.0, weave=0.055).write()
# ------------------------------------------------------------------ long-sleeved shells, jackets and coats
def shell(name, sex, hem=0.95, neck=(1.505, 1.588, 1.598), cuff=None, chest=0.012, waist=0.028, hemE=0.024, up=0.011, elb=0.016, wrist=0.010, er=0.008, el=0.035, sr=0.03, sl=0.07, pins='nc', sim=None, skirt=None, kind='top', slot=TOP, loosehem=0.05):
    y = lambda v: Y(sex, v); yn = crew(*[y(v) for v in neck]) if isinstance(neck, tuple) else neck; g = Garment(name, sex, kind, y1=y(1.62), y0=(y(skirt[0]) if skirt else y(hem)) - 0.02, slot=slot); g.yn, g.y = yn, y; arm = g.B.arm; cf = cuff or arm - 0.004; g.cuff = cf; low = not skirt and hem < 0.965; g.cut(hem=y(0.985) if low else y(hem), neck=neckring(yn), cuff=cf); g.hem = y(skirt[0]) if skirt else y(hem)
    if low: g.skirt(y(hem), lambda yy, a: 1.03 + hemE * 1.2, 3, 0.5)
    if skirt: g.skirt(y(skirt[0]), skirt[1], skirt[2] if len(skirt) > 2 else 7)
    ys = [y(0.90), y(1.04), y(1.20), y(1.40), y(1.52)]; et = [hemE, hemE, waist, chest, chest * 0.7]; ts = [0.0, 0.10, g.B.l1, arm * 0.88, arm]; es = [chest, up, elb, elb, wrist]; sk = lambda P: sm(y(hem) + 0.01, y(hem) - 0.05, P[:, 1]) if skirt else (sm(y(0.99), y(0.95), P[:, 1]) * 0.75 if low else 0)
    g.shape(lambda g, a, yy, aw, t: (np.interp(yy, ys, et) * (1 - aw) + aw * np.interp(t, ts, es)) * (1 - sk(g.P)), pattern(lambda v: er * sm(y(1.42), y(1.15), v) * (1 if not skirt else 1 - sm(y(hem), y(hem) - 0.1, v)), el, sr, sl), lambda g: np.maximum.reduce([edge_pin(g, lambda P: P[:, 1] > y(1.44)) if 'n' in pins else 0 * g.P[:, 0], edge_pin(g, lambda P: (np.abs(P[:, 0]) > 0.30), 0.03) if 'c' in pins else 0 * g.P[:, 0], edge_pin(g, lambda P: (P[:, 1] < y(hem) + 0.03) & (np.abs(P[:, 0]) < 0.30), 0.03) if 'h' in pins else 0 * g.P[:, 0]])); g.run(frames=26, sym=lambda g: g.armw(), **{**dict(stiff=26, bend=36.0, mass=0.45), **(sim or {})}); return g
def hemline(g, h=0.022, col=0.42):
    p = g.paint
    for c in ('front', 'back'): b = [(-1.12, g.hem + h), (1.12, g.hem + h)]; p.stitch(c, b, col); p.dark(c, [(a, v - 0.012) for a, v in b], 2, 0.14)
def ribs(g, y0, y1, chart=('front', 'back'), n=120, col=None, tint=None):
    p = g.paint
    for c in chart:
        if c == 'sleeve': q = [(-1.12, y0), (1.12, y0), (1.12, y1), (-1.12, y1)]; [p.line(c, [(b, y0), (b, y1)], 0.5, h=-0.5) for b in np.linspace(-1.1, 1.1, 64)]
        else: q = [(-1.12, y0), (1.12, y0), (1.12, y1), (-1.12, y1)]
        if col is not None: p.poly(c, q, col=col, tint=tint)
        p.shade(c, q, 0.12, 0.6)
        if c != 'sleeve': [p.line(c, [(b, y0), (b, y1)], 0.45, h=-0.5) for b in np.linspace(-1.12, 1.12, n)]; p.seam(c, [(-1.12, y1), (1.12, y1)], 1.0, 1.0)
        else: p.poly(c, [(x, t) for x, t in q], **({'col': col, 'tint': tint} if col is not None else {})); [p.line(c, [(b, y0), (b, y1)], 0.5, h=-0.5) for b in np.linspace(-1.1, 1.1, 64)]; e = min(y0, y1); p.seam(c, [(-1.12, e), (1.12, e)], 1.0, 1.0)
def opening(g, edge, y0, y1, col, tint=0.0, n=14, rough=0.85):
    p = g.paint; ys = np.linspace(y1, y0, n); q = [(-edge(v), v) for v in ys] + [(edge(v), v) for v in ys[::-1]]; p.poly('front', q, col=col, tint=tint, rough=rough)
    for sd in (1, -1): p.dark('front', [(sd * (edge(v) - 0.05), v) for v in ys], 13.0, 0.20); p.dark('front', [(sd * (edge(v) - 0.02), v) for v in ys], 6.0, 0.26); p.dark('front', [(sd * (edge(v) - 0.004), v) for v in ys], 1.6, 0.55)
def edges(g, edge, y0, y1, inset=0.028, col=0.42, tint=1): [g.paint.stitch('front', [(sd * (edge(v) + inset), v) for v in np.linspace(y1, y0, 16)], col, tint=tint) for sd in (1, -1)]
def buttons(p, c, pts, r=1.7, col=0.16, tint=0, rough=0.35):
    for q in pts: p.dot(c, (q[0], q[1] - 0.002), r * 1.25, col=0.05, tint=0); p.dot(c, q, r, col=col, tint=tint, h=1.6, rough=rough); p.dot(c, q, r * 0.35, col=np.mean(hexc(col)) * 0.5 if isinstance(col, str) else col * 0.5, h=0.9)
def pocket(p, c, a0, a1, y1, y0, flap=0, point=0.0, col=0.42, tint=1, h=0.9, lines=True, fill=None):
    m = (a0 + a1) / 2; q = [(a0, y1), (a1, y1), (a1, y0 + point * 0.4), (m, y0 - point * 0.6), (a0, y0 + point * 0.4)]; p.poly(c, q, h=h, **(fill or {})); p.dark(c, q + q[:1], 1.4, 0.35); x = np.array(q); k = x.mean(0)
    if lines: p.stitch(c, (k + (np.vstack([x, x[:1]]) - k) * [0.90, 0.92]).tolist(), col, tint=tint)
    if flap: f = [(a0 - 0.015, y1 + 0.004), (a1 + 0.015, y1 + 0.004), (a1 + 0.015, y1 - flap * 0.72), (m, y1 - flap), (a0 - 0.015, y1 - flap * 0.72)]; p.poly(c, f, h=h * 1.9, **(fill or {})); p.dark(c, f[2:] + f[:1], 2.0, 0.42); x = np.array(f); k = x.mean(0); p.stitch(c, (k + (np.vstack([x, x[:1]]) - k) * [0.90, 0.86]).tolist(), col, tint=tint)
def trim(p, rect=(414, 2, 511, 64), **k): x0, y0, x1, y1 = rect; p.poly('px', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)
def collar_trim(p, r=(416, 6, 508, 60), col=0.42, tint=1): h = r[3] - r[1]; [p.stitch('px', [(r[0], v), (r[2], v)], col, tint=tint) for v in (r[3] - h * 0.35 - 4, )]; p.stitch('px', [(r[0] + 3, r[1]), (r[0] + 3, r[3] - h * 0.35 - 4)], col, tint=tint); p.stitch('px', [(r[2] - 3, r[1]), (r[2] - 3, r[3] - h * 0.35 - 4)], col, tint=tint)
ORANGE = '#a5773f'
def denim_jacket(name, sex, tee_='#aaa59b'):
    g = shell(name, sex, 0.985, (1.455, 1.586, 1.598), chest=0.018, waist=0.026, hemE=0.018, up=0.013, elb=0.018, wrist=0.011, er=0.01, el=0.05, sr=0.03, sl=0.10, pins='nch', sim=dict(stiff=34, bend=60.0, mass=0.55)); y, p, h0 = g.y, g.paint, g.hem; edge = lambda v: float(np.interp(v, [h0, y(1.12), y(1.30), y(1.42), y(1.50)], [0.22, 0.17, 0.15, 0.20, 0.33])); opening(g, edge, h0 - 0.02, y(1.52), tee_); nk = crew(y(1.478), y(1.55), y(1.58)); st = dict(col=ORANGE, tint=0); stc = lambda c, q: p.stitch(c, q, ORANGE, tint=0)
    q = curve(nk, -0.4, 0.4); p.line('front', q, 5, col=np.mean(hexc(tee_)) * 0.92, tint=0, h=0.5); p.dark('front', [(a, v - 0.012) for a, v in q], 1.4, 0.3)
    for sd in (1, -1):
        p.seam('front', [(sd * edge(y(1.375)), y(1.375)), (sd * 1.12, y(1.385))]); stc('front', [(sd * edge(y(1.367)), y(1.367)), (sd * 1.12, y(1.377))]); pocket(p, 'front', *sorted((sd * 0.34, sd * 0.68)), y(1.372), y(1.245), 0.040, 0.02, ORANGE, 0)
        for k, (u, w) in enumerate(((0.36, 0.30), (0.66, 0.60))): q = [(sd * u, y(1.245)), (sd * w, h0 + 0.04)]; p.seam('front', q); stc('front', [(a + 0.02 * sd, v) for a, v in q])
        q = [(sd * 0.50, y(1.38)), (sd * 0.42, h0 + 0.04)]; p.seam('back', q); stc('back', [(a + 0.02 * sd, v) for a, v in q])
    p.seam('back', [(-1.12, y(1.385)), (1.12, y(1.385))]); stc('back', [(-1.12, y(1.377)), (1.12, y(1.377))]); buttons(p, 'front', [(sd * 0.51, y(1.337)) for sd in (1, -1)] + [(edge(v) + 0.055, v) for v in np.linspace(y(1.40), h0 + 0.02, 6)], 1.6, '#8c8576')
    for c in ('front', 'back'): p.seam(c, [(-1.12, h0 + 0.042), (1.12, h0 + 0.042)], 1.2, 1.2); stc(c, [(-1.12, h0 + 0.036), (1.12, h0 + 0.036)]); stc(c, [(-1.12, h0 + 0.006), (1.12, h0 + 0.006)])
    for sd in (1, -1): stc('front', [(sd * (edge(v) + 0.105), v) for v in np.linspace(y(1.45), h0, 12)]); stc('front', [(sd * (edge(v) + 0.02), v) for v in np.linspace(y(1.45), h0, 12)])
    c = g.cuff; p.seam('sleeve', [(-1.12, c - 0.055), (1.12, c - 0.055)], 1.2, 1.2); stc('sleeve', [(-1.12, c - 0.049), (1.12, c - 0.049)]); stc('sleeve', [(-1.12, c - 0.007), (1.12, c - 0.007)]); buttons(p, 'sleeve', [(-0.62, c - 0.028)], 1.5, '#8c8576'); p.seam('sleeve', [(-0.55, 0.02), (-0.55, c - 0.055)]); stc('sleeve', [(-0.52, 0.02), (-0.52, c - 0.055)]); p.shade('sleeve', [(-0.3, g.B.l1 - 0.07), (0.3, g.B.l1 - 0.07), (0.3, g.B.l1 + 0.07), (-0.3, g.B.l1 + 0.07)], 0.16, 8, True); p.shade('front', [(-1, y(1.52)), (1, y(1.52)), (1, y(1.45)), (-1, y(1.45))], 0.10, 8, True)
    collar_trim(p, col=ORANGE, tint=0); g.collar(g.yn, 0.36, 0.028, 0.050, 0.026, spread=0.10, off=0.006, gap=0.014, slack=0.020); g.placket(edge, h0, y(1.45), 0.15, 0.012); return g
@part
def jude_m(): denim_jacket('jude_m', 1).finish((1700, 560, 170), worn=1.0, weave=0.06).write(cover=Y(1, 0.985), arms='hands')
def hoodie(name, sex, zip_=False):
    g = shell(name, sex, 0.955, (1.500, 1.584, 1.595), chest=0.020, waist=0.034, hemE=0.014, up=0.016, elb=0.022, wrist=0.008, er=0.02, el=0.075, sr=0.04, sl=0.13, pins='nch', sim=dict(stiff=24, bend=40.0, mass=0.5)); y, p, h0 = g.y, g.paint, g.hem; ribs(g, h0, h0 + 0.052); ribs(g, g.cuff - 0.055, g.cuff, ('sleeve',))
    if zip_: p.poly('front', [(-0.018, h0), (0.018, h0), (0.018, y(1.53)), (-0.018, y(1.53))], col=0.22, tint=0, h=0.8, rough=0.4); [p.line('front', [(-0.012, v), (0.012, v)], 0.5, col=0.55, tint=0) for v in np.arange(h0, y(1.52), 0.005)]; p.seam('front', [(-0.05, h0), (-0.05, y(1.52))]); p.seam('front', [(0.05, h0), (0.05, y(1.52))])
    q = [(-0.52, h0 + 0.056), (0.52, h0 + 0.056), (0.52, y(1.09)), (0.36, y(1.175)), (-0.36, y(1.175)), (-0.52, y(1.09)), (-0.52, h0 + 0.056)]; p.poly('front', q, h=1.3); p.dark('front', q, 1.8, 0.40); p.stitch('front', [(a * 0.95, v - 0.006) for a, v in q[2:6]], 0.42); [p.dark('front', [(sd * 0.51, y(1.085)), (sd * 0.37, y(1.17))], 3.0, 0.5) for sd in (1, -1)]
    if not zip_:
        for sd in (1, -1): d = [(sd * 0.10, y(1.485)), (sd * 0.105, y(1.44)), (sd * 0.095, y(1.38)), (sd * 0.10, y(1.33))]; p.dark('front', [(a + 0.012, v - 0.003) for a, v in d], 1.8, 0.45); p.line('front', d, 1.3, col=0.80, tint=0, h=1.4); p.dot('front', d[-1], 1.4, col=0.35, tint=0, h=1.5)
    p.seam('sleeve', [(-1.12, 0.015), (1.12, 0.015)]); y0 = lambda a: float(g.yn(np.arctan2(np.sin(a * pi_ / 2), np.cos(a * pi_ / 2)))); A = np.linspace(0.06, 3.94, 27); R = [[] for _ in range(6)]; trim(p, (414, 70, 511, 170), col=0.5, tint=1); p.stitch('px', [(414, 92), (511, 92)], 0.42); p.dark('px', [(414, 160), (511, 160)], 14, 0.35)
    g.neck(0, 1.5); yk = g.B.nky
    for a in A:
        c = 0.5 + 0.5 * np.cos(a * pi_ / 2); m = min(a, 4 - a); k = sm(0.75, 1.75, m); j = sm(0.05, 0.7, m); o = np.array([np.sin(a * pi_ / 2), 0, np.cos(a * pi_ / 2)]); top = yk + 0.030 - 0.080 * c ** 1.4 + 0.012 * k; R[0].append(g.neck(a, top - 0.030, 0.004)); R[1].append(g.neck(a, top - 0.004, 0.012 + 0.006 * k)); R[2].append(g.neck(a, top + 0.004 * k, 0.018 + 0.012 * j + 0.020 * k)); w1 = g.walk(a, y0(a), 0.020 + 0.012 * j + 0.018 * k, 0.010 + 0.006 * j + 0.034 * k)[0]; R[3].append(w1); R[4].append(g.walk(a, y0(a), 0.034 + 0.020 * j + 0.075 * k, 0.007 + 0.005 * j + 0.036 * k)[0]); R[5].append(g.walk(a, y0(a), 0.042 + 0.028 * j + 0.125 * k, 0.0008)[0])
    G_ = np.array(R); G_ = G_ + 0.0; G_[2:5, 1:-1] = G_[2:5, 1:-1] * 0.6 + (G_[2:5, :-2] + G_[2:5, 2:]) * 0.2; g.strip(G_[1:], (416, 74, 509, 150)); g.strip(G_[[1, 0]], (416, 150, 509, 168), flip=True); return g
@part
def hoodie_m(): hoodie('hoodie_m', 1).finish((1500, 520, 170), weave=0.035).write(cover=Y(1, 0.955), arms='hands')
def shirt_collar(g, col=None, tint=0.0, open_=0.07, off=0.006, stand=0.032, fall=0.042, tip=0.026, yn=None, rect=(416, 176, 508, 226), spread=0.02): g.paint.poly('px', [(rect[0] - 2, rect[1] - 3), (rect[2] + 3, rect[1] - 3), (rect[2] + 3, rect[3] + 3), (rect[0] - 2, rect[3] + 3)], col=col, tint=tint); g.collar(yn or g.yn, open_, stand, fall, tip, rect=rect, off=off, spread=spread); g.paint.dark('px', [(rect[0], rect[3] - 4), (rect[2], rect[3] - 4)], 6, 0.35)
def suit(name, sex, tie='#5a1c22', shirt='#dcdcd6', coat=None, db=False, trench=False):
    kw = dict(chest=0.016, waist=0.020, hemE=0.022, up=0.011, elb=0.014, wrist=0.012, er=0.004, el=0.02, sr=0.02, sl=0.055, pins='nc', sim=dict(stiff=40, bend=90.0, mass=0.6))
    if coat: kw.update(chest=0.024, waist=0.030, hemE=0.030, up=0.017, elb=0.021, wrist=0.018, skirt=(coat, lambda y, a: 1.24 + 0.16 * np.clip((0.98 - y) / 0.45, 0, 1) + 0.022 * np.cos(a * 7), 8), sim=dict(stiff=44, bend=120.0, mass=0.7))
    g = shell(name, sex, 0.99 if coat else 0.895, (1.500, 1.587, 1.598), **kw); y, p, h0 = g.y, g.paint, g.hem; yb = y(1.17) if not db else y(1.21); top = y(1.535); roll = lambda v: float(np.interp(v, [yb, y(1.40), y(1.50), top], [0.0 if not db else 0.02, 0.15, 0.23, 0.27])); opening(g, roll, yb, top, shirt, 0.0)
    if tie: tw = [(-0.030, y(1.488)), (0.030, y(1.488)), (0.024, y(1.462)), (0.058, y(1.24)), (0.050, yb), (-0.050, yb), (-0.058, y(1.24)), (-0.024, y(1.462))]; p.poly('front', tw, col=tie, tint=0, h=1.2, rough=0.6); p.dark('front', tw + tw[:1], 2, 0.4); p.dark('front', [(-0.026, y(1.464)), (0.026, y(1.464))], 1.4, 0.6); [p.line('front', [(-0.055, v), (0.055, v + 0.035)], 0.8, col=np.clip(np.mean(hexc(tie)) * 1.9, 0, 1), tint=0) for v in np.arange(yb, y(1.44), 0.03)]
    else: p.line('front', [(0, y(1.50)), (0, yb)], 1.0, h=0.7); buttons(p, 'front', [(0, v) for v in np.arange(yb + 0.03, y(1.45), 0.075)], 1.1, 0.72)
    wide = 0.30 if not (coat or db) else 0.37
    def outer(v): return float(np.interp(v, [yb, y(1.38), y(1.445), y(1.462), y(1.468), y(1.50), top], [roll(yb) + 0.02, roll(y(1.38)) + wide * 0.72, roll(y(1.445)) + wide * 0.95, roll(y(1.46)) + wide * 0.98, roll(y(1.468)) + wide * 0.72, roll(y(1.50)) + wide * 0.62, roll(top) + wide * 0.45]))
    ys = [top - 0.004, y(1.50), y(1.4695), y(1.4615), y(1.43), y(1.36), y(1.28), yb + 0.005]
    for sd in (1, -1): q = [(sd * outer(v), v) for v in np.linspace(top, yb, 30)]; p.dark('front', q, 2.6, 0.45); p.dark('front', [(sd * roll(y(1.468)), y(1.476)), (sd * outer(y(1.4681)), y(1.466))], 1.0, 0.6); p.stitch('front', [(a - sd * 0.02, v) for a, v in q[6:]], 0.44)
    g.lapel(roll, outer, ys, 0.011 if not coat else 0.014); side = 0.0 if not db else -0.20; fr = [(side - 0.004 + 0.03, yb), (side + 0.03, (y(0.97) if not coat else h0)), (side + (0.10 if not coat else 0.03), h0 - 0.02)]; p.dark('front', fr, 1.6, 0.7); p.line('front', fr, 0.9, h=-2.0); p.stitch('front', [(a - 0.022, v) for a, v in fr], 0.44); br = 2.1 if not coat else 2.6
    if db: buttons(p, 'front', [(sd * 0.20, v) for v in (y(1.19), y(1.09), y(0.99)) for sd in (1, -1)], br, 0.12)
    else: buttons(p, 'front', [(-0.012, v) for v in ((y(1.165), y(1.075)) if not coat else (y(1.165), y(1.05), y(0.93)))], br, 0.12)
    for sd in (1, -1): a0, a1 = sorted((sd * 0.36, sd * 0.78)); v = y(1.035) if not coat else y(0.965); q = [(a0, v), (a1, v), (a1, v - 0.045), (a0, v - 0.045)]; p.poly('front', q, h=1.4); p.dark('front', q[1:] + q[:1], 1.8, 0.42); p.seam('front', [(sd * 0.60, y(1.36)), (sd * 0.56, v)], 0.8, 0.5)
    p.poly('front', [(0.40, y(1.335)), (0.66, y(1.345)), (0.66, y(1.325)), (0.40, y(1.315))], h=0.9); p.dark('front', [(0.40, y(1.315)), (0.66, y(1.325))], 1.2, 0.4)
    if tie and not coat: p.poly('front', [(0.44, y(1.336)), (0.62, y(1.343)), (0.58, y(1.358)), (0.52, y(1.349)), (0.47, y(1.355))], col='#d9d6cc', tint=0, h=1.2)
    p.seam('back', [(0, y(1.56)), (0, h0)], 0.9, 0.7); [p.seam('back', [(sd * 0.62, y(1.40)), (sd * 0.50, y(1.10)), (sd * 0.55, h0)], 0.8, 0.5) for sd in (1, -1)]; p.dark('back', [(0, y(1.02) if not coat else y(0.90)), (0, h0)], 1.6, 0.6); c = g.cuff; p.poly('sleeve', [(-1.12, c - 0.010), (1.12, c - 0.010), (1.12, c + 0.02), (-1.12, c + 0.02)], col=shirt, tint=0); p.dark('sleeve', [(-1.12, c - 0.010), (1.12, c - 0.010)], 1.4, 0.55); buttons(p, 'sleeve', [(-0.60, c - 0.03 - i * 0.017) for i in range(3)], 1.2, 0.12)
    if trench:
        for sd in (1, -1): q = [(sd * 0.95, y(1.47)), (sd * 0.55, y(1.505)), (sd * 0.50, y(1.485)), (sd * 0.95, y(1.445))]; p.poly('front', q, h=1.3); p.dark('front', q + q[:1], 1.4, 0.4)
        p.seam('back', [(-1.12, y(1.31)), (0, y(1.27)), (1.12, y(1.31))], 1.4, 1.4); p.dark('back', [(-1.12, y(1.305)), (0, y(1.265)), (1.12, y(1.305))], 3, 0.35); p.poly('sleeve', [(-1.12, c - 0.075), (1.12, c - 0.075), (1.12, c - 0.045), (-1.12, c - 0.045)], h=1.6); p.dark('sleeve', [(-1.12, c - 0.043), (1.12, c - 0.043)], 1.8, 0.4); cb = g.paint; n = 30; bh = y(1.055); R = [[], [], [], []]; trim(p, (414, 236, 511, 262), col=0.47, tint=1); [p.stitch('px', [(414, v), (511, v)], 0.40) for v in (240, 257)]
        for a in np.linspace(0, 4, n + 1):
            for k, (dy, o) in enumerate(((0.024, 0.001), (0.022, 0.007), (-0.022, 0.007), (-0.024, 0.001))): R[k].append(g.on(a if a <= 2 else a - 4, bh + dy, o)[0])
        R = np.array(R); R[:, -1] = R[:, 0]; g.strip(R, (416, 238, 509, 260), flip=True); p.poly('px', [(414, 266), (446, 266), (446, 290), (414, 290)], col='#3a2a1c', tint=0, rough=0.4, h=1.5); p.poly('px', [(421, 272), (439, 272), (439, 284), (421, 284)], col=0.45, tint=1, h=0); g.boxon(0.10, bh, 0.058, 0.056, 0.008, (415, 267, 445, 289), 0.004)
    g.collar(g.yn, 0.52 if not coat else 0.40, 0.020 if not coat else 0.030, 0.045 if not coat else 0.070, 0.010, rect=(416, 6, 508, 60), off=0.006, spread=0.0, gap=0.015 if not coat else 0.020, rise=-0.012 if not coat else -0.006); p.stitch('px', [(416, 38), (508, 38)], 0.42); shirt_collar(g, shirt, 0.0, 0.05, 0.0015, 0.034, 0.004, 0.044, crew(y(1.512), y(1.590), y(1.601))); return g
@part
def suit_m(): suit('suit_m', 1).finish((1600, 540, 170), weave=0.03).write(cover=Y(1, 0.895), arms='hands')
@part
def pell_m():
    g = suit('pell_m', 1, tie='#23262b', coat=0.56, db=True); y, p = g.y, g.paint; trim(p, (414, 300, 511, 334), col='#5c1a1d', tint=0); [p.line('px', [(x, 300), (x, 334)], 1.0, col='#74292b', tint=0, h=0.5) for x in range(416, 511, 4)]; y0 = lambda a: float(g.yn(np.arctan2(np.sin(a * pi_ / 2), np.cos(a * pi_ / 2)))); g.neck(0, 1.5); base = lambda a: g.neck(a, g.B.nky + 0.022 - 0.066 * (0.5 + 0.5 * np.cos(a * pi_ / 2)) ** 1.4, 0.020); g.tube_ring(np.linspace(0.02, 3.98, 22), base, lambda a: 0.018 + 0.003 * np.sin(a * 5), (416, 302, 509, 332)); [g.grid([[(sd * (0.10 + 0.05 * k), v, 0.006 + (0.012 if k in (1, 2) else 0)) for k in range(4)] for v in np.linspace(y(1.50), y(1.22), 5)], uvr=(416, 302, 509, 332), lv=0) for sd in (1, -1)]; g.finish((1900, 620, 200), weave=0.05).write(cover=Y(1, 0.80), arms='hands')
def bomber(name, sex, band=True):
    g = shell(name, sex, 0.985, (1.500, 1.584, 1.595), chest=0.026, waist=0.040, hemE=0.012, up=0.022, elb=0.028, wrist=0.008, er=0.03, el=0.09, sr=0.06, sl=0.13, pins='nch', sim=dict(stiff=22, bend=22.0, mass=0.4)); y, p, h0 = g.y, g.paint, g.hem; ribs(g, h0, h0 + 0.055); ribs(g, g.cuff - 0.055, g.cuff, ('sleeve',)); p.poly('front', [(-0.03, h0), (0.03, h0), (0.03, y(1.53)), (-0.03, y(1.53))], h=0.9); p.dark('front', [(0.03, h0), (0.03, y(1.53))], 1.4, 0.5); p.line('front', [(0, h0), (0, y(1.52))], 1.4, col=0.62, tint=0, h=1.4, rough=0.3); [p.line('front', [(-0.007, v), (0.007, v)], 0.4, col=0.2, tint=0) for v in np.arange(h0, y(1.52), 0.005)]
    for sd in (1, -1): q = [(sd * 0.34, y(1.17)), (sd * 0.52, y(1.06))]; p.poly('front', [(a + dx, v) for (a, v), dx in ((q[0], 0), (q[1], 0), (q[1], 0.045 * sd), (q[0], 0.045 * sd))], h=1.2); p.dark('front', q, 2.0, 0.5); p.seam('front', [(sd * 0.45, y(1.50)), (sd * 0.97, y(1.38))], 0.9, 0.7)
    for k in range(4): x = -0.21 + k * 0.105; p.line('back', [(x + 0.01, y(1.355)), (x - 0.01, y(1.205))], 6.5, col='#c9a21c', tint=0, h=0.4)
    p.line('back', [(-0.33, y(1.235)), (0.26, y(1.325))], 6.0, col='#c9a21c', tint=0, h=0.4); p.shade('back', [(-0.4, y(1.37)), (0.35, y(1.37)), (0.35, y(1.19)), (-0.4, y(1.19))], 0.08, 5); trim(p, (414, 70, 511, 110), col=0.44, tint=1); [p.line('px', [(x, 70), (x, 110)], 0.8, h=-0.8) for x in range(414, 512, 3)]; y0 = lambda a: float(g.yn(np.arctan2(np.sin(a * pi_ / 2), np.cos(a * pi_ / 2)))); g.neck(0, 1.5); base = lambda a: g.neck(a, g.B.nky + 0.014 - 0.062 * (0.5 + 0.5 * np.cos(a * pi_ / 2)) ** 1.4, 0.016); g.tube_ring(np.linspace(0.04, 3.96, 26), base, lambda a: 0.015, (416, 72, 509, 108))
    if band:
        trim(p, (414, 180, 511, 212), col='#d8ae1e', tint=0); [p.stitch('px', [(414, v), (511, v)], '#8a6d10', tint=0) for v in (184, 208)]; [p.line('px', [(452 + i * 5, 188), (451 + i * 5, 204)], 1.6, col=0.08, tint=0) for i in range(4)]; p.line('px', [(449, 199), (470, 193)], 1.6, col=0.08, tint=0); R = [[], [], [], []]
        for b in np.linspace(-1, 1, 19):
            for k, (t, o) in enumerate(((0.120, 0.001), (0.124, 0.006), (0.194, 0.006), (0.198, 0.001))): R[k].append(g.on_arm(b, t, o)[0])
        R = np.array(R); R[:, -1] = R[:, 0]; g.strip(R, (416, 182, 509, 210)); q = g.extra[-1][0]; c = nz(q['P'] - g.B.sh - np.outer((q['P'] - g.B.sh) @ nz(g.B.el - g.B.sh), nz(g.B.el - g.B.sh))); 
        if (q['N'] * c).sum() < 0: q['I'] = q['I'][:, [0, 2, 1]]; q['N'] = -q['N']
    return g
@part
def bomber_m(): bomber('bomber_m', 1).finish((1500, 520, 170), rough=0.5, weave=0.02).write(cover=Y(1, 0.985), arms='hands')
# ------------------------------------------------------------------ working clothes, uniforms, casual shirts
def checks(p, k=1.0, col=0.18, charts=((2, 2, 204, 336), (208, 2, 410, 336), (2, 340, 330, 510))):
    """Woven check over the main panels: broad and narrow bars both ways"""
    n = p.n; m = np.zeros((n, n), 'f4'); X = np.arange(n) / SS
    for x0, y0, x1, y1 in charts:
        u, v = X - x0, X - y0; bx = lambda t, w: ((t % 30) < 11) * 0.42 + (((t + 6) % 30) < 2.0) * 0.5; q = (bx(u, 0)[None, :] + bx(v * 0.95, 0)[:, None]) * 0.5; m[int(y0 * SS):int(y1 * SS), int(x0 * SS):int(x1 * SS)] = q[int(y0 * SS):int(y1 * SS), int(x0 * SS):int(x1 * SS)]
    p.col = Image.composite(Image.new('RGB', p.col.size, tuple(int(255 * c) for c in (hexc(col) if isinstance(col, str) else np.ones(3) * col))), p.col, Image.fromarray((np.clip(m * k, 0, 1) * 255).astype('u1')))
def blobs(p, cols, n, r, seed=1, box=(2, 2, 410, 510), tint=0, petal=True):
    g = np.random.default_rng(seed)
    for _ in range(n):
        x, y, q, c, a = g.uniform(box[0], box[2]), g.uniform(box[1], box[3]), g.uniform(*r), cols[g.integers(len(cols))], g.uniform(0, 6.28)
        if petal: [p.dot('px', (x + np.cos(a + i * 1.257) * q * 0.75, y + np.sin(a + i * 1.257) * q * 0.75), q * 0.55, col=c, tint=tint) for i in range(5)]; p.dot('px', (x, y), q * 0.35, col='#e8d9a0', tint=0)
        else: p.poly('px', [(x + np.cos(a + i * 0.785) * q * g.uniform(0.6, 1.2), y + np.sin(a + i * 0.785) * q * g.uniform(0.5, 1.0)) for i in range(8)], col=c, tint=tint)
def button_front(g, y0, y1, a=0.0, n=7, col=0.72): p = g.paint; p.seam('front', [(a + 0.055, y0), (a + 0.055, y1)], 0.9, 0.9); p.stitch('front', [(a - 0.055, y0), (a - 0.055, y1)], 0.42); buttons(p, 'front', [(a, v) for v in np.linspace(y0 + 0.02, y1 - 0.03, n)], 1.1, col)
def shirt(name, sex, tuck=False, roll=None, **k):
    kw = dict(chest=0.011, waist=0.024, hemE=0.024 if not tuck else 0.001, up=0.011, elb=0.015, wrist=0.008, er=0.006, el=0.05 if tuck else 0.02, sr=0.02, sl=0.09, pins='nch' if tuck else 'nc', sim=dict(stiff=24, bend=26.0, mass=0.4)); kw.update(k)
    if roll: kw.update(cuff=roll, wrist=0.014)
    g = shell(name, sex, 1.035 if tuck else 0.90, **kw); p, y = g.paint, g.y; c = g.cuff
    if roll: p.poly('sleeve', [(-1.12, c - 0.05), (1.12, c - 0.05), (1.12, c + 0.02), (-1.12, c + 0.02)], h=1.6); p.dark('sleeve', [(-1.12, c - 0.052), (1.12, c - 0.052)], 2.2, 0.45); p.seam('sleeve', [(-1.12, c - 0.026), (1.12, c - 0.026)], 0.9, 0.7)
    else: p.seam('sleeve', [(-1.12, c - 0.058), (1.12, c - 0.058)], 1.2, 1.2); p.stitch('sleeve', [(-1.12, c - 0.006), (1.12, c - 0.006)], 0.42); buttons(p, 'sleeve', [(-0.6, c - 0.03)], 1.1, 0.7)
    p.seam('back', [(-1.12, y(1.43)), (1.12, y(1.43))], 1.0, 0.8); p.seam('back', [(0, y(1.43)), (0, y(1.25))], 1.0, 0.5); p.seam('front', [(-1.12, y(1.475)), (1.12, y(1.475))], 0.9, 0.6)
    if not tuck: hemline(g, 0.014)
    return g
@part
def flannel_m():
    g = shirt('flannel_m', 1, roll=0.36); checks(g.paint, 1.0, 0.10); button_front(g, g.hem, g.y(1.50)); [pocket(g.paint, 'front', *sorted((sd * 0.30, sd * 0.62)), g.y(1.37), g.y(1.25), 0.035, 0.012) for sd in (1, -1)]; trim(g.paint, (414, 176, 511, 228), col=0.46, tint=1); checks(g.paint, 0.8, 0.10, ((414, 174, 511, 230),)); g.collar(g.yn, 0.06, 0.030, 0.048, 0.026, rect=(416, 176, 508, 226), spread=0.05); g.finish((1550, 520, 170), weave=0.04).write(cover=Y(1, 0.90), arms='arms')
@part
def oldman_m():
    g = shirt('oldman_m', 1, hemE=0.026, waist=0.034, chest=0.017, up=0.017, elb=0.021); p, y = g.paint, g.y; edge = lambda v: float(np.interp(v, [y(1.22), y(1.50)], [0.03, 0.27])); opening(g, edge, y(1.22), y(1.53), '#b8bfc4'); button_front_ = None; [p.line('px', [(x, 2), (x, 510)], 0.55, h=-0.5) for x in range(2, 412, 5)]; opening(g, edge, y(1.22), y(1.53), '#b8bfc4'); p.line('front', [(0, y(1.5)), (0, y(1.23))], 1.0, h=0.6); buttons(p, 'front', [(0, v) for v in (y(1.44), y(1.36), y(1.28))], 1.0, 0.8)
    for sd in (1, -1): p.line('front', [(sd * (edge(v) + 0.045), v) for v in np.linspace(y(1.52), y(1.22), 14)], 7, col=0.40, tint=1, h=0.9)
    p.line('front', [(0.0, y(1.22)), (0.0, g.hem)], 9, col=0.40, tint=1, h=0.9); buttons(p, 'front', [(0.0, v) for v in np.linspace(y(1.20), y(0.96), 5)], 1.9, '#4a3222'); [pocket(p, 'front', *sorted((sd * 0.34, sd * 0.74)), y(1.08), y(0.955), 0, 0) for sd in (1, -1)]; ribs(g, g.hem, g.hem + 0.05); ribs(g, g.cuff - 0.05, g.cuff, ('sleeve',)); shirt_collar(g, '#b8bfc4', 0.0, 0.06, 0.004, 0.030, 0.036, 0.024); g.finish((1500, 520, 170), weave=0.05).write(cover=Y(1, 0.90), arms='hands')
def hivis(name, sex):
    g = shirt(name, sex, hemE=0.030, waist=0.034, chest=0.018, up=0.013); p, y = g.paint, g.y; V = '#c9d41e'; S = '#b9bdc2'
    for c in ('front', 'back'):
        side = [(1.12, y(1.30)), (1.12, y(1.60))]; q = side + [(-a, v) for a, v in side[::-1]] + [(-1.12, g.hem - 0.02), (1.12, g.hem - 0.02)]; p.poly(c, q, col=V, tint=0, h=1.0, rough=0.7); p.poly('sleeve', [(-1.12, -0.1), (1.12, -0.1), (1.12, 0.026), (-1.12, 0.026)], col=V, tint=0, h=1.0); p.line('sleeve', [(-1.12, 0.026), (1.12, 0.026)], 2.6, col='#3a3d20', tint=0, h=0.8)
        for v in (y(1.22), y(1.05)): p.poly(c, [(-1.12, v), (1.12, v), (1.12, v - 0.052), (-1.12, v - 0.052)], col=S, tint=0, h=0.7, rough=0.30); [p.stitch(c, [(-1.12, w), (1.12, w)], 0.5, tint=0) for w in (v - 0.003, v - 0.049)]
        for sd in (1, -1): p.poly(c, [(sd * 0.42, y(1.60)), (sd * 0.56, y(1.60)), (sd * 0.56, y(1.22)), (sd * 0.42, y(1.22))], col=S, tint=0, h=0.7, rough=0.30)
    p.poly('front', [(-0.27, y(1.53)), (0.27, y(1.53)), (0.03, y(1.33)), (-0.03, y(1.33))], col=0.5, tint=1); p.dark('front', [(-0.27, y(1.53)), (-0.03, y(1.33)), (0.03, y(1.33)), (0.27, y(1.53))], 1.6, 0.4); p.line('front', [(0, y(1.33)), (0, g.hem)], 2.2, col=0.25, tint=0, h=1.0, rough=0.4); p.text('back', (0, y(1.13)), 'PORT WORKS', 10, '#2b2d18', wx=0.66); pocket(p, 'front', 0.30, 0.62, y(1.37), y(1.265), 0, 0, 0.3, 0); p.poly('front', [(-0.60, y(1.375)), (-0.34, y(1.375)), (-0.34, y(1.295)), (-0.60, y(1.295))], col=0.12, tint=0, h=1.4); shirt_collar(g, 0.48, 1.0, 0.06, 0.005, 0.030, 0.046, 0.026); return g
@part
def hivis_m(): hivis('hivis_m', 1).finish((1500, 520, 170), weave=0.03).write(cover=Y(1, 0.90), arms='hands')
def police(name, sex):
    g = shirt(name, sex, tuck=True, waist=0.022); p, y = g.paint, g.y; K = '#16181c'; button_front(g, g.hem, y(1.50), col=0.55); [pocket(p, 'front', *sorted((sd * 0.28, sd * 0.62)), y(1.40), y(1.29), 0.036, 0.012) for sd in (1, -1)]
    for c in ('front', 'back'):                                      # body armour over the shirt
        side = [(0.98, y(1.09)), (1.00, y(1.31)), (0.74, y(1.37)), (0.56, y(1.49)), (0.52, y(1.56))]; nk = [(0.30, y(1.56)), (0.26, y(1.45)), (0, y(1.425))] if c == 'front' else [(0.30, y(1.56)), (0.2, y(1.53)), (0, y(1.52))]; h = side + nk; q = h + [(-a, v) for a, v in h[::-1]]; p.poly(c, q, col=K, tint=0, h=2.6, rough=0.75); p.dark(c, q + q[:1], 2.4, 0.5); [p.seam(c, [(-0.95, v), (0.95, v)], 1.0, 0.8) for v in np.arange(y(1.12), y(1.30), 0.027)]
    p.text('back', (0, y(1.36)), 'POLICE', 17, '#e9e9e4', wx=0.85); p.text('front', (0.0, y(1.385)), 'POLICE', 9, '#e9e9e4', wx=0.8); b = [(0.40, y(1.425)), (0.52, y(1.418)), (0.52, y(1.375)), (0.46, y(1.352)), (0.40, y(1.375))]; p.poly('front', b, col='#c5a13a', tint=0, h=2.2, rough=0.25); p.dot('front', (0.46, y(1.392)), 2.6, col='#7e6420', tint=0, h=1.0); p.poly('sleeve', [(-0.24, 0.085), (0.24, 0.085), (0.24, 0.14), (0, 0.16), (-0.24, 0.14)], col='#c5a13a', tint=0, h=0.8); p.poly('sleeve', [(-0.18, 0.092), (0.18, 0.092), (0.18, 0.135), (0, 0.150), (-0.18, 0.135)], col='#1d2c49', tint=0)
    trim(p, (414, 270, 511, 336), col=K, tint=0, rough=0.7); [p.line('px', [(414, v), (511, v)], 0.8, h=-1.0) for v in (285, 300, 318)]; p.poly('px', [(470, 274), (508, 274), (508, 332), (470, 332)], col=0.16, tint=0, h=1.0); p.line('px', [(476, 282), (502, 282)], 2, col=0.35, tint=0); [p.line('px', [(476, v), (502, v)], 1.2, col=0.05, tint=0) for v in range(294, 326, 5)]
    for a in (-0.42, -0.15, 0.15): g.boxon(a, y(1.165), 0.062, 0.105, 0.026, (418, 272, 462, 332), 0.010)
    g.boxon(0.52, y(1.29), 0.055, 0.105, 0.030, (470, 274, 508, 332), 0.010); shirt_collar(g, 0.47, 1.0, 0.06, 0.005, 0.030, 0.044, 0.026); return g
@part
def police_m(): police('police_m', 1).finish((1500, 520, 170), weave=0.03).write(arms='hands', tuck=1)
@part
def police_f(): police('police_f', 0).finish((1500, 520, 170), weave=0.03).write(arms='hands', tuck=1)
# ------------------------------------------------------------------ women's tops
@part
def tee_f(): finish_tee(tee('tee_f', 0, loose=0.55, neck=crew(Y(0, 1.480), Y(0, 1.578), Y(0, 1.590)), hem=0.955, cuff=body_(0).l1 * 0.55), 0.955)
@part
def hoodie_f(): hoodie('hoodie_f', 0, True).finish((1500, 520, 170), weave=0.035).write(cover=Y(0, 0.955), arms='hands')
@part
def blazer_f(): suit('blazer_f', 0, tie=None, shirt='#e4dfd6').finish((1600, 540, 170), weave=0.03).write(cover=Y(0, 0.895), arms='hands')
@part
def haran_f(): suit('haran_f', 0, tie=None, shirt='#39424f', coat=0.60, db=True, trench=True).finish((1900, 620, 200), weave=0.035).write(cover=Y(0, 0.82), arms='hands')
@part
def coat_f():
    g = suit('coat_f', 0, tie=None, shirt='#c9bfae', coat=0.62); g.finish((1800, 600, 200), weave=0.07).write(cover=Y(0, 0.84), arms='hands')
@part
def blouse_f(): g = shirt('blouse_f', 0, tuck=True, chest=0.010, waist=0.018, up=0.013, elb=0.019); button_front(g, g.hem, g.y(1.47)); shirt_collar(g, 0.52, 1.0, 0.13, 0.005, 0.026, 0.044, 0.034, spread=0.12); g.finish((1500, 520, 170), weave=0.02).write(arms='hands', tuck=1)
def biker(name, sex, tee_='#c4bfb4'):
    g = shell(name, sex, 1.030, (1.440, 1.586, 1.598), chest=0.014, waist=0.016, hemE=0.012, up=0.012, elb=0.016, wrist=0.009, er=0.006, el=0.045, sr=0.02, sl=0.09, pins='nch', sim=dict(stiff=38, bend=50.0, mass=0.6)); y, p, h0 = g.y, g.paint, g.hem; edge = lambda v: float(np.interp(v, [h0, y(1.14), y(1.30), y(1.42), y(1.50)], [0.13, 0.13, 0.17, 0.27, 0.36])); opening(g, edge, h0 - 0.02, y(1.52), tee_); nk = crew(y(1.44), y(1.55), y(1.58)); q = curve(nk, -0.45, 0.45); p.dark('front', q, 1.6, 0.35); M_ = '#a9a59b'
    p.ro = Image.new('L', p.ro.size, int(255 * 0.42)); opening(g, edge, h0 - 0.02, y(1.52), tee_, rough=0.85); outer = lambda v: float(np.interp(v, [y(1.24), y(1.41), y(1.43), y(1.52)], [edge(y(1.24)) + 0.02, edge(y(1.41)) + 0.33, edge(y(1.43)) + 0.22, edge(y(1.52)) + 0.14])); ys = [y(1.515), y(1.47), y(1.432), y(1.412), y(1.36), y(1.30), y(1.245)]
    for sd in (1, -1):
        l = [(sd * outer(v), v) for v in np.linspace(y(1.52), y(1.24), 24)]; p.dark('front', l, 2.8, 0.55); p.stitch('front', [(a - 0.025 * sd, v) for a, v in l], 0.36); z = [(sd * (edge(v) + 0.012), v) for v in np.linspace(y(1.40), h0, 14)]; p.line('front', z, 1.8, col=M_, tint=0, h=1.0, rough=0.25); [p.dot('front', (sd * (edge(v) + 0.012), v), 0.35, col=0.2, tint=0) for v in np.arange(h0, y(1.40), 0.007)]; k = [(sd * 0.46, y(1.17)), (sd * 0.60, y(1.08))]; p.line('front', k, 2.0, col=M_, tint=0, h=1.0, rough=0.25); p.dark('front', [(a + 0.02 * sd, v) for a, v in k], 1.8, 0.5); p.seam('front', [(sd * 0.72, y(1.42)), (sd * 0.60, h0)], 1.0, 0.8); p.seam('back', [(sd * 0.62, y(1.44)), (sd * 0.42, h0)], 1.0, 0.8)
    for sd in (1,): p.line('front', [(0.44, y(1.355)), (0.66, y(1.375))], 1.8, col=M_, tint=0, h=1.0, rough=0.25)
    p.seam('back', [(-1.12, y(1.41)), (1.12, y(1.41))], 1.0, 0.9); g.lapel(edge, outer, ys, 0.011); [p.seam(c, [(-1.12, h0 + 0.035), (1.12, h0 + 0.035)], 1.1, 1.0) for c in ('front', 'back')]; c = g.cuff; p.line('sleeve', [(0.75, c - 0.10), (0.75, c)], 1.8, col=M_, tint=0, h=1.0, rough=0.25); [p.seam('sleeve', [(-0.35, g.B.l1 - 0.06 + i * 0.016), (0.35, g.B.l1 - 0.06 + i * 0.016)], 0.9, 1.0) for i in range(8)]; [p.seam('sleeve', [(x, 0.03), (x, c)], 0.9, 0.7) for x in (-0.42, 0.42)]; trim(p, rough=0.42, col=0.5); collar_trim(p, col=0.36); g.collar(g.yn, 0.34, 0.026, 0.052, 0.016, rect=(416, 6, 508, 60), off=0.007, gap=0.016, rise=-0.002, slack=0.022); g.placket(edge, h0, y(1.24), 0.10, 0.010); return g
@part
def wren_f(): biker('wren_f', 0).finish((1700, 560, 170), weave=0.03, worn=1.2, relief=1.1).write(cover=Y(0, 1.030), arms='hands')
def tank(name, sex, hem=0.965, loose=0.35):
    y = lambda v: Y(sex, v); g = Garment(name, sex, y1=y(1.60), y0=y(hem) - 0.02); yn = crew(y(1.440), y(1.560), y(1.500)); c_ = g.B.sh + [0.030, -0.018, 0.0]; g.keep(lambda g: np.where(np.abs(g.P[:, 0]) > 0.05, np.linalg.norm((g.P * [1, 1, 1] * np.column_stack([np.sign(g.P[:, 0] + 1e-9), np.ones(len(g.P)), np.ones(len(g.P))]) - c_) * [1, 0.86, 0.55], axis=1) - 0.088, 0.05)); big = None; g.cut(hem=y(hem), neck=neckring(yn)); g.hem = y(hem); g.shape(lambda g, a, yy, aw, t: 0.0085 + 0.012 * loose * sm(y(1.30), y(1.05), yy), pattern(lambda v: 0.0, 0.02, 0, 0), lambda g: edge_pin(g, lambda P: P[:, 1] > y(1.30), 0.02)); g.run(frames=20, stiff=24, bend=24.0, mass=0.35); p = g.paint; hemline(g, 0.02)
    b = border(g.F, len(g.P)); q = g.P[b]; q = q[q[:, 1] > y(1.25)]; tr = cKDTree(q); 
    for c in ('front', 'back'): cv = curve(yn, -0.8, 0.8) if c == 'front' else curveb(yn, -0.8, 0.8); p.stitch(c, [(a, v - 0.014) for a, v in cv], 0.40)
    return g
@part
def tank_f(): tank('tank_f', 0).finish((900, 340, 120), weave=0.02).write(cover=Y(0, 0.965), arms='armsfull')
@part
def dress_f():
    y = lambda v: Y(0, v); g = Garment('dress_f', 0, y1=y(1.60), y0=y(0.58) - 0.02); yn = crew(y(1.450), y(1.572), y(1.560)); g.cut(hem=y(0.99), neck=neckring(yn), cuff=0.10); g.skirt(y(0.58), lambda yy, a: 1.05 + 0.60 * np.clip((y(1.0) - yy) / 0.42, 0, 1) + 0.09 * np.cos(a * 8) * sm(y(0.98), y(0.62), yy), 9, 0.70); g.hem = y(0.58); sk = lambda P: sm(y(1.0), y(0.94), P[:, 1]); g.shape(lambda g, a, yy, aw, t: (0.007 + 0.008 * sm(0.0, 0.1, t) * aw) * (1 - sk(g.P)), pattern(lambda v: 0.0, 0.01, 0.02, 0.02), lambda g: np.maximum(edge_pin(g, lambda P: P[:, 1] > y(1.40), 0.02), 0.9 * gs(g.P[:, 1] - y(1.115), 0.018) * (g.armw() < 0.1))); g.run(frames=24, stiff=18, bend=14.0, mass=0.35, sym=lambda g: g.armw()); p = g.paint; blobs(p, ['#e9e2d2', '#d9b26a', '#c9707a'], 330, (3.0, 6.2), 4); hemline(g, 0.014); [p.seam(c, [(-1.12, y(1.125)), (1.12, y(1.125))], 1.0, 0.8) for c in ('front', 'back')]; [p.seam(c, [(-1.12, y(1.10)), (1.12, y(1.10))], 1.0, 0.8) for c in ('front', 'back')]; p.stitch('sleeve', [(-1.1, 0.086), (1.1, 0.086)], 0.42); g.finish((1700, 560, 180), weave=0.02).write(cover=Y(0, 0.80), arms='armsfull', dress=1)
# ------------------------------------------------------------------ bottoms
def bottom(g, tris=(1400, 480, 150), **k): meta = {'hem': round(float(getattr(g, 'hem', None) or 0.11), 3), **k.pop('meta', {})}; g.finish(tris, **k).write(**meta)
@part
def jeans_f(): bottom(trousers('jeans_f', 0, fit=0.55, belt='#2b2320', stack=0.05), worn=1.0, weave=0.055)
@part
def chinos_m(): bottom(trousers('chinos_m', 1, denim=False, fit=1.0, belt='#1d1512'), weave=0.03)
@part
def trousers_f(): bottom(trousers('trousers_f', 0, denim=False, fit=0.85, flare=1.2, belt=None), weave=0.03)
def cargo_(g):
    p, B = g.paint, g.B; v = B.kn[1] + 0.22
    for c, s_ in (('front', 1), ('back', 1)): q = (0.62, 1.12); pocket(p, c, *q, v, v - 0.17, 0.055, 0.0, 0.40, 1, 1.8)
    p.poly('front', [(-0.45, B.kn[1] + 0.10), (0.62, B.kn[1] + 0.10), (0.58, B.kn[1] - 0.12), (-0.42, B.kn[1] - 0.12)], h=0.9); p.stitch('front', [(-0.43, B.kn[1] + 0.09), (0.60, B.kn[1] + 0.09), (0.56, B.kn[1] - 0.11), (-0.40, B.kn[1] - 0.11), (-0.43, B.kn[1] + 0.09)], 0.40); p.shade('front', [(-0.3, B.kn[1] + 0.05), (0.45, B.kn[1] + 0.05), (0.42, B.kn[1] - 0.06), (-0.28, B.kn[1] - 0.06)], 0.14, 9, True); return g
@part
def cargo_m(): bottom(cargo_(trousers('cargo_m', 1, denim=False, fit=1.25, flare=1.0, belt='#26221c')), weave=0.045, worn=0.6)
def duty(name, sex):
    g = cargo_(trousers(name, sex, denim=False, fit=1.0, belt=None)); y, p = (lambda v: Y(sex, v)), g.paint; v = y(1.045) - 0.018; belt_(g, v, '#101113', 0.050, '#6f7074', 0.009); p.poly('px', [(406, 20), (511, 20), (511, 300), (406, 300)], col='#131417', tint=0, rough=0.5); [p.seam('px', [(406, q), (511, q)], 1.0, 1.0) for q in (60, 130, 215)]; [p.stitch('px', [(410, q), (508, q)], 0.3, tint=0) for q in (26, 64, 134)]; p.poly('px', [(414, 220), (460, 220), (460, 296), (414, 296)], col=0.13, tint=0, h=1.4, rough=0.35); p.line('px', [(436, 222), (436, 294)], 1.0, col=0.28, tint=0)
    for a, w, h, d in ((-1.02, 0.050, 0.15, 0.045), (0.55, 0.045, 0.075, 0.030), (0.80, 0.045, 0.075, 0.030), (1.45, 0.075, 0.075, 0.035), (2.0, 0.060, 0.080, 0.032), (-1.55, 0.05, 0.10, 0.035)): g.boxon(a if a <= 2 else a - 4, v - h * 0.36, w, h, d, (414, 66, 456, 126) if h < 0.12 else (414, 220, 460, 296), 0.008)
    return g
@part
def duty_m(): bottom(duty('duty_m', 1), weave=0.03)
@part
def duty_f(): bottom(duty('duty_f', 0), weave=0.03)
def shorts(name, sex, hem, denim, belt=None, fit=1.3):
    g = trousers(name, sex, hem=hem, fit=fit, flare=1.0, denim=denim, belt=belt, stack=0.01, bend=60.0); p = g.paint
    if not denim: [p.line('front', [(sd * 0.05 - 0.2, Y(sex, 1.02)), (sd * 0.07 - 0.2, Y(sex, 0.94))], 1.0, col=0.85, tint=0, h=1.0) for sd in (1,)]
    return g
@part
def shorts_m(): bottom(shorts('shorts_m', 1, 0.565, False), (900, 320, 110), weave=0.03, meta=dict(legs='legs'))
@part
def shorts_f(): bottom(shorts('shorts_f', 0, Y(0, 0.70), True, '#5a4030', 0.7), (800, 300, 100), weave=0.055, worn=1.0, meta=dict(legs='legs'))
@part
def joggers_m():
    g = trousers('joggers_m', 1, hem=0.105, denim=False, fit=1.25, flare=0.55, belt=None, stack=0.05, bend=36.0); p = g.paint; [p.poly(c, [(0.84, 1.1), (1.12, 1.1), (1.12, 0.0), (0.84, 0.0)], col=0.85, tint=0) for c in ('front', 'back')]; [p.seam(c, [(0.84, 1.0), (0.84, 0.1)], 0.8, 0.6) for c in ('front', 'back')]
    for c in ('front', 'back'): q = [(-1.12, 0.16), (1.12, 0.16), (1.12, 0.09), (-1.12, 0.09)]; p.poly(c, q, col=0.42, tint=1); [p.line(c, [(a, 0.16), (a, 0.09)], 0.5, h=-0.6) for a in np.linspace(-1.1, 1.1, 50)]; p.seam(c, q[:2], 1.0, 1.0)
    bottom(g, weave=0.03)
@part
def leggings_f(): g = trousers('leggings_f', 0, hem=0.115, denim=False, fit=0.16, flare=0.4, belt=None, stack=0.0, bend=60.0); p = g.paint; [p.poly(c, [(0.80, 0.98), (0.92, 0.98), (0.92, 0.0), (0.80, 0.0)], col=0.78, tint=1) for c in ('front', 'back')]; bottom(g, (1100, 380, 130), weave=0.02)
@part
def skirt_f():
    y = lambda v: Y(0, v); g = Garment('skirt_f', 0, 'dress', y1=y(1.10), y0=y(0.60) - 0.02, slot=BOT); g.cut(hem=y(0.97), waist=y(1.050)); g.skirt(y(0.60), lambda yy, a: 1.05 + 0.12 * np.clip((y(1.0) - yy) / 0.38, 0, 1), 8, 0.85); g.hem = y(0.60); g.shape(lambda g, a, yy, aw, t: 0.013 * (1 - sm(y(0.98), y(0.92), yy)), pattern(lambda v: 0.0, 0.0, 0, 0), lambda g: edge_pin(g, lambda P: P[:, 1] > y(1.0), 0.05)); g.run(frames=22, stiff=36, bend=70.0, mass=0.5); p = g.paint; hemline(g, 0.018); [p.seam(c, [(-1.12, y(1.035)), (1.12, y(1.035))], 1.0, 0.9) for c in ('front', 'back')]; p.seam('back', [(0, y(1.05)), (0, g.hem)], 1.0, 0.8); [p.seam('front', [(sd * 0.5, y(1.035)), (sd * 0.46, y(0.92))], 0.9, 0.7) for sd in (1, -1)]; bottom(g, (900, 320, 110), weave=0.03, meta=dict(legs='legs'))
# ------------------------------------------------------------------ bare arms, hands and legs
def nails(P, V, W): return 0
def limbs(sex):
    """One texture for hands (left half), arms and legs; meshes for hands, short-sleeve arms, full arms and legs."""
    name = 'skin_' + ('m' if M(sex) else 'f'); B = body_(sex); V, W = B.V, B.W; F, T = H.tris(BG['body']); N = H.vnormals(V, F); f = V[F].mean(1); hw = W[F][:, :, [BI[k + '_' + q] for k in ('hand', 'thumb', 'index1', 'index2', 'grip1', 'grip2') for q in 'lr']].sum(2).mean(1); aw = W[F][:, :, [BI[k + '_' + q] for k in ('uarm', 'farm') for q in 'lr']].sum(2).mean(1); u0 = BT[T[:, 0]]; handi = (u0[:, 1] < 0.20) & (u0[:, 0] > 0.36) & (u0[:, 0] < 0.764); t, fb, *_ = B.arm_at(f); uv = {}; ch = np.full(len(F), -1); ch[handi] = 0; armf = (~handi) & (hw + aw > 0.5); ch[armf] = 1 + (fb[armf] < 0); la, _, _ = B.leg_at(f); legf = (f[:, 1] < B.crotch - 0.085) & (f[:, 1] > 0.06) & (aw + hw < 0.2); ch[legf] = 3 + (np.abs(la[legf]) > pi_ / 2); y9 = H.joint(V, 'joint-neck')[1]; shf = (~handi) & (ch < 0) & (f[:, 1] > y9 - 0.24) & (f[:, 1] < y9 + 0.02) & (np.abs(f[:, 0]) > 0.035) & (u0[:, 0] < 0.60); ch[shf] = 5 + (N[F[shf]].mean(1)[:, 2] < 0); over = (ch > 0) & (ch < 3) & (t < 0.045); F = np.vstack([F, F[over]]); T = np.vstack([T, T[over]]); ch = np.concatenate([ch, 5 + (N[F[:len(ch)][over]].mean(1)[:, 2] < 0)]); vt, vb, *_ = B.arm_at(V); vl, _, _ = B.leg_at(V)
    def co(v, tx, c, left):
        if c >= 5: return ((266 if c == 5 else 390) + np.clip((abs(V[v, 0]) - 0.02) / 0.20, 0, 1) * 116, 46 - np.clip((V[v, 1] - y9 + 0.25) / 0.29, 0, 1) * 42)
        if c == 0: u, w = BT[tx]; u = (u - 0.5700) if u > 0.5625 else (0.5550 - u); return (4 + u / 0.194 * 248, 508 - (w - 0.010) / 0.188 * 240)
        if c in (1, 2): m = pi_ / 2 * (1 if c == 1 else -1); b = m + np.arctan2(np.sin(vb[v] - m), np.cos(vb[v] - m)); return (4 + (b / pi_ + 1.08) / 2.16 * 246, 8 + np.clip(vt[v] / 0.60, -0.01, 1.02) * 236)
        m = 0 if c == 3 else pi_; a = m + np.arctan2(np.sin(vl[v] - m), np.cos(vl[v] - m)); return (262 + (a / pi_ + 0.58) / 2.16 * 246, 6 + (B.crotch - V[v, 1]) / (B.crotch - 0.04) * 500)
    key, G, K = {}, [], []
    for i in np.nonzero(ch >= 0)[0]:
        g = []
        for v, tx in zip(F[i], T[i]):
            k = (v, ch[i], tx if ch[i] == 0 else 0)
            if k not in key: key[k] = len(K); K.append((v, co(v, tx, ch[i], 1)))
            g.append(key[k])
        G.append(g)
    G = np.array(G); vi = np.array([k[0] for k in K]); U = np.array([k[1] for k in K]) / Z; cf = ch[ch >= 0]; Pv = V[vi]; ao = H.occlusion(V[np.unique(vi)], N[np.unique(vi)], V, F, 32, 0.06); full = np.ones(len(V)); full[np.unique(vi)] = ao; nl_ = mask('mpfb_fingernails'); mh = np.zeros((len(vi), 2)); f0 = {}
    for a, b in zip(F.ravel(), T.ravel()): f0.setdefault(a, b)
    nlv = np.array([nl_(BT[f0[v]][None])[0] for v in vi]); 
    # light meshes per piece
    def low(sel, goals, wfn=None):
        FF = G[sel]; u, inv = np.unique(FF, return_inverse=True); wv = np.ones(len(u)) if wfn is None else wfn(u); red = H.reduce(Pv[u], inv.reshape(-1, 3), goals[0], wv, None, None, goals[1:]); return [u[r] for r in red]
    fT = np.array([vt[vi[g]].mean() for g in G]); hand = cf == 0; arm = (cf == 1) | (cf == 2); leg = (cf == 3) | (cf == 4); sh_ = cf >= 5; tipw = lambda u: 1 + 1.6 * W[vi[u]][:, [BI[k + '_' + q] for k in ('thumb', 'index1', 'index2', 'grip1', 'grip2') for q in 'lr']].sum(1)
    LH = low(hand, (900, 300, 60), tipw); LW = low(arm & (fT > B.arm - 0.085), (90, 44, 12)); LA = low(arm & (fT > 0.10), (520, 170, 50)); LAf = low(arm & (fT > -0.03), (720, 220, 60)); LL = low(leg, (760, 260, 80)); LS_ = low(sh_, (300, 110, 30)); Lfull = np.vstack([LH[0], LAf[0], LL[0], LS_[0]]); lft = lambda F_: F_[Pv[F_][:, :, 0].mean(1) > 0]; lnm, _ = H.raster(U, lft(Lfull), N[vi], Z, 999); Tt, Bb = H.tangents(Pv, G, U); im, cov = H.raster(U, lft(G), np.column_stack([Pv, N[vi], full[vi], Tt, Bb, nlv, vt[vi]]), Z, 999); n = nz(im[..., 3:6]); nl = nz(lnm); p = im[..., :3]; a = np.clip(im[..., 6], 0, 1); fn = noise(p, 170, 3, 3); mo = noise(p, 40, 4, 3); C = np.full((Z, Z, 3), 0.5) * (1 + 0.10 * (fn - 0.5) + 0.13 * (mo - 0.5))[..., None]; kn = sm(0.55, 0.9, noise(p, 24, 6, 2)); red = np.zeros((Z, Z)); hn = p[..., 1] * 0
    for j in ('finger-2-2', 'finger-3-2', 'finger-4-2', 'finger-5-2', 'finger-2-1', 'finger-3-1', 'finger-4-1', 'finger-5-1', 'elbow', 'knee'): c = H.joint(V, 'joint-l-' + j); q = p.copy(); q[..., 0] = np.abs(q[..., 0]); red += gs(np.linalg.norm(q - c, axis=-1), 0.012 if 'finger' in j else 0.045) * (0.8 if 'finger' in j else 0.5)
    C *= 1 + np.clip(red, 0, 1)[..., None] * np.array([0.03, -0.10, -0.09]); nm = sm(0.35, 0.65, im[..., 13]); C *= 1 + nm[..., None] * np.array([0.22, 0.12, 0.14]); hr = (0.10 if M(sex) else 0.0) * sm(0.60, 0.8, noise(np.stack([p[..., 0] * 3, p[..., 1] * 0.8, p[..., 2]], -1), 260, 9, 2)) * (im[..., 14] > 0.12); C *= (1 - hr)[..., None]; C *= (0.66 + 0.34 * a)[..., None]; hgt = gaussian_filter(-0.5 * fn - 0.6 * np.abs(noise(p, 90, 12, 2) - 0.5), 0.6); nx = ((n - nl) * im[..., 7:10]).sum(-1) - np.gradient(hgt, axis=1) * 0.3; ny = ((n - nl) * im[..., 10:13]).sum(-1) - np.gradient(hgt, axis=0) * 0.3; A = np.dstack([np.clip(C, 0, 1), np.zeros((Z, Z))]); Bm = np.dstack([np.clip(0.5 + nx * 0.5, 0, 1), np.clip(0.5 + ny * 0.5, 0, 1), a, np.clip(0.62 - 0.25 * nm + 0.05 * (fn - 0.5), 0, 1)])
    sunk = Pv - N[vi] * (np.isin(np.arange(len(vi)), np.unique(G[sh_])) * 0.0012)[:, None]; mk = lambda LS: [dict(body=join([rows(sunk, N[vi], U, SKIN, KSKIN, W[vi], l[i]) for l in LS])) for i in range(3)]; q = 'm' if M(sex) else 'f'; write_part(f'hands_{q}', mk([LH, LW]), A, Bm, dict(kind='skin', sex=sex)); write_part(f'arms_{q}', mk([LH, LA]), None, None, dict(kind='skin', sex=sex, tex=f'hands_{q}')); write_part(f'armsfull_{q}', mk([LH, LAf, LS_]), None, None, dict(kind='skin', sex=sex, tex=f'hands_{q}')); write_part(f'legs_{q}', mk([LL]), None, None, dict(kind='skin', sex=sex, tex=f'hands_{q}')); print(name, len(LH[0]), len(LA[0]), len(LAf[0]), len(LL[0]))
@part
def skin_m(): limbs(1)
@part
def skin_f(): limbs(0)
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or PARTS: t = time.time(); PARTS[n](); print(n, round(time.time() - t, 1), 's', flush=True)
