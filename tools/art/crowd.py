"""The people of the street: faces from photographed skin with hair painted and laid lock by lock, one 1024 sheet each in the shared atlas (kinds 6 skin and hair, 7 eye).
usage: crowd.py head|hands|hair|pack <name>          same steps as hero.py; pack writes build/people/head_<name>.bin, hair_<name>.bin and the two pictures"""
from hero import *
import hero as HE, heads as HD, people as PP
from grooms import RECEDE
KF, KI, REP = 6, 7, 0.214; DARK = np.array([0.0110, 0.0098, 0.0090])          # no hair is darker than this (person.gdshader)
R_ = PP.HEADS
def new(n, like, **q): d = dict(R_[like]); d['det'] = dict(d['det'], **q.pop('det', {})); d.update(q); R_[n] = d
new('m7', 'pell', age=0.64, race=(0.02, 0.05, 0.93), det={'chin/chin-cleft-incr': 0.0, 'nose/nose-scale-vert-incr': 0.0, 'nose/nose-width2-incr': 0.4, 'forehead/forehead-scale-vert-incr': 0.0, 'head/head-rectangular': 0.0, 'head/head-square': 0.4, 'nose/nose-point-down': 0.0}, stubble=0.7, weight=0.62, iris=(0.12, 0.16, 0.12), peak=0.0)
new('m8', 'm1', age=0.42, race=(0.72, 0.05, 0.23), det={'head/head-oval': 0.0, 'head/head-triangular': 0.25, 'nose/nose-scale-horiz-decr': 0.2, 'cheek/*-cheek-bones-incr': 0.2, 'mouth/mouth-scale-horiz-incr': 0.2}, stubble=0.25)
new('m9', 'm3', age=0.86, race=(0.94, 0.02, 0.04), det={'nose/nose-volume-incr': 0.2, 'nose/nose-point-down': 0.0, 'neck/neck-double-incr': 0.0, 'mouth/mouth-upperlip-height-decr': 0.0, 'mouth/mouth-angles-up': 0.35, 'head/head-oval': 0.3}, stubble=0.8, iris=(0.07, 0.045, 0.03), moles=1)
new('m10', 'm6', age=0.45, race=(0.12, 0.22, 0.66), det={'nose/nose-hump-incr': 0.15, 'nose/nose-scale-vert-incr': 0.0, 'chin/chin-prominent-incr': 0.25, 'head/head-oval': 0.2, 'eyes/*-eye-scale-incr': 0.15}, stubble=0.6)
new('f7', 'haran', age=0.66, det={'cheek/*-cheek-inner-decr': 0.0, 'cheek/*-cheek-bones-incr': 0.3, 'cheek/*-cheek-volume-incr': 0.35, 'nose/nose-hump-incr': 0.1, 'nose/nose-point-up': 0.25, 'head/head-rectangular': 0.0, 'head/head-round': 0.35, 'mouth/mouth-angles-down': 0.0, 'mouth/mouth-angles-up': 0.45, 'chin/chin-prominent-incr': 0.0}, iris=(0.14, 0.18, 0.10), freckles=0.2, weight=0.58)
new('f8', 'f2', age=0.44, race=(0.86, 0.04, 0.10), det={'head/head-oval': 0.0, 'head/head-round': 0.35, 'chin/chin-prominent-incr': 0.0, 'nose/nose-scale-vert-decr': 0.2, 'cheek/*-cheek-volume-incr': 0.2})
new('f9', 'f3', age=0.86, race=(0.10, 0.84, 0.06), det={'eyebrows/eyebrows-trans-up': 0.1, 'nose/nose-volume-incr': 0.0, 'head/head-round': 0.3}, iris=(0.06, 0.04, 0.03), moles=1)
new('f10', 'f6', age=0.50, race=(0.20, 0.30, 0.50), det={'nose/nose-hump-incr': 0.15, 'cheek/*-cheek-volume-incr': 0.0, 'mouth/mouth-lowerlip-volume-incr': 0.3, 'eyes/*-eye-scale-incr': 0.35}, moles=0)
new('mama', 'abena', age=0.84, det={'head/head-age-incr': 0.25, 'cheek/*-cheek-volume-incr': 0.45, 'neck/neck-double-incr': 0.4, 'eyes/*-eye-bag-incr': 0.4, 'mouth/mouth-dimples-in': 0.0}, weight=0.68, brow=0.9, makeup=0.1)
BR = (0.50, 0.33, 0.22); UP = {'eyes/*-eye-height2-incr': 0.25, 'eyes/*-eye-height2-decr': 0}; T = dict(thin=0.62)
def P(n, cut, over=None, wear=None, **q): return person(n, cut, over, {**T, **(wear or {})}, **q)
FOLK = {
    'm1': P('m1', 'fade', photo=[(DM, 0.65), (DMM, 0.35)], skin='#5c3724', hair='#0c0806', eye=('hazel', 0.35, BR)),
    'm2': P('m2', 'side', UP, photo=[(YM3, 1.0)], skin='#c49470', hair='#0e0b0a', eye=('hazel', 0.30, BR), freckles=0.0),
    'm3': P('m3', 'thin', photo=[(OM, 1.0)], skin='#cfa086', hair='#b8b4ac', eye=('blue', 0.35), lines=1.0, folds=1.2, tired=1.0, lid_up=0.0032),
    'm4': P('m4', 'short', photo=[(MM2, 0.55), (MM, 0.45)], skin='#a87250', hair='#15100d', eye=('hazel', 0.30, BR), lines=0.25, folds=0.9, freckles=0.0),
    'm5': P('m5', 'side', UP, dict(part=-0.032, top=0.0150), photo=[(YM, 0.6), (YM2, 0.4)], skin='#d9a88c', hair='#77634a', eye=('sea_breeze', 0.30)),
    'm6': P('m6', 'curls', None, dict(top=0.0130, side=0.0060, bk=0.0075), photo=[(MM, 0.5), (YM2, 0.5)], skin='#8a5a3e', hair='#0d0a08', eye=('hazel', 0.30, BR), lines=0.2, folds=0.9, freckles=0.0),
    'm7': P('m7', 'buzz', None, dict(line=RECEDE), photo=[(MM, 1.0)], skin='#cf9f84', hair='#4a3a2d', eye=('sea_breeze', 0.25), lines=0.5, folds=1.0, red=1.2),
    'm8': P('m8', 'afro', None, dict(full=0.024), photo=[(DM, 0.75), (YM2, 0.25)], skin='#8a5a3c', hair='#120c09', eye=('hazel', 0.30, BR), freckles=0.1),
    'm9': P('m9', 'buzz', photo=[('old_darkskinned_male_diffuse', 0.75), (DMM, 0.25)], skin='#5a3a28', hair='#9a958c', eye=('hazel', 0.20, BR), lines=1.0, folds=1.1, tired=0.9, lid_up=0.0032),
    'm10': P('m10', 'slick', UP, photo=[(YM2, 0.6), (YM3, 0.4)], skin='#b07a56', hair='#110c0a', eye=('hazel', 0.35, BR), freckles=0.0),
    'f1': P('f1', 'bob', OPEN, photo=[(YF3, 1.0)], skin='#d0a07c', hair='#0e0b0a', lid_up=0.0044, eye=('hazel', 0.25, BR), makeup=0.40, brow=1.2, browh=-0.0020, lips=(0.92, 0.50, 0.48), freckles=0.0),
    'f2': P('f2', 'bun', OPEN, photo=[(DF, 0.8), (DFM, 0.2)], skin='#6b4230', hair='#0c0806', lid_up=0.0044, eye=('hazel', 0.30, BR), makeup=0.45, brow=1.25, browh=-0.0020, lips=(0.95, 0.58, 0.58)),
    'f3': P('f3', 'pixie', photo=[(OF, 1.0)], skin='#d4a68e', hair='#c4c0ba', eye=('grey', 0.30), makeup=0.20, brow=0.9, browh=-0.0010, lips=(0.95, 0.58, 0.56), lines=1.0, folds=1.1, tired=0.9),
    'f4': P('f4', 'long', OPEN, dict(long=(0.23, 0.29)), photo=[(MF, 0.4), (YF2, 0.6)], skin='#b47e5a', hair='#1a100b', lid_up=0.0044, eye=('hazel', 0.30, BR), makeup=0.50, brow=1.35, browh=-0.0020, lips=(0.88, 0.48, 0.47), freckles=0.0),
    'f5': P('f5', 'pony', OPEN, photo=[(YF, 0.65), (YF2, 0.35)], skin='#dcae94', hair='#8a7860', lid_up=0.0046, eye=('blue', 0.30), makeup=0.45, brow=1.1, browh=-0.0020, lips=(0.92, 0.55, 0.54), freckles=0.35),
    'f6': P('f6', 'long', OPEN, dict(long=(0.17, 0.21), part=((0.0, 0.070, 0.012), (0.0, 0.118, -0.095))), photo=[(DF, 0.35), (MF, 0.65)], skin='#8f5e42', hair='#0e0a08', lid_up=0.0040, eye=('hazel', 0.30, BR), makeup=0.35, brow=1.3, browh=-0.0020, lips=(0.92, 0.56, 0.54), freckles=0.0),
    'f7': P('f7', 'bob', OPEN, dict(long=(0.088, 0.102), part=((0.022, 0.070, 0.012), (0.012, 0.118, -0.090)), wave=(0.0030, 0.07)), photo=[(MF, 1.0)], skin='#cfa084', hair='#4d3a2b', eye=('sea_breeze', 0.25), makeup=0.35, brow=1.1, browh=-0.0020, lips=(0.90, 0.56, 0.54), lines=0.45, folds=0.9),
    'f8': P('f8', 'afro', OPEN, dict(full=0.040), photo=[(DF, 1.0)], skin='#7a4c34', hair='#100b09', lid_up=0.0044, eye=('hazel', 0.30, BR), makeup=0.45, brow=1.2, browh=-0.0020, lips=(0.95, 0.55, 0.56)),
    'f9': P('f9', 'bun', None, dict(size=0.026), photo=[('old_lightskinned_female_diffuse2', 1.0)], skin='#c89c7a', hair='#8d8a86', eye=('hazel', 0.20, BR), makeup=0.10, brow=0.9, browh=-0.0010, lines=1.0, folds=1.1, tired=0.8, freckles=0.0),
    'f10': P('f10', 'long', OPEN, photo=[(YF2, 0.55), (YF3, 0.45)], skin='#9a6a48', hair='#0d0907', lid_up=0.0046, eye=('hazel', 0.30, BR), makeup=0.55, brow=1.45, browh=-0.0020, lips=(0.86, 0.46, 0.45), freckles=0.0),
    'mama': P('mama', 'bun', None, dict(size=0.027, thin=1.0), photo=[('old_darkskinned_female_diffuse', 0.6), (DFM, 0.4)], skin='#6b4230', hair='#4a4541', eye=('hazel', 0.25, BR), makeup=0.15, brow=1.0, browh=-0.0015, lines=0.8, folds=1.0, tired=0.6, freckles=0.0),
}
WHO.update(FOLK)
def sheet(n, A_, B_):
    """head 864 x 864, below it the collar bones and one eye"""
    k = WHO[n]()[1]; c = lambda h: lin(np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0); O = []
    ring = None
    for I, col in ((A_, True), (B_, False)):
        I = I.copy()
        if col:          # the change from hair to skin runs over several points of the sheet, and the share is worked out with exactly that: otherwise a light or dark seam shows between the two
            a0 = I[..., 3]; h_ = np.zeros_like(a0); h_[:, :1024] = gaussian_filter(1 - sm(0.02, 0.26, a0[:, :1024]), 4.5); h_ = np.where(h_ < 0.004, 0, h_); t = 1 - h_; w = 0.5 - np.sin(np.arcsin(np.clip(1 - 2 * t, -1, 1)) / 3); I[..., 3] = np.where(h_ > 0, 0.02 + 0.24 * w, np.maximum(a0, 0.262)); fur = h_[..., None]; I[..., :3] = srgb(np.clip(lin(I[..., :3]) / (c(k['skin']) * (1 - fur) + np.maximum(c(k['hair']), DARK) * fur) * REP, 0.0012, 1))
            q_ = lin(I[..., :3]); lm = q_.mean(-1, keepdims=True); nt = lm * (q_ / np.maximum(lm, 1e-4)) ** 0.30; I[..., :3] = srgb(np.clip(q_ * (1 - fur) + nt * fur, 0, 1))          # hair has the colour its wearer is given: what the painting adds to it is light and dark, hardly any hue
            ls = float(sm(0.012, 0.035, (np.maximum(c(k['hair']), DARK) * [0.3, 0.6, 0.1]).sum())); zone = (sm(0.01, 0.10, h_) * sm(0.995, 0.90, h_) * ls)[..., None]; sh_ = lin(I[..., :3]); lo_ = sh_.mean(-1, keepdims=True); up_ = np.sqrt(np.maximum(0.55 * REP / np.maximum(lo_, 1e-3), 1.0)); I[..., :3] = srgb(np.clip(sh_ * (1 - zone + zone * up_), 0, 1))          # the first hairs of fair and brown heads are no dark line
            ear_ = np.zeros_like(a0); ear_[:, :1024] = gaussian_filter(sm(0.38, 0.46, a0[:, :1024]), 1.5); ring = np.zeros_like(a0); ring[:, :1024] = np.clip(gaussian_filter((h_[:, :1024] > 0.02).astype('f4'), 6.0) * 5.0, 0, 1) * (1 - np.clip(ear_[:, :1024] * 1.5, 0, 1))
        elif ring is not None: I[..., 2] = np.maximum(I[..., 2], 0.66 * ring)          # nor does the hair throw a black line on the skin beside it
        if col: e = np.asarray(Image.open(HE.DIR + n + '_hand_a.png')).astype('f4')[:HH.EY, 768:1024] / 255; I[:HH.EY, 1792:2048] = e
        S = np.zeros((1024, 1024, 4), 'f4'); S[:] = [0.5, 0.5, 0.5, 0.35] if col else [0.5, 0.5, 1, 0.6]; S[:864, :864] = shrink(I[:, :1024], 864, 864); S[:864, 864:] = S[:864, 863:864]; S[864:, 2:282] = shrink(I[736:1024, 1024:1524], 280, 160); S[864:, :2] = S[864:, 2:3]; S[864:, 282:296] = S[864:, 281:282]; S[864:, 296:456] = shrink(I[:HH.EY, 1792:2048], 152, 152)[2:3, 2:3]; S[868:1020, 300:452] = shrink(I[:HH.EY, 1792:2048], 152, 152); t_ = shrink(TH.picture()[0 if col else 1], 392, 150).copy(); t_[..., 3] = 0.0 if col else t_[..., 3]; S[866:1024, 460:860] = np.pad(t_, ((4, 4), (4, 4), (0, 0)), mode='edge'); O.append(S)
    return O
