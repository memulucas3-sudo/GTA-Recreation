"""Can somebody walk from the door to the counter in every room? Flood fill over a 5 cm grid with everything solid grown by the radius of a person."""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fronts as F
from scipy import ndimage as ndi
R = 0.30; bad = 0
for f in sorted(glob.glob(F.RD + '/*.bin')):
    n = os.path.basename(f)[:-4]
    if n.startswith('front_'): continue
    M = F.meta(n); out = []
    for k in (0.84, 1.0, 1.2):
        w = 5.0 * k; g = 0.05; xs = np.arange(0, w, g) + g / 2; ys = np.arange(-1.0, 8.0, g) + g / 2; X, Y = np.meshgrid(xs, ys); x0, x1, _, dp = F.WAY[M['style']]
        free = (X > 0.12 * k + R) & (X < 4.88 * k - R) & (Y > 0.30 + R) & (Y < 7.80 - R); way = (X > x0 * k + min(R, (x1 - x0) * k / 2 - 0.03)) & (X < x1 * k - min(R, (x1 - x0) * k / 2 - 0.03)) & (Y < max(dp, 0.30) + R + 0.05); free |= way
        for q in M['solid']:
            if q[2] > 1.75 or q[5] - q[2] < 0.05: continue
            dx = np.maximum(np.maximum(q[0] * k - X, X - q[3] * k), 0); dy = np.maximum(np.maximum(q[1] - Y, Y - q[4]), 0); free &= np.hypot(dx, dy) > R
        lab, _ = ndi.label(free); l0 = lab[np.argmin(abs(ys + 0.5)), np.argmin(abs(xs - (x0 + x1) / 2 * k))]
        def dist(p): m = lab == l0; return float(np.hypot(X[m] - p[0] * k, Y[m] - p[1]).min()) if l0 else 99.0
        d = {}
        if M['desk']: d['desk'] = dist(M['desk'])
        for i, p in enumerate(M['look']): d['look%d' % i] = dist(p)
        if M['keeper']:
            q = M['keeper']; m_ = [np.hypot(max(b[0] * k - q[0] * k, q[0] * k - b[3] * k, 0), max(b[1] - q[1], q[1] - b[4], 0)) for b in M['solid'] if b[2] < 1.7 and b[5] - b[2] > 0.05]; d['keeper'] = 0.0 if min(m_, default=9) > 0.16 else 1.0
        area = float((lab == l0).sum() * g * g) if l0 else 0; b = {a: round(v, 2) for a, v in d.items() if v > (0.30 if a != 'desk' else 0.40)}
        if b or area < 4: out.append((k, 'free %.1f m2' % area, b))
    if out: bad += 1; print(n, out)
print('rooms with a problem:', bad)
