"""Jude's denim jacket: cut from a fitted, photo-scanned shirt, opened at the front, with collar, placket, flap pockets, waistband, cuffs and metal buttons."""
from herolib import *
import heroboot as BO
import herogarb as G
HEM = 0.978
DJ = 0.00082                                                      # metres per texel
sig = lambda x: 1 / (1 + np.exp(-x))
def edge(y): return np.interp(y, [0.93, 1.05, 1.20, 1.34, 1.42, 1.47, 1.52], [0.064, 0.062, 0.062, 0.066, 0.071, 0.077, 0.088])
def arm(V, sd): return tuple(H.joint(V, f"joint-{'l' if sd > 0 else 'r'}-{n}") for n in ('shoulder', 'elbow', 'hand'))
def biggest(m):
    n = len(m.P); l = cg.connected_components(sp.coo_matrix((np.ones(len(m.F) * 2), (np.r_[m.F[:, 0], m.F[:, 1]], np.r_[m.F[:, 1], m.F[:, 2]])), (n, n)), False)[1]; k = np.bincount(l[m.F[:, 0]]).argmax(); return m.sub(l[m.F[:, 0]] == k)
def shell(V, W, hip):
    """torso and sleeves; hip(a) = radius of the trousers around the hips"""
    m = from_asset(G.suit(), V, W, (1, 4, 5)); m.O = None; P = m.P; f = np.where((P[:, 2] > 0.0) & (P[:, 1] < 1.56), np.abs(P[:, 0]) - (edge(P[:, 1]) - 0.004), 1.0); tor = np.zeros(len(P), bool); tor[np.unique(m.F[m.tag == 1])] = True; f = np.where(tor, f, 1.0); m = cut(m, f); fl = (np.abs(np.abs(m.P[:, 0]) - (edge(m.P[:, 1]) - 0.004)) < 2e-5) & (m.P[:, 2] > 0) & (m.P[:, 1] < 1.56); m.W = np.column_stack([m.W, fl.astype(float)]); a = np.arctan2(m.P[:, 0], m.P[:, 2] - 0.03); f = np.where((np.abs(m.P[:, 0]) < 0.15) & (m.P[:, 1] > 1.47), np.interp(np.abs(a), [0.5, 0.87, 1.43, 1.88, 2.45, 3.15], [1.490, 1.496, 1.534, 1.564, 1.572, 1.572]) - m.P[:, 1], 1.0); m = cut(m, f)
    for sd in (1, -1):
        s, e, h = arm(V, sd); d = nz(h - e); t = (m.P - e) @ d; L = np.linalg.norm(h - e); on = (m.P[:, 0] * sd > 0.25) & (t > 0); m = cut(m, np.where(on, L - 0.040 - t, 1.0))
    m = biggest(m)
    # ease: further away from the body than a shirt, falling straight from the chest to the hips
    P0 = m.P.copy(); Ps = smooth(P0, m.F, 14, 0.5); N = H.vnormals(Ps, m.F); arms = m.W[:, [8, 9, 10, 17, 18, 19]].sum(1); P = P0 + N * (0.0095 - 0.0025 * np.clip(arms, 0, 1))[:, None]; tor = np.zeros(len(P), bool); tor[np.unique(m.F[m.tag == 1])] = True
    c = np.array([0, 0.015]); x, z = P[:, 0], P[:, 2] - c[1]; a = np.arctan2(x, z); r = np.hypot(x, z); xs, zs = Ps[:, 0], Ps[:, 2] - c[1]; rs = np.hypot(xs, zs) + 0.0095; y = P0[:, 1]
    lp = np.array(max(loops(m.F), key=lambda l: np.ptp(P0[l][:, 1]))); lo = lp[P0[lp][:, 1] < 1.10]; al = np.arctan2(P0[lo][:, 0], P0[lo][:, 2] - c[1]); o = np.argsort(al); yb = np.interp(a, np.r_[al[o] - 2 * np.pi, al[o], al[o] + 2 * np.pi], np.tile(P0[lo][o, 1], 3)); q = np.clip((1.33 - y) / (1.33 - yb), 0, 1); yn = np.where(tor, 1.33 - (1.33 - y) * (1 + ((1.33 - HEM) / (1.33 - yb) - 1) * q ** 0.35), y); yn = np.where(y > 1.33, y, yn)
    k = sm(1.25, 1.07, y) * tor; full = hip(a) + 0.0175 + 0.004 * np.cos(a * 5 + 0.6); fold = np.clip(r - rs, -0.010, 0.012) * 1.3; rn = np.maximum(rs * (1 - k) + full * k, 0) + fold; tuck = sm(HEM + 0.030, HEM + 0.002, yn) * tor; rn = rn * (1 - tuck) + (hip(a) + 0.0085) * tuck; q = tor * sm(1.33, 1.25, y); P[:, 0] = np.where(q > 0, np.sin(a) * rn * q + P[:, 0] * (1 - q), P[:, 0]); P[:, 2] = np.where(q > 0, c[1] + np.cos(a) * rn * q + P[:, 2] * (1 - q), P[:, 2]); P[:, 1] = yn
    # the open fronts hang a little away from the chest
    e = np.abs(P[:, 0]) - edge(P[:, 1]); fl = np.where(tor & (P[:, 2] > 0.02), np.exp(-np.clip(e, 0, 1) / 0.035), 0) * sm(1.52, 1.42, P[:, 1]); P[:, 2] += 0.010 * fl; P[:, 0] += np.sign(P[:, 0]) * 0.002 * fl; m.P = P; m.base = P0; m.flag = m.W[:, 33] > 0.99; m.W = m.W[:, :33]; tidy_front(m); calm_front(m, hip); return m
def calm_front(m, hip, h=0.16):
    """the fullness over the waistband is gathered beside the button bands, not under them: there the cloth falls straight into the band"""
    P = m.P; tor = np.zeros(len(P), bool); tor[np.unique(m.F[m.tag == 1])] = True; e = np.abs(P[:, 0]) - edge(P[:, 1]); y = P[:, 1]; a = np.arctan2(P[:, 0], P[:, 2] - 0.015); r = np.hypot(P[:, 0], P[:, 2] - 0.015); ft = tor & (P[:, 2] > 0.03); k = sm(0.086, 0.044, e) * ft * sm(HEM + h + 0.03, HEM + h - 0.02, y); rn = r.copy()
    for sd in (1, -1):
        on = ft & (P[:, 0] * sd > 0); q = on & (np.abs(y - HEM - h) < 0.014) & (e < 0.13); o = np.argsort(np.abs(a[q])); g = np.linspace(0.2, 1.2, 40); f = gaussian_filter(np.interp(g, np.abs(a[q])[o], r[q][o]), 2.0, mode='nearest'); t = np.clip((y - HEM) / h, 0, 1); rt = np.interp(np.abs(a), g, f) * t + (hip(a) + 0.0100) * (1 - t) + 0.0045 * np.sin(np.pi * t); rn = np.where(on, r + (rt - r) * k, rn)
    P[:, 0] = np.where(ft, np.sin(a) * rn, P[:, 0]); P[:, 2] = np.where(ft, 0.015 + np.cos(a) * rn, P[:, 2]); m.P = P
def hips(V, j):
    """radius of the trousers per direction, between hip and belt"""
    P = j.P[(j.P[:, 1] > 0.93) & (j.P[:, 1] < 1.06)]; a = np.arctan2(P[:, 0], P[:, 2] - 0.015); r = np.hypot(P[:, 0], P[:, 2] - 0.015); A = np.linspace(-np.pi, np.pi, 73); R = np.array([np.quantile(r[np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) < 0.12], 0.97) for t in A]); R[-1] = R[0]; R = gaussian_filter(R[:-1], 1.2, mode='wrap'); R = np.r_[R, R[0]]; return lambda t: np.interp((np.asarray(t) + np.pi) % (2 * np.pi) - np.pi, A, R)
def rim_(m): return np.array(max(loops(m.F), key=lambda l: np.ptp(m.P[l][:, 1])))
def tidy_front(m):
    """the edge itself runs straight and smooth, and so does the stiff band of cloth beside it"""
    L = rim_(m); P = m.P.copy(); T = cKDTree(P); mv = np.zeros_like(P); wt = np.zeros(len(P))
    for sd in (1, -1):
        e = L[m.flag[L] & (np.sign(P[L][:, 0]) == sd)]; e = e[np.argsort(-P[e][:, 1])]; y = P[e][:, 1]; g = np.linspace(y.max(), y.min(), 60); z = gaussian_filter(np.interp(-g, -y, P[e][:, 2]), 4.0, mode='nearest'); x = sd * (edge(g) - 0.003); fz = lambda v: np.interp(-v, -g, z); fx = lambda v: np.interp(-v, -g, x); on = (P[:, 0] * sd > 0) & (P[:, 2] > 0.03) & (P[:, 1] <= y.max() + 0.004); d = np.abs(P[:, 0] - fx(P[:, 1])); k = np.where(on, np.exp(-(d / 0.030) ** 2), 0); ez = np.interp(-P[:, 1], -y, P[e][:, 2]); ex = np.interp(-P[:, 1], -y, P[e][:, 0]); mv[:, 2] += (fz(P[:, 1]) - ez) * k; mv[:, 0] += (fx(P[:, 1]) - ex) * k; wt = np.maximum(wt, k)
    P = P + mv; b = border(m.F, len(P)) if False else np.zeros(len(P), bool); b[L] = True; Q = P.copy()
    for _ in range(10): S_ = smooth(Q, m.F, 1, 0.6); k = (sm(0.25, 0.75, wt) * ~b)[:, None]; Q = Q * (1 - k) + S_ * k
    m.P = Q
