"""Every road vehicle of Port Maren. All names and designs are original."""
from carkit import *
BLK = (KIT, 0.62, 0, '#101213'); GLS = (GLASSM, 0.05, 0, '#0b0f11'); DKT = Mat('#1b1d1f', 0.8, 0, 'plastic'); SEAT = Mat('#2f2c2a', 0.85, 0, 'fabric'); DASH = Mat('#17181a', 0.7, 0, 'plastic'); CHR = Mat('#d3d6d7', 0.1, 1); TYR = Mat('#161617', 0.9, 0, 'rubber'); ALU = Mat('#b9bdbf', 0.25, 1); DAL = Mat('#5b5f62', 0.35, 1); DISC = Mat('#8d8f90', 0.35, 1); ROT = Mat('#3a3b3c', 0.7, 1); STL = Mat('#2a2c2e', 0.55, 0); PNT = lambda r=0.25: Mat('#ffffff', r, 0, 0, 0, 0, 0)
def fl(m, f): q = Mat('#000000', m.rough, m.metal, m.layer, 0, 0, f); q.col = m.col; return q                    # car material id through the flag
PNT2 = Mat('#ffffff', 0.25, 0, 0, 0, 0, PAINT2)
# ------------------------------------------------------------------ wheels
def wheel_(M, x, l, R, w, style, sd, lod, hub='#b9bdbf'):
    """Tyre, rim and brake at axle position; x is the outer face, sd the side."""
    n = (28, 14, 8)[lod]; rr_ = R * {'low': 0.72, 'mid': 0.665, 'steel': 0.62, 'truck': 0.6}[style[0]]; q = Mesh(); o = lambda u: u
    q.lathe([(rr_ * 0.98, 0.012), (R * 0.9, -0.004), (R * 0.965, 0.012), (R, 0.04), (R, w - 0.04), (R * 0.965, w - 0.012), (R * 0.9, w + 0.004), (rr_ * 0.98, w - 0.012)] if lod == 0 else ([(rr_ * 0.98, 0.0), (R * 0.95, 0.0), (R, 0.04), (R, w - 0.02)] if lod == 1 else [(rr_, 0), (R, 0.02), (R, w)]), n, 'x', mat=TYR, caps=False)
    al = Mat(hub, 0.24, 1) if style[1] != 'steelie' else Mat(hub, 0.5, 0); k = style[1]
    if lod == 2: q.lathe([(0, 0.03), (rr_, 0.012)], n, 'x', mat=Mat('#6d7173', 0.4, 1), caps=False)
    else:
        q.lathe([(rr_, 0.006), (rr_ * 0.965, 0.0), (rr_ * 0.93, 0.02), (rr_ * 0.91, w * 0.62)][::-1], n, 'x', mat=al, caps=False)
        if lod == 0: q.lathe([(rr_ * 0.93, w * 0.55), (0, w * 0.55)][::-1], 14, 'x', mat=ROT, caps=False); q.lathe([(rr_ * 0.72, w * 0.42), (rr_ * 0.72, w * 0.36), (rr_ * 0.3, w * 0.36)][::-1], 18, 'x', mat=DISC, caps=False); q.box((w * 0.30, -rr_ * 0.80, -rr_ * 0.24), (w * 0.52, -rr_ * 0.52, rr_ * 0.24), 0.01, Mat('#8c2a20' if style[0] == 'low' else '#55585a', 0.5))
        def spoke(a0, r0, r1, w0, w1, d0, d1, th=0.018):
            c, s = cos(a0), sin(a0); P = []
            for r_, ww, d in ((r0, w0, d0), (r1, w1, d1)): P += [(d, r_ * c - ww * s, r_ * s + ww * c), (d, r_ * c + ww * s, r_ * s - ww * c), (d + th, r_ * c + ww * 1.15 * s, r_ * s - ww * 1.15 * c), (d + th, r_ * c - ww * 1.15 * s, r_ * s + ww * 1.15 * c)]
            q.add(P, [(1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4)], False, al)
        if k == 'steelie':
            q.lathe([(rr_ * 0.93, 0.035), (rr_ * 0.72, 0.05), (rr_ * 0.55, 0.028), (rr_ * 0.30, 0.02), (0, 0.02)][::-1], n, 'x', mat=al, caps=False)
            if lod == 0: [q.cyl(rr_ * 0.095, 0.004, 8, (0.028, rr_ * 0.64 * cos(a), rr_ * 0.64 * sin(a)), 'x', mat=Mat('#0c0d0d', 0.9)) for a in np.arange(10) * 2 * pi / 10]; q.lathe([(rr_ * 0.27, 0.02), (rr_ * 0.25, -0.012), (rr_ * 0.08, -0.024), (0, -0.024)][::-1], 14, 'x', mat=CHR, caps=False)
        elif k == 'rally':                                      # classic five-slot chrome wheel
            [spoke(i * 2 * pi / 5 + 0.3, rr_ * 0.16, rr_ * 0.94, rr_ * 0.22, rr_ * 0.24, 0.012, 0.035) for i in range(5)]; q.lathe([(rr_ * 0.24, 0.02), (rr_ * 0.22, -0.02), (0, -0.026)][::-1], 12, 'x', mat=CHR, caps=False)
        elif k == 'truck':
            q.lathe([(rr_ * 0.93, 0.04), (rr_ * 0.6, 0.10), (rr_ * 0.36, 0.09), (rr_ * 0.34, 0.03), (rr_ * 0.18, 0.02), (0, 0.02)][::-1], n, 'x', mat=al, caps=False); lod == 0 and [q.cyl(0.013, 0.02, 5, (0.075, rr_ * 0.46 * cos(a), rr_ * 0.46 * sin(a)), 'x', mat=CHR) for a in np.arange(8) * 2 * pi / 8]
        else:
            m, tw, wi = {'five': (5, 0, 0.13), 'twin5': (5, 0.17, 0.062), 'ten': (10, 0, 0.055), 'seven': (7, 0, 0.09), 'mesh': (9, 0.09, 0.034), 'six': (6, 0, 0.12)}[k]
            for i in range(m): [spoke(i * 2 * pi / m + t, rr_ * 0.15, rr_ * 0.95, rr_ * wi * 0.8, rr_ * wi * 1.15, 0.016, 0.006) for t in ((tw, -tw) if tw else (0,))]
            q.lathe([(rr_ * 0.21, 0.03), (rr_ * 0.2, 0.004), (rr_ * 0.11, -0.004), (0, -0.004)][::-1], 12, 'x', mat=al, caps=False); lod == 0 and [q.cyl(0.0085, 0.006, 5, (0.002, rr_ * 0.155 * cos(a), rr_ * 0.155 * sin(a)), 'x', mat=DAL) for a in np.arange(5) * 2 * pi / 5 + 0.3]
    M.merge(q, None, (x, l, R), (-sd, 1, 1)); return M
# ------------------------------------------------------------------ standard car
def inset(dom, d, k, floor=None, top=0.0):
    """Window outline: the mirrored patch shrunk by d metres measured on the sloping surface, cut level at the bottom, corners rounded."""
    f = so.unary_union([dom, shapely.affinity.scale(dom, -1, 1, origin=(0, 0))]).buffer(1e-4); g = shapely.affinity.scale(f, 1, k, origin=(0, 0)).buffer(-d, join_style=1, quad_segs=4)
    if floor is not None: g = g.intersection(sg.box(-3, floor * k, 3, 9 * k))
    if top: g = g.intersection(sg.box(-3, -9, 3, (f.bounds[3] - top) * k))
    g = g.buffer(-0.045).buffer(0.045, quad_segs=3); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area).simplify(0.002); return shapely.affinity.scale(g, 1, 1 / k, origin=(0, 0)).intersection(dom.buffer(1e-7))
def pl(*p): return sg.Polygon(p)
def build(c):
    """c: spec dict -> Car per level, canvases, meta."""
    L0, L1 = c['plan'][0][0], c['plan'][-1][0]; af, ar = c['axles']; R, tw, style = c['wheel']; Ra = c.get('arch', R + 0.055); hw = c.get('hub', R + 0.0); arch = [(af, hw, Ra), (ar, hw, c.get('arch_r', Ra))]
    body = Shell(c['plan'], c['sec'], c['top'], c['nose'], c['tail'], c.get('crown', 0.05), c.get('sweepf', 0.2), c.get('sweepr', 0.14), c.get('r', 0.06), 2.4, c.get('bottom', 0.2), arch, c.get('flare', 0.018), c.get('kf', 1), c.get('kr', 1), c.get('mod'), c.get('modt'), c.get('sexp', 2.6))
    k = c['cab']; cab = Shell(k['plan'], k['sec'], k['top'], k['nose'], k['tail'], k.get('crown', 0.045), k.get('sweepf', 0.13), k.get('sweepr', 0.10), k.get('r', 0.05), 2.3, k['bottom'], (), 0, k.get('kf', 0.6), k.get('kr', 0.6), smooth=0.06)
    lx = min(L0, float(body.nose(np.linspace(0.2, 1, 30)).min())) - 0.05; ly = max(L1, float(body.tail(np.linspace(0.2, 1, 30)).max())) + 0.05; hm = max(b for _, b in k['top']) + 0.04; wm = body.wn + 0.05; ppm = min(1020 / (ly - lx), c.get('ppm', 999)); cs = Canvas(lx, ly, 0.08, hm, ppm); ct = Canvas(lx, ly, -0.04, wm, ppm, False, 0.04); rest = 1018 - cs.h - ct.h; pf = min(rest / (hm - 0.08), c.get('fw', 350) / (wm + 0.05), c.get('ppm', 999)); cf = Canvas(-0.05, wm, 0.08, hm, pf, True, 0.05); cr = Canvas(-0.05, wm, 0.08, hm, pf, True, 0.05); ct.pos = (0, cs.h + 2); cf.pos = (0, cs.h + ct.h + 4); cr.pos = (cf.w + 4, cs.h + ct.h + 4); cv = dict(S=cs, T=ct, F=cf, R=cr); X0 = c.get('x0') or (cf.w + cr.w + 10, cs.h + ct.h + 4); c['X0'] = X0; c['extra_im'] = (plate_im(c, X0)[0] if 'extra' not in c else c['extra'](c, X0), *X0)
    d = c['doors']; low = d.get('low', 0.27); dp = []; g2 = lambda a: a if isinstance(a, tuple) else (a, a)
    cuts = [g2(v) for v in d['cuts']]                          # (l at sill, l at belt) for each vertical shut line
    belt = c['belt']; ln = lambda q, h: q[0] + (q[1] - q[0]) * np.clip((h - low) / (belt - low), 0, 1.0) + (d.get('rake', 0.0) * max(0, h - belt) if q is not cuts[0] else 0)
    hs = [low, (low + belt) / 2, belt, belt + 0.3, 2.6]; prt = [(DFL, 3), (DRL, 4)]
    for i in range(len(cuts) - 1): a, b = cuts[i], cuts[i + 1]; dp.append(sg.Polygon([(ln(a, h), h) for h in hs] + [(ln(b, h), h) for h in hs[::-1]]))
    parts = {DFL: DFR, DRL: DRR}; res = []; out = {}
    def faces_for(step, det):
        Fb = faces(body, cv, step, arch); Fc = faces(cab, cv, step * 1.05); S, Tt, F, Rr = (Fb[v] for v in 'STFR'); cS, cT, cF, cR = (Fc[v] for v in 'STFR'); front_sh = d.get('front_l'); 
        # doors, lids, bumpers
        wsf = np.interp; seam_top = cS.dom.buffer(-0.02); hz = lambda P: P
        for i, q in enumerate(dp):
            cut = q.difference(sg.Point(ar, hw).buffer(arch[1][2] + 0.045)).difference(sg.Point(af, hw).buffer(Ra + 0.045)); cut = max(getattr(cut, 'geoms', [cut]), key=lambda g: g.area); S.region(cut, part=prt[i][0], gap=True); e = cS.dom.buffer(-0.016) if not c.get('frameless') else cS.dom.buffer(-0.05); lim = e.intersection(q).intersection(sg.box(-9, belt - 0.25, 9, 9)); lim = max(getattr(lim, 'geoms', [lim]), key=lambda g: g.area); cS.region(lim, part=prt[i][0], gap=True)
        dlo = cS.dom.intersection(sg.box(-9, belt + c.get('sill', 0.012), 9, 9)).buffer(-c.get('pillar', 0.05), join_style=1).buffer(0); dlo = dlo.intersection(c['dlo']) if 'dlo' in c else dlo; dlo = sg.Polygon([p for p in dlo.exterior.coords]) if dlo.geom_type == 'Polygon' else max(dlo.geoms, key=lambda g: g.area); dlo = dlo.union(dlo.intersection(sg.box(-9, 0, 9, belt + 0.09)))
        posts = [sg.LineString([(ln(q, belt - 0.1), belt - 0.1), (ln(q, belt + 0.25), belt + 0.25), (ln(q, 2.4), 2.4)]).buffer(c.get('bpost', 0.042)) for q in cuts[1:]] + [sg.LineString(p).buffer(b) for p, b in c.get('posts', ())]; gl = dlo
        for p in posts: gl = gl.difference(p)
        glw = sorted([g for g in getattr(gl, 'geoms', [gl]) if g.area > 0.006], key=lambda g: g.centroid.x)
        for g in glw:
            x = g.centroid.x; own = next((prt[i][0] for i, q in enumerate(dp) if q.contains(g.centroid)), 0); g3 = g.buffer(-0.02).buffer(0.02, quad_segs=3).simplify(0.004); cS.region(g3.buffer(0.013, quad_segs=2).simplify(0.003), part=own, mat=BLK) if det == 0 else None; cS.region(g3, part=own, mat=GLS, surf='glass', gid=3 if own == DFL else (4 if own == DRL else 5))
        ws = inset(cF.dom, k.get('apost', 0.06), k.get('sf', 2.0), belt + k.get('wsb', 0.0)); wb = inset(cF.dom, k.get('apost', 0.06) - 0.016, k.get('sf', 2.0), belt + k.get('wsb', 0.0) - 0.012); det == 0 and cF.region(wb, mat=BLK); cF.region(ws, mat=GLS, surf='glass', gid=1)
        if not c.get('no_rear_glass'):
            bw = inset(cR.dom, k.get('cpost', 0.075), k.get('sr', 1.8), c.get('rbelt', belt + 0.02), k.get('rtop', 0)); bb = inset(cR.dom, k.get('cpost', 0.075) - 0.016, k.get('sr', 1.8), c.get('rbelt', belt + 0.02) - 0.012, max(0, k.get('rtop', 0) - 0.012)); det == 0 and cR.region(bb, mat=BLK, part=c.get('rglass_part', 0)); cR.region(bw, mat=GLS, surf='glass', gid=2, part=c.get('rglass_part', 0))
        if c.get('hatch'): cR.region(cR.dom.intersection(sg.box(-1, 0, cR.dom.bounds[2] - 0.035, 3)), part=TRUNK, gap=True); cR.regs.insert(0, cR.regs.pop())
        ls = np.linspace(k['plan'][0][0] - 0.3, k['plan'][-1][0] + 0.4, 60); ft = []
        for l in ls:
            hh = float(body.top(l)) - 0.004
            if float(cab.g(np.array([l]), np.array([0.0]), np.array([hh]))[0]) < -0.004: ft.append((l, float(cab.side(np.array([l]), np.array([hh]))[0])))
        if len(ft) > 4:
            q = sg.Polygon([(ft[0][0], -0.1)] + ft + [(ft[-1][0], -0.1)]); hole = q.buffer(-0.035, join_style=2).union(sg.box(ft[0][0] + 0.035, -0.1, ft[-1][0] - 0.035, 0.1))
            if det == 0 and c['hood'] is not None: Tt.region(pl((c['hood'].bounds[2], -0.1), (c['hood'].bounds[2], cprj0(cab, ft[0][0] + 0.1, body) + 0.02), (ft[0][0] + 0.12, cprj0(cab, ft[0][0] + 0.12, body)), (ft[0][0] + 0.12, -0.1)), mat=BLK)
            Tt.region(hole, mat='hole')
        if 'openbed' in c: Tt.region(pl((0.98, -0.1), (0.98, 0.84), (2.70, 0.84), (2.70, -0.1)), mat='hole')
        H = c['hood']; H is not None and Tt.region(H, part=HOOD, gap=True); K = c.get('trunk')
        if K is not None: K[0] is not None and Tt.region(K[0], part=TRUNK, gap=True); K[1] is not None and Rr.region(K[1], part=TRUNK, gap=True)
        bf, br = c['bump']; bm = c.get('bumpmat'); bl, bh = c.get('bumpl', (af - 0.02, ar + 0.02)); q = dict(gap=True, mat=bm); F.region(sg.box(-1, 0, 3, bf), part=BUMPF, **q); S.region(sg.box(-9, 0, bl, bf).difference(sg.Point(af, hw).buffer(Ra + 0.0)), part=BUMPF, **q); Rr.region(sg.box(-1, 0, 3, br), part=BUMPR, **q); S.region(sg.box(bh, 0, 9, br).difference(sg.Point(ar, hw).buffer(arch[1][2])), part=BUMPR, **q)
        c['faces'](c, dict(S=S, T=Tt, F=F, R=Rr, cS=cS, cT=cT, cF=cF, cR=cR), det); return (S, Tt, F, Rr), (cS, cT, cF, cR)
    prj = lambda l, h: float(body.side(np.array([l]), np.array([h]))[0]); cprj = lambda l, h: float(cab.side(np.array([l]), np.array([h]))[0]); up = lambda l, w: float(body.up(np.array([l]), np.array([w]))[0])
    c['fn'] = dict(side=prj, cside=cprj, up=up, front=lambda w, h: float(body.front(np.array([w]), np.array([h]))[0]), rear=lambda w, h: float(body.rear(np.array([w]), np.array([h]))[0]), cup=lambda l, w: float(cab.up(np.array([l]), np.array([w]))[0]), crear=lambda w, h: float(cab.rear(np.array([w]), np.array([h]))[0]), cfront=lambda w, h: float(cab.front(np.array([w]), np.array([h]))[0])); ed = lambda a, q: min(prj(a - q - 0.012, R * 1.15), prj(a + q + 0.012, R * 1.15)) - c.get('inset', 0.022); wo = c.get('wheel_x') or ed(af, Ra); wx = c.get('wheel_xr') or ed(ar, arch[1][2])
    lv = []; dec = lettering(c, cv, X0)
    for lod, step in enumerate(c.get('steps', (0.095, 0.2, 0.42))):
        C = Car(c['name']); hy = (low + belt) / 2
        for q, (a, b) in zip((DFL, DRL), zip(cuts, cuts[1:])): x = prj(ln(a, 0.6), 0.6) - 0.02; C.piv[q] = (x, hy, -ln(a, hy)); C.piv[parts[q]] = (-x, hy, -ln(a, hy))
        hb = c['hood'].bounds if c['hood'] is not None else (0, 0, L0, 0); C.piv[HOOD] = (0, up(hb[2], 0.2) - 0.01, -hb[2]); kb = c['trunk'][0].bounds if c.get('trunk') and c['trunk'][0] is not None else None; C.piv[TRUNK] = (0, up(kb[0], 0.2) - 0.01, -kb[0]) if kb is not None else (0, hm - 0.05, -c.get('hatch_l', 1.0)); C.piv[BUMPF] = (0, 0.45, -L0 - 0.1); C.piv[BUMPR] = (0, 0.45, -L1 + 0.1)
        for p, x, l in ((WFL, wo, af), (WFR, -wo, af), (WRL, wx, ar), (WRR, -wx, ar)): C.piv[p] = (x, R, -l)
        A, B = faces_for(step, min(lod, 1)); keep = (lambda r: True) if lod == 0 else ((lambda r: r.mat is not BLK) if lod == 1 else (lambda r: r.mat is not None and r.mat != 'hole' and r.mat[0] in (GLASSM, HEAD, TAIL) or r.surf == 'glass')); base = (PAINT, 0.22, 0, '#ffffff'); glass = 'glass' if lod == 0 else 'body'
        for q in A: C.patch(q, step, base, parts, keep, glass, lod < 2)
        for q in B: C.patch(q, step * 1.05, base if not c.get('roof2') or q.view != 'T' and c['roof2'] == 1 else (PAINT2, 0.22, 0, '#ffffff'), parts, keep, glass, lod < 2)
        if lod == 0: linings(C, A[0], B[0], dp, parts, prt, belt); lid(C, A[1], HOOD); kb is not None and lid(C, A[1], TRUNK)
        wells(C, body, A[0], arch, lod, L0, L1, c.get('bottom', 0.2), c);  
        for p, x, l, sd in ((WFL, wo, af, 1), (WFR, wo, af, -1), (WRL, wx, ar, 1), (WRR, wx, ar, -1)): M = Mesh(); wheel_(M, x * sd, l, R, tw, style, sd, lod, c.get('hubcol', '#b9bdbf')); C.kit(M, p if lod < 2 or True else 0)
        if lod < 2 or 'ext2' in c: M = Mesh(); (c.get('inside') or inside)(M, c, lod) if lod == 0 else None; C.kit(M); c['extras'](C, c, lod); put_letters(C, c, dec, body, cab, dp, parts, prt)
        lv.append(C.arrays(ao=True, rays=(26, 14, 8)[lod]))
    # shut lines are painted once from the finest outlines
    A, B = faces_for(0.05, 0)
    for q in A + B:
        for r in q.regs:
            if r.gap and (r.mat is None or r.mat is c.get('bumpmat')):
                g = r.poly.intersection(q.dom.buffer(0.02)); [q.cv.line(np.asarray(h.exterior.coords), 0.0085, -7.0, 0.85) for h in getattr(g, 'geoms', [g]) if h.geom_type == 'Polygon' and not h.is_empty]
            if r.surf == 'glass' and q.view == 'S' or r.mat is BLK: pass
    c['paint'](c, cv, X0); a = np.zeros((1024, 1024, 4), 'f4'); b = np.zeros((1024, 1024, 4), 'f4'); b[...] = (0.5, 0.5, 1, 0)
    for q in cv.values():
        x, y = q.pos; ca, cb = q.finish(); h_, w_ = min(q.h, 1024 - y), min(q.w, 1024 - x); a[y:y + h_, x:x + w_] = ca[:h_, :w_]; b[y:y + h_, x:x + w_] = cb[:h_, :w_]
    im, x0, y0 = c['extra_im']; e = np.asarray(im.convert('RGBA')).astype('f4') / 255; a[y0:y0 + e.shape[0], x0:x0 + e.shape[1]] = e
    return lv, a, b, meta_(c, body, cab, R, wo, wx, af, ar)
