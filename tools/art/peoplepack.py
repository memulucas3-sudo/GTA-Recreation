"""Packs every person texture into two layered textures and writes which part uses which layer, plus the skeletons."""
import os, json, glob, struct, numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); D = R + '/build/people/'; O = R + '/game/art/tex/'
def head_(p): d = open(p, 'rb').read(); return json.loads(d[8:8 + struct.unpack('<I', d[4:8])[0]])
def meta(p): return head_(p)['meta']
def shared(p): return any(k in ('body', 'hair') for k in head_(p)['lods'][0])          # leading characters bring sheets of their own (hero.py)
def main(pictures=True):
    use = {os.path.basename(p)[:-4]: (meta(p).get('tex') or os.path.basename(p)[:-4]) for p in sorted(glob.glob(D + '*.bin')) if not p.endswith('anims.bin') and shared(p)}; names = sorted(set(use.values())); n = len(names); cols = 8; rows = -(-n // 8); assert n <= 128, n
    if pictures:          # one layer of 1024 per sheet in 8x8 blocks: as heavy as 512 in 4x4, and far sharper
        J_ = [dict(out='res://art/people/people_' + q + '.ctexarray', size=1024, block=8, srgb=int(q == 'a'), files=[f'{D}{k}_{q}.png' for k in names]) for q in 'ab']; json.dump(J_, open(D + 'atlas.json', 'w'))
        import subprocess; print(subprocess.run(['godot', '--headless', '--path', R + '/game', '-s', 'dev/pack_array.gd', '--', D + 'atlas.json'], capture_output=True, text=True, timeout=900).stdout[-400:])
    json.dump({k: names.index(v) for k, v in use.items()}, open(D + 'layers.json', 'w')); print('packed', n, 'layers for', len(use), 'parts')
    import human as H; from heads import refm, reff
    J = {'names': [b[0] for b in H.BONES], 'parents': [b[1] if isinstance(b[1], int) else (-1 if b[1] is None else [q[0] for q in H.BONES].index(b[1])) for b in H.BONES]}
    for k, V in (('m', refm()), ('f', reff())): J[k] = np.round(np.array(H.skeleton(V)), 5).tolist()
    for i, b in enumerate(J['names']):                                         # arms hang 2.4 cm further in and a little lower than on the raw body: import_people.gd does the same to the meshes
        if b[:-2] in ('uarm', 'farm', 'hand', 'thumb', 'index1', 'index2', 'grip1', 'grip2'): J['m'][i][0] = round(J['m'][i][0] - (0.024 if b.endswith('_l') else -0.024), 5); J['m'][i][1] = round(J['m'][i][1] - 0.008, 5)
    json.dump(J, open(D + 'skeleton.json', 'w')); print(J['names']); print(J['parents'])
    for i, b in enumerate(J['names']): print(b, J['m'][i], end='  ')
import sys
main('bones' not in sys.argv)
