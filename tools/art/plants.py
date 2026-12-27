"""Trees and plants: branching skeletons with bark tubes and baked leaf cards, three detail levels each.
Works in game space directly (x, y up, z). Leaf vertices: UV2 = (flutter, season), COLOR = tint + occlusion."""
from propkit import *; import propkit as PK
LF = json.load(open(ROOT + '/build/leaves/leaf.json')); GA = 2.39996
def nrm_(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
class Plant:
    def __init__(s, seed): s.r = np.random.default_rng(seed); s.S = {}
    def surf(s, k): return s.S.setdefault(k, dict(P=[], N=[], U=[], V=[], C=[], I=[], n=0))
    def add(s, k, P, N, U, V, C, I): q = s.surf(k); m = len(P); [q[a].append(np.broadcast_to(np.asarray(b, float), (m, c))) for a, b, c in (('P', P, 3), ('N', N, 3), ('U', U, 2), ('V', V, 2), ('C', C, 4))]; q['I'].append(np.asarray(I, int).reshape(-1, 3) + q['n']); q['n'] += m
    def tube(s, k, path, r, n, layer, tint=(1, 1, 1), ao=(0.55, 1.0), flare=0.0, sway=0.0):
        P = np.asarray(path, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,)); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = nrm_(np.cross(T[0], (0.3, 0.1, 1))); a = np.linspace(0, 2 * pi, n + 1); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pp, nn, uu, cc = [], [], [], []; rep = max(1, round(2 * pi * r[0] / 0.6))
        for i in range(m):
            u = nrm_(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; q = r[i] * (1 + (flare * np.maximum(0, np.cos(a * 5 + 1)) if i == 0 else 0 * a)); pp.append(P[i] + d * q[:, None]); nn.append(d); uu.append(np.column_stack([a / (2 * pi) * rep, np.full(n + 1, L_[i] / 1.1)])); cc.append(np.full(n + 1, ao[0] + (ao[1] - ao[0]) * min(1, L_[i] / 0.9)))
        I = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, i * (n + 1) + j + 1) for i in range(m - 1) for j in range(n)] + [(i * (n + 1) + j + 1, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1) for i in range(m - 1) for j in range(n)]; pp = np.vstack(pp); nn = np.vstack(nn); t = I[0]; g = np.cross(pp[t[1]] - pp[t[0]], pp[t[2]] - pp[t[0]]); I = I if g @ nn[t[0]] < 0 else [(a_, c_, b_) for a_, b_, c_ in I]
        s.add(k, pp, nn, np.vstack(uu), (layer, sway), np.column_stack([np.tile(tint, (len(pp), 1)), np.concatenate(cc)]), I)
    def card(s, k, cell, base, up, nrm, size, center, tint=(1, 1, 1), ao=1.0, bend=0.12, fl=1.0, season=0.0, seg=2, soft=0.78, sub=None, w=None, flip=None, cols=1):
        """Leaf card growing from `base` along `up`; normals bulge away from `center`."""
        u0, v0, u1, v1, pw, ph = LF[cell]
        if sub: u0, v0, u1, v1 = u0 + (u1 - u0) * sub[0], v0 + (v1 - v0) * sub[1], u0 + (u1 - u0) * sub[2], v0 + (v1 - v0) * sub[3]
        e = 0.004; u0 += e; u1 -= e; v0 += e; v1 -= e; H = size; W = (size * pw / ph if w is None else w); n0 = np.asarray(nrm, float); low = getattr(s, 'low', None)
        if flip if flip is not None else s.r.random() < 0.5: u0, u1 = u1, u0
        for turn in range(14):          # a bough that would hang into the way of people under the crown is lifted (s.low: how far up a tree is kept clear)
            up = nrm_(up); n = nrm_(n0 - up * (n0 @ up)); rt = np.cross(up, n); pp, nn, uu, cc = [], [], [], []
            for i in range(seg + 1):
                t = i / seg
                for j in range(cols + 1):
                    q = j / cols - 0.5; d = bend * size * (4 * t * (1 - t) * 0.5 - t * t * 0.9) - (abs(q) * 0.25 * size * bend * 4 if cols > 1 else 0); p = base + up * H * t + rt * W * q + n * d; o = nrm_(p - center) if center is not None else n; pp.append(p); nn.append(nrm_(o * soft + n * (1 - soft) + (0, 0.12, 0))); uu.append((u0 + (u1 - u0) * (q + 0.5), v1 + (v0 - v1) * t)); cc.append((*tint, min(1, ao * (0.8 + 0.2 * t))))
            hang = 0.0 if low is None else low - min(q[1] for q in pp)
            if hang <= 0: break
            up = up + np.array([0, 0.28, 0])
        if hang > 0: pp = [q + np.array([0, hang, 0]) for q in pp]
        c1 = cols + 1; I = [f for i in range(seg) for j in range(cols) for f in ((i * c1 + j, i * c1 + j + 1, (i + 1) * c1 + j), (i * c1 + j + 1, (i + 1) * c1 + j + 1, (i + 1) * c1 + j))]; V = np.array([(fl * (0.25 + 0.75 * i / seg), season) for i in range(seg + 1) for _ in range(c1)]); s.add(k, np.array(pp), np.array(nn), np.array(uu), V, np.array(cc), I)
    def kit(s, k, M): A = arrays(M); s.add(k, A['P'], A['N'], A['U'], A['V'], A['C'], A['I'])
    def out(s, name, **meta):
        S = {k: {a: np.vstack(q[a]) for a in 'PNUVCI'} for k, q in s.S.items()}; P = np.vstack([v['P'] for k, v in S.items() if k.endswith('@0')]); lo, hi = P.min(0), P.max(0)
        for a in ('leaf', 'bark', 'trim'):
            if a + '@0' in S:
                if a + '@1' not in S and a not in meta.get('drop', ()): S[a + '@1'] = S[a + '@0']
                if a + '@2' not in S and a + '@1' in S: S[a + '@2'] = S[a + '@1']
        tr = {l: sum(len(v['I']) for k, v in S.items() if k.endswith('@%d' % l)) for l in range(3)}; meta.pop('drop', None); m = dict(phys='soft', mass=100, snd='leaves', dist=70, box=[], cyl=None, lod_of=1, lo=[round(float(v), 3) for v in lo], hi=[round(float(v), 3) for v in hi], tris=tr[0]); m.update(meta); os.makedirs(ROOT + '/build/props', exist_ok=True); write(f'{ROOT}/build/props/{name}.bin', S, m); return tr