def meta_(c, body, cab, R, wo, wx, af, ar):
    P = []
    if 'hullL' in c: body = type('B', (), dict(lm=body.lm, lM=body.lM, wn=body.wn, top=body.top, side=body.side))()
    for l in np.linspace(body.lm * 0.97, body.lM * 0.97, 6):
        for h in (0.3, 0.55, float(body.top(l)) - 0.06): w = float(body.side(np.array([l]), np.array([h]))[0]); P += [(w * s, h, -l) for s in (1, -1)]
    Q = []
    for h in (c['belt'] - 0.05, max(b for _, b in c['cab']['top']) - 0.03):
        for l in (float(cab.front(np.array([0.3]), np.array([h]))[0]), float(cab.rear(np.array([0.3]), np.array([h]))[0])): w = float(cab.side(np.array([l * 0.8]), np.array([h - 0.05]))[0]) * 0.95; Q += [(w * s, h, -l) for s in (1, -1)]
    r3 = lambda A: [[round(float(v), 3) for v in p] for p in A]; m = dict(wheels=r3([(wo, R, -af), (-wo, R, -af), (wx, R, -ar), (-wx, R, -ar)]), r=R, hull=r3(P), hull2=r3(Q), L=[round(-body.lm, 2), round(-body.lM, 2)], W=round(body.wn, 3), H=round(max(b for _, b in c['cab']['top']), 3), seat=[round(v, 3) for v in c['seat']], doors=r3([(body.wn, 0.6, -(c['doors']['cuts'][0][0] if isinstance(c['doors']['cuts'][0], tuple) else c['doors']['cuts'][0]))])); m.update(c.get('meta', {})); return m
def linings(C, S, cS, dp, parts, prt, belt):
    """Inner faces and edges of the doors, seen when they open."""
    for q, dz in ((S, 0.05), (cS, 0.025)):
        for r in q.regs:
            if not r.part or r.part not in parts or r.mat is not None: continue
            g = r.poly.intersection(q.dom); g = max(getattr(g, 'geoms', [g]), key=lambda k: k.area)
            for w in [k.poly for k in q.regs if k.surf == 'glass']: g = g.difference(w)
            g = max(getattr(g, 'geoms', [g]), key=lambda k: k.area).simplify(0.004); Q, T = Patch.tri(sg.Polygon(LYr(g.exterior.coords, 0.16), [LYr(h.coords, 0.16) for h in g.interiors]), 0.22); P = q.lift(Q); P[:, 1] -= dz
            for sd in (1, -1): p = parts[r.part] if sd < 0 else r.part; X = np.column_stack([P[:, 1] * sd, P[:, 2], -P[:, 0]]); f = X[T]; c = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); I = T if (c[:, 0] * sd).sum() > 0 else T[:, ::-1]; C.put('body', X, np.tile((-sd, 0.0, 0), (len(X), 1)), np.full((len(X), 2), 2.0), KIT, 0.75, 0, srgb('#26272a' if q is S else '#131415'), p, I)
            for ring in [g.exterior] + list(g.interiors):
                E = np.array(LYr(ring.coords, 0.16)); O = q.lift(E[:-1] if np.allclose(E[0], E[-1]) else E); n = len(O); J = O.copy(); J[:, 1] -= dz; V_ = np.vstack([O, J]); I = [f for i in range(n) for f in ((i, (i + 1) % n, n + i), ((i + 1) % n, n + (i + 1) % n, n + i))]
                for sd in (1, -1): X = np.column_stack([V_[:, 1] * sd, V_[:, 2], -V_[:, 0]]); p = parts[r.part] if sd < 0 else r.part; C.put('body', np.vstack([X, X]), np.tile((0, 0.3, 0.95), (4 * n, 1)), np.full((4 * n, 2), 2.0), KIT, 0.7, 0, srgb('#1a1b1d'), p, I + [(a + 2 * n, c_ + 2 * n, b + 2 * n) for a, b, c_ in I])
def LYr(P, step):
    g = sg.LineString(P); P = np.asarray(P); out = [P[0]]
    for a, b in zip(P, P[1:]): k = max(1, int(np.hypot(*(b - a)) / step)); out += [a + (b - a) * q / k for q in range(1, k + 1)]
    return [tuple(v) for v in out]
def lid(C, T_, part):
    """Dark underside for bonnet and boot lids plus a simple engine bay beneath."""
    for r in T_.regs:
        if r.part != part or r.mat is not None: continue
        g = r.poly.intersection(T_.dom); g = max(getattr(g, 'geoms', [g]), key=lambda k: k.area).buffer(-0.01).simplify(0.01); Q, T = Patch.tri(g, 0.3); P = T_.lift(Q); P[:, 2] -= 0.02
        for sd in (1, -1): X = np.column_stack([P[:, 1] * sd, P[:, 2], -P[:, 0]]); f = X[T]; c = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); I = T if c[:, 1].sum() > 0 else T[:, ::-1]; C.put('body', X, np.tile((0, -1.0, 0), (len(X), 1)), np.full((len(X), 2), 2.0), KIT, 0.8, 0, srgb('#1d1f20'), part, I)
        x0, y0, x1, y1 = g.bounds; M = Mesh(); z = float(T_.sh.top((x0 + x1) / 2)) - 0.2; M.box((-y1 * 0.92, x0 + 0.08, z - 0.3), (y1 * 0.92, x1 - 0.05, z - 0.02), 0, Mat('#0e0f10', 0.9), skip='z')
        if part == HOOD: M.box((-0.26, x0 + 0.35, z), (0.26, x1 - 0.2, z + 0.09), 0.02, Mat('#6d7072', 0.45, 1)); M.box((-0.62, x0 + 0.2, z), (-0.4, x0 + 0.5, z + 0.1), 0.01, Mat('#1a1b1c', 0.6)); M.cyl(0.09, 0.05, 12, (0.45, x0 + 0.5, z), mat=Mat('#303336', 0.5)); [M.tube([(0.2 * s, x0 + 0.5, z + 0.08), (0.3 * s, x0 + 0.3, z + 0.1), (0.45 * s, x0 + 0.18, z + 0.03)], 0.02, 6, Mat('#131415', 0.7)) for s in (-1, 1)]
        C.kit(M)
def wells(C, body, S, arch, lod, L0, L1, bot, c):
    """Wheel housings, sill returns and floor."""
    M = Mesh(); D = Mat('#0b0c0d', 0.95, 0, 'plastic'); B = S.seam; E = S.B2; zb = float(bot if not isinstance(bot, (list, tuple)) else bot[0][1])
    for (lc, hc, R) in arch:
        on = np.abs(np.hypot(E[:, 0] - lc, E[:, 1] - hc) - R) < 0.004; idx = np.nonzero(on)[0]
        if len(idx) < 3: continue
        Q = B[idx]; Q = Q[np.argsort(np.arctan2(Q[:, 2] - hc, Q[:, 0] - lc) % (2 * pi) if Q[:, 2].min() > hc - R * 0.5 else np.arctan2(Q[:, 2] - hc, Q[:, 0] - lc))]; Q = Q[::(1, 1, 2)[lod]] if len(Q) % 2 else Q; iw = max(0.3, Q[:, 1].min() - 0.42)
        for sd in (1, -1): V0 = np.column_stack([Q[:, 1] * sd, Q[:, 0], Q[:, 2]]); V1 = V0.copy(); V1[:, 0] = V0[:, 0] - sd * 0.02; V2 = V1.copy(); V2[:, 0] = iw * sd; n = len(Q); F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n + i, n + i + 1, 2 * n + i + 1, 2 * n + i) for i in range(n - 1)]; sheet(M, np.vstack([V0, V1, V2]), F, D); cen = np.array([[iw * sd, lc, hc - 0.05]]); sheet(M, np.vstack([V2, cen]), [(i, i + 1, n) for i in range(n - 1)], D, False)
    x = float(body.side(np.array([0.0]), np.array([zb + 0.01]))[0]) - 0.01; y0, y1 = L0 + 0.28, L1 - 0.26; M.box((-0.52, y0, zb - 0.01), (0.52, y1, zb + 0.06), 0, D); a, b = arch[0][0] + arch[0][2] + 0.03, arch[1][0] - arch[1][2] - 0.03; M.box((-x, a, zb + 0.0), (x, b, zb + 0.05), 0, D)
    if lod == 0: M.tube([(0.22, L0 + 1.0, zb - 0.005), (0.22, L1 - 0.9, zb - 0.005), (0.42, L1 - 0.6, zb + 0.02), (0.42, L1 - 0.12, zb + 0.03)], 0.032, 8, Mat('#5e5a55', 0.55, 1)); M.box((0.2, L1 - 0.75, zb - 0.03), (0.62, L1 - 0.4, zb + 0.08), 0.03, Mat('#4d4a46', 0.6, 1))
    C.kit(M)
def inside(M, c, lod):
    """Seats, dashboard, wheel, consoles."""
    sx, sh, sl = c['seat']; rows = c.get('rows', 2); fw = c.get('inw', 0.66); mt = c.get('trim', SEAT)
    def seat(x, y, w=0.5, back=0.62):
        rbox(M, w, 0.5, sh - 0.12, sh + 0.02, 0.09, 0.04, mt, (x, y - 0.02), n=2); q = Mesh(); rbox(q, w * 0.96, 0.13, 0, back, 0.05, 0.035, mt, n=2); M.merge(q, rotm('x', -14), (x, y + 0.24, sh - 0.02)); q = Mesh(); rbox(q, w * 0.48, 0.09, back + 0.05, back + 0.2, 0.035, 0.03, mt, n=2); M.merge(q, rotm('x', -14), (x, y + 0.24, sh - 0.02))
    [seat(s * sx, sl) for s in (1, -1)]
    if rows > 1: y = sl + c.get('pitch', 0.86); rbox(M, fw * 2, 0.5, sh - 0.12, sh + 0.04, 0.08, 0.04, mt, (0, y), n=2); q = Mesh(); rbox(q, fw * 2, 0.12, 0, 0.58, 0.05, 0.035, mt, n=2); M.merge(q, rotm('x', -20), (0, y + 0.24, sh))
    y = sl + c.get('dash', -0.80); h = c['belt'] - 0.03; e0 = c.get('cab_l', (sl - 1.2, 0))[0] + 0.03; yf = max(y - 0.32, e0); hf = min(h - 0.02, c['fn']['up'](yf, fw * 1.03) - 0.035)      # the front edge stays below the bonnet, right out to the corners
    M.prism([(yf, hf), (y - 0.02, h + 0.045), (y + 0.09, h - 0.0), (y + 0.10, h - 0.12), (y - 0.02, h - 0.3), (yf, h - 0.3)], fw * 2.06, 'x', (-fw * 1.03, 0, 0), DASH, 0.012); M.box((sx - 0.19, y - 0.03, h + 0.02), (sx + 0.19, y + 0.07, h + 0.085), 0.02, DASH); M.box((-0.13, y + 0.092, h - 0.22), (0.13, y + 0.112, h - 0.04), 0.004, Mat('#2d3a40', 0.2)); rbox(M, 0.22, 0.9, sh - 0.2, sh + 0.02, 0.03, 0.02, DASH, (0, y + 0.55), n=2); M.tube([(0, y + 0.42, sh), (0, y + 0.40, sh + 0.12)], 0.012, 6, CHR); M.sphere(0.025, 8, (0, y + 0.40, sh + 0.13), mat=DASH)
    R_ = rotm('x', 64); a = np.linspace(0, 2 * pi, 18, endpoint=False); c0 = np.array([sx, y + 0.24, h - 0.02]); ring = np.column_stack([0.185 * np.cos(a), 0.185 * np.sin(a), 0 * a]) @ R_.T + c0; M.tube(ring, 0.015, 6, DASH, closed=True); [M.tube([c0, c0 + R_ @ np.array([0.18 * cos(t), 0.18 * sin(t), 0])], 0.013, 4, DASH) for t in (0, pi, -pi / 2)]; M.tube([c0, (sx, y + 0.02, h - 0.1)], 0.03, 8, DASH); M.cyl(0.05, 0.03, 10, c0 - R_ @ np.array([0, 0, 0.012]), mat=DASH, R=R_)
    ff = c['doors']['cuts']; z = c.get('bottom', 0.2); z = z if not isinstance(z, (list, tuple)) else z[0][1]; e = c.get('cab_l', (sl - 1.2, sl + (1.6 if rows > 1 else 0.75))); M.box((-fw * 1.12, e[0], z + 0.05), (fw * 1.12, e[1], z + 0.09), 0, Mat('#161718', 0.95, 0, 'fabric')); M.box((-fw * 1.08, e[0], z + 0.05), (fw * 1.08, e[0] + 0.03, min(h, c['fn']['up'](e[0], fw * 0.9) - 0.05)), 0, DKT); M.box((-fw * 1.08, e[1], z + 0.05), (fw * 1.08, e[1] + 0.03, h), 0, DKT)
    ml = sl - 0.42; hr = c['fn']['cup'](ml, 0.09) - 0.05; M.box((-0.09, ml - 0.01, hr - 0.06), (0.09, ml + 0.01, hr - 0.01), 0.008, DASH)
cprj0 = lambda cab, l, body: float(cab.side(np.array([l]), np.array([float(body.top(l)) - 0.004]))[0])
# ------------------------------------------------------------------ common details
def handle(C, c, part, l, h, col=None, lod=0):
    w = c['fn']['side'](l, h)
    for sd, p in ((1, part), (-1, {DFL: DFR, DRL: DRR}[part])): M = Mesh(); q = Mesh(); q.box((-0.012, -0.095, -0.014), (0.018, 0.095, 0.016), 0.011, col or P1PNT); M.merge(q, None, (sd * (w + 0.012), l, h)); M.box((sd * w - 0.004, l - 0.05, h - 0.022), (sd * w + 0.004, l + 0.085, h + 0.022), 0, Mat('#0d0e0f', 0.8)); C.kit(M, p)
P1PNT = PAINTM = Mat('#ffffff', 0.25, 0, 0, 0, 0, 31)
def mirror(C, c, l, h, w=0.2, col=None, s=1.0, up=0.0):
    x = c['fn']['cside'](l + 0.04, h) if c.get('mir', 1) else c['fn']['side'](l, h)
    for sd, p in ((1, DFL), (-1, DFR)): M = Mesh(); q = Mesh(); rbox(q, 0.2 * s, 0.13 * s, 0, 0.125 * s, 0.045 * s, 0.03, col or PAINTM, n=2); M.merge(q, None, (sd * (x + 0.125 * s), l, h + 0.02 + up)); M.box((sd * (x + 0.035 * s) if sd > 0 else sd * (x + 0.215 * s), l + 0.066 * s, h + 0.035 + up), (sd * (x + 0.215 * s) if sd > 0 else sd * (x + 0.035 * s), l + 0.07 * s, h + 0.13 * s + up), 0, Mat('#c5ced2', 0.03, 1)); M.box((min(sd * (x - 0.03), sd * (x + 0.06)), l - 0.03, h + 0.0), (max(sd * (x - 0.03), sd * (x + 0.06)), l + 0.03, h + 0.045 + up), 0.008, DKT); C.kit(M, p)
