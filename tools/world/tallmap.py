"""How tall the houses are, one byte a pixel (4 = one metre): wet streets mirror the outline of the houses from it (game/shaders/tall.gdshaderinc).
python3 tallmap.py = paint tall.png (the old square, 1.5 m a pixel) and tall2.png (the county, 3 m a pixel) from build/world/houses.pkl"""
import os, pickle
import numpy as np
from PIL import Image, ImageDraw
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'world', '')
def paint(H, x0, z0, span, S=2048):
    im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); k = S / span
    for P, top, y0 in sorted(H, key=lambda h: h[1] - h[2]):
        if P[:, 0].max() < x0 or P[:, 0].min() > x0 + span or P[:, 1].max() < z0 or P[:, 1].min() > z0 + span: continue
        d.polygon([((x - x0) * k, (z - z0) * k) for x, z in P], fill=int(np.clip((top - y0) * 4, 6, 255)))
    return im
def both(H, path):
    paint(H, -1536, -1536, 3072).save(path + 'tall.png'); paint(H, -1536, -4608, 6144).save(path + 'tall2.png')
if __name__ == '__main__':
    H, _ = pickle.load(open(W + 'houses.pkl', 'rb')); both(H, W + 'maps/'); print('houses', len(H), 'tallest', round(max(h[1] - h[2] for h in H), 1))
