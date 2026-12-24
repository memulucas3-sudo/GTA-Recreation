"""Pack baked tiles into slice sheets that Godot imports as compressed Texture2DArrays, plus per-tile coverage numbers used by the facade shader."""
import os, json, sys, numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); B = R + '/build'; O = R + '/game/art/tex'; os.makedirs(O, exist_ok=True)
IMP = '''[remap]

importer="2d_array_texture"
type="CompressedTexture2DArray"

[deps]

source_file="res://art/tex/%s"

[params]

compress/mode=2
compress/high_quality=true
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
slices/horizontal=%d
slices/vertical=%d
'''
def sheet(name, files, cols, sz):
    rows = -(-len(files) // cols); W = Image.new('RGBA', (cols * sz, rows * sz))
    for i, f in enumerate(files): im = Image.open(f).convert('RGBA'); im = Image.merge('RGBA', [q.resize((sz, sz), Image.LANCZOS) for q in im.split()]) if im.size[0] != sz else im; W.paste(im, ((i % cols) * sz, (i // cols) * sz))
    W.save(f'{O}/{name}.png', compress_level=6); p = f'{O}/{name}.png.import'; os.path.exists(p) or open(p, 'w').write(IMP % (name + '.png', cols, rows)); print(name, W.size)
def f(d, c, n): return [f'{B}/{d}/{c}{i:02d}.png' for i in range(n)]
which = sys.argv[1:] or ['facades', 'walls', 'ground', 'kit']
if 'facades' in which:
    for c in 'AB': sheet('facade_' + c.lower(), f('facades', c, 32), 4, 512)
    cov = []
    for p in f('facades', 'A', 32): a = np.asarray(Image.open(p))[..., 3] / 255.0; cov.append([round(float((a > 0.8).mean()), 3), round(float((a < 0.25).mean()), 3)])
    json.dump(cov, open(B + '/coverage.json', 'w'))
if 'ground' in which: [sheet('ground_' + c.lower(), f('ground', c, 16), 4, 1024) for c in 'AB']
if 'kit' in which: [sheet('kit_' + c.lower(), f('kit', c, 16), 4, 512) for c in 'AB']

if 'walls' in which: [sheet('wall_' + c.lower(), f('walls', c, 16), 4, 1024) for c in 'AB']