def wipers(M, c, l, w=0.62, h=None):
    y = l; z = c['fn']['cfront']
    for x0 in (0.42, -0.12):
        P = []
        for t in np.linspace(0, 1, 5): x = x0 - w * t * 0.98; hh = (h or c['belt']) + 0.035 + 0.03 * t; P.append((x, z(abs(x), hh) - 0.014, hh))
        M.tube(P, 0.007, 4, Mat('#0b0c0c', 0.7))
def plate_uv(X0, i=0): x, y = X0; return ((x + 2) / 1024, (y + 2 + i * 62) / 1024, (x + 118) / 1024, (y + 58 + i * 62) / 1024)
def plate_im(c, X0, texts=('PMN 482',)):
    from PIL import ImageFont
    im = Image.new('RGBA', (min(300, 1022 - X0[0]), min(520, 1022 - X0[1])), (20, 22, 24, 255)); d = ImageDraw.Draw(im); F_ = font
    import zlib; r = np.random.default_rng(zlib.crc32(c['name'].encode())); t = str(r.choice(['HRB', 'KTL', 'PMN', 'RVN', 'DLT', 'MSK', 'BRG', 'TDL', 'CRN', 'WHF', 'GLN', 'NVY'])) + ' ' + ''.join(map(str, r.integers(1, 10, 3))); d.rectangle((0, 0, 120, 60), fill=(232, 230, 220, 255)); d.rectangle((3, 3, 117, 57), outline=(40, 74, 92, 255), width=2); d.rectangle((4, 4, 116, 16), fill=(40, 84, 104, 255)); d.text((60, 10), 'PORT MAREN', font=F_(9), fill=(240, 238, 230, 255), anchor='mm'); d.text((60, 37), t, font=F_(23), fill=(28, 40, 48, 255), anchor='mm'); return im, d
def font(z, bold=True):
    from PIL import ImageFont
    import glob
    for p in (['/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] + glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True)):
        if os.path.exists(p): return ImageFont.truetype(p, z)
    return ImageFont.load_default(z)
SPEC = {}
def car(f): SPEC[f.__name__] = f; return f

LAMP = (HEAD, 0.05, 0, '#ffffff'); REDL = (TAIL, 0.08, 0, '#ffffff'); AMB = (IND, 0.08, 0, '#ffffff'); REVL = (REV, 0.08, 0, '#ffffff')
def box2(x0, y0, x1, y1): return sg.box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
def lens(cv, P, col='#2b2e30', d=-2.0, edge=True): cv.poly(P, d, col, 0.0); edge and cv.line(P, 0.008, None, 0.9, True)
def red(cv, P, n=5, vert=False, base='#5e0d0b', hot='#a81712'):
    """Tail lamp lens with ribbed cells."""
    cv.poly(P, -3.0, base, 0.0, 0.55); g = sg.Polygon(P); x0, y0, x1, y1 = g.bounds
    for i in range(n):
        t0, t1 = (i + 0.12) / n, (i + 0.88) / n; b = sg.box(x0, y0 + (y1 - y0) * t0, x1, y0 + (y1 - y0) * t1) if not vert else sg.box(x0 + (x1 - x0) * t0, y0, x0 + (x1 - x0) * t1, y1); q = b.intersection(g.buffer(-0.008))
        for k in getattr(q, 'geoms', [q]): k.geom_type == 'Polygon' and not k.is_empty and cv.poly(k.exterior.coords, 2.0, hot, 0.0, 1.0)
    cv.line(P, 0.008, None, 0.9, True)
def rail(cv, P, w=0.03, d=5.0, col=None): cv.line(P, w, d, 0.0, col=col)
def fuel_door(cv, l, h, s=0.075): cv.line([(l - s, h - s), (l + s, h - s), (l + s, h + s), (l - s, h + s)], 0.006, -5.0, 0.75, True)
def std_extras(C, c, lod, plate_f=(0, 0.42), plate_r=(0, 0.74), exhaust=(0.42,), hl=(-0.02, 0.78), rl=(0.98, 0.79), mir=(-0.72, 0.97), wip=None, ant=None):
    fn = c['fn']; u = plate_uv(c['X0']); L0 = fn['front'](0.05, plate_f[1]); L1 = fn['rear'](0.05, plate_r[1]); hp = Mesh(); C.quad((0, plate_f[1], -L0 + 0.02), 0.38, 0.19 * 1.0, (1, 0, 0), (0, 1, 0), u, part=BUMPF); C.quad((0, plate_r[1], -L1 - 0.015), 0.38, 0.19, (-1, 0, 0), (0, 1, 0), u, part=c.get('plate_part', TRUNK))
    if lod: return
    M = Mesh(); M.box((-0.2, L0 - 0.018, plate_f[1] - 0.105), (0.2, L0 + 0.05, plate_f[1] + 0.105), 0.004, DKT); C.kit(M, BUMPF); M = Mesh(); M.box((-0.2, L1 - 0.05, plate_r[1] - 0.105), (0.2, L1 + 0.013, plate_r[1] + 0.105), 0.004, DKT); C.kit(M, c.get('plate_part', TRUNK))
    hc = c.get('handle'); handle(C, c, DFL, *hl, hc); len(c['doors']['cuts']) > 2 and handle(C, c, DRL, *rl, hc); mirror(C, c, *mir, col=c.get('mirror')); M = Mesh(); wip is not None and wipers(M, c, wip)
    for x in exhaust: y = fn['rear'](x, 0.27); [(M.lathe([(0.034, -0.14), (0.036, 0.03), (0.030, 0.032), (0.028, -0.1)], 12, 'y', (x * s, y, 0.255), CHR, caps=False)) for s in ((1, -1) if c.get('twin') else (1,))]
    if ant: M.tube([(ant[0], ant[1], ant[2]), (ant[0], ant[1] + 0.12, ant[2] + 0.38)], 0.004, 4, STL)
    C.kit(M)
# ------------------------------------------------------------------ CORVANE: four-door saloon, also taxi and police
@car
def corvane():
    def faces_(c, p, det):
        p['F'].region([(0.43, 0.615), (0.41, 0.70), (0.60, 0.745), (2, 0.755), (2, 0.60), (0.6, 0.60)], mat=LAMP); p['S'].region([(-9, 0.60), (-9, 0.757), (-2.03, 0.765), (-1.985, 0.70), (-2.03, 0.60)], mat=LAMP); p['S'].region([(-2.10, 0.603), (-2.09, 0.762), (-2.03, 0.765), (-1.985, 0.70), (-2.03, 0.60)], mat=AMB)
        p['R'].region([(0.47, 0.665), (0.45, 0.83), (2, 0.85), (2, 0.665)], mat=REDL); p['R'].region([(0.47, 0.665), (0.46, 0.725), (0.60, 0.725), (0.60, 0.665)], mat=REVL); p['S'].region([(2.13, 0.68), (2.19, 0.845), (9, 0.85), (9, 0.665)], mat=REDL)
        if det == 0: p['F'].region([(-1, 0.605), (-1, 0.715), (0.355, 0.705), (0.375, 0.605)], mat=BLK, part=0, z=-0.012); p['F'].region([(-1, 0.26), (-1, 0.36), (0.50, 0.36), (0.55, 0.26)], mat=BLK, part=BUMPF, z=-0.02)
        det == 0 and p['S'].creases.append([(-1.95, 0.70), (-1.0, 0.725), (1.0, 0.745), (2.1, 0.745)])
    def paint(c, cv, X0):
        S, T, F, R = (cv[k] for k in 'STFR'); HL = [(0.43, 0.615), (0.41, 0.70), (0.60, 0.745), (2, 0.755), (2, 0.60), (0.6, 0.60)]; lens(F, HL); F.bowl((0.52, 0.665), 0.052); F.bowl((0.665, 0.675), 0.060); lens(S, [(-2.45, 0.60), (-2.45, 0.757), (-2.10, 0.762), (-2.10, 0.60)]); lens(S, [(-2.10, 0.603), (-2.09, 0.762), (-2.03, 0.765), (-1.985, 0.70), (-2.03, 0.60)], '#c8701c'); S.poly([(-2.09, 0.62), (-2.08, 0.745), (-2.04, 0.75), (-2.0, 0.70), (-2.04, 0.62)], 1, '#e08a24', 0, 1.0)
        F.bars(-0.1, 0.355, 0.612, 0.708, 6); F.line([(0.0, 0.71), (0.355, 0.705), (0.372, 0.607), (0, 0.607)], 0.012, 6.0, 0.0, col='#c4c8c9'); F.mesh([(-0.1, 0.262), (-0.1, 0.358), (0.50, 0.358), (0.548, 0.262)]); F.line([(0, 0.262), (0.548, 0.262), (0.50, 0.358), (0, 0.358)], 0.006, -4, 0.7); F.line([(0.0, 0.47), (0.95, 0.47)], 0.012, -4.0, 0.45); F.disc((0.0, 0.66), 0.03, 5.0, '#d5d8d9')
        [cv_.line(P, 0.022, 5.0, 0.0, col='#17191a') for cv_, P in ((F, [(0.0, 0.50), (0.95, 0.50)]), (R, [(0.0, 0.50), (0.95, 0.50)]), (S, [(-2.5, 0.50), (-1.80, 0.50)]), (S, [(1.75, 0.50), (2.6, 0.50)]))]; S.line([(-1.03, 0.545), (0.97, 0.56)], 0.032, 6.0, 0.0, col='#1a1c1d')
        red(R, [(0.47, 0.727), (0.45, 0.83), (0.95, 0.85), (0.95, 0.665), (0.605, 0.665), (0.605, 0.727)], 4); lens(R, [(0.47, 0.665), (0.46, 0.725), (0.60, 0.725), (0.60, 0.665)], '#c9cccb'); R.poly([(0.48, 0.672), (0.472, 0.718), (0.592, 0.718), (0.592, 0.672)], 1, '#dfe2e0', 0, 1.0); red(S, [(2.13, 0.68), (2.19, 0.845), (2.6, 0.85), (2.6, 0.665)], 4); R.poly([(-0.1, 0.625), (0.24, 0.625), (0.24, 0.835), (-0.1, 0.835)], -9, None, 0.12); R.line([(0.0, 0.845), (0.3, 0.845)], 0.018, 5, 0.1, col='#cfd2d3')
        S.line([(-1.95, 0.70), (-1.0, 0.725), (1.0, 0.745), (2.1, 0.745)], 0.014, 3.0, 0.0); fuel_door(S, 1.72, 0.80); T.line([(-2.05, 0.40), (-1.05, 0.50)], 0.02, 4, 0.0); [T.line([(-0.2 + 0.0, 0.58), (0.95, 0.56)], 0.012, -4, 0.5)]
    def extras(C, c, lod): std_extras(C, c, lod, (0, 0.415), (0, 0.735), (0.45,), (0.02, 0.80), (0.97, 0.81), (-0.70, 0.965), -0.9, (-0.62, 1.75, 0.95))
    return dict(name='corvane', plan=[(-2.33, 0.80), (-1.9, 0.875), (-1.3, 0.908), (0, 0.918), (1.2, 0.912), (1.9, 0.88), (2.42, 0.81)], sec=[(0.16, 0.085), (0.24, 0.04), (0.33, 0.012), (0.46, 0.003), (0.60, 0.0), (0.70, 0.004), (0.80, 0.022), (0.90, 0.045), (1.02, 0.085)], top=[(-2.33, 0.70), (-2.22, 0.765), (-2.0, 0.815), (-1.6, 0.86), (-1.2, 0.892), (-0.9, 0.912), (0.3, 0.94), (1.5, 0.965), (2.0, 0.970), (2.28, 0.955), (2.42, 0.925)], nose=[(0.16, -2.18), (0.26, -2.30), (0.38, -2.345), (0.54, -2.345), (0.585, -2.315), (0.70, -2.295), (0.80, -2.24)], tail=[(0.16, 2.24), (0.28, 2.39), (0.42, 2.43), (0.57, 2.43), (0.625, 2.395), (0.8, 2.385), (0.95, 2.35)], crown=0.045, sweepf=0.21, sweepr=0.13, r=0.055, bottom=0.19, axles=(-1.42, 1.36), wheel=(0.325, 0.215, ('mid', 'seven')), arch=0.378, belt=0.925,
        cab=dict(plan=[(-1.1, 0.74), (-0.4, 0.795), (0.6, 0.80), (1.3, 0.775), (1.8, 0.72)], sec=[(0.84, 0.0), (0.95, 0.004), (1.12, 0.05), (1.28, 0.112), (1.40, 0.178)], top=[(-0.5, 1.37), (-0.15, 1.425), (0.2, 1.447), (0.6, 1.443), (1.0, 1.41), (1.3, 1.36)], nose=[(0.84, -1.13), (0.93, -0.985), (1.15, -0.615), (1.3, -0.35), (1.42, -0.12)], tail=[(0.88, 1.83), (1.0, 1.66), (1.18, 1.40), (1.33, 1.15), (1.42, 0.97)], bottom=0.86, kf=0.52, kr=0.56, sweepf=0.14, sweepr=0.11, apost=0.055, cpost=0.075), doors=dict(cuts=[(-0.98, -0.93), (0.13, 0.15), (1.10, 1.17)], low=0.265), posts=[([(1.0, 0.8), (0.98, 1.5)], 0.02)], hood=pl((-2.26, -0.1), (-2.26, 0.60), (-2.1, 0.70), (-1.0, 0.765), (-0.98, -0.1)), trunk=(pl((1.66, -0.1), (1.69, 0.715), (2.6, 0.67), (2.6, -0.1)), pl((-0.1, 0.60), (0.44, 0.60), (0.43, 0.84), (0.68, 0.88), (0.68, 1.2), (-0.1, 1.2))), bump=(0.588, 0.615), faces=faces_, paint=paint, extras=extras, seat=(0.37, 0.50, -0.02), meta=dict(mass=1550, kind='car', seats=4))
def lettering(c, cv, X0):
    """Runs the livery painter once on scratch canvases to learn which words it wants, then sets them in the free atlas corner."""
    import copy
    if not (c.get('draw') or c['name'] in ('taxi', 'police')): return []
    class Rec:
        def __init__(s): s.decals = []
        def __getattr__(s, k): return lambda *a, **q: s
    S = Rec(); O = Rec(); fake = dict(S=S, T=O, F=O, R=O); n0 = globals()['clip']; globals()['clip'] = lambda *a: None
    for q in (O, S): q.x0, q.x1, q.y0, q.y1, q.k = -9, 9, 0, 4, 100; q.E = q.C = q.H = q.G = Image.new('L', (4, 4))
    red0 = globals()['red']; globals()['red'] = lambda *a, **k: None
    try: (c['draw'](c, fake, X0) if c.get('draw') else c['paint'](c, fake, X0))
    finally: globals()['clip'] = n0; globals()['red'] = red0
    out = []; y = X0[1] + 134; im = c['extra_im'][0]; d = ImageDraw.Draw(im); W_ = im.size[0]
    for t, l, h, z, col, bg in S.decals:
        f = font(34 if len(t) > 6 else 44); x0, y0, x1, y1 = f.getbbox(t); w, hh = x1 - x0 + 6, y1 - y0 + 6
        if w > W_: f = font(int(34 * W_ / w) - 1); x0, y0, x1, y1 = f.getbbox(t); w, hh = x1 - x0 + 6, y1 - y0 + 6
        yy = y - X0[1]; e = Image.new('RGBA', (w, hh), rgba(col)[:3] + (0,)); ImageDraw.Draw(e).text((3 - x0, 3 - y0), t, font=f, fill=rgba(col)); im.paste(e, (0, yy)); out.append((l, h, z, w / hh * z, ((X0[0]) / 1024, y / 1024, (X0[0] + w) / 1024, (y + hh) / 1024), bg)); y += hh + 3
    return out
def put_letters(C, c, dec, body, cab, dp, parts, prt):
    for l, h, z, w, uv, bg in dec:
        n = max(2, int(w / 0.12)); u0, v0, u1, v1 = uv; sh = body if h < float(body.top(l)) - 0.05 else cab; own = next((prt[i][0] for i, q in enumerate(dp) if q.contains(sg.Point(l, h))), 0)
        for sd in (1, -1):
            L = np.linspace(l - w / 2, l + w / 2, n + 1); P = []; N = []; U = []
            for i, a in enumerate(L):
                for hh, v in ((h - z / 2, v1), (h + z / 2, v0)): x = float(sh.side(np.array([a]), np.array([hh]))[0]); m = sh.normal(np.array([a]), np.array([x]), np.array([hh]))[0]; P.append(((x + 0.004) * sd, hh, -a)); N.append((m[1] * sd, m[2], -m[0])); t = (a - L[0]) / w; U.append((u0 + (u1 - u0) * (t if sd > 0 else 1 - t), v))
            F = [f for i in range(n) for f in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))]; P = np.array(P); f = P[np.array(F)]; k = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 0].sum() * sd; F = np.array(F) if k < 0 else np.array(F)[:, ::-1]; C.put('body', P, np.array(N), np.array(U), PAINT if bg is None else 13, 0.22, 0, srgb(bg or '#ffffff'), parts.get(own, own) if sd < 0 else own, F)
# ------------------------------------------------------------------ declarative faces: lamps, grilles, trims
CHROME_ = (KIT, 0.12, 1, '#cfd3d4'); PLAST = (KIT, 0.72, 0, '#1d1f20'); LINEN = None
def ell(cx, cy, rx, ry=None, n=20, p=2.0): ry = ry or rx; t = np.linspace(0, 2 * pi, n, endpoint=False); return [(cx + rx * np.sign(cos(a)) * abs(cos(a)) ** (2 / p), cy + ry * np.sign(sin(a)) * abs(sin(a)) ** (2 / p)) for a in t]
def clip(cv, P, fn):
    keep = {k: np.asarray(getattr(cv, k)).copy() for k in 'HCEG'}; fn(); m = Image.new('L', cv.C.size, 0); ImageDraw.Draw(m).polygon(cv.px(P), fill=255); m = np.asarray(m) > 0
    for k in 'HCEG': n = np.asarray(getattr(cv, k)).copy(); n[~m] = keep[k][~m]; setattr(cv, k, Image.fromarray(n))
