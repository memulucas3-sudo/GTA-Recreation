"""Rebuilds only the ship (build/world/cells/ship.bin); her cargo stays as the last full build of the city left it."""
import sys, os, struct, json, re, time, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')); t0 = time.time()
from buildings import *
import detail, ship as SH
HALF = 1536.0; OUTD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'world', 'cells'); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'city_export.py')).read()
i = src.index('def dump('); j = re.compile(r'\n(?=\S)').search(src, i).start(); exec(src[i:j])
class CellOut(Out):
    def __init__(s): super().__init__(); s.props = {}
o = CellOut(); AT = (-1072.6, 0.0, 115.0); SH.ship(lambda x, z: o, AT[0], 40.0, 190.0); print('ship', round(time.time() - t0, 1), 's')
b = open(f'{OUTD}/ship.bin', 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); blob = b[8 + n:]; ex = {}
for k, q in h['x'].items():
    if not k.startswith('p:'): continue
    A = np.frombuffer(blob[q[0]:q[0] + q[1]], '<f4').reshape(q[2] if len(q) == 3 else [-1, 9]).copy(); ex[k] = A
    if k == 'p:container40':
        for p in A: o.cbox((p[0] + AT[0], p[1] + AT[1] + 1.3, p[2] + AT[2]), (6.1, 1.3, 1.22), math.pi / 2)
v, f = np.vstack(o.cp), np.vstack(o.ci); dump(f'{OUTD}/ship.bin', dict(trim=o.trim, room=o.room, atlas=o.atlas), {'col': (v[f].reshape(-1, 3) - np.array(AT)).astype('<f4'), **ex}, AT); print('written', round(time.time() - t0, 1), 's', len(f), 'triangles of collision', {k: len(q) for k, q in ex.items()})