def front(m, sd):
    """the cut front edge from the neck down"""
    L = rim_(m); e = L[m.flag[L] & (np.sign(m.P[L][:, 0]) == sd)]; e = e[np.argsort(-m.P[e][:, 1])]; return m.P[e], m.W[e]
def placket(m, S, sd):
    """folded band along the front edge: 34 mm wide outside, 30 mm inside"""
    Q, w = front(m, sd); Q, w = even(Q, 15, w); Q[-1] += (Q[-1] - Q[-2]) * 0.18; Q[0] -= (Q[0] - Q[1]) * 0.07; d = nz(np.gradient(Q, axis=0)); rows = []; wr = []; low = 1 - 0.62 * sm(HEM + 0.034, HEM + 0.010, Q[:, 1])          # its end slips under the waistband
    for g, lift in ((-0.030, -0.0045), (-0.014, -0.0040), (-0.0005, -0.0032), (0.0022, 0.0002), (-0.0005, 0.0036), (-0.006, 0.0042), (-0.020, 0.0038), (-0.0325, 0.0036), (-0.0345, 0.0004)):
        R = []
        for p, t, lk in zip(Q, d, low): _, n, _ = S.near(p); s = nz(np.cross(t, n)) * (1 if np.cross(t, n)[0] * sd < 0 else -1); q = p - s * -g if False else p + s * g * 1.0; b, n2, _ = S.near(q) if g < -0.004 else (q, n, 0); R.append(b + n2 * lift * (lk if lift > 0 else 1.0))
        rows.append(R); wr.append(w)
    rows = np.array(rows)
    for _ in range(3): rows[:, 1:-1] = rows[:, 1:-1] * 0.5 + (rows[:, :-2] + rows[:, 2:]) * 0.25
    for r_ in (5, 6, 7):
        for i in range(rows.shape[1]): g_, n_, _ = S.near(rows[r_, i]); rows[r_, i] += n_ * max(0.0, 0.0030 * low[i] - (rows[r_, i] - g_) @ n_)
        for i in range(rows.shape[1]):          # a fold of the jacket that bulges over the band is passed on the outside
            p_ = rows[r_, i]; h_ = nz(np.array([p_[0], 0, p_[2] - 0.015])); q_ = S.ray(p_ + h_ * 0.022, -h_)
            if q_ is not None: rows[r_, i] = p_ + h_ * max(0.0, (q_[0] - p_) @ h_ + 0.0030 * low[i])
    for _ in range(1): rows[5:8, 1:-1] = np.maximum(rows[5:8, 1:-1] * [0, 0, 1], (rows[5:8, 1:-1] * 0.5 + (rows[5:8, :-2] + rows[5:8, 2:]) * 0.25) * [0, 0, 1]) + rows[5:8, 1:-1] * [1, 1, 0]
    return outward(grid(rows, np.vstack(wr), D=DJ, tag=10), S, np.arange(15 * 4, 15 * 8))
def end_cap(m, S, r, n, col=0):
    """closes the folded band at its top"""
    E_ = m.P.reshape(r, n, 3)[:, col]; F = [(0, 1, 6), (0, 6, 7), (0, 7, 8), (1, 2, 5), (1, 5, 6), (2, 3, 4), (2, 4, 5)]; c = Mesh(E_, F); c.T = c.F.copy(); t = nz(m.P.reshape(r, n, 3)[2, col] - m.P.reshape(r, n, 3)[2, col + 1]); a = nz(E_[8] - E_[3]); b = np.cross(t, a); c.U = np.column_stack([(E_ - E_[3]) @ a, (E_ - E_[3]) @ b]) / DJ + 6; c.W = m.W.reshape(r, n, -1)[:, col]; c.tag[:] = 10
    if (c.N() @ t).sum() < 0: c.F = c.F[:, ::-1].copy(); c.T = c.T[:, ::-1].copy()
    return c
def ring(c, d, up, r, n, a0=0.0): x = nz(np.cross(up, d)); y = np.cross(d, x); A = a0 + np.arange(n) * 2 * np.pi / n; return np.array([c + (x * np.sin(t) + y * np.cos(t)) * (r(t) if callable(r) else r) for t in A])
def cuff(m, V, sd, n=20):
    s, e, h = arm(V, sd); d = nz(h - e); L = min((l for l in loops(m.F) if (m.P[l][:, 0] * sd > 0.35).all()), key=len); Q, w = m.P[L], m.W[L]; c = Q.mean(0); t0 = (c - e) @ d; q = Q - c; q = q - np.outer(q @ d, d); up = np.array([0, 0, 1.0]); x = nz(np.cross(up, d)); y = np.cross(d, x); a = np.arctan2(q @ x, q @ y); r = np.linalg.norm(q, axis=1); o = np.argsort(a); A, R0 = a[o], r[o]; rr = lambda t: float(np.interp((t + np.pi) % (2 * np.pi) - np.pi, np.r_[A - 2 * np.pi, A, A + 2 * np.pi], np.r_[R0, R0, R0])); R1 = np.array([rr(t) for t in np.arange(n) * 2 * np.pi / n]); R1 = gaussian_filter(R1, 1.6, mode='wrap'); rows = []
    for g, k in ((-0.0140, -0.0105), (-0.0035, 0.0008), (-0.0015, 0.0030), (0.010, 0.0034), (0.030, 0.0026), (0.0475, 0.0022), (0.0500, 0.0004), (0.0485, -0.0022), (0.036, -0.0034)): f = lambda t, k=k: R1[int(round(t / (2 * np.pi) * n)) % n] + k; rows.append(ring(c + d * g, d, up, f, n))
    ws = w.mean(0); hd = 10 if sd > 0 else 19; W_ = np.repeat(ws[None], len(rows) * n, 0); return outward(grid(rows, W_, wrap=True, D=DJ, tag=20 if sd > 0 else 21), None, np.arange(n * 3, n * 6), (c, d)), (c, d, up, R1)
def waist(m, hip, w, pl=None):
    """waistband from front edge to front edge"""
    r0 = float(hip(0.35)) + 0.0085; a0 = np.arcsin(edge(0.95) / r0) - 0.012; aL, aR = [a0, a0] if pl is None else [float(np.arctan2(abs(q[0]), q[2] - 0.015)) - 0.0012 / r0 for q in (p_.P.reshape(9, 15, 3)[3, -1] for p_ in pl)]; A = np.linspace(aL, 2 * np.pi - aR, 44); print('waistband starts at', round(aL, 3), round(aR, 3), 'was', round(float(a0), 3)); S = np.array([np.sin(A), 0 * A, np.cos(A)]).T; R = gaussian_filter(hip(A), 1.0, mode='nearest') + 0.0085; rows = []
    for y, k in ((HEM + 0.004, -0.0045), (HEM + 0.0035, 0.0006), (HEM + 0.001, 0.0030), (HEM - 0.010, 0.0038), (HEM - 0.030, 0.0034), (HEM - 0.0445, 0.0024), (HEM - 0.0470, 0.0), (HEM - 0.0450, -0.0030), (HEM - 0.020, -0.0045)): rows.append(np.column_stack([S[:, 0] * (R + k), np.full(len(A), y), 0.015 + S[:, 2] * (R + k)]))
    P = np.array(rows); m2 = outward(grid(P, None, D=DJ, tag=30), None, np.arange(44 * 2, 44 * 6), (np.array([0, 0, 0.015]), np.array([0, 1.0, 0]))); m2.W = near_w(w, m2.P); caps = []
    for e, fl in ((0, True), (-1, False)):
        E_ = P[:, e]; mid = E_[2:7].mean(0); F = [(k, k + 1, 8) for k in range(7)]; c = Mesh(E_.copy(), [f if fl else f[::-1] for f in F], None, None); c.T = c.F.copy(); c.U = np.column_stack([np.hypot(c.P[:, 0] - mid[0], c.P[:, 2] - mid[2]) / DJ + 2, (HEM + 0.004 - c.P[:, 1]) / DJ]); c.W = near_w(w, c.P); c.tag[:] = 31; caps.append(c)
    return [m2] + caps
def near_w(src, P):
    """skin weights of the nearest place on another mesh"""
    S = src if isinstance(src, Surf) else Surf(src); return np.array([S.near(p)[2] for p in P])
def neckline(m):
    """from the right front round the back to the left front"""
    L = rim_(m); fl = m.flag[L]; P = m.P[L]; on = (~fl & (P[:, 1] > 1.44)); tops = [max(np.where(fl & (np.sign(P[:, 0]) == s))[0], key=lambda i: P[i, 1]) for s in (-1, 1)]; on[tops] = True; Q, w = P[on], m.W[L][on]; a = np.arctan2(Q[:, 0], -(Q[:, 2] - 0.03)); o = np.argsort(a); return Q[o], w[o]