def draw(cv, P, k, o):
    k = k if isinstance(k, tuple) else (k,); q = k[0]; x0, y0, x1, y1 = sg.Polygon(P).bounds; x0, x1 = max(x0, cv.x0 + 0.0), min(x1, cv.x1)
    if q == 'bowls': lens(cv, P, o.get('col', '#2b2e30')); [cv.bowl((a, b), r) for a, b, r in k[1]]
    elif q == 'round': cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2; cv.disc((cx, cy), r * 1.12, 4.0, '#c9cdce', 0.0); cv.bowl((cx, cy), r * 0.96)
    elif q == 'led':
        lens(cv, P, '#15171a'); [cv.bowl((a, b), r) for a, b, r in (k[2] if len(k) > 2 else ())]
        for L in k[1]: cv.line(L, 0.018, 3.0, 0.0, col='#eef3f5'); ImageDraw.Draw(cv.E).line(cv.px(L), fill=255, width=max(1, int(0.018 * cv.k)))
    elif q == 'red': red(cv, P, *(k[1:] or (4,)))
    elif q == 'rings':
        lens(cv, P, '#170505') if len(k) > 1 and k[1] else None; cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) / 2; cv.disc((cx, cy), r, -2, '#5e0d0b', 0.0, 0.4); cv.disc((cx, cy), r * 0.86, 3, '#b01b15', 0.0, 1.0); cv.disc((cx, cy), r * 0.42, -3, '#4a0b0a', 0.0, 0.25); cv.disc((cx, cy), r * 0.26, 1, '#c8cbca', 0.0, 0.1)
    elif q == 'amber': lens(cv, P, '#b8651a'); g = sg.Polygon(P).buffer(-0.012); g.geom_type == 'Polygon' and not g.is_empty and cv.poly(g.exterior.coords, 1, '#e08a24', 0.0, 1.0)
    elif q == 'white': lens(cv, P, '#c9cccb'); g = sg.Polygon(P).buffer(-0.01); g.geom_type == 'Polygon' and not g.is_empty and cv.poly(g.exterior.coords, 1, '#e2e5e3', 0.0, 1.0)
    elif q in ('bars', 'vbars'): clip(cv, P, lambda: cv.bars(x0, x1, y0, y1, k[1], q == 'vbars', *(k[2:]))); o.get('rim') and cv.line(P, 0.014, 6.0, 0.0, True, o['rim'])
    elif q == 'mesh': cv.mesh(P, *(k[1:])); cv.line(P, 0.006, -4, 0.7, True); o.get('rim') and cv.line(P, 0.014, 6.0, 0.0, True, o['rim'])
    elif q == 'fill': cv.poly(P, o.get('d'), k[1], 0.0)
def std(c):
    it = c['items']
    def faces_(c_, p, det):
        for q in it:
            v, P, m, k = q[:4]; o = q[4] if len(q) > 4 else {}
            if m is None or (det and m is BLK and not o.get('far')): continue
            gl = m is GLS; p[v].region(P, mat=m, part=o.get('part', 0), z=o.get('z', 0.0), surf='glass' if gl else 'body', gid=o.get('gid', 5 if gl else 0))
    def paint(c_, cv, X0):
        for q in it:
            if q[3]: draw(cv[q[0][-1]], q[1], q[3], q[4] if len(q) > 4 else {})
        for q in c.get('lines', ()): v, P, w, d = q[:4]; cv[v].line(P, w, d, q[5] if len(q) > 5 else (0.0 if d > 0 else 0.6), col=q[4] if len(q) > 4 else None)
        c.get('draw') and c['draw'](c, cv, X0)
    c.setdefault('faces', faces_); c.setdefault('paint', paint); return c
def tail_spoiler(M, c, l, w, h, up=0.0, chord=0.2, mat=PAINTM, struts=True):
    pr = [(-chord / 2, 0.0), (-chord * 0.42, 0.02), (0, 0.032), (chord * 0.38, 0.026), (chord / 2, 0.036), (chord / 2, 0.024), (0, 0.0), (-chord * 0.4, -0.008)]; M.prism([(l + a, h + up + b) for a, b in pr], w * 2, 'x', (-w, 0, 0), mat, 0.004)
    if struts: [M.box((s * w * 0.62 - 0.02, l - 0.07, h - 0.04), (s * w * 0.62 + 0.02, l + 0.06, h + up + 0.01), 0.008, mat) for s in (1, -1)]
def lightbar(M, l, h, w=0.56, mode='police'):
    M.box((-w, l - 0.12, h), (w, l + 0.12, h + 0.035), 0.012, DKT); a = Mat('#c02018', 0.08, 0, 0, 0, 0, BEACR); b = Mat('#1840c0', 0.08, 0, 0, 0, 0, BEACB)
    for s, m in ((1, a), (-1, b if mode == 'police' else a)): q = Mesh(); q.box((0.10, l - 0.105, h + 0.035), (w - 0.01, l + 0.105, h + 0.125), 0.028, m, seg=2); M.merge(q, None, None, (s, 1, 1))
    M.box((-0.10, l - 0.1, h + 0.035), (0.10, l + 0.1, h + 0.11), 0.01, Mat('#d8dadb', 0.3)); [M.box((s * w * 0.8 - 0.03, l - 0.05, h - 0.05), (s * w * 0.8 + 0.03, l + 0.05, h + 0.01), 0.004, DKT) for s in (1, -1)]
AMBER_B = Mat('#e07a10', 0.1, 0, 0, 0, 0, 12)
# ------------------------------------------------------------------ PIPKIN: three-door town hatchback
@car
def pipkin():
    HL = [(0.36, 0.665), (0.39, 0.765), (0.50, 0.815), (0.64, 0.825), (2, 0.82), (2, 0.65), (0.50, 0.635)]
    return std(dict(name='pipkin', plan=[(-1.84, 0.70), (-1.5, 0.79), (-1.0, 0.832), (0, 0.845), (1.1, 0.845), (1.6, 0.815), (1.9, 0.76)], sec=[(0.15, 0.075), (0.24, 0.035), (0.34, 0.01), (0.48, 0.002), (0.62, 0), (0.74, 0.006), (0.86, 0.03), (0.96, 0.065), (1.05, 0.10)], top=[(-1.84, 0.72), (-1.72, 0.80), (-1.5, 0.865), (-1.1, 0.925), (-0.8, 0.95), (0.6, 0.965), (1.5, 0.975), (1.9, 0.97)], nose=[(0.15, -1.68), (0.25, -1.79), (0.38, -1.83), (0.52, -1.835), (0.62, -1.82), (0.74, -1.78), (0.85, -1.70)], tail=[(0.15, 1.74), (0.28, 1.87), (0.42, 1.90), (0.55, 1.90), (0.61, 1.872), (0.8, 1.865), (1.0, 1.84)], crown=0.05, sweepf=0.26, sweepr=0.13, r=0.07, bottom=0.18, axles=(-1.17, 1.20), wheel=(0.295, 0.185, ('mid', 'steelie')), hubcol='#8f9496', arch=0.345, belt=0.945,
        cab=dict(plan=[(-1.1, 0.68), (-0.4, 0.745), (0.5, 0.758), (1.2, 0.745), (1.75, 0.69)], sec=[(0.86, 0), (0.97, 0.004), (1.15, 0.04), (1.32, 0.10), (1.44, 0.165)], top=[(-0.5, 1.38), (-0.1, 1.45), (0.3, 1.478), (0.8, 1.475), (1.3, 1.452), (1.6, 1.42)], nose=[(0.86, -1.06), (0.95, -0.93), (1.2, -0.54), (1.35, -0.30), (1.46, -0.10)], tail=[(0.92, 1.83), (1.1, 1.76), (1.3, 1.645), (1.45, 1.51)], bottom=0.90, kf=0.52, kr=0.85, sweepf=0.15, sweepr=0.13, sr=1.2, cpost=0.085, rtop=0.03), doors=dict(cuts=[(-0.83, -0.79), (0.40, 0.44)], low=0.26), hood=pl((-1.75, -0.1), (-1.75, 0.50), (-1.6, 0.62), (-0.92, 0.69), (-0.88, -0.1)), trunk=(None, pl((-0.1, 0.61), (0.545, 0.61), (0.535, 1.2), (-0.1, 1.2))), hatch=True, hatch_l=1.5, rglass_part=TRUNK, rbelt=1.0, bump=(0.605, 0.605),
        items=[('F', HL, LAMP, ('bowls', [(0.475, 0.725, 0.062), (0.60, 0.735, 0.052)])), ('S', [(-9, 0.645), (-9, 0.82), (-1.52, 0.815), (-1.46, 0.75), (-1.56, 0.66)], LAMP, ('bowls', [])), ('S', [(-1.585, 0.665), (-1.56, 0.805), (-1.52, 0.815), (-1.46, 0.75), (-1.56, 0.66)], AMB, 'amber'), ('F', [(-1, 0.65), (-1, 0.715), (0.29, 0.71), (0.32, 0.65)], BLK, ('mesh', 0.02)), ('F', [(-1, 0.25), (-1, 0.42), (0.42, 0.42), (0.50, 0.25)], BLK, ('mesh', 0.024), dict(part=BUMPF, z=-0.02)), ('F', ell(0.62, 0.36, 0.05), LAMP, 'round', dict(part=BUMPF)), ('R', [(0.56, 0.64), (0.55, 0.93), (2, 0.95), (2, 0.64)], REDL, ('red', 5)), ('S', [(1.74, 0.65), (1.79, 0.93), (9, 0.95), (9, 0.64)], REDL, ('red', 5)), ('R', [(0.40, 0.42), (0.40, 0.48), (0.58, 0.48), (0.58, 0.42)], REVL, 'white', dict(part=BUMPR))],
        lines=[('F', [(0, 0.50), (0.9, 0.50)], 0.014, -4.0), ('R', [(0, 0.50), (0.9, 0.50)], 0.014, -4.0), ('S', [(-1.5, 0.70), (-0.6, 0.72), (0.9, 0.76), (1.7, 0.80)], 0.016, 3.0), ('T', [(-1.6, 0.36), (-0.95, 0.42)], 0.02, 4.0), ('S', [(-0.8, 0.36), (0.42, 0.37)], 0.03, 5.0, '#1a1c1d')], draw=lambda c, cv, X0: (fuel_door(cv['S'], 1.38, 0.80), cv['F'].disc((0, 0.765), 0.032, 5.0, '#d5d8d9'), cv['R'].disc((0, 0.93), 0.03, 5.0, '#d5d8d9'))[0],
        extras=lambda C, c, lod: (std_extras(C, c, lod, (0, 0.47), (0, 0.735), (0.42,), (0.30, 0.83), (0, 0), (-0.60, 0.985), -0.8, (0.0, 1.38, 1.475)), lod == 0 and (lambda M: (tail_spoiler(M, c, 1.56, 0.54, c['fn']['cup'](1.46, 0.4) - 0.022, 0.0, 0.17, struts=False), C.kit(M, TRUNK)))(Mesh()))[0], seat=(0.34, 0.50, -0.02), pitch=0.80, inw=0.62, meta=dict(mass=1050, kind='car', seats=4)))
# ------------------------------------------------------------------ VANTRO: front-engined GT coupe
def hump(l0, w0, sl, sw, a): return lambda l, w: a * np.exp(-((l - l0) / sl) ** 2 - ((np.abs(w) - w0) / sw) ** 2)
@car
def vantro():
    h1, h2 = hump(-1.35, 0.72, 0.42, 0.14, 0.035), hump(1.28, 0.74, 0.40, 0.14, 0.03)
    return std(dict(name='vantro', plan=[(-2.2, 0.74), (-1.8, 0.85), (-1.3, 0.905), (-0.4, 0.892), (0.5, 0.90), (1.3, 0.935), (1.8, 0.91), (2.25, 0.80)], sec=[(0.12, 0.10), (0.2, 0.05), (0.3, 0.015), (0.42, 0.0), (0.55, 0.006), (0.66, 0.01), (0.76, 0.03), (0.86, 0.07), (0.96, 0.12)], top=[(-2.2, 0.60), (-2.05, 0.67), (-1.7, 0.745), (-1.2, 0.80), (-0.8, 0.835), (0, 0.86), (1.0, 0.90), (1.6, 0.93), (2.05, 0.948), (2.25, 0.935)], nose=[(0.12, -2.06), (0.2, -2.18), (0.32, -2.23), (0.45, -2.235), (0.56, -2.20), (0.66, -2.12)], tail=[(0.15, 2.02), (0.28, 2.18), (0.45, 2.24), (0.6, 2.25), (0.78, 2.25), (0.93, 2.275)], crown=0.06, modt=lambda l, w: h1(l, w) + h2(l, w), sweepf=0.24, sweepr=0.15, r=0.05, bottom=0.15, axles=(-1.36, 1.30), wheel=(0.335, 0.25, ('low', 'twin5')), arch=0.372, flare=0.024, belt=0.87,
        cab=dict(plan=[(-0.9, 0.70), (-0.3, 0.755), (0.5, 0.76), (1.2, 0.70), (2.0, 0.58)], sec=[(0.78, 0), (0.88, 0.006), (1.02, 0.05), (1.15, 0.12), (1.25, 0.20)], top=[(-0.4, 1.20), (-0.05, 1.265), (0.25, 1.285), (0.6, 1.275), (1.1, 1.215), (1.6, 1.11), (2.0, 1.0)], nose=[(0.76, -0.98), (0.85, -0.80), (1.05, -0.40), (1.18, -0.12), (1.27, 0.12)], tail=[(0.84, 2.12), (0.95, 1.85), (1.08, 1.5), (1.18, 1.18), (1.26, 0.88)], bottom=0.80, kf=0.46, kr=0.36, sweepf=0.16, sweepr=0.12, sf=2.3, sr=2.9, cpost=0.10), rbelt=0.985, doors=dict(cuts=[(-0.62, -0.58), (0.66, 0.74)], low=0.25), hood=pl((-2.02, -0.1), (-2.02, 0.46), (-1.85, 0.60), (-0.86, 0.66), (-0.82, -0.1)), trunk=(pl((1.93, -0.1), (1.95, 0.58), (2.6, 0.55), (2.6, -0.1)), pl((-0.1, 0.70), (0.56, 0.70), (0.58, 1.2), (-0.1, 1.2))), bump=(0.545, 0.60), twin=True,
        items=[('F', [(0.36, 0.575), (0.44, 0.635), (0.62, 0.665), (2, 0.70), (2, 0.59), (0.62, 0.565)], LAMP, ('led', [[(0.42, 0.588), (0.62, 0.592), (0.95, 0.615)]], [(0.54, 0.622, 0.028), (0.64, 0.632, 0.028)])), ('S', [(-9, 0.585), (-9, 0.72), (-1.80, 0.735), (-1.72, 0.71), (-1.9, 0.605)], LAMP, ('led', [[(-2.2, 0.615), (-1.92, 0.625), (-1.77, 0.70)]])), ('F', [(-1, 0.19), (-1, 0.485), (0.32, 0.485), (0.47, 0.33), (0.43, 0.19)], BLK, ('mesh', 0.026), dict(part=BUMPF, z=-0.03, far=1, rim='#2a2d2f')), ('F', [(0.56, 0.22), (0.54, 0.37), (0.68, 0.40), (0.74, 0.24)], BLK, ('mesh', 0.022), dict(part=BUMPF, z=-0.02)), ('R', [(0.20, 0.795), (0.20, 0.865), (2, 0.90), (2, 0.80)], REDL, ('red', 2)), ('S', [(2.02, 0.805), (2.07, 0.89), (9, 0.9), (9, 0.8)], REDL, ('red', 2)), ('R', [(-1, 0.14), (-1, 0.34), (0.52, 0.34), (0.62, 0.14)], BLK, ('vbars', 7, 0.25), dict(part=BUMPR, z=-0.01, far=1)), ('R', [(0.58, 0.42), (0.58, 0.47), (0.74, 0.48), (0.74, 0.43)], REVL, 'white', dict(part=BUMPR)), ('S', [(-0.86, 0.50), (-0.80, 0.66), (-0.70, 0.67), (-0.74, 0.50)], BLK, ('mesh', 0.02))],
        lines=[('S', [(-0.70, 0.56), (0.7, 0.60), (1.0, 0.66)], 0.02, -4.0), ('T', [(-1.95, 0.24), (-1.4, 0.30), (-0.86, 0.36)], 0.024, 5.0), ('S', [(-0.98, 0.24), (0.92, 0.25)], 0.03, 5.0, '#141617')], draw=lambda c, cv, X0: (fuel_door(cv['S'], 1.62, 0.80, 0.06), cv['F'].disc((0, 0.575), 0.028, 5.0, '#d5d8d9'))[0],
        extras=lambda C, c, lod: (std_extras(C, c, lod, (0, 0.33), (0, 0.51), (0.40, 0.50), (0.48, 0.755), (0, 0), (-0.42, 0.895), -0.72), lod == 0 and (lambda M: (tail_spoiler(M, c, 2.17, 0.60, c['fn']['up'](2.12, 0.5) - 0.018, 0.0, 0.14, struts=False), C.kit(M, TRUNK)))(Mesh()))[0], plate_part=BUMPR, seat=(0.36, 0.40, 0.18), rows=1, cab_l=(-0.95, 1.15), inw=0.60, trim=Mat('#5a2a1c', 0.6, 0, 'leather'), meta=dict(mass=1420, kind='sport', seats=2)))
