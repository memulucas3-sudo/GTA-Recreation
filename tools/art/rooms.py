"""Sixteen furnished rooms seen through a window, for shop fronts, homes and offices: python3 rooms.py [n...] | pack
Each picture is taken so that the window plane fills it and the far wall takes 0.46 of it; the facade shader maps it back onto a box."""
import sys, os, math, random
OUT = '/home/user/saltline/build/rooms/'; FAR = 0.46; NAMES = ['grocer', 'clothes', 'cafe', 'records', 'bar', 'pharmacy', 'barber', 'lobby', 'living', 'kitchen', 'bedroom', 'study', 'office', 'dining', 'builders', 'library']
def lin(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def build(n):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(n * 17 + 3); W, H = 4.0, 3.0; shop = n < 8; D = 7.0 if shop else 4.6; G = {}; mats = {}
    def mat(col, rough=0.6, metal=0.0, em=0.0):
        k = (col, rough, metal, em)
        if k not in mats:
            m = bpy.data.materials.new(str(len(mats))); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
            if em: b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = em
            mats[k] = m; G[k] = ([], [])
        return k
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    # x -2..2, y = depth into the room, z up; boxes are given by centre x, centre y, bottom z, width, depth, height
    def box(x, y, z, w, d, h, m, rot=0.0, tap=1.0):
        V, P = G[m]; o = len(V); c, s = math.cos(rot), math.sin(rot)
        for zz, t in ((0, 1.0), (h, tap)):
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): u, v = a * w / 2 * t, b * d / 2 * t; V.append((x + u * c - v * s, y + u * s + v * c, z + zz))
        P += [tuple(o + i for i in f) for f in F]
    def cyl(x, y, z, r, h, m, r2=None, seg=14):
        V, P = G[m]; o = len(V); r2 = r if r2 is None else r2
        for zz, q in ((0, r), (h, r2)): V += [(x + q * math.cos(2 * math.pi * i / seg), y + q * math.sin(2 * math.pi * i / seg), z + zz) for i in range(seg)]
        P += [(o + i, o + (i + 1) % seg, o + seg + (i + 1) % seg, o + seg + i) for i in range(seg)] + [tuple(o + seg - 1 - i for i in range(seg)), tuple(o + seg + i for i in range(seg))]
    def ball(x, y, z, r, m, sz=1.0):
        V, P = G[m]; o = len(V); S, T = 10, 6
        for i in range(T + 1):
            a = math.pi * i / T
            for j in range(S): b = 2 * math.pi * j / S; V.append((x + r * math.sin(a) * math.cos(b), y + r * math.sin(a) * math.sin(b), z + r * sz * math.cos(a)))
        P += [(o + i * S + j, o + (i + 1) * S + j, o + (i + 1) * S + (j + 1) % S, o + i * S + (j + 1) % S) for i in range(T) for j in range(S)]
    def shell(wall, floor, ceil='#d9d6cc', dado=None, back=None):
        w = mat(wall, 0.85); f = mat(floor, 0.45); box(0, D / 2, -0.1, W + .2, D + .2, 0.1, f); box(0, D / 2, H, W + .2, D + .2, 0.1, mat(ceil, 0.9)); box(-W / 2 - .05, D / 2, 0, .1, D + .2, H, w); box(W / 2 + .05, D / 2, 0, .1, D + .2, H, w); box(0, D + .05, 0, W + .2, .1, H, mat(back, 0.85) if back else w)
        sk = mat('#cfc9bb', 0.6); box(-W / 2 + .02, D / 2, 0, .03, D, .12, sk); box(W / 2 - .02, D / 2, 0, .03, D, .12, sk); box(0, D - .02, 0, W, .03, .12, sk)
        if dado: d = mat(dado, 0.6); box(-W / 2 + .015, D / 2, 0, .03, D, 1.05, d); box(W / 2 - .015, D / 2, 0, .03, D, 1.05, d); box(0, D - .015, 0, W, .03, 1.05, d)
    def boards(cols): 
        for i in range(27): box(-W / 2 + (i + .5) * W / 27, D / 2, 0.0, W / 27 - .008, D, .006, mat(R.choice(cols), 0.4))
    def tiles(a, b, s=.4):
        for i in range(int(W / s)):
            for j in range(int(D / s) + 1): box(-W / 2 + (i + .5) * s, (j + .5) * s, 0, s - .01, s - .01, .006, mat(a if (i + j) % 2 else b, 0.25))
    GOODS = ['#b8452f', '#d9a441', '#3d6a7d', '#e2dccb', '#5c7a4a', '#8a3d52', '#d77f3e', '#2f4157', '#c9c2a8', '#74593f', '#9fb4a6', '#e0c06a']
    def goods(x0, x1, y, z, h, dep, kinds=('box', 'can', 'jar'), fill=0.93, along='x', cols=GOODS, face=1):
        x = x0
        while x < x1 - .04:
            k = R.choice(kinds); c = mat(R.choice(cols), 0.45); hh = h * R.uniform(.55, .92); w = R.uniform(.07, .17) if k == 'box' else R.uniform(.07, .10); run = R.randint(1, 4)
            for _ in range(run):
                if x + w > x1 or R.random() > fill: x += w * .6; break
                px, py = (x + w / 2, y) if along == 'x' else (y, x + w / 2)
                if k == 'box': box(px, py, z, w * .94 if along == 'x' else dep * .8, dep * .8 if along == 'x' else w * .94, hh, c)
                else: cyl(px, py, z, w * .44, hh * (.75 if k == 'can' else 1), c, None if k == 'can' else w * .22, 9)
                x += w
            x += R.uniform(0, .03)
    def shelf(x0, x1, y, dep, h, rows, frame='#6b5a45', side='x', kinds=('box', 'can', 'jar'), cols=GOODS, z0=.12, back=True):
        f = mat(frame, 0.55); L = x1 - x0; m = (x0 + x1) / 2
        def b(a, c, z, w, d, hh): box(a, c, z, w, d, hh, f) if side == 'x' else box(c, a, z, d, w, hh, f)
        for e in (x0, x1): b(e, y, 0, .04, dep, h)
        s = 1 if side == 'x' or y > 0 else -1
        if back: b(m, y + s * dep / 2, 0, L, .02, h)
        for i in range(rows + 1):
            z = z0 + (h - z0 - .03) * i / rows; b(m, y, z, L, dep, .03)
            if i < rows: goods(x0 + .04, x1 - .04, y, z + .03, (h - z0) / rows - .05, dep, kinds, along=side, cols=cols)
    def pend(x, y, z, col='#ffdca8', shade='#2c2c2c', r=.16, e=14): cyl(x, y, z + .16, .006, H - z - .16, mat('#222222')); cyl(x, y, z, r, .16, mat(shade, 0.4), .04); ball(x, y, z + .02, .055, mat(col, 0.5, 0, e))
    def strip(x, y, L, col='#fff4e0', e=9, side='y'): box(x, y, H - .07, .12 if side == 'y' else L, L if side == 'y' else .12, .05, mat(col, 0.5, 0, e))
    def frame(x, z, w, h, col, side=0, y=None, edge='#2b2622'):
        a, b = mat(edge, 0.4), mat(col, 0.6)
        if side == 0: box(x, D - .03, z, w, .04, h, a); box(x, D - .055, z + .04, w - .08, .02, h - .08, b); return lambda u, v, ww, hh, c: box(x + u, D - .068, z + v, ww, .01, hh, mat(c, 0.6))
        s = side; box(s * (W / 2 - .03), y, z, .04, w, h, a); box(s * (W / 2 - .055), y, z + .04, .02, w - .08, h - .08, b); return lambda u, v, ww, hh, c: box(s * (W / 2 - .068), y + u, z + v, .01, ww, hh, mat(c, 0.6))
    def art(x, z, w, h, side=0, y=None):
        g = frame(x, z, w, h, R.choice(['#e8e0cc', '#26364a', '#c7b48a', '#7d2f2a', '#dcd6c8']), side, y)
        for _ in range(R.randint(3, 6)): a, b = R.uniform(.15, .5) * w, R.uniform(.12, .4) * h; g(R.uniform(-.5, .5) * (w - a - .12), .06 + R.random() * (h - b - .12), a, b, R.choice(GOODS))
    def plant(x, y, s=1.0, pot='#b0673f'):
        cyl(x, y, 0, .13 * s, .3 * s, mat(pot, 0.7), .17 * s); g = [mat(c, 0.5) for c in ('#3f6b38', '#54803f', '#2f5230')]
        for i in range(26): a = R.uniform(0, 6.28); l = R.uniform(.12, .42) * s; ball(x + math.cos(a) * l, y + math.sin(a) * l * .8, .3 * s + R.uniform(.12, .95) * s, R.uniform(.06, .13) * s, R.choice(g), 0.45)
        cyl(x, y, .25 * s, .015, .6 * s, mat('#5a4632'))
    def chair(x, y, r=0.0, col='#7a5233', seat=.46):
        m = mat(col, 0.5); c, s = math.cos(r), math.sin(r); P = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        for u in (-.17, .17):
            for v in (-.17, .17): box(*P(u, v), 0, .035, .035, seat, m, r)
        box(*P(0, 0), seat, .42, .42, .04, m, r)
        for u in (-.17, .17): box(*P(u, .19), seat, .035, .03, .45, m, r)
        box(*P(0, .19), seat + .27, .4, .025, .16, m, r)
    def table(x, y, w=.7, d=.7, h=.74, col='#8a5f3c', leg='#2e2e2e', rnd=False):
        if rnd: cyl(x, y, h, w / 2, .035, mat(col, 0.35), None, 24); cyl(x, y, 0, .03, h, mat(leg, 0.4, 0.6)); cyl(x, y, 0, w * .32, .03, mat(leg, 0.4, 0.6), None, 20); return
        box(x, y, h, w, d, .04, mat(col, 0.35)); [box(x + u * (w / 2 - .05), y + v * (d / 2 - .05), 0, .05, .05, h, mat(leg, 0.5)) for u in (-1, 1) for v in (-1, 1)]
    def cup(x, y, z): cyl(x, y, z, .035, .08, mat('#efe9dc', 0.3), .042, 10)
    def book(x0, x1, y, z, h, dep, side='x'):
        x = x0
        while x < x1 - .03: w = R.uniform(.02, .055); hh = h * R.uniform(.62, .95); c = mat(R.choice(['#6e2b28', '#2d4a5a', '#40543a', '#8a7443', '#d2c6a8', '#3b3347', '#a05a34', '#1f2a36']), 0.6); box(*((x + w / 2, y) if side == 'x' else (y, x + w / 2)), z, *((w * .92, dep * .75) if side == 'x' else (dep * .75, w * .92)), hh, c); x += w + (R.uniform(.05, .2) if R.random() < .06 else 0)
    def bookcase(x0, x1, y, dep, h, rows, col='#5b4028', side='x'):
        f = mat(col, 0.5); m = (x0 + x1) / 2; L = x1 - x0
        def b(a, c, z, w, d, hh): box(a, c, z, w, d, hh, f) if side == 'x' else box(c, a, z, d, w, hh, f)
        for e in (x0, x1): b(e, y, 0, .04, dep, h)
        for i in range(rows + 1): z = .06 + (h - .1) * i / rows; b(m, y, z, L, dep, .03); (book(x0 + .04, x1 - .04, y, z + .03, (h - .1) / rows - .05, dep, side) if i < rows else None)
    def rack(x, y, L, cols, h=1.45, side='y'):
        m = mat('#b9b9b4', 0.25, 0.9)
        for e in (-1, 1): box(x, y + e * L / 2, 0, .03, .03, h, m); box(x, y + e * L / 2, 0, .45, .03, .03, m)
        box(x, y, h, .03, L, .03, m); t = -L / 2 + .05; c = R.choice(cols)
        while t < L / 2 - .05:
            if R.random() < .3: c = R.choice(cols)
            l = R.uniform(.62, .9); box(x, y + t, h - .06 - l, .42, .035, l, mat(c, 0.9), R.uniform(-.06, .06), .82); t += R.uniform(.045, .08)
    def lampstand(x, y, h=1.5, col='#ffd9a0'): cyl(x, y, 0, .13, .03, mat('#2a2a2a', 0.4)); cyl(x, y, 0, .012, h, mat('#2a2a2a', 0.4)); cyl(x, y, h - .02, .17, .24, mat(col, 0.7, 0, 5), .11, 18)
    def light(x, y, z, w, d, p, col=(1, .9, .78)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = p; l.size = w; l.size_y = d; l.shape = 'RECTANGLE'; l.color = col; o = bpy.data.objects.new('l', l); o.location = (x, y, z); sc.collection.objects.link(o)
    def door(x, col='#5d4530', side=0, y=0):
        m = mat(col, 0.5); fr = mat('#cbbfa6', 0.6)
        if side == 0: box(x, D - .02, 0, .98, .06, 2.14, fr); box(x, D - .06, 0, .86, .04, 2.06, m); [box(x, D - .085, z, .6, .012, h, mat('#4a3626' if col == '#5d4530' else col, 0.6)) for z, h in ((.25, .7), (1.15, .75))]; ball(x + .34, D - .11, 1.0, .03, mat('#c9a65a', 0.3, 0.9))
        else: box(side * (W / 2 - .02), y, 0, .06, .98, 2.14, fr); box(side * (W / 2 - .06), y, 0, .04, .86, 2.06, m)
    N = NAMES[n]
    if N == 'grocer':
        shell('#d8cfb4', '#a89c86', dado='#5f7d5a'); tiles('#cfc7b4', '#a9a08c'); shelf(.6, 6.6, -1.78, .4, 2.2, 5, '#7b8a80', 'y'); shelf(.6, 6.6, 1.78, .4, 2.2, 5, '#7b8a80', 'y'); shelf(-1.4, 1.4, 6.75, .4, 2.3, 5)
        for y in (2.6, 4.6): box(0, y, 0, .9, 1.3, .55, mat('#7a5c3c', .7)); [(ball(R.uniform(-.4, .4), y + R.uniform(-.6, .6), .6 + R.uniform(0, .07), .05, mat(c, .4))) for c in ('#c8412c', '#e08a2c', '#d8b93a', '#6c9a3c') for _ in range(34)]
        for i in range(4): strip(0, 1 + i * 1.6, 1.1); light(0, 1 + i * 1.6, 2.85, .4, 1.1, 55, (1, .96, .88))
        [box(x, 1.2 + k * .9, 2.45, .6, .01, .28, mat(c, .6)) for k, (x, c) in enumerate(((-.7, '#c9402f'), (.6, '#e6c34f'), (-.4, '#3f7d63')))]
    elif N == 'clothes':
        shell('#e4ddd0', '#8d6b4b', back='#38474f'); boards(['#94704d', '#8a6643', '#9d7a57']); cols = ['#26313d', '#c5b69a', '#7d3b34', '#54644e', '#e6dfd0', '#30302f', '#a9763f', '#6d7f91']; rack(-1.25, 2.4, 1.9, cols); rack(1.3, 3.2, 2.1, cols); rack(-1.3, 5.2, 1.8, cols)
        box(.15, 4.3, .72, 1.3, .8, .04, mat('#b48a5a', .4)); [box(.15 + u * .55, 4.3 + v * .32, 0, .05, .05, .72, mat('#2a2a2a')) for u in (-1, 1) for v in (-1, 1)]; [box(-.3 + i * .3, 4.3 + j * .3 - .15, .76 + k * .035, .24, .26, .033, mat(R.choice(cols), .9)) for i in range(4) for j in range(2) for k in range(R.randint(2, 6))]
        for x in (-1.3, -.45, .4, 1.25): box(x, 6.6, 1.35, .75, .3, .03, mat('#b48a5a', .4)); [box(x - .25 + i * .24, 6.6, 1.38, .2, .24, .04 * R.randint(1, 5), mat(R.choice(cols), .9)) for i in range(3)]; box(x, 6.6, 1.85, .75, .3, .03, mat('#b48a5a', .4)); [box(x - .25 + i * .24, 6.6, 1.88, .2, .24, .04 * R.randint(1, 4), mat(R.choice(cols), .9)) for i in range(3)]
        box(1.2, 5.7, 0, 1.2, .5, 1.0, mat('#38474f', .5)); box(1.2, 5.7, 1.0, 1.26, .56, .04, mat('#b48a5a', .35)); [(pend(x, y, 2.35, e=20), light(x, y, 2.3, .3, .3, 60)) for x, y in ((-.9, 1.5), (.9, 2.3), (-.3, 3.8), (.8, 5.4), (-1.1, 5.8))]; art(0, 0, 0, 0) if False else None; plant(-1.6, 6.4, 1.2)
    elif N == 'cafe':
        shell('#c9b391', '#6d4f38', dado='#3f5a52', back='#8a4a34'); boards(['#6d4f38', '#614530', '#775a41']); box(.6, 5.4, 0, 2.6, .7, 1.05, mat('#3f5a52', .5)); box(.6, 5.4, 1.05, 2.7, .8, .05, mat('#c39a66', .3)); [box(-.5 + i * .37, 5.02, .1, .33, .03, .85, mat('#4a6a60', .5)) for i in range(7)]
        box(.9, 5.45, 1.1, .75, .45, .42, mat('#c8c8c4', .2, .9)); box(-.1, 5.4, 1.1, .7, .5, .36, mat('#d7e2df', .1)); [ball(-.35 + i * .13, 5.3, 1.17, .05, mat('#c98a4a', .6)) for i in range(5)]; [cup(1.5 + i * .09, 5.4, 1.1 + j * .08) for i in range(5) for j in range(2)]
        for z in (1.6, 2.05): box(.6, 6.85, z, 2.6, .25, .04, mat('#5a3d28', .5)); goods(-.65, 1.85, 6.85, z + .04, .36, .2, ('jar', 'can'))
        g = frame(-1.45, 1.35, .9, 1.2, '#20231f'); [g(-.02, .15 + i * .15, R.uniform(.35, .65), .05, '#d9d2bf') for i in range(6)]
        for x, y in ((-1.2, 1.5), (1.15, 1.7), (-1.15, 3.3), (1.2, 3.5)): table(x, y, .72, .72, .74, '#9a6a42', rnd=True); chair(x - .1, y + .55, .1); chair(x + .1, y - .55, 3.0); cup(x + .12, y + .05, .775); cup(x - .14, y - .08, .775)
        [(pend(x, y, 2.05, e=22), light(x, y, 2.0, .3, .3, 46, (1, .78, .52))) for x, y in ((-1.2, 1.5), (1.15, 1.7), (-1.15, 3.3), (1.2, 3.5), (0, 5.3), (1.2, 5.3))]; plant(-1.7, 4.6, 1.2)
    elif N == 'records':
        shell('#5d6b6a', '#4b3a2e', back='#a8492f'); boards(['#54402f', '#4a3828', '#5e4938'])
        for x in (-1.45, 0, 1.45):
            for y in (2.0, 4.1): box(x, y, .45, .8, 1.5, .5, mat('#b58a58', .5)); [box(x + u * .34, y + v * .65, 0, .06, .06, .45, mat('#2b2b2b')) for u in (-1, 1) for v in (-1, 1)]; [box(x + s * .19, y - .68 + i * .035, .55, .33, .012, .36, mat(R.choice(GOODS), .5)) for i in range(39) for s in (-1, 1)]
        for i in range(4):
            for j in range(3): x = -1.45 + i * .97; z = 1.25 + j * .52; q = frame(x, z, .46, .46, R.choice(GOODS)); q(R.uniform(-.06, .06), .1, .2, .2, R.choice(GOODS)); q(0, .32, .3, .05, '#efe8d6')
        for s in (-1, 1): [art(0, 1.45, .55, .75, s, y) for y in (1.4, 2.6, 3.8, 5.0)]
        box(1.1, 5.9, 0, 1.5, .55, 1.0, mat('#2d2f33', .4)); box(.8, 5.9, 1.0, .45, .38, .1, mat('#191919', .3)); cyl(.8, 5.9, 1.1, .15, .01, mat('#0c0c0c', .2), None, 24); [(strip(x, 3.4, 4.6, e=5), light(x, 3.4, 2.85, .3, 4.6, 130, (1, .88, .72))) for x in (-.9, .9)]
    elif N == 'bar':
        shell('#3f2a26', '#3b2a20', '#2b221f', dado='#33221a', back='#2f3f3a'); boards(['#40301f', '#38291c', '#483623']); box(.35, 5.0, 0, 3.0, .6, 1.08, mat('#4a2c1c', .35)); box(.35, 4.95, 1.08, 3.1, .75, .06, mat('#8a5a34', .2)); [box(-1.0 + i * .5, 4.68, .15, .42, .03, .78, mat('#5a3824', .4)) for i in range(6)]
        for z in (1.25, 1.68, 2.1): box(.35, 6.8, z, 2.9, .28, .03, mat('#6a4a2c', .3)); goods(-1.05, 1.75, 6.8, z + .03, .36, .2, ('jar',), cols=['#3d6b3a', '#7a4a1c', '#c9a13a', '#a8c0b8', '#7d1f1f', '#e4dcc0'], fill=.98); box(.35, 6.93, z + .02, 2.9, .02, .36, mat('#ffc27a', .5, 0, 1.6))
        [(cyl(x, 4.25, 0, .16, .02, mat('#222222')), cyl(x, 4.25, 0, .02, .74, mat('#8a8a86', .3, .9)), cyl(x, 4.25, .74, .17, .07, mat('#7a2a22', .4))) for x in (-.9, -.25, .4, 1.05, 1.65)]
        for x, y in ((-1.35, 1.7), (1.35, 2.3)): table(x, y, .65, .65, .74, '#5f3d25', rnd=True); chair(x, y + .55, 0, '#3a2618'); chair(x, y - .55, 3.1, '#3a2618')
        [(pend(x, y, 1.95, '#ffc98a', '#7d2a20', e=16), light(x, y, 1.9, .3, .3, 34, (1, .62, .34))) for x, y in ((-.7, 4.8), (.35, 4.8), (1.4, 4.8), (-1.35, 1.7), (1.35, 2.3))]; [art(0, 1.5, .5, .4, s, y) for s in (-1, 1) for y in (1.6, 3.0)]; light(.35, 6.5, 2.5, 2.8, .3, 40, (1, .7, .4))
    elif N == 'pharmacy':
        shell('#e6ebe6', '#b9c0bb', '#eef0ec', back='#5f9c86'); tiles('#dfe3de', '#c9d0ca'); w = ['#f0f0ea', '#cfe0da', '#5f9c86', '#d9a441', '#e6d6c0', '#b84a3a', '#7ba0b8']; shelf(.5, 5.2, -1.8, .34, 2.1, 5, '#eef0ec', 'y', ('box', 'jar'), w); shelf(.5, 5.2, 1.8, .34, 2.1, 5, '#eef0ec', 'y', ('box', 'jar'), w); shelf(-1.9, 1.9, 6.8, .3, 2.5, 6, '#eef0ec', 'x', ('box', 'box', 'jar'), w); shelf(1.6, 3.6, .0, .5, 1.35, 3, '#eef0ec', 'y', ('box', 'jar'), w, back=False)
        box(0, 5.4, 0, 2.6, .5, 1.0, mat('#f2f2ee', .3)); box(0, 5.38, 1.0, 2.7, .6, .04, mat('#5f9c86', .3)); box(-.5, 5.4, 1.04, .34, .05, .28, mat('#23262a', .3)); m = mat('#46b07c', .5, 0, 3); box(0, 6.6, 2.62, .3, .05, .1, m); box(0, 6.6, 2.52, .1, .05, .3, m); [(strip(x, y, 1.2, '#f4fbff', 5), light(x, y, 2.85, .4, 1.2, 15, (.94, 1, 1))) for x in (-.8, .8) for y in (1.4, 3.4, 5.4)]
    elif N == 'barber':
        shell('#dcd3bf', '#3a3a3a', dado='#7d2f2a'); tiles('#e4dfd2', '#2c2d2e', .5)
        for y in (1.8, 3.5, 5.2): box(-1.94, y, 1.05, .04, .8, 1.1, mat('#c9a65a', .3, .8)); box(-1.91, y, 1.1, .02, .7, 1.0, mat('#cfdcdc', .02, 1.0)); box(-1.8, y, .8, .36, 1.1, .05, mat('#e8e2d4', .3)); goods(y - .4, y + .4, -1.82, .85, .2, .12, ('jar',), along='y'); cyl(-.95, y, 0, .24, .05, mat('#c4c4c0', .2, .9)); cyl(-.95, y, 0, .06, .45, mat('#c4c4c0', .2, .9)); box(-.95, y, .45, .55, .55, .14, mat('#7d2f2a', .3)); box(-.68, y, .55, .13, .52, .7, mat('#7d2f2a', .3)); [box(-.95, y + s * .3, .62, .45, .07, .06, mat('#c4c4c0', .2, .9)) for s in (-1, 1)]
        for y in (2.0, 2.65, 3.3): chair(1.65, y, -1.57, '#3a3a3a')
        art(0, 1.4, .6, .8, 1, 2.0); art(0, 1.4, .6, .8, 1, 3.2); table(1.6, 4.3, .5, .5, .45, '#6a4a30'); door(.9); shelf(-1.6, .2, 6.8, .3, 1.9, 4, '#5a4028', 'x', ('jar', 'can')); [(pend(x, y, 2.3, '#fff0d0', '#e8e2d4', .2, 14), light(x, y, 2.25, .3, .3, 62)) for x, y in ((-1.0, 1.8), (-1.0, 3.5), (-1.0, 5.2), (1.0, 2.6), (1.0, 5.0))]
    elif N == 'lobby':
        shell('#b9ab93', '#6e6a63', '#e2ddd0', back='#5a4632'); tiles('#c8bfac', '#b3a890', .8); [box(-1.8 + i * .4, 6.93, 0, .36, .05, 2.9, mat('#6b523a', .4)) for i in range(10)]; box(.3, 5.2, 0, 2.2, .6, 1.1, mat('#3a3f42', .3)); box(.3, 5.2, 1.1, 2.3, .7, .05, mat('#d8d0c0', .15)); box(.7, 5.2, 1.15, .4, .05, .3, mat('#1f2226', .3)); box(.3, 6.85, 1.9, 1.5, .05, .3, mat('#d9b45c', .3, .8))
        for s, y in ((-1, 2.4), (1, 3.0)): box(s * 1.4, y, .18, .75, 1.6, .24, mat('#50606a', .8)); box(s * 1.72, y, .3, .18, 1.6, .5, mat('#50606a', .8)); [box(s * 1.4, y + v * .75, .3, .7, .12, .28, mat('#50606a', .8)) for v in (-1, 1)]
        table(-.45, 2.5, .6, 1.0, .38, '#8a6a48'); box(-.45, 2.4, .42, .2, .28, .02, mat('#b8452f')); plant(1.6, 1.3, 1.5, '#e4dfd2'); plant(-1.6, 4.4, 1.5, '#e4dfd2'); art(0, 1.35, 1.1, .8, -1, 3.0); art(0, 1.35, 1.1, .8, 1, 3.4); [(strip(x, 3.2, 5.2, e=4), light(x, 3.2, 2.85, .3, 5.2, 150, (1, .9, .76))) for x in (-1, 1)]; door(-1.4, '#6e7478')
    elif N == 'living':
        shell('#b7a98a', '#7a5a3c'); boards(['#7d5d3f', '#735436', '#87684a']); box(0, 2.6, .006, 2.6, 2.0, .012, mat('#7a3a30', .95)); box(0, 2.6, .012, 2.2, 1.6, .01, mat('#b98a5c', .95)); m = mat('#4f6668', .9); box(-.3, 3.9, .12, 2.1, .85, .32, m); box(-.3, 4.25, .4, 2.1, .2, .5, m); [box(-.3 + s * 1.05, 3.9, .3, .2, .85, .32, m) for s in (-1, 1)]; [box(-.8 + i * .5, 3.98, .46, .4, .14, .34, mat(c, .9), .1) for i, c in enumerate(('#c98a3c', '#d8cdb4', '#a8492f'))]
        table(-.2, 2.6, 1.0, .55, .4, '#6b4a30'); cup(-.4, 2.6, .44); box(.1, 2.55, .44, .26, .2, .03, mat('#2d4a5a')); lampstand(1.45, 4.1, 1.5); bookcase(-1.95 + .5, -1.95 + 2.3, -1.82, .3, 2.0, 5, side='y') if False else bookcase(1.2, 3.0, -1.83, .3, 2.1, 5, side='y'); art(-.3, 1.45, 1.0, .7); art(.85, 1.6, .45, .55); plant(1.55, 1.6, 1.2); light(1.45, 4.0, 1.9, .3, .3, 36, (1, .74, .45)); light(0, 2.3, 2.9, 1.2, 1.2, 62, (1, .84, .62)); pend(0, 2.3, 2.45, '#ffe0b0', '#d8cdb4', .24, 10)
    elif N == 'kitchen':
        shell('#d3c9a6', '#8d8a80', back='#c4d0c4'); tiles('#c8b48c', '#8a5a3c', .33); c = mat('#5f7d74', .5); box(0, 4.25, 0, 3.9, .6, .88, c); box(0, 4.22, .88, 3.95, .66, .04, mat('#c9a87c', .3)); [box(-1.7 + i * .57, 3.94, .1, .52, .02, .7, mat('#6b8a80', .5)) for i in range(7)]; [box(x, 4.4, 1.5, .8, .34, .7, c) for x in (-1.5, -.65, 1.5)]; box(.6, 4.2, .9, .6, .5, .03, mat('#1c1c1c', .3)); cyl(.5, 4.2, .93, .11, .16, mat('#b0b0ac', .2, .9)); cyl(.75, 4.3, .93, .09, .1, mat('#a8492f', .3)); box(.6, 4.42, 1.75, .6, .3, .3, mat('#c4c4c0', .25, .8)); goods(-1.6, 0, 4.4, .92, .3, .16, ('jar', 'can'))
        box(-1.62, 2.6, 0, .7, .7, 1.8, mat('#e6e2d6', .25)); box(-1.26, 2.6, .7, .02, .66, .015, mat('#8a8a86')); table(.5, 2.2, 1.2, .8, .74, '#a97a4c'); chair(.5, 2.85); chair(.5, 1.55, 3.1); chair(1.35, 2.2, -1.5); ball(.4, 2.2, .85, .06, mat('#c8412c')); ball(.52, 2.24, .85, .06, mat('#e0a02c')); pend(.5, 2.2, 1.85, '#ffe2b4', '#b8452f', .22, 20); light(.5, 2.2, 1.8, .4, .4, 55, (1, .82, .56)); light(0, 3.4, 2.9, 1.6, .5, 48, (1, .92, .78)); box(0, 4.56, 1.0, .01, .01, .01, c)
    elif N == 'bedroom':
        shell('#8f9aa0', '#6b5138', back='#5b6a72'); boards(['#6b5138', '#624a33', '#75593f']); box(.2, 3.4, .1, 1.7, 2.1, .28, mat('#5a4028', .5)); box(.2, 3.35, .38, 1.62, 2.0, .2, mat('#e2dccb', .95)); box(.2, 3.0, .5, 1.7, 1.4, .12, mat('#a8593c', .95)); [box(.2 + s * .4, 4.15, .56, .62, .36, .16, mat('#efe9dc', .95)) for s in (-1, 1)]; box(.2, 4.52, .1, 1.8, .08, 1.0, mat('#5a4028', .5))
        for s in (-1, 1): box(.2 + s * 1.2, 4.3, 0, .45, .4, .5, mat('#6b4a30', .5)); cyl(.2 + s * 1.2, 4.3, .5, .05, .22, mat('#c9a65a', .4)); cyl(.2 + s * 1.2, 4.3, .72, .13, .18, mat('#ffd9a0', .7, 0, 6), .09); light(.2 + s * 1.2, 4.2, 1.1, .25, .25, 20, (1, .7, .42))
        box(-1.7, 2.3, 0, .55, 1.5, 2.1, mat('#d8d0bc', .5)); box(-1.41, 2.3, .1, .02, .02, 1.9, mat('#7a705c')); art(.2, 1.5, 1.1, .7); box(.2, 1.7, .006, 2.0, 1.2, .012, mat('#d2c4a4', .98)); light(0, 2.2, 2.9, 1, 1, 40, (1, .86, .66)); plant(1.6, 1.5, .9)
    elif N == 'study':
        shell('#7d6b52', '#5a4230', back='#40543a'); boards(['#5a4230', '#513a29', '#634b38']); bookcase(-1.9, 1.9, 4.42, .3, 2.6, 7); bookcase(.8, 3.6, -1.83, .3, 2.6, 7, side='y'); box(.35, 2.7, .72, 1.6, .8, .05, mat('#6e4527', .25)); [box(.35 + s * .6, 2.7, 0, .36, .7, .72, mat('#5f3b22', .35)) for s in (-1, 1)]; chair(.3, 3.35, 0, '#3a2a1e'); cyl(-.2, 2.8, .77, .06, .3, mat('#c9a65a', .3, .8)); cyl(-.2, 2.8, 1.05, .15, .1, mat('#3f7d5a', .3, 0, 2.4), .08); [box(.5 + i * .02, 2.6, .77 + i * .03, .24, .3, .028, mat(R.choice(GOODS)), R.uniform(-.3, .3)) for i in range(4)]; box(0, 2.6, .006, 2.8, 2.2, .012, mat('#6e2b28', .98)); lampstand(1.6, 3.8, 1.55); light(1.5, 3.7, 1.9, .3, .3, 34, (1, .72, .42)); light(-.2, 2.6, 1.6, .3, .3, 22, (1, .8, .5)); light(0, 2, 2.9, 1.2, 1.2, 40, (1, .84, .62)); art(0, 1.4, .8, 1.0, 1, 2.6)
    elif N == 'office':
        shell('#c9ccc8', '#6f7a80', '#e6e8e4', back='#8fa3a8'); box(0, 2.3, 0, 4, 4.6, .006, mat('#6b757a', .95))
        for x in (-1.0, 1.0):
            for y in (1.6, 3.1): box(x, y, .72, 1.5, .7, .035, mat('#d8cfbc', .4)); [box(x + s * .7, y, 0, .04, .65, .72, mat('#9a9e9e', .4, .6)) for s in (-1, 1)]; box(x, y + .15, .78, .55, .03, .34, mat('#16191c', .25)); box(x, y + .13, .8, .5, .005, .29, mat(R.choice(['#7fb0c8', '#a8c8b0', '#c8c0a0']), .4, 0, 1.4)); box(x, y - .15, .757, .42, .15, .015, mat('#2a2d30')); cyl(x + .55, y, .757, .035, .09, mat(R.choice(GOODS))); box(x - .5, y, .757, .22, .3, .02 * R.randint(1, 6), mat('#f0eee6')); cyl(x, y - .55, .0, .02, .45, mat('#333333')); box(x, y - .55, .45, .46, .44, .07, mat('#2f3a44', .9)); box(x, y - .78, .55, .42, .05, .5, mat('#2f3a44', .9)); box(x, y + .36, .5, 1.5, .03, .75, mat('#7d8f94', .95))
        g = frame(.4, 1.2, 1.5, 1.0, '#f2f2ee', edge='#a0a4a4'); [g(R.uniform(-.5, .5), R.uniform(.1, .8), .12, .1, c) for c in ('#e0c040', '#d86a4a', '#5a9a8a', '#e0c040', '#7a9ac8', '#d86a4a')]; shelf(-1.9, -.7, 4.4, .3, 1.6, 4, '#a0a4a4', 'x', ('box',), ['#2f4157', '#e6e2d6', '#7d2f2a', '#8a8f90']); plant(1.65, 4.1, 1.2, '#e4e4de'); [(strip(x, y, 1.1, '#f4f8ff', 6), light(x, y, 2.85, .4, 1.1, 24, (.96, .98, 1))) for x in (-1, 1) for y in (1.5, 3.2)]
    elif N == 'dining':
        shell('#a8603c', '#6b4a30', dado='#e2d8c0', back='#a8603c'); boards(['#6b4a30', '#61432b', '#765538']); table(0, 2.5, 1.0, 1.9, .74, '#7a4f2e', '#5a3a22'); [(chair(-.72, y, 1.57), chair(.72, y, -1.57)) for y in (1.9, 2.5, 3.1)]; chair(0, 3.75); cyl(0, 2.5, .78, .07, .2, mat('#3f6b7a', .3), .05); [ball(R.uniform(-.13, .13), 2.5 + R.uniform(-.13, .13), 1.02 + R.uniform(0, .16), .045, mat(R.choice(['#d8a03a', '#c84a3a', '#e8dcc0', '#4f7a40']))) for _ in range(22)]; [(cyl(s * .3, y, .78, .11, .012, mat('#efe9dc', .2), None, 18), cyl(s * .17, y + .12, .78, .03, .11, mat('#b8ccd0', .1), .035)) for s in (-1, 1) for y in (1.9, 2.5, 3.1)]
        box(-1.0, 4.35, 0, 1.4, .42, .9, mat('#5a3a22', .4)); goods(-1.6, -.4, 4.35, .9, .3, .2, ('jar',)); art(-1.0, 1.5, .9, .7); door(1.05, '#e2d8c0'); pend(0, 2.5, 1.75, '#ffd79a', '#2f3f3a', .3, 20); light(0, 2.5, 1.7, .5, .5, 62, (1, .76, .46)); light(0, 2.3, 2.9, 1.2, 1.2, 34, (1, .84, .62)); art(0, 1.4, .6, .8, 1, 2.4)
    elif N == 'builders':
        shell('#c4bfb0', '#8a8378', back='#d6d0c2'); box(-.2, 3.0, 0, 2.6, 2.6, .012, mat('#b8c4c8', .4)); L = mat('#c9a13a', .5); [box(.7 + s * .22, 3.4 + t * .4, 0, .05, .04, 1.75, L, 0) for s in (-1, 1) for t in (-1, 1)]; [box(.7, 3.0 + .08 * i * 0, .3 + .32 * i, .42, .09, .03, L) for i in range(5)]; [cyl(-1.2 + i * .3, 3.6 + (i % 2) * .3, 0, .13, .28, mat(R.choice(['#e4e0d4', '#5f7d74', '#c9c4b4']), .4)) for i in range(5)]; [box(-1.5 + i * .06, 4.45, 0, .04, .12, 2.3, mat('#b08a58', .7), 0) for i in range(6)]; table(-1.0, 2.2, 1.2, .6, .8, '#b08a58', '#b08a58'); box(-1.0, 2.2, .84, .3, .2, .12, mat('#c84a2c')); box(1.3, 2.0, 0, .5, .4, .35, mat('#a88a5c', .9)); box(1.2, 2.0, .35, .4, .4, .3, mat('#9c7e50', .9)); door(1.2, '#d8d0bc')
        cyl(0, 2.4, 2.3, .01, .7, mat('#222222')); ball(0, 2.4, 2.26, .06, mat('#fff0c8', .5, 0, 40)); light(0, 2.4, 2.2, .2, .2, 95, (1, .88, .66)); box(-1.0, 4.58, 1.0, 1.2, .02, 1.3, mat('#8fb0a8', .9))
    elif N == 'library':
        shell('#d6c8a8', '#7a5c40', back='#7a4a34'); boards(['#7a5c40', '#705338', '#84664a']); box(-.6, 2.9, .12, 1.6, .8, .3, mat('#8a5a34', .5)); m = mat('#a8492f', .9); box(-.6, 2.9, .3, 1.5, .78, .2, m); box(-.6, 3.25, .4, 1.5, .18, .5, m); [box(-.6 + s * .75, 2.9, .3, .18, .8, .36, m) for s in (-1, 1)]; bookcase(-.2, 1.9, 4.42, .3, 2.4, 6, '#8a6844'); box(-1.3, 4.3, 0, 1.0, .4, .55, mat('#8a6844', .5)); box(-1.3, 4.3, .55, .95, .06, .58, mat('#131619', .15)); box(-1.3, 4.26, .59, .87, .005, .5, mat('#6f9ab8', .3, 0, 1.2)); plant(1.6, 2.6, 1.6, '#e2dccb'); lampstand(.6, 3.5, 1.4); box(-.4, 1.9, .006, 2.2, 1.5, .012, mat('#3f5a5e', .98)); table(-.5, 1.9, .8, .5, .36, '#5a3f2a'); light(.6, 3.4, 1.8, .3, .3, 36, (1, .74, .44)); light(0, 2.2, 2.9, 1.2, 1.2, 55, (1, .87, .68)); art(-1.3, 1.6, .8, .55); art(0, 1.4, .7, .5, -1, 2.0)
    for k, (V, P) in G.items():
        if not V: continue
        me = bpy.data.meshes.new('m'); me.from_pydata(V, [], P); me.materials.append(mats[k]); me.update(); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); q = D * FAR / (1 - FAR); cam.sensor_width = 36; cam.lens = 36 * q / W; cam.clip_start = q + .001; o = bpy.data.objects.new('c', cam); o.location = (0, -q, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x = 682; sc.render.resolution_y = 512; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.0; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = OUT + '%02d.png' % n; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; bpy.ops.render.render(write_still=True)
def pack():
    from PIL import Image; A = Image.new('RGB', (2048, 2048))
    for i in range(16): A.paste(Image.open(OUT + '%02d.png' % i).convert('RGB').resize((512, 512), Image.LANCZOS), (i % 4 * 512, i // 4 * 512))
    A.save('/home/user/saltline/game/art/tex/rooms.png'); A.resize((1200, 1200)).save('/tmp/claude-0/s/204506615364/scratchpad/rooms.png')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ['pack']: pack()
    else: [build(int(a)) for a in (sys.argv[1:] or range(16))]
