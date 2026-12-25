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

def bake(i, t, res=RES, aa=20):
    baker.reset(); w, h = t['w'], t['h']; M = Mesh(); M._rng = np.random.default_rng(100 + i); t['fn'](M, w, h); full = Mesh()
    for dx in (-w, 0, w):
        for dz in (-h, 0, h) if i < 22 else (0,): full.merge(M, t=(dx, 0, dz))
    o = to_blender(full, 'tile'); used = sorted({m.layer for m in full.mat}); slot = {}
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
        inx = np.clip(np.minimum(xx - a, b - xx) / 0.05, 0, 1); below = (z - zz) % h if i < 22 else np.where(z > zz, z - zz, 99); g += inx[None] * np.exp(-below / 0.75)[:, None] * st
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
