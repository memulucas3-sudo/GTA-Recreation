"""Static building add-ons: rooftop plant, tanks, fire escapes, balconies... (x right, y back, z up)."""
from wmesh import *
G = Mat('#8e918f', 0.5, 0, 'galv'); GD = Mat('#5a5d5c', 0.55, 0, 'galv'); BLK = Mat('#26292a', 0.6, 0, 'paintworn'); CON = Mat('#9a958a', 0.9, 0, 'concrete'); WOOD = Mat('#6f5a44', 0.85, 0, 'planks'); RUST = Mat('#6b4630', 0.8, 0, 'rust'); TAR = Mat('#4b4946', 0.95, 0, 'tar'); WHT = Mat('#c9c6bd', 0.6, 0, 'paintworn')
def ac():
    M = Mesh(); lv = Mat('#b5b3aa', 0.6, 0, 'corrugated'); M.box((-1.1, -0.8, 0.12), (1.1, 0.8, 1.35), 0, lv, skip='z'); [(M.lathe([(0.46, 1.35), (0.46, 1.47), (0.38, 1.47)], 8, mat=GD, at=(x, 0, 0), caps=False), M.lathe([(0, 1.4), (0.38, 1.4)], 8, mat=BLK, at=(x, 0, 0), caps=False)) for x in (-0.52, 0.52)]; M.box((1.1, 0.2, 0.0), (1.45, 0.4, 0.6), 0, G, skip='zx'); return M
def vent(): M = Mesh(); M.lathe([(0.16, 0), (0.16, 0.72), (0.34, 0.92), (0.1, 1.2)], 6, mat=G, caps=False); return M
def duct(): M = Mesh(); M.box((-2.6, -0.3, 0.35), (2.0, 0.3, 0.95), 0, G, skip='xX'); M.box((2.0, -0.32, 0.0), (2.6, 0.32, 0.97), 0, G, skip='z'); M.box((-3.2, -0.32, 0.33), (-2.6, 0.32, 1.6), 0, G); [M.box((x - 0.03, -0.34, 0.0), (x + 0.03, 0.34, 0.99), 0, GD, skip='z') for x in (-1.6, 0.2)]; return M
def tank():
    M = Mesh(); [M.box((x - 0.09, y - 0.09, 0), (x + 0.09, y + 0.09, 3.0), 0, RUST, skip='zZ') for x in (-1.1, 1.1) for y in (-1.1, 1.1)]
    for z in (0.9, 2.0): [M.box((-1.1, y - 0.04, z), (1.1, y + 0.04, z + 0.1), 0, RUST, skip='xX') for y in (-1.1, 1.1)]; [M.box((x - 0.04, -1.1, z), (x + 0.04, 1.1, z + 0.1), 0, RUST, skip='yY') for x in (-1.1, 1.1)]
    M.box((-1.5, -1.5, 2.95), (1.5, 1.5, 3.12), 0, WOOD); M.lathe([(1.45, 3.12), (1.5, 4.2), (1.45, 5.6)], 14, mat=WOOD, caps=False); [M.lathe([(1.53, z), (1.53, z + 0.06)], 14, mat=GD, caps=False) for z in (3.5, 4.2, 4.9)]; M.lathe([(1.62, 5.55), (0.9, 6.15), (0.0, 6.75)], 14, mat=GD, caps=False); return M
def stair():
    M = Mesh(); M.box((-1.8, -1.4, 0), (1.8, 1.4, 2.7), 0, CON, skip='zZ'); M.box((-2.0, -1.6, 2.7), (2.0, 1.6, 2.85), 0, TAR); M.box((-0.55, -1.44, 0.05), (0.55, -1.4, 2.15), 0, Mat('#5d6b64', 0.5, 0, 'paintworn'), skip='zZYxX'); M.box((-0.65, -1.42, 0), (0.65, -1.4, 2.25), 0, GD, skip='zZYxX'); M.box((-0.1, -1.7, 2.35), (0.1, -1.4, 2.5), 0, Mat('#efe2b8', 0.4), skip='Y'); return M