# ------------------------------------------------------------------ SERRANO X: mid-engined supercar
@car
def serrano():
    h1, h2 = hump(-1.38, 0.78, 0.40, 0.15, 0.055), hump(1.28, 0.80, 0.42, 0.16, 0.05)
    def ex(C, c, lod):
        std_extras(C, c, lod, (0, 0.225), (0, 0.415), (0.12,), (0.24, 0.68), (0, 0), (-0.62, 0.80), -1.0); M = Mesh(); tail_spoiler(M, c, 2.02, 0.80, 0.88, 0.17, 0.24)
        if lod == 0:
            [M.box((s * 0.80 - 0.006, 1.90, 0.98), (s * 0.80 + 0.006, 2.16, 1.10), 0.004, PAINTM) for s in (1, -1)]; [M.box((-0.42 + 0.05 * i, 0.95 + 0.17 * i, c['fn']['cup'](0.95 + 0.17 * i, 0) - 0.012), (0.42 - 0.05 * i, 1.03 + 0.17 * i, c['fn']['cup'](0.95 + 0.17 * i, 0) + 0.012), 0.004, DKT) for i in range(5)]
        C.kit(M)
    return std(dict(name='serrano', plan=[(-2.2, 0.80), (-1.8, 0.92), (-1.3, 0.975), (-0.5, 0.95), (0.3, 0.955), (1.2, 0.995), (1.7, 0.985), (2.2, 0.90)], sec=[(0.1, 0.10), (0.16, 0.05), (0.26, 0.01), (0.38, 0), (0.5, 0.012), (0.62, 0.015), (0.74, 0.04), (0.84, 0.08), (0.95, 0.14)], top=[(-2.2, 0.46), (-2.0, 0.53), (-1.6, 0.635), (-1.2, 0.715), (-0.9, 0.76), (-0.2, 0.80), (0.6, 0.85), (1.2, 0.885), (1.8, 0.90), (2.2, 0.885)], nose=[(0.1, -2.08), (0.17, -2.2), (0.28, -2.225), (0.38, -2.2), (0.48, -2.13)], tail=[(0.14, 2.0), (0.3, 2.16), (0.5, 2.2), (0.7, 2.2), (0.88, 2.17)], crown=0.05, modt=lambda l, w: h1(l, w) + h2(l, w), sweepf=0.30, sweepr=0.13, r=0.045, bottom=0.12, axles=(-1.36, 1.26), wheel=(0.335, 0.27, ('low', 'ten')), hubcol='#74797c', arch=0.366, flare=0.026, belt=0.80,
        cab=dict(plan=[(-1.1, 0.72), (-0.4, 0.765), (0.3, 0.75), (1.0, 0.64), (1.9, 0.5)], sec=[(0.68, 0), (0.8, 0.01), (0.92, 0.07), (1.02, 0.15), (1.1, 0.24)], top=[(-0.5, 1.04), (-0.15, 1.115), (0.15, 1.135), (0.5, 1.12), (1.0, 1.05), (1.6, 0.95), (1.9, 0.90)], nose=[(0.68, -1.22), (0.76, -1.02), (0.92, -0.58), (1.03, -0.24), (1.11, 0.05)], tail=[(0.80, 2.0), (0.9, 1.6), (1.0, 1.15), (1.08, 0.8), (1.12, 0.55)], bottom=0.70, kf=0.42, kr=0.32, sweepf=0.18, sweepr=0.10, r=0.045, sf=2.8, sr=3.8, cpost=0.10), rbelt=0.93, doors=dict(cuts=[(-0.80, -0.72), (0.42, 0.50)], low=0.22), hood=pl((-1.95, -0.1), (-1.95, 0.40), (-1.75, 0.52), (-1.12, 0.56), (-1.08, -0.1)), bump=(0.40, 0.46), twin=True, dlo=sg.box(-9, 0, 0.62, 9),
        items=[('T', [(-1.97, 0.58), (-1.72, 0.62), (-1.40, 0.76), (-1.46, 0.86), (-1.74, 0.85), (-1.94, 0.74)], LAMP, ('led', [[(-1.90, 0.62), (-1.70, 0.66), (-1.46, 0.77)]], [(-1.80, 0.73, 0.045), (-1.66, 0.755, 0.040)])), ('F', [(-1, 0.13), (-1, 0.285), (0.34, 0.285), (0.40, 0.13)], BLK, ('mesh', 0.024), dict(part=BUMPF, z=-0.03, far=1)), ('F', [(0.50, 0.15), (0.47, 0.31), (0.78, 0.35), (0.80, 0.17)], BLK, ('mesh', 0.024), dict(part=BUMPF, z=-0.03, far=1)), ('S', [(0.60, 0.38), (0.68, 0.66), (0.94, 0.73), (0.90, 0.46)], BLK, ('mesh', 0.026), dict(z=-0.035, far=1)), ('R', [(-1, 0.52), (-1, 0.755), (2, 0.755), (2, 0.52)], BLK, ('mesh', 0.03), dict(z=-0.02, far=1)), ('R', ell(0.48, 0.64, 0.088), REDL, 'rings'), ('R', ell(0.69, 0.64, 0.088), REDL, 'rings'), ('R', [(-1, 0.13), (-1, 0.33), (0.66, 0.33), (0.74, 0.13)], BLK, ('vbars', 9, 0.2), dict(part=BUMPR, far=1)), ('R', [(0.24, 0.60), (0.24, 0.66), (0.36, 0.66), (0.36, 0.60)], REVL, 'white')],
        lines=[('S', [(-0.95, 0.34), (0.4, 0.44), (0.66, 0.52)], 0.024, -5.0), ('S', [(-1.0, 0.19), (0.88, 0.20)], 0.035, 5.0, '#121415'), ('T', [(-1.95, 0.20), (-1.12, 0.30)], 0.024, 5.0)], extras=ex, plate_part=BUMPR, seat=(0.36, 0.30, 0.0), rows=1, cab_l=(-1.15, 0.72), inw=0.60, trim=Mat('#1c1d1f', 0.6, 0, 'leather'), meta=dict(mass=1380, kind='super', seats=2)))
# ------------------------------------------------------------------ HIGHMOOR: large SUV
@car
def highmoor():
    ar_ = lambda l: sg.Point(l, 0.385).buffer(0.51).intersection(sg.box(-9, 0, 9, 9))
    def ex(C, c, lod):
        std_extras(C, c, lod, (0, 0.60), (0, 0.92), (0.5,), (0.02, 1.02), (1.02, 1.03), (-0.72, 1.185), -0.98); M = Mesh()
        for s in (1, -1): M.tube([(s * 0.66, -0.15, 1.80), (s * 0.67, -0.02, 1.862), (s * 0.67, 1.85, 1.862), (s * 0.66, 2.0, 1.80)], 0.017, 6 if lod == 0 else 4, DKT)
        if lod == 0: [M.box((-0.67, y - 0.02, 1.85), (0.67, y + 0.02, 1.872), 0.006, DKT) for y in (0.35, 1.45)]; [M.tube([(s * 1.0, -0.86, 0.40), (s * 1.03, -0.8, 0.385), (s * 1.03, 0.85, 0.385), (s * 1.0, 0.92, 0.40)], 0.035, 6, DKT) for s in (1, -1)]; tail_spoiler(M, c, 2.20, 0.62, c['fn']['cup'](2.08, 0.5) - 0.02, 0.0, 0.2, struts=False)
        C.kit(M)
    lo = [('S', sg.box(-9, 0, 9, 0.46), PLAST, None, dict(far=1)), ('S', ar_(-1.45), PLAST, None, dict(far=1)), ('S', ar_(1.45), PLAST, None, dict(far=1)), ('F', sg.box(-1, 0, 3, 0.47), PLAST, None, dict(part=BUMPF, far=1)), ('R', sg.box(-1, 0, 3, 0.52), PLAST, None, dict(part=BUMPR, far=1))]
    return std(dict(name='highmoor', plan=[(-2.32, 0.84), (-2.0, 0.93), (-1.5, 0.975), (0, 0.985), (1.5, 0.98), (2.1, 0.95), (2.5, 0.88)], sec=[(0.28, 0.06), (0.36, 0.03), (0.5, 0.008), (0.68, 0), (0.85, 0), (0.98, 0.012), (1.1, 0.04), (1.2, 0.08)], top=[(-2.32, 1.00), (-2.2, 1.05), (-1.9, 1.085), (-1.4, 1.11), (-1.1, 1.12), (0.5, 1.14), (2.5, 1.14)], nose=[(0.28, -2.20), (0.38, -2.32), (0.55, -2.36), (0.72, -2.36), (0.78, -2.325), (0.98, -2.30), (1.08, -2.24)], tail=[(0.3, 2.38), (0.42, 2.5), (0.6, 2.53), (0.72, 2.53), (0.76, 2.49), (1.1, 2.47), (1.2, 2.46)], crown=0.03, sweepf=0.16, sweepr=0.09, r=0.055, bottom=0.32, axles=(-1.45, 1.45), wheel=(0.385, 0.255, ('mid', 'six')), arch=0.445, flare=0.03, belt=1.135,
        cab=dict(plan=[(-1.1, 0.80), (-0.5, 0.86), (1.0, 0.87), (2.0, 0.85), (2.4, 0.82)], sec=[(1.05, 0), (1.18, 0.004), (1.4, 0.04), (1.6, 0.09), (1.78, 0.16)], top=[(-0.6, 1.70), (-0.2, 1.785), (0.2, 1.815), (1.0, 1.82), (1.9, 1.80), (2.3, 1.77)], nose=[(1.05, -1.16), (1.16, -1.04), (1.4, -0.74), (1.6, -0.50), (1.76, -0.30)], tail=[(1.08, 2.44), (1.3, 2.37), (1.55, 2.27), (1.76, 2.16)], bottom=1.08, kf=0.62, kr=0.9, sweepf=0.12, sweepr=0.07, sf=1.6, sr=1.1, cpost=0.10, rtop=0.03), posts=[([(1.36, 0.9), (1.30, 2.0)], 0.03)], doors=dict(cuts=[(-0.92, -0.90), (0.20, 0.21), (1.20, 1.26)], low=0.47), hood=pl((-2.2, -0.1), (-2.2, 0.62), (-2.05, 0.75), (-1.05, 0.82), (-1.03, -0.1)), trunk=(None, pl((-0.1, 0.765), (0.685, 0.765), (0.685, 1.3), (-0.1, 1.3))), hatch=True, hatch_l=2.15, rglass_part=TRUNK, rbelt=1.19, bump=(0.77, 0.755),
        items=lo + [('F', [(0.52, 0.805), (0.52, 0.975), (2, 0.985), (2, 0.80)], LAMP, ('bowls', [(0.61, 0.89, 0.066), (0.745, 0.89, 0.058)])), ('S', [(-9, 0.80), (-9, 0.985), (-2.10, 0.98), (-2.06, 0.80)], AMB, 'amber'), ('F', [(-1, 0.80), (-1, 0.985), (0.48, 0.975), (0.48, 0.80)], BLK, ('vbars', 7, 0.42, 10, '#0c0d0e', '#b9bdbe'), dict(far=1, rim='#c4c8c9')), ('F', [(-1, 0.52), (-1, 0.68), (0.60, 0.68), (0.66, 0.52)], BLK, ('mesh', 0.03), dict(part=BUMPF, z=-0.02)), ('F', ell(0.76, 0.60, 0.055), LAMP, 'round', dict(part=BUMPF)), ('R', [(0.70, 0.80), (0.70, 1.11), (2, 1.12), (2, 0.80)], REDL, ('red', 5)), ('S', [(2.33, 0.80), (2.33, 1.10), (9, 1.12), (9, 0.80)], REDL, ('red', 5)), ('R', [(0.50, 0.58), (0.50, 0.65), (0.74, 0.65), (0.74, 0.58)], REVL, 'white', dict(part=BUMPR))],
        lines=[('S', [(-2.0, 0.93), (2.3, 0.95)], 0.02, 3.0), ('S', [(-0.9, 0.62), (1.0, 0.62)], 0.05, 6.0, '#1d1f20'), ('T', [(-2.1, 0.38), (-1.1, 0.46)], 0.03, 6.0)], draw=lambda c, cv, X0: fuel_door(cv['S'], 1.95, 0.99, 0.085), extras=ex, seat=(0.40, 0.72, -0.02), pitch=0.92, inw=0.74, meta=dict(mass=2250, kind='suv', seats=4)))
# ------------------------------------------------------------------ DROVER: full-size pickup; TOWLINE: the garage's tow truck on the same frame
def bed(M, l0, l1, w, z0, z1):
    """Open load bed: ribbed floor, inner walls, rails."""
    D = Mat('#26282a', 0.75, 0, 'plastic'); M.box((-w, l0, z0 - 0.03), (w, l1, z0), 0, D); [M.box((x - 0.03, l0 + 0.03, z0), (x + 0.03, l1 - 0.03, z0 + 0.014), 0, D) for x in np.linspace(-w + 0.12, w - 0.12, 9)]
    M.box((-w - 0.02, l0 - 0.02, z0), (w + 0.02, l0 + 0.015, z1), 0, D); M.box((-w - 0.02, l1 - 0.015, z0), (w + 0.02, l1 + 0.02, z1), 0, D); [M.box((min(s * w, s * (w + 0.02)), l0, z0), (max(s * w, s * (w + 0.02)), l1, z1), 0, D) for s in (1, -1)]; [rbox(M, 0.22, 0.98, z0, z0 + 0.22, 0.05, 0.05, D, (s * (w - 0.10), 1.75), n=3) for s in (1, -1)]; [M.box((s * (w + 0.035) - 0.045, l0 - 0.02, z1 - 0.004), (s * (w + 0.035) + 0.045, l1 + 0.02, z1 + 0.022), 0.008, D) for s in (1, -1)]
def truck_base(name, **k):
    F_ = [('F', [(0.55, 0.83), (0.55, 1.01), (2, 1.02), (2, 0.83)], LAMP, ('bowls', [(0.645, 0.92, 0.07), (0.79, 0.92, 0.062)])), ('S', [(-9, 0.83), (-9, 1.02), (-2.34, 1.015), (-2.30, 0.83)], AMB, 'amber'), ('F', [(-1, 0.82), (-1, 1.03), (0.52, 1.03), (0.52, 0.82)], BLK, ('bars', 4, 0.34, 10, '#0b0c0d', '#b5babc'), dict(far=1, rim='#c4c8c9')), ('F', [(-1, 0.38), (-1, 0.47), (0.60, 0.47), (0.62, 0.38)], BLK, ('mesh', 0.03), dict(part=BUMPF, z=-0.02)), ('S', sg.box(-9, 0, 9, 0.47), PLAST, None, dict(far=1)),
        ('R', [(0.80, 0.84), (0.80, 1.12), (2, 1.13), (2, 0.84)], REDL, ('red', 4)), ('S', [(2.70, 0.84), (2.70, 1.12), (9, 1.13), (9, 0.84)], REDL, ('red', 4)), ('R', [(0.62, 0.58), (0.62, 0.64), (0.78, 0.64), (0.78, 0.58)], REVL, 'white', dict(part=BUMPR))]
    c = dict(name=name, plan=[(-2.55, 0.86), (-2.2, 0.95), (-1.7, 0.985), (0, 0.99), (1.0, 0.985), (2.5, 0.975), (2.8, 0.955)], sec=[(0.32, 0.05), (0.42, 0.02), (0.55, 0.004), (0.75, 0), (0.95, 0.006), (1.05, 0.02), (1.15, 0.045), (1.22, 0.08)], top=[(-2.55, 1.03), (-2.42, 1.08), (-2.1, 1.115), (-1.5, 1.145), (-1.1, 1.155), (0.5, 1.16), (2.8, 1.16)], nose=[(0.35, -2.42), (0.45, -2.55), (0.62, -2.6), (0.74, -2.6), (0.79, -2.55), (1.0, -2.53), (1.1, -2.47)], tail=[(0.42, 2.72), (0.5, 2.84), (0.66, 2.86), (0.74, 2.86), (0.78, 2.80), (1.2, 2.795)], crown=0.025, sweepf=0.15, sweepr=0.04, r=0.045, bottom=0.38, axles=(-1.65, 1.75), wheel=(0.39, 0.25, ('mid', 'six')), arch=0.45, flare=0.032, belt=1.16,
        cab=dict(plan=[(-1.3, 0.80), (-0.6, 0.865), (0.4, 0.87), (0.9, 0.855)], sec=[(1.08, 0), (1.2, 0.005), (1.42, 0.045), (1.62, 0.10), (1.78, 0.165)], top=[(-0.75, 1.72), (-0.35, 1.80), (0.1, 1.835), (0.5, 1.83), (0.75, 1.81)], nose=[(1.08, -1.36), (1.18, -1.24), (1.42, -0.92), (1.62, -0.66), (1.78, -0.45)], tail=[(1.1, 0.90), (1.4, 0.85), (1.65, 0.79), (1.78, 0.73)], bottom=1.11, kf=0.62, kr=1.0, sweepf=0.13, sweepr=0.03, sf=1.7, sr=1.05, cpost=0.11), rbelt=1.24, doors=dict(cuts=[(-1.08, -1.06), (0.16, 0.17)], low=0.47), hood=pl((-2.44, -0.1), (-2.44, 0.66), (-2.3, 0.80), (-1.24, 0.86), (-1.22, -0.1)), bump=(0.765, 0.765), bumpmat=CHROME_, items=F_, lines=[('S', [(-2.2, 0.93), (2.68, 0.95)], 0.022, 3.0), ('R', [(0.0, 0.81), (0.785, 0.81), (0.785, 1.2)], 0.0085, -7.0), ('T', [(-2.3, 0.36), (-1.3, 0.46)], 0.03, 6.0), ('S', [(0.98, 0.78), (0.98, 1.2)], 0.0085, -6.0)], draw=lambda c, cv, X0: (fuel_door(cv['S'], 1.30, 0.99, 0.085), cv['R'].poly([(-0.1, 1.0), (0.14, 1.0), (0.14, 1.08), (-0.1, 1.08)], -8, '#131415', 0.0))[0], seat=(0.42, 0.76, -0.06), rows=1, cab_l=(-1.32, 0.80), inw=0.76, plate_part=0, meta=dict(mass=2100, kind='truck', seats=2)); c.update(k); return c
@car
def drover():
    def ex(C, c, lod):
        std_extras(C, c, lod, (0, 0.60), (0, 0.66), (0.55,), (0.02, 1.02), (0, 0), (-0.86, 1.205), -1.18, (0.62, -1.15, 1.13)); M = Mesh(); bed(M, 0.98, 2.70, 0.84, 0.72, 1.155)
        if lod == 0: M.box((-0.95, 2.80, 0.50), (0.95, 2.93, 0.53), 0.01, DKT); [M.tube([(s * 0.80, 0.90, 1.19), (s * 0.78, 0.90, 1.72), (s * 0.55, 0.90, 1.80), (0, 0.90, 1.82)], 0.028, 8, DKT) for s in (1, -1)]; [M.tube([(s * 0.79, 0.92, 1.45), (s * 0.80, 1.35, 1.19)], 0.024, 6, DKT) for s in (1, -1)]
        C.kit(M)
    return std(truck_base('drover', trunk=None, extras=ex, openbed=1))