def tint(r, v=0.12, warm=0.0): a = 1 + v * r.normal(0, 1); return np.clip(np.array([a * (1 + warm * r.random()), a, a * (1 - 0.3 * v * r.random())]) * 0.8, 0.3, 1)
def broadleaf(seed, cell, layer, H, r0, base, R_, shape, prim, elev, card, shell, season=0.0, lean=0.0, barkt=(1, 1, 1), bend=0.2, sec=2):
    """shape(t) = crown radius share at crown height share t."""
    p = Plant(seed); p.low = max(base * 0.86, 2.45) if base > 2 else base * 0.8; r = p.r; ctr = np.array([0, base + (H - base) * 0.45, 0]); n = 9; ph = r.random(4) * 6; tr = np.array([(lean * t * t + 0.10 * r0 * 9 * sin(t * 5 + ph[0]) * t, (H * 0.9) * t, 0.10 * r0 * 9 * cos(t * 4.3 + ph[1]) * t) for t in np.linspace(0, 1, n)]); rad = r0 * (1 - 0.86 * np.linspace(0, 1, n) ** 0.9); rad[0] *= 1.45; p.tube('bark@0', tr, rad, 9, layer, barkt, flare=0.22); p.tube('bark@1', tr[[0, 3, 6, 8]], rad[[0, 3, 6, 8]], 5, layer, barkt); spots = []
    at = lambda y: np.array([np.interp(y, tr[:, 1], tr[:, k]) for k in range(3)])
    for i in range(prim):
        t = (i + 0.4) / prim; y = base * 0.92 + (H * 0.9 - base) * t; b = at(y); a = i * GA + r.normal(0, 0.25); el = elev(t) + r.normal(0, 0.08); ln = R_ * shape(min(1, t + 0.12)) * 0.86 * r.uniform(0.85, 1.1); d = np.array([cos(a), 0, sin(a)]); q = np.linspace(0, 1, 5); P = b + np.outer(q * ln, d) + np.column_stack([0 * q, ln * (np.tan(el) * q + 0.22 * q * q), 0 * q]); rb = np.interp(y, tr[:, 1], rad) * 0.55; p.tube('bark@0', P, rb * (1 - 0.8 * q), 5, layer, barkt, (0.7, 0.85)); i % 2 == 0 and p.tube('bark@1', P[[0, 2, 4]], rb * np.array([1, 0.6, 0.2]), 3, layer, barkt, (0.7, 0.85)); spots += [(P[k], nrm_(P[k] - P[k - 1]), k / 4) for k in (2, 3, 4)]
        for s_ in range(sec): k = 2 + s_ % 2; c = P[k]; aa = a + (1 if s_ % 2 else -1) * r.uniform(0.6, 1.0); l2 = ln * r.uniform(0.38, 0.55); d2 = np.array([cos(aa), r.uniform(0.1, 0.6), sin(aa)]); Q = np.array([c, c + d2 * l2 * 0.5, c + d2 * l2 + (0, 0.08 * l2, 0)]); p.tube('bark@0', Q, rb * 0.42 * np.array([1, 0.6, 0.2]), 4, layer, barkt, (0.8, 0.9)); spots += [(Q[1], nrm_(d2), 0.7), (Q[2], nrm_(d2), 1.0)]
    spots.append((tr[-1], np.array([0, 1.0, 0]), 1.0)); C = []
    for c, d, t in spots:
        for _ in range(1 if t < 0.7 else 2): up = nrm_(d + 0.55 * r.standard_normal(3) + (0, 0.25, 0)); C.append((c - up * card * 0.12, up, nrm_(r.standard_normal(3) + 0.8 * nrm_(c - ctr)), card * r.uniform(0.8, 1.15)))
    for i in range(shell): h = (i + 0.5) / shell; y = base * 0.9 + (H - base * 0.9) * h; a = i * GA + r.normal(0, 0.3); q = R_ * shape(h) * r.uniform(0.42, 0.80); o = np.array([cos(a) * q, y, sin(a) * q]) + at(min(y, H * 0.88)) * (1, 0, 1); up = nrm_(np.array([cos(a), 0.9 * (h - 0.35) * 2, sin(a)]) + 0.5 * r.standard_normal(3)); C.append((o, up, nrm_(np.array([cos(a), 0.6, sin(a)]) + 0.7 * r.standard_normal(3)), card * r.uniform(0.85, 1.2)))
    ao = lambda o: float(np.clip(0.38 + 0.62 * (np.linalg.norm((o - ctr) / (R_, (H - base) * 0.55, R_)) ** 1.4) + 0.12 * (o[1] - ctr[1]) / (H - base), 0.3, 1))
    for i, (o, up, nn, sz) in enumerate(C): e = o + up * sz * 0.6; p.card('leaf@0', cell, o, up, nn, sz, ctr, tint(r), ao(e), bend, 1.0, season, 2)
    big = sorted(range(len(C)), key=lambda i: r.random())[:int(len(C) * 0.34)]
    for i in big: o, up, nn, sz = C[i]; p.card('leaf@1', cell, o - up * sz * 0.3, up, nrm_(nn + 0.8 * nrm_(o - ctr)), sz * 1.72, ctr, tint(r, 0.08), ao(o + up * sz * 0.6), 0, 1.0, season, 1)
    return p
