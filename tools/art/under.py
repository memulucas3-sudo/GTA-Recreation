"""Where every top hides the skin of neck and chest: the composer leaves the skin out there. -> build/people/under.json: 24 directions round the neck (atan2(x, z), from the back), each with 24 heights of 15 mm from 0.18 m below the neck joint upwards as bits"""
import glob, json
from sewing import *
import herohead as HH
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from skins import OUT_, read_
def main():
    U = {}; pts = {}
    for x in (0, 1):
        V = body(x); B = HH.Body(V, WT); f = BG['body']; c = HH.parts(V)[3]; F = np.array([q for i in c for q in ((f[i][0][0], f[i][0][1], f[i][0][2]), (f[i][0][0], f[i][0][2], f[i][0][3]))]); t = np.unique(F); X = V[F]; r = np.random.default_rng(2); a = r.random((len(F), 40, 2)); a = np.where(a.sum(-1, keepdims=True) > 1, 1 - a, a); P = X[:, None, 0] + a[..., :1] * (X[:, 1] - X[:, 0])[:, None] + a[..., 1:] * (X[:, 2] - X[:, 0])[:, None]; N = np.repeat(nz(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]))[:, None], 40, 1); P, N = P.reshape(-1, 3), N.reshape(-1, 3); o = V[:, :][t].mean(0); N *= np.sign(((P - [0, 0, V[t][:, 2].mean()]) * N * [1, 0, 1]).sum(-1, keepdims=True) + 1e-9); pts[x] = (P, N, joints(x)['neck'])
    g = np.random.default_rng(4).standard_normal((160, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True)
    for p in sorted(glob.glob(OUT_ + '*.bin')):
        n = os.path.basename(p)[:-4]
        if n == 'anims': continue
        m, L = read_(n)
        if not L or 'body' not in L[0]: continue          # the lead's own clothes hang on their own sheet
        if m.get('kind') == 'bottom':          # where trousers and skirts end at the top and how wide they are there: a shirt tucked in goes inside
            T_ = L[0]['body']['P'][L[0]['body']['I']]; w = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1/3, 1/3, 1/3), (.75, .25, 0), (.25, .75, 0), (0, .75, .25), (0, .25, .75), (.75, 0, .25), (.25, 0, .75)]); q = np.einsum('bi,fij->fbj', w, T_).reshape(-1, 3); b = np.clip(((np.arctan2(q[:, 0], q[:, 2] - 0.012) + np.pi) / (2 * np.pi) * 24).astype(int), 0, 23); r = np.hypot(q[:, 0], q[:, 2] - 0.012); hi, wi = np.zeros(24), np.zeros(24)
            for k in range(24):
                g_ = b == k; hi[k] = q[g_, 1].max(); y = hi[k] - q[g_, 1]; R_ = [r[g_][(y >= u) & (y < u + 0.010)] for u in (0.002, 0.012, 0.022, 0.032)]; wi[k] = min([x.max() for x in R_ if len(x)] or [0.0])
            U[n + '#rim'] = [round(float(v), 4) for v in hi] + [round(float(max(v - 0.005, 0)), 4) for v in wi]; continue
        if m.get('kind') != 'top' or m.get('crew'): continue
        if 'cover' in m:          # how wide the cloth is just above its hem, for 24 directions: trousers that reach up under it stay inside
            R_ = np.full((24, 5), np.nan)
            for l in L[:2]:
                T_ = l['body']['P'][l['body']['I']]; w = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1/3, 1/3, 1/3)]); q = np.einsum('bi,fij->fbj', w, T_).reshape(-1, 3); y = (q[:, 1] - m['cover'] + 0.002) / 0.009; q, y = q[(y >= 0) & (y < 5)], y[(y >= 0) & (y < 5)].astype(int); b = np.clip(((np.arctan2(q[:, 0], q[:, 2] - 0.012) + np.pi) / (2 * np.pi) * 24).astype(int), 0, 23); r = np.hypot(q[:, 0], q[:, 2] - 0.012); X_ = np.zeros((24, 5)); np.maximum.at(X_, (b, y), r); X_[X_ < 0.02] = np.nan; R_ = np.fmin(R_, X_)
            with np.errstate(all='ignore'): v = np.nanmin(R_, 1)
            v = np.where(np.isfinite(v), v, 0.0); U[n + '#waist'] = [round(float(max(x - 0.006, 0)), 4) for x in v]
        P, N, nk = pts[int(m['sex'] > 0.5)]; d = L[0]['body']; sc = rs.EmbreeScene(); TriangleMesh(sc, d['P'][d['I']].astype('f4')); TriangleMesh(sc, body(int(m['sex'] > 0.5))[H.tris(BG['body'])[0]].astype('f4')); D = nz(g[None] + N[:, None] * 1.01); O = np.repeat(P[:, None] + N[:, None] * 0.001, len(g), 1); h = np.asarray(sc.run(O.reshape(-1, 3).astype('f4'), D.reshape(-1, 3).astype('f4'))).reshape(len(P), -1); free = (h < 0).mean(1); see = free > 0.03; a = np.clip(((np.arctan2(P[:, 0], P[:, 2] - nk[2]) + np.pi) / (2 * np.pi) * 24).astype(int), 0, 23); y = np.clip(((P[:, 1] - nk[1] + 0.18) / 0.015).astype(int), 0, 23); bad = np.zeros((24, 24), bool); bad[a[see], y[see]] = True; wide = bad.copy()
        for q in (-1, 1): wide |= np.roll(bad, q, 0)
        w2 = wide.copy(); w2[:, 1:] |= wide[:, :-1]; w2[:, :-1] |= wide[:, 1:]; has = np.zeros((24, 24), bool); has[a, y] = True; hide = has & ~w2
        for k in range(24):          # further down than the skin of this body reaches: hidden as well when the lowest bit of it is hidden
            b = np.flatnonzero(has[k])
            if len(b) and hide[k, b[0]]: hide[k, :b[0]] = True
        U[n] = [int(sum(1 << b for b in range(24) if hide[k, b])) for k in range(24)]; print(f'{n} {1 - w2[a, y].mean():.2f}', end=' | ')
    json.dump(U, open(OUT_ + 'under.json', 'w'))
if __name__ == '__main__': main()
