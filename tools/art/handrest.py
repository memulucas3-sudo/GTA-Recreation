"""The resting hand: MakeHuman's hands are spread like a puppet's. Fingers are brought together and the thumb is laid beside the palm, in the
shape itself, so that every pose (hanging, gripping, a fist) starts from a hand as people really carry it."""
import numpy as np, json, functools
D = '/opt/src/mpfb2/src/mpfb/data/'
@functools.lru_cache(None)
def fw(n):
    J = json.load(open(D + 'rigs/standard/weights.default.json')); J = J.get('weights', J); W = {}
    for s, S in (('l', 'L'), ('r', 'R')):
        for f in range(1, 6):
            for k in range(1, 4):
                w = np.zeros(n)
                for i, x in J.get(f'finger{f}-{k}.{S}', ()): w[int(i)] += x
                W[s, f, k] = w
    return W
def rot(a, deg):
    a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def relax(V, groups, spread=0.22, thumb=(27.0, -15.0, 7.0, 13.0)):
    """V: vertices of the whole base mesh with its joint cubes; groups: name of a joint cube -> vertex numbers. spread: how much of the fan between the fingers stays; thumb: towards the index finger, towards the palm, bend of its two joints (degrees)"""
    V = V.copy(); W = fw(len(V))
    for s in 'lr':
        j = lambda f, k: V[groups[f'joint-{s}-finger-{f}-{k}']].mean(0); wr = V[groups[f'joint-{s}-hand']].mean(0); K = {f: j(f, 1) for f in range(1, 6)}; T = {f: j(f, 4) for f in range(1, 6)}
        n = np.cross(K[2] - wr, K[5] - wr); n /= np.linalg.norm(n); mid = T[3] - K[3]; bend = np.array([np.cross(j(f, 3) - j(f, 2), j(f, 4) - j(f, 3)) for f in (2, 3, 4)]).sum(0); palm = np.cross(bend, mid); n = n if n @ palm > 0 else -n          # out of the palm: fingers bend that way
        fl = lambda v: (lambda q: q / np.linalg.norm(q))(v - n * (v @ n)); m = fl(mid); new = V.copy(); M = {}
        for f in (2, 4, 5):
            d = fl(T[f] - K[f]); a = np.degrees(np.arctan2(np.cross(m, d) @ n, m @ d)); keep = spread * a; M[f] = rot(n, keep - a)
        for f, R in M.items():
            w = sum(W[s, f, k] for k in (1, 2, 3)); new += w[:, None] * ((V - K[f]) @ R.T + K[f] - V)
            for k in (2, 3, 4): g = groups[f'joint-{s}-finger-{f}-{k}']; new[g] = (V[g] - K[f]) @ R.T + K[f]
        # thumb: about the root joint towards the index finger and round into the palm, then its two joints bend a little
        c1, c2, c3 = K[1], j(1, 2), j(1, 3); d = fl(T[1] - K[1]); a = np.sign(np.cross(d, m) @ n); R1 = rot(m, 0) if thumb[1] == 0 else rot(m, thumb[1] * np.sign((np.cross(m, T[1] - K[1])) @ n)); R0 = R1 @ rot(n, a * thumb[0]); ax = R0 @ np.cross(T[1] - K[1], n); ax = ax if np.cross(ax, R0 @ (T[1] - K[1])) @ (R0 @ (m + 0.6 * n)) > 0 else -ax; R2 = rot(ax, thumb[2]); R3 = rot(ax, thumb[3])
        p1 = lambda x: (x - c1) @ R0.T + c1; q2 = p1(c2); p2 = lambda x: (p1(x) - q2) @ R2.T + q2; q3 = p2(c3); p3 = lambda x: (p2(x) - q3) @ R3.T + q3
        for k, p in ((1, p1), (2, p2), (3, p3)): new += W[s, 1, k][:, None] * (p(V) - V)
        for k, p in ((2, p1), (3, p2), (4, p3)): g = groups[f'joint-{s}-finger-1-{k}']; new[g] = p(V[g])
        V = new
    return V
if __name__ == '__main__':
    import human as H, sys
    V = H.body(1.0, 0.45, 0.6, 0.5); G = {g: H.idx(g) for g in H.BG}; U = relax(V, G)
    for s in 'l':
        for nm, X in (('before', V), ('after', U)):
            j = lambda f, k: X[G[f'joint-{s}-finger-{f}-{k}']].mean(0); wr = X[G[f'joint-{s}-hand']].mean(0); m = j(3, 4) - j(3, 1); m /= np.linalg.norm(m)
            print(nm, [round(float(np.degrees(np.arccos(np.clip(((j(f, 4) - j(f, 1)) / np.linalg.norm(j(f, 4) - j(f, 1))) @ m, -1, 1)))), 1) for f in range(1, 6)], 'gap thumb tip - index knuckle', round(float(np.linalg.norm(j(1, 4) - j(2, 1))) * 100, 1), 'cm')
