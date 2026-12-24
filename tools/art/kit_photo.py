"""Second pass over the 16 kit layers (props, trim, weapons, interiors): grain, stains and wear from photographs. Stored as a ratio with mean 0.5."""
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo as P
from photo import LUM, blur, to_lin
from ground_photo import lay, rat
from PIL import Image
R = 512; B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'build')); I = B + '/kit0'; O = B + '/kit'
def old(i):
    a = np.asarray(Image.open(f'{I}/A{i:02d}.png').convert('RGB')).astype('f4') / 255; b = np.asarray(Image.open(f'{I}/B{i:02d}.png')).astype('f4') / 255; n = b[..., :2] * 2 - 1; n = np.dstack([n, np.sqrt(np.maximum(1 - (n ** 2).sum(-1), 0.04))]); return dict(alb=to_lin(a), nor=n, ro=b[..., 2], ao=b[..., 3])
def out(i, r, nor, ro, ao): r = r / r.mean((0, 1)) * 0.5; P.save(O, i, r, np.ones((R, R)), nor, np.clip(0.5 + ro, 0.05, 0.98), ao); print('kit', i, round(float((r @ LUM).std()), 3), flush=True)
def ribs(a, ax): return a / np.maximum(a.mean(ax, keepdims=True), 1e-4)          # take a regular profile out, keep the stains
z = lambda r: r - r.mean()
def smooth(): o = old(0); p = P.load('blue_metal_plate', R); r = rat(p, 0.3, 0.25, 0.45); s = rat(P.load('concrete_floor_worn_001', R), 0.2, 0.2, 0.5); out(0, o['alb'] / 0.5 * r * s, lay(o['nor'], p['nor'], 0.35), z(p['ro']) * 0.7 + z(s @ LUM) * -0.25, 0.5 + 0.5 * p['ao'])
def paintworn(): o = old(1); p = P.load('green_metal_rust', R); q = P.load('blue_metal_plate', R); r = rat(p, 0.55, 0.8, 1.0) * rat(q, 0.35, 0.3, 0.6); out(1, (o['alb'] / 0.5) ** 0.6 * r, lay(lay(o['nor'], p['nor'], 0.9), q['nor'], 0.5), z(p['ro']) * 0.9 + z(o['ro']) * 0.5, p['ao'])
def rust(): o = old(2); p = P.load('rust_coarse_01', R); q = P.load('rusty_metal_04', R); r = rat(p, 0.6, 0.9, 1.1) * rat(q, 0.4, 0.5, 0.45); out(2, r, lay(p['nor'], q['nor'], 0.6), z(p['ro']) + 0.12, p['ao'])
def galv(): o = old(3); p = P.load('metal_plate_02', R); r = rat(p, 0.35, 0.35, 0.45); d = rat(P.load('dirty_concrete', R), 0.5, 0.5, 0.35); out(3, o['alb'] / 0.5 * r * d, lay(o['nor'], p['nor'], 0.35), z(o['ro']) + z(p['ro']) * 0.5 - z(d @ LUM) * 0.3, 0.6 + 0.4 * p['ao'])
def planks(): p = P.load('weathered_planks', R, 1, 1); out(4, rat(p, 0.5, 0.75, 1.0), P.tilt(p['nor'], 1.0), z(p['ro']) * 0.9, p['ao'])
def grain(): p = P.load('wood_table_001', R, 1, 1); q = P.load('weathered_planks', R, 1, 1); f = P.load('fine_grained_wood', R, 1, 1); out(5, rat(f, 0.45, 0.6, 1.0) * rat(p, 0.3, 0.4, 0.35), lay(f['nor'], p['nor'], 0.4), z(f['ro']), f['ao'])
def concrete(): p = P.crop(P.load('dirty_concrete', 1024), 0.67, (0.12, 0.3)); p = {k: P._rs(v, R) for k, v in p.items()}; q = P.load('concrete_wall_008', R); out(6, rat(p, 0.5, 0.45, 0.85) * rat(q, 0.2, 0.3, 0.9), lay(p['nor'], q['nor'], 0.8), z(p['ro']) * 0.8 + 0.03, p['ao'])
def plastic(): o = old(7); p = P.load('concrete_floor_worn_001', R); r = rat(p, 0.3, 0.3, 0.7); out(7, o['alb'] / 0.5 * r, lay(o['nor'], p['nor'], 0.35), z(o['ro']) - z(r @ LUM) * 0.35 + 0.03, o['ao'])
def rubber(): o = old(8); p = P.load('clean_asphalt', R); out(8, o['alb'] / 0.5 * rat(p, 0.4, 0.4, 1.3), lay(o['nor'], p['nor'], 0.6), z(o['ro']) + z(p['ro']) * 0.4, o['ao'])
def fabric(): p = P.load('rough_linen', R); out(9, rat(p, 0.4, 0.3, 1.2), P.tilt(p['nor'], 1.0), z(p['ro']) + 0.05, p['ao'])
def leather(): p = P.crop(P.load('fabric_leather_02', 1024), 0.5, (0.48, 0.2)); p = {k: P._rs(v, R) for k, v in p.items()}; out(10, rat(p, 0.6, 0.6, 1.1), P.tilt(p['nor'], 1.0), z(p['ro']), p['ao'])
def brick(): p = P.load('red_bricks_04', R); out(11, rat(p, 0.45, 0.7, 0.9), P.tilt(p['nor'], 1.1), z(p['ro']), p['ao'])
def tar(): o = old(12); p = P.load('asphalt_02', R); out(12, o['alb'] / 0.5 * rat(p, 0.4, 0.4, 0.7), lay(o['nor'], p['nor'], 0.7), z(o['ro']) + z(p['ro']) * 0.5, o['ao'])
def corrugated(): o = old(13); p = P.load('worn_corrugated_iron', R); r = P.ratio(ribs(P.even(p['alb'], 0.5), 0), 0.6, 0.75, 1.0); q = rat(P.load('dirty_concrete', R), 0.5, 0.5, 0.4); out(13, o['alb'] / 0.5 * r * q, o['nor'], z(o['ro']) - z(r @ LUM) * 0.25, o['ao'])
def shingle(): p = P.load('roof_slates_03', R); out(14, rat(p, 0.5, 0.7, 1.05), P.tilt(p['nor'], 1.2), z(p['ro']), p['ao'])
def stone(): p = P.load('sandstone_blocks_04', R); out(15, rat(p, 0.5, 0.5, 1.1), P.tilt(p['nor'], 1.3), z(p['ro']), p['ao'])
FN = [smooth, paintworn, rust, galv, planks, grain, concrete, plastic, rubber, fabric, leather, brick, tar, corrugated, shingle, stone]
if __name__ == '__main__':
    for i in ([int(a) for a in sys.argv[1:]] or range(16)): FN[i]()
    s = 196; W = Image.new('RGB', (8 * s, 4 * s))
    for i in range(16):
        W.paste(Image.open(f'{I}/A{i:02d}.png').convert('RGB').resize((s - 2, s - 2), Image.LANCZOS), ((i % 8) * s, i // 8 * s)); a = np.asarray(Image.open(f'{O}/A{i:02d}.png'))[..., :3]; W.paste(Image.fromarray(a).resize((s - 2, s - 2), Image.LANCZOS), ((i % 8) * s, (2 + i // 8) * s))
    W.save('/tmp/claude-0/s/204506615364/scratchpad/k.jpg', quality=88)