@car
def towline():
    def ex(C, c, lod):
        std_extras(C, c, lod, (0, 0.60), (0, 0.66), (0.55,), (0.02, 1.02), (0, 0), (-0.86, 1.205), -1.18); M = Mesh(); Y = Mat('#d99a1c', 0.4, 0, 'paintworn'); S_ = Mat('#4a4d50', 0.5, 1); n = 8 if lod == 0 else 5
        M.box((-0.93, 0.95, 1.10), (0.93, 2.84, 1.17), 0.01, Mat('#45484a', 0.5, 1, 'paintworn')); [M.box((s * 0.93 - 0.02, 1.0, 1.17), (s * 0.93 + 0.02, 2.8, 1.23), 0.006, Y) for s in (1, -1)]; M.box((-0.42, 1.02, 1.17), (0.42, 1.60, 1.42), 0.02, Y); M.cyl(0.10, 0.5, n, (-0.25, 1.72, 1.32), 'x', mat=S_)
        [M.tube([(s * 0.24, 1.5, 1.36), (s * 0.06, 2.98, 2.02)], 0.05, n, Y) for s in (1, -1)]; [M.tube([(s * 0.24, 2.0, 1.17), (s * 0.15, 2.25, 1.68)], 0.035, 6, S_) for s in (1, -1)]; M.cyl(0.09, 0.10, n, (-0.05, 2.98, 2.02), 'x', mat=S_); M.tube([(0, 3.03, 2.0), (0, 3.05, 1.25)], 0.010, 5, DKT); M.tube([(0, 3.05, 1.25), (0, 3.05, 1.18), (0.05, 3.06, 1.12), (0.02, 3.06, 1.05), (-0.05, 3.05, 1.09)], 0.022, 6, S_)
        M.tube([(-0.7, 2.86, 0.62), (0.7, 2.86, 0.62)], 0.045, n, Y); [M.tube([(s * 0.6, 2.85, 0.62), (s * 0.6, 3.35, 0.55)], 0.04, n, Y) for s in (1, -1)]; M.tube([(-0.85, 3.35, 0.55), (0.85, 3.35, 0.55)], 0.05, n, Y); [M.box((s * 0.78 - 0.1, 3.28, 0.52), (s * 0.78 + 0.1, 3.42, 0.60), 0.01, RUB) for s in (1, -1)]
        lightbar_amber(M, 0.05, 1.83); [M.cyl(0.055, 0.05, 10, (s * 0.72, 0.98, 1.60), 'y', mat=AMBER_B) for s in (1, -1)]; [M.tube([(s * 0.72, 0.99, 1.17), (s * 0.72, 0.99, 1.62)], 0.022, 6, DKT) for s in (1, -1)]; C.kit(M)
    def draw_(c, cv, X0):
        S = cv['S']; fuel_door(S, 1.30, 0.99, 0.085); S.poly([(-2.6, 0.72), (2.9, 0.72), (2.9, 0.80), (-2.6, 0.80)], None, '#e8e2d0'); S.poly([(-2.6, 0.69), (2.9, 0.69), (2.9, 0.71), (-2.6, 0.71)], None, '#d99a1c'); text(S, 'CALLOWAY', -0.46, 1.045, 0.15, '#f2ecd8'); text(S, 'TOW & SALVAGE', -0.46, 0.90, 0.085, '#e8a92a'); text(S, 'OLD QUAY  555-0142', 1.55 + 0.9, 1.05, 0.07, '#f2ecd8')
    return std(truck_base('towline', trunk=None, extras=ex, draw=draw_, hubcol='#d9d4c6', wheel=(0.39, 0.25, ('mid', 'steelie')), meta=dict(mass=2900, kind='tow', seats=2)))
def lightbar_amber(M, l, h, w=0.46):
    M.box((-w, l - 0.1, h), (w, l + 0.1, h + 0.03), 0.01, DKT); [M.merge((lambda q: (q.box((0.05, l - 0.09, h + 0.03), (w - 0.01, l + 0.09, h + 0.115), 0.025, AMBER_B, seg=2), q)[1])(Mesh()), None, None, (s, 1, 1)) for s in (1, -1)]
def text(cv, t, l, h, size, col, bg=None):
    """Lettering on a side canvas. Both flanks share it, so the left flank would read backwards: side lettering is added as quads instead (see decals)."""
    cv.decals = getattr(cv, 'decals', []) + [(t, l, h, size, col, bg)]
# ------------------------------------------------------------------ HAULETTE: panel van, also the ambulance
def van_base(name, **k):
    it = [('F', [(0.50, 0.76), (0.47, 0.90), (0.62, 0.99), (2, 1.0), (2, 0.76)], LAMP, ('bowls', [(0.60, 0.86, 0.075), (0.755, 0.87, 0.06)])), ('S', [(-9, 0.76), (-9, 1.0), (-2.13, 1.02), (-2.04, 0.96), (-2.16, 0.77)], AMB, 'amber'), ('F', [(-1, 0.76), (-1, 0.88), (0.42, 0.88), (0.45, 0.76)], BLK, ('bars', 4)), ('F', [(-1, 0.42), (-1, 0.54), (0.55, 0.54), (0.60, 0.42)], BLK, ('mesh', 0.03), dict(part=BUMPF, z=-0.02)), ('S', sg.box(-9, 0, 9, 0.42), PLAST, None, dict(far=1)),
        ('R', [(0.80, 0.78), (0.80, 1.18), (2, 1.18), (2, 0.78)], REDL, ('red', 5)), ('S', [(2.69, 0.78), (2.69, 1.18), (9, 1.18), (9, 0.78)], REDL, ('red', 5)), ('R', [(0.62, 0.52), (0.62, 0.58), (0.78, 0.58), (0.78, 0.52)], REVL, 'white', dict(part=BUMPR)), ('cR', [(0.06, 1.40), (0.06, 1.92), (0.70, 1.90), (0.735, 1.40)], BLK, None), ('cR', [(0.08, 1.42), (0.08, 1.90), (0.68, 1.88), (0.715, 1.42)], GLS, None, dict(gid=2))]
    c = dict(name=name, plan=[(-2.45, 0.80), (-2.1, 0.90), (-1.6, 0.965), (0, 0.99), (2.0, 0.985), (2.6, 0.96), (2.8, 0.93)], sec=[(0.28, 0.05), (0.38, 0.02), (0.5, 0.004), (0.7, 0), (0.9, 0), (1.05, 0.004), (1.2, 0.012), (1.3, 0.022)], top=[(-2.45, 0.92), (-2.3, 1.0), (-2.0, 1.085), (-1.6, 1.17), (-1.4, 1.20), (0, 1.24), (2.8, 1.24)], nose=[(0.28, -2.32), (0.4, -2.44), (0.55, -2.48), (0.68, -2.475), (0.74, -2.44), (0.9, -2.40), (1.0, -2.34)], tail=[(0.3, 2.68), (0.4, 2.78), (0.55, 2.81), (0.66, 2.81), (0.70, 2.77), (1.3, 2.76)], crown=0.04, sweepf=0.24, sweepr=0.06, r=0.06, bottom=0.30, axles=(-1.62, 1.62), wheel=(0.35, 0.22, ('mid', 'steelie')), hubcol='#8f9496', arch=0.41, belt=1.20,
        cab=dict(plan=[(-1.9, 0.80), (-1.3, 0.90), (-0.5, 0.955), (2.3, 0.955), (2.75, 0.93)], sec=[(1.1, 0), (1.25, 0.002), (1.5, 0.02), (1.8, 0.05), (2.05, 0.10), (2.18, 0.16)], top=[(-1.4, 1.95), (-0.95, 2.10), (-0.5, 2.17), (0.3, 2.2), (2.2, 2.2), (2.7, 2.17)], nose=[(1.1, -1.98), (1.2, -1.85), (1.5, -1.50), (1.8, -1.18), (2.05, -0.90)], tail=[(1.1, 2.77), (1.6, 2.745), (2.0, 2.70), (2.18, 2.64)], bottom=1.12, kf=0.68, kr=1.0, r=0.07, sweepf=0.22, sweepr=0.06, sf=1.6, crown=0.05), no_rear_glass=True, dlo=sg.box(-9, 1.0, -0.30, 1.86), doors=dict(cuts=[(-1.42, -1.40), (-0.28, -0.27)], low=0.43), hood=pl((-2.3, -0.1), (-2.3, 0.56), (-2.15, 0.70), (-1.92, 0.76), (-1.88, -0.1)), bump=(0.735, 0.685), bumpmat=PLAST, items=it, lines=[('S', [(-0.16, 0.46), (-0.16, 2.02), (1.02, 2.02), (1.02, 0.95), (1.02, 0.46), (-0.16, 0.46)], 0.009, -7.0), ('S', [(1.02, 1.14), (2.55, 1.14)], 0.03, -6.0, '#15171a'), ('R', [(0, 0.70), (0, 2.12)], 0.014, -8.0), ('S', [(-2.0, 0.80), (2.68, 0.80)], 0.07, 6.0, '#1d1f20'), ('R', [(0.03, 1.16), (0.15, 1.16)], 0.05, 6.0, '#141516')], draw=lambda c, cv, X0: fuel_door(cv['S'], -0.05 - 0.17 + 1.55, 1.02, 0.08), mirror=DKT, seat=(0.46, 0.86, -0.92), rows=1, cab_l=(-1.86, -0.18), inw=0.80, wheel_l=0, plate_part=0, meta=dict(mass=2200, kind='van', seats=2)); c.update(k); return c
VEX = lambda C, c, lod: std_extras(C, c, lod, (0, 0.60), (0.36, 0.95), (0.6,), (-0.42, 1.04), (0, 0), (-1.22, 1.27), -1.80, (0.6, -1.0, 2.1))
@car
def haulette(): return std(van_base('haulette', extras=VEX))
@car
def ambulance():
    def ex(C, c, lod): VEX(C, c, lod); M = Mesh(); lightbar(M, -0.72, 2.17, 0.62, 'medic'); lod == 0 and [M.box((s * 0.86 - 0.06, 2.60, 2.02), (s * 0.86 + 0.06, 2.72, 2.10), 0.01, Mat('#c02018', 0.08, 0, 0, 0, 0, BEACR)) for s in (1, -1)]; C.kit(M)
    def draw_(c, cv, X0):
        S, R, T = cv['S'], cv['R'], cv['T']; S.poly([(-2.6, 0.86), (2.9, 0.98), (2.9, 1.20), (-2.6, 1.06)], None, '#1b7f86'); S.poly([(-2.6, 1.08), (2.9, 1.225), (2.9, 1.27), (-2.6, 1.12)], None, '#e0b33a'); [S.poly([(l, 0.87 + 0.022 * (l + 2.6)), (l + 0.14, 0.87 + 0.022 * (l + 2.74)), (l + 0.34, 1.05 + 0.024 * (l + 2.94)), (l + 0.20, 1.05 + 0.024 * (l + 2.8))], None, '#e9efe9') for l in np.arange(1.2, 2.8, 0.36)]; R.poly([(-0.1, 0.96), (0.80, 0.96), (0.80, 1.20), (-0.1, 1.20)], None, '#1b7f86'); star(S, 1.88, 1.68, 0.23); star(S, -0.84 + 0.05, 0.66, 0.10); text(S, 'AMBULANCE', 0.68, 1.64, 0.18, '#1b5f66'); text(S, 'MAREN MEDICAL', 0.68, 1.46, 0.09, '#8a6a14')
    return std(van_base('ambulance', extras=ex, draw=draw_, meta=dict(mass=2500, kind='ambulance', seats=2)))
def star(cv, l, h, r, col='#1b7f86'):
    """Port Maren medical mark: a compass rose with a wave."""
    cv.disc((l, h), r, None, col); cv.disc((l, h), r * 0.86, None, '#eef3ef'); [cv.poly([(l + r * 0.80 * cos(a), h + r * 0.80 * sin(a)), (l + r * 0.2 * cos(a + 0.8), h + r * 0.2 * sin(a + 0.8)), (l + r * 0.2 * cos(a - 0.8), h + r * 0.2 * sin(a - 0.8))], None, col) for a in np.arange(4) * pi / 2]; cv.line([(l - r * 0.6 + t * r * 1.2, h - r * 0.42 + r * 0.07 * sin(t * 12)) for t in np.linspace(0, 1, 20)], r * 0.1, None, 0, col='#e0b33a')
# ------------------------------------------------------------------ BRAWLER 71: long-nosed muscle car
@car
def brawler():
    def ex(C, c, lod):
        std_extras(C, c, lod, (0, 0.42), (0, 0.42), (0.55,), (0.36, 0.78), (0, 0), (-0.52, 0.91), -0.74); M = Mesh()
        if lod == 0: q = Mesh(); up = c['fn']['up']; q.prism([(-1.72, up(-1.72, 0) - 0.02), (-1.70, up(-1.7, 0) + 0.075), (-1.35, up(-1.35, 0) + 0.085), (-1.02, up(-1.02, 0) - 0.005), (-1.02, up(-1.02, 0) - 0.03)], 0.46, 'x', (-0.23, 0, 0), PAINTM, 0.018); q.box((-0.20, -1.728, up(-1.72, 0) + 0.005), (0.20, -1.70, up(-1.72, 0) + 0.062), 0.004, DKT); C.kit(q, HOOD); tail_spoiler(M, c, 2.42, 0.66, c['fn']['up'](2.36, 0.5) - 0.02, 0.0, 0.14, struts=False)
        C.kit(M)
    st = [(-2.4, 0.09), (2.6, 0.09), (2.6, 0.30), (-2.4, 0.30)]
    return std(dict(name='brawler', plan=[(-2.38, 0.78), (-2.1, 0.86), (-1.5, 0.92), (-0.6, 0.903), (0, 0.90), (0.7, 0.915), (1.3, 0.948), (1.9, 0.93), (2.5, 0.80)], sec=[(0.17, 0.10), (0.26, 0.05), (0.36, 0.02), (0.5, 0.004), (0.62, 0), (0.72, 0.006), (0.82, 0.025), (0.92, 0.06), (1.0, 0.10)], top=[(-2.38, 0.70), (-2.2, 0.77), (-1.6, 0.83), (-1.0, 0.87), (-0.7, 0.885), (0.3, 0.90), (1.1, 0.935), (1.7, 0.945), (2.2, 0.915), (2.5, 0.86)], nose=[(0.18, -2.25), (0.28, -2.36), (0.40, -2.38), (0.48, -2.36), (0.60, -2.40), (0.74, -2.38)], tail=[(0.2, 2.32), (0.32, 2.44), (0.46, 2.47), (0.52, 2.45), (0.7, 2.48), (0.86, 2.46)], crown=0.05, modt=hump(1.35, 0.72, 0.6, 0.18, 0.02), sweepf=0.10, sweepr=0.10, r=0.045, bottom=0.18, axles=(-1.46, 1.38), wheel=(0.345, 0.25, ('mid', 'rally')), hubcol='#c9cdce', arch=0.388, flare=0.02, belt=0.89,
        cab=dict(plan=[(-1.0, 0.72), (-0.3, 0.765), (0.5, 0.77), (1.2, 0.73), (1.9, 0.62)], sec=[(0.80, 0), (0.90, 0.006), (1.05, 0.05), (1.2, 0.12), (1.3, 0.19)], top=[(-0.45, 1.235), (-0.1, 1.30), (0.25, 1.325), (0.6, 1.32), (1.0, 1.265), (1.5, 1.14), (1.8, 1.04)], nose=[(0.80, -0.98), (0.88, -0.84), (1.05, -0.54), (1.2, -0.29), (1.31, -0.08)], tail=[(0.86, 1.95), (0.96, 1.7), (1.1, 1.40), (1.22, 1.13), (1.31, 0.90)], bottom=0.83, kf=0.52, kr=0.42, sweepf=0.14, sweepr=0.09, sr=2.3, cpost=0.10), rbelt=0.985, doors=dict(cuts=[(-0.78, -0.74), (0.62, 0.68)], low=0.27), hood=pl((-2.24, -0.1), (-2.24, 0.62), (-0.94, 0.70), (-0.90, -0.1)), trunk=(pl((1.76, -0.1), (1.76, 0.60), (2.8, 0.58), (2.8, -0.1)), pl((-0.1, 0.735), (0.60, 0.735), (0.60, 1.2), (-0.1, 1.2))), bump=(0.485, 0.505), bumpmat=CHROME_, twin=True, plate_part=BUMPR,
        items=[('F', [(-1, 0.505), (-1, 0.70), (0.75, 0.695), (0.75, 0.505)], BLK, ('bars', 7, 0.3), dict(z=-0.035, far=1, rim='#b9bdbe')), ('F', ell(0.47, 0.60, 0.078), LAMP, 'round', dict(z=-0.012)), ('F', ell(0.65, 0.60, 0.078), LAMP, 'round', dict(z=-0.012)), ('S', [(-2.28, 0.60), (-2.28, 0.65), (-2.12, 0.65), (-2.12, 0.60)], AMB, 'amber'), ('R', [(-1, 0.525), (-1, 0.715), (0.74, 0.715), (0.74, 0.525)], BLK, ('fill', '#101112'), dict(far=1)), ('R', [(0.26, 0.55), (0.26, 0.69), (0.39, 0.69), (0.39, 0.55)], REDL, ('red', 3, True)), ('R', [(0.42, 0.55), (0.42, 0.69), (0.55, 0.69), (0.55, 0.55)], REDL, ('red', 3, True)), ('R', [(0.58, 0.55), (0.58, 0.69), (0.71, 0.69), (0.71, 0.55)], REDL, ('red', 3, True)), ('R', [(0.14, 0.58), (0.14, 0.66), (0.23, 0.66), (0.23, 0.58)], REVL, 'white'), ('S', [(2.22, 0.60), (2.22, 0.65), (2.36, 0.65), (2.36, 0.60)], REDL, ('red', 1))],
        lines=[('S', [(-2.2, 0.735), (-0.7, 0.735), (0.6, 0.745), (1.0, 0.79), (1.6, 0.81), (2.3, 0.76)], 0.02, 4.0), ('S', [(-1.0, 0.25), (0.95, 0.26)], 0.03, 5.0, '#c0c4c5')], draw=lambda c, cv, X0: (cv['T'].poly(st, None, '#15161a'), cv['F'].poly([(0.09, 0.70), (0.30, 0.70), (0.30, 1.0), (0.09, 1.0)], None, '#15161a'), cv['R'].poly([(0.09, 0.74), (0.30, 0.74), (0.30, 1.4), (0.09, 1.4)], None, '#15161a'))[0], extras=ex, seat=(0.37, 0.42, 0.22), rows=2, pitch=0.78, inw=0.62, cab_l=(-1.0, 1.5), trim=Mat('#1a1b1d', 0.6, 0, 'leather'), meta=dict(mass=1650, kind='muscle', seats=4)))
