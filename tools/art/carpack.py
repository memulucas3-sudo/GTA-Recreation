"""Packs the per-vehicle overlay and detail sheets into two layered textures and notes who uses which layer."""
import os, json, numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); D = R + '/build/cars/'; O = R + '/game/art/tex/'
A = ['corvane', 'taxi', 'police', 'pipkin', 'vantro', 'serrano', 'highmoor', 'drover', 'towline', 'haulette', 'ambulance', 'brawler', 'bus', 'hauler', 'courier', 'pell']
B = ['corvane', 'pipkin', 'vantro', 'serrano', 'highmoor', 'drover', 'haulette', 'brawler', 'bus', 'hauler']; SH = dict(taxi='corvane', police='corvane', kestrel='corvane', towline='drover', ambulance='haulette', courier='haulette', pell='hauler')
T = open(O + 'kit_a.png.import').read()
def sheet(names, suf, out, cols, rows, srgb):
    im = Image.new('RGBA', (1024 * cols, 1024 * rows), (128, 128, 255, 0) if suf == 'b' else (0, 0, 0, 0))
    for i, n in enumerate(names): im.paste(Image.open(f'{D}{n}_{suf}.png'), (1024 * (i % cols), 1024 * (i // cols)))
    im.save(O + out + '.png'); t = T.replace('kit_a', out); L = []
    for l in t.split('\n'):
        if l.startswith(('uid=', 'path', 'dest_files', 'metadata')) or l.startswith('"') or l.strip() in ('}', '{'): continue
        if l.startswith('slices/horizontal'): l = f'slices/horizontal={cols}'
        if l.startswith('slices/vertical'): l = f'slices/vertical={rows}'
        if l.startswith('compress/high_quality'): l = 'compress/high_quality=false'
        L.append(l)
    open(O + out + '.png.import', 'w').write('\n'.join(L))
sheet(A, 'a', 'car_a', 4, 4, True); sheet(B, 'b', 'car_b', 4, 3, False)
json.dump({n: [A.index(n) if n in A else 0, B.index(SH.get(n, n))] for n in A + ['kestrel']}, open(D + 'layers.json', 'w')); print('packed', len(A), len(B))
