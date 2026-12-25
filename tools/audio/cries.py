"""The sounds people make without words, from real recordings (all CC0): effort, ugh (a blow), ow (a wound), yell (panic), die. Every voice of the game gets its own performers, shifted a little in pitch.
cries() -> {clip name: 24 kHz samples}"""
import json, os, glob, sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from fractions import Fraction
SR = 24000; R = None
def data():
    global R
    if R is None: R = json.load(open('/opt/src/snd/hum.json'))
    return R
def pool(k, lo=0, hi=9, has=None, no=()):
    return [r for r in data() if r[0] == k and lo <= r[3] - r[2] <= hi and (has is None or any(h in os.path.basename(r[1]) for h in has)) and not any(n in os.path.basename(r[1]) for n in no)]
def clip(r, pit=1.0, a=None, b=None):
    y, sr = sf.read(r[1], always_2d=True); y = y.mean(1); a = r[2] if a is None else a; b = r[3] if b is None else b; y = y[max(int((a - .03) * sr), 0):int((b + .06) * sr)]
    f = Fraction(SR, int(sr * pit)).limit_denominator(1500); y = resample_poly(y, f.numerator, f.denominator); y = sosfilt(butter(2, 90, 'high', fs=SR, output='sos'), y); n = int(SR * .02); e = np.sqrt(np.convolve(y * y, np.ones(n) / n, 'same') + 1e-10); g = (np.maximum(e, e.max() * .18) / e.max()) ** -.35
    y = y * g; y = y / (np.sqrt(np.convolve(y * y, np.ones(1200) / 1200, 'same')).max() + 1e-9) * .30; y = np.tanh(y * 1.5) / 1.35; m = 60; y[:m] *= np.linspace(0, 1, m); m = min(1400, len(y) // 3); y[-m:] *= np.linspace(1, 0, m) ** 1.4; return y.astype(np.float32)
MEN = ['ma', 'mb', 'mc', 'oldm', 'copm', 'ganga', 'gangb', 'jude']; WOMEN = ['fa', 'fb', 'fc', 'oldf', 'copf', 'gangf', 'wren']
PIT = dict(ma=1.0, mb=1.06, mc=.95, oldm=.87, copm=.93, ganga=.97, gangb=.90, jude=.98, fa=1.0, fb=.95, fc=1.06, oldf=.86, copf=.92, gangf=.97, wren=1.02)
def plan():
    sl, adv, gr, hd, y0, y1, y2, y3, g3, dead, dth, emo, mh = (pool(k) for k in ('sl', 'adv', 'gr', 'hd', 'yell', 'yell', 'yell', 'yell', 'yell', 'dead', 'dth', 'emo', 'mh')); nm = lambda r: os.path.basename(r[1])
    y1 = [r for r in y1 if nm(r).startswith('1yell') and r[3] - r[2] > .3]; y2 = [r for r in y2 if nm(r).startswith('2yell') and r[3] - r[2] > .5]; y3 = [r for r in y3 if nm(r).startswith('3yell') and .6 < r[3] - r[2] < 2.2]; y0 = [r for r in y0 if nm(r).startswith('yell') and r[3] - r[2] > .55]; g3 = [r for r in g3 if nm(r).startswith('3grunt')]
    ah = [r for r in adv if 'hurt' in nm(r) and r[4] > 0]; ae = [r for r in adv if 'attack' in nm(r)]; ad = [r for r in adv if 'death' in nm(r)]; gs = [r for r in gr if r[3] - r[2] < 1.0]; gl = [r for r in gr if r[3] - r[2] >= 1.0]; hs = [r for r in hd if r[3] - r[2] < 1.1]; hl = [r for r in hd if 1.1 <= r[3] - r[2] < 2.2]; dd = [r for r in dead if r[5] > 1100 and r[3] - r[2] > .4 and not any(k in nm(r) for k in ('_47', '_49', '_50'))]; ds = [r for r in dth if r[3] - r[2] > .6]
    P = {}
    P['jude'] = dict(effort=ae, ugh=ah, ow=hs[:3] + gs[:3], yell=y1, die=ad + hl[:3])
    P['ma'] = dict(effort=g3 + ae[2:5], ugh=sl[:8], ow=gs[::2] + sl[8:10], yell=y0, die=gl[:3] + ds[:2])
    P['mb'] = dict(effort=ae[3:9], ugh=sl[4:13], ow=hs, yell=y1[4:], die=hl[:4] + ds[2:4])
    P['mc'] = dict(effort=g3, ugh=emo + sl[9:13], ow=gs[1::2], yell=y3, die=gl[2:6] + dd[:2])
    P['oldm'] = dict(effort=ae[:5], ugh=mh[:4] + emo[:4], ow=mh[1:4] + hs[2:5], yell=y3[5:], die=ds + dd[4:6])
    P['copm'] = dict(effort=g3[::-1] + ae[5:8], ugh=ah[::-1], ow=gs[3:], yell=y2, die=hl[3:] + ds[4:6])
    P['ganga'] = dict(effort=ae[4:], ugh=emo + sl[::2], ow=hs[::-1], yell=y0[::-1], die=gl[4:] + dd[2:5])
    P['gangb'] = dict(effort=g3 + ae[::3], ugh=dd[5:9] + emo[2:], ow=gs[::-1], yell=y2[::-1], die=dd[8:13] + gl[1:3])
    fr = pool('fr'); fa = [r for r in fr if 'attack' in r[1]]; fd = [r for r in fr if 'damaged' in r[1]]; fj = [r for r in fr if 'jump' in r[1]]; fh = pool('fh'); fl = [r for r in fh if r[3] - r[2] > .7]; fs = [r for r in fh if r[3] - r[2] <= .7]; sc = pool('fs') + pool('fs2') + pool('fs3')[:1] + pool('fy')[:1]; ww = pool('ww')
    st = lambda i: fa[i * 3:i * 3 + 3] + fj[i * 3:i * 3 + 3]; da = lambda i: fd[i * 3:i * 3 + 3]
    P['wren'] = dict(effort=st(0), ugh=da(0) + fs[:3], ow=fs[1:4] + da(0)[:2], yell=sc, die=fl); P['fa'] = dict(effort=st(1), ugh=da(1) + fs[2:5], ow=fs + da(1)[:2], yell=sc[::-1], die=fl[::-1]); P['fb'] = dict(effort=st(2), ugh=da(2) + fs[:4], ow=fs[::-1] + da(2)[1:], yell=sc[1:] + ww[:1], die=fl[1:] + fl[:1])
    P['fc'] = dict(effort=st(0)[::-1], ugh=da(1)[::-1] + fs[3:], ow=fs[::2] + da(0), yell=sc[2:] + sc[:1], die=fl); P['oldf'] = dict(effort=st(2)[:3], ugh=fs[::-1], ow=fl + fs[:2], yell=[sc[3], sc[0]], die=fl[::-1]); P['copf'] = dict(effort=st(1)[::-1], ugh=da(2) + fs[1:3], ow=fs[2:] + da(2)[:1], yell=[sc[3], sc[1], sc[0]], die=fl); P['gangf'] = P['copf']
    return P
N = dict(effort=5, ugh=6, ow=5, yell=4, die=4)
def cries():
    O = {}
    for v, K in plan().items():
        for k, L in K.items():
            assert L, (v, k)
            for i in range(N[k]):
                r = L[i % len(L)]; p = PIT[v] * (1.0 if i < len(L) else 1.05 - .02 * (i % 5)); O['%s_%s_%d' % (v, k, i)] = clip(r, p)
    return O
if __name__ == '__main__':
    C = cries(); print(len(C), 'cries', '%.0f s' % (sum(map(len, C.values())) / SR)); L = {}
    for n, y in C.items(): L.setdefault(n.split('_')[1], []).append((len(y) / SR, float(np.sqrt((y ** 2).mean()))))
    print({k: ('%.2f-%.2f s' % (min(a for a, _ in v), max(a for a, _ in v)), 'rms %.2f' % np.mean([b for _, b in v])) for k, v in L.items()}); d = os.environ.get('DST')
    if d:
        for n, y in C.items(): sf.write('%s/%s.wav' % (d, n), y, SR)
