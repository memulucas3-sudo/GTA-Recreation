"""The 16 photographed wall surfaces that every building is clad in (texture array wall_a / wall_b) and the soiling picture.
A = colour as a ratio to the mean (mean 0.4) + height, B = normal.xy + roughness + AO. build/walls.json: size in metres and natural mean colour of each."""
import os, sys, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo as P
from photo import blur, to_srgb, LUM
from PIL import Image
R = 1024; B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'build'))
# name, photo, size in the game (m), slow drift kept, hue variation kept, contrast, relief, roughness shift
WALLS = [
 ('red', 'red_bricks_04', 2.5, 0.45, 0.75, 0.90, 1.2, 0.0), ('mixed', 'brick_wall_001', 3.0, 0.40, 0.85, 0.85, 1.1, 0.0), ('buff', 'yellow_brick', 2.0, 0.45, 0.9, 0.95, 1.2, 0.0), ('dark', 'brick_wall_10', 1.9, 0.4, 0.9, 0.85, 1.0, 0.0),
 ('painted', 'painted_worn_brick', 1.8, 0.40, 0.45, 1.15, 1.3, 0.0), ('blotchy', 'plastered_wall_03', 4.0, 0.60, 0.5, 1.20, 1.3, 0.0), ('fine', 'painted_plaster_wall', 2.0, 0.40, 0.4, 1.35, 1.2, 0.0), ('stained', 'concrete_wall_003', 3.0, 0.50, 0.5, 0.80, 1.1, 0.0),
 ('concrete', 'concrete_wall_008', 2.7, 0.5, 0.5, 1.5, 1.4, 0.0), ('soiled', 'dirty_concrete', 3.0, 0.45, 0.4, 1.0, 1.2, 0.0), ('stone', 'sandstone_blocks_04', 3.0, 0.45, 0.6, 1.1, 1.3, 0.0), ('ashlar', 'sandstone_blocks_08', 3.0, 0.55, 0.8, 1.3, 1.4, 0.0),
 ('boards', 'brown_planks_07', 1.0, 0.45, 0.5, 0.95, 1.0, 0.0), ('sheet', 'box_profile_metal_sheet', 2.0, 0.5, 0.35, 1.0, 1.0, -0.05), ('oldsheet', 'factory_wall', 3.0, 0.5, 0.55, 0.85, 1.0, 0.0), ('blocks', 'sandstone_blocks_05', 3.0, 0.5, 0.7, 0.95, 1.1, 0.0)]
def wall(i):
    n, ph, m, keep, chroma, amp, rel, dr = WALLS[i]; o = P.load(ph, R); a = P.even(o['alb'], keep); q = P.ratio(a, chroma, amp); cav = np.clip(o['ao'], 0, 1); d = f'{B}/walls'; os.makedirs(d, exist_ok=True)
    P.save(d, i, q, o['h'], P.tilt(o['nor'], rel), o['ro'] + dr, cav); return dict(name=n, m=m, col=[round(float(x), 4) for x in o['alb'].mean((0, 1))])
def grime():
    """R run-off streaks, G blotches, B flaking (sharp islands), A fine grain; 4 m a side."""
    r = np.random.default_rng(5); st = np.zeros((R, R), 'f4'); y = np.arange(R)
    for _ in range(620):
        x, y0, ln, w, k = r.random() * R, r.integers(R), R * r.uniform(0.05, 0.75) * r.random(), r.uniform(0.8, 5.5) * (1 + 3 * (r.random() < 0.10)), r.uniform(0.15, 1.0); t = ((y - y0) % R) / max(ln, 8); prof = np.where(t < 1, np.minimum(t * 14, 1) * (1 - t) ** 0.8, 0) * k; wob = x + 1.6 * np.sin(y / 61.0 + x) + 0.9 * np.sin(y / 23.0 + x * 3)
        c = np.arange(int(-w * 3) - 3, int(w * 3) + 4); ix = (np.floor(wob)[:, None].astype(int) + c[None]) % R; g = np.exp(-((c[None] - (wob % 1)[:, None]) / w) ** 2) * prof[:, None]; np.add.at(st, (np.repeat(y, len(c)), ix.ravel()), g.ravel())
    st = np.clip(st * 0.75, 0, 1.3); st = st * (0.75 + 0.5 * r.random((R, R))); st = blur(st, 0.7); st = np.clip(st, 0, 1)
    lum = lambda n, s=0.2: (lambda a: (a - a.mean()) / a.std())((lambda l: l / np.maximum(blur(l, R * s), 1e-4))(P.load(n, R)['alb'] @ LUM))
    bl = -0.8 * lum('dirty_concrete', 0.3) - 0.7 * np.roll(lum('concrete_wall_003', 0.3), 300, 1); bl = np.clip(0.42 + 0.20 * bl / bl.std(), 0, 1)
    ch = -lum('rusty_metal_04', 0.25); ch = 0.6 * ch + 0.5 * -lum('rusty_metal_02', 0.25); ch = blur(ch, 0.6); rk = ch.ravel().argsort().argsort().reshape(R, R) / (R * R); gr = lum('concrete_floor_worn_001', 0.02) + 0.6 * lum('worn_asphalt', 0.02); gr = np.clip(0.5 + 0.17 * gr / gr.std(), 0, 1)
    Image.fromarray(P.q8(np.dstack([st, bl, rk, gr])), 'RGBA').save(os.path.join(B, '..', 'game', 'art', 'tex', 'grime.png'), compress_level=6); return st, bl, rk, gr
if __name__ == '__main__':
    J = [wall(i) for i in range(16)]; json.dump(J, open(B + '/walls.json', 'w'), indent=1); G = grime(); [print(i, j) for i, j in enumerate(J)]
    s = 224; W = Image.new('RGB', (8 * s, 3 * s))
    for i in range(16):
        a = np.asarray(Image.open(f'{B}/walls/A{i:02d}.png'))[..., :3] / 255.0; c = to_srgb(np.clip(P.to_lin(a) / 0.4 * np.array(J[i]['col']), 0, 1)); W.paste(Image.fromarray(P.q8(c)).resize((s - 2, s - 2), Image.LANCZOS), ((i % 8) * s, i // 8 * s))
    for i, g in enumerate(G): W.paste(Image.fromarray(P.q8(g)).resize((s - 2, s - 2), Image.LANCZOS), (i * s, 2 * s))
    W.save('/tmp/claude-0/s/204506615364/scratchpad/w.jpg', quality=90)
