"""Facade kit: 32 building bays modelled in 3D and baked to texture-array layers.
mask channel: 0 = tintable wall, 0.5 = fixed trim, 1 = window glass."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, math
from meshlib import *; import baker
from PIL import Image
from scipy import ndimage as ndi
RES = 1024
def W(c, r=0.85, layer='concrete', var=0.0): return Mat(c, r, 0, 'smooth', 0.0, 0.0 if layer in ('brick', 'planks', 'galv') else var)      # plain: brick, plaster, stone or sheet metal is laid over it by the shader (walls.py)
def T(c, r=0.55, layer='smooth', var=0.0): return Mat(c, r, 0, layer, 0.5, var)
GLASS = Mat('#0e1417', 0.06, 0, 'smooth', 1.0); SPAN = Mat('#1c2529', 0.12, 0, 'smooth', 0.5)
STONE = T('#b3a68e', 0.8, 'stone', 0.06); LIME = T('#c2b8a2', 0.78, 'stone', 0.05); STEEL = T('#22272a', 0.45); WHITE = T('#d2cec2', 0.55, 'grain'); ALU = T('#9a9d9f', 0.35, 'galv'); BRONZE = T('#3a2b20', 0.38); MORT = W('#8d8679', 0.97)       # backing, never seen

def fill(M, w, h, holes, y0, y1, mat, x0=0, z0=0):
    """Solid wall slab with rectangular holes."""
    xs = sorted({x0, w, *[a for q in holes for a in (q[0], q[2])]}); zs = sorted({z0, h, *[a for q in holes for a in (q[1], q[3])]})
    for a, b in zip(xs, xs[1:]):
        run = None
        for c, d in zip(zs, zs[1:]):
            hole = any(q[0] <= a + 1e-6 and b <= q[2] + 1e-6 and q[1] <= c + 1e-6 and d <= q[3] + 1e-6 for q in holes)
            if not hole: M.box((a, y0, c), (b, y1, d), 0, mat)
def bricks(M, w, h, holes, mat, nx, nz, bond=0.5, depth=0.09, arch=None, gap=0.011, bev=0.004, skip=()): fill(M, w, h, holes, 0.0, depth, mat)
def sash(M, x0, z0, x1, z1, y, fr=WHITE, bars=(1, 1), meet=0.5, fw=0.055, sill=None, lint=None):
    """Double-hung window set back at depth y."""
    M.box((x0, y - 0.02, z0), (x0 + fw, y + 0.08, z1), 0.006, fr); M.box((x1 - fw, y - 0.02, z0), (x1, y + 0.08, z1), 0.006, fr); M.box((x0, y - 0.02, z1 - fw), (x1, y + 0.08, z1), 0.006, fr); M.box((x0, y - 0.03, z0), (x1, y + 0.08, z0 + fw * 1.1), 0.006, fr)
    zm = z0 + (z1 - z0) * meet; a, b = x0 + fw, x1 - fw
    for k, (c, d, yy) in enumerate(((zm - 0.02, z1 - fw, y + 0.012), (z0 + fw, zm + 0.025, y + 0.045))):
        s = 0.042; M.box((a, yy, c), (a + s, yy + 0.03, d), 0.004, fr); M.box((b - s, yy, c), (b, yy + 0.03, d), 0.004, fr); M.box((a, yy, d - s), (b, yy + 0.03, d), 0.004, fr); M.box((a, yy, c), (b, yy + 0.03, c + s * 1.2), 0.004, fr)
        for i in range(1, bars[0]): xx = a + (b - a) * i / bars[0]; M.box((xx - 0.011, yy + 0.004, c), (xx + 0.011, yy + 0.026, d), 0.003, fr)
        for i in range(1, bars[1]): zz = c + (d - c) * i / bars[1]; M.box((a, yy + 0.004, zz - 0.011), (b, yy + 0.026, zz + 0.011), 0.003, fr)
        M.quad((a, yy + 0.02, c), (b, yy + 0.02, c), (b, yy + 0.02, d), (a, yy + 0.02, d), GLASS)
    if sill: M.box((x0 - 0.09, -0.075, z0 - 0.095), (x1 + 0.09, y + 0.03, z0 + 0.004), 0.012, sill)
    if lint: M.box((x0 - 0.13, -0.022, z1 - 0.004), (x1 + 0.13, y, z1 + 0.2), 0.008, lint)
def frame(M, x0, z0, x1, z1, y, fr, nx=1, nz=1, fw=0.06, mw=0.05, d=0.07, glass=GLASS, xs=None, zs=None):
    """Fixed framed glazing with mullions."""
    for a, b in (((x0, z0), (x0 + fw, z1)), ((x1 - fw, z0), (x1, z1)), ((x0, z1 - fw), (x1, z1)), ((x0, z0), (x1, z0 + fw))): M.box((a[0], y - d / 2, a[1]), (b[0], y + d / 2, b[1]), 0.005, fr)
    xs = xs or [x0 + (x1 - x0) * i / nx for i in range(1, nx)]; zs = zs or [z0 + (z1 - z0) * i / nz for i in range(1, nz)]
    for x in xs: M.box((x - mw / 2, y - d / 2 + 0.006, z0), (x + mw / 2, y + d / 2, z1), 0.004, fr)
    for z in zs: M.box((x0, y - d / 2 + 0.008, z - mw / 2), (x1, y + d / 2, z + mw / 2), 0.004, fr)
    if glass: M.quad((x0, y + 0.012, z0), (x1, y + 0.012, z0), (x1, y + 0.012, z1), (x0, y + 0.012, z1), glass)
def door(M, x0, z0, x1, z1, y, m, panels=3, glass=False, knob=ALU):
    M.box((x0, y, z0), (x1, y + 0.05, z1), 0.004, m); w = x1 - x0; H = z1 - z0; z = z0 + 0.12; ph = (H - 0.12 * (panels + 1)) / panels
    for i in range(panels):
        if glass and i == panels - 1 or glass == 'full': frame(M, x0 + 0.11, z, x1 - 0.11, z + ph, y - 0.002, m, 1, 1, 0.03)
        else:
            for a, b in ((x0 + 0.11, x0 + w / 2 - 0.04), (x0 + w / 2 + 0.04, x1 - 0.11)): M.box((a, y - 0.014, z), (b, y + 0.01, z + ph), 0.02, m)
        z += ph + 0.12
    M.sphere(0.032, 10, (x1 - 0.075, y - 0.045, z0 + 1.0), mat=knob); M.box((x1 - 0.095, y - 0.012, z0 + 0.93), (x1 - 0.055, y, z0 + 1.09), 0.003, knob)
def louvre(M, x0, z0, x1, z1, y, m, n=20):
    fr = 0.055; M.box((x0, y - 0.035, z0), (x0 + fr, y, z1), 0.004, m); M.box((x1 - fr, y - 0.035, z0), (x1, y, z1), 0.004, m)
    for z in (z0, (z0 + z1) / 2 - fr / 2, z1 - fr): M.box((x0, y - 0.034, z), (x1, y, z + fr), 0.004, m)
    dz = (z1 - z0 - fr) / n
    for i in range(n): c = z0 + fr + dz * (i + 0.5); M.box((x0 + fr, y - 0.03, c - dz * 0.52), (x1 - fr, y - 0.022, c + dz * 0.52), 0, m, R=rotm('x', -28))
def acunit(M, x, z, y=-0.02, w=0.62, h=0.4):
    m = T('#a9a79d', 0.6, 'plastic'); M.box((x, y - 0.26, z), (x + w, y + 0.1, z + h), 0.02, m)
    for i in range(11): M.box((x + 0.05, y - 0.272, z + 0.05 + i * (h - 0.1) / 11), (x + w - 0.16, y - 0.255, z + 0.05 + (i + 0.55) * (h - 0.1) / 11), 0.002, T('#5d5b55', 0.7))
def lamp(M, x, z, y=0.0, col='#2a2a28'):
    m = T(col, 0.4); M.box((x - 0.05, y - 0.03, z), (x + 0.05, y, z + 0.22), 0.01, m); M.box((x - 0.07, y - 0.2, z + 0.02), (x + 0.07, y - 0.05, z + 0.26), 0.02, T('#e6d9b0', 0.3)); M.box((x - 0.085, y - 0.215, z + 0.24), (x + 0.085, y - 0.02, z + 0.29), 0.01, m)

TILES = []
def tile(name, w, h, drips=()):
    def deco(fn): TILES.append(dict(name=name, w=w, h=h, fn=fn, drips=drips)); return fn
    return deco
def red(): return W('#7b4334', 0.88, 'brick', 0.24)

@tile('brick_sash', 3.2, 3.4, [(0.9, 2.3, 0.78)])
def t0(M, w, h):
    q = (1.0, 0.85, 2.2, 2.85); bricks(M, w, h, [q], red(), 14, 46); fill(M, w, h, [q], 0.012, 0.16, MORT); fill(M, w, h, [q], 0.1, 0.2, MORT); sash(M, *q, 0.1, WHITE, (2, 1), sill=LIME, lint=LIME)
    M.prism([(1.52, 0), (1.68, 0), (1.72, 0.24), (1.48, 0.24)], 0.05, 'y', (0, -0.05, 2.83), LIME, 0.006)
@tile('brick_loft', 4.2, 3.6, [(0.35, 3.85, 0.72)])
def t1(M, w, h):
    q = (0.5, 0.82, 3.7, 3.05); b = W('#5d4a3e', 0.88, 'brick', 0.2); bricks(M, w, h, [q], b, 18, 48); fill(M, w, h, [q], 0.012, 0.2, MORT); g = T('#26332d', 0.45, 'paintworn')
    M.box((0.36, -0.03, 3.05), (3.84, 0.1, 3.27), 0.008, g); [M.sphere(0.018, 8, (0.45 + i * 0.3, -0.032, 3.16), mat=g) for i in range(12)]
    M.box((0.38, -0.08, 0.71), (3.82, 0.12, 0.825), 0.012, LIME)
    for a, b_ in ((0.5, 1.2), (3.0, 3.7)): sash(M, a, 0.82, b_, 3.05, 0.09, g, (1, 1))
    M.box((1.2, 0.0, 0.82), (1.3, 0.2, 3.05), 0.01, g); M.box((2.9, 0.0, 0.82), (3.0, 0.2, 3.05), 0.01, g); frame(M, 1.3, 0.82, 2.9, 3.05, 0.1, g, 1, 1, 0.07, zs=[2.45])
@tile('brick_arch', 3.0, 3.6, [(0.75, 2.25, 0.7)])
def t2(M, w, h):
    b = W('#a8845c', 0.88, 'brick', 0.16); cx, r, zs = 1.5, 0.62, 2.35; q = (cx - r, 0.8, cx + r, zs)
    n = 27
    for i in range(n):                                   # rubbed-brick arch
        t0_, t1_ = math.pi * i / n + 0.008, math.pi * (i + 1) / n - 0.008; f = lambda t, R: (cx + math.cos(t) * R, zs + math.sin(t) * R)
        M.prism([f(t0_, r), f(t0_, r + 0.26), f(t1_, r + 0.26), f(t1_, r)], 0.12, 'y', (0, -0.025, 0), W('#94603f', 0.85, 'brick', 0.18), 0.004)
    M.prism([(cx - 0.09, zs + r - 0.03), (cx + 0.09, zs + r - 0.03), (cx + 0.14, zs + r + 0.34), (cx - 0.14, zs + r + 0.34)], 0.14, 'y', (0, -0.075, 0), LIME, 0.01)
    M.box((0, 0, 0), (q[0], 0.2, h), 0, b); M.box((q[2], 0, 0), (w, 0.2, h), 0, b); M.box((q[0], 0, 0), (q[2], 0.2, q[1]), 0, b)
    arc = [(cx + math.cos(t) * r, zs + math.sin(t) * r) for t in np.linspace(0, math.pi, 20)]; M.prism([(q[2], zs)] + arc[1:] + [(q[0], h), (q[2], h)] , 0.2, 'y', (0, 0, 0), b)
    M.box((q[0] - 0.1, -0.075, 0.7), (q[2] + 0.1, 0.14, 0.804), 0.012, LIME); sash(M, q[0], q[1], q[2], zs + 0.02, 0.1, T('#3b4a44', 0.5, 'grain'), (2, 1), fw=0.06)
    M.prism([(q[2], zs)] + arc[1:], 0.01, 'y', (0, 0.125, 0), GLASS); g = T('#3b4a44', 0.5, 'grain')
    M.tube([(cx + math.cos(t) * (r - 0.03), 0.1, zs + math.sin(t) * (r - 0.03)) for t in np.linspace(0, math.pi, 24)], 0.034, 6, g)
    for t in (60, 90, 120): M.tube([(cx, 0.105, zs), (cx + math.cos(math.radians(t)) * r, 0.105, zs + math.sin(math.radians(t)) * r)], 0.013, 6, g)
@tile('stucco_shutter', 3.2, 3.4, [(0.8, 2.4, 0.72)])
def t3(M, w, h):
    q = (1.08, 0.8, 2.12, 2.7); s = W('#cfc8b8', 0.93, 'concrete'); fill(M, w, h, [q], 0, 0.2, s); g = T('#c9c1ae', 0.8, 'stone')
    for a, b in (((0.98, 0.8), (1.08, 2.8)), ((2.12, 0.8), (2.22, 2.8)), ((0.98, 2.7), (2.22, 2.8))): M.box((a[0], -0.035, a[1]), (b[0], 0.1, b[1]), 0.01, g)
    M.box((0.9, -0.13, 2.86), (2.3, 0.05, 2.93), 0.014, g); M.box((0.94, -0.08, 2.8), (2.26, 0.05, 2.87), 0.012, g); M.box((0.95, -0.1, 0.7), (2.25, 0.12, 0.805), 0.014, g)
    sash(M, *q, 0.09, WHITE, (2, 2)); sh = T('#3c5a50', 0.6, 'grain'); louvre(M, 0.46, 0.8, 0.965, 2.76, -0.006, sh); louvre(M, 2.235, 0.8, 2.74, 2.76, -0.006, sh)
    M.box((0, -0.02, h - 0.12), (w, 0.02, h - 0.06), 0.008, g)
@tile('ribbon_concrete', 4.0, 3.5, [(0, 4, 1.15)])
def t4(M, w, h):
    c = W('#a19c92', 0.9, 'concrete', 0.05); M.box((0.006, -0.04, 0.02), (1.994, 0.2, 1.14), 0.014, c); M.box((2.006, -0.04, 0.02), (3.994, 0.2, 1.14), 0.014, c); M.box((0, 0, 0), (w, 0.2, 1.1), 0, W('#5b5851'))
    M.box((0, -0.09, 1.12), (w, 0.2, 1.19), 0.01, T('#8d8a83', 0.7, 'galv')); M.box((0.0, -0.04, 3.12), (w, 0.2, 3.49), 0.014, c); frame(M, 0, 1.19, w, 3.12, 0.12, T('#6f7376', 0.4, 'galv'), 1, 1, 0.045, 0.06, 0.09, xs=[1.0, 2.0, 3.0, 4.0], zs=[2.55])
    for x in (0.12, 1.88, 2.12, 3.88): 
        for z in (0.16, 1.0): M.lathe([(0, 0), (0.022, 0), (0.022, 0.012)], 10, 'y', (x, -0.034, z), T('#6d6a63', 0.9))
@tile('precast_grid', 3.0, 3.6, [(0.35, 2.65, 0.55)])
def t5(M, w, h):
    c = W('#b9b2a4', 0.88, 'stone', 0.03); o, i = (0.17, 0.28, 2.83, 3.38), (0.46, 0.66, 2.54, 3.14); y = 0.42
    for a, b in (((0.004, 0.004), (o[0], h - 0.004)), ((o[2], 0.004), (w - 0.004, h - 0.004)), ((o[0], 0.004), (o[2], o[1])), ((o[0], o[3]), (o[2], h - 0.004))): M.box((a[0], -0.12, a[1]), (b[0], 0.1, b[1]), 0.012, c)
    P = lambda q, y_: [(q[0], y_, q[1]), (q[2], y_, q[1]), (q[2], y_, q[3]), (q[0], y_, q[3])]
    A, B = P(o, -0.1), P(i, y); [M.quad(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k], c) for k in range(4)]; M.box((0, 0, 0), (w, 0.1, 0.005), 0, W('#55524b'))
    frame(M, *i, y + 0.02, BRONZE, 2, 1, 0.055, 0.05, zs=[1.35])
@tile('curtain_blue', 3.0, 3.8)
def t6(M, w, h):
    m = T('#7f868b', 0.32, 'galv'); M.quad((0, 0.05, 0), (w, 0.05, 0), (w, 0.05, 0.95), (0, 0.05, 0.95), Mat('#2c3b42', 0.1, 0, 'smooth', 0.5)); M.quad((0, 0.05, 0.95), (w, 0.05, 0.95), (w, 0.05, h), (0, 0.05, h), Mat('#0f191e', 0.05, 0, 'smooth', 1.0))
    for x in (0.0, 1.5, 3.0): M.box((x - 0.03, -0.06, 0), (x + 0.03, 0.06, h), 0.006, m)
    for z in (0.0, 0.95, 3.0, h): M.box((0, -0.03, z - 0.028), (w, 0.06, z + 0.028), 0.005, m)
@tile('curtain_bronze', 3.2, 3.8)
def t7(M, w, h):
    m = BRONZE; M.box((0, 0.06, 0.0), (w, 0.1, 1.0), 0, T('#33271e', 0.35)); frame(M, 0, 1.0, w, h, 0.1, m, 1, 1, 0.05, glass=Mat('#17130e', 0.05, 0, 'smooth', 1.0))
    for i in range(3): x = i * 1.6; M.box((x - 0.012, -0.17, 0), (x + 0.012, 0.07, h), 0.002, m); M.box((x - 0.065, -0.19, 0), (x + 0.065, -0.17, h), 0.004, m); M.box((x - 0.065, 0.045, 0), (x + 0.065, 0.07, h), 0.004, m)
    for z in (0.02, 1.0): M.box((0, 0.03, z - 0.045), (w, 0.1, z + 0.045), 0.004, m)
    for x in (0.8, 2.4): M.box((x - 0.018, 0.04, 1.0), (x + 0.018, 0.12, h), 0.003, m)
@tile('limestone_deco', 3.0, 3.8, [(0.8, 2.2, 0.95)])
def t8(M, w, h):
    c = W('#bdb29c', 0.8, 'stone', 0.07); q = (0.85, 0.0, 2.15, h)
    n = 6
    for j in range(n):
        z0, z1 = j * h / n, (j + 1) * h / n - 0.012
        for a, b in ((0.0 + 0.006, 0.42 - 0.006), (0.42 + 0.006, 0.7)) if j % 2 else ((0.006, 0.7),): M.box((a, 0, z0), (b, 0.2, z1), 0.012, c)
        for a, b in ((2.3, 2.58 - 0.006), (2.58 + 0.006, 3.0 - 0.006)) if j % 2 else ((2.3, 2.994),): M.box((a, 0, z0), (b, 0.2, z1), 0.012, c)
    M.box((0, 0.02, 0), (0.7, 0.2, h), 0, W('#8a8170')); M.box((2.3, 0.02, 0), (w, 0.2, h), 0, W('#8a8170'))
    for x in (0.7, 2.15): M.box((x, 0.06, 0), (x + 0.15, 0.3, h), 0.012, c); M.box((x + 0.045, 0.02, 0), (x + 0.105, 0.3, h), 0.01, c)
    M.box((0.85, 0.16, 0.0), (2.15, 0.3, 1.0), 0, T('#5d5a4d', 0.5)); g = T('#7a7058', 0.42, 'galv')
    for i in range(7): x = 0.92 + i * 0.19; M.prism([(x, 0.08), (x + 0.17, 0.08), (x + 0.17, 0.62), (x + 0.085, 0.86 - abs(i - 3) * 0.05), (x, 0.62)], 0.05, 'y', (0, 0.13, 0), g, 0.012)
    M.box((0.85, 0.1, 0.9), (2.15, 0.3, 0.99), 0.012, g); frame(M, 0.85, 0.99, 2.15, h - 0.02, 0.2, BRONZE, 2, 1, 0.06, zs=[2.9])
@tile('hotel_slider', 4.2, 3.2, [(0, 4.2, 3.0)])
def t9(M, w, h):
    s = W('#dcd8cc', 0.9, 'concrete'); q = (0.5, 0.06, 3.2, 2.45); fill(M, w, h, [q], 0, 0.2, s); a = T('#d8d8d4', 0.4); frame(M, *q, 0.12, a, 1, 1, 0.06, xs=[1.42, 2.32], mw=0.075)
    M.box((0, -0.03, h - 0.16), (w, 0.02, h), 0.006, T('#c6c1b4', 0.85, 'concrete')); lamp(M, 3.6, 1.85, 0, '#8d8b85'); M.box((3.95, -0.12, 0), (4.2, 0.1, h), 0.012, s)
    M.box((0.42, -0.02, 2.45), (3.28, 0.05, 2.52), 0.006, T('#bfbab0', 0.8)); M.box((3.4, -0.02, 0.3), (3.5, 0.0, 0.42), 0.004, a)
@tile('panel_block', 3.6, 2.9, [(0.7, 2.6, 0.8), (0, 3.6, 2.85)])
def t10(M, w, h):
    c = W('#aba59a', 0.92, 'concrete'); q = (0.75, 0.88, 2.55, 2.35); fill(M, w - 0.012, h - 0.012, [q], 0, 0.2, c, 0.012, 0.012); M.box((0, 0.03, 0), (w, 0.2, 0.02), 0, W('#4d4a44')); M.box((0, 0.03, 0), (0.02, 0.2, h), 0, W('#4d4a44'))
    frame(M, *q, 0.1, WHITE, 1, 1, 0.065, 0.075, xs=[1.75], zs=None); M.box((0.68, -0.05, 0.8), (2.62, 0.12, 0.885), 0.01, T('#8e8a81', 0.8, 'galv')); acunit(M, 2.72, 0.62); M.tube([(3.42, -0.05, 0.7), (3.48, -0.05, 0.2), (3.48, -0.05, -0.1)], 0.02, 6, T('#c9c6bd', 0.6))
    M.box((1.75, 0.055, 0.95), (1.78, 0.07, 2.29), 0.003, WHITE)
@tile('factory_steel', 4.6, 4.4, [(0.6, 4.0, 0.9)])
def t11(M, w, h):
    b = W('#6f4436', 0.9, 'brick', 0.26); q = (0.6, 1.0, 4.0, 3.9); bricks(M, w, h, [q], b, 20, 58); fill(M, w, h, [q], 0.012, 0.25, MORT)
    for x in (0.0, 4.35): M.box((x, -0.0, 0), (x + 0.25, 0.05, h), 0, MORT)
    M.box((0.5, -0.09, 0.88), (4.1, 0.2, 1.005), 0.014, T('#a29d92', 0.85, 'concrete')); M.box((0.45, -0.02, 3.9), (4.15, 0.12, 4.12), 0.008, T('#8d877c', 0.85, 'concrete')); g = T('#3a4a47', 0.5, 'paintworn'); n, m = 7, 6; y = 0.15
    frame(M, *q, y, g, n, m, 0.05, 0.03, 0.05); M.box((1.55, y - 0.045, 1.95), (3.05, y + 0.02, 2.0), 0.004, g); M.box((1.55, y - 0.045, 2.92), (3.05, y + 0.02, 2.97), 0.004, g); M.box((1.55, y - 0.045, 1.95), (1.6, y + 0.02, 2.97), 0.004, g); M.box((3.0, y - 0.045, 1.95), (3.05, y + 0.02, 2.97), 0.004, g)
    dx, dz = 3.4 / n, 2.9 / m
    for i, j, c in ((2, 0, '#6d7a72'), (5, 3, '#8c8f86'), (0, 5, '#5a6b66'), (4, 4, '#9a9c92')): M.box((0.6 + i * dx + 0.015, y - 0.004, 1 + j * dz + 0.015), (0.6 + (i + 1) * dx - 0.015, y + 0.006, 1 + (j + 1) * dz - 0.015), 0, T(c, 0.75))
@tile('metal_siding', 3.0, 3.0)
def t12(M, w, h):
    m = W('#a7aaa6', 0.5, 'galv'); n = 12; p = w / n
    M.box((0, 0, 0), (w, 0.1, h), 0, m)
    for i in range(0): x = i * p; pr = [(x, 0.035), (x + p * 0.28, 0.035), (x + p * 0.4, 0), (x + p * 0.8, 0), (x + p * 0.92, 0.035), (x + p, 0.035)]; [M.quad((a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h), m) for a, b in zip(pr, pr[1:])]
    for z in (0.35, 1.85): [M.sphere(0.013, 6, ((i + 0.6) * p, 0.0, z), mat=T('#77736a', 0.5, 'galv')) for i in range(n)]
    M.box((0, -0.004, 1.49), (w, 0.03, 1.5), 0, W('#6f716d', 0.6))
@tile('metal_highwin', 4.0, 4.2, [(0.4, 3.6, 2.6)])
def t13(M, w, h):
    m = W('#8f9a98', 0.5, 'galv'); n = 16; p = w / n; q = (0.5, 2.7, 3.5, 3.75)
    fill(M, w, h, [(0.5, 2.7, 3.5, 3.75)], 0, 0.1, m)
    for i in range(0):
        x = i * p; pr = [(x, 0.035), (x + p * 0.28, 0.035), (x + p * 0.4, 0), (x + p * 0.8, 0), (x + p * 0.92, 0.035), (x + p, 0.035)]
        for z0, z1 in ((0, 2.7), (3.75, h)) if 0.49 < x < 3.4 else ((0, h),): [M.quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), m) for a, b in zip(pr, pr[1:])]
    M.box((0.42, -0.05, 2.62), (3.58, 0.08, 2.7), 0.008, STEEL); M.box((0.42, -0.05, 3.75), (3.58, 0.08, 3.83), 0.008, STEEL); M.box((0.42, -0.05, 2.62), (0.5, 0.08, 3.83), 0.008, STEEL); M.box((3.5, -0.05, 2.62), (3.58, 0.08, 3.83), 0.008, STEEL); frame(M, *q, 0.06, STEEL, 6, 2, 0.04, 0.03)
def lap(M, w, h, holes, mat, n=18): fill(M, w, h, holes, -0.012, 0.1, mat)
@tile('clapboard', 3.0, 2.9)
def t14(M, w, h): lap(M, w, h, [], W('#d5d2c8', 0.72, 'planks', 0.05))
@tile('clapboard_window', 3.2, 2.9, [(0.95, 2.25, 0.72)])
def t15(M, w, h):
    q = (1.08, 0.82, 2.12, 2.3); lap(M, w, h, [(0.96, 0.7, 2.24, 2.44)], W('#d5d2c8', 0.72, 'planks', 0.05)); fill(M, w, h, [q], 0.02, 0.12, WHITE, 0, 0)
    for a, b in (((0.96, 0.8), (1.08, 2.3)), ((2.12, 0.8), (2.24, 2.3)), ((0.92, 2.3), (2.28, 2.45))): M.box((a[0], -0.04, a[1]), (b[0], 0.05, b[1]), 0.008, WHITE)
    M.box((0.9, -0.085, 0.72), (2.3, 0.08, 0.815), 0.01, WHITE); M.box((0.9, -0.07, 2.44), (2.3, 0.02, 2.48), 0.008, WHITE); sash(M, *q, 0.05, WHITE, (2, 1)); s = T('#2f3c46', 0.6, 'grain'); louvre(M, 0.5, 0.8, 0.94, 2.34, -0.02, s, 18); louvre(M, 2.26, 0.8, 2.7, 2.34, -0.02, s, 18)
def shutter(M, w, h, paint, n=44):
    """Rolled-down shop shutter in its guides, with the box it rolls into; paint(u, v) = colour of a point"""
    q = (0.40, 0.0, w - 0.40, 3.22); fill(M, w, h, [q], 0.012, 0.25, W('#bdb7aa', 0.93)); g = T('#83878a', 0.5, 'galv'); W_ = q[2] - q[0]; xs = np.linspace(0, 1, 661); xc = (xs[1:] + xs[:-1]) / 2
    for j in range(n):                                             # every slat is a shallow arch of four strips
        for k in range(4):
            z0, z1 = (j + k / 4) * q[3] / n, (j + (k + 1) / 4) * q[3] / n; y = lambda t: 0.108 - 0.030 * math.sin(math.pi * min(max(t, 0.0), 1.0)); y0, y1 = y(k / 4), y((k + 1) / 4); c = [paint(u, (z0 + z1) / 2 / q[3]) for u in xc]; a = 0
            for i in range(1, len(c) + 1):
                if i == len(c) or c[i] != c[a]: u0, u1 = q[0] + W_ * xs[a], q[0] + W_ * xs[i]; M.quad((u0, y0, z0), (u1, y0, z0), (u1, y1, z1), (u0, y1, z1), T(c[a], 0.62, 'paintworn' if c[a] != '#8b8f90' else 'galv')); a = i
    [M.box((x, -0.02, 0), (x + 0.09, 0.12, 3.22), 0.006, g) for x in (q[0] - 0.05, q[2] - 0.04)]; M.box((q[0] - 0.10, -0.24, 3.16), (q[2] + 0.10, 0.10, 3.56), 0.02, g); M.box((q[0] + 0.03, 0.045, 0.0), (q[2] - 0.03, 0.11, 0.09), 0.006, T('#3c4042', 0.5)); [M.box((x, 0.03, 0.03), (x + 0.11, 0.05, 0.075), 0.004, T('#26292a', 0.4)) for x in (1.0, w - 1.11)]
@tile('shutter_plain', 4.2, 4.3)
def t16(M, w, h): shutter(M, w, h, lambda u, v: '#8b8f90')
@tile('render_blank', 3.2, 3.2)
def t17(M, w, h): M.box((0, 0, 0), (w, 0.1, h), 0, W('#bdb7aa', 0.93, 'concrete'))
@tile('fins_white', 3.0, 3.7)
def t18(M, w, h):
    f = T('#d9d8d3', 0.4); M.box((0, -0.05, 0), (w, 0.1, 0.42), 0.01, f); frame(M, 0, 0.42, w, h, 0.1, ALU, 1, 1, 0.03, xs=[0.75, 1.5, 2.25], mw=0.03)
    for i in range(3): x = i * 1.5; M.box((x - 0.035, -0.42, 0), (x + 0.035, 0.1, h), 0.012, f)
@tile('deco_eyebrow', 3.8, 3.4, [(0.3, 3.5, 0.85)])
def t19(M, w, h):
    s = W('#dcd6c8', 0.9, 'concrete'); q = (0.5, 0.95, 3.3, 2.4); fill(M, w, h, [q], 0, 0.22, s); b = T('#e2ded2', 0.7, 'concrete')
    M.box((0.15, -0.42, 2.5), (3.65, 0.05, 2.63), 0.025, b); [M.box((0, -0.03, z), (w, 0.05, z + 0.055), 0.015, W('#cfc6b2', 0.85)) for z in (0.3, 0.44, 0.58)]; M.box((0.42, -0.07, 0.86), (3.38, 0.1, 0.955), 0.015, b)
    frame(M, *q, 0.12, T('#5a6f73', 0.4), 1, 1, 0.055, xs=[1.25, 2.55], zs=[1.42, 1.9], mw=0.04)
@tile('mod_spandrel', 2.8, 3.6)
def t20(M, w, h):
    M.box((0.05, 0.05, 0.06), (w - 0.05, 0.1, 1.15), 0.0, W('#c4c9c4', 0.35, 'smooth')); M.box((0.25, 0.035, 0.2), (w - 0.25, 0.1, 1.0), 0.02, W('#c4c9c4', 0.35, 'smooth')); frame(M, 0, 1.2, w, h, 0.07, ALU, 1, 1, 0.05, xs=[1.4], zs=[1.75])
    for x in (0, w): M.box((x - 0.05, -0.12, 0), (x + 0.05, 0.08, h), 0.008, ALU)
    for z in (0.03, 1.2): M.box((0, -0.03, z - 0.035), (w, 0.1, z + 0.035), 0.006, ALU)
@tile('brick_grey_modern', 3.6, 3.4, [(0.6, 2.4, 0.4)])
def t21(M, w, h):
    q = (0.7, 0.45, 2.3, 2.95); b = W('#6e6c69', 0.85, 'brick', 0.14); bricks(M, w, h, [q], b, 12, 52, 0.33); fill(M, w, h, [q], 0.012, 0.25, W('#5c5a56')); s = T('#1d2123', 0.4); M.box((0.66, -0.05, 0.41), (0.7, 0.2, 2.99), 0.004, s); M.box((2.3, -0.05, 0.41), (2.34, 0.2, 2.99), 0.004, s); M.box((0.66, -0.05, 2.95), (2.34, 0.2, 2.99), 0.004, s); M.box((0.66, -0.07, 0.4), (2.34, 0.2, 0.45), 0.004, s)
    frame(M, *q, 0.13, s, 1, 1, 0.05, xs=[1.75], zs=[]); M.box((1.75, 0.1, 1.0), (2.3, 0.14, 1.05), 0.004, s)
# ------------------------------------------------------------ street level
@tile('shop_glass', 5.0, 4.3)
def t22(M, w, h):
    a = T('#5d6265', 0.35, 'galv'); q = T('#4a4540', 0.3, 'stone', 0.12); band = W('#6a665f', 0.6, 'smooth'); M.box((0, 0, 3.3), (w, 0.2, h), 0, band); M.box((0, -0.12, 3.22), (w, 0.1, 3.36), 0.012, a); M.box((0, -0.08, 4.18), (w, 0.1, 4.3), 0.012, a)
    for x in (0, 4.72): M.box((x, -0.06, 0), (x + 0.28, 0.25, 3.3), 0.012, q)
    for (x0, x1) in ((0.28, 1.95), (3.05, 4.72)):
        for i in range(4): M.box((x0 + i * (x1 - x0) / 4 + 0.004, 0.0, 0.0), (x0 + (i + 1) * (x1 - x0) / 4 - 0.004, 0.2, 0.46), 0.006, q)
        frame(M, x0, 0.48, x1, 3.24, 0.08, a, 1, 1, 0.055, zs=[2.55])
    y = 0.75; M.box((1.95, 0.05, 0), (2.02, y, 3.24), 0, a); M.box((2.98, 0.05, 0), (3.05, y, 3.24), 0, a); frame(M, 2.02, 2.3, 2.98, 3.24, y, a); frame(M, 2.02, 0.02, 2.98, 2.3, y, a, 1, 1, 0.09, zs=[0.3]); M.tube([(2.18, y - 0.1, 0.85), (2.18, y - 0.1, 1.55)], 0.016, 8, ALU); M.box((1.95, 0, -0.01), (3.05, y, 0.012), 0, T('#77736b', 0.8, 'concrete'))
@tile('shop_wood', 4.8, 4.3)
def t23(M, w, h):
    g = T('#24443d', 0.5, 'grain'); g2 = T('#d1b980', 0.5); M.box((0, 0.02, 0), (w, 0.3, 0.02), 0, g)
    for x in (0.0, 4.5): M.box((x, -0.1, 0), (x + 0.3, 0.3, 3.35), 0.012, g); M.box((x + 0.06, -0.125, 0.5), (x + 0.24, 0.1, 3.0), 0.016, g); M.box((x - 0.02, -0.14, 0), (x + 0.32, 0.1, 0.35), 0.015, g); M.prism([(0, 0), (0.2, 0), (0.2, 0.42), (0.02, 0.42), (0.0, 0.3)], 0.3, 'x', (x, -0.3, 3.35), g, 0.01)
    M.box((0.3, -0.06, 3.32), (4.5, 0.2, 3.95), 0.01, g); M.box((0.36, -0.075, 3.4), (4.44, 0.1, 3.87), 0.012, g); M.box((0, -0.28, 3.95), (w, 0.2, 4.03), 0.016, g); M.box((0, -0.34, 4.03), (w, 0.2, 4.12), 0.02, g); M.box((0, 0.0, 4.12), (w, 0.2, h), 0, g)
    for x0, x1 in ((1.35, 4.5),):
        M.box((x0, 0.0, 0), (x1, 0.3, 0.75), 0, g); n = 4
        for i in range(n): a = x0 + 0.08 + i * (x1 - x0 - 0.08) / n; M.box((a, -0.02, 0.14), (a + (x1 - x0) / n - 0.1, 0.1, 0.64), 0.022, g)
        M.box((x0, -0.07, 0.74), (x1, 0.2, 0.82), 0.012, g); frame(M, x0, 0.82, x1, 3.32, 0.06, g, 1, 1, 0.06, 0.05, 0.08, xs=[x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3], zs=[2.62]); [M.box((x0 + i * (x1 - x0) / 12 - 0.009, 0.05, 2.62), (x0 + i * (x1 - x0) / 12 + 0.009, 0.08, 3.3), 0.002, g) for i in range(1, 12)]
    door(M, 0.36, 0.02, 1.28, 2.45, 0.14, g, 2, True, T('#b08d3e', 0.3)); frame(M, 0.36, 2.52, 1.28, 3.3, 0.14, g); M.box((1.28, -0.02, 0), (1.36, 0.25, 3.32), 0.01, g); M.box((0.3, 0.1, 2.44), (1.3, 0.2, 2.53), 0.006, g)
@tile('cafe_steel', 5.0, 4.3, [(0.3, 4.7, 0.6)])
def t24(M, w, h):
    b = W('#59463c', 0.88, 'brick', 0.2); H = [(0.35, 0.62, 3.35, 3.3), (3.55, 0.0, 4.65, 3.3)]; bricks(M, w, h, H, b, 22, 58); fill(M, w, h, H, 0.012, 0.25, MORT); s = T('#17191a', 0.42); M.box((0.25, -0.03, 3.3), (4.75, 0.1, 3.5), 0.006, s); M.box((0.3, -0.08, 0.55), (3.4, 0.2, 0.625), 0.01, s)
    frame(M, *H[0], 0.1, s, 5, 4, 0.05, 0.028, 0.05); frame(M, 3.55, 0.0, 4.65, 3.3, 0.12, s, 2, 1, 0.06, 0.05, zs=[0.35, 2.4]); M.tube([(4.02, 0.04, 0.9), (4.02, 0.04, 1.7)], 0.014, 8, ALU)
    for x in (0.9, 2.1, 4.1): M.tube([(x, 0, 3.95), (x, -0.25, 4.02), (x, -0.32, 3.9)], 0.014, 6, s); M.lathe([(0.03, 0.1), (0.05, 0.08), (0.15, 0)], 14, 'z', (x, -0.32, 3.78), s)
@tile('shutter_mural', 4.2, 4.3)
def t25(M, w, h):
    def paint(u, v):                                               # sun over the harbour, sprayed years ago
        wave = 0.32 + 0.09 * math.sin(u * 9 + 0.6) + 0.03 * math.sin(u * 21); wave2 = 0.17 + 0.06 * math.sin(u * 7 + 2.4); d = math.hypot((u - 0.66) * 1.055, v - 0.66)
        return '#354463' if v < wave2 else '#3a6f6a' if v < wave else '#c4a252' if d < 0.17 else '#ab6647' if d < 0.2 or 0.27 < d < 0.3 else '#9a5058' if v > 0.93 else '#c0a792'
    shutter(M, w, h, paint)
    M.box((1.98, -0.12, 3.85), (2.22, 0.02, 4.1), 0.01, T('#24282a', 0.4)); M.box((2.0, -0.13, 3.80), (2.2, -0.02, 3.86), 0.004, T('#e8d9ac', 0.4))
@tile('lobby', 5.0, 4.6)
def t26(M, w, h):
    g = T('#3d3a38', 0.22, 'stone', 0.06); a = T('#a3a19b', 0.28, 'galv'); M.box((0, -0.1, 3.9), (w, 0.3, h), 0.01, g); M.box((0, -0.5, 3.72), (w, 0.3, 3.9), 0.02, a)
    for x in (0, 4.6): [M.box((x, -0.18, j * 0.93 + 0.004), (x + 0.4, 0.4, (j + 1) * 0.93 - 0.004), 0.008, g) for j in range(4)]
    frame(M, 0.4, 0.0, 1.6, 3.72, 0.25, a, 1, 1, 0.05, zs=[2.5]); frame(M, 3.4, 0.0, 4.6, 3.72, 0.25, a, 1, 1, 0.05, zs=[2.5]); frame(M, 1.6, 2.5, 3.4, 3.72, 0.25, a, 2, 1, 0.05)
    for x0 in (1.62, 2.5): frame(M, x0, 0.01, x0 + 0.88, 2.48, 0.3, a, 1, 1, 0.07); 
    for x in (2.4, 2.6): M.tube([(x, 0.2, 0.7), (x, 0.2, 1.9)], 0.018, 8, a)
@tile('stone_base', 3.6, 4.4, [(0.9, 2.7, 1.0)])
def t27(M, w, h):
    c = W('#ada28c', 0.85, 'stone', 0.09); cx, r, zs = 1.8, 0.8, 2.5; n = 9; d = h / n
    for j in range(n):
        z0, z1 = j * d, (j + 1) * d; off = 0.45 if j % 2 else 0
        for i in range(4):
            a, b = i * 0.9 + off, (i + 1) * 0.9 + off; zc = (z0 + z1) / 2; half = r if 1.05 < zc < zs else math.sqrt(max((r + 0.42) ** 2 - (zc - zs) ** 2, 0)) if zc >= zs else 0
            for s, t in ([(a, min(b, cx - half)), (max(a, cx + half), b)] if half else [(a, b)]):
                if t - s > 0.05: M.box((s + 0.012, -0.03, z0 + 0.012), (t - 0.012, 0.25, z1 - 0.012), 0.028, c)
    for i in range(9):
        t0_, t1_ = math.pi * i / 9 + 0.012, math.pi * (i + 1) / 9 - 0.012; f = lambda t, R: (cx + math.cos(t) * R, zs + math.sin(t) * R); R = r + (0.56 if i == 4 else 0.42); M.prism([f(t0_, r), f(t0_, R), f(t1_, R), f(t1_, r)], 0.3, 'y', (0, -0.09 if i == 4 else -0.05, 0), c, 0.02)
    M.box((0, 0.03, 0), (cx - r, 0.3, h), 0, W('#6f6757')); M.box((cx + r, 0.03, 0), (w, 0.3, h), 0, W('#6f6757')); M.box((cx - r, 0.03, 0), (cx + r, 0.3, 1.0), 0, W('#6f6757')); arc = [(cx + math.cos(t) * r, zs + math.sin(t) * r) for t in np.linspace(0, math.pi, 20)]; M.prism(arc + [(cx - r, h), (cx + r, h)], 0.2, 'y', (0, 0.03, 0), W('#6f6757'))
    M.box((cx - r - 0.12, -0.1, 0.93), (cx + r + 0.12, 0.2, 1.06), 0.016, LIME); frame(M, cx - r, 1.05, cx + r, zs, 0.2, BRONZE, 2, 1, 0.06); M.prism(arc, 0.01, 'y', (0, 0.21, 0), GLASS); M.tube([(cx + math.cos(t) * (r - 0.03), 0.2, zs + math.sin(t) * (r - 0.03)) for t in np.linspace(0, math.pi, 24)], 0.035, 6, BRONZE); [M.box((cx - r + 0.1 + i * 0.2 - 0.008, 0.02, 1.1), (cx - r + 0.1 + i * 0.2 + 0.008, 0.04, 2.45), 0.002, STEEL) for i in range(8)]
@tile('brick_entry', 3.6, 4.0)
def t28(M, w, h):
    q = (1.2, 0.0, 2.4, 3.05); bricks(M, w, h, [q], red(), 16, 54); fill(M, w, h, [q], 0.012, 0.3, MORT)
    for x in (1.02, 2.4): M.box((x, -0.07, 0), (x + 0.18, 0.2, 3.05), 0.012, LIME)
    M.box((0.92, -0.16, 3.05), (2.68, 0.2, 3.3), 0.015, LIME); M.box((0.86, -0.24, 3.3), (2.74, 0.2, 3.4), 0.02, LIME); d = T('#5b2a22', 0.45, 'grain'); door(M, 1.27, 0.12, 2.33, 2.4, 0.2, d, 3, False, T('#b08d3e', 0.3)); M.box((1.2, 0.12, 0), (2.4, 0.3, 0.12), 0.01, T('#8c877c', 0.85, 'concrete')); frame(M, 1.2, 2.45, 2.4, 3.05, 0.2, WHITE, 3, 1); M.box((1.2, 0.16, 2.38), (2.4, 0.3, 2.47), 0.005, WHITE); M.box((1.2, 0.15, 0), (1.27, 0.3, 2.45), 0.005, WHITE); M.box((2.33, 0.15, 0), (2.4, 0.3, 2.45), 0.005, WHITE)
    lamp(M, 0.75, 2.05); lamp(M, 2.85, 2.05); M.box((2.72, -0.02, 1.25), (2.88, 0, 1.55), 0.004, ALU)
@tile('dock_door', 5.0, 4.8, [(0.7, 4.3, 4.3)])
def t29(M, w, h):
    c = W('#a09a8e', 0.9, 'concrete'); q = (0.8, 1.05, 4.2, 4.2); fill(M, w, h, [q], 0, 0.3, c); d = T('#a5a9a6', 0.5, 'paintworn'); n = 6
    for j in range(n): z0 = 1.05 + j * 3.15 / n; M.box((0.8, 0.12, z0 + 0.006), (4.2, 0.2, z0 + 3.15 / n - 0.006), 0.012, d); [M.box((0.8 + i * 0.85 + 0.08, 0.1, z0 + 0.1), (0.8 + i * 0.85 + 0.77, 0.16, z0 + 0.42), 0.02, d) for i in range(4) if j != 3]
    [frame(M, 0.8 + i * 0.85 + 0.12, 1.05 + 3 * 0.525 + 0.1, 0.8 + i * 0.85 + 0.73, 1.05 + 3 * 0.525 + 0.42, 0.11, STEEL) for i in range(4)]
    r = T('#1a1a19', 0.9, 'rubber'); [M.box((x, -0.12, 0.55), (x + 0.3, 0.05, 1.05), 0.015, r) for x in (0.85, 3.85)]; M.box((0.6, -0.1, 4.2), (4.4, 0.1, 4.45), 0.02, r); M.box((0.6, -0.1, 1.05), (0.8, 0.1, 4.2), 0.02, r); M.box((4.2, -0.1, 1.05), (4.4, 0.1, 4.2), 0.02, r); M.box((0.55, -0.03, 0.97), (4.45, 0.2, 1.06), 0.008, STEEL)
    for i in range(12): M.box((0.02, -0.012, i * 0.2), (0.3, 0.01, i * 0.2 + 0.1), 0, T('#c49a22' if i % 2 else '#26262a', 0.6, 'paintworn'))
    lamp(M, 0.35, 3.6)
@tile('house_door', 3.2, 2.9)
def t30(M, w, h):
    q = (0.95, 0.0, 2.25, 2.3); lap(M, w, h, [(0.85, 0, 2.35, 2.42)], W('#d5d2c8', 0.72, 'planks', 0.05)); fill(M, w, h, [q], 0.02, 0.12, WHITE); 
    for a, b in (((0.85, 0), (0.95, 2.3)), ((2.25, 0), (2.35, 2.3)), ((0.82, 2.3), (2.38, 2.43))): M.box((a[0], -0.04, a[1]), (b[0], 0.06, b[1]), 0.008, WHITE)
    door(M, 1.0, 0.03, 1.88, 2.24, 0.05, T('#7c3b2c', 0.45, 'grain'), 3, True); frame(M, 1.94, 0.5, 2.22, 2.24, 0.05, WHITE, 1, 4, 0.04, 0.02); M.box((1.94, 0.03, 0.03), (2.22, 0.08, 0.5), 0.01, WHITE); lamp(M, 0.55, 1.7, -0.02)
@tile('house_garage', 4.2, 2.9)
def t31(M, w, h):
    q = (0.55, 0.0, 3.65, 2.35); lap(M, w, h, [(0.42, 0, 3.78, 2.48)], W('#d5d2c8', 0.72, 'planks', 0.05)); fill(M, w, h, [q], 0.02, 0.1, WHITE)
    for a, b in (((0.42, 0), (0.55, 2.35)), ((3.65, 0), (3.78, 2.35)), ((0.38, 2.35), (3.82, 2.49))): M.box((a[0], -0.04, a[1]), (b[0], 0.06, b[1]), 0.008, WHITE)
    d = T('#c3beb1', 0.55, 'planks'); n = 4
    for j in range(n):
        z0 = j * 2.35 / n; M.box((0.55, 0.06, z0 + 0.005), (3.65, 0.12, z0 + 2.35 / n - 0.005), 0.006, d)
        for i in range(5):
            a = 0.55 + i * 0.62 + 0.07
            if j == n - 1: frame(M, a, z0 + 0.12, a + 0.48, z0 + 0.46, 0.055, d, 2, 1, 0.03, 0.02)
            else: M.box((a, 0.045, z0 + 0.1), (a + 0.48, 0.08, z0 + 0.49), 0.022, d)
    M.box((2.0, 0.03, 0.62), (2.2, 0.06, 0.66), 0.004, STEEL)

# ------------------------------------------------------------ the other two cities: Aldermoor (32-37, 45, 46) and Cinder Wells (38-44, 47)
OAK_ = T('#33251b', 0.75, 'grain'); LEAD = T('#45473f', 0.5, 'galv'); TIM = T('#5b4632', 0.8, 'grain')
def strut(M, p, q, wd, y0, y1, m, bev=0.006):               # squared timber lying in the wall between two points
    (a, b), (c, d) = p, q; l = math.hypot(c - a, d - b); u, v = -(d - b) / l * wd / 2, (c - a) / l * wd / 2; M.prism([(a - u, b - v), (c - u, d - v), (c + u, d + v), (a + u, b + v)], y1 - y0, 'y', (0, y0, 0), m, bev)
def leaded(M, x0, z0, x1, z1, y, nx, nz, fr=OAK_, fw=0.05):
    frame(M, x0, z0, x1, z1, y, fr, 1, 1, fw)
    for i in range(1, nx): x = x0 + fw + (x1 - x0 - 2 * fw) * i / nx; M.box((x - 0.007, y - 0.014, z0 + fw), (x + 0.007, y + 0.006, z1 - fw), 0, LEAD)
    for j in range(1, nz): z = z0 + fw + (z1 - z0 - 2 * fw) * j / nz; M.box((x0 + fw, y - 0.014, z - 0.007), (x1 - fw, y + 0.006, z + 0.007), 0, LEAD)
def beams(M, w, h, posts, rails, y=-0.028):
    r_ = np.random.default_rng(int(w * 100 + len(posts)))
    for x, d in posts: j = r_.uniform(-0.012, 0.012, 2); M.prism([(x - d / 2 + j[0], 0), (x + d / 2 + j[0], 0), (x + d / 2 + j[1], h), (x - d / 2 + j[1], h)], 0.12, 'y', (0, y, 0), OAK_, 0.007)
    for z, d, a, b in rails: M.box((a, y - 0.006, z - d / 2), (b, 0.09, z + d / 2), 0.007, OAK_)
@tile('timber_frame', 3.4, 3.0, [(1.05, 2.35, 0.95)])
def t32(M, w, h):
    q = (1.1, 1.02, 2.3, 2.22); fill(M, w, h, [q], 0.0, 0.16, W('#d9d0bb', 0.93)); beams(M, w, h, [(0, 0.2), (w, 0.2), (1.02, 0.14), (2.38, 0.14)], [(0.11, 0.22, 0, w), (0.95, 0.14, 0, w), (2.3, 0.14, 0, w), (h - 0.05, 0.1, 0, w)])
    for a, b in (((0.12, 0.24), (0.94, 0.86)), ((w - 0.12, 0.24), (w - 0.94, 0.86))): strut(M, a, b, 0.13, -0.02, 0.09, OAK_)
    [M.box((x - 0.05, -0.02, 0.2), (x + 0.05, 0.09, 0.9), 0.006, OAK_) for x in (1.45, 1.95)]; leaded(M, 1.1, 1.02, 1.7, 2.22, 0.07, 4, 6); leaded(M, 1.7, 1.02, 2.3, 2.22, 0.07, 4, 6); M.box((0.98, -0.1, 0.93), (2.42, 0.06, 1.02), 0.012, OAK_)
    [M.sphere(0.02, 6, (x, -0.034, z), mat=OAK_) for x in (0, w, 1.02, 2.38) for z in (0.95, 2.3)]
@tile('timber_brace', 3.4, 3.0)
def t33(M, w, h):
    q = (1.35, 1.12, 2.05, 2.16); fill(M, w, h, [q], 0.0, 0.16, W('#d9d0bb', 0.93)); beams(M, w, h, [(0, 0.2), (w, 0.2), (1.27, 0.13), (2.13, 0.13)], [(0.11, 0.22, 0, w), (1.05, 0.13, 1.2, 2.2), (2.24, 0.13, 0, w), (h - 0.05, 0.1, 0, w)])
    for s_, o in ((1, 0), (-1, w)):                         # big curved braces from the foot of the posts up to the rail
        P = np.array([(0.10 + 1.06 * t, 0.24 + 1.92 * (t ** 0.62)) for t in np.linspace(0.004, 1, 14)]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([-d[:, 1], d[:, 0]], -1) * 0.078; L, R_ = P + nn, P - nn; Q = np.concatenate([R_, L[::-1]]); Q[:, 0] = o + s_ * Q[:, 0]; M.prism([tuple(v) for v in (Q if s_ > 0 else Q[::-1])], 0.11, 'y', (0, -0.02, 0), OAK_, 0.0)
    [M.box((x - 0.045, -0.02, 0.2), (x + 0.045, 0.09, 1.0), 0.006, OAK_) for x in (1.7,)]; [M.box((x - 0.045, -0.02, 2.3), (x + 0.045, 0.09, h - 0.08), 0.006, OAK_) for x in (0.6, 1.7, 2.8)]; leaded(M, *q, 0.07, 4, 5)
@tile('stone_sash', 3.2, 3.5, [(0.85, 2.35, 0.72)])
def t34(M, w, h):
    q = (1.02, 0.8, 2.18, 2.82); fill(M, w, h, [q], 0.0, 0.2, W('#b9ad95', 0.86)); a = 0.15
    for b, c in (((q[0] - a, q[1]), (q[0], q[3] + a)), ((q[2], q[1]), (q[2] + a, q[3] + a)), ((q[0], q[3]), (q[2], q[3] + a))): M.box((b[0], -0.045, b[1]), (c[0], 0.12, c[1]), 0.014, LIME); M.box((b[0] + 0.035, -0.06, b[1]), (c[0] - 0.035, 0.05, c[1] - 0.03), 0.01, LIME) if c[1] - b[1] > 1 else None
    M.box((q[0] - 0.26, -0.2, q[3] + 0.23), (q[2] + 0.26, 0.05, q[3] + 0.31), 0.02, LIME); M.box((q[0] - 0.2, -0.13, q[3] + a), (q[2] + 0.2, 0.05, q[3] + 0.24), 0.016, LIME); [M.prism([(0, 0), (0.11, 0), (0.09, -0.26), (0.02, -0.26)], 0.12, 'y', (x, -0.13, q[3] + 0.16), LIME, 0.008) for x in (q[0] - 0.22, q[2] + 0.11)]
    M.box((q[0] - 0.2, -0.11, 0.69), (q[2] + 0.2, 0.14, 0.81), 0.016, LIME); sash(M, *q, 0.1, WHITE, (3, 2), fw=0.05); M.box((0, -0.05, h - 0.16), (w, 0.03, h - 0.02), 0.012, LIME)
@tile('brick_bay', 3.8, 3.3, [(0.6, 3.2, 0.62)])
def t35(M, w, h):
    q = (0.68, 0.7, 3.12, 2.62); b = red(); bricks(M, w, h, [q], b, 16, 44); fill(M, w, h, [q], 0.012, 0.25, MORT); ST_ = T('#c0b293', 0.8, 'stone', 0.05)
    M.box((0.5, -0.14, 0.58), (3.3, 0.2, 0.71), 0.018, ST_); M.box((0.5, -0.12, 2.62), (3.3, 0.2, 2.92), 0.014, ST_); M.box((0.44, -0.19, 2.92), (3.36, 0.1, 3.0), 0.02, ST_)
    for x, d in ((0.6, 0.2), (1.36, 0.17), (2.44, 0.17), (3.2, 0.2)): M.box((x - d / 2, -0.09, 0.7), (x + d / 2, 0.22, 2.62), 0.02, ST_); M.box((x - d / 2 - 0.03, -0.12, 2.42), (x + d / 2 + 0.03, 0.1, 2.52), 0.012, ST_)
    for a, c, n in ((0.7, 1.275, 1), (1.445, 2.355, 2), (2.525, 3.1, 1)): sash(M, a, 0.71, c, 2.62, 0.12, WHITE, (n, 1), fw=0.045)
    for k in range(5): z = k * h / 5 + 0.02; l = 0.34 if k % 2 else 0.22; M.box((-l, -0.02, z), (l, 0.05, z + h / 5 - 0.04), 0.012, ST_); M.box((w - l, -0.02, z), (w + l, 0.05, z + h / 5 - 0.04), 0.012, ST_)
def gothic(cx, a, zs, n=9, k=1.0): R = 2 * a * k; c = R - a; f = math.acos(c / R); r_ = [(cx - c + R * math.cos(t), zs + R * math.sin(t)) for t in np.linspace(0, f, n)]; return r_ + [(2 * cx - x, z) for x, z in r_[::-1][1:]]      # pointed arch from the right springer over the tip to the left one
def rib(M, P, r, y, m, n=6): M.tube([(x, y, z) for x, z in P], r, n, m)
@tile('stone_lancet', 3.4, 4.8, [(0.8, 2.6, 0.95)])
def t36(M, w, h):
    cx, a, z0, zs = 1.7, 0.84, 1.05, 2.75; A = gothic(cx, a, zs, 12); s_ = W('#a89c84', 0.88); d = T('#b5a88e', 0.82, 'stone', 0.05); fill(M, w, h, [(cx - a, z0, cx + a, h - 0.2)], 0.0, 0.3, s_); M.prism(A + [(cx - a, h - 0.19), (cx + a, h - 0.19)], 0.3, 'y', (0, 0, 0), s_)
    for r_, y, e in ((0.05, -0.03, 0.10), (0.04, 0.05, 0.03), (0.035, 0.12, -0.02)): P = [(cx + a + e, z0 + 0.05)] + [(cx + (x - cx) * (1 + e / a), z + e * 0.9) for x, z in A] + [(cx - a - e, z0 + 0.05)]; rib(M, P, r_, y, d)
    M.prism([(cx - a - 0.2, z0 + 0.02), (cx + a + 0.2, z0 + 0.02), (cx + a + 0.16, z0 - 0.12), (cx - a - 0.16, z0 - 0.12)], 0.3, 'y', (0, -0.14, 0), d, 0.012); M.quad((cx - a, 0.24, z0), (cx + a, 0.24, z0), (cx + a, 0.24, h - 0.4), (cx - a, 0.24, h - 0.4), GLASS)
    rib(M, [(cx, z0), (cx, zs + 0.25)], 0.045, 0.17, d)
    for s in (-1, 1): B = gothic(cx + s * a / 2, a / 2 - 0.02, zs - 0.12, 8); rib(M, B, 0.035, 0.17, d); [M.box((cx + s * (a / 2 + q) - 0.006, 0.2, z0), (cx + s * (a / 2 + q) + 0.006, 0.225, zs + 0.2), 0, LEAD) for q in (-0.2, 0, 0.2)]
    o = (cx, zs + 0.72); [rib(M, [(o[0] + 0.21 * math.cos(q) + 0.15 * math.cos(t), o[1] + 0.21 * math.sin(q) + 0.15 * math.sin(t)) for t in np.linspace(q - 2.0, q + 2.0, 9)], 0.028, 0.17, d) for q in (math.pi / 4 + k * math.pi / 2 for k in range(4))]; rib(M, [(o[0] + 0.37 * math.cos(t), o[1] + 0.37 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 22)], 0.03, 0.16, d); [M.box((cx - a, 0.2, z - 0.006), (cx + a, 0.225, z + 0.006), 0, LEAD) for z in np.arange(z0 + 0.3, zs, 0.32)]
    for x in (0, w):                                        # buttress with two weathered steps
        for dd, y_, zb, zt in ((0.26, -0.42, 0, 1.6), (0.22, -0.30, 1.6, 3.4), (0.17, -0.18, 3.4, h)): M.box((x - dd, y_, zb), (x + dd, 0.1, zt - 0.14), 0.014, s_); M.add([(x - dd, y_, zt - 0.14), (x + dd, y_, zt - 0.14), (x + dd, 0.0, zt + 0.02), (x - dd, 0.0, zt + 0.02)], [(0, 1, 2, 3)], False, d)
    M.box((0, -0.07, h - 0.19), (w, 0.1, h - 0.06), 0.014, d)
@tile('cottage_case', 3.0, 2.7, [(0.85, 2.15, 0.82)])
def t37(M, w, h):
    q = (0.95, 0.88, 2.05, 1.98); fill(M, w, h, [q], 0.0, 0.25, W('#a39b87', 0.9)); M.box((0.76, -0.04, 1.97), (2.24, 0.14, 2.17), 0.02, TIM); M.box((0.82, -0.11, 0.78), (2.18, 0.16, 0.885), 0.018, T('#8f897b', 0.85, 'stone')); c = T('#dcd8cb', 0.55, 'grain')
    for a, b in ((0.95, 1.5), (1.5, 2.05)): frame(M, a, 0.89, b, 1.97, 0.13, c, 2, 3, 0.05, 0.018)
    M.tube([(1.44, 0.07, 1.4), (1.44, 0.06, 1.52)], 0.01, 6, STEEL)
@tile('trailer', 3.6, 2.7, [(1.1, 2.5, 0.97)])
def t38(M, w, h):
    q = (1.15, 1.05, 2.45, 1.98); fill(M, w, h, [q], 0.0, 0.1, W('#c9ccc8', 0.45)); M.box((0, -0.012, 0.66), (w, 0.02, 0.84), 0.004, T('#7d4a2f', 0.5, 'paintworn')); M.box((0, -0.01, 0.60), (w, 0.02, 0.63), 0.003, T('#c79a4a', 0.5, 'paintworn')); M.box((0, -0.03, 0.0), (w, 0.03, 0.09), 0.005, ALU); M.box((0, -0.035, h - 0.09), (w, 0.03, h), 0.008, ALU)
    [M.box((a, -0.02, b), (c, 0.05, e), 0.006, ALU) for a, b, c, e in ((1.08, 0.98, 1.15, 2.05), (2.45, 0.98, 2.52, 2.05), (1.15, 0.98, 2.45, 1.05), (1.15, 1.98, 2.45, 2.05))]; frame(M, *q, 0.02, ALU, 1, 1, 0.045, xs=[1.8], zs=[1.36]); M.add([(1.0, -0.34, 1.86), (2.6, -0.34, 1.86), (2.6, 0.0, 2.16), (1.0, 0.0, 2.16)], [(0, 1, 2, 3)], False, T('#b9b4a4', 0.55, 'paintworn')); M.box((1.0, -0.35, 1.80), (2.6, -0.33, 1.865), 0.003, T('#7d4a2f', 0.5, 'paintworn')); [M.box((x - 0.05, -0.352, 1.80), (x + 0.05, -0.351, 1.865), 0, T('#e2ddcf', 0.5)) for x in np.arange(1.1, 2.6, 0.2)]; [M.box((x - 0.012, -0.02, 0.05), (x + 0.012, 0.01, h - 0.05), 0.003, ALU) for x in (0, 1.2 * 3)]
@tile('adobe_vigas', 3.6, 3.2, [(1.15, 2.45, 0.86), (0.5, 0.7, 2.7), (1.7, 1.9, 2.7), (2.9, 3.1, 2.7)])
def t39(M, w, h):
    q = (1.25, 0.95, 2.35, 2.05); a = W('#c79a6e', 0.95); n = 7                       # walls half a metre thick, all edges rounded off by hand
    fill(M, w, h, [(q[0] - 0.12, q[1] - 0.12, q[2] + 0.12, q[3] + 0.12)], 0.0, 0.1, a)
    for k in range(n):
        t0_, t1_ = math.pi / 2 * k / n, math.pi / 2 * (k + 1) / n; e0, e1 = 0.12 * (1 - math.sin(t0_)), 0.12 * (1 - math.sin(t1_)); y0, y1 = 0.12 * (1 - math.cos(t0_)), 0.12 * (1 - math.cos(t1_)); P = lambda e, y: [(q[0] - e, y, q[1] - e), (q[2] + e, y, q[1] - e), (q[2] + e, y, q[3] + e), (q[0] - e, y, q[3] + e)]; A, B = P(e0, y0), P(e1, y1); [M.quad(A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i], a) for i in range(4)]
    A, B = P(0, 0.12), P(0, 0.4); [M.quad(A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i], a) for i in range(4)]; M.box((q[0] - 0.2, -0.012, q[3] - 0.01), (q[2] + 0.2, 0.36, q[3] + 0.19), 0.02, TIM); frame(M, q[0], q[1], q[2], q[3], 0.34, T('#3f6a68', 0.6, 'grain'), 2, 2, 0.06, 0.035)
    for x in (0.6, 1.8, 3.0): M.lathe([(0.0, 0.32), (0.075, 0.32), (0.09, 0.30), (0.09, -0.1)], 14, 'y', (x, 0.0, 2.82), TIM) if False else M.cyl(0.09, 0.42, 14, (x, -0.32, 2.82), 'y', mat=TIM, bevel=0.012)
@tile('motel_walk', 4.2, 2.9, [(1.72, 3.78, 0.86), (2.35, 3.15, 0.31)])
def t40(M, w, h):
    d, q = (0.42, 0.0, 1.32, 2.12), (1.75, 0.92, 3.75, 2.12); fill(M, w, h, [d, q], 0.0, 0.16, W('#cdbb9c', 0.92)); c = T('#2f7d7c', 0.5, 'paintworn'); M.box((0.34, -0.03, 0), (0.42, 0.12, 2.2), 0.008, ALU); M.box((1.32, -0.03, 0), (1.40, 0.12, 2.2), 0.008, ALU); M.box((0.34, -0.03, 2.12), (1.40, 0.12, 2.2), 0.008, ALU); door(M, 0.43, 0.02, 1.31, 2.11, 0.07, c, 2); M.box((0.78, 0.045, 1.62), (0.96, 0.07, 1.74), 0.004, T('#e8d9a8', 0.4))
    frame(M, *q, 0.08, ALU, 1, 1, 0.05, xs=[2.75]); M.box((1.68, -0.07, 0.86), (3.82, 0.1, 0.93), 0.01, ALU); a = T('#a5a294', 0.6, 'plastic'); M.box((2.3, -0.2, 0.32), (3.2, 0.1, 0.74), 0.02, a); [M.box((2.36, -0.212, 0.38 + i * 0.034), (3.0, -0.19, 0.396 + i * 0.034), 0.002, T('#54524c', 0.7)) for i in range(10)]; lamp(M, 1.56, 1.72, 0, '#8b7a4a')
@tile('breeze_block', 3.6, 3.3)
def t41(M, w, h):
    q = (0.36, 0.5, 3.24, 2.9); fill(M, w, h, [q], 0.0, 0.2, W('#c7b48f', 0.92)); s_ = T('#d2c4a6', 0.88, 'concrete', 0.05); nx, nz = 6, 5; dx, dz = (q[2] - q[0]) / nx, (q[3] - q[1]) / nz; M.quad((q[0], 0.32, q[1]), (q[2], 0.32, q[1]), (q[2], 0.32, q[3]), (q[0], 0.32, q[3]), GLASS)
    for i in range(nx):
        for j in range(nz):
            x0, z0 = q[0] + i * dx, q[1] + j * dz; cx, cz = x0 + dx / 2, z0 + dz / 2; e = 0.034
            for a, b in (((x0, z0), (x0 + e, z0 + dz)), ((x0 + dx - e, z0), (x0 + dx, z0 + dz)), ((x0, z0), (x0 + dx, z0 + e)), ((x0, z0 + dz - e), (x0 + dx, z0 + dz))): M.box((a[0] + 0.003, 0.0, a[1] + 0.003), (b[0] - 0.003, 0.22, b[1] - 0.003), 0.004, s_)
            [M.tube([(cx + sx * (dx / 2) + math.cos(t) * dx * 0.47, 0.1, cz + sz * (dz / 2) + math.sin(t) * dz * 0.47) for t in np.linspace(*((math.pi, 1.5 * math.pi) if (sx, sz) == (1, 1) else (1.5 * math.pi, 2 * math.pi) if (sx, sz) == (-1, 1) else (0, math.pi / 2) if (sx, sz) == (-1, -1) else (math.pi / 2, math.pi)), 5)], 0.026, 4, s_, False) for sx in (-1, 1) for sz in (-1, 1)]
    M.box((q[0] - 0.08, -0.05, q[3]), (q[2] + 0.08, 0.2, q[3] + 0.1), 0.012, WHITE); M.box((q[0] - 0.08, -0.05, q[1] - 0.1), (q[2] + 0.08, 0.2, q[1]), 0.012, WHITE)
@tile('casino_gold', 3.2, 3.7)
def t42(M, w, h):
    g = T('#a8823c', 0.3, 'galv'); M.quad((0, 0.06, 0), (w, 0.06, 0), (w, 0.06, 0.62), (0, 0.06, 0.62), Mat('#6b4d1c', 0.16, 0, 'smooth', 0.5)); M.quad((0, 0.05, 0.62), (w, 0.05, 0.62), (w, 0.05, h), (0, 0.05, h), Mat('#2a1c08', 0.05, 0, 'smooth', 1.0)); f_ = T('#e4ddcc', 0.5, 'smooth')
    for x in (0, w): M.box((x - 0.13, -0.34, 0), (x + 0.13, 0.06, h), 0.03, f_)
    for x in (w / 3, 2 * w / 3): M.box((x - 0.022, -0.05, 0), (x + 0.022, 0.06, h), 0.005, g)
    for z in (0.02, 0.62): M.box((0, -0.045, z - 0.035), (w, 0.06, z + 0.035), 0.006, g)
@tile('pastel_balcony', 3.8, 3.1, [(0, 3.8, 2.98)])
def t43(M, w, h):
    q = (0.55, 0.05, 3.25, 2.32); fill(M, w, h, [q], 0.0, 0.2, W('#e0c9b4', 0.92)); frame(M, *q, 0.12, WHITE, 1, 1, 0.055, xs=[1.45, 2.35], mw=0.07); c = T('#c9d6cd', 0.5, 'paintworn'); M.box((0.1, -0.34, 0.0), (w - 0.1, 0.0, 0.13), 0.02, WHITE)
    for i in range(3):                                      # front of the balcony: three panels with round cut-outs
        x0 = 0.14 + i * (w - 0.28) / 3; x1 = x0 + (w - 0.28) / 3; M.box((x0 + 0.02, -0.33, 0.13), (x1 - 0.02, -0.28, 0.98), 0.02, c)
        for z in (0.36, 0.72): M.cyl(0.095, 0.012, 14, ((x0 + x1) / 2, -0.336, z), 'y', mat=T('#4a8f8c', 0.5)); [M.cyl(0.05, 0.012, 10, ((x0 + x1) / 2 + s_ * 0.34, -0.336, z), 'y', mat=T('#4a8f8c', 0.5)) for s_ in (-1, 1)]
    M.box((0.08, -0.36, 0.98), (w - 0.08, -0.26, 1.05), 0.02, WHITE); M.box((0, -0.05, h - 0.14), (w, 0.02, h - 0.04), 0.01, WHITE); lamp(M, 3.52, 1.72, 0, '#8d8b85')
# street level of the two cities
@tile('casino_front', 5.0, 5.4)
def t44(M, w, h):
    g = T('#b08a3e', 0.28, 'galv'); m = T('#4a1420', 0.35, 'stone', 0.1); W_ = W('#4c2028', 0.5); fill(M, w, h, [(0.42, 0.0, 4.58, 3.5)], 0.0, 0.3, W_)
    for x in (0.0, 4.6): M.box((x, -0.10, 0), (x + 0.4, 0.3, 3.62), 0.03, m); M.box((x + 0.04, -0.13, 0.0), (x + 0.36, 0.1, 0.26), 0.02, g); M.box((x + 0.04, -0.13, 3.36), (x + 0.36, 0.1, 3.62), 0.02, g)
    for i in range(4):
        x0 = 0.46 + i * 1.02; x1 = x0 + 1.0; frame(M, x0, 0.04, x1, 2.5, 0.28, g, 1, 1, 0.07); M.tube([(x0 + (0.82 if i % 2 == 0 else 0.18), 0.17, 0.7), (x0 + (0.82 if i % 2 == 0 else 0.18), 0.17, 1.75)], 0.022, 8, g); M.tube([(x0 + 0.5 + 0.22 * math.cos(t), 0.24, 1.45 + 0.22 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14)], 0.014, 5, g)
    frame(M, 0.46, 2.56, 4.54, 3.46, 0.26, g, 4, 1, 0.06, 0.05); M.box((0, -0.3, 3.62), (w, 0.1, 3.84), 0.03, g); M.box((0, -0.24, 3.84), (w, 0.1, 4.62), 0.01, m); M.box((0, -0.3, 4.62), (w, 0.1, 4.8), 0.03, g); bulb = T('#fff0c0', 0.25)
    [M.sphere(0.055, 8, (0.125 + i * 0.25, -0.33, z), mat=bulb) for i in range(20) for z in (3.73, 4.71)]
    for i in range(5): x = 0.5 + i; [M.prism([(x + r_ * math.sin(a) , 4.23 + r_ * math.cos(a)) for a, r_ in [(k * math.pi / 8, 0.27 if k % 2 == 0 else 0.10) for k in range(16)]][::-1], 0.03, 'y', (0, -0.27, 0), g, 0.0)]
    for j in range(3): M.box((0, -0.03, 4.86 + j * 0.18), (w, 0.05, 4.94 + j * 0.18), 0.01, g)
@tile('stone_arcade', 4.0, 4.6)
def t45(M, w, h):
    cx, r, zs = 2.0, 1.42, 2.35; s_ = W('#b3a78e', 0.86); arc = [(cx + math.cos(t) * r, zs + math.sin(t) * r) for t in np.linspace(0, math.pi, 22)]; fill(M, w, h, [(cx - r, 0, cx + r, h - 0.3)], 0.0, 0.62, s_); M.prism(arc + [(cx - r, h - 0.29), (cx + r, h - 0.29)], 0.62, 'y', (0, 0, 0), s_); d = T('#bcb095', 0.8, 'stone', 0.05)
    for i in range(11): t0_, t1_ = math.pi * i / 11 + 0.01, math.pi * (i + 1) / 11 - 0.01; f = lambda t, R: (cx + math.cos(t) * R, zs + math.sin(t) * R); M.prism([f(t0_, r), f(t0_, r + (0.40 if i == 5 else 0.3)), f(t1_, r + (0.40 if i == 5 else 0.3)), f(t1_, r)], 0.3, 'y', (0, -0.07 if i == 5 else -0.035, 0), d, 0.014)
    for x in (cx - r - 0.29, cx + r + 0.29): M.box((x - 0.36, -0.08, 0), (x + 0.36, 0.3, 0.34), 0.03, d); M.box((x - 0.33, -0.08, zs - 0.14), (x + 0.33, 0.4, zs + 0.06), 0.03, d)
    M.box((0, -0.12, h - 0.3), (w, 0.1, h - 0.14), 0.03, d); k_ = T('#22352c', 0.45, 'grain'); y = 0.95; M.box((cx - r, y - 0.02, 0), (cx + r, y + 0.1, 0.55), 0.01, k_); frame(M, cx - r, 0.55, cx + 0.42, 2.45, y, k_, 2, 1, 0.07, 0.05, zs=[2.0]); frame(M, cx + 0.42, 0.02, cx + r, 2.45, y, k_, 1, 1, 0.1, zs=[0.7]); M.box((cx - r, y - 0.1, 2.45), (cx + r, y + 0.1, 2.95), 0.02, k_); M.box((cx - r, y, 2.95), (cx + r, y + 0.1, h - 0.3), 0, T('#8f8670', 0.9, 'concrete'))
@tile('georgian_door', 3.2, 3.8)
def t46(M, w, h):
    cx = 1.6; a = 0.54; fill(M, w, h, [(cx - a, 0, cx + a, 3.02)], 0.0, 0.3, W('#b9ad95', 0.86)); d = T('#1f3b34', 0.32, 'paintworn'); M.prism([(cx + math.cos(t) * a, 2.42 + math.sin(t) * a) for t in np.linspace(0, math.pi, 18)] + [(cx - a, 3.03), (cx + a, 3.03)], 0.3, 'y', (0, 0, 0), LIME)
    for s_ in (-1, 1): x = cx + s_ * (a + 0.16); M.lathe([(0.12, 0.2), (0.105, 0.34), (0.10, 0.4), (0.088, 2.34), (0.11, 2.4), (0.13, 2.46), (0.13, 2.52)], 16, at=(x, -0.12, 0), mat=LIME); M.box((x - 0.15, -0.27, 0.0), (x + 0.15, 0.05, 0.2), 0.012, LIME); M.box((x - 0.15, -0.27, 2.52), (x + 0.15, 0.05, 3.06), 0.012, LIME)
    M.box((cx - a - 0.42, -0.34, 3.06), (cx + a + 0.42, 0.1, 3.18), 0.02, LIME); M.prism([(cx - a - 0.42, 3.18), (cx + a + 0.42, 3.18), (cx, 3.56)], 0.36, 'y', (0, -0.3, 0), LIME, 0.012); door(M, cx - a + 0.05, 0.16, cx + a - 0.05, 2.36, 0.16, d, 3, False, T('#b08d3e', 0.3)); M.box((cx - a, 0.12, 2.36), (cx + a, 0.3, 2.43), 0.01, WHITE); M.prism([(cx + math.cos(t) * a * 0.98, 2.43 + math.sin(t) * a * 0.98) for t in np.linspace(0, math.pi, 18)], 0.01, 'y', (0, 0.2, 0), GLASS)
    [M.tube([(cx, 0.18, 2.44), (cx + math.cos(t) * a, 0.18, 2.44 + math.sin(t) * a)], 0.012, 5, WHITE) for t in np.linspace(0, math.pi, 8)]; M.tube([(cx + math.cos(t) * a * 0.5, 0.18, 2.44 + math.sin(t) * a * 0.5) for t in np.linspace(0, math.pi, 12)], 0.012, 5, WHITE); M.box((cx - 0.8, -0.3, 0), (cx + 0.8, 0.16, 0.15), 0.014, T('#a89f8d', 0.85, 'stone')); M.box((cx - a, 0.05, 0.12), (cx + a, 0.3, 0.17), 0.006, T('#a89f8d', 0.85, 'stone'))
    M.box((0, -0.05, h - 0.18), (w, 0.03, h - 0.04), 0.012, LIME); [M.tube([(x, -0.36, 0.0), (x, -0.36, 1.0)], 0.012, 5, STEEL) for x in (0.12, 0.27, 0.42, 0.57, w - 0.57, w - 0.42, w - 0.27, w - 0.12)]; [M.tube([(x0, -0.36, 0.93), (x1, -0.36, 0.93)], 0.016, 5, STEEL) for x0, x1 in ((0, 0.6), (w - 0.6, w))]; lamp(M, 0.52, 2.0)
@tile('adobe_store', 4.6, 4.0, [(0.3, 4.3, 2.95)])
def t47(M, w, h):
    q, d = (0.42, 0.72, 2.62, 2.72), (3.0, 0.0, 4.1, 2.72); a = W('#c79a6e', 0.95); fill(M, w, h, [q, d], 0.0, 0.42, a); M.box((0.2, -0.05, 2.72), (4.34, 0.42, 3.0), 0.03, TIM); c = T('#7a3b26', 0.55, 'grain'); frame(M, *q, 0.26, c, 2, 1, 0.075, 0.05, zs=[2.2]); M.box((0.3, -0.06, 0.6), (2.74, 0.4, 0.73), 0.03, TIM); door(M, 3.03, 0.03, 3.54, 2.7, 0.24, c, 3, True); door(M, 3.56, 0.03, 4.07, 2.7, 0.24, c, 3, True)
    [M.cyl(0.085, 0.4, 14, (x, -0.30, 3.5), 'y', mat=TIM, bevel=0.012) for x in (0.46, 1.38, 2.30, 3.22, 4.14)]; lamp(M, 2.81, 1.95, 0, '#2a2018')

# ------------------------------------------------------------ materials with wrapping noise
def pnoise(N, K, w, h, sx, sz, det=5.0, ro=0.55, seed=0.0):
    pos = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); K.new(pos.outputs['Position'], sp.inputs[0])
    def m(op, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        if hasattr(a, 'node'): K.new(a, n.inputs[0])
        else: n.inputs[0].default_value = a
        if b is not None: n.inputs[1].default_value = b
        return n.outputs[0]
    a1 = m('MULTIPLY', sp.outputs[0], 2 * math.pi / w); a2 = m('MULTIPLY', sp.outputs[2], 2 * math.pi / h); r1 = w * sx / (2 * math.pi); r2 = h * sz / (2 * math.pi); cb = N.new('ShaderNodeCombineXYZ')
    K.new(m('MULTIPLY_ADD', m('COSINE', a1), r1), cb.inputs[0]); K.new(m('MULTIPLY', m('SINE', a1), r1), cb.inputs[1]); K.new(m('MULTIPLY', m('COSINE', a2), r2), cb.inputs[2])
    for l in list(K):
        pass
    t = N.new('ShaderNodeTexNoise'); t.noise_dimensions = '4D'; t.inputs['Scale'].default_value = 1; t.inputs['Detail'].default_value = det; t.inputs['Roughness'].default_value = ro; K.new(cb.outputs[0], t.inputs['Vector']); w4 = N.new('ShaderNodeMath'); w4.operation = 'MULTIPLY_ADD'; K.new(m('SINE', a2), w4.inputs[0]); w4.inputs[1].default_value = r2; w4.inputs[2].default_value = 13.7 + seed; K.new(w4.outputs[0], t.inputs['W']); return t.outputs[0]
SPEC = {'planks': (2.2, 48, 0.17, 0.0008, 0.08), 'brick': (26, 26, 0.55, 0.0025, 0.1), 'concrete': (9, 7, 0.13, 0.0012, 0.06), 'stone': (8, 12, 0.2, 0.0018, 0.07), 'grain': (30, 2.2, 0.28, 0.0008, 0.08), 'galv': (3, 1.2, 0.22, 0.0003, 0.16), 'paintworn': (5, 5, 0.35, 0.0006, 0.2), 'smooth': (2, 2, 0.08, 0, 0.05), 'plastic': (4, 4, 0.12, 0, 0.05), 'rubber': (8, 8, 0.2, 0.001, 0.05)}
def layer_mat(layer, w, h):
    sx, sz, amt, bump, rv = SPEC.get(layer, SPEC['smooth'])
    def build(N, K, alb, rgh, nrm, prm):
        n1 = pnoise(N, K, w, h, sx, sz); n2 = pnoise(N, K, w, h, 1.1, 1.1, 3, seed=5)
        mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.3; mr.inputs[2].default_value = 0.7; mr.inputs[3].default_value = 1 - amt; mr.inputs[4].default_value = 1 + amt * 0.8; K.new(n1, mr.inputs[0]); mr2 = N.new('ShaderNodeMapRange'); mr2.inputs[1].default_value = 0.3; mr2.inputs[2].default_value = 0.7; mr2.inputs[3].default_value = 0.95; mr2.inputs[4].default_value = 1.04; K.new(n2, mr2.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K.new(mr.outputs[0], mu.inputs[0]); K.new(mr2.outputs[0], mu.inputs[1])
        sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; K.new(alb, sc.inputs[0]); K.new(mu.outputs[0], sc.inputs['Scale']); ra = N.new('ShaderNodeMath'); ra.operation = 'MULTIPLY_ADD'; K.new(n1, ra.inputs[0]); ra.inputs[1].default_value = rv * 2; K.new(rgh, ra.inputs[2]); rs = N.new('ShaderNodeMath'); rs.operation = 'SUBTRACT'; K.new(ra.outputs[0], rs.inputs[0]); rs.inputs[1].default_value = rv
        if bump:
            bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = bump * 6; bp.inputs['Strength'].default_value = 0.55; K.new(n1, bp.inputs['Height']); nrm = bp.outputs[0]
        return sc.outputs[0], rs.outputs[0], nrm
    return baker.material('F_' + layer, build)
def tilenoise(res, beta, seed, stretch=1.0):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(res)[:, None] * stretch; g = np.fft.fftfreq(res)[None]; k = np.sqrt(f * f + g * g); k[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.standard_normal((res, res))) * k ** (-beta)).real; a -= a.mean(); return a / a.std()

def lift(M, step=0.0016):
    """Where two parts lie in the same plane the rays start inside both and the spot bakes black: raise the smaller one by a hair."""
    import unfight as UF
    V = M.verts(); I = np.array([(f[0], f[k], f[k + 1]) for f in M.f for k in range(1, len(f) - 1)]); g = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); N = np.zeros_like(V); [np.add.at(N, I[:, k], g) for k in range(3)]; P, n = UF.settle(V, N, I, step, 4e-5); M.v = [P]; return n
def bake(i, t, res=RES, aa=20):
    baker.reset(); w, h = t['w'], t['h']; M = Mesh(); M._rng = np.random.default_rng(100 + i); t['fn'](M, w, h); full = Mesh()
    for dx in (-w, 0, w):
        for dz in (-h, 0, h) if i < 22 or 31 < i < 44 else (0,): full.merge(M, t=(dx, 0, dz))
    lifted = lift(full); o = to_blender(full, 'tile'); used = sorted({m.layer for m in full.mat}); slot = {}
    for l in used: o.data.materials.append(layer_mat(LAYERS[l], w, h)); slot[l] = len(slot)
    o.data.polygons.foreach_set('material_index', np.array([slot[m.layer] for m in full.mat], 'i'))
    baker.ortho(w, h, res); baker.ao_dist(0.5); out = []
    for c in range(4): baker.channel(c); out.append(baker.shoot((10, 10, 9, 1)[c]))
    return out
# what the trim is made of, seen close: photographed grain, stains and wear (photo, metres, contrast, hue variation)
TRIM = {'stone': ('sandstone_blocks_04', 3.0, 1.5, 0.6), 'concrete': ('dirty_concrete', 3.0, 0.8, 0.5), 'grain': ('weathered_planks', 2.0, 0.42, 0.4), 'galv': ('metal_plate_02', 2.0, 0.6, 0.4), 'paintworn': ('green_metal_rust', 1.0, 0.9, 0.8), 'smooth': ('blue_metal_plate', 2.5, 0.45, 0.3), 'rubber': ('clean_asphalt', 2.1, 1.5, 0.3), 'planks': ('weathered_planks', 2.0, 0.6, 0.5)}
_tr = {}
def trim_photo(lay, w, h, res):
    import photo as P
    if lay not in TRIM: return np.ones((res, res, 3))
    n, m, amp, chroma = TRIM[lay]
    if lay not in _tr: a = P.load(n, 1024); _tr[lay] = P.ratio(P.even(a['alb'], 0.5), chroma, amp, 1.0)
    nx, nz = max(1, round(w / m)), max(1, round(h / m)); q = _tr[lay]; ix = ((np.arange(res) + 0.5) / res * nx % 1 * 1024).astype(int); iz = ((np.arange(res) + 0.5) / res * nz % 1 * 1024).astype(int); return ndi.gaussian_filter(q, (nz * 0.35, nx * 0.35, 0), mode='wrap')[iz][:, ix]
def post(i, t, out, res=RES):
    """A.rgb: walls as a ratio to the plain wall colour (0.5 = clean), trim and glass as their own colour; A.a mask."""
    w, h = t['w'], t['h']; alb, nr, orm, ext = out; n = nr * 2 - 1; n = np.stack([n[..., 0], n[..., 2], -n[..., 1]], -1); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); n[..., 2] = np.maximum(n[..., 2], 0.25); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    ao, ro, mk = ndi.gaussian_filter(orm[..., 0], 0.9, mode='wrap'), orm[..., 1], np.clip(orm[..., 2], 0, 1); ao = np.clip(ao, 0, 1); lid = np.rint(ext[..., 2] * 32).astype(int); wl = mk < 0.25; tr = (mk >= 0.25) & (mk < 0.75)
    if wl.any(): open_ = wl & (ao > 0.8); base = np.median(alb[open_ if open_.sum() > 500 else wl], 0); k = np.clip(1 - (mk - 0.12) / 0.26, 0, 1)[..., None]; alb = alb * (1 - k) + np.clip(alb / np.maximum(base, 1e-3) * 0.5, 0, 0.95) * k
    for l in np.unique(lid[tr]) if tr.any() else ():
        if 0 <= l < 16: r = trim_photo(LAYERS[l], w, h, res); m = (tr & (lid == l))[..., None]; alb = np.where(m, alb * r, alb); ro = np.where(m[..., 0], ro - 0.18 * (r.mean(-1) - 1), ro)
    # weathering: run-off below ledges, strongest at the ends of a sill; soot in recesses
    g = np.zeros((res, res)); xx = (np.arange(res) + 0.5) / res * w; zz = h - (np.arange(res) + 0.5) / res * h; st = np.clip(0.45 + 0.55 * tilenoise(res, 1.1, 7 + i, 0.05).T, 0, 1.7); wob = 0.02 * tilenoise(res, 2.0, 70 + i)
    for a, b, z in t['drips']:
        inx = np.clip(np.minimum(xx - a, b - xx) / 0.05, 0, 1); below = (z - zz) % h if i < 22 or 31 < i < 44 else np.where(z > zz, z - zz, 99); g += inx[None] * np.exp(-below / 0.75)[:, None] * st
        if b - a < w - 0.2:
            for e, sg_ in ((a, 1), (b, -1)): d = (xx[None] - e - sg_ * 0.035 + wob); g += np.exp(-(d / 0.045) ** 2) * np.exp(-below / 0.95)[:, None] * 0.95 * (0.5 + 0.5 * st)
    wall = mk < 0.75; dirt = np.clip(0.42 * g + 0.10 * np.clip(tilenoise(res, 1.6, 40 + i), 0, 3), 0, 0.72) * wall; alb = alb * (1 - dirt[..., None] * np.array([0.78, 0.82, 0.88])) * (0.36 + 0.64 * ao[..., None] ** 0.85); ro = np.clip(ro + dirt * 0.2, 0.03, 1)
    A = np.dstack([to_srgb(alb), mk]); B = np.dstack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, ro, ao]); return A, B
if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'facades'); os.makedirs(out, exist_ok=True); sel = [int(a) for a in sys.argv[1:]] or range(len(TILES)); t0 = time.time()
    for i in sel:
        raw = f'{out}/rawp{i:02d}.npz'
        if not os.path.exists(raw) or '--fresh' in os.environ.get('FAC', ''): np.savez_compressed(raw, *[x.astype('f2') for x in bake(i, TILES[i])])
        z = np.load(raw); A, B = post(i, TILES[i], [z[k].astype('f8') for k in z.files]); q = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8'); Image.fromarray(q(A), 'RGBA').save(f'{out}/A{i:02d}.png'); Image.fromarray(q(B), 'RGBA').save(f'{out}/B{i:02d}.png'); print('TILE', i, TILES[i]['name'], round(time.time() - t0, 1), flush=True)