# ------------------------------------------------------------------ CORVANE in uniform
@car
def taxi():
    c = SPEC['corvane'](); ex0, pt0 = c['extras'], c['paint']
    def ex(C, c, lod):
        ex0(C, c, lod); M = Mesh(); rbox(M, 0.62, 0.17, 1.452, 1.60, 0.03, 0.025, DKT, (0, 0.12), n=2); C.kit(M); u = c['X0']; uv = ((u[0] + 2) / 1024, (u[1] + 66) / 1024, (u[0] + 238) / 1024, (u[1] + 128) / 1024); [C.quad((0, 1.528, -(0.12 + s * 0.0865)), 0.56, 0.125, (-s, 0, 0), (0, 1, 0), uv, SIGNM) for s in (1, -1)]
    def pt(c, cv, X0):
        pt0(c, cv, X0); S = cv['S']; [S.poly([(l, h), (l + 0.075, h), (l + 0.075, h + 0.055), (l, h + 0.055)], None, '#f0e8d0' if (i + j) % 2 else '#16191b') for i, l in enumerate(np.arange(-0.96, 1.08, 0.075)) for j, h in enumerate((0.60, 0.655))]; text(S, 'PORT MAREN CAB', 0.62, 0.40, 0.085, '#f0e8d0'); text(S, '555-0118', -0.42, 0.40, 0.085, '#f0e8d0')
    def extra(c, X0): im, d = plate_im(c, X0); d.rectangle((0, 64, 240, 130), fill=(250, 226, 150, 255)); d.rectangle((4, 68, 236, 126), outline=(22, 60, 58, 255), width=4); d.text((120, 98), 'TAXI', font=font(46), fill=(18, 58, 56, 255), anchor='mm'); return im
    c.update(name='taxi', extras=ex, paint=pt, extra=extra, roof2=1, meta=dict(mass=1600, kind='taxi', seats=4, paint='#1c6a60', paint2='#e6dcc0')); return c
@car
def police():
    c = SPEC['corvane'](); ex0, pt0 = c['extras'], c['paint']
    def ex(C, c, lod):
        ex0(C, c, lod); M = Mesh(); lightbar(M, 0.10, 1.462)
        if lod == 0: [M.tube([(s * 0.36, -2.30, 0.32), (s * 0.36, -2.47, 0.40), (s * 0.35, -2.47, 0.70), (s * 0.30, -2.42, 0.78)], 0.022, 7, DKT) for s in (1, -1)]; [M.tube([(-0.36, -2.47, z), (0.36, -2.47, z)], 0.020, 7, DKT) for z in (0.48, 0.68)]; M.tube([(0.70, -0.86, 1.0), (0.80, -0.90, 1.06)], 0.012, 5, DKT); M.cyl(0.055, 0.09, 10, (0.82, -0.98, 1.09), 'y', mat=CHR)
        C.kit(M)
    def pt(c, cv, X0):
        pt0(c, cv, X0); S, T = cv['S'], cv['T']; S.poly([(-0.99, 0.18), (1.10, 0.18), (1.17, 0.93), (-0.93, 0.93)], None, '#eceeec'); S.line([(-1.03, 0.545), (0.97, 0.56)], 0.032, 6.0, 0.0, col='#1a1c1d'); S.poly([(-2.0, 0.71), (-0.96, 0.735), (-0.96, 0.775), (-2.0, 0.75)], None, '#c9a23a'); S.poly([(1.13, 0.755), (2.12, 0.755), (2.12, 0.795), (1.13, 0.795)], None, '#c9a23a'); shield(S, -0.42, 0.74, 0.13); text(S, 'HARBOUR POLICE', 0.63, 0.70, 0.10, '#1b2a44', '#eceeec'); text(S, 'PORT MAREN', 0.62, 0.40, 0.07, '#1b2a44', '#eceeec'); text(S, '27', 1.72, 0.62, 0.12, '#eceeec')
    c.update(name='police', extras=ex, paint=pt, hubcol='#5d6264', wheel=(0.325, 0.215, ('mid', 'steelie')), meta=dict(mass=1700, kind='police', seats=4, paint='#141a28', paint2='#141a28')); return c
def shield(cv, l, h, r):
    P = [(l - r * 0.8, h + r * 0.7), (l, h + r), (l + r * 0.8, h + r * 0.7), (l + r * 0.72, h - r * 0.2), (l, h - r), (l - r * 0.72, h - r * 0.2)]; cv.poly(P, None, '#1b2a44'); g = sg.Polygon(P).buffer(-r * 0.12); cv.poly(g.exterior.coords, None, '#c9a23a'); g = sg.Polygon(P).buffer(-r * 0.2); cv.poly(g.exterior.coords, None, '#1b2a44'); cv.poly([(l - r * 0.08, h - r * 0.5), (l + r * 0.08, h - r * 0.5), (l + r * 0.05, h + r * 0.35), (l - r * 0.05, h + r * 0.35)], None, '#eceeec'); cv.disc((l, h + r * 0.42), r * 0.13, None, '#f2d070')
# ------------------------------------------------------------------ MAREN TRANSIT city bus
@car
def bus():
    posts = [([(l, 0.9), (l, 3.2)], 0.045) for l in (-3.62, -2.28, -0.94, 0.40, 1.74, 3.08, 4.42)]
    def inner(M, c, lod):
        F = Mat('#3b4348', 0.8, 0, 'rubber'); M.box((-1.2, -5.2, 0.60), (1.2, 5.45, 0.66), 0, F); st = Mat('#1f6d73', 0.8, 0, 'fabric'); st2 = Mat('#d7b04a', 0.4, 0)
        for y in np.arange(-3.0, 5.0, 0.92):
            for x in (-0.78, 0.78):
                if x < 0 and (-0.9 < y < 0.9): continue
                M.box((x - 0.40, y - 0.02, 0.98), (x + 0.40, y + 0.40, 1.06), 0.02, st); M.box((x - 0.40, y + 0.36, 1.04), (x + 0.40, y + 0.44, 1.62), 0.02, st); M.box((x - 0.3, y + 0.05, 0.66), (x + 0.3, y + 0.35, 0.98), 0, F)
        [M.tube([(x, y, 0.66), (x, y, 2.85)], 0.017, 6, st2) for x in (-0.33, 0.33) for y in (-3.4, -1.2, 1.0, 3.2)]; [M.tube([(x, -3.8, 2.55), (x, 4.9, 2.55)], 0.015, 5, st2) for x in (-0.40, 0.40)]; M.box((0.30, -4.62, 0.66), (0.86, -4.12, 1.12), 0.03, st); M.box((0.32, -4.16, 1.1), (0.84, -4.06, 1.78), 0.03, st); M.box((-0.05, -5.12, 0.66), (1.15, -4.92, 1.32), 0.03, DASH); M.box((-1.0, -5.12, 2.66), (1.0, -4.95, 2.96), 0, DASH)
        R_ = rotm('x', 40); a = np.linspace(0, 2 * pi, 18, endpoint=False); c0 = np.array([0.58, -4.80, 1.38]); M.tube(np.column_stack([0.24 * np.cos(a), 0.24 * np.sin(a), 0 * a]) @ R_.T + c0, 0.016, 6, DASH, closed=True); [M.box((-1.0, y - 0.05, 2.93), (1.0, y + 0.05, 2.96), 0, Mat('#f2f4ee', 0.3, 0, 0, 1.0)) for y in (-3, 0, 3)]
    def ex(C, c, lod):
        u = plate_uv(c['X0']); fr = c['fn']['front']; C.quad((0, 0.52, -fr(0, 0.52) + 0.02), 0.40, 0.2, (1, 0, 0), (0, 1, 0), u); C.quad((0, 0.95, -5.645), 0.40, 0.2, (-1, 0, 0), (0, 1, 0), u); x0, y0 = c['X0']; sg_ = ((x0 + 2) / 1024, (y0 + 66) / 1024, (x0 + 296) / 1024, (y0 + 108) / 1024); C.quad((0, 2.83, -c['fn']['cfront'](0, 2.83) + 0.03), 1.75, 0.25, (1, 0, 0), (0, 1, 0), sg_, SIGNM)
        ad = ((x0 + 2) / 1024, (y0 + 112) / 1024, (x0 + 298) / 1024, (y0 + 196) / 1024)
        for sd in (1, -1): X = 1.272 * sd; C.quad((X, 0.92, -0.35), 2.3, 0.62, (0, 0, -sd), (0, 1, 0), ad)
        M = Mesh(); K = Mat('#121416', 0.5); G = Mat('#0b0f11', 0.05, 0, 0, 0, 0, GLASSM)
        for y0_, y1_ in ((-4.98, -3.78), (-0.62, 0.62)):               # doors on the kerb side
            for a, b in ((y0_, (y0_ + y1_) / 2), ((y0_ + y1_) / 2, y1_)): M.box((-1.285, a + 0.015, 0.42), (-1.262, b - 0.015, 2.42), 0.004, K); M.box((-1.291, a + 0.075, 0.56), (-1.284, b - 0.075, 2.34), 0, G)
        if lod == 0:
            for sd in (1, -1): M.tube([(sd * 1.05, -5.30, 2.72), (sd * 1.30, -5.62, 2.70), (sd * 1.36, -5.66, 2.45)], 0.018, 6, DKT); rbox(M, 0.20, 0.10, 2.02, 2.46, 0.03, 0.02, DKT, (sd * 1.37, -5.66), n=2)
            wipers(M, c, 0, 0.95, 1.42); rbox(M, 1.7, 2.2, 3.06, 3.26, 0.12, 0.06, Mat('#d9dbd6', 0.4), (0, 1.6), n=2); [M.box((-1.0, 5.60, 0.75 + i * 0.06), (1.0, 5.635, 0.775 + i * 0.06), 0, DKT) for i in range(1)]; M.box((-0.9, 5.61, 1.10), (0.9, 5.64, 1.62), 0.01, Mat('#1b1d1e', 0.7)); [M.box((-0.86, 5.63, 1.14 + 0.075 * i), (0.86, 5.655, 1.17 + 0.075 * i), 0, Mat('#3a3e40', 0.5, 1)) for i in range(6)]
        C.kit(M)
    def extra(c, X0):
        im, d = plate_im(c, X0); d.rectangle((0, 64, 298, 110), fill=(12, 12, 12, 255)); d.text((150, 87), '12  STRAND PIER', font=font(30), fill=(255, 176, 50, 255), anchor='mm'); d.rectangle((0, 112, 298, 196), fill=(226, 92, 60, 255)); d.ellipse((196, 104, 306, 214), fill=(246, 196, 92, 255)); d.text((14, 138), 'LANTERN LAUNDRY', font=font(26), fill=(250, 244, 226, 255), anchor='lm'); d.text((14, 172), 'open late, always warm', font=font(17), fill=(60, 26, 24, 255), anchor='lm'); return im
    def draw_(c, cv, X0):
        S, F, R, T = cv['S'], cv['F'], cv['R'], cv['T']
        for q, x in ((S, 9), (F, 2), (R, 2)): q.poly([(-x, 0.0), (x, 0.0), (x, 0.60), (-x, 0.60)], None, '#17555c'); q.poly([(-x, 1.22), (x, 1.22), (x, 1.30), (-x, 1.30)], None, '#d7a33a'); q.line([(-x, 0.60), (x, 0.60)], 0.012, -5)
        S.poly([(1.9, 0.60), (6, 0.60), (6, 3.2), (4.9, 3.2), (3.1, 1.22)], None, '#17555c'); [S.line([(l, 0.35), (l, 1.2)], 0.008, -4) for l in np.arange(-4.2, 5.4, 1.2)]; R.line([(0, 0.7), (0.95, 0.7), (0.95, 1.05), (0, 1.05)], 0.01, -5); text(S, 'MAREN TRANSIT', 3.55, 2.62, 0.22, '#f2e9d2', '#17555c')
    return std(dict(name='bus', plan=[(-5.3, 1.16), (-5.0, 1.235), (-4.5, 1.262), (0, 1.265), (5.0, 1.262), (5.4, 1.24), (5.6, 1.20)], sec=[(0.3, 0.02), (0.4, 0), (1.2, 0), (1.35, 0.0)], top=[(-5.3, 1.32), (5.6, 1.32)], nose=[(0.3, -5.36), (0.45, -5.43), (0.9, -5.45), (1.4, -5.44)], tail=[(0.35, 5.55), (0.5, 5.62), (1.4, 5.62)], crown=0.0, sweepf=0.16, sweepr=0.08, r=0.04, bottom=0.32, axles=(-2.85, 2.95), wheel=(0.48, 0.28, ('truck', 'truck')), arch=0.56, flare=0.0, belt=1.38, ppm=999, fw=300,
        cab=dict(plan=[(-5.3, 1.155), (-5.0, 1.23), (-4.5, 1.257), (0, 1.26), (5.0, 1.257), (5.4, 1.235), (5.6, 1.195)], sec=[(1.25, 0), (2.3, 0.012), (2.75, 0.04), (2.95, 0.09), (3.05, 0.15)], top=[(-5.2, 3.0), (-4.9, 3.06), (5.4, 3.06)], nose=[(1.2, -5.45), (1.8, -5.42), (2.6, -5.32), (3.0, -5.20)], tail=[(1.2, 5.62), (2.6, 5.6), (3.0, 5.54)], bottom=1.28, kf=1.0, kr=1.0, r=0.08, sweepf=0.16, sweepr=0.08, crown=0.05, sf=1.0, sr=1.0, apost=0.09, cpost=0.16), rbelt=1.85, rtop=0.4, dlo=sg.box(-4.98, 1.0, 5.2, 2.44), sill=0.0, doors=dict(cuts=[-5.0], low=0.4), posts=posts, hood=None, bump=(0.0, 0.0), steps=(0.24, 0.5, 1.0),
        items=[('F', [(0.60, 0.66), (0.60, 0.88), (1.02, 0.90), (1.02, 0.66)], LAMP, ('bowls', [(0.71, 0.77, 0.085), (0.90, 0.77, 0.085)])), ('F', [(1.03, 0.66), (1.03, 0.90), (3, 0.92), (3, 0.66)], AMB, 'amber'), ('R', [(0.98, 0.70), (0.98, 1.16), (1.14, 1.16), (1.14, 0.70)], REDL, ('red', 4)), ('R', [(0.90, 2.72), (0.90, 2.80), (1.10, 2.80), (1.10, 2.72)], None, None), ('F', [(-1, 0.42), (-1, 0.47), (0.9, 0.47), (0.9, 0.42)], BLK, ('mesh', 0.03))], lines=[], draw=draw_, extras=ex, extra=extra, inside=inner, seat=(0.58, 1.10, -4.30), rows=1, meta=dict(mass=9500, kind='bus', seats=2, paint='#e4ddc8')))
