"""Reads the CC0 animations of the Mesh2Motion library (GLB, meshopt-compressed) and moves them onto our skeleton, fingers included."""
import json, struct, os, numpy as np, mocap
from mocap import *
DIR = '/opt/src/m2m/app/static/assets/human/animations/'
def _unblock(b, p, n, stride):
    """one attribute block of n elements -> (n, stride) byte deltas, new position"""
    g = (n + 15) // 16; out = np.zeros((g * 16, stride), np.uint8)
    for k in range(stride):
        h = b[p:p + (g + 3) // 4]; p += (g + 3) // 4
        for i in range(g):
            m = (h[i >> 2] >> ((i & 3) * 2)) & 3
            if m == 0: continue
            if m == 3: out[i * 16:i * 16 + 16, k] = np.frombuffer(b, np.uint8, 16, p); p += 16; continue
            w = 2 if m == 1 else 4; q = p; p += 2 * w; top = (1 << w) - 1; per = 8 // w
            for e in range(16):
                v = (b[q + e // per] >> (8 - w * (e % per + 1))) & top
                if v == top: v = b[p]; p += 1
                out[i * 16 + e, k] = v
    return out[:n], p
def _decode(b, count, stride):
    assert b[0] >> 4 == 0xa and (b[0] & 15) == 0, hex(b[0]); most = min((8192 // stride) & ~15, 256); last = np.frombuffer(b, np.uint8, stride, len(b) - stride).copy(); p = 1; R = []; i = 0
    while i < count:
        n = min(most, count - i); d, p = _unblock(b, p, n, stride); d = np.where(d & 1, ~(d >> 1), d >> 1).astype(np.uint8); v = (np.cumsum(d.astype(np.uint32), 0) + last).astype(np.uint8); last = v[-1].copy(); R.append(v); i += n
    return np.concatenate(R).tobytes()
def _filter(raw, f, count, stride):
    if f == 'QUATERNION':
        d = np.frombuffer(raw, '<i2').reshape(count, 4).astype(float); m = d[:, 3].astype(int) & 3; one = (d[:, 3].astype(int) | 3).astype(float); v = d[:, :3] / one[:, None] / np.sqrt(2.0); w = np.sqrt(np.maximum(0, 1 - (v * v).sum(1))); o = np.zeros((count, 4)); r = np.arange(count); o[r, (m + 1) % 4] = v[:, 0]; o[r, (m + 2) % 4] = v[:, 1]; o[r, (m + 3) % 4] = v[:, 2]; o[r, m] = w; return np.round(o * 32767).astype('<i2').tobytes()
    if f == 'EXPONENTIAL': d = np.frombuffer(raw, '<u4'); e = (d >> 24).astype(np.uint8).astype(np.int8).astype(float); m = (d & 0xffffff).astype(np.int64); m = np.where(m >= 1 << 23, m - (1 << 24), m); return (m * 2.0 ** e).astype('<f4').tobytes()
    return raw
class Glb:
    def __init__(g, path):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g.j = json.loads(b[20:20 + n]); g.b = b[20 + n + 8:]; g.v = {}; g.names = [x.get('name', '') for x in g.j['nodes']]; g.par = [-1] * len(g.names)
        for i, x in enumerate(g.j['nodes']):
            for c in x.get('children', []): g.par[c] = i
    def view(g, i):
        if i not in g.v:
            v = g.j['bufferViews'][i]; e = v.get('extensions', {}).get('EXT_meshopt_compression')
            g.v[i] = g.b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] if e is None else _filter(_decode(g.b[e.get('byteOffset', 0):e.get('byteOffset', 0) + e['byteLength']], e['count'], e['byteStride']), e.get('filter', 'NONE'), e['count'], e['byteStride'])
        return g.v[i]
    def acc(g, i):
        a = g.j['accessors'][i]; ty = {5126: '<f4', 5122: '<i2', 5123: '<u2', 5120: 'i1', 5121: 'u1', 5125: '<u4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; v = g.j['bufferViews'][a['bufferView']]; st = v.get('byteStride', 0) or (v.get('extensions', {}).get('EXT_meshopt_compression', {}).get('byteStride', 0) if len(g.view(a['bufferView'])) else 0); sz = np.dtype(ty).itemsize * k; raw = np.frombuffer(g.view(a['bufferView']), np.uint8); o = a.get('byteOffset', 0)
        if a['type'] == 'SCALAR' and st < sz: st = sz
        st = max(st, sz); ix = o + np.arange(a['count'])[:, None] * st + np.arange(sz); d = np.frombuffer(raw[ix].tobytes(), ty).reshape(a['count'], k).astype(float)
        if a.get('normalized'): d = np.maximum(d / {'<i2': 32767, 'i1': 127, '<u2': 65535, 'u1': 255}[ty], -1)
        return d
    def rest(g): return [(np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float)) for x in g.j['nodes']]
    def fk(g, T, R):
        """translations (t, n, 3), rotations (t, n, 4) -> world"""
        n = len(g.names); t = len(T); G = np.zeros((t, n, 3, 3)); P = np.zeros((t, n, 3)); L = Rot.from_quat(R.reshape(-1, 4)).as_matrix().reshape(t, n, 3, 3); done = set()
        def go(i):
            if i in done: return
            p = g.par[i]
            if p < 0: G[:, i] = L[:, i]; P[:, i] = T[:, i]
            else: go(p); G[:, i] = G[:, p] @ L[:, i]; P[:, i] = P[:, p] + np.einsum('tij,tj->ti', G[:, p], T[:, i])
            done.add(i)
        for i in range(n): go(i)
        return G, P
    def play(g, fps, k=0):
        an = g.j['animations'][k]; end = max(g.j['accessors'][s['input']]['max'][0] for s in an['samplers']); m = int(round(end * fps)) + 1; t = np.arange(m) / fps; r = g.rest(); T = np.tile(np.array([x[0] for x in r]), (m, 1, 1)); R = np.tile(np.array([x[1] for x in r]), (m, 1, 1))
        for c in an['channels']:
            s = an['samplers'][c['sampler']]; i = c['target']['node']; w = c['target']['path']
            if w == 'scale': continue
            x = g.acc(s['input'])[:, 0]; y = g.acc(s['output'])
            if w == 'translation': T[:, i] = np.stack([np.interp(t, x, y[:, q]) for q in range(3)], 1)
            else:
                y = nz(y)
                if len(x) == 1: R[:, i] = y[0]
                else: R[:, i] = Slerp(x, Rot.from_quat(y))(np.clip(t, x[0], x[-1])).as_quat()
        return g.fk(T, R)
MAP = dict(pelvis='pelvis', spine1='spine_01', spine2='spine_02', spine3='spine_03', neck='neck_01', head='head')
for s in 'lr': MAP.update({f'clav_{s}': f'clavicle_{s}', f'uarm_{s}': f'upperarm_{s}', f'farm_{s}': f'lowerarm_{s}', f'hand_{s}': f'hand_{s}', f'thumb_{s}': f'thumb_02_{s}', f'index1_{s}': f'index_01_{s}', f'index2_{s}': f'index_02_{s}', f'grip1_{s}': f'middle_01_{s}', f'grip2_{s}': f'middle_02_{s}', f'thigh_{s}': f'thigh_{s}', f'calf_{s}': f'calf_{s}', f'foot_{s}': f'foot_{s}', f'toe_{s}': f'ball_{s}'})
_g = {}
def glb(n):
    if n not in _g: _g[n] = Glb(DIR + n + '.glb')
    return _g[n]
def load(n, a=0.0, b=None, fingers_=True):
    """Clip on our skeleton at mocap.FPS, facing +z, starting at the origin"""
    g = glb(n); r = g.rest(); G0, P0 = g.fk(np.array([x[0] for x in r])[None], np.array([x[1] for x in r])[None]); G0, P0 = G0[0], P0[0]; W, P = g.play(mocap.FPS); i0 = int(a * mocap.FPS); i1 = len(W) if b is None else int(b * mocap.FPS) + 1; W, P = W[i0:i1], P[i0:i1]; ix = {x: i for i, x in enumerate(g.names)}; D = W @ np.swapaxes(G0, 1, 2); G = np.zeros((len(W), NB, 3, 3)); G[:] = np.eye(3); p = lambda k: P0[ix[k]]
    for i, nm in enumerate(NAMES):
        k = nm[:-2] if nm[-2:] in ('_l', '_r') else nm; s = nm[-1]
        if nm not in MAP: G[:, i] = G[:, PAR[i]]; continue
        d = D[:, ix[MAP[nm]]]
        if k in ('uarm', 'farm'):
            u, f = p(f'lowerarm_{s}') - p(f'upperarm_{s}'), p(f'hand_{s}') - p(f'lowerarm_{s}'); pn = nz(np.cross(p(f'middle_01_{s}') - p(f'hand_{s}'), p(f'index_01_{s}') - p(f'pinky_01_{s}')))                  # hinge of the elbow: from the bend of the rest pose, or from the hand where the arm is straight
            h = np.cross(u, f); h = h if np.linalg.norm(h) > 0.004 else pn; h = h * np.sign(np.dot(h, np.cross(u, np.array([0, 0, 1.0])))) * (1 if s == 'l' else 1); mine = REST[nm]; hs = mine[:, 1] * np.sign(np.dot(mine[:, 1], np.cross(mine[:, 0], np.array([0, 0, 1.0])))); Q = frame(u if k == 'uarm' else f, h) @ frame(mine[:, 0], hs).T
        elif k == 'hand': Q = frame(p(f'middle_01_{s}') - p(f'hand_{s}'), p(f'index_01_{s}') - p(f'middle_01_{s}')) @ REST[nm].T
        elif k in ('thigh', 'calf'): c = {'thigh': 'calf', 'calf': 'foot'}[k]; Q = frame(p(f'{c}_{s}') - p(f'{k}_{s}'), X) @ REST[nm].T
        elif k in ('foot', 'toe'): Q = frame((p(f'ball_{s}') - p(f'foot_{s}')) * [1, 0, 1], Y) @ REST[nm].T
        elif k in ('thumb', 'index1', 'index2', 'grip1', 'grip2'):
            a_, b_ = {'thumb': ('thumb_02', 'thumb_03'), 'index1': ('index_01', 'index_02'), 'index2': ('index_02', 'index_03'), 'grip1': ('middle_01', 'middle_02'), 'grip2': ('middle_02', 'middle_03')}[k]; Q = frame(p(f'{b_}_{s}') - p(f'{a_}_{s}'), p(f'index_01_{s}') - p(f'pinky_01_{s}')) @ finger_rest(nm).T
        else: Q = np.eye(3)
        G[:, i] = d @ Q
    leg = lambda q: np.linalg.norm(p(f'calf_{q}') - p(f'thigh_{q}')) + np.linalg.norm(p(f'foot_{q}') - p(f'calf_{q}')); mine = np.linalg.norm(J[BI['calf_l']] - J[BI['thigh_l']]) + np.linalg.norm(J[BI['foot_l']] - J[BI['calf_l']]); k = mine / leg('l'); hip = 0.5 * (P[:, ix['thigh_l']] + P[:, ix['thigh_r']]) * k; c = Clip(G, np.zeros((len(G), 3))); c.P = hip - np.einsum('tij,j->ti', c.G[:, 0], 0.5 * (J[BI['thigh_l']] + J[BI['thigh_r']]) - J[0])
    if not fingers_:
        for s in 'lr': fingers(c, s, RELAX)
    return c
def finger_rest(nm):
    """direction of a finger bone of our own hand at rest, second axis towards the index side"""
    s = nm[-1]; k = nm[:-2]; j = lambda q: J[BI[f'{q}_{s}']]; a, b = {'thumb': ('thumb', None), 'index1': ('index1', 'index2'), 'index2': ('index1', 'index2'), 'grip1': ('grip1', 'grip2'), 'grip2': ('grip1', 'grip2')}[k]; d = j(b) - j(a) if b else j('index1') - j('thumb') ; return frame(d, j('index1') - j('grip1'))
if __name__ == '__main__':
    import sys
    g = glb('walk'); r = g.rest(); G0, P0 = g.fk(np.array([x[0] for x in r])[None], np.array([x[1] for x in r])[None])
    for n in ('pelvis', 'spine_03', 'neck_01', 'head', 'upperarm_l', 'lowerarm_l', 'hand_l', 'index_01_l', 'index_02_l', 'index_03_l', 'middle_01_l', 'pinky_01_l', 'thumb_01_l', 'thumb_02_l', 'thumb_03_l', 'thigh_l', 'calf_l', 'foot_l', 'ball_l'): print(n, P0[0][g.names.index(n)].round(3))
    mocap.FPS = 30; stick({n: load(n) for n in sys.argv[2:]}, sys.argv[1], n=10, W=130, H=170, s=74)
