"""Sound effects built from real recordings (all CC0, see CREDITS): cut, layered, squeezed and given weight. python3 foley.py [names] -> game/audio/sfx/*.wav (32 kHz mono)"""
import numpy as np, sys, os, glob, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve
from fractions import Fraction
SR = 32000; S = '/opt/src/snd/'; OUT = '/home/user/saltline/game/audio/sfx/'; REG = {}; _i = {}; _c = {}
def index():
    if not _i:
        for a, d, g in os.walk(S):
            if '/.git' in a: continue
            for f in g:
                if f.lower().endswith(('.wav', '.ogg', '.mp3', '.flac')): _i[os.path.join(a, f)[len(S):]] = 1
    return _i
def find(q):
    L = [p for p in index() if q.lower() in p.lower()]; assert L, 'no recording ' + q
    return S + sorted(L, key=lambda p: (len(p), p))[0]
def every(q): return [S + p for p in sorted(index()) if q.lower() in p.lower()]
def rs(x, a, b):
    if a == b: return x
    f = Fraction(int(b), int(a)).limit_denominator(2000); return resample_poly(x, f.numerator, f.denominator)
def src(q, rate=1.0):
    p = q if q.startswith('/') else find(q); k = (p, round(rate, 3))
    if k not in _c: y, sr = sf.read(p, dtype='float64', always_2d=True); y = y.mean(1); y = y - y.mean(); _c[k] = rs(y, sr * rate, SR)
    return _c[k].copy()
def db(v): return 10 ** (v / 20)
def fl(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x)
    if hi and hi < SR * .49: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x)
    return x
