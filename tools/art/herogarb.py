"""Clothes of the heroes: photographed trousers, a denim jacket shaped from a fitted shirt, T-shirt, boots. One sheet of 2048 x 2048 for everything he wears."""
from herolib import *
S = 2048
class Sheet:
    """A.rgb colour (linear while working), metal; B normal x, y, open sky, roughness"""
    def __init__(s): s.col = np.zeros((S, S, 3), 'f4') + 0.2; s.metal = np.zeros((S, S), 'f4'); s.nx = np.zeros((S, S), 'f4'); s.ny = np.zeros((S, S), 'f4'); s.ao = np.ones((S, S), 'f4'); s.ro = np.full((S, S), 0.85, 'f4'); s.used = np.zeros((S, S), bool)
    def put(s, r, col, nx, ny, ao, ro, cov, metal=None):
        x, y, w, h = r; q = (slice(y, y + h), slice(x, x + w)); m = cov; s.used[q] |= m
        for a, b in ((s.col, col), (s.nx, nx), (s.ny, ny), (s.ao, ao), (s.ro, ro), (s.metal, metal)):
            if b is not None: a[q] = np.where(m if a.ndim == 2 else m[..., None], b, a[q])
    def images(s):
        A = np.dstack([srgb(np.clip(s.col, 0, 1)), s.metal]); B = np.dstack([0.5 + 0.5 * np.clip(s.nx, -1, 1), 0.5 + 0.5 * np.clip(s.ny, -1, 1), s.ao, s.ro]); return np.clip(A, 0, 1), np.clip(B, 0, 1)
SUIT = None
def suit():
    global SUIT
    if SUIT is None: SUIT = mhclo.Asset('sys/clothes/male_casualsuit01')
    return SUIT
def grain(shape, seed, *ss):
    r = np.random.default_rng(seed); o = 0
    for s, k in ss: q = gaussian_filter(r.standard_normal(shape).astype('f4'), s); o = o + k * q / q.std()
    return o
def jeans_colour(c, y, mask, base=0.036, ph=1.0, yarn=0.0, w=0.0, cav=0.0):
    """photographed grey trousers -> dark indigo that bleaches where they wear; -> colour, roughness, metal"""
    c = lin(c); L = lum(c); warm = c[..., 0] / np.maximum(c[..., 2], 1e-4); top = sm(1.030, 1.040, y); belt = sm(0.35, 0.65, gaussian_filter(((warm > 0.93) & (L < 0.050)).astype('f4') * top, 2.0)); brass = sm(1.25, 1.7, warm) * sm(0.05, 0.12, L) * (y > 0.8); k = L / np.median(L[mask]); from canvas import denim; kk = np.where(k > 1, k ** 1.02, k ** 1.30); worn = np.clip(k - 1.0, 0, 1.2); b = np.clip(base * kk * ph ** (1.15 + 0.4 * worn) * np.exp((0.045 + 0.12 * worn) * yarn + 0.8 * w) * np.clip(1 - 200 * np.clip(cav, 0, None), 0.5, 1), 0.0040, 0.42); col = denim(b); col = col * (1 - belt[..., None]) + c * np.array([1.15, 0.95, 0.80]) * belt[..., None]; col = col * (1 - brass[..., None]) + c * brass[..., None]; return col.astype('f4'), (0.87 - 0.06 * np.clip(k - 1, 0, 1) - 0.36 * belt - 0.5 * brass).astype('f4'), brass.astype('f4')