def mast(): M = Mesh(); [M.tube([(math.cos(a) * 0.35, math.sin(a) * 0.35, 0), (0, 0, 9)], 0.035, 3, GD, False) for a in (0.3, 2.4, 4.5)]; [M.tube([(math.cos(a) * 0.35 * (1 - z / 9), math.sin(a) * 0.35 * (1 - z / 9), z) for a in (0.3, 2.4, 4.5, 0.3)], 0.02, 3, GD, False) for z in (2.5, 5)]; M.tube([(0, 0, 8.6), (0, 0, 13)], 0.03, 4, WHT, False); M.sphere(0.13, 6, (0, 0, 13), mat=Mat('#ff2a1a', 0.3, 0, 'smooth', 1)); return M
def dish(): M = Mesh(); M.tube([(0, 0, 0), (0, 0, 0.9)], 0.05, 4, GD, False); M.lathe([(0, 0.0), (0.45, 0.09), (0.75, 0.3), (0.45, 0.1), (0, 0.02)], 10, mat=WHT, at=(0, -0.1, 0.95), R=rotm('x', 55), caps=False); M.tube([(0, -0.1, 0.95), (0, -0.62, 1.3)], 0.02, 3, GD, False); return M
def skylight(): M = Mesh(); M.box((-1.6, -0.9, 0), (1.6, 0.9, 0.35), 0.02, G); g = Mat('#2a3a40', 0.1); M.add([(-1.55, -0.85, 0.35), (1.55, -0.85, 0.35), (1.55, 0, 0.85), (-1.55, 0, 0.85), (1.55, 0.85, 0.35), (-1.55, 0.85, 0.35)], [(0, 1, 2, 3), (3, 2, 4, 5), (1, 4, 2), (0, 3, 5)], False, g); [M.box((x - 0.03, -0.86, 0.33), (x + 0.03, 0.86, 0.38), 0, G) for x in (-1.5, -0.5, 0.5, 1.5)]; return M
def chimney(): M = Mesh(); M.box((-0.42, -0.42, -2), (0.42, 0.42, 1.7), 0, Mat('#7a4636', 0.9, 0, 'brick'), skip='zZ'); M.box((-0.5, -0.5, 1.7), (0.5, 0.5, 1.85), 0, CON); [M.lathe([(0.13, 1.85), (0.11, 2.25)], 6, mat=Mat('#9a5a3e', 0.85, 0, 'brick'), at=(x, 0, 0)) for x in (-0.2, 0.2)]; return M
def escape(fh):
    """One storey of iron fire escape, 3.4 m wide."""
    M = Mesh(); w = 1.7; d = 1.15; M.box((-w, -d, -0.05), (w, 0, 0.0), 0, BLK, skip='Y')
    for z in (0.5, 0.98): M.box((-w, -d - 0.015, z), (w, -d + 0.015, z + 0.035), 0, BLK, skip='xX'); [M.box((x - 0.015, -d, z), (x + 0.015, 0, z + 0.035), 0, BLK, skip='yY') for x in (-w, w)]
    [M.add([(x - 0.014, -d, 0), (x + 0.014, -d, 0), (x + 0.014, -d, 1.0), (x - 0.014, -d, 1.0)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK) for x in np.linspace(-w, w, 9)]
    n = 9; [M.add([(-0.95 + 1.9 * i / n, -0.98, fh * i / n), (-0.71 + 1.9 * i / n, -0.98, fh * i / n), (-0.71 + 1.9 * i / n, -0.38, fh * i / n), (-0.95 + 1.9 * i / n, -0.38, fh * i / n)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK) for i in range(1, n)]
    for y in (-0.98, -0.36): M.add([(-0.95, y, 0), (-0.82, y, 0), (1.2, y, fh), (1.07, y, fh)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK)
    M.tube([(-0.95, -0.98, 0.9), (1.0, -0.98, fh + 0.9)], 0.018, 3, BLK, False)
    for x in (-w, w): M.add([(x, -d, -0.05), (x, 0, -0.75), (x, 0, -0.6), (x, -d + 0.15, -0.05)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK)
    return M
def balcony(w):
    M = Mesh(); d = 1.35; s = Mat('#d6d2c6', 0.85, 0, 'concrete'); M.box((-w / 2, -d, -0.16), (w / 2, 0, 0.02), 0, s, skip='Y'); r = Mat('#b9bdbd', 0.3, 0, 'galv'); g = Mat('#9fb8b8', 0.12); y = -d + 0.04; x = w / 2 - 0.04; M.add([(-x, y, 0.06), (x, y, 0.06), (x, y, 0.98), (-x, y, 0.98)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, g); [M.add([(q, y, 0.06), (q, 0, 0.06), (q, 0, 0.98), (q, y, 0.98)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, g) for q in (-x, x)]; M.box((-w / 2, -d, 0.98), (w / 2, -d + 0.07, 1.04), 0, r, skip='xX'); [M.box((q - 0.03, -d + 0.07, 0.98), (q + 0.03, 0, 1.04), 0, r, skip='yY') for q in (-x, x)]; return M
def escape_hi(fh):
    """The same fire escape for the upper storeys: fewer bars, steps two at a time."""
    M = Mesh(); w = 1.7; d = 1.15; M.box((-w, -d, -0.05), (w, 0, 0.0), 0, BLK, skip='Y'); M.box((-w, -d - 0.015, 0.98), (w, -d + 0.015, 1.02), 0, BLK, skip='xXy'); M.add([(-w, -d, 0.5), (w, -d, 0.5), (w, -d, 0.535), (-w, -d, 0.535)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK)
    for x in (-w, w): M.add([(x, -d, 0.96), (x, 0, 0.96), (x, 0, 1.01), (x, -d, 1.01)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK); M.add([(x, -d, -0.05), (x, 0, -0.75), (x, 0, -0.6), (x, -d + 0.15, -0.05)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK)
    [M.add([(x - 0.016, -d, 0), (x + 0.016, -d, 0), (x + 0.016, -d, 1.0), (x - 0.016, -d, 1.0)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK) for x in np.linspace(-w, w, 6)]
    n = 9; [M.add([(-0.95 + 1.9 * i / n, -0.98, fh * i / n), (-0.71 + 1.9 * i / n, -0.98, fh * i / n), (-0.71 + 1.9 * i / n, -0.38, fh * i / n), (-0.95 + 1.9 * i / n, -0.38, fh * i / n)], [(3, 2, 1, 0)], False, BLK) for i in range(1, n, 2)]
    for y in (-0.98, -0.36): M.add([(-0.95, y, 0), (-0.82, y, 0), (1.2, y, fh), (1.07, y, fh)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, BLK)
    return M
def balcony_hi(w):
    """Balcony seen from far below: slab, glass and the front rail only."""
    M = Mesh(); d = 1.35; s = Mat('#d6d2c6', 0.85, 0, 'concrete'); M.box((-w / 2, -d, -0.16), (w / 2, 0, 0.02), 0, s, skip='Y'); r = Mat('#b9bdbd', 0.3, 0, 'galv'); g = Mat('#9fb8b8', 0.12); y = -d + 0.04; x = w / 2 - 0.04; M.add([(-x, y, 0.06), (x, y, 0.06), (x, y, 0.98), (-x, y, 0.98)], [(0, 1, 2, 3)], False, g); M.add([(-x, 0, 0.06), (-x, y, 0.06), (-x, y, 0.98), (-x, 0, 0.98)], [(0, 1, 2, 3)], False, g); M.add([(x, y, 0.06), (x, 0, 0.06), (x, 0, 0.98), (x, y, 0.98)], [(0, 1, 2, 3)], False, g); M.box((-w / 2, -d, 0.98), (w / 2, -d + 0.07, 1.04), 0, r, skip='xXY'); return M
def balcony_long(w, nb):
    """One balcony along the whole front, a screen between every two rooms."""
    M = balcony(w); d = 1.35; s = Mat('#cfcabd', 0.8, 0, 'smooth')
    for i in range(1, nb): x = -w / 2 + w * i / nb; M.add([(x, -d + 0.06, 0.02), (x, 0, 0.02), (x, 0, 2.2), (x, -d + 0.3, 2.2), (x, -d + 0.06, 1.7)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], False, s)
    return M
def awning(w, col, col2):
    M = Mesh(); n = max(3, int(w / 0.8)); 
    for i in range(n):
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; m = Mat(col if i % 2 else col2, 0.9, 0, 'fabric'); M.add([(a, -1.25, -0.62), (b, -1.25, -0.62), (b, 0, 0.12), (a, 0, 0.12), (a, -1.25, -0.86), (b, -1.25, -0.86)], [(0, 1, 2, 3), (3, 2, 1, 0), (4, 5, 1, 0), (0, 1, 5, 4)], False, m)
    m = Mat(col, 0.9, 0, 'fabric')
    for x in (-w / 2, w / 2): M.add([(x, -1.25, -0.86), (x, -1.25, -0.62), (x, 0, 0.12), (x, 0, -0.3)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, m)
    return M
def billboard():
    M = Mesh(); [M.box((x - 0.09, 0.15, 0), (x + 0.09, 0.33, 5.2), 0, RUST) for x in (-3.2, 0, 3.2)]; [M.tube([(x, 0.3, 4.4), (x, 2.4, 0)], 0.06, 5, RUST) for x in (-3.2, 0, 3.2)]; M.box((-4.6, -0.04, 1.3), (4.6, 0.14, 6.0), 0.03, GD); M.box((-4.5, -0.9, 1.05), (4.5, 0.0, 1.12), 0, GD); [M.tube([(x, -0.05, 1.1), (x, -1.0, 1.0), (x, -1.05, 1.15)], 0.03, 4, GD) for x in (-3, -1, 1, 3)]; [M.box((x - 0.2, -1.2, 1.1), (x + 0.2, -0.95, 1.25), 0.02, BLK) for x in (-3, -1, 1, 3)]; return M
def tower_crown(r, h):
    M = Mesh(); M.lathe([(r, 0), (r * 0.94, h * 0.16), (r * 0.7, h * 0.2), (r * 0.62, h * 0.46), (r * 0.36, h * 0.52), (r * 0.22, h * 0.72), (0.06, h)], 8, mat=Mat('#5f8a7c', 0.45, 0, 'galv'), caps=False, smooth=False); return M
_c = {}
def get(name, *a):
    k = (name,) + a
    if k not in _c: _c[k] = kit_arrays(globals()[name](*a))
    return _c[k]