def rms(x, ms=5):
    n = max(int(SR * ms / 1000), 1); c = np.cumsum(np.concatenate([np.zeros(1), x * x])); i = np.arange(len(x)); a = np.maximum(i - n // 2, 0); b = np.minimum(i - n // 2 + n, len(x)); return np.sqrt(np.maximum(c[b] - c[a], 0) / n + 1e-12)
def onsets(x, thr=-9, gap=0.9):
    e = rms(x, 4); d = 20 * np.log10(e / e.max()); L = []; last = -1e9
    for i in np.nonzero(d > thr)[0]:
        if i - last > gap * SR: L.append(i)
        last = i if i - last > gap * SR or i - last < gap * SR else last
    out = []
    for i in L:                                                            # back to where the sound really starts
        j = i; lim = max(i - int(.12 * SR), 0)
        while j > lim and d[j] > -34: j -= 8
        out.append(j)
    return out
def take(x, k=0, dur=1.0, pre=0.002, fade=None, thr=-9, gap=0.9):
    o = onsets(x, thr, gap); i = max(o[min(k, len(o) - 1)] - int(pre * SR), 0); y = x[i:i + int(dur * SR)].copy(); return fin(y, fade or dur * 0.35)
def fin(y, f): n = min(int(f * SR), len(y)); y[len(y) - n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 1.5; m = 32; y[:m] *= np.linspace(0, 1, m); return y
def unit(x): return x / (np.abs(x).max() + 1e-9)
def lv(x, d=0.0):                                                          # brings the loudest 40 ms to d dB (rms)
    return x / rms(x, 40).max() * db(d)
def mix(dur, *L):                                                          # (sound, dB, start)
    o = np.zeros(int(dur * SR))
    for q in L:
        x, g, at = (list(q) + [0.0, 0.0])[:3]; i = int(at * SR); n = min(len(x), len(o) - i)
        if n > 0: o[i:i + n] += x[:n] * db(g)
    return o
def comp(x, thr=-14, ratio=4, att=2, rel=60):
    e = rms(x, 2); g = np.ones(len(x)); a = np.exp(-1 / (att * SR / 1000)); r = np.exp(-1 / (rel * SR / 1000)); d = 20 * np.log10(e + 1e-9) - 20 * np.log10(e.max() + 1e-9); t = np.where(d > thr, (thr - d) * (1 - 1 / ratio), 0); s = 0.0
    for i in range(0, len(x), 16):
        v = t[i]; k = a ** 16 if v < s else r ** 16; s = k * s + (1 - k) * v; g[i:i + 16] = s
    return x * 10 ** (g / 20)
def sat(x, k): return np.tanh(x * k) / np.tanh(k)
def snap(x, g=5, ms=9): n = len(x); t = np.arange(n) / SR; return x * (1 + (db(g) - 1) * np.exp(-t / (ms / 1000)))
def thump(f0, f1, d, dur=.5, bend=.03, seed=1): t = np.arange(int(dur * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t / bend); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(t / .0015, 1) * np.exp(-t / d)
def noise(dur, seed=1): return np.random.default_rng(seed).standard_normal(int(dur * SR))
def street(x, wet=.5, size=1.0, seed=3, hi=3800, dur=1.3):                  # what comes back from the walls: one soft slap and a dark, dense wash
    n = int(dur * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; ir = r.standard_normal(n) * (np.exp(-t / (.10 * size)) * .7 + np.exp(-t / (.34 * size)) * .3) * np.clip((t - .018) / .03, 0, 1)
    for at, g in ((.062, 1.5), (.135, .9), (.23, .55)): c = at * size * r.uniform(.85, 1.15); ir += r.standard_normal(n) * g * np.exp(-((t - c) / (.011 * size)) ** 2)
    ir = fl(ir, 150, hi); ir /= np.sqrt((ir ** 2).sum()); z = np.concatenate([x, np.zeros(n)]); return z + fftconvolve(z, ir)[:len(z)] * wet
def end(x, pk=.94, k=1.6, lo=28, dur=None, fade=.25, floor=-52):
    x = fl(x, lo); x = sat(unit(x), k); e = rms(x, 20); i = np.nonzero(20 * np.log10(e / e.max()) > floor)[0]; n = min(len(x), i[-1] + int(.05 * SR)); n = min(n, int(dur * SR)) if dur else n; return unit(fin(x[:n].copy(), min(fade, n / SR * .4))) * pk
def reg(n=1):
    def w(f):
        for i in range(n): REG[f.__name__ + ('_%d' % i if n > 1 else '')] = (f, i)
        return f
    return w
# ------------------------------------------------------------------ guns
def gun(L, i, dur, low, crack=0, k=2.2, echo=.25, size=1.0, seed=0, body=.05, hold=.0):
    """L = [(recording, shot, dB)…] the first is the voice of the gun, the rest are further microphones; low = (dB, from Hz, to Hz, decay); crack: dB of the first four milliseconds; body: how fast it falls after the blow"""
    P = []; t = np.arange(int(dur * SR)) / SR; sh = hold + (1 - hold) * (np.exp(-t / body) * .82 + .18 * np.exp(-t / (body * 6)))
    for j, (q, s, g) in enumerate(L): y = take(src(q), s, dur, fade=dur * .5, thr=-7, gap=1.2); y = fl(y, 70); y = np.pad(y, (0, max(len(t) - len(y), 0)))[:len(t)]; P.append((lv(y * sh, 0), g, 0.0))
    c = noise(.06, 90 + i + seed); w = np.arange(len(c)) / SR; c = fl(c, 1500) * np.exp(-w / .0035) + fl(c, 500, 3000) * np.exp(-w / .011) * .8; P.append((lv(c, 0), crack, 0.0)); g, a, b, d = low; P.append((lv(thump(a, b, d, .6), 0), g, .001))
    x = mix(dur, *P); x = sat(x / rms(x, 15).max() * .9, k * .55); x = street(x, echo, size, 3 + i + seed, dur=min(dur * 1.1, 1.8)); return end(x, .97, 1.25, 34, dur + .45, dur * .6)
@reg(3)
def pistol(i): a, s = [('Walther PPQ/X_31P', 0), ('Walther PPQ/X_39P', 1), ('Walther PPQ/X_31P', 1)][i]; return gun([(a, s, 0), ('1911/A_34P', i % 2, -4)], i, .7, (-3, 185, 62, .05), 0, 2.6, .22, body=.040)
@reg(3)
def magnum(i): a, s = [('Smith & Wesson 642/V_22P', 0), ('Smith & Wesson 642/V_27P', 1), ('Smith & Wesson 642/V_22P', 1)][i]; return gun([(a, s, 0), ('Model 1894/L_23P', i % 2, -3)], i, 1.0, (1, 160, 42, .09), 1, 3.4, .30, 1.15, 7, .075)
@reg(4)
def smg(i): a, s = [('Carl Gustav M45/G_31P', 0), ('Carl Gustav M45/G_31P', 1), ('Carl Gustav M45/G_20P', 0), ('Carl Gustav M45/G_33P', 1)][i]; return gun([(a, s, 0), ('PPSh/P_30P', i, -3)], i, .38, (-5, 205, 78, .035), -1, 2.4, .15, .75, 11, .028)
@reg(3)
def shotgun(i): a, s = [('Mossberg/N_26P', 0), ('Mossberg/N_26P', 1), ('Nova/O_21P', 0)][i]; return gun([(a, s, 0), ('Model 12/K_22P', i % 2, -4)], i, 1.1, (2, 140, 36, .13), -1, 3.6, .32, 1.2, 17, .10)
@reg(4)
def rifle(i): a, s = [('AK-47/C_31P', 0), ('AK-47/C_36P', 1), ('AK-47/C_36P', 0), ('AK-47/C_31P', 1)][i]; return gun([(a, s, 0), ('AK-47/C_34P', i, -3)], i, .75, (-2, 175, 52, .06), 1.5, 3.0, .25, 1.0, 23, .045)
@reg(2)
def sniper(i): a, s = [('Mosin Nagant/M_26P', 0), ('Mosin Nagant/M_26P', 1)][i]; return gun([(a, s, 0), ('Tikka/W_24P', i, -4), ('Mosin Nagant/M_21P', i, -8)], i, 1.6, (1, 150, 34, .15), 2, 3.4, .42, 1.7, 29, .11)
@reg(3)
def gunfar(i):                                                               # several streets away: a dull knock and its echoes
    a, s = [('Mosin Nagant/M_21P', 0), ('AK-47/C_34P', 1), ('Model 1894/L_17P', 0)][i]; x = take(src(a), s, 1.0, fade=.6, thr=-7, gap=1.2); x = fl(lv(x, 0), 60, 1700); return end(street(x, 1.15, 1.9, 40 + i, 1500, 2.0), .8, 1.2, 40, 2.4, 1.2)
@reg()
def rocket(i): a = take(src('SFX/Blast.ogg'), 0, 1.6, thr=-14); b = lv(fl(noise(1.8, 21), 200, 4200) * np.exp(-((np.arange(int(1.8 * SR)) / SR - .16) / .32) ** 2), 0); c = gun([('Nova/O_17P', 0, 0)], 0, 1.0, (1, 130, 40, .2), -4, 2.4, .3, body=.12); return end(mix(2.0, (lv(c, 0), 0), (lv(a, 0), -5, .01), (b, -4)), .95, 2.0, 30, 2.0, 1.0)
# ------------------------------------------------------------------ fists, boots, bats
def blow(q, dur=.45, back=.018, rate=1.0, k=0):                             # the hit itself, without the swing in front of it
    x = src(q, rate); e = rms(x, 4); i = int(e.argmax()); d = 20 * np.log10(e / e.max()); j = i; lim = max(i - int(back * SR), 0)
    while j > lim and d[j] > -20: j -= 4
    return fin(x[max(j, 0):max(j, 0) + int(dur * SR)].copy(), dur * .5)
def pick(L, i): return L[i % len(L)]
@reg(8)
def punch(i):
    h = 'hit%02d.mp3' % (3, 7, 12, 16, 20, 22, 26, 33)[i]; t = 'wet_towel_on_body-%02d' % (3, 9, 12, 25, 31, 33, 37, 39)[i]
    return end(mix(.5, (snap(lv(blow(h, .42), 0), 4, 8), 0), (lv(fl(blow(t, .3), 300), 0), -7, .002), (lv(blow('qubodupPunch0%d.flac' % (i % 5 + 1), .3), 0), -5), (lv(thump(150, 62, .045 + .004 * i, .3, .018), 0), -1)), .95, 2.2, 45, .42, .2)
@reg(5)
def kick(i):
    h = 'hit%02d.mp3' % (8, 21, 34, 35, 37)[i]; return end(mix(.65, (snap(lv(blow(h, .5, rate=.86), 0), 4, 10), 0), (lv(blow('wet_towel_on_body-%02d' % (34 + i), .4, rate=.8), 0), -5, .003), (lv(thump(120, 46, .085, .45, .025), 0), 1)), .97, 2.6, 38, .6, .3)
@reg(6)
def crunch(i):                                                              # bone and gristle
    return end(mix(.75, (snap(lv(blow('Wet Break %d.wav' % (1, 3, 4, 6, 7, 8)[i], .55), 0), 5, 8), 0), (lv(blow('Deep Break %d.wav' % (1, 2, 4, 6, 8, 10)[i], .5), 0), -2, .012), (lv(blow('impactcrunch0%d' % (1, 3, 4, 5, 3, 4)[i], .4), 0), -5, .004), (lv(blow('hit%02d.mp3' % (20, 22, 26, 30, 33, 35)[i], .4), 0), -4), (lv(thump(130, 52, .06, .3, .02), 0), -3)), .96, 2.2, 45, .7, .3)
@reg(5)
def gore(i):
    return end(mix(.8, (lv(blow('impactsplat0%d' % (2, 3, 4, 5, 8)[i], .6, .03), 0), 0), (lv(blow('splash_0%d' % (i % 2 + 1), .3, rate=1.3), 0), -9, .02), (lv(blow('wet_towel_on_body-%02d' % (13 + i), .3), 0), -6), (lv(thump(120, 60, .04, .25, .02), 0), -8)), .9, 1.8, 60, .7, .35)
@reg(5)
def bat(i):
    return end(mix(.6, (snap(lv(blow('wood_hit_0%d.ogg' % (1, 3, 5, 6, 8)[i], .35), 0), 5, 6), -2), (lv(blow('Deep Break %d.wav' % (3, 7, 9, 5, 2)[i], .45), 0), -4, .006), (lv(blow('hit%02d.mp3' % (21, 22, 33, 34, 35)[i], .4), 0), 0), (lv(thump(140, 48, .07, .4, .02), 0), 0)), .97, 2.6, 42, .55, .3)
@reg(5)
def drop(i):                                                                # a body goes down: hip first, then the rest
    a = 'wet_towel_on_floor-%02d' % (1, 4, 6, 9, 11)[i]; b = 'wet_towel_on_floor-%02d' % (3, 7, 8, 10, 12)[i]; r = np.random.default_rng(i); d = .07 + .06 * r.random()
    return end(mix(.9, (fl(lv(blow(a, .5, rate=.72), 0), None, 4500), 0), (lv(thump(95, 44, .08, .4, .03), 0), 1), (fl(lv(blow(b, .45, rate=.85), 0), None, 5500), -5, d), (lv(thump(110, 55, .05, .3, .03), 0), -6, d), (lv(blow('paper_0%d' % (i % 4 + 1), .4, .1), 0), -17, .03)), .95, 2.0, 36, .85, .4)
@reg(6)
def whoosh(i): x = src('swosh-%02d.flac' % (2, 6, 11, 17, 23, 28)[i], .62); j = int(rms(x, 12).argmax()); a = max(j - int(.14 * SR), 0); y = x[a:a + int(.36 * SR)]; return unit(fin(fl(y * np.hanning(len(y)) ** .6, 160, 5200), .1)) * .7
# ------------------------------------------------------------------ wrecks
M1 = ['metal_hit_01.ogg', 'bfh1_metal_hit_01', 'metal_hit_03.ogg', 'bfh1_metal_hit_04', 'metal_slam_01', 'bfh1_metal_hit_06', 'Car_Hood_Close', 'metal_hit_05.ogg', 'bfh1_metal_hit_03']; M2 = ['metal_falling_01', 'bfh1_metal_falling_01', 'metal_sheet_03', 'bfh1_metal_falling_03', 'metal_falling_02', 'bfh1_metal_falling_05', 'metal_sheet_05', 'metal drop 2', 'bfh1_metal_falling_02']
GL = ['bfh1_glass_breaking_0%d' % k for k in (1, 2, 3, 4, 5, 6)]; GF = ['bfh1_glass_falling_0%d' % k for k in (1, 2, 3, 4)]
def crumple(dur, seed):                                                     # sheet metal folding: a dense, uneven crackle of small knocks
    r = np.random.default_rng(seed); o = np.zeros(int(dur * SR) + SR); L = [lv(blow(q, .12, rate=r.uniform(.55, .9)), 0) for q in M1]; n = int(90 * dur)
    for _ in range(n): t = r.beta(1.1, 3.0) * dur; x = L[r.integers(len(L))]; i = int(t * SR); o[i:i + len(x)] += x * r.uniform(.15, 1) * np.exp(-t / (dur * .45))
    return lv(o[:int((dur + .3) * SR)], 0)
@reg(4)
def crash_0(i): return end(mix(.8, (lv(blow(pick(['Car_Hood_Close', 'slam_02', 'slam_05', 'door_close_02'], i), .5, rate=.9), 0), 0), (lv(blow(pick(M1, i * 2), .3, rate=.75), 0), -5, .004), (lv(crumple(.16, i), 0), -8), (lv(thump(120, 58, .06, .35, .02), 0), 0)), .9, 2.0, 42, .7, .35)
@reg(4)
def crash_1(i):
    return end(mix(1.5, (lv(thump(125, 44, .11, .5, .025), 0), 2), (snap(lv(blow('hit%02d.mp3' % (21, 34, 35, 22)[i], .4, rate=.7), 0), 5, 8), -1), (lv(crumple(.35, 10 + i), 0), -1), (lv(blow(pick(M1, i + 4), .6, rate=.6), 0), -2, .006), (lv(blow(pick(M2, i), 1.0, .05, rate=.72), 0), -7, .05), (lv(take(src(GL[i]), 0, .9, thr=-12), 0), -6, .035), (lv(blow('bfh1_breaking_0%d' % (i % 3 + 1), .6), 0), -8, .02)), .97, 3.0, 36, 1.4, .6)
@reg(4)
def crash_2(i):
    r = np.random.default_rng(60 + i); L = [(lv(thump(110, 34, .20, .9, .035), 0), 4), (snap(lv(blow('cannon_hit_wall_no_splash' if i % 2 else 'dull-explosion/explosion_dull', .6, rate=.8), 0), 5, 10), -1), (lv(crumple(.7, 20 + i), 0), 1), (lv(blow(pick(M1, i), .8, rate=.45), 0), 0, .004), (lv(blow(pick(M1, i + 3), .8, rate=.55), 0), -2, .07), (lv(take(src(GL[(i + 2) % 6]), 0, 1.2, thr=-12), 0), -3, .04), (lv(take(src('glass_breaking.wav', .85), 0, 1.3, thr=-12), 0), -7, .10)]
    for q in range(5): L.append((lv(blow(pick(M2, i + q * 2), .9, .05, rate=r.uniform(.65, 1.0)), 0), -9 - q * 1.6, .28 + q * .26 + r.uniform(0, .12)))
    L.append((lv(take(src(GF[i]), 0, 1.2, thr=-16), 0), -12, .6)); x = mix(2.6, *L); return end(street(x, .18, 1.2, i, 3000, 1.0), .98, 3.4, 30, 2.7, 1.2)
def debris_(dur, seed, L, n=14):
    r = np.random.default_rng(seed); o = np.zeros(int((dur + 1) * SR))
    for _ in range(n): t = dur * r.beta(1.2, 2.6); x = lv(blow(L[r.integers(len(L))], .7, .05, rate=r.uniform(.7, 1.15)), 0); i = int(t * SR); m = min(len(x), len(o) - i); o[i:i + m] += x[:m] * r.uniform(.2, 1) * np.exp(-t / dur)
    return lv(o, 0)
RK = ['bfh1_rock_falling_0%d' % k for k in range(1, 10)]
@reg(3)
def blast(i):
    a = ['Chunky Explosion.mp3', 'ship_destroyed_1', 'explosion1_0.ogg'][i]; x = mix(4.6, (lv(thump(95, 24, .42, 1.6, .07), 0), 4), (snap(lv(decay(take(src(a, .8), 0, 3.6, thr=-12), .62, .06, .10), 0), 7, 30), 0), (snap(lv(decay(take(src('NenadSimic', .9), 0, 3.5, thr=-12), .55, .05, .08), 0), 5, 30), -1), (lv(blow('cannon_fire_1', 1.6, rate=.8), 0), -2), (lv(fl(noise(.25, i), 700) * np.exp(-np.arange(int(.25 * SR)) / SR / .02), 0), -2), (debris_(2.2, i, RK, 18), -11, .45), (debris_(1.8, 30 + i, M2, 9), -13, .55)); return end(street(x, .35, 2.2, i, 1800, 1.8), .99, 4.0, 24, 4.8, 2.6)
@reg(3)
def blast_small(i):
    a = ['explosion.wav', 'explosion1_0.ogg', 'boatexplode'][i]; x = mix(2.6, (lv(thump(120, 34, .20, .9, .045), 0), 3), (snap(lv(take(src(a, .9), 0, 2.0, thr=-12), 0), 7, 20), 0), (lv(blow('cannon_fire_1', 1.2, rate=1.0), 0), -4), (lv(fl(noise(.2, 40 + i), 900) * np.exp(-np.arange(int(.2 * SR)) / SR / .014), 0), -1), (debris_(1.2, 50 + i, RK, 12), -11, .25)); return end(street(x, .3, 1.5, 9 + i, 2400, 1.2), .98, 3.4, 28, 3.0, 1.5)
@reg(2)
def blast_far(i): x = mix(4.5, (lv(take(src('NenadSimic', (.8, .95)[i]), 0, 4.3, thr=-12), 0), 0), (lv(take(src('explosion_somewhere_far.mp3', .9), 0, 2.6, thr=-12), 0), -3, .05 * i)); return end(fl(street(x, .6, 2.6, 70 + i, 900, 2.2), 28, 1300), .9, 1.5, 24, 5.5, 3.0)
# ------------------------------------------------------------------ glass, wood, stone, tin
@reg(4)
def glass(i): return end(mix(1.6, (snap(lv(take(src(GL[i]), 0, 1.4, thr=-12), 0), 4, 8), 0), (lv(take(src(GF[i]), 0, 1.2, thr=-16), 0), -8, .18), (lv(thump(200, 90, .03, .2, .01), 0), -9)), .93, 1.8, 90, 1.6, .7)
@reg(3)
def shatter(i): return end(mix(2.4, (snap(lv(take(src(GL[(i + 3) % 6], .8), 0, 1.6, thr=-12), 0), 5, 10), 0), (lv(take(src('glass_breaking.wav', (.8, .9, 1.0)[i]), 0, 1.5, thr=-12), 0), -1, .015), (lv(take(src(GL[i]), 0, 1.2, thr=-12), 0), -4, .16), (lv(take(src(GF[i]), 0, 1.3, thr=-16), 0), -6, .42), (lv(take(src(GF[i + 1]), 0, 1.2, thr=-16), 0), -10, .85), (lv(thump(150, 60, .05, .3, .02), 0), -4)), .97, 2.2, 60, 2.4, 1.0)
@reg(4)
def thud(i): return end(mix(.6, (lv(blow('bfh1_hit_%02d' % (2, 5, 8, 11)[i], .5), 0), 0), (lv(thump(105, 52, .06, .35, .02), 0), 0)), .9, 1.9, 42, .5, .25)
@reg(5)
def clang(i): return end(mix(1.5, (snap(lv(blow(pick(['metal_hit_02.ogg', 'bfh1_metal_hit_02', 'metal_hit_04.ogg', 'metal hammering 5.wav', 'bfh1_metal_hit_05'], i), 1.3), 0), 4, 6), 0), (lv(blow(pick(M1, i), .5, rate=.7), 0), -7)), .85, 1.6, 90, 1.4, .8)
@reg(4)
def knock(i): return end(mix(.5, (snap(lv(blow('bfh1_wood_hit_0%d' % (i % 3 + 1) if i < 3 else 'wood_hit_07.ogg', .4), 0), 3, 6), 0), (lv(thump(170, 85, .03, .2, .01), 0), -6)), .85, 1.7, 60, .42, .2)
@reg(5)
def crack(i): return end(mix(.9, (snap(lv(blow('crack%02d.mp3' % (1, 3, 5, 7, 9)[i], .8), 0), 4, 8), 0), (lv(blow('bfh1_wood_breaking_0%d' % (i % 4 + 1), .7), 0), -5, .02), (lv(thump(150, 70, .04, .3, .015), 0), -6)), .92, 2.0, 60, .8, .4)
@reg(6)
def hitstone(i): return end(mix(.7, (snap(lv(blow(['bfh1_rock_hit_01', 'bfh1_rock_breaking_01', 'bfh1_rock_breaking_02', 'bfh1_rock_breaking_03', 'item_stone_02', 'item_stone_03'][i], .5), 0), 5, 5), 0), (lv(blow(pick(RK, i), .5, .03), 0), -10, .06), (lv(fl(noise(.05, i), 2500) * np.exp(-np.arange(int(.05 * SR)) / SR / .004), 0), -4)), .85, 2.2, 160, .6, .3)
@reg(4)
def hitmetal(i): return end(mix(.8, (snap(lv(blow(['metal_01.ogg', 'metal_05.ogg', 'metal_09.ogg', 'metal_12.ogg'][i], .6), 0), 5, 5), 0), (lv(fl(noise(.05, 9 + i), 3000) * np.exp(-np.arange(int(.05 * SR)) / SR / .003), 0), -5)), .85, 2.0, 180, .7, .4)
# ------------------------------------------------------------------ feet
@reg(8)
def step(i): q = ['Fantozzi-StoneL1.flac', 'Fantozzi-StoneR1.flac', 'Fantozzi-StoneL2.flac', 'Fantozzi-StoneR2.flac', 'Fantozzi-StoneL3.flac', 'Fantozzi-StoneR3.flac', '02-footstep.ogg', '04-footstep.ogg'][i]; return end(mix(.34, (lv(blow(q, .3, .03), 0), 0), (lv(thump(130, 75, .022, .12, .01), 0), -7)), .85, 1.5, 70, .3, .14, -44)
@reg(6)
def grass(i): return end(lv(blow(['leaves01.ogg', 'leaves02.ogg', 'Fantozzi-SandL1.flac', 'Fantozzi-SandR1.flac', 'Fantozzi-SandL2.flac', 'Fantozzi-SandR3.flac'][i], .32, .06), 0), .8, 1.3, 90, .32, .16, -42)
def cuts(q, n, dur, gap): x = src(q); o = onsets(x, -14, gap); return [fin(x[max(a - 40, 0):a + int(dur * SR)].copy(), dur * .5) for a in o][:n]
@reg(6)
def wood(i): L = ['wood01.ogg', 'wood02.ogg', 'wood03.ogg']; x = blow(L[i % 3], .3, .03, rate=(1.0, .92)[i // 3]); return end(mix(.36, (lv(x, 0), 0), (lv(thump(150, 88, .03, .16, .01), 0), -5)), .85, 1.5, 60, .32, .16, -44)
# ------------------------------------------------------------------ cars
def decay(x, tau, hold=.05, left=.10): t = np.arange(len(x)) / SR; return x * (left + (1 - left) * np.exp(-np.maximum(t - hold, 0) / tau))
@reg(2)
def door_open(i): a = ['cardoorsfx/door_opening.wav', 'Car_Door_Open.ogg'][i]; return end(mix(.75, (snap(lv(blow(a, .55, .03, rate=.92), 0), 4, 6), 0), (lv(blow(['door-05.flac', 'door-09.flac'][i], .3), 0), -7, .02), (lv(thump(150, 80, .03, .2, .01), 0), -8)), .8, 1.7, 60, .6, .25, -46)
@reg(3)
def door_close(i): a = ['cardoorsfx/door_closing.wav', 'Car_Door_Close.ogg', 'slam_02'][i]; return end(mix(.8, (snap(lv(blow(a, .5, .02, rate=(.9, .92, .85)[i]), 0), 4, 7), 0), (lv(thump(105, 52, .055, .35, .02), 0), 1), (lv(blow('Car_Hood_Close.ogg', .35, rate=.95), 0), -9, .008), (lv(blow('door-03.flac', .25), 0), -11, .05)), .92, 2.0, 40, .65, .3, -46)
@reg(2)
def ignition(i):                                                            # starter motor, then the engine catches
    a = ['engine_start_up_01.wav', 'Car_Engine_Start_Up.ogg'][i]; x = src(a); x = lv(x[:int(1.5 * SR)], 0); return end(mix(1.5, (x, 0), (fl(x, None, 160), 4)), .85, 1.8, 45, 1.45, .5)
def tyre(dur, seed, base=860.0):
    """rubber sticking and slipping: a howl that never holds its note, its overtones, and the rubbing itself"""
    n = int(dur * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; o = np.zeros(n)
    def slow(hz, k): q = r.standard_normal(max(int(dur * hz), 4) + 1); q[-1] = q[0]; return k * np.interp(t, np.linspace(0, dur, len(q)), q)
    for j, (f, g, bw) in enumerate(((base, 1.0, .018), (base * 1.31, .62, .022), (base * 1.93, .34, .025), (base * .68, .40, .03))):
        fm = f * 2 ** (slow(3.0, .055) + slow(11.0, .022) + slow(46.0, bw)); ph = 2 * np.pi * np.cumsum(fm) / SR; am = np.clip(.62 + slow(7.0, .30) + slow(27.0, .22), .05, 1.4); c = np.sin(ph) + .45 * np.sin(2 * ph + 1) + .28 * np.sin(3 * ph + 2) + .12 * np.sin(4 * ph); o += sat(c * am * .9, 1.6) * g
    rub = fl(r.standard_normal(n), 420, 2600) * np.clip(1 + slow(16.0, .4), .2, 2); grit = fl(r.standard_normal(n), 2600, 8000); return lv(o, 0) + lv(rub, -5) + lv(grit, -15)
def bed(x, xf=1.0):                                                         # the end flows into the beginning
    n = int(xf * SR); w = np.linspace(0, np.pi / 2, n); y = x[n:].copy(); y[-n:] = y[-n:] * np.cos(w) + x[:n] * np.sin(w); return y
def lay(q, dur, at=0.0, rate=1.0, xf=1.2):                                  # as much of a recording as is needed, repeated with soft joints if it is too short
    x = src(q, rate)[int(at * SR):]; n = int(dur * SR); f = int(xf * SR); o = np.zeros(n + len(x)); p = 0; w = np.sin(np.linspace(0, np.pi / 2, f))
    while p < n: y = x.copy(); y[:f] *= w if p else 1; y[-f:] *= w[::-1]; o[p:p + len(y)] += y; p += len(y) - f
    return o[:n]
def even(x, k=.7, ms=900):                                                  # takes the big swells out of a background
    e = rms(x, ms); return x * (e / np.median(e)) ** -k
def quiet(x, pk=.8, target=-20):                                            # loops are levelled by loudness, not by their highest point
    x = x / np.sqrt((x ** 2).mean()) * db(target); m = np.abs(x) > pk * .8; return np.where(m, np.sign(x) * (pk * .8 + pk * .2 * np.tanh((np.abs(x) - pk * .8) / (pk * .2))), x)
@reg()
def skid_l(i=0): return quiet(bed(tyre(3.6, 5), .6), .9, -15)
@reg()
def skid2_l(i=0): return quiet(bed(tyre(3.2, 9, 640.0), .6), .9, -15)
@reg()
def dirt_l(i=0): r = np.random.default_rng(96); d = 3.4; x = fl(noise(d, 96), 90, 700) * 1.0; g = np.zeros(int(d * SR)); L = [lv(blow(q, .16, .02), 0) for q in ('gravel.ogg', 'Fantozzi-SandL1.flac', 'Fantozzi-SandR3.flac', 'leaves01.ogg', 'bfh1_rock_falling_03')]; [g.__setitem__(slice(i, i + len(y)), g[i:i + len(y)] + y * v) for i, y, v in ((int(r.uniform(0, d - .2) * SR), L[r.integers(5)], r.uniform(.15, 1)) for _ in range(190))]; return quiet(bed(lv(x, -5) + lv(g, 0), .6), .9, -16)
@reg()
def scrape_l(i=0):                                                             # bare metal dragged over the road
    x = lay('DraggingMetallicObject', 4.4, .15, 1.0, .5); y = np.concatenate([src('scrapes/scrape-%d.wav' % k)[int(.12 * SR):int(1.0 * SR)] for k in (1, 3, 5, 7, 8)]); y = np.pad(y, (0, max(int(4.4 * SR) - len(y), 0)))[:int(4.4 * SR)]; return quiet(bed(even(lv(x, 0), .5, 120) + even(lv(y, -3), .4, 200) + lv(fl(noise(4.4, 7), 1800, 7000), -13), .5), .9, -16)
@reg()
def road_l(i=0): return quiet(bed(even(fl(lay('gatve Varniu_2', 7.0, 27.5), 45, 1500), .9) + lv(fl(noise(7.0, 94), 60, 900), -4), 1.0), .8, -19)
@reg()
def horn_0_l(i=0): return hornl((410, 517), 1.25, 1)
@reg()
def horn_1_l(i=0): return hornl((349, 441), 1.45, 2)
@reg()
def horn_2_l(i=0): return hornl((185, 233, 277), 1.7, 3)
def hornl(fs, br, seed):                                                    # steel membranes: rich, buzzing, slightly out of tune with each other, blown through a trumpet
    d = 1.2; n = int(d * SR); t = np.arange(n) / SR; o = np.zeros(n); r = np.random.default_rng(seed)
    for f in fs:
        f = round(f * d) / d
        for h in range(1, 15): o += np.sin(2 * np.pi * f * h * t + r.uniform(0, 6)) * h ** (-1.0 / br) * (1.6 if 1500 < f * h < 3200 else 1.0)
    return quiet(sat(unit(o) * 1.5, 1.8) + lv(fl(noise(d, seed), 1500, 5000), -26) * 0, .9, -13)
# ------------------------------------------------------------------ loading
def seq(dur, *L): return mix(dur, *[(snap(lv(blow(q, d, .02, rate=r), 0), 4, 5), g, at) for q, at, g, d, r in L])
@reg()
def reload(i=0): return end(seq(1.5, ('clipload2.wav', .05, -4, .25, .95), ('equipmentclick.wav', .10, -9, .2, 1.0), ('clipload1.wav', .62, 0, .3, .92), ('gun_reload_lock_or_click', 1.05, -1, .4, .95)), .75, 1.5, 90, 1.5, .1, -56)
@reg()
def reload_rifle(i=0): return end(mix(1.9, (lv(src('assaultriflereload1_0.wav')[:int(1.6 * SR)], 0), 0, .05), (snap(lv(blow('clipload1.wav', .3, rate=.75), 0), 4, 6), -3, .66), (lv(thump(170, 90, .02, .12, .01), 0), -8, .66)), .8, 1.6, 80, 1.9, .1, -56)
@reg()
def reload_shotgun(i=0): return end(mix(2.0, (lv(take(src('First Shell.mp3'), 0, .5, thr=-14), 0), -2, .02), (lv(take(src('Subsequent Shells.mp3'), 0, .42, thr=-14), 0), -2, .45), (lv(take(src('Subsequent Shells.mp3'), 1, .42, thr=-14), 0), -2, .85), (snap(lv(take(src('ShotgunSounds/Rack.mp3'), 0, .75, thr=-16), 0), 4, 8), 0, 1.25)), .85, 1.6, 70, 2.0, .1, -56)
@reg()
def reload_revolver(i=0): return end(mix(1.8, (snap(lv(blow('gun_reload_lock_or_click', .25, rate=1.1), 0), 4, 5), -2, .02), *[(lv(blow('singlebullet1.wav', .2, rate=1.05 - .03 * k), 0), -5, .38 + .15 * k) for k in range(6)], (snap(lv(blow('clipload2.wav', .25, rate=.8), 0), 5, 6), 0, 1.42)), .75, 1.5, 100, 1.8, .1, -56)
@reg()
def rack(i=0): return end(mix(.7, (snap(lv(take(src('shotguncock_0.wav'), 0, .5, thr=-16), 0), 4, 7), 0)), .75, 1.6, 80, .6, .15, -50)
@reg()
def click(i=0): return end(mix(.2, (snap(lv(blow('gun_reload_lock_or_click', .14, rate=1.3), 0), 4, 3), 0)), .6, 1.3, 300, .18, .08, -48)
# ------------------------------------------------------------------ water, weather, animals
@reg(3)
def splash(i): return end(mix(1.7, (snap(lv(blow('water_splash-0%d.flac' % (1, 4, 6)[i], 1.1, .05, rate=.8), 0), 3, 20), 0), (lv(take(src('cannon_miss_0.ogg', (.8, .95, 1.1)[i]), 0, 1.4, thr=-14), 0), -1), (lv(thump(120, 48, .08, .4, .03), 0), -3)), .92, 1.9, 45, 1.6, .7)
def longest(q, k, dur, pre=.35):                                            # the k-th loudest place of a long recording
    x = src(q); e = rms(fl(x, None, 400), 250)[::256]; P = []
    for i in np.argsort(-e):
        if all(abs(i - j) * 256 > 6 * SR for j in P): P.append(i)
        if len(P) > k: break
    a = max(P[min(k, len(P) - 1)] * 256 - int(pre * SR), 0); return x[a:a + int(dur * SR)].copy()
@reg(3)
def thunder(i): x = longest('rain-thunder.ogg', i, 5.5); x = fl(x, 24, 1900); return end(mix(5.6, (decay(lv(x, 0), 1.9, .6, .05), 0), (decay(lv(fl(lay('NenadSimic', 4.0, 0, .55 + .06 * i, .3), 22, 420), 0), 1.4, .3, .0), 0, .15), (lv(thump(62, 27, .8, 2.4, .2), 0), -2, .2)), .95, 2.0, 24, 5.5, 2.4)
@reg(4)
def gull(i): return end(fl(src('Seagull Ambient %d.wav' % (1, 2, 5, 6)[i]), 400, 7500), .7, 1.1, 300, 3.4, .3, -42)
@reg()
def a_rain_l(i=0): return quiet(bed(even(lv(lay('Rain OGG/3.ogg', 25.5, 2), 0) + lv(fl(lay('Rain OGG/1.ogg', 25.5, .5), 900), -7), .5), 1.5), .8, -21)
@reg()
def rainroof_l(i=0): return quiet(bed(even(lv(fl(lay('rain_on_window_loop', 14.5), 90, 4200), 0) + lv(fl(lay('Rain OGG/4.ogg', 14.5, 3), None, 900), -3), .5), 1.2), .8, -21)
@reg()
def a_sea_l(i=0):                                                              # waves running up the beach one after the other, the surf behind them
    d = 29.0; o = np.zeros(int((d + 6) * SR)); r = np.random.default_rng(4); W = [src(q, v) for q in ('wave_01_cc0-18363', 'wave_04_cc0-18363', 'wave_02_cc0-18363', 'wave_03_cc0-18363') for v in (.55, .7)]; t = 0.0; k = 0
    while t < d: x = W[(k * 3) % 8]; k += 1; x = x * np.sin(np.linspace(0, np.pi, len(x))) ** .7; x = fl(x, 90, 5200); i = int(t * SR); o[i:i + len(x)] += lv(x, r.uniform(-5, 0))[:len(o) - i]; t += r.uniform(1.7, 3.6)
    o = o[:int(d * SR)]; m = 1 + .35 * np.sin(2 * np.pi * np.arange(len(o)) / SR / (d - 2) * 4); return quiet(bed(o + lv(fl(noise(d, 11), 60, 900), -7) * m + lv(fl(noise(d, 12), 900, 5000), -21) * m, 2.0), .85, -20)
@reg()
def a_night_l(i=0):                                                            # crickets, a far road, a little air
    d = 24.0; return quiet(bed(lv(fl(lay('crickets_1.mp3', d, .3), 1500), -9) + lv(even(fl(lay('gatve Varniu_2', d, 1.0, .8), 40, 420), .9), 0) + lv(fl(lay('wind1.wav', d, 12), 80, 900), -8), 2.0), .8, -24)
@reg()
def a_park_l(i=0): d = 28.0; return quiet(bed(lv(fl(lay('birds-isaiah658_0.ogg', d, .5), 700), 0) + lv(fl(lay('wind2.wav', d, 8), 200, 3500), -9) + lv(even(fl(lay('gatve Varniu_2', d, 20.0, .8), 40, 380), .9), -10), 2.0), .85, -23)
@reg()
def a_city_l(i=0): d = 41.0; return quiet(bed(even(lv(fl(lay('gatve Varniu_2', d, .8), 35, 6000), 0), .55, 1500) + lv(fl(lay('StreetAmbience (1).ogg', d, 0), 120, 4500), -7), 2.0), .85, -20)
@reg()
def a_port_l(i=0):                                                             # water against the quay, a generator, iron somewhere
    d = 27.0; o = np.zeros(int((d + 5) * SR)); r = np.random.default_rng(8); t = .4
    while t < d: x = src('water-waves/wave_0%d' % r.integers(1, 5), r.uniform(.7, .95)); x = lv(fl(x * np.sin(np.linspace(0, np.pi, len(x))) ** .6, 80, 3800), r.uniform(-8, -2)); i = int(t * SR); o[i:i + len(x)] += x[:len(o) - i]; t += r.uniform(1.0, 2.6)
    for k in range(6): x = lv(blow(pick(['metal_hit_02.ogg', 'metal_falling_01', 'bfh1_metal_hit_05', 'metal_slam_01', 'winch - Marker #5', 'metal_hit_04.ogg'], k), 1.3, rate=.7), 0); x = fl(street(x, 1.4, 1.8, k, 1600, 1.6), 90, 1500); i = int((2.0 + k * 4.0 + r.uniform(-1, 1)) * SR); o[i:i + len(x)] += lv(x, r.uniform(-15, -9))[:len(o) - i]
    h = fl(lay('steamboat_engine.wav', d, 0, .8, .4), 35, 300); return quiet(bed(o[:int(d * SR)] + lv(h, -9) + lv(even(fl(lay('gatve Varniu_2', d, 4, .7), 35, 350), .9), -6), 2.0), .85, -21)
@reg()
def crowd_l(i=0): d = 24.0; x = lay('crowd_shouting_0.ogg', d, 1.0); return quiet(bed(even(fl(x, 160, 2600), .5, 700), 1.5), .8, -21)
@reg()
def wind_l(i=0): d = 26.0; return quiet(bed(even(lv(fl(lay('wind3.wav', d, 5), 110, 2600), 0) + lv(fl(lay('wind1/wind5.wav', d, 20), 250, 5000), -7), .45, 2500), 2.0), .8, -21)
@reg()
def fire_l(i=0): d = 14.0; x = lay('fireplace-sound-loop/fire.wav', d, 1.0); return quiet(bed(even(lv(x, 0), .3) + lv(fl(noise(d, 31), 30, 220) * (1 + .5 * np.interp(np.arange(int(d * SR)) / SR, np.arange(0, d + .2, .11), np.random.default_rng(3).standard_normal(len(np.arange(0, d + .2, .11))))), -3) + lv(fl(lay('fire.wav', d, 9, .7), 120, 3000), -2), 1.2), .92, -18)
@reg()
def heart(i=0): return end(fl(src('heartbeat_slow_0.wav'), 25, 420), .9, 1.8, 25, 1.4, .3, -40)
@reg()
def winch(i=0): return end(mix(3.4, (lv(src('winch - Marker #8.wav')[:int(3.3 * SR)], 0), 0)), .8, 1.6, 70, 3.3, .5)
@reg()
def shopdoor(i=0): return end(mix(1.0, (lv(blow('door-01.flac', .8, .05), 0), 0), (lv(thump(120, 70, .03, .2, .01), 0), -9, .02)), .7, 1.4, 70, .9, .3)
@reg(2)
def debris(i): return end(debris_(1.6, 80 + i, RK + ['bfh1_wood_breaking_01', 'metal_falling_01'], 12), .8, 1.6, 60, 2.0, .7)
@reg(3)
def shell(i): return end(mix(.5, (lv(fl(blow('metal_%02d.ogg' % (5, 9, 12)[i], .3, rate=(1.9, 2.1, 2.3)[i]), 1500), 0), 0), (lv(fl(blow('metal_%02d.ogg' % (9, 12, 5)[i], .25, rate=2.2), 1800), 0), -6, .13 + .03 * i)), .7, 1.2, 1200, .45, .2, -46)
if __name__ == '__main__':
    import warnings; warnings.filterwarnings('ignore'); names = sys.argv[1:]; dst = os.environ.get('DST', OUT); os.makedirs(dst, exist_ok=True); R = []
    for n, (f, i) in REG.items():
        if names and not any(n == q or n.rsplit('_', 1)[0] == q for q in names): continue
        x = f(i); sf.write(dst + '/' + n + '.wav', x, SR, subtype='PCM_16'); e = rms(x, 40); F = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); R.append('%s %.2fs on%.0fms rms%.0f lo%.2f hi%.2f' % (n, len(x) / SR, np.argmax(rms(x, 2) > rms(x, 2).max() * .3) / SR * 1000, 20 * np.log10(e.max()), F[fr < 160].sum() / F.sum(), F[fr > 2500].sum() / F.sum()))
    print('\n'.join(R))
