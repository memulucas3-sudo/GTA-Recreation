"""The street that glass and car paint reflect: five square pictures taken inside the game (dev/play.gd step "pano": north, east, south, west, up; the sky in magenta)
become one panorama 2048 x 512, horizon at 0.62 of the height, u = atan2(x, z). rgb = buildings, trees and road, a = 1 where something stands; where the sky is, a = 0 and r = how much cloud hangs there.
   python3 envphoto.py <prefix of the pictures> <name of the texture> [gain]"""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
W, H, HOR = 2048, 512, 0.62; pre, name = sys.argv[1:3]; gain = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
TEX = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'game', 'art', 'tex'))
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
F = [np.asarray(Image.open(f'{pre}_{k}.png').convert('RGB')).astype('f4') / 255 for k in range(5)]; n = F[0].shape[0]
S = 2; u = (np.arange(W * S) + 0.5) / (W * S); v = (np.arange(H * S) + 0.5) / (H * S); U, V = np.meshgrid(u, v)
e = np.where(V < HOR, (HOR - V) / HOR, -(V - HOR) / 0.36) * np.pi / 2; e = np.clip(e, -np.pi / 2, np.pi / 2); ph = 2 * np.pi * U; d = np.stack([np.sin(ph) * np.cos(e), np.sin(e), np.cos(ph) * np.cos(e)], -1)
out = np.zeros((H * S, W * S, 3), 'f4'); best = np.full((H * S, W * S), -2.0)
for k in range(5):
    if k < 4: t = -k * np.pi / 2; f = np.array([-np.sin(t), 0, -np.cos(t)]); r = np.array([np.cos(t), 0, -np.sin(t)]); up = np.array([0, 1.0, 0])
    else: f = np.array([0, 1.0, 0]); r = np.array([1.0, 0, 0]); up = np.array([0, 0, 1.0])
    z = d @ f; x = (d @ r) / np.maximum(z, 1e-4); y = (d @ up) / np.maximum(z, 1e-4); ok = (z > 0.05) & (np.abs(x) <= 1.0) & (np.abs(y) <= 1.0) & (z > best); best[ok] = z[ok]
    px = np.clip((x[ok] * 0.5 + 0.5) * n - 0.5, 0, n - 1); py = np.clip((0.5 - y[ok] * 0.5) * n - 0.5, 0, n - 1); out[ok] = F[k][np.round(py).astype(int), np.round(px).astype(int)]
low = best < -1; sky = (out[..., 0] > 0.40) & (out[..., 1] < 0.42 * out[..., 0]) & (np.abs(out[..., 0] - out[..., 2]) < 0.10); sky = nd.binary_dilation(nd.binary_opening(sky, iterations=1), iterations=3) & (V < HOR + 0.02)
L = lin(out); road = np.median(L[(V > 0.74) & ~low], axis=0); L[low] = road
idx = nd.distance_transform_edt(sky, return_distances=False, return_indices=True); L = L[idx[0], idx[1]]          # the colour of the roof edge runs on into the sky, so that nothing pink shows at the seam
nad = ss(0.70, 0.98, V)[..., None]; L = L * (1 - nad) + nad * (0.35 * L + 0.65 * road)                              # the markings right under the camera lie under every car: calm them down
# the same clouds as in shaders/skydome.gdshader, at the usual cover
C = np.asarray(Image.open(TEX + '/clouds.png').convert('LA')).astype('f4') / 255; cn = C.shape[0]; up_ = np.maximum(d[..., 1], 0.0); P = np.stack([d[..., 0], d[..., 2]], -1) / (up_[..., None] + 0.12) * 0.20; Q = P * 3.7 + 0.13
samp = lambda p, c: nd.map_coordinates(C[..., c], [(p[..., 1] % 1) * cn - 0.5, (p[..., 0] % 1) * cn - 0.5], order=1, mode='grid-wrap'); m = samp(P, 0) + (samp(Q, 1) - 0.5) * 0.20; th = 0.86 - 0.35 * (0.70 + 0.16 * 0.35)
cloud = ss(th - 0.02, th + 0.20, m) * ss(0.015, 0.20, up_); hem = nd.distance_transform_edt(sky); cloud = nd.gaussian_filter(cloud, 3.0, mode=('nearest', 'wrap')) * 0.80 * np.clip((hem - 2) / 5.0, 0, 1)
a = 1.0 - sky.astype('f4'); L = L * gain; L = np.where(sky[..., None], cloud[..., None] * np.clip(hem / 6.0, 0, 1)[..., None] + L * (1 - np.clip(hem / 6.0, 0, 1))[..., None], L)
box = lambda q: q.reshape(H, S, W, S, -1).mean((1, 3)); L = box(L); a = box(a[..., None])[..., 0]
g = np.clip(L, 0, 1); g = np.where(g <= 0.0031308, g * 12.92, 1.055 * g ** (1 / 2.4) - 0.055); o = np.dstack([g, a]); o = nd.gaussian_filter(o, (0.5, 0.5, 0), mode=('nearest', 'wrap', 'nearest'))
Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(f'{TEX}/{name}.png'); print(name, o.shape, 'mean of what stands', L[a > 0.9].mean(0).round(3), 'sky share', round(float((a < 0.5).mean()), 3), 'clouds', round(float(L[a < 0.1].mean()), 3))