def neck_base(m, n=33):
    """the line on which the collar stands, the same left and right"""
    Q, w = neckline(m); Q, w = even(Q, 60, w); K0 = Q.copy(); Q = np.column_stack([gaussian_filter(Q[:, i], 1.5, mode='nearest') for i in range(3)]); f_ = np.exp(-np.arange(60) / 5.0)[:, None]; Q = Q + (K0[0] - Q[0]) * f_ + (K0[-1] - Q[-1]) * f_[::-1]; Q, w = even(Q, n, w); mi = np.array([-1.0, 1, 1]); Q = (Q + Q[::-1] * mi) / 2; return Q, w
def tuck(m, Q):
    """the raw neckline of the shell disappears between the two layers of the collar"""
    B = Curve(Q, 0.0015).P if hasattr(Curve(Q, 0.0015), 'P') else even(Q, 400); L = rim_(m); fl = m.flag[L]; P = m.P[L]; on = (~fl & (P[:, 1] > 1.44)); tops = [max(np.where(fl & (np.sign(P[:, 0]) == s))[0], key=lambda i: P[i, 1]) for s in (-1, 1)]; on[tops] = True; I = L[on]; q = B[np.linalg.norm(m.P[I][:, None] - B[None], axis=2).argmin(1)]; out = nz(q * [1, 0, 1]); D = np.zeros_like(m.P); D[I] = q + out * 0.0008 - np.array([0, 0.0016, 0]) - m.P[I]; print('neckline moved by mm (most)', round(float(np.linalg.norm(D[I], axis=1).max() * 1000), 1)); e = np.unique(np.sort(np.vstack([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1), axis=0); w = np.zeros(len(m.P)); S_ = np.zeros_like(m.P); isr = np.zeros(len(m.P), bool); isr[I] = True
    for a, b in ((e[:, 0], e[:, 1]), (e[:, 1], e[:, 0])): k = isr[b] & ~isr[a]; np.add.at(S_, a[k], D[b[k]]); np.add.at(w, a[k], 1)
    fr = np.isin(np.arange(len(m.P)), L); k = (w > 0) & ~isr; D[k] = S_[k] / w[k][:, None] * np.where(fr[k], 0.35, 0.5)[:, None]; m.P = m.P + D; return m
def collar(m, S, Q, w, over=None):
    n = len(Q); mi = np.array([-1.0, 1, 1]); s = np.linspace(-1, 1, n); b = np.abs(s); h = 0.031 * (1 - sm(0.62, 1.0, b)) + 0.004; wd = 0.056 + 0.022 * sm(0.55, 1.0, b); t = nz(np.gradient(Q, axis=0)); rows = [[] for _ in range(11)]; W_ = [[] for _ in range(11)]
    for i in range(n):
        p, nn, ww = S.near(Q[i]); nn = nz(nn + S.near(Q[i] * mi)[1] * mi); out = nz(np.array([Q[i, 0], 0, Q[i, 2] - 0.0])); up = nz(np.array([-out[0] * 0.30, 1, -out[2] * 0.30])); d = nz(np.cross(nn, t[i])); d = d * (1 if d @ (out - np.array([0, 0.6, 0])) > 0 else -1); k = sm(0.80, 1.0, b[i]); d = nz(d * (1 - k) + np.array([np.sign(s[i]) * 0.52, -0.84, 0.10]) * k); B = p + nn * 0.001
        def at(q):                                              # place on the jacket at the fraction q of the fall, lifted
            g, n2, w2 = S.near(p + d * wd[i] * q); return g, n2, w2
        X = [B - out * 0.0024 - up * 0.0080 * (1 - k), B - out * 0.0035 + up * h[i] * 0.55, B - out * 0.0022 + up * h[i] * 0.93, B + out * 0.0022 + up * (h[i] + 0.0022)]; w4 = [ww] * 4
        for q in (0.14, 0.42, 0.72, 0.985): g, n2, w2 = at(q); lf = (h[i] * 0.98) * (1 - q) ** 1.9 + 0.0052 + 0.0045 * np.sin(np.pi * q); X.append(g + n2 * lf * (1 - 0.35 * (1 - q)) + up * lf * 0.35 * (1 - q)); w4.append(w2)
        g, n2, w2 = at(1.0); X += [g + n2 * 0.0036]; w4.append(w2); g, n2, w2 = at(0.97); X += [g + n2 * 0.0020]; w4.append(w2); g, n2, w2 = at(0.60); X += [g + n2 * 0.0022]; w4.append(w2)
        for r, x, y in zip(rows, X, w4): r.append(x)
        for r, y in zip(W_, w4): r.append(y)
    P = np.array(rows); W_ = np.array(W_)
    for _ in range(6): P[2:, 1:-1] = P[2:, 1:-1] * 0.5 + (P[2:, :-2] + P[2:, 2:]) * 0.25
    T = over or S; least = {4: 0.0085, 5: 0.0085, 6: 0.0072, 7: 0.0056, 8: 0.0038, 9: 0.0022, 10: 0.0024}          # smoothing pulled it into the shoulder: lift it back out
    for it in range(3):
        up_ = np.zeros(P.shape[:2] + (3,))
        for r_, lo_ in least.items():
            for i in range(n): g, n2, _ = T.near(P[r_, i]); up_[r_, i] = n2 * max(0.0, lo_ - (P[r_, i] - g) @ n2)
        P += up_
        if it < 2: P[4:, 1:-1] = P[4:, 1:-1] * 0.6 + (P[4:, :-2] + P[4:, 2:]) * 0.2
    m2 = outward(grid(P, W_.reshape(-1, W_.shape[-1]), D=DJ, tag=40), S, np.arange(n * 5, n * 7)); caps = []
    for e, fl in ((0, False), (-1, True)):                       # the short front ends
        E_ = P[3:11, e]; F = [(k, k + 1, 7 - k) for k in range(3)] + [(k + 1, 6 - k, 7 - k) for k in range(3)]; F = [f for f in F if len(set(f)) == 3]; c = Mesh(E_, [f[::-1] if fl else f for f in F]); c.T = c.F.copy(); c.U = np.column_stack([np.linalg.norm(E_ - E_[0], axis=1) / DJ, np.r_[np.zeros(4), np.full(4, 4.0)]]); c.W = W_[3:11, e]; c.tag[:] = 41; caps.append(c)
    return [m2] + caps
def flap(S, sd, a0=0.655, a1=1.135, y1=1.374, h0=0.036, h1=0.054, n=9, r=5):
    """pointed pocket flap, 3 mm proud"""
    rows, W_ = [], []; A = np.linspace(a0, a1, n)
    for i, v in enumerate(np.linspace(0, 1, r)):
        R = []
        for j, a in enumerate(A): x = abs(2 * j / (n - 1) - 1); h = h1 - (h1 - h0) * x ** 1.15; p, nn, w = S.polar(sd * a, y1 - h * v); R.append(p + nn * (0.0022 + 0.0022 * np.sin(np.pi * min(v * 1.1, 1)) + 0.0010 * v)); W_.append(w)
        rows.append(R)
    P = np.array(rows); W_ = np.array(W_).reshape(r, n, -1); C = [P[0, 0]]; rim = np.vstack([P[:, 0], P[-1, 1:], P[-2::-1, -1]]); wr = np.vstack([W_[:, 0], W_[-1, 1:], W_[-2::-1, -1]]); low = []
    for p in rim: q, nn, _ = S.near(p); low.append(q + nn * 0.0002)
    top = outward(grid(P, W_.reshape(-1, W_.shape[-1]), D=DJ, tag=50), S); side = outward(grid([rim, low], np.vstack([wr, wr]), D=DJ, tag=51), None, None, (P.mean((0, 1)), S.near(P.mean((0, 1)))[1])); return [top, side]
def button(p, n, w, r=0.0086, k=10, up=(0, 1, 0)):
    x = nz(np.cross(up, n)); y = np.cross(n, x); A = np.arange(k) * 2 * np.pi / k; c = np.array([x * np.sin(t) + y * np.cos(t) for t in A]); P = np.vstack([p + c * r - n * 0.0005, p + c * r * 0.98 + n * 0.0013, p + c * r * 0.62 + n * 0.0023, [p + n * 0.0021]]); F = []
    for i in range(k): j = (i + 1) % k; F += [(i, j, k + j), (i, k + j, k + i), (k + i, k + j, 2 * k + j), (k + i, 2 * k + j, 2 * k + i), (2 * k + i, 2 * k + j, 3 * k)]
    q = np.vstack([c * r * 1.15, c * r, c * r * 0.62, [[0, 0, 0]]]); U = np.column_stack([q @ x, -(q @ y)]) / DJ + 14; m = Mesh(P, [f[::-1] for f in F], None, U, np.repeat(np.asarray(w)[None], len(P), 0), np.full(len(F), 60)); m.T = m.F.copy(); return m
def build(V, W, trousers):
    hip = hips(V, trousers); m = shell(V, W, hip); Qn, wn = neck_base(m); tuck(m, Qn); S = Surf(m); L = dict(shell=[m]); L['placket'] = [placket(m, S, s) for s in (1, -1)]; c = [cuff(m, V, s) for s in (1, -1)]; L['cuff'] = [x[0] for x in c]; L['waist'] = waist(m, hip, S, L['placket']); L['pcap'] = [end_cap(q, S, 9, 15) for q in L['placket']]; L['collar'] = collar(m, S, Qn, wn, over=Surf(join_mesh([m] + L['placket']))); L['flap'] = [q for s in (1, -1) for q in flap(S, s)]; B = []; band = Surf(L['placket'][0]); wb = Surf(L['waist'][0])
    for y in np.linspace(1.452, 1.035, 6): p, n, w = band.ray((edge(y) + 0.0155, y, 0.40), (0, 0, -1)); B.append(button(p, n, w))
    p, n, w = wb.ray((edge(0.95) + 0.018, HEM - 0.022, 0.40), (0, 0, -1)); B.append(button(p, n, w))
    for k, s in enumerate((1, -1)): f = Surf(L['flap'][2 * k]); p, n, w = f.near(S.polar(s * 0.895, 1.334)[0] + np.array([0, 0, 0.01])); B.append(button(p, n, w, 0.0076))
    for k, s in enumerate((1, -1)): c0, d, up, R = c[k][1]; f = Surf(L['cuff'][k]); x = nz(np.cross(np.array([0, 0, 1.0]), d)); q = c0 + d * 0.026 + nz(-x * s * 0.9 + np.array([0, -0.6, 0.0])) * 0.09; p, n, w = f.near(q); B.append(button(p, n, w, 0.0076))
    L['button'] = B; L['surf'] = S; L['hip'] = hip; return L
from canvas import *; import glob
SIZE = 2048; DT = 0.0011; JS = 0.86; JP = 0.00141 * 0.80 / JS; TN = 72                                         # metres per texel of the trousers' photograph after shrinking
def tee(V, W, jack, hip, n=TN, rows=17, hem_=0.922):
    """white cotton T-shirt: a clean grid hanging from the crew neck; long only where the open jacket shows it. -> [body, collar band]"""
    a = mhclo.Asset('sys/clothes/male_casualsuit06'); m = from_asset(a, V, W, (0, 1)); T = Surf(m); byt = {t: Surf(m.sub(m.tag == t)) for t in (0, 1)}; L = max(loops(m.F), key=lambda l: m.P[l][:, 1].mean()); Q = m.P[L]; c = np.array([0, 0, 0.012]); an = np.arctan2(Q[:, 0] - c[0], Q[:, 2] - c[2]); o = np.argsort(an); A = (np.arange(n) + 0.5) * 2 * np.pi / n - np.pi; f = lambda v: np.interp(A, np.r_[an[o] - 2 * np.pi, an[o], an[o] + 2 * np.pi], np.tile(v[o], 3)); r = gaussian_filter(f(np.hypot(Q[:, 0] - c[0], Q[:, 2] - c[2])), 2.4, mode='wrap'); y = gaussian_filter(f(Q[:, 1]), 3.4, mode='wrap'); r = (r + r[::-1]) / 2; y = (y + y[::-1]) / 2; cols, wc = [], []
    for t, r0, y0 in zip(A, r, y):
        d = np.array([np.sin(t), 0, np.cos(t)]); p, nn, w = T.near(c + d * r0 + np.array([0, y0, 0])); path_, ws = [p], [w]; dr = nz(d * 0.5 + np.array([0, -0.8, 0])); full = 0.75 * (1 - sm(0.80, 1.20, abs(t))) + 0.125; l = 0
        while l < full and p[1] > 0.965:
            q, nn, w = T.near(p + dr * 0.007); h = max(np.hypot(q[0] - c[0], q[2] - c[2]), 0.02); q = np.array([c[0] + d[0] * h, q[1], c[2] + d[2] * h]); st = q - p; k = np.linalg.norm(st)
            if k < 1e-4: break
            dr = nz(st / k * 0.8 + np.array([0, -0.35, 0])); p = q; l += k; path_.append(p); ws.append(w)
        R, Wc = even(np.array(path_), rows, np.array(ws)); cols.append(R); wc.append(Wc)
    P = np.array(cols).transpose(1, 0, 2); W_ = np.array(wc).transpose(1, 0, 2); P0 = P.copy(); a_ = np.arctan2(P[..., 0], P[..., 2] - 0.015); y = P[..., 1]; fr = sm(1.0, 0.8, np.abs(A))[None]; q = np.clip((1.20 - y) / (1.20 - 0.967), 0, 1); y2 = np.where(y < 1.20, 1.20 - (1.20 - y) * (1 + ((1.20 - hem_) / (1.20 - 0.967) - 1) * q ** 0.5), y); y = y * (1 - fr) + y2 * fr; r = np.hypot(P[..., 0], P[..., 2] - 0.015); low = hip(a_) + 0.0055; k = sm(1.17, 1.03, y) * fr; bunch = 0.0042 * np.sin((y - 0.93) * 150 + 1.6 * np.sin(a_ * 4.0 + 0.7)) * sm(1.10, 1.03, y) * sm(0.925, 0.955, y) + 0.0030 * np.cos(a_ * 15 + 2.0 * np.sin(y * 21)) * sm(1.25, 1.02, y); rn = np.maximum(r * (1 - k) + low * k, low * sm(1.10, 1.04, y) * fr) + (bunch + 0.0016) * fr; P[..., 0] = np.sin(a_) * rn; P[..., 2] = 0.015 + np.cos(a_) * rn; P[..., 1] = y
    for i_ in range(rows):
        for j_ in range(n):
            g, nn, _ = jack.near(P[i_, j_]); e = P[i_, j_] - g; d = e @ nn
            c_ = 0.0050 + 0.021 * float(sm(0.006, 0.032, abs(P[i_, j_, 0]) - float(edge(P[i_, j_, 1])))) * float(sm(1.52, 1.47, P[i_, j_, 1]))
            if i_ > 1 and np.linalg.norm(e) < 0.060 and d > -c_: P[i_, j_] += nn * (-c_ - d)
    for _ in range(2): P[1:-1] = P[1:-1] * 0.6 + (np.roll(P[1:-1], 1, 1) + np.roll(P[1:-1], -1, 1)) * 0.1 + (P[:-2] + P[2:]) * 0.1
    # the hem hangs in one soft line
    h_ = np.abs(A) < 1.0; k_ = sm(1.0, 0.82, np.abs(A)); P[-1, :, 1] = P[-1, :, 1] * (1 - k_) + (hem_ + 0.0030 * np.cos(5.0 * A + 0.8) + 0.0015 * np.sin(9 * A) + 0.0100 * sm(0.10, 0.50, np.abs(A)) + 0.022 * sm(0.50, 0.85, np.abs(A))) * k_
    for i_ in (-1, -2): q_ = P[i_] - [0, 0, 0.015]; r_ = np.hypot(q_[:, 0], q_[:, 2]); g_ = gaussian_filter(r_, 1.6, mode='wrap'); f_ = (g_ / np.maximum(r_, 1e-6) - 1) * k_ * (1.0 if i_ == -1 else 0.5) + 1; P[i_, :, 0] = q_[:, 0] * f_; P[i_, :, 2] = 0.015 + q_[:, 2] * f_
    lip = P[-1:] - np.stack([np.sin(a_[-1]) * 0.003, -0.002 * np.ones(n), np.cos(a_[-1]) * 0.003], -1)[None]; G_ = np.concatenate([P, lip]); b = outward(grid(G_, np.concatenate([W_, W_[-1:]]).reshape(-1, W_.shape[-1]), wrap=True, D=DT, tag=80), None, np.arange(n * 3, n * 12), (np.array([0, 0, 0.0]), np.array([0, 1.0, 0]))); old = np.zeros((len(b.F), 3, 2)); src = np.concatenate([P0, P0[-1:]]).reshape(-1, 3)
    for i_, f_ in enumerate(b.F):
        cen = src[f_].mean(0); t = 1 if np.linalg.norm(byt[1].near(cen)[0] - cen) <= np.linalg.norm(byt[0].near(cen)[0] - cen) else 0; S_ = byt[t]
        for k_ in range(3): g, _, fi, _ = S_.t.find_nearest(Vector(src[f_[k_]])); b_ = S_.bary(np.array(g), fi); old[i_, k_] = (b_ / b_.sum()) @ S_.m.U[S_.m.T[fi]]
    b.old = old; bk = [(r_ * n, (r_ + 1) * n) for r_ in range(rows)]; ub = unwrap(b, bk, b.P[b.F][..., 1]); ub.U = ub.U / DT; ub.tag[:] = 80; ub.old = old; b = ub; N0 = P[0]; ax = np.stack([np.sin(A), 0 * A, np.cos(A)], -1); up = np.array([0, 1.0, 0]); wd = 0.0175; lean = 0.30 + 0.25 * np.cos(A)[:, None] ** 2; e = nz(up - ax * lean); O_ = nz(ax + up * 0.45); R = [N0 + O_ * 0.0006 - e * 0.001, N0 + O_ * 0.0030 + e * 0.0004, N0 + O_ * 0.0031 + e * wd * 0.5, N0 + O_ * 0.0027 + e * wd * 0.94, N0 + O_ * 0.0012 + e * wd, N0 - O_ * 0.0012 + e * wd * 0.90, N0 - O_ * 0.0016 + e * wd * 0.3]; band = outward(grid(np.array(R), np.tile(W_[0], (7, 1)), wrap=True, D=DT, tag=81), None, np.arange(n, n * 4), (np.array([0, 0, 0.012]), up)); band.old = np.zeros((len(band.F), 3, 2)); return [b, band]
def outfit(V, W, say=print):
    """-> joined mesh laid out on the sheet, canvas"""
    j = from_asset(G.suit(), V, W, (2, 3)); L = build(V, W, j); m = L['shell'][0]; old = m.seam(); adj = {}
    for f, t in zip(m.F, m.tag):
        for a, b in ((0, 1), (1, 2), (2, 0)): adj.setdefault((min(f[a], f[b]), max(f[a], f[b])), []).append(int(t))
    seams = [e for e, t in adj.items() if len(set(t)) > 1 or (t[0] in (4, 5) and e in old)]; R = np.array(rim_(m)); P = m.P; arms = {}
    for t, sd in ((5, 1), (4, -1)):
        ah = np.array(sorted({v for e, q in adj.items() if len(set(q)) > 1 and t in q for v in e})); arms[sd] = ah; lo = ah[np.argmin(P[ah][:, 1])]; hi = ah[np.argmax(P[ah][:, 1] - 0.5 * np.abs(P[ah][:, 2] - 0.0))]; ar = np.arctan2(P[:, 0], P[:, 2] - 0.015); tg = sd * 1.70; hm = R[(P[R][:, 1] < HEM + 0.01)]; hv = hm[np.argmin(np.abs(ar[hm] - tg))]; nk = R[(P[R][:, 1] > 1.50) & ~m.flag[R]]; nv = nk[np.argmin(np.abs(np.arctan2(P[nk][:, 0], P[nk][:, 2] - 0.03) - sd * 1.55))]; s1 = path(m, lo, hv, lambda q: 60 * np.abs(np.arctan2(q[:, 0], q[:, 2] - 0.015) - tg)); c0, c1 = P[hi], P[nv]; dd = nz(c1 - c0); s2 = path(m, hi, nv, lambda q: 60 * np.linalg.norm(np.cross(q - c0, dd), axis=1)); seams += list(zip(s1[:-1], s1[1:])) + list(zip(s2[:-1], s2[1:])); arms[(sd, 'side')], arms[(sd, 'top')] = s1, s2
    up = P[m.F][..., 1].copy()
    for t, sd in ((5, 1), (4, -1)): v = np.unique(m.F[m.tag == t]); s, e, h = arm(V, sd); d1, d2 = nz(e - s), nz(h - e); la = np.linalg.norm(e - s); k = (P[v] - s) @ d1; k2 = la + (P[v] - e) @ d2; q = np.zeros(len(P)); q[v] = -np.where(k < la, k, k2); up[m.tag == t] = q[m.F[m.tag == t]]
    nw = unwrap(m, seams, up); nw.U = nw.U / DJ; tg = {1: 1, 4: 2, 5: 3}; nw.tag = np.array([tg[int(t)] for t in m.tag]); O = [(nw, m.U[m.T], 1)]
    for k in ('placket', 'pcap', 'cuff', 'waist', 'collar', 'flap', 'button'):
        for i, p in enumerate(L[k]):
            if p.tag[0] == 10: p.tag[:] = 10 + i
            O.append((p, np.zeros((len(p.F), 3, 2)), 0))
    tt = tee(V, W, L['surf'], L['hip']); O += [(tt[0], tt[0].old, 2), (tt[1], tt[1].old, 0)]; oj = j.U[j.T].copy(); j.tag = np.where(j.tag == 2, 70, 71); sj = j.seam(); tj_ = {}
    for f, t in zip(j.F, j.tag):
        for a, b in ((0, 1), (1, 2), (2, 0)): tj_.setdefault((min(f[a], f[b]), max(f[a], f[b])), set()).add(int(t))
    nj = unwrap(j, list(sj | {e for e, q in tj_.items() if len(q) > 1}), j.P[j.F][..., 1]); j.T, j.U = nj.T, nj.U / JP; O.append((j, oj, 1)); own, rest, foot = BO.parts_(V); over_boots(j, own); b0 = len(O); O += [(p, np.zeros((len(p.F), 3, 2)), 0) for p in own]; uo = np.cumsum([0] + [len(o[0].U) for o in O]); M = join_mesh([o[0] for o in O]); M.old = np.concatenate([o[1] for o in O]); M.src = np.concatenate([np.full(len(o[0].F), o[2]) for o in O]); U0 = M.U.copy(); tv = np.unique(M.T[np.isin(M.tag, (80, 81))])
    if os.environ.get('DUMP'): import pickle; pickle.dump((M.P, M.F, M.T, M.U, M.W, M.tag, tv), open(os.environ['DUMP'], 'wb')); raise SystemExit
    for q in (1.0, 0.96, 0.92, 0.86, 0.80):
        M.U = U0.copy(); M.U[tv] *= q
        try: u = pack(M, SIZE, turn=(10, 11, 30)); break
        except ValueError as e: say(str(e)[:60], q)
    pc = [M]; old_, src_ = [M.old], [M.src]
    for p, f in rest: p.U = M.U[uo[b0 + f]:uo[b0 + f + 1]].copy(); pc.append(p); old_.append(np.zeros((len(p.F), 3, 2))); src_.append(np.zeros(len(p.F), M.src.dtype))
    M = join_mesh(pc); M.old, M.src = np.concatenate(old_), np.concatenate(src_); L['foot'] = foot; L['bootparts'] = own; L['dt'] = DT / q; say('sheet used', round(float(u), 3), 'triangles', len(M.F)); L['arms'] = arms; L['oldseam'] = np.vstack([P[a] * (1 - t) + P[b] * t for a, b in old if adj.get((min(a, b), max(a, b)), [0])[0] == 1 for t in (0, 0.33, 0.67)]); L['tee'] = tt; L['jeans'] = [j]; return M, L
def over_boots(j, own):
    """the trouser legs hang over the boots: no leather shows through the denim, the shaft stays inside the leg"""
    from scipy.spatial import cKDTree
    e = np.unique(np.sort(np.vstack([j.F[:, [0, 1]], j.F[:, [1, 2]], j.F[:, [2, 0]]]), 1), axis=0); n = len(j.P); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for sd in (1, -1):
        up = own[0] if sd > 0 else BO.mirrored(own[0]); ax = lambda y: np.array([np.interp(y, [0.09, 0.19], c) for c in zip(*(up.P[np.abs(up.P[:, 1] - h) < 0.012].min(0) / 2 + up.P[np.abs(up.P[:, 1] - h) < 0.012].max(0) / 2 for h in (0.125, up.P[:, 1].max() - 0.012)))])
        sel = np.flatnonzero((j.P[:, 1] < 0.26) & (j.P[:, 0] * sd > 0)); S = Surf(j)
        # shaft: at least 5 mm inside the denim, where denim covers it
        for m, s2 in ((own[0], 1),):
            if sd < 0: continue
            for i in np.flatnonzero(m.P[:, 1] > 0.112): c = ax(m.P[i, 1]); c[1] = m.P[i, 1]; d = m.P[i] - c; r = np.linalg.norm(d); h = S.ray(c, d / r); q = (np.linalg.norm(h[0] - c) - 0.006) / r if h is not None else 1; m.P[i] = c + d * np.clip(q, 0.72, 1)
        B = Surf(BO.mirrored(own[0]) if sd < 0 else own[0])
        for it in range(6):
            D = np.zeros_like(j.P); w = np.zeros(n)
            for i in sel:
                q, nn, _ = B.near(j.P[i]); a = (j.P[i] - q) @ nn; far = np.linalg.norm(j.P[i] - q)
                if q[1] < 0.185 and far < 0.03 and a < 0.0065: D[i] = nn * np.array([1, 0.35, 1]) * (0.0065 - a); w[i] = 1
            if not w.any(): break
            Q = D.copy()
            for _ in range(8): Q = np.where(w[:, None] > 0, np.where((np.linalg.norm(D, axis=1) > np.linalg.norm(A @ Q, axis=1))[:, None], D, A @ Q), (A @ Q) * 0.92)
            j.P = j.P + Q * (sm(0.30, 0.22, j.P[:, 1]) * (j.P[:, 0] * sd > 0))[:, None]
OCHRE = '#b5813f'
def rows_of(p, r, n): return p.P.reshape(r, n, 3)
def mix(R, i, t): return R[i] * (1 - t) + R[i + 1] * t
def shirt_normals(a):
    """photographed folds without the scratches of the original (thin wrong lines)"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../build/hero'); os.makedirs(f, exist_ok=True); f += '/shirt_n.npy'
    if not os.path.exists(f):
        from scipy.ndimage import median_filter
        n = photo(a.dir + '/male_casualsuit01_normal.png'); m = n.copy()
        for k in range(3): m[..., k] = median_filter(n[..., k], 9)
        u = np.zeros((2048, 2048), 'f4'); u[:, 735:1440] = 1; u = gaussian_filter(u, 3)[..., None]; np.save(f, (n * u + m * (1 - u)).astype('f4'))          # the trousers in the middle stay sharp
    return np.load(f)
def polyd(pt, Q):
    """distance to the outline of a polygon (inside positive); pt (..., 2)"""
    Q = np.asarray(Q, float); d = np.full(pt.shape[:-1], 1e9, 'f4'); ins = np.zeros(pt.shape[:-1], bool)
    for a, b in zip(Q, np.roll(Q, -1, 0)): e = b - a; w = pt - a; t = np.clip((w @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(w - t[..., None] * e, axis=-1)); c = (a[1] > pt[..., 1]) != (b[1] > pt[..., 1]); ins ^= c & (pt[..., 0] < (b[0] - a[0]) * (pt[..., 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(ins, d, -d)
def paint(M, L, V, solids=()):
    C = Canvas(M, SIZE, {70: JP, 71: JP, 80: L['dt'], 81: L['dt'], **{t: DJ for t in (1, 2, 3, 10, 11, 20, 21, 30, 31, 40, 41, 50, 51, 60)}, BO.UPPER: BO.DU, BO.WALL: BO.DW, BO.UNDER: 0.002, BO.LACE: 0.0008, BO.EYE: 0.0008}); S = Surf(L['shell'][0]); suit_ = G.suit(); n1 = shirt_normals(suit_); c1 = photo(suit_.dir + '/male_casualsuit01_diffuse.png'); a6 = mhclo.Asset('sys/clothes/male_casualsuit06'); n6 = photo(sorted(glob.glob(a6.dir + '/*normal*.png'))[0]); body = C.on(1, 2, 3); jean = C.on(70, 71); te = C.on(80, 81); strip = C.on(10, 11, 20, 21, 30, 31, 40, 41, 50, 51); den = body | strip; x, y, z = C.p[..., 0], C.p[..., 1], C.p[..., 2]; A = np.arctan2(x, z - 0.015); pol = lambda a, v: S.polar(a, v)[0]; line = lambda q, n=40: np.array([pol(a, v) for a, v in even(np.array(q, float), n)])
    def flat(q, n=50): z_ = 0.6 if q[0][2] > 0 else -0.6; H_ = [S.ray((a, v, z_), (0, 0, -np.sign(z_))) or S.ray((a, v + 0.006, z_), (0, 0, -np.sign(z_))) for a, v, _ in even(np.array(q, float), n)]; return np.array([h[0] for h in H_ if h is not None])
    # folds
    C.photo_normals(body, M.old, n1, 1.18, 1.1); old = C.old.copy(); os_ = L['oldseam']; tr = cKDTree(os_); yy, xx = np.where(C.on(1)); dd = np.clip(tr.query(C.p[yy, xx], distance_upper_bound=0.03)[0], 0, 0.03); q = sm(0.004, 0.022, dd); C.ax[yy, xx] *= q; C.ay[yy, xx] *= q; C.calm(body, 3.0, 0.10, 0.95); e = np.abs(x) - edge(y); band = np.exp(-(np.clip(e, 0, 1) / 0.030) ** 2) * (z > 0.03) * C.on(1); k = 1 - 0.85 * band; k *= np.where(C.on(1), sm(HEM - 0.002, HEM + 0.055, y), 1); C.ax *= np.where(body, k, 1); C.ay *= np.where(body, k, 1); C.photo_normals(jean, M.old, n1, 1.0); C.photo_normals(C.on(80), M.old, n6, 2.1, 0.8); q = sm(1.475, 1.44, y) * np.where(C.on(80), 1, 0) + 1 - np.where(C.on(80), 1, 0); C.ax *= q; C.ay *= q
    for sd, tg in ((1, 3), (-1, 2)):                            # the shirt's own cuff disappears, the sleeve gathers into the new one
        s, el, h = arm(V, sd); d = nz(h - el); t = np.linalg.norm(h - el) - 0.040 - (C.p - el) @ d; on = C.on(tg) & (((C.p - el) @ d) > 0); q = np.where(on, sm(0.000, 0.050, t), 1); C.ax *= q; C.ay *= q; X = nz(np.cross(np.array([0, 0, 1.0]), d)); Y = np.cross(d, X); w = C.p - el; an = np.arctan2(w @ X, w @ Y); C.h += np.where(on, 0.0011 * np.exp(-np.clip(t, 0, 1) / 0.028) * (np.sin(an * 9 + 0.8 * np.sin(an * 3)) + 0.5 * np.sin(an * 17 + 2)), 0).astype('f4')
    C.h += np.where(C.on(1), 0.0012 * np.exp(-np.clip(y - HEM, 0, 1) / 0.030) * (1 - band) * (np.sin(A * 21 + 1.6 * np.sin(A * 5)) + 0.6 * np.sin(A * 37 + 2 * np.sin(A * 3) + 1)), 0).astype('f4')
    # soft unevenness of the stiff strips
    C.h += np.where(strip, 0.00030 * C.noise((7, 1.0), (16, 1.2), seed=4), 0).astype('f4')
    # seams of the body
    m1 = C.on(1); sh = C.on(1, 2, 3)
    for sd in (1, -1):
        C.felled(line([(sd * 0.50, 1.3785), (sd * 1.36, 1.3800)]), mask=m1, seed=10 + sd); C.felled(line([(sd * 0.690, 1.335), (sd * 0.560, HEM + 0.001)]), wide=0.0085, mask=m1, seed=14 + sd, side=-sd); C.felled(line([(sd * 1.095, 1.335), (sd * 0.990, HEM + 0.001)]), wide=0.0085, mask=m1, seed=18 + sd, side=sd); C.felled(flat([(sd * 0.128, 1.3835, -1), (sd * 0.098, HEM + 0.001, -1)]), wide=0.0088, mask=m1, seed=22 + sd, side=sd)
        P = L['shell'][0].P; C.felled(even(P[L['arms'][(sd, 'side')]], 60), mask=m1, seed=26 + sd, rows=(-0.0030, 0.0030)); C.felled(even(P[L['arms'][(sd, 'top')]], 40), mask=m1, seed=30 + sd, wear=0.7)
        ah = P[L['arms'][sd]]; c = ah.mean(0); u, _, vt = np.linalg.svd(ah - c); q = (ah - c) @ vt.T; o = np.argsort(np.arctan2(q[:, 1], q[:, 0])); R = even(ah[o], 90, closed=True); R = np.column_stack([gaussian_filter(R[:, i], 1.5, mode='wrap') for i in range(3)]); C.felled(np.vstack([R, R[:2]]), mask=sh, seed=34 + sd, wear=0.65, rows=(-0.0034, 0.0030))
        s, el, h = arm(V, sd); bend = nz(nz(h - el) - nz(el - s)); back = -bend; pts = []; T = Surf(L['shell'][0])
        for t in np.linspace(0.16, 1.93, 46):
            c = s + (el - s) * t if t < 1 else el + (h - el) * (t - 1); d = nz(el - s) * (1 - sm(0.8, 1.2, t)) + nz(h - el) * sm(0.8, 1.2, t); d = nz(d); r = nz(back - d * (back @ d)); r2 = np.cross(d, r) * sd; v = nz(r * 0.86 + r2 * -0.50 + np.array([0, -0.18, 0])); hit = T.ray(c + v * 0.16, -v); pts += [hit[0]] if hit is not None else []
        pts = np.array(pts); pts = np.column_stack([gaussian_filter(pts[:, i], 1.6, mode='nearest') for i in range(3)]); C.felled(pts, wide=0.0088, mask=C.on(3 if sd > 0 else 2), seed=38 + sd)
        for q in ([(sd * 0.690, 1.338), (sd * 0.705, 1.264), (sd * 0.895, 1.243), (sd * 1.075, 1.264), (sd * 1.090, 1.338)],):
            d = polyd(np.stack([A * 0.19, y], -1), [(a * 0.19, v) for a, v in q]); C.h += np.where(m1, 0.0006 * sm(-0.0008, 0.0008, d), 0).astype('f4'); C.w += np.where(m1, 0.40 * np.exp(-((d - 0.0012) / 0.0012) ** 2) - 0.45 * np.exp(-((d + 0.0016) / 0.0012) ** 2) + 0.10 * (d > 0), 0).astype('f4'); C.stitch(line([(sd * 0.703, 1.338), (sd * 0.718, 1.268), (sd * 0.895, 1.249), (sd * 1.062, 1.268), (sd * 1.077, 1.338)], 60), mask=m1, seed=50 + sd, col=OCHRE)
    C.felled(flat([(-0.205, 1.3850, -1), (0, 1.3835, -1), (0.205, 1.3850, -1)], 80), mask=m1, seed=42)
    # placket, waistband, cuffs, collar, flaps
    for i, sd in enumerate((1, -1)):
        R = rows_of(L['placket'][i], 9, 15); mk = C.on(10 + i); st = lambda i_, t: even(mix(R, i_, t), 60); C.stitch(st(5, 0.0), 0.0, mk, OCHRE, seed=60 + i); C.stitch(st(6, 0.62), 0.0, mk, OCHRE, seed=62 + i); C.rubbed(st(3, 0.0), 0.75, 0.0032, mk, 64 + i); C.rubbed(st(7, 0.5), 0.45, 0.0022, mk, 66 + i)
        R = rows_of(L['cuff'][i], 9, 20); mk = C.on(20 + i); ro = lambda i_, t: (lambda q: np.vstack([q, q[:2]]))(even(mix(R, i_, t), 80, closed=True)); C.stitch(ro(2, 0.42), 0, mk, OCHRE, seed=70 + i); C.stitch(ro(4, 0.80), 0, mk, OCHRE, seed=72 + i); C.stitch(ro(4, 0.66), 0, mk, OCHRE, seed=73 + i); C.rubbed(ro(6, 0.0), 0.95, 0.0036, mk, 74 + i); C.rubbed(ro(1, 0.6), 0.45, 0.0022, mk, 76 + i); C.seam(R[2:7, 3], mk, 0.0007, 0.35, 78 + i)
        F = rows_of(L['flap'][2 * i], 5, 9); mk = C.on(50, 51); q = np.vstack([mix(F.transpose(1, 0, 2), 0, 0.42)[:-1], (F[3] * 0.40 + F[4] * 0.60)[1:-1], mix(F.transpose(1, 0, 2), 7, 0.58)[:-1][::-1]]); C.stitch(even(q, 60), 0, mk, OCHRE, seed=80 + i); rim = np.vstack([F[:, 0], F[-1, 1:], F[-2::-1, -1]]); C.rubbed(even(rim, 60), 0.85, 0.0030, mk, 82 + i)
    R = rows_of(L['waist'][0], 9, 44); mk = C.on(30, 31); st = lambda i_, t: even(mix(R, i_, t), 260); C.stitch(st(2, 0.42), 0, mk, OCHRE, seed=90); C.stitch(st(4, 0.74), 0, mk, OCHRE, seed=91); C.rubbed(st(6, 0.0), 1.0, 0.0038, mk, 92); C.rubbed(st(1, 0.6), 0.45, 0.0022, mk, 93)
    R = rows_of(L['collar'][0], 11, 33); mk = C.on(40, 41); st = lambda i_, t: even(mix(R, i_, t), 200); C.stitch(st(6, 0.68), 0, mk, OCHRE, seed=94); C.rubbed(st(8, 0.0), 1.0, 0.0036, mk, 95); C.rubbed(st(3, 0.4), 0.35, 0.0060, mk, 96, 0.0); K = R.transpose(1, 0, 2); C.stitch(even(mix(K, 0, 0.46)[3:8], 30), 0, mk, OCHRE, seed=97); C.stitch(even(mix(K, 31, 0.54)[3:8], 30), 0, mk, OCHRE, seed=98); C.rubbed(even(K[0][3:9], 30), 0.8, 0.003, mk, 99); C.rubbed(even(K[32][3:9], 30), 0.8, 0.003, mk, 100)
    B = Surf(L['placket'][1]); mk = C.on(11)
    for v in np.linspace(1.452, 1.035, 6):                      # buttonholes on the other front
        q = np.array([B.ray((-(edge(v) + g), v, 0.4), (0, 0, -1))[0] for g in (0.0085, 0.012, 0.017, 0.022, 0.0265)]); c = Curve(even(q, 12), 0.0003)
        for o in (-0.0011, 0.0011): C.stitch(None, o, mk, OCHRE, L=0.0011, wide=0.0013, k=0.9, curve=c, seed=int(v * 100))
        yy, xx, a_, u, _ = c.at(C, 0.003, mk); C.w[yy, xx] -= 1.6 * np.exp(-(a_ / 0.0005) ** 2); C.h[yy, xx] -= (0.0004 * np.exp(-(a_ / 0.0006) ** 2)).astype('f4')
    T8 = Surf(L['tee'][0]); m8 = C.on(80); g8 = np.random.default_rng(80)
    def drape(q, wide, high, seed, skew=0.35):
        H_ = [T8.ray((a, v, 0.6), (0, 0, -1)) for a, v, _ in even(np.column_stack([np.array(q, float), np.zeros(len(q))]), 40)]; H_ = np.array([h[0] for h in H_ if h is not None]); H_ = np.column_stack([gaussian_filter(H_[:, i], 2.0, mode='nearest') for i in range(3)]); C.fold(H_, wide * 0.92, high * 1.9, m8, skew, seed)
    for i, (q, wd, hi) in enumerate([([(0.062, 1.485), (0.040, 1.43), (0.030, 1.37)], .0075, .0011), ([(-0.066, 1.480), (-0.046, 1.42), (-0.030, 1.35)], .0080, .0012), ([(0.085, 1.375), (0.045, 1.315), (0.005, 1.290), (-0.040, 1.300)], .0095, .0014), ([(-0.088, 1.355), (-0.050, 1.285), (-0.012, 1.250), (0.030, 1.252)], .0100, .0016), ([(0.086, 1.330), (0.060, 1.240), (0.043, 1.140), (0.036, 1.045)], .0100, .0019), ([(-0.084, 1.300), (-0.062, 1.215), (-0.048, 1.120), (-0.050, 1.030)], .0095, .0018), ([(0.012, 1.215), (0.004, 1.130), (0.010, 1.040)], .0085, .0013), ([(-0.018, 1.180), (-0.024, 1.090), (-0.012, 1.000)], .0080, .0013), ([(0.080, 1.205), (0.030, 1.165), (-0.015, 1.160)], .0080, .0012), ([(-0.085, 1.090), (-0.040, 1.066), (0.010, 1.075), (0.050, 1.062)], .0070, .0017), ([(0.085, 1.060), (0.045, 1.030), (0.000, 1.036), (-0.045, 1.022)], .0068, .0018), ([(-0.080, 1.018), (-0.035, 0.996), (0.015, 1.004), (0.060, 0.990)], .0062, .0018), ([(0.082, 0.985), (0.040, 0.966), (-0.010, 0.972), (-0.055, 0.960)], .0060, .0016), ([(-0.080, 0.955), (-0.030, 0.944), (0.020, 0.950)], .0050, .0012)]): drape(q, wd, hi, 800 + i, 0.30 * (-1) ** i)
    # wear: ridges of the folds, elbows, shoulders, pockets
    fh = C.folds(den | jean, 16, 1.0); fh2 = C.folds(den | jean, 5, 0.7); rid = fh / (fh[den].std() + 1e-9); rid2 = fh2 / (fh2[den].std() + 1e-9); C.w += np.where(den, 0.135 * np.clip(rid, -2.2, 2.0) + 0.12 * np.clip(rid2, -2.5, 3), 0).astype('f4')
    for sd in (1, -1): s, el, h = arm(V, sd); C.blob(el + np.array([sd * 0.01, 0.01, -0.05]), 0.085, 0.55, body); C.blob(el + (h - el) * 0.45 + np.array([0, 0.035, 0.0]), 0.09, 0.28, body); C.blob((sd * 0.17, 1.52, 0.0), 0.10, 0.22, body); C.blob((sd * 0.12, 1.21, 0.14), 0.09, 0.18, body)
    C.blob((0, 1.45, -0.12), 0.17, 0.20, body); C.w += np.where(den, 0.16 * C.noise((40, 1), (90, 1.3), seed=8) + 0.05 * C.noise((8, 1), seed=9), 0).astype('f4')
    traced_seams(C, M, L, jean)
    if solids: say = C.occlude(solids); print('ao', round(float(say), 3))
    # indigo: weave from a photograph, wear bleaches it
    turn = C.on(20, 21, 30, 31, 40, 41, 50, 51); T1 = tile('denim_fabric_04', 272, DJ); T2 = tile('denim_fabric', 230, DJ, (100, 0, 1330, 2048)); ph = np.where(turn, lay(T1, C.uv, True), lay(T1, C.uv)) ** 1.35; ph2 = gaussian_filter(lay(T2, C.uv + 300), 1.2) ** 0.55; cav = C.cavity((2.2, 1.0), (6, 0.5)); dark = np.clip(1 - 260 * np.clip(cav, 0, None), 0.45, 1) * np.clip(1 + 70 * np.clip(-cav, 0, None), 1, 1.12); rn_ = np.random.default_rng(31).standard_normal((SIZE, SIZE)).astype('f4'); s1, s2 = (gaussian_filter(rn_, k) for k in ((11, 0.6), (0.6, 11))); yarn = np.where(turn, s2 / s2.std(), s1 / s1.std()); worn = np.clip(C.w, 0, 1.3); Lm = 0.070 * ph ** (1 + 0.55 * worn) * ph2 * np.exp(0.80 * C.w + (0.035 + 0.13 * worn) * yarn) * dark; Lm = np.clip(Lm, 0.006, 0.40); dn = denim(Lm); jq = G.jeans_colour(bil(c1, old[..., 0] * 2048, old[..., 1] * 2048) if False else bil(c1, *(lambda o: (o[..., 0] * 2048, o[..., 1] * 2048))(texel(M, SIZE, M.old)[0])), y, jean, ph=lay(tile('denim_fabric_04', 272, JP), C.uv), yarn=yarn, w=C.w, cav=cav); C.col = np.where(den[..., None], dn, C.col); C.col = np.where(jean[..., None], jq[0], C.col); C.ro = np.where(jean, jq[1], C.ro); C.metal = np.where(jean, jq[2], C.metal)
    t_ = L['tee'][0].P.reshape(-1, TN, 3); sew = lambda R, sd=1: np.vstack([R, R[:2]]); fr_ = lambda R: R[int(TN * 0.33):int(TN * 0.67) + 1]; C.stitch(even(fr_(mix(t_, 15, 0.40)), 200), 0, m8, '#d9d5cc', L=0.0032, wide=0.0010, seed=101); C.stitch(even(fr_(mix(t_, 15, 0.53)), 200), 0, m8, '#d9d5cc', L=0.0032, wide=0.0010, seed=102); C.seam(even(fr_(mix(t_, 15, 0.36)), 200), m8, 0.00025, 0.0, 105); C.seam(even(sew(t_[0]), 160), C.on(80, 81), 0.0008, 0.0, 103); C.h += np.where(C.on(80), 0.0009 * C.noise((9, 1.0), (18, 1.1), seed=104) * sm(1.12, 0.98, y) * 0.55, 0).astype('f4')
    tj = lay(tile('cotton_jersey', 264, L['dt']), C.uv); fy = C.folds(te, 12, 0.8) / 0.0012; C.col = np.where(te[..., None], (0.60 * tj ** 0.8 * np.exp(0.075 * np.clip(fy, -3, 2)) * (1 + 0.02 * C.noise((30, 1), seed=12)))[..., None] * np.array([1.0, 0.975, 0.925]), C.col); C.ro = np.where(te, 0.93, C.ro)
    C.thc = np.where(te[..., None], C.thc * 0.80, C.thc); th = (C.th * (den | jean | te))[..., None]; C.col = C.col * (1 - th) + C.thc * (0.86 + 0.28 * ph)[..., None] * th; C.ro = np.where(den, 0.86 - 0.07 * np.clip(C.w, -1, 1.5) * 0.6 - 0.14 * C.th, C.ro)
    bt = C.on(60); ctr = np.zeros((SIZE, SIZE, 2), 'f4'); isl = M.isle(); cu = np.zeros((len(M.U), 2))
    for g in np.unique(isl[M.T[M.tag == 60][:, 0]]): t = isl == g; cu[t] = (M.U[t].min(0) + M.U[t].max(0)) / 2
    cc, _ = texel(M, SIZE, cu[M.T]); rr = np.linalg.norm(C.uv - cc[..., :2], axis=-1) * DJ / 0.0086; C.h += np.where(bt, 0.00045 * np.exp(-((rr - 0.80) / 0.10) ** 2) - 0.00035 * np.exp(-((rr - 0.60) / 0.07) ** 2) + 0.0003 * np.exp(-(rr / 0.22) ** 2), 0).astype('f4'); C.col = np.where(bt[..., None], hexl('#a39a86') * (0.72 + 0.42 * np.clip(rr, 0, 1) ** 2 + 0.05 * C.noise((1.5, 1), seed=15) - 0.40 * np.exp(-((rr - 0.60) / 0.09) ** 2))[..., None], C.col); C.metal = np.where(bt, 0.9, C.metal); C.ro = np.where(bt, 0.40 + 0.05 * C.noise((2, 1), seed=16), C.ro); wl = next(p for p in L['bootparts'] if p.tag[0] == BO.WALL); rw_ = wl.P.reshape(wl.rows.shape); wl_ = mix(rw_, 0, 0.72); BO.paint(C, L['foot'], welt_=even(np.vstack([wl_, wl_[:2]]), 400)); return C
# seams of the photographed jeans, followed by hand on the picture (pixels): places, distance of the second row in metres (0 = one row)
SEAMS = {70: [([(1213, 110), (1198, 165), (1170, 240), (1138, 310), (1120, 345)], 0), ([(1093, 100), (1095, 115), (1108, 135), (1125, 152), (1150, 166), (1190, 175)], .0062), ([(1122, 174), (1115, 215), (1102, 283), (1113, 298), (1136, 310)], .0060), ([(1200, 158), (1245, 162), (1310, 172), (1360, 182), (1416, 190)], .0062), ([(1243, 192), (1300, 204), (1371, 221)], .0060), ([(1371, 221), (1355, 318), (1345, 341), (1247, 344), (1213, 300), (1230, 240), (1243, 192)], -.0058), ([(1412, 200), (1411, 250), (1412, 330), (1418, 420), (1428, 462)], .0060), ([(1044, 104), (1022, 132), (995, 156), (965, 161)], .0060), ([(921, 222), (918, 300), (909, 380), (897, 450), (876, 520), (849, 590), (824, 650), (799, 705), (774, 765), (763, 796)], 0)],
         71: [([(1240, 1175), (1222, 1230), (1200, 1280), (1180, 1330), (1165, 1365)], 0), ([(1225, 1236), (1250, 1250), (1280, 1262), (1310, 1267), (1330, 1260), (1342, 1245), (1346, 1230)], -.0062), ([(1246, 1190), (1312, 1232), (1299, 1256)], 0), ([(1222, 1230), (1205, 1200), (1165, 1175), (1098, 1121), (1050, 1101)], .0062), ([(1051, 1143), (1090, 1165), (1169, 1206)], .0060), ([(1169, 1206), (1150, 1240), (1121, 1301), (1116, 1312), (1063, 1314), (1001, 1252), (1030, 1190), (1051, 1143)], .0058), ([(1038, 1112), (1018, 1138), (993, 1170), (962, 1208), (934, 1233), (900, 1258)], .0060), ([(1376, 1458), (1341, 1506), (1296, 1571), (1256, 1631), (1216, 1700), (1181, 1765), (1157, 1818)], 0)]}
def traced(M, tag, pts, n=60):
    """places on the garment that belong to pixels of the photograph"""
    f = np.flatnonzero(M.tag == tag); f = f[M.src[f] == 1]; A = M.old[f] * 2048; Q = even(np.array(pts, float), n); a, b, c = A[:, 0], A[:, 1], A[:, 2]; v0, v1 = b - a, c - a; den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; den = np.where(np.abs(den) < 1e-9, 1e-9, den); o = []
    for q in Q: v2 = q - a; s = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den; t = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den; B = np.column_stack([1 - s - t, s, t]); i = int(np.argmax(B.min(1))); b_ = np.clip(B[i], 0, 1); o.append((b_ / b_.sum()) @ M.P[M.F[f[i]]])
    return np.array(o)
def traced_seams(C, M, L, jean):
    """ochre thread along the seams of the jeans, folded hems with their roping"""
    for tag, S_ in SEAMS.items():
        m = C.on(tag)
        for i, (p, gap) in enumerate(S_):
            c = Curve(traced(M, tag, p, 14 * len(p))); C.stitch(None, 0, m, OCHRE, L=0.0034, wide=0.0011, curve=c, seed=300 + i)
            if gap: C.stitch(None, gap, m, OCHRE, L=0.0034, wide=0.0011, curve=c, seed=340 + i)
    j = L['jeans'][0]; Sj = Surf(j); L['hemline'] = []
    for l in loops(j.F):
        P = j.P[l]
        if P[:, 1].mean() > 0.4 or len(l) < 8: continue
        tag = 70 if P[:, 0].mean() > 0 else 71; m = C.on(tag); P = np.vstack([P, P[:2]]); L['hemline'].append((tag, P)); C.rubbed(even(P, 200), 0.75, 0.0030, m, 380 + tag); U_ = [P + np.array([0, h, 0]) for h in (0.006, 0.0125)]; R = np.array([Sj.near(p)[0] for p in U_[1]]); R = even(np.column_stack([gaussian_filter(R[:, i], 0.8, mode='nearest') for i in range(3)]), 200); C.stitch(R, 0, m, OCHRE, L=0.0036, wide=0.0011, seed=360 + tag); c = Curve(R); y, x, a, u, _ = c.at(C, 0.007, m); n1 = C.along(u, 0.0055, 390 + tag, 0.8); C.h[y, x] += (0.00030 * n1 * np.exp(-(a / 0.0045) ** 2)).astype('f4'); C.w[y, x] += (0.22 * n1 * np.exp(-(a / 0.0045) ** 2)).astype('f4')
def finish(C, k=1.0):
    """-> A (sRGB colour, metal), B (normal along u and v, light, roughness)"""
    nx, ny = C.normal(k); cav = np.clip(np.nan_to_num(C.cavity((1.6, 1.0), (4, 0.6))), 0, None); ao = np.clip(C.ao, 0, 1) * np.clip(1 - 180 * cav, 0.55, 1); A = np.dstack([srgb(np.clip(C.col, 0, 1)), np.clip(C.metal, 0, 1)]); B = np.dstack([0.5 + 0.5 * nx, 0.5 + 0.5 * ny, np.clip(ao, 0, 1), np.clip(C.ro, 0.05, 1)]); return A.astype('f4'), B.astype('f4')
