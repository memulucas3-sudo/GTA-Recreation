"""Packs every person texture (512²) into two 8x8 layered textures and writes which part uses which layer, plus the skeletons."""
import os, json, glob, struct, numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); D = R + '/build/people/'; O = R + '/game/art/tex/'; T = open(O + 'kit_a.png.import').read()
def head_(p): d = open(p, 'rb').read(); return json.loads(d[8:8 + struct.unpack('<I', d[4:8])[0]])
def meta(p): return head_(p)['meta']
def shared(p): return any(k in ('body', 'hair') for k in head_(p)['lods'][0])          # leading characters bring sheets of their own (hero.py)
def main(pictures=True):
    use = {os.path.basename(p)[:-4]: (meta(p).get('tex') or os.path.basename(p)[:-4]) for p in sorted(glob.glob(D + '*.bin')) if not p.endswith('anims.bin') and shared(p)}; names = sorted(set(use.values())); n = len(names); cols = 8; rows = -(-n // 8); assert n <= 128, n
    for suf in 'ab' if pictures else '':
        im = Image.new('RGBA', (512 * cols, 512 * rows), (128, 128, 255, 255))
        for i, k in enumerate(names): im.paste(Image.open(f'{D}{k}_{suf}.png').convert('RGBA'), (512 * (i % cols), 512 * (i // cols)))
        out = 'people_' + suf; im.save(O + out + '.png'); L = []
        for l in T.replace('kit_a', out).split('\n'):
            if l.startswith(('uid=', 'path', 'dest_files', 'metadata')) or l.startswith('"') or l.strip() in ('}', '{'): continue
            if l.startswith('slices/horizontal'): l = f'slices/horizontal={cols}'
            if l.startswith('slices/vertical'): l = f'slices/vertical={rows}'
            if l.startswith('compress/high_quality'): l = 'compress/high_quality=false'
            L.append(l)
        open(O + out + '.png.import', 'w').write('\n'.join(L))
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