# ------------------------------------------------------------------ HAULER 700: box truck
@car
def hauler():
    def ex(C, c, lod):
        u = plate_uv(c['X0']); f = c['fn']; C.quad((0, 0.62, -f['front'](0, 0.62) + 0.02), 0.38, 0.19, (1, 0, 0), (0, 1, 0), u, part=0); C.quad((0, 0.72, -3.945), 0.38, 0.19, (-1, 0, 0), (0, 1, 0), u); M = Mesh(); n = 8 if lod == 0 else 5; fr = Mat('#1c1e20', 0.8); W = Mat('#e9e6dc', 0.35); AL = Mat('#a9adae', 0.35, 1)
        [M.box((s * 0.42 - 0.05, -1.75, 0.62), (s * 0.42 + 0.05, 3.85, 0.84), 0, fr) for s in (1, -1)]; M.box((-1.17, -1.50, 0.98), (1.17, 3.88, 3.22), 0.03 if lod == 0 else 0, W); M.box((-1.19, -1.52, 0.88), (1.19, 3.90, 1.0), 0.01, AL)
        for s in (1, -1): [M.box((s * 1.165 - 0.025, y - 0.03, 0.98), (s * 1.165 + 0.025, y + 0.03, 3.23), 0.008, AL) for y in (-1.49, 3.87)]; M.box((s * 1.165 - 0.025, -1.5, 3.18), (s * 1.165 + 0.025, 3.88, 3.24), 0.008, AL)
        x0, y0 = c['X0']; w, h = c['ext']; a = ((x0 + 1) / 1024, (y0 + 134) / 1024, (x0 + w - 1) / 1024, (y0 + 134 + 200) / 1024); [C.quad((s * 1.176, 2.09, -1.19), 5.18, 2.06, (0, 0, -s), (0, 1, 0), a) for s in (1, -1)]; r = ((x0 + 124) / 1024, (y0 + 2) / 1024, (x0 + 300) / 1024, (y0 + 132) / 1024); C.quad((0, 2.06, -3.893), 2.16, 2.08, (-1, 0, 0), (0, 1, 0), r)
        M.box((-1.1, 3.86, 0.52), (1.1, 3.96, 0.62), 0.01, fr); [M.box((s * 0.85 - 0.14, 3.93, 0.80), (s * 0.85 + 0.14, 3.965, 0.90), 0.004, Mat('#b01b15', 0.1, 0, 0, 0, 0, TAIL)) for s in (1, -1)]; [M.box((s * 0.60 - 0.08, 3.93, 0.80), (s * 0.60 + 0.08, 3.962, 0.90), 0.004, Mat('#e08a24', 0.1, 0, 0, 0, 0, IND_L if s > 0 else IND_R)) for s in (1, -1)]; [sheet(M, [(s * 0.62, 2.62, 0.95), (s * 1.12, 2.62, 0.95), (s * 1.12, 2.66, 0.32), (s * 0.62, 2.66, 0.32)], [(0, 1, 2, 3)], RUB, False) for s in (1, -1)]
        if lod == 0: M.cyl(0.24, 0.95, 12, (0.92, -1.2, 0.60), 'y', mat=Mat('#8b8f92', 0.4, 1)); M.box((-1.12, -1.25, 0.42), (-0.72, 0.1, 0.80), 0.02, fr); [M.tube([(s * 1.05, -3.42, 2.05), (s * 1.30, -3.58, 2.06), (s * 1.32, -3.58, 1.58)], 0.016, 6, DKT) for s in (1, -1)]; [rbox(M, 0.20, 0.09, 1.60, 2.00, 0.03, 0.02, DKT, (s * 1.33, -3.60), n=2) for s in (1, -1)]; handle(C, c, DFL, -2.02, 1.18); wipers(M, c, 0, 0.78, 1.50); [M.box((s * 1.02 - 0.12, -3.05, 0.42), (s * 1.02 + 0.12, -2.45 + 0.0, 0.46), 0.005, DKT) for s in ()]
        C.kit(M)
        for sd, q in ((1, WRL), (-1, WRR)): M = Mesh(); wheel_(M, (1.06 - 0.30) * sd, 2.0, 0.43, 0.25, ('truck', 'truck'), sd, max(lod, 1)); C.kit(M, q)
    def extra(c, X0):
        from PIL import ImageFont
        w = 1022 - X0[0]; im = Image.new('RGBA', (w, 520), (20, 22, 24, 255)); p, _ = plate_im(c, (700, 0)); im.paste(p.crop((0, 0, 122, 62)), (0, 0)); d = ImageDraw.Draw(im); c['ext'] = (w, 520)
        d.rectangle((123, 1, 301, 133), fill=(214, 212, 204, 255)); [d.line((123, y, 301, y), fill=(150, 150, 146, 255), width=2) for y in range(8, 132, 11)]; d.rectangle((205, 112, 219, 120), fill=(60, 62, 64, 255)); z = 3; b = Image.new('RGBA', (w * z, 200 * z), (236, 230, 214, 255)); e = ImageDraw.Draw(b); P = lambda *q: [(x * z, y * z) for x, y in q]
        e.polygon(P((0, 200), (0, 128), (w * 0.55, 166), (w, 116), (w, 200)), fill=(38, 92, 104, 255)); e.polygon(P((0, 128), (w * 0.55, 166), (w, 116), (w, 106), (w * 0.55, 154), (0, 116)), fill=(222, 164, 58, 255)); e.ellipse((24 * z, 16 * z, 114 * z, 106 * z), fill=(38, 92, 104, 255)); e.polygon(P((69, 26), (100, 84), (38, 84)), fill=(236, 230, 214, 255)); e.rectangle((65 * z, 66 * z, 73 * z, 96 * z), fill=(222, 164, 58, 255)); e.text((130 * z, 42 * z), 'FATHOM & SONS', font=font(int(min(58, (w - 140) / 7.6) * z)), fill=(28, 66, 76, 255), anchor='lm'); e.text((132 * z, 88 * z), 'fresh fish  -  every tide', font=font(int(min(30, (w - 140) / 13) * z)), fill=(120, 74, 30, 255), anchor='lm'); im.paste(b.resize((w, 200), Image.LANCZOS), (0, 134)); return im
    return std(dict(name='hauler', plan=[(-3.6, 1.02), (-3.35, 1.10), (-2.9, 1.135), (-1.75, 1.14)], sec=[(0.42, 0.04), (0.55, 0.01), (0.9, 0), (1.35, 0)], top=[(-3.6, 1.40), (-1.75, 1.40)], nose=[(0.42, -3.55), (0.55, -3.66), (0.8, -3.68), (1.0, -3.66), (1.45, -3.62)], tail=[(0.42, -1.70), (1.45, -1.68)], crown=0.0, sweepf=0.18, sweepr=0.02, r=0.05, bottom=0.44, axles=(-2.62, 2.0), wheel=(0.43, 0.25, ('truck', 'truck')), wheel_x=1.09, wheel_xr=1.09, arch=0.50, flare=0.02, belt=1.46, ppm=230, x0=(494, 4), fw=240,
        cab=dict(plan=[(-3.6, 1.015), (-3.35, 1.095), (-2.9, 1.13), (-1.75, 1.135)], sec=[(1.3, 0), (1.5, 0.006), (2.0, 0.04), (2.3, 0.09), (2.5, 0.17)], top=[(-3.4, 2.40), (-3.0, 2.50), (-1.75, 2.50)], nose=[(1.3, -3.63), (1.5, -3.57), (2.0, -3.38), (2.4, -3.20)], tail=[(1.3, -1.69), (2.5, -1.71)], bottom=1.36, kf=0.9, kr=1.0, r=0.07, sweepf=0.18, sweepr=0.02, crown=0.04, sf=1.1, apost=0.075), no_rear_glass=True, dlo=sg.box(-9, 1.0, -1.98, 2.3), doors=dict(cuts=[(-3.24, -3.22), (-1.86, -1.86)], low=0.60), hood=None, bump=(0.66, 0.0), bumpl=(-3.10, 9), bumpmat=PLAST, posts=[],
        items=[('F', [(0.62, 0.74), (0.62, 0.95), (2, 0.96), (2, 0.74)], LAMP, ('bowls', [(0.74, 0.845, 0.085), (0.92, 0.845, 0.07)])), ('S', [(-9, 0.74), (-9, 0.96), (-3.42, 0.95), (-3.38, 0.74)], AMB, 'amber'), ('F', [(-1, 1.02), (-1, 1.30), (0.80, 1.30), (0.84, 1.02)], BLK, ('bars', 5, 0.35, 10, '#0c0d0e', '#6d7274'), dict(far=1))], lines=[('F', [(0, 1.38), (1.2, 1.38)], 0.01, -5.0)], extras=ex, extra=extra, seat=(0.52, 1.28, -2.45), rows=1, inw=0.92, dash=-0.62, cab_l=(-3.20, -1.78), meta=dict(mass=5200, kind='bigtruck', seats=2, paint='#d9d4c4', L2=[3.7, -3.95], H2=3.24)))
# ------------------------------------------------------------------ KESTREL: street motorbike
@car
def kestrel(): return None
def build_bike():
    lv = []; R = 0.30; af, ar = -0.72, 0.70; P = PAINTM; FR = Mat('#24272a', 0.45, 0); EN = Mat('#8a8e90', 0.38, 1); ENd = Mat('#4c5052', 0.45, 1); SE = Mat('#17181a', 0.75, 0, 'leather')
    for lod in range(3):
        C = Car('kestrel'); n = (12, 7, 5)[lod]; C.piv[WFL] = (0, R, -af); C.piv[WRL] = (0, R, -ar); C.piv[STEER] = (0, 0.86, 0.40)
        for part, l, w in ((WFL, af, 0.12), (WRL, ar, 0.17)):
            M = Mesh(); m = (30, 16, 9)[lod]; q = Mesh(); q.lathe([(R * 0.80, -w * 0.36), (R * 0.93, -w * 0.5), (R * 0.985, -w * 0.28), (R, 0), (R * 0.985, w * 0.28), (R * 0.93, w * 0.5), (R * 0.80, w * 0.36)], m, 'x', mat=TYR, caps=False); q.lathe([(R * 0.80, -w * 0.36), (R * 0.74, -w * 0.30), (R * 0.74, w * 0.30), (R * 0.80, w * 0.36)][::-1], m, 'x', mat=ALU, caps=False)
            if lod < 2: [q.tube([(0, 0.03 * cos(a), 0.03 * sin(a)), (0, R * 0.75 * cos(a + 0.12), R * 0.75 * sin(a + 0.12))], 0.013, 5, ALU) for a in np.arange(6) * pi / 3]; q.cyl(0.045, w * 0.9, 10, (-w * 0.45, 0, 0), 'x', mat=ENd); [q.lathe([(0.125, s * w * 0.55), (0.06, s * w * 0.55)][::(1 if s < 0 else -1)], 18, 'x', mat=DISC, caps=False) for s in (1, -1)]; [q.lathe([(0.125, s * w * 0.55 - s * 0.004), (0.06, s * w * 0.55 - s * 0.004)][::(-1 if s < 0 else 1)], 18, 'x', mat=DISC, caps=False) for s in (1, -1)]
            else: q.lathe([(R * 0.76, -0.01), (0, -0.01)][::-1], m, 'x', mat=ALU, caps=False); q.lathe([(R * 0.76, 0.01), (0, 0.01)], m, 'x', mat=ALU, caps=False)
            M.merge(q, None, (0, l, R)); C.kit(M, part)
        F = Mesh(); [F.tube([(s * 0.095, af, R), (s * 0.095, af + 0.24, 0.90)], 0.024, n, ALU if lod == 0 else EN) for s in (1, -1)]; [F.tube([(s * 0.095, af + 0.02, R + 0.05), (s * 0.095, af + 0.13, 0.60)], 0.032, n, FR) for s in (1, -1)]; F.box((-0.13, af + 0.18, 0.80), (0.13, af + 0.27, 0.835), 0.01, FR); [F.tube([(0, af + 0.26, 0.95), (s * 0.18, af + 0.28, 0.985), (s * 0.34, af + 0.36, 0.97)], 0.014, 6, FR) for s in (1, -1)]; [F.cyl(0.02, 0.12, 8, (s * 0.34 - 0.06 + s * 0.0, af + 0.365, 0.97), 'x', mat=RUB) for s in (1, -1)]
        sheet(F, [(x, af + R * 1.12 * sin(t), R + R * 1.12 * cos(t)) for t in np.linspace(-0.9, 1.0, 9) for x in (-0.075, 0, 0.075)], [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(8) for j in range(2)], P); F.lathe([(0.0, -0.05), (0.055, -0.045), (0.085, 0.0), (0.09, 0.06)][::-1], n + 2, 'y', (0, af + 0.10, 0.86), FR, caps=False); F.lathe([(0, 0.0), (0.083, 0.0)], n + 2, 'y', (0, af + 0.055, 0.86), Mat('#f4f2e6', 0.05, 0, 0, 0, 0, HEAD), caps=False)
        if lod < 2: [F.tube([(s * 0.22, af + 0.29, 0.98), (s * 0.27, af + 0.26, 1.10)], 0.007, 4, FR) for s in (1, -1)]; [F.merge((lambda q: (q.box((-0.055, -0.012, -0.035), (0.055, 0.012, 0.035), 0.012, FR), q)[1])(Mesh()), None, (s * 0.28, af + 0.255, 1.13)) for s in (1, -1)]; F.box((-0.07, af + 0.17, 0.955), (0.07, af + 0.25, 1.0), 0.012, FR); [F.cyl(0.022, 0.05, 8, (s * 0.15, af + 0.12, 0.84), 'y', mat=Mat('#e08a24', 0.1, 0, 0, 0, 0, IND_L if s > 0 else IND_R)) for s in (1, -1)]
        C.kit(F, STEER); B = Mesh(); loft_tank = [(0.04 + 0.13 * math.sin(pi * min(1, max(0.0, t * 0.92 + 0.10))) ** 0.75, -0.42 + 0.52 * t, 0.80 + 0.055 * math.sin(pi * t * 0.9) - 0.09 * t) for t in np.linspace(0, 1, 7)]; k = (14, 9, 6)[lod]; V = []; Fc = []
        for w, y, z in loft_tank:
            for j in range(k): a = 2 * pi * j / k; V.append((w * np.sign(cos(a)) * abs(cos(a)) ** 0.8, y, z + (0.10 if sin(a) > 0 else 0.085) * np.sign(sin(a)) * abs(sin(a)) ** 0.8))
        for i in range(6): Fc += [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k)[::-1] for j in range(k)]
        c0 = np.array(V); B.add(c0, [f for f in Fc] + [tuple(range(k)), tuple(range(6 * k, 7 * k))[::-1]], True, P); fix(B)
        q = Mesh(); q.prism([(0.08, 0.72), (0.12, 0.80), (0.42, 0.775), (0.55, 0.80), (0.80, 0.87), (0.82, 0.845), (0.55, 0.72)], 0.24, 'x', (-0.12, 0, 0), SE, 0.03 if lod == 0 else 0); q.prism([(0.45, 0.70), (0.55, 0.75), (0.86, 0.86), (0.92, 0.84), (0.72, 0.69)], 0.17, 'x', (-0.085, 0, 0), P, 0.02 if lod == 0 else 0); B.merge(q); B.box((-0.05, 0.89, 0.815), (0.05, 0.925, 0.85), 0.006, Mat('#b01b15', 0.1, 0, 0, 0, 0, TAIL))
        B.box((-0.15, -0.28, 0.27), (0.15, 0.20, 0.50), 0.03, ENd); q = Mesh(); [q.box((-0.17, -0.10, 0.02 * i + 0.0), (0.17, 0.10, 0.02 * i + 0.010), 0, EN) for i in range(9)] if lod == 0 else q.box((-0.16, -0.10, 0), (0.16, 0.10, 0.18), 0, EN); B.merge(q, rotm('x', 18), (0, -0.20, 0.50)); B.cyl(0.095, 0.40, n, (-0.20, 0.06, 0.36), 'x', mat=EN); [B.tube([(s * 0.09, -0.46, 0.80), (s * 0.13, -0.30, 0.62), (s * 0.13, -0.34, 0.30), (s * 0.12, 0.15, 0.25), (s * 0.11, 0.30, 0.42), (s * 0.09, 0.06, 0.74)], 0.02, 6 if lod == 0 else 4, FR) for s in (1, -1)]
        [B.tube([(s * 0.11, 0.26, 0.38), (s * 0.115, 0.70, R)], 0.024, 6, ENd) for s in (1, -1)]; [B.tube([(s * 0.13, 0.62, 0.36), (s * 0.12, 0.52, 0.70)], 0.022, 6, Mat('#a02418', 0.4, 0)) for s in (1, -1)]; B.tube([(-0.09, -0.32, 0.55), (-0.12, -0.42, 0.40), (-0.12, -0.30, 0.22), (-0.13, 0.2, 0.22), (-0.16, 0.40, 0.30)], 0.024, 7 if lod == 0 else 4, CHR); B.tube([(-0.165, 0.38, 0.29), (-0.18, 0.86, 0.42)], 0.045, n, CHR)
        if lod < 2: [B.tube([(s * 0.12, 0.10, 0.27), (s * 0.24, 0.12, 0.27)], 0.013, 5, RUB) for s in (1, -1)]; B.box((-0.06, 0.90, 0.62), (0.06, 0.93, 0.76), 0.004, DKT); B.tube([(-0.02, 0.88, 0.80), (0, 0.95, 0.70)], 0.01, 4, DKT); B.tube([(0.10, -0.02, 0.24), (0.20, 0.05, 0.03)], 0.011, 5, FR)
        C.kit(B); lv.append(C.arrays(ao=True, rays=(24, 14, 8)[lod]))
    r3 = lambda A: [[round(float(v), 3) for v in p] for p in A]; m = dict(wheels=r3([(0, R, -af), (0, R, -af), (0, R, -ar), (0, R, -ar)]), r=R, hull=r3([(s * 0.18, h, l) for s in (1, -1) for h in (0.25, 0.85) for l in (0.75, -0.85)]), hull2=[], L=[1.02, -1.0], W=0.34, H=1.1, seat=[0.0, 0.80, 0.25], doors=[[0.34, 0.6, 0.0]], mass=210, kind='bike', seats=2); return lv, m
def fix(B):
    """Make a closed blob's faces point outwards."""
    V = B.verts(); c = V.mean(0)
    for i, f in enumerate(B.f):
        a, b, d = V[f[0]], V[f[1]], V[f[2]]
        if np.dot(np.cross(b - a, d - a), (a + b + d) / 3 - c) < 0: B.f[i] = tuple(f[::-1])
@car
def courier():
    def draw_(c, cv, X0): S = cv['S']; fuel_door(S, 1.33, 1.02, 0.08); S.poly([(0.2, 0.42), (2.9, 0.42), (2.9, 2.3), (1.35, 2.3)], None, '#d8582a'); S.poly([(0.05, 0.42), (0.2, 0.42), (1.35, 2.3), (1.20, 2.3)], None, '#1f2f45'); cv['R'].poly([(-0.1, 0.70), (1.1, 0.70), (1.1, 1.36), (-0.1, 1.36)], None, '#d8582a'); text(S, 'PILOT', 1.90, 1.70, 0.34, '#f4eddc', '#d8582a'); text(S, 'COURIER CO.', 1.90, 1.42, 0.15, '#1f2f45', '#d8582a')
    return std(van_base('courier', extras=VEX, draw=draw_, meta=dict(mass=2300, kind='van', seats=2, paint='#e9e4d6')))
@car
def pell():
    c = SPEC['hauler']()
    def extra(c, X0):
        w = 1022 - X0[0]; im = Image.new('RGBA', (w, 520), (20, 22, 24, 255)); p, _ = plate_im(c, (700, 0)); im.paste(p.crop((0, 0, 122, 62)), (0, 0)); d = ImageDraw.Draw(im); c['ext'] = (w, 520); d.rectangle((123, 1, 301, 133), fill=(74, 82, 92, 255)); [d.line((123, y, 301, y), fill=(52, 58, 66, 255), width=2) for y in range(8, 132, 11)]; d.rectangle((205, 112, 219, 120), fill=(20, 22, 24, 255)); z = 3; b = Image.new('RGBA', (w * z, 200 * z), (22, 34, 54, 255)); e = ImageDraw.Draw(b)
        e.rectangle((0, 160 * z, w * z, 170 * z), fill=(168, 44, 38, 255)); e.text((w * z / 2, 74 * z), 'PELL', font=font(108 * z), fill=(232, 230, 222, 255), anchor='mm'); e.text((w * z / 2, 138 * z), 'M A R I T I M E   G R O U P', font=font(22 * z), fill=(180, 188, 198, 255), anchor='mm'); [e.line([(x * z + t * 60 * z, (40 + 5 * sin(t * 6.28)) * z) for t in np.linspace(0, 1, 20)], fill=(168, 44, 38, 255), width=4 * z) for x in (24, w - 90)]; im.paste(b.resize((w, 200), Image.LANCZOS), (0, 134)); return im
    c.update(name='pell', extra=extra, meta=dict(c['meta'], paint='#1b2a42')); return c
def go(n):
    import time, traceback
    t = time.time()
    try:
        D = ROOT + '/build/cars/'
        if n == 'kestrel': lv, m = build_bike(); write_car(D + n + '.bin', lv, m); return f"{n} {'/'.join(str(sum(len(v['I']) for v in S.values())) for S in lv)} tris {time.time() - t:.1f}s"
        c = SPEC[n](); n in ('hauler', 'pell', 'taxi', 'police', 'ambulance', 'towline') and c.update(ext2=1); L0, L1 = c['plan'][0][0], c['plan'][-1][0]; lv, a, b, m = build(c); write_car(D + n + '.bin', lv, m); Image.fromarray((np.clip(np.dstack([to_srgb(srgb_id(a[..., :3])), a[..., 3]]), 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(D + n + '_a.png'); Image.fromarray((np.clip(b, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(D + n + '_b.png'); return f"{n} {'/'.join(str(sum(len(v['I']) for v in S.values())) for S in lv)} tris {time.time() - t:.1f}s"
    except Exception: return n + ' FAIL ' + ' | '.join(traceback.format_exc().strip().splitlines()[-7:])
srgb_id = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[1:] or list(SPEC)
    if len(names) == 1: print(go(names[0]))
    else:
        with ProcessPoolExecutor(4) as ex: print('\n'.join(ex.map(go, names)))