T = {}
def tree(f): T[f.__name__] = f; return f
def cyl(r, h): return [r, h]
@tree
def tree_plane(): p = broadleaf(1, 'plane', 1, 11.0, 0.24, 3.2, 4.1, lambda t: sin(pi * min(1, t * 0.86 + 0.16)) ** 0.6, 9, lambda t: 0.35 + 0.7 * t, 2.0, 46, 0.25); return p.out('tree_plane', phys='tree', cyl=cyl(0.26, 6), dist=78, kind=0)
@tree
def tree_maple(): p = broadleaf(2, 'maple', 0, 9.6, 0.21, 2.5, 4.0, lambda t: sin(pi * min(1, t * 0.84 + 0.2)) ** 0.55, 9, lambda t: 0.3 + 0.8 * t, 1.85, 52, 1.0); return p.out('tree_maple', phys='tree', cyl=cyl(0.24, 5), dist=78, kind=1)
@tree
def tree_birch(): p = broadleaf(3, 'birch', 2, 10.8, 0.135, 2.8, 2.5, lambda t: sin(pi * min(1, t * 0.8 + 0.18)) ** 0.7, 11, lambda t: 0.75 + 0.35 * t, 1.75, 44, 0.45, lean=0.3, sec=1); return p.out('tree_birch', phys='tree', cyl=cyl(0.15, 6), dist=78, kind=2)
@tree
def tree_oak(): p = broadleaf(4, 'oak', 0, 11.6, 0.36, 2.7, 5.4, lambda t: sin(pi * min(1, t * 0.82 + 0.22)) ** 0.5, 10, lambda t: 0.18 + 0.75 * t, 2.3, 62, 0.3, barkt=(0.85, 0.85, 0.82), sec=3); return p.out('tree_oak', phys='tree', cyl=cyl(0.4, 6), dist=84, kind=3)
@tree
def tree_apple(): p = broadleaf(5, 'apple', 0, 4.6, 0.12, 1.2, 2.1, lambda t: sin(pi * min(1, t * 0.8 + 0.22)) ** 0.5, 7, lambda t: 0.35 + 0.6 * t, 1.35, 26, 0.1); return p.out('tree_apple', phys='tree', cyl=cyl(0.14, 3), dist=70, kind=7)
@tree
def tree_pine():
    p = Plant(6); r = p.r; H = 16.0; n = 9; t = np.linspace(0, 1, n); tr = np.column_stack([0.35 * np.sin(t * 2.1), H * 0.97 * t, 0.25 * np.sin(t * 3 + 1)]); rad = 0.27 * (1 - 0.88 * t); rad[0] *= 1.35; p.tube('bark@0', tr, rad, 9, 4, flare=0.15); p.tube('bark@1', tr[[0, 3, 6, 8]], rad[[0, 3, 6, 8]], 5, 4); ctr = np.array([0.3, H * 0.72, 0.1]); at = lambda y: np.array([np.interp(y, tr[:, 1], tr[:, k]) for k in range(3)]); C = []
    for i in range(4): b = at(4 + 1.2 * i); a = i * 2.2; p.tube('bark@0', [b, b + np.array([cos(a), 0.12, sin(a)]) * 0.9], [0.035, 0.012], 4, 5)
    for i in range(26):
        h = (i + 0.5) / 26; y = H * (0.45 + 0.53 * h); b = at(y); a = i * GA + r.normal(0, 0.2); ln = (3.1 * (1 - h) ** 0.62 + 0.45) * r.uniform(0.8, 1.12); d = np.array([cos(a), 0.05 + 0.55 * h, sin(a)]); P = np.array([b, b + d * ln * 0.55, b + d * ln + (0, 0.16 * ln, 0)]); p.tube('bark@0', P, 0.055 * (1.1 - 0.7 * h) * np.array([1, 0.65, 0.2]), 4, 4, (0.9, 0.9, 0.9), (0.6, 0.8)); i % 3 == 0 and p.tube('bark@1', P[[0, 2]], [0.05, 0.015], 3, 4, (0.9, 0.9, 0.9), (0.6, 0.8))
        for q in ((0.45, 0.75, 1.0) if ln > 1.6 else (0.55, 1.0)):
            c = b + d * ln * q + (0, 0.16 * ln * q * q, 0)
            for k in range(2): up = nrm_(d * (1, 0.6, 1) + 0.5 * r.standard_normal(3) + (0, 0.55, 0)); C.append((c - up * 0.25, up, nrm_(r.standard_normal(3) + (0, 0.7, 0)), r.uniform(1.25, 1.75), 0.45 + 0.55 * q))
    for o, up, nn, sz, a in C: p.card('leaf@0', 'pine', o, up, nn, sz, ctr, tint(r, 0.1), a, 0.1, 0.5, 0, 1)
    for i in range(0, len(C), 3): o, up, nn, sz, a = C[i]; p.card('leaf@1', 'pine', o - up * sz * 0.3, up, nn, sz * 1.75, ctr, tint(r, 0.08), a, 0, 0.5, 0, 1)
    return p.out('tree_pine', phys='tree', cyl=cyl(0.3, 8), dist=90, kind=4)