def tone_(A):
    """how light the painted hair is on average, as a share of what a lock of the strand sheet shows: the locks take the same tone"""
    I = A[:864, :864]; m = I[..., 3] < 0.030; r = np.median(lin(I[..., :3][m]), 0) / REP; r = r * (0.35 + 0.65 * np.mean(lin(I[..., :3][m]).mean(1) / REP) / max(r.mean(), 1e-3)); return np.clip(r / 1.22 * 1.06, 0.30, 1.0)[None]
def place(U):
    """places on the big sheet (2048 x 1024 pixels) -> 0..1 on the small one"""
    x, y = U[:, 0] * 2048, U[:, 1] * 1024; V = np.column_stack([x * 864 / 1024, y * 864 / 1024]); nk = x >= 1024; ey = (x >= 1791.5) & (y < 256.5); V[nk] = np.column_stack([(x - 1024) * 0.56 + 2, (y - 736) * 160 / 288 + 864])[nk]; V[ey] = np.column_stack([(x - 1792) * 152 / 256 + 300, y * 152 / 256 + 868])[ey]; te = nk & (x >= TAT[0] - 0.5) & (y >= TAT[1] - 0.5); V[te] = np.column_stack([(x - TAT[0]) * 392 / TH.W + 464, (y - TAT[1]) * 150 / TH.HT + 870])[te]; return V / 1024
def pack_folk(n):
    import herohand as HN
    t0 = time.time(); Z = (2048, 1024); close = n == 'mama'; LH, XX, FL, up, eb, M, d, A, dh, nk = head_levels(n, [8600, 2900, 1050, 260]); hu = [of(m, Z, KF, 1.0, XX, mark=np.zeros(len(m.P), bool), fl=FL) for m in LH]; at = (1792, 0); te = lambda q: TH.pieces(WHO[n]()[0], d['lipc'], q, Z, 0.0, 0.0, TAT); hd = [join_([h] + [{**e, 'V': np.column_stack([e['V'][:, 0], np.full(len(e['V']), float(KI))])} for e in E] + t) for h, E, t in zip(hu, (eyes_(eb, M, 24, Z, at) if close else [], eyes_(eb, M, 12, Z, at), eyes_(eb, M, 7, Z, at), []), (te(3) if close else [], te(0), [], []))]; la, hr = hair_pieces(n)
    V, k, ft = fit_of(n); veil(hd, [(M.P, M.F), (nk.P, nk.F), torso(V)] + hull_of(n)); fr = 0.34 * 1024 / 864 * 1024 / 1000 / 4.0; full = LH[0]; tr = cKDTree(full.P); lift = []
    for h in hd: h['U'] = place(h['U']); h['V'][:, 0] = np.where(h['V'][:, 1] < 1, 0.0, 1 + np.where(h['V'][:, 1] < 6.5, fr, 0.0)); h.pop('G'); q, i = tr.query(h['P']); lift.append([int(round(x)) for x in np.where(q < 1e-4, up[i], 0) * 1e4])
    A_, B_ = sheets(n, M, nk, dh, None); B_ = rebaked(LH[1], LH[0].full, B_); S = sheet(n, A_, B_); [Image.fromarray((np.clip(s, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(f'{HD.OUT}head_{n}_{q}.png', compress_level=2) for q, s in zip('ab', S)]; ink = tone_(S[0]); [h.__setitem__('C', np.column_stack([np.clip(h['C'][:, :3] * ink, 0, 1), h['C'][:, 3]])) for h in hr.values() if h is not None]; [seat(hr[q], LH[l], LH[0].full) for q, l in ((0, 1), (1, 2)) + (((3, 0),) if close else ())]; [HE.shards(hr[q], LH[l], name=f'{n} {q}') for q, l in ((0, 1), (1, 2)) + (((3, 0),) if close else ())]; [HE.sink(hd[l], hr[q], eb.mean(0)[1] - 0.06) for q, l in ((0, 1), (1, 2), (2, 3)) + (((3, 0),) if close else ())]; m_ = dict(sex=float(k['sex'] > 0.5)); o = (1, 2, 3, 0) if close else (1, 2, 3); L = [{'body': hd[i]} for i in o]; L[0]['strand'] = la
    if close: L[3]['strand'] = la
    else:
        for l in L[1:]: l['body'].pop('X', None)
    write('head_' + n, L, dict(m_, kind='head', fit=ft, folk=1, eye=[float(x) for x in eb.mean(0)[:3]], lift=[lift[i] for i in o])); write('hair_' + n, [{'strand': hr[q]} if hr[q] is not None else {} for q in ((0, 1, 2, 3) if close else (0, 1, 2))], dict(m_, kind='hair', strands=1, eye=float(eb[0][1]))); print('packed', n, round(time.time() - t0, 1))
if __name__ == '__main__': os.makedirs(DIR, exist_ok=True); n = sys.argv[2]; {'head': head, 'hands': hands, 'hair': hair, 'pack': pack_folk}[sys.argv[1]](n)