@tree
def tree_spruce():
    p = Plant(7); r = p.r; H = 14.0; tr = np.array([(0, H * 0.98 * t, 0) for t in (0, 0.08, 0.3, 0.6, 0.85, 1)]); rad = np.array([0.27, 0.2, 0.16, 0.1, 0.045, 0.012]); p.tube('bark@0', tr, rad, 8, 0, (0.8, 0.72, 0.66), flare=0.12); p.tube('bark@1', tr[[0, 2, 5]], rad[[0, 2, 5]], 4, 0, (0.8, 0.72, 0.66)); lv = 21
    for i in range(lv):
        h = i / lv; y = 0.9 + (H - 1.5) * h ** 0.93; R_ = 2.75 * (1 - h) ** 0.86 + 0.34; m = max(6, int(6 * (1 - h) + 5))
        for j in range(m): a = j * 2 * pi / m + i * 0.9 + r.normal(0, 0.12); d = np.array([cos(a), 0.62 * h ** 1.6 - 0.36 * (1 - h), sin(a)]); l = R_ * r.uniform(0.86, 1.14); nn = np.array([-d[0] * d[1], 1.0, -d[2] * d[1]]) + 0.42 * r.standard_normal(3); b = np.array([0, y, 0]); c = b - (0, 1.3 + 0.6 * R_, 0); p.card('leaf@0', 'spruce', b, d, nn, l, c, tint(r, 0.1), 0.55 + 0.45 * h, 0.16, 0.45, 0, 2 if l > 1.4 else 1, 0.6, w=l * 0.86, cols=1)
        if i % 2 == 0:
            for j in range(max(3, m // 2)): a = j * 2 * pi / max(3, m // 2) + i * 0.7; d = np.array([cos(a), 0.62 * h ** 1.6 - 0.36 * (1 - h), sin(a)]); b = np.array([0, y + 0.2, 0]); p.card('leaf@1', 'spruce', b, d, (-d[0] * d[1], 1.0, -d[2] * d[1]), R_ * 1.12, b - (0, 1.3 + 0.6 * R_, 0), tint(r, 0.08), 0.55 + 0.45 * h, 0, 0.4, 0, 1, 0.6, w=R_ * 1.25)
    for k in range(3): a = k * pi / 3; [p.card(q, 'spruce', np.array([0, H - 1.5, 0]), (0, 1, 0), (cos(a), 0, sin(a)), 1.7, np.array([0, H - 2, 0]), (0.8, 0.8, 0.8), 1, 0, 0.4) for q in ('leaf@0', 'leaf@1')]; [p.card(q, 'spruce', np.array([0, H - 7.4 + 1.2 * k, 0]), (0, 1, 0), (cos(a), 0, sin(a)), 6.2, np.array([0, H - 7, 0]), (0.72, 0.74, 0.72), 0.8, 0, 0.4, w=3.0 - 0.5 * k) for k in range(2) for a in (0.4 + k * 0.7, 1.97 + k * 0.7) for q in ('leaf@0', 'leaf@1')]
    return p.out('tree_spruce', phys='tree', cyl=cyl(0.25, 8), dist=90, kind=5)
@tree
def tree_cypress():
    p = Plant(8); r = p.r; H = 9.0; p.tube('bark@0', [(0, 0, 0), (0, 0.8, 0), (0, H * 0.8, 0)], [0.16, 0.12, 0.03], 7, 0); p.tube('bark@1', [(0, 0, 0), (0, H * 0.7, 0)], [0.15, 0.04], 4, 0); prof = lambda h: 0.78 * sin(pi * min(1, h * 0.72 + 0.17)) ** 0.8 * (1 if h < 0.55 else max(0.08, 1 - (h - 0.55) / 0.47))
    for k, n, m in (('leaf@0', 120, 1.0), ('leaf@1', 36, 1.8)):
        for i in range(n): h = (i + 0.5) / n; y = 0.35 + (H - 1.35) * h; a = i * GA + r.normal(0, 0.2); q = prof(h) * 0.58; o = np.array([cos(a) * q, y, sin(a) * q]); up = nrm_(np.array([cos(a) * 0.28, 1, sin(a) * 0.28]) + 0.12 * r.standard_normal(3)); p.card(k, 'spruce', o, up, (cos(a), 0.1, sin(a)), 1.15 * m * (1 - 0.25 * h), np.array([0, y - 0.3, 0]), tint(r, 0.1) * (0.9, 1.0, 0.8), 0.7 + 0.3 * h, 0.05, 0.3, 0, 1, 0.8, w=0.62 * m)
    return p.out('tree_cypress', phys='tree', cyl=cyl(0.3, 6), dist=78, kind=6)
def palm_(seed, name, H, lean, nf, fl, kind, skirt):
    p = Plant(seed); r = p.r; t = np.linspace(0, 1, 11); tr = np.column_stack([lean * t ** 1.7, H * t, 0.12 * np.sin(t * 4)]); rad = 0.15 * (1 - 0.32 * t); rad[0] *= 1.75; rad[1] *= 1.12; rad[-1] *= 1.25; p.tube('bark@0', tr, rad, 9, 3); p.tube('bark@1', tr[[0, 3, 7, 10]], rad[[0, 3, 7, 10]], 5, 3); top = tr[-1] + (0, 0.05, 0); u0, v0, u1, v1, _, _ = LF['palm']
    def frond(k, a, el, L_, seg, two, tn, ao, sag):
        d = np.array([cos(a), 0, sin(a)]); sd = np.array([-sin(a), 0, cos(a)]); c = top.copy(); e = el; W = L_ * 0.255; P, N, U = [], [], []
        for i in range(seg + 1):
            q = i / seg; dr = d * cos(e) + np.array([0, sin(e), 0]); n = -d * sin(e) + np.array([0, cos(e), 0]); w = W * (0.55 + 0.45 * sin(pi * min(1, q + 0.25))); fold = 0.34 * w
            cols = (-1, 0, 1) if two else (-1, 1)
            for j in cols: P.append(c + sd * w * j - n * (abs(j) * fold if two else 0)); N.append(nrm_(n * 0.8 + sd * j * 0.35 + (0, 0.3, 0))); U.append((u0 + 0.004 + (u1 - u0 - 0.008) * (j + 1) / 2, v1 - 0.004 - (v1 - v0 - 0.008) * q))
            c = c + dr * L_ / seg; e -= sag * (0.35 + 1.3 * q) / seg
        m = 3 if two else 2; I = [f for i in range(seg) for j in range(m - 1) for f in ((i * m + j, i * m + j + 1, (i + 1) * m + j), (i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j))]; p.add(k, np.array(P), np.array(N), np.array(U), np.array([(0.3 + 1.4 * (i / seg), 0) for i in range(seg + 1) for _ in range(m)]), np.array([(*tn, ao)] * len(P)), I)
    for i in range(nf): h = (i + 0.5) / nf; a = i * GA + r.normal(0, 0.1); el = -0.25 + 1.5 * h ** 0.9; frond('leaf@0', a, el, fl * r.uniform(0.88, 1.08), 7, True, tint(r, 0.08), 0.6 + 0.4 * h, 1.35 + 0.4 * (1 - h)); i % 2 == 0 and frond('leaf@1', a, el, fl * 1.05, 4, False, tint(r, 0.05), 0.7 + 0.3 * h, 1.4)
    for i in range(skirt): a = i * GA + 0.5; frond('leaf@0', a, -0.95 - 0.3 * r.random(), fl * 0.62, 4, False, (0.95, 0.66, 0.42), 0.55, 0.5)
    for i in range(6): a = i * 1.05; c = top + np.array([cos(a) * 0.2, -0.22, sin(a) * 0.2]); p.tube('bark@0', [c - (0, 0.12, 0), c - (0, 0.09, 0), c, c + (0, 0.09, 0), c + (0, 0.12, 0)], [0.02, 0.075, 0.105, 0.075, 0.02], 6, 0, (0.8, 0.62, 0.38), (0.8, 0.8))
    return p.out(name, phys='tree', cyl=cyl(0.19, H * 0.7), dist=88, kind=kind)
@tree
def palm(): return palm_(9, 'palm', 9.6, 1.2, 20, 3.1, 8, 7)
@tree
def palm_b(): return palm_(10, 'palm_b', 6.2, 0.4, 17, 2.7, 9, 5)
# ------------------------------------------------------------------ low plants
def tuft(p, cell, n, size, rad, lean, k='leaf', tn=0.1, n1=None, fl=0.8, w=None, ctr=(0, 0.1, 0), ao=0.95, bend=0.1, season=0.0, seg=2, off=(0, 0, 0)):
    r = p.r; ctr = np.asarray(ctr, float) + off
    for lvl, m, s in ((0, n, 1.0), (1, n1 or max(2, n // 3), 1.35)):
        for i in range(m): a = i * (GA if n > 5 else pi / max(m, 1)) + r.normal(0, 0.12); q = rad * math.sqrt((i + 0.5) / m); b = np.array([cos(a) * q, 0, sin(a) * q]) + off; up = np.array([cos(a) * lean * (q / max(rad, 1e-3)), 1, sin(a) * lean * (q / max(rad, 1e-3))]); th = a + pi / 2 * (i % 2) + r.normal(0, 0.3); p.card(f'{k}@{lvl}', cell, b, up, (cos(th), 0.15, sin(th)), size * s * r.uniform(0.85, 1.12), ctr, tint(r, tn), ao, bend if lvl == 0 else 0, fl, season, seg if lvl == 0 else 1, 0.75, w=None if w is None else w * s)
@tree
def shrub():
    p = Plant(20); r = p.r; ctr = np.array([0, 0.25, 0])
    for k, n, m in (('leaf@0', 34, 1.0), ('leaf@1', 11, 1.6)):
        for i in range(n): h = (i + 0.5) / n; a = i * GA; el = 0.12 + 1.35 * h; d = np.array([cos(a) * cos(el), sin(el), sin(a) * cos(el)]); p.card(k, 'shrub', ctr * 0.4 + d * 0.16, nrm_(d + 0.25 * r.standard_normal(3)), nrm_(r.standard_normal(3) + d * 0.6), 0.92 * m ** 0.7 * r.uniform(0.85, 1.12), ctr, tint(r, 0.12), 0.55 + 0.45 * h, 0.15, 0.8, 0.15, 2 if m == 1 else 1)
    [p.tube('bark@0', [(0, 0, 0), (cos(a) * 0.16, 0.3, sin(a) * 0.16), (cos(a) * 0.3, 0.7, sin(a) * 0.3)], [0.025, 0.018, 0.006], 4, 0) for a in (0.3, 1.9, 3.4, 5.1)]; return p.out('shrub', dist=75, drop=('bark',))
@tree
def hedge():                                                  # two metres of clipped hedge along x
    p = Plant(21); r = p.r; prof = [(0.27, 0.0), (0.33, 0.32), (0.34, 0.86), (0.28, 1.05), (0.12, 1.13), (-0.12, 1.13), (-0.28, 1.05), (-0.34, 0.86), (-0.33, 0.32), (-0.27, 0.0)]; v = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; u0, v0, u1, v1, _, _ = LF['dense']; e = 0.004; u0 += e; u1 -= e; v0 += e; v1 -= e
    for lv, cols in ((0, 4), (1, 2)):
        for c in range(cols):
            x0, x1 = -1.05 + 2.1 * c / cols, -1.05 + 2.1 * (c + 1) / cols; su = (c % 2) * 0.5 if cols == 4 else 0; w = 0.5 if cols == 4 else 1.0
            pf = list(range(len(prof))) if lv == 0 else [0, 2, 4, 5, 7, 9]
            for a, b in zip(pf, pf[1:]):
                P = []; N = []; U = []; vv = v[a] % 1.0; dv = v[b] - v[a]; vv = vv if vv + dv <= 1 else 1 - dv
                for j, (z, y) in ((0, prof[a]), (1, prof[b])):
                    for i, x in ((0, x0), (1, x1)): b_ = 0.025 * sin(x * 7 + y * 9) if lv == 0 and 0 < j + a < 9 else 0; P.append((x, y + b_ * 0.5, z + np.sign(z) * b_)); N.append(nrm_((0, max(0, y - 0.7) * 1.6, z * 2))); U.append((u0 + (u1 - u0) * (su + w * i), v1 - (v1 - v0) * (vv + dv * j)))
                ao = [0.45 + 0.55 * min(1, q[1] / 0.7) for q in P]; p.add(f'leaf@{lv}', P, N, U, (0.06, 0.0), np.column_stack([np.full((4, 3), 0.9), ao]), [(0, 1, 2), (1, 3, 2)] if True else [])
        for s_ in (-1, 1): Q = [(s_ * 1.05, y, z) for z, y in prof]; m = len(Q); p.add(f'leaf@{lv}', Q, [nrm_((0.12 * s_, 0.25 + max(0, y - 0.6), z * 2)) for z, y in prof], [(u0 + (u1 - u0) * (0.5 + z), v1 - (v1 - v0) * min(y, 1)) for z, y in prof], (0.06, 0), [(0.9, 0.9, 0.9, 0.5 + 0.5 * min(1, y)) for z, y in prof], [(0, i, i + 1) for i in range(1, m - 1)])
    for i in range(16): x = -0.95 + 1.9 * (i + 0.5) / 16; s_ = 1 if i % 2 else -1; p.card('leaf@0', 'shrub', np.array([x, 0.92 + 0.08 * r.random(), s_ * 0.2]), (0.25 * r.normal(), 1, s_ * 0.35), (0.3 * r.normal(), 0.4, s_), 0.36, np.array([x, 0.5, 0]), tint(r, 0.1) * 0.86, 0.95, 0.1, 0.4, 0, 1, sub=(0, 0, 1, 0.75))
    return p.out('hedge', phys='hedge', box=[[0, 0.55, 0, 1.0, 0.55, 0.3]], dist=95)
@tree
def hedgerow():                                               # four metres of an old field hedge along x: thick, uneven, never quite cut
    p = Plant(41); r = p.r; prof = [(0.34, 0.0), (0.50, 0.38), (0.55, 0.85), (0.47, 1.28), (0.26, 1.55), (0.0, 1.62), (-0.26, 1.55), (-0.47, 1.28), (-0.55, 0.85), (-0.50, 0.38), (-0.34, 0.0)]; v = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; u0, v0, u1, v1, _, _ = LF['dense']; e = 0.004; u0 += e; u1 -= e; v0 += e; v1 -= e
    X = np.linspace(-2, 2, 9); D = r.normal(0, 0.075, (9, len(prof))); T_ = r.normal(0, 0.11, 9); D[[0, -1]] = 0; T_[[0, -1]] = 0
    def at(i, k): z, y = prof[k]; w = y / 1.62; o = nrm_((0, max(0, y - 0.7) * 1.5, z * 1.8 + 1e-6)); return np.array([X[i], y * (1 + T_[i] * w), z]) + o * D[i, k] * (0 < k < len(prof) - 1), o
    for lv, ci, pf in ((0, list(range(9)), list(range(len(prof)))), (1, [0, 2, 4, 6, 8], [0, 2, 4, 6, 8, 10])):
        for c, (i, j) in enumerate(zip(ci, ci[1:])):
            su = (c % 2) * 0.5 if lv == 0 else 0; w = 0.5 if lv == 0 else 1.0
            for a, b in zip(pf, pf[1:]):
                P, N, U, C = [], [], [], []; vv = v[a] % 1.0; dv = v[b] - v[a]; vv = vv if vv + dv <= 1 else 1 - dv
                for q, k in ((0, a), (1, b)):
                    for h, m in ((0, i), (1, j)): x, o = at(m, k); P.append(x); N.append(o); U.append((u0 + (u1 - u0) * (su + w * h), v1 - (v1 - v0) * (vv + dv * q))); C.append((0.86, 0.92, 0.80, 0.34 + 0.66 * min(1, x[1] / 1.0)))
                p.add(f'leaf@{lv}', P, N, U, (0.08, 0.0), C, [(0, 1, 2), (1, 3, 2)])
        for s_ in (-1, 1): Q = [(s_ * 2.0, y, z) for z, y in prof]; m = len(Q); p.add(f'leaf@{lv}', Q, [nrm_((0.12 * s_, 0.25 + max(0, y - 0.7), z * 1.8)) for z, y in prof], [(u0 + (u1 - u0) * (0.5 + z * 0.8), v1 - (v1 - v0) * min(y / 1.7, 1)) for z, y in prof], (0.06, 0), [(0.86, 0.92, 0.80, 0.4 + 0.6 * min(1, y))  for z, y in prof], [(0, i, i + 1) for i in range(1, m - 1)])
    for lv, n, sz in ((0, 46, 1.0), (1, 9, 1.75)):          # shoots that break the outline
        for i in range(n):
            x = -1.9 + 3.8 * ((i * 0.618034) % 1.0); th = r.uniform(-1.25, 1.25); d = np.array([0, cos(th), sin(th)]); b = np.array([x, 0.80 + 0.55 * cos(th), 0.38 * sin(th)]); up = nrm_(d + (r.normal(0, 0.45), 0.35, r.normal(0, 0.25))); p.card(f'leaf@{lv}', ['shrub', 'shrub', 'oak', 'birch'][i % 4], b, up, nrm_(r.standard_normal(3) * 0.5 + d), 0.62 * sz ** 0.6 * r.uniform(0.75, 1.25), np.array([x, 0.6, 0]), tint(r, 0.12) * 0.84, 0.80 + 0.2 * r.random(), 0.12, 0.7, 0.1, 2 if lv == 0 else 1)
    return p.out('hedgerow', phys='hedge', box=[[0, 0.80, 0, 2.0, 0.80, 0.42]], dist=190)
@tree
def flowers(): p = Plant(22); tuft(p, 'flowers', 9, 0.56, 0.38, 0.35, w=0.34); return p.out('flowers', dist=55)
@tree
def lavender(): p = Plant(23); tuft(p, 'lavender', 9, 0.62, 0.3, 0.42, w=0.34); return p.out('lavender', dist=55)
@tree
def heather(): p = Plant(24); tuft(p, 'heather', 10, 0.52, 0.45, 0.5, w=0.36); return p.out('heather', dist=60)
@tree
def reeds(): p = Plant(25); tuft(p, 'reeds', 8, 1.75, 0.45, 0.16, w=0.95); return p.out('reeds', dist=75)
@tree
def dune(): p = Plant(26); tuft(p, 'dune', 11, 0.85, 0.42, 0.55, w=0.6); return p.out('dune', dist=65)
@tree
def fern():
    p = Plant(27); r = p.r
    for k, L in (('leaf@0', ((0.2, 0.10, 0.0), (1.25, -0.14, 0.02), (2.3, 0.12, -0.02), (0.75, 0.85, -0.16), (2.9, 0.80, -0.16), (4.9, 0.85, -0.16))), ('leaf@1', ((0.2, 0.10, 0.0), (1.8, 0.75, -0.15)))):      # whole plants from the side, crossing, and some laid back for the look from above
        for a, le, o in L: d = np.array([cos(a), 0, sin(a)]); p.card(k, 'fern', d * o * 2.0, (d[0] * le, 1.0, d[2] * le), (-d[0], 0.25 + le, -d[2]), 0.66 * r.uniform(0.92, 1.08), np.array([0, -0.4, 0]), tint(r, 0.1), 0.95, 0.10 if le < 0.5 else -0.18, 0.5, 0.1, 2, sub=(0, 0.34, 1, 1), w=0.98)
    return p.out('fern', dist=55)
def rows(name, cell, h, w, nx, nz_, sx, sz, dist, lean=0.08):
    p = Plant(hash(name) % 97); r = p.r
    for lv, st in ((0, 1), (1, 2)):
        for i in range(0, nx, st):
            for j in range(nz_):
                b = np.array([(i + 0.5 + (st - 1) * 0.5) / nx * sx - sx / 2 + r.normal(0, 0.05), 0, (j + 0.5) / nz_ * sz - sz / 2 + r.normal(0, 0.05)]); th = r.uniform(0, pi)
                for q in ((0, pi / 2) if lv == 0 else (0,)): p.card(f'leaf@{lv}', cell, b, (r.normal(0, lean), 1, r.normal(0, lean)), (cos(th + q), 0, sin(th + q)), h * r.uniform(0.88, 1.1), b - (0, 0.5, 0), tint(r, 0.08), 0.92, 0.06, 0.6, 0, 2 if lv == 0 else 1, 0.5, w=w * (1.3 if lv else 1))
    return p.out(name, dist=dist)
@tree
def corn(): return rows('corn', 'corn', 2.15, 1.1, 4, 3, 2.4, 2.0, 95)
@tree
def wheat(): return rows('wheat', 'wheat', 0.92, 0.62, 6, 4, 2.4, 2.0, 80, 0.14)
def head_(M, at, r, seed, col='#7f9a58'):
    g = np.random.default_rng(seed); M.sphere(r * 0.62, 8, (at[0], at[1], at[2] + r * 0.55), (1, 1, 0.92), Mat(col, 0.7, 0, 'smooth', var=0.1))
    for i in range(9):
        a = i * GA; o = 0.3 + 0.75 * (i / 9); P = [(cos(a) * r * 0.2, sin(a) * r * 0.2, r * 0.12)]; [P.append((cos(a + q * w) * r * d, sin(a + q * w) * r * d, r * h)) for d, h, w in ((0.7, 0.35, 0.55), (1.05, 0.62 - 0.3 * o + 0.3, 0.45)) for q in (-1, 0, 1)]; P = [(x + at[0], y + at[1], z + at[2]) for x, y, z in P]; sheet(M, P, [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3)], Mat(col if i % 2 else '#5f8048', 0.75, 0, 'smooth', var=0.12))
@tree
def cabbage():
    p = Plant(30); M = Mesh(); [head_(M, (-0.9 + 0.6 * i, (-0.5 if j == 0 else 0.5) + 0.05 * (i % 2), 0), 0.23 + 0.03 * ((i * 7 + j) % 3), i * 3 + j) for i in range(4) for j in range(2)]; p.kit('trim@0', M); Q = Mesh(); [Q.lathe([(0.24, 0.02), (0.2, 0.24), (0, 0.3)], 6, at=(-0.9 + 0.6 * i, -0.5 + j, 0), mat=Mat('#6b8a50', 0.7), caps=False) for i in range(4) for j in range(2)]; p.kit('trim@1', Q); return p.out('cabbage', dist=60, snd='leaves')
SOIL = Mat('#3b2a1e', 0.98, 0, 'stone')
@tree
def veg():
    p = Plant(31); M = Mesh(); [M.box((-1.3, s * 0.65 - 0.03, 0), (1.3, s * 0.65 + 0.03, 0.24), 0.005, OAK) for s in (-1, 1)]; [M.box((s * 1.3 - 0.03, -0.65, 0), (s * 1.3 + 0.03, 0.65, 0.24), 0.005, OAK) for s in (-1, 1)]; M.box((-1.28, -0.63, 0.05), (1.28, 0.63, 0.19), 0, SOIL, skip='zxXyY'); [head_(M, (-1.0 + 0.45 * i, -0.36, 0.18), 0.2, i) for i in range(5)]; [rod(M, (-1.0 + 0.5 * i, 0.36, 0.1), (-1.0 + 0.5 * i, 0.36, 1.35), 0.012, PINE, 4) for i in range(5)]; g = np.random.default_rng(2); [M.sphere(0.035, 6, (-1.0 + 0.5 * i + g.normal(0, 0.08), 0.30 - 0.07 * g.random(), g.uniform(0.45, 1.1)), mat=Mat('#c2331f', 0.35)) for i in range(5) for _ in range(5)]; p.kit('trim@0', M); Q = Mesh(); Q.box((-1.33, -0.68, 0), (1.33, 0.68, 0.24), 0, OAK, skip='z'); p.kit('trim@1', Q)
    for i in range(5): [p.card(k, 'shrub', np.array([-1.0 + 0.5 * i, 0.15, -0.36]), (0, 1, 0), (cos(a), 0, sin(a)), 1.0, np.array([-1.0 + 0.5 * i, 0.3, -0.36]), tint(p.r, 0.1), 0.95, 0.05, 0.5, 0, 1, w=0.5) for k, A in (('leaf@0', (0.2, 1.8)), ('leaf@1', (0.8,))) for a in A]
    return p.out('veg', phys='fix', box=[[0, 0.12, 0, 1.3, 0.12, 0.66]], snd='wood', dist=60)
@tree
def flowerbed():
    p = Plant(32); M = Mesh(); [M.box((-0.85 + 0.34 * i, s * 0.45 - 0.05, 0), (-0.53 + 0.34 * i, s * 0.45 + 0.05, 0.13), 0.02, STONE) for i in range(5) for s in (-1, 1)]; [M.box((s * 0.9 - 0.05, -0.4 + 0.27 * i, 0), (s * 0.9 + 0.05, -0.15 + 0.27 * i, 0.13), 0.02, STONE) for i in range(3) for s in (-1, 1)]; blob(M, 1.0, (0.86, 0.43, 0.16), (0, 0, 0.02), SOIL, 12, 0.08); p.kit('trim@0', M); Q = Mesh(); Q.box((-0.93, -0.5, 0), (0.93, 0.5, 0.11), 0, STONE, skip='z'); p.kit('trim@1', Q)
    [tuft(p, 'flowers', 5, 0.5, 0.2, 0.3, w=0.3, off=(x, 0.1, z), n1=2) for x in (-0.55, 0.0, 0.55) for z in (-0.14, 0.16)]; tuft(p, 'lavender', 4, 0.6, 0.15, 0.3, w=0.32, off=(0.28, 0.12, 0), n1=2); return p.out('flowerbed', dist=60)
@tree
def potplant():
    p = Plant(33); M = Mesh(); M.lathe([(0.11, 0), (0.12, 0.02), (0.165, 0.25), (0.18, 0.26), (0.185, 0.31), (0.165, 0.315), (0.155, 0.27), (0, 0.27)], 14, mat=Mat('#a4552f', 0.85, 0, 'stone'), caps=False); M.lathe([(0.155, 0.272), (0, 0.285)], 14, mat=SOIL, caps=False); p.kit('trim@0', M); Q = Mesh(); Q.lathe([(0.11, 0), (0.18, 0.31), (0, 0.3)], 6, mat=Mat('#a4552f', 0.85), caps=False); p.kit('trim@1', Q); r = p.r; c = np.array([0, 0.45, 0])
    for k, n, s_ in (('leaf@0', 13, 1.0), ('leaf@1', 4, 1.4)):
        for i in range(n): a = i * GA; el = 0.35 + 1.1 * (i + 0.5) / n; d = np.array([cos(a) * cos(el), sin(el), sin(a) * cos(el)]); p.card(k, 'shrub', np.array([0, 0.29, 0]), d, nrm_(r.standard_normal(3) + d), 0.5 * s_, c, tint(r, 0.1), 0.6 + 0.4 * i / n, 0.15, 0.4, 0, 1)
    return p.out('potplant', phys='loose', mass=11, cyl=[0.18, 0.7], snd='glass', dist=50)
@tree
def planter():
    p = Plant(34); M = Mesh(); c = Mat('#8f8a80', 0.85, 0, 'concrete'); loft(M, [lift(rr(1.15, 0.5, 0.03, 2), 0), lift(rr(1.25, 0.56, 0.03, 2), 0.5), lift(rr(1.3, 0.61, 0.03, 2), 0.505), lift(rr(1.3, 0.61, 0.03, 2), 0.58)], c, (True, False)); loft(M, [lift(rr(1.3, 0.61, 0.03, 2), 0.58), lift(rr(1.18, 0.49, 0.03, 2), 0.58), lift(rr(1.18, 0.49, 0.03, 2), 0.5)], c, (False, False), False); M.box((-0.6, -0.25, 0.4), (0.6, 0.25, 0.53), 0, SOIL, skip='zxXyY'); p.kit('trim@0', M); Q = Mesh(); Q.box((-0.63, -0.29, 0), (0.63, 0.29, 0.58), 0, c, skip='z'); p.kit('trim@1', Q); r = p.r
    for x in (-0.32, 0.32):
        o = np.array([x, 0.52, 0]); c_ = o + (0, 0.2, 0)
        for k, n, s_ in (('leaf@0', 12, 1.0), ('leaf@1', 4, 1.4)):
            for i in range(n): a = i * GA; el = 0.3 + 1.1 * (i + 0.5) / n; d = np.array([cos(a) * cos(el), sin(el), sin(a) * cos(el)]); p.card(k, 'shrub', o, d, nrm_(r.standard_normal(3) + d), 0.56 * s_, c_, tint(r, 0.1), 0.6 + 0.4 * i / n, 0.15, 0.4, 0, 1)
    tuft(p, 'flowers', 5, 0.45, 0.12, 0.3, w=0.27, off=(0, 0.5, 0.05), n1=2); return p.out('planter', phys='post', mass=260, box=[[0, 0.3, 0, 0.64, 0.3, 0.3]], snd='concrete', dist=70)
def go(n):
    try: t = T[n](); return f'{n}:{t[0]}/{t[1]}/{t[2]}'
    except Exception: import traceback; return n + ' FAIL ' + ' | '.join(traceback.format_exc().strip().splitlines()[-3:])
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: print(' '.join(ex.map(go, sys.argv[1:] or list(T))))
