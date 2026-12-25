"""Sound effects, all synthesised: python3 sfx.py [names...] -> game/audio/sfx/*.wav (32 kHz mono, loops end where they begin)"""
import numpy as np, sys, os, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, sosfiltfilt
SR = 32000; OUT = '/home/user/saltline/game/audio/sfx/'; REG = {}; pi = np.pi
def reg(*a, **k):
    def w(f): REG[f.__name__] = f; return f
    return w
def T(s): return np.arange(int(s * SR)) / SR
def rng(s): return np.random.default_rng(s)
def noise(s, seed=1): return rng(seed).standard_normal(int(s * SR))
def filt(x, lo=None, hi=None, o=2):
    ny = SR / 2
    if lo and hi: return sosfilt(butter(o, [lo / ny, min(hi / ny, 0.98)], 'band', output='sos'), x)
    if lo: return sosfilt(butter(o, lo / ny, 'high', output='sos'), x)
    return sosfilt(butter(o, min(hi / ny, 0.98), 'low', output='sos'), x)
def env(t, a, d, p=1.0): return np.minimum(t / max(a, 1e-5), 1.0) * np.exp(-np.maximum(t - a, 0) / d) ** p
def sat(x, k=1.0): return np.tanh(x * k) / np.tanh(k)
def place(buf, x, at, g=1.0):
    i = int(at * SR); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g
def sweep(t, f0, f1, d): f = f1 + (f0 - f1) * np.exp(-t / d); return np.sin(2 * pi * np.cumsum(f) / SR)
def modal(t, fr, dec, amp, seed=1):
    r = rng(seed); o = np.zeros_like(t)
    for f, d, a in zip(fr, dec, amp): o += a * np.sin(2 * pi * f * t + r.uniform(0, 2 * pi)) * np.exp(-t / d)
    return o
def room(x, s=0.6, wet=0.25, hi=5000, seed=5, pre=0.012, lo=120):
    ir = noise(s, seed) * np.exp(-T(s) / (s * 0.22)); ir = filt(filt(ir, None, hi), lo); ir = np.concatenate([np.zeros(int(pre * SR)), ir]); ir /= np.sqrt((ir ** 2).sum())
    y = np.concatenate([x, np.zeros(len(ir))]); return y + fftconvolve(x, ir)[:len(y)] * wet if len(fftconvolve(x, ir)) >= len(y) else y + np.pad(fftconvolve(x, ir), (0, len(y) - len(fftconvolve(x, ir)))) * wet
def loop(x, fade=0.25):                                # crossfades the end into the beginning
    n = int(fade * SR); y = x[:-n].copy(); k = np.linspace(0, 1, n); y[:n] = x[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k); return y
def norm(x, pk=0.89): x = x - x.mean(); return x / max(np.abs(x).max(), 1e-9) * pk
def tail(x, s=0.02): n = int(s * SR); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x
# ---------------------------------------------------------------- guns
def shot(seed, crack=1.0, body=0.09, low=(170, 52), lowk=1.0, dur=1.1, bright=6500, echo=0.35, drive=2.2, ring=0.0):
    t = T(dur); n = noise(dur, seed); a = filt(n, 1800, None) * np.exp(-t / 0.0045) * 2.4 * crack; b = filt(n, 220, bright) * env(t, 0.0006, body * 0.45) * 1.7; c = sweep(t, low[0], low[1], 0.035) * env(t, 0.0012, body * 1.15) * 1.5 * lowk
    d = filt(noise(dur, seed + 1), 90, 1500) * env(t, 0.004, body * 2.6) * 0.42; x = sat(a + b + c + d, drive)
    if ring: x += modal(t, [2100, 3350, 4710], [0.05, 0.035, 0.02], [ring, ring * 0.6, ring * 0.4], seed)
    r = np.zeros_like(t)
    for q, (at, g) in enumerate([(0.043, 0.5), (0.081, 0.40), (0.137, 0.34), (0.212, 0.24), (0.31, 0.16), (0.44, 0.10)]): place(r, filt(x, 150, 2600 - 280 * q), at, g)
    r += filt(noise(dur, seed + 7), 120, 1300) * np.exp(-t / 0.26) * 0.10; return norm(tail(x + r * echo, 0.15))
@reg()
def pistol(): return shot(11, 1.0, 0.075, (210, 70), 0.8, 0.9, 7000, 0.34)
@reg()
def magnum(): return shot(12, 1.2, 0.13, (170, 44), 1.35, 1.3, 6500, 0.46, 2.8)
@reg()
def smg(): return shot(13, 0.9, 0.052, (230, 90), 0.62, 0.6, 7600, 0.26, 2.0, 0.05)
@reg()
def shotgun(): return shot(14, 0.9, 0.17, (145, 40), 1.6, 1.4, 5200, 0.50, 3.0)
@reg()
def rifle(): return shot(15, 1.4, 0.09, (190, 58), 1.0, 1.1, 8200, 0.42, 2.6, 0.04)
@reg()
def sniper(): return shot(16, 1.6, 0.20, (150, 36), 1.6, 2.0, 7600, 0.75, 3.2)
@reg()
def rocket():
    t = T(1.8); n = noise(1.8, 21); a = filt(n, 140, 2400) * env(t, 0.012, 0.42); b = sweep(t, 120, 46, 0.09) * env(t, 0.002, 0.16) * 1.8; w = filt(noise(1.8, 22), 500, 5200) * np.exp(-((t - 0.14) / 0.3) ** 2) * 0.6; return norm(tail(sat(a * 1.5 + b + w, 1.8), 0.4))
@reg()
def click(): t = T(0.09); return norm(modal(t, [2600, 4100, 6200], [0.006, 0.005, 0.003], [1, 0.7, 0.4]) + filt(noise(0.09, 3), 2500) * np.exp(-t / 0.003) * 0.5, 0.6)
@reg()
def reload():
    o = np.zeros(int(1.0 * SR))
    def tick(s, f, d): t = T(0.12); return modal(t, [f, f * 1.62, f * 2.71, f * 3.9], [d, d * 0.8, d * 0.6, d * 0.4], [1, 0.8, 0.5, 0.35], s) + filt(noise(0.12, s), 1500) * np.exp(-t / 0.006) * 0.9
    sl = filt(noise(0.16, 9), 1400, 5200) * np.hanning(int(0.16 * SR)); place(o, tick(1, 1500, 0.010), 0.02, 0.8); place(o, sl, 0.05, 0.22); place(o, tick(2, 950, 0.016), 0.43, 1.0); place(o, tick(3, 1900, 0.008), 0.47, 0.6); place(o, sl, 0.66, 0.3); place(o, tick(4, 1250, 0.014), 0.76, 1.0); place(o, tick(5, 2300, 0.008), 0.79, 0.6); return norm(o, 0.7)
@reg()
def whiz(): t = T(0.28); f = 3400 - 2300 / (1 + np.exp(-(t - 0.12) * 46)); return norm((np.sin(2 * pi * np.cumsum(f) / SR) * 0.35 + filt(noise(0.28, 4), 1500, 7000)) * np.exp(-((t - 0.12) / 0.045) ** 2), 0.7)
@reg()
def ricochet(): t = T(0.7); f = 900 + 2900 * np.exp(-t / 0.22) * (1 + 0.02 * np.sin(2 * pi * 34 * t)); return norm(room((np.sin(2 * pi * np.cumsum(f) / SR) + 0.35 * np.sin(4.02 * pi * np.cumsum(f) / SR)) * env(t, 0.001, 0.13) + filt(noise(0.7, 6), 2500) * np.exp(-t / 0.006) * 1.6, 0.4, 0.3), 0.75)
# ---------------------------------------------------------------- blasts
def boom(seed, dur, low, k, far=False):
    t = T(dur); n = noise(dur, seed); a = filt(n, None, 900 if not far else 260) * env(t, 0.004 if not far else 0.05, 0.36 * k) * 3.2; b = sweep(t, low, 24, 0.16) * env(t, 0.003, 0.42 * k) * 2.2; c = filt(noise(dur, seed + 1), 600, 7000) * np.exp(-t / 0.055) * (1.3 if not far else 0.0); d = filt(noise(dur, seed + 2), 40, 420) * env(t, 0.06, 0.95 * k) * 1.6
    x = sat(a + b + c + d, 2.4); r = rng(seed + 3)
    if not far:
        for i in range(46): at = 0.12 + r.exponential(0.42); q = T(0.05); place(x, filt(rng(i).standard_normal(len(q)), 900 + r.uniform(0, 3000), None) * np.exp(-q / r.uniform(0.003, 0.012)), at, r.uniform(0.03, 0.15))
    for at, g in [(0.09, 0.3), (0.21, 0.22), (0.37, 0.16), (0.6, 0.1)]: place(x, filt(x, 60, 700), at, g)
    return norm(tail(x, 0.6))
@reg()
def blast(): return boom(31, 3.4, 105, 1.0)
@reg()
def blast_small(): return boom(33, 2.2, 130, 0.62)
@reg()
def blast_far(): return boom(35, 4.0, 70, 1.5, True)
@reg()
def ignite(): t = T(1.1); return norm(tail(filt(noise(1.1, 41), 90, 1900) * env(t, 0.09, 0.32) + filt(noise(1.1, 42), 30, 240) * env(t, 0.05, 0.4) * 1.5, 0.3), 0.8)
@reg()
def fire_l():
    d = 5.0; t = T(d); r = rng(43); x = filt(noise(d, 44), 60, 520) * (0.6 + 0.4 * filt(noise(d, 45), None, 3) * 6) * 0.9 + filt(noise(d, 46), 900, 5000) * 0.09
    for i in range(170): q = T(0.03); place(x, filt(rng(i + 300).standard_normal(len(q)), 1300, None) * np.exp(-q / r.uniform(0.001, 0.006)), r.uniform(0, d - 0.05), r.exponential(0.35))
    return norm(loop(x, 0.5), 0.8)
# ---------------------------------------------------------------- hits
def smack(seed, s=0.34, thump=(150, 50), tk=0.075, lowk=1.7, slap=1.5, cloth=0.8, tock=None, hard=2.4, wet=0.10):
    """A blow into a body: the crack of skin in two or three tiny impacts, the thump underneath, cloth, and a little of the street around it"""
    t = T(s); r = rng(seed); n = len(t); x = np.zeros(n)
    for k in range(3): place(x, filt(noise(0.05, seed + k), 900, 5200) * np.exp(-T(0.05) / r.uniform(0.004, 0.009)), 0.0 + k * r.uniform(0.0025, 0.0055), slap * (1.0, 0.7, 0.45)[k])
    x += filt(noise(s, seed + 5), 420, 1900) * env(t, 0.0008, 0.021) * slap * 1.1 + filt(noise(s, seed + 6), 130, 620) * env(t, 0.002, 0.055) * cloth * 1.6
    x += sweep(t, thump[0], thump[1], 0.024) * env(t, 0.0015, tk) * lowk + sweep(t, thump[0] * 0.52, thump[1] * 0.8, 0.05) * env(t, 0.004, tk * 1.5) * lowk * 0.5
    if tock: x += modal(t, tock, [0.045, 0.030, 0.018, 0.010][:len(tock)], [1.3, 0.9, 0.6, 0.4][:len(tock)], seed)
    x = sat(x, hard); return norm(tail(room(x, 0.22, wet, 4200, seed)[:n], 0.05), 0.9)
def snap(seed, m=8, dur=0.11, lo=900, hi=4600):
    """Something in there gives way: a handful of dry cracks close together"""
    x = np.zeros(int(0.34 * SR)); r = rng(seed); at = np.sort(r.uniform(0, dur, m)) ** 1.15
    for k in range(m): f = r.uniform(lo, hi); t = T(0.03); place(x, modal(t, [f, f * 1.7, f * 2.6], [r.uniform(0.002, 0.007), 0.003, 0.0016], [1, 0.7, 0.4], seed + k) + filt(noise(0.03, seed + 40 + k), 700, 6500) * np.exp(-t / 0.0022) * 1.3, at[k] if at[k] < 0.29 else 0.1, r.uniform(0.35, 1.0))
    return x
def squelch(seed, s=0.32):
    t = T(s); r = rng(seed); x = np.zeros(len(t)); a = 0.5 + 0.5 * filt(noise(s, seed + 1), None, 55) * 9; x += filt(noise(s, seed), 380, 2600) * env(t, 0.012, 0.075) * np.clip(a, 0, 2)
    for k in range(9): d = r.uniform(0.010, 0.028); b = T(d); f0 = r.uniform(260, 700); place(x, np.sin(2 * pi * np.cumsum(f0 + (f0 * r.uniform(0.6, 1.8)) * b / d) / SR) * np.sin(pi * b / d) ** 0.7, r.uniform(0.0, 0.17), r.uniform(0.25, 0.7))
    return x
@reg()
def punch_0(): return smack(51)
@reg()
def punch_1(): return smack(52, thump=(172, 58), slap=1.9, tk=0.062)
@reg()
def punch_2(): return smack(53, thump=(138, 48), slap=1.2, cloth=1.2)
@reg()
def punch_3(): return smack(54, thump=(160, 54), slap=2.2, lowk=1.4, tk=0.055)
@reg()
def kick_0(): return smack(55, 0.42, (118, 40), 0.115, 2.4, 0.75, 1.5)
@reg()
def kick_1(): return smack(56, 0.42, (108, 42), 0.125, 2.3, 0.6, 1.8)
@reg()
def kick_2(): return smack(57, 0.42, (128, 44), 0.10, 2.2, 0.95, 1.3)
@reg()
def crunch_0(): x = smack(251, 0.38, (140, 46), 0.09, 1.9, 1.3); place(x, snap(252), 0.002, 0.9); return norm(sat(x, 1.5), 0.9)
@reg()
def crunch_1(): x = smack(253, 0.38, (130, 44), 0.10, 2.0, 1.0); place(x, snap(254, 11, 0.13, 700, 3600), 0.003, 1.0); return norm(sat(x, 1.5), 0.9)
@reg()
def crunch_2(): x = smack(255, 0.38, (150, 50), 0.08, 1.8, 1.5); place(x, snap(256, 6, 0.06, 1100, 5200), 0.001, 0.9); return norm(sat(x, 1.5), 0.9)
@reg()
def gore_0(): x = squelch(261); place(x, snap(262, 5, 0.05), 0.0, 0.5); return norm(sat(x, 1.6), 0.8)
@reg()
def gore_1(): x = squelch(263); place(x, snap(264, 7, 0.08), 0.004, 0.4); return norm(sat(x, 1.6), 0.8)
def fall_(seed, at, k):
    x = np.zeros(int(0.62 * SR)); r = rng(seed)
    for i, (a, g) in enumerate(zip(at, k)): place(x, smack(seed + i, 0.30, (r.uniform(92, 122), r.uniform(38, 46)), 0.085, 2.2, 0.35, 1.7, wet=0.06), a, g)
    t = T(0.62); return norm(tail(x + filt(noise(0.62, seed + 9), 700, 3600) * np.exp(-((t - 0.10) / 0.10) ** 2) * 0.10, 0.08), 0.85)
@reg()
def drop_0(): return fall_(271, (0.0, 0.085, 0.17), (1.0, 0.8, 0.5))
@reg()
def drop_1(): return fall_(281, (0.0, 0.055, 0.21), (0.8, 1.0, 0.45))
@reg()
def bat_0(): x = smack(291, 0.42, (150, 52), 0.09, 1.7, 1.6, tock=[415, 985, 1640, 2510]); place(x, snap(292, 5, 0.05), 0.002, 0.45); return norm(sat(x, 1.4), 0.9)
@reg()
def bat_1(): x = smack(293, 0.42, (138, 46), 0.10, 1.9, 1.3, tock=[390, 930, 1540, 2390]); place(x, snap(294, 8, 0.09), 0.002, 0.6); return norm(sat(x, 1.4), 0.9)
@reg()
def bat_2(): x = smack(295, 0.42, (160, 54), 0.08, 1.6, 1.9, tock=[440, 1040, 1710, 2620]); return norm(sat(x, 1.4), 0.9)
@reg()
def thud(): t = T(0.4); return norm(sweep(t, 110, 42, 0.04) * env(t, 0.002, 0.09) * 1.8 + filt(noise(0.4, 56), 60, 700) * env(t, 0.002, 0.05), 0.85)
@reg()
def knock(): t = T(0.3); return norm(modal(t, [210, 370, 655, 1130], [0.05, 0.035, 0.02, 0.01], [1, 0.8, 0.5, 0.3], 7) + filt(noise(0.3, 57), 200, 2200) * np.exp(-t / 0.008), 0.8)
@reg()
def clang(): t = T(1.1); return norm(room(modal(t, [523, 1187, 1742, 2611, 3433, 4720], [0.32, 0.24, 0.18, 0.12, 0.08, 0.05], [1, 0.9, 0.7, 0.55, 0.4, 0.3], 8) + filt(noise(1.1, 58), 900, 6000) * np.exp(-t / 0.006) * 1.5, 0.5, 0.2), 0.75)
@reg()
def whoosh(): t = T(0.34); f = np.exp(-((t - 0.15) / 0.07) ** 2); a = filt(noise(0.34, 59), 260, 1500); b = filt(noise(0.34, 60), 900, 4200); return norm((a + b * f * 0.8) * f, 0.6)
@reg()
def splash(): t = T(1.1); r = rng(61); x = filt(noise(1.1, 61), 260, 4200) * env(t, 0.012, 0.16) + filt(noise(1.1, 62), 90, 600) * env(t, 0.006, 0.09) * 1.6;  [place(x, np.sin(2 * pi * (r.uniform(500, 1500) * T(0.05) + 5500 * T(0.05) ** 2)) * np.exp(-T(0.05) / 0.012), r.uniform(0.1, 0.8), r.uniform(0.04, 0.16)) for i in range(34)]; return norm(tail(x, 0.2), 0.8)
@reg()
def glass():
    x = np.zeros(int(1.3 * SR)); r = rng(63); t = T(1.3); x += filt(noise(1.3, 63), 2600) * env(t, 0.0008, 0.035) * 1.6
    for i in range(70): q = T(0.22); f = r.uniform(2300, 9800); place(x, np.sin(2 * pi * f * q) * np.exp(-q / r.uniform(0.008, 0.055)), 0.004 + r.exponential(0.16), r.uniform(0.08, 0.4))
    return norm(tail(room(x, 0.3, 0.15, 9000), 0.1), 0.85)
@reg()
def crack(): t = T(0.25); return norm(filt(noise(0.25, 64), 2200) * np.exp(-t / 0.008) * 1.6 + modal(t, [3100, 4700, 6900, 8800], [0.03, 0.022, 0.014, 0.01], [0.6, 0.5, 0.4, 0.3], 9), 0.75)
def crash_(seed, dur, k):
    t = T(dur); r = rng(seed); x = sweep(t, 125, 38, 0.05) * env(t, 0.002, 0.13 * k) * 2.0 + filt(noise(dur, seed), 120, 1500) * env(t, 0.003, 0.10 * k) * 1.7 + filt(noise(dur, seed + 1), 1500, 6500) * env(t, 0.002, 0.05 * k) * 0.9; f = r.uniform(260, 3600, 26); x += modal(t, f, r.uniform(0.02, 0.16, 26) * k, r.uniform(0.05, 0.32, 26), seed)
    for i in range(int(20 * k)): q = T(0.16); g = r.uniform(300, 3000); place(x, modal(q, [g, g * 1.51, g * 2.38], [0.03, 0.02, 0.012], [1, 0.7, 0.5], i) + filt(rng(i + 90).standard_normal(len(q)), 500) * np.exp(-q / 0.006) * 0.7, r.exponential(0.17 * k), r.uniform(0.05, 0.35))
    return x
@reg()
def crash_0(): return norm(tail(sat(crash_(71, 0.7, 0.55), 1.4), 0.2), 0.8)
@reg()
def crash_1(): return norm(tail(sat(crash_(72, 1.2, 1.0), 1.8), 0.3))
@reg()
def crash_2(): x = sat(crash_(73, 1.9, 1.6), 2.2); g = glass(); place(x, g, 0.03, 0.45); return norm(tail(x, 0.5))
@reg()
def scrape_l(): d = 2.4; x = filt(noise(d, 74), 700, 4200) * (0.7 + 0.5 * np.abs(filt(noise(d, 75), None, 24)) * 8); t = T(d); x += np.sin(2 * pi * np.cumsum(1450 + 160 * filt(noise(d, 76), None, 9) * 8) / SR) * 0.25; return norm(loop(x, 0.3), 0.6)
# ---------------------------------------------------------------- vehicles
def engine(rpm, firing, cycles, res, seed, rough=0.04, clat=0.0, inh=0.3, drive=1.5, hiss=0.12):
    """Exhaust pulses through pipe resonances. firing: [crank angle 0..1 of the 720 degree cycle, strength]"""
    per = 120.0 / rpm; n = int(per * cycles * SR); r = rng(seed); imp = np.zeros(n * 2); cl = np.zeros(n * 2); N = noise(n * 2 / SR, seed)
    for c in range(cycles * 2):
        for j, (a, g) in enumerate(firing):
            rr = rng(seed * 1000 + (c % cycles) * 31 + j); at = (c + a) * per * SR + rr.normal(0, rough * per * SR * 0.05); i = int(at) % (n * 2); w = int(max(SR * 0.0011, SR * 0.16 * per / len(firing))); s = np.hanning(w) * g * (1 + rr.normal(0, rough)); e = min(i + w, n * 2); imp[i:e] += s[:e - i]
            if clat: q = int(SR * 0.006); e = min(i + q, n * 2); cl[i:e] += (rr.standard_normal(q) * np.exp(-np.arange(q) / (SR * 0.0012)))[:e - i] * g
    x = imp - filt(imp, None, 25) ; o = x * inh
    for f, bw, g in res:
        w = np.exp(-pi * bw / SR); th = 2 * pi * f / SR; from scipy.signal import lfilter; o = o + lfilter([1 - w], [1, -2 * w * np.cos(th), w * w], x) * g * 6
    o = norm(o, 1.0); o += (filt(N, 700, 6500) * (0.30 + imp / max(imp.max(), 1e-6)) + filt(N, 2600, 9000) * 0.35) * hiss * 1.5
    if clat: o += filt(cl, 900, 5200) * clat
    return norm(sat(norm(o, 1.0), drive)[n:2 * n], 0.8)
I4 = [(0, 1), (0.25, 0.93), (0.5, 1.04), (0.75, 0.9)]; V8 = [(0, 1), (0.125, 0.62), (0.25, 0.95), (0.375, 1.0), (0.5, 0.58), (0.625, 1.02), (0.75, 0.66), (0.875, 0.9)]; V6 = [(i / 6, g) for i, g in enumerate([1, 0.92, 1.03, 0.9, 0.98, 0.95])]; TW = [(0, 1), (0.36, 0.94)]
CAR = [(95, 60, 1.0), (185, 90, 0.8), (420, 170, 0.35), (980, 400, 0.12)]; SPT = [(120, 70, 0.9), (260, 110, 0.9), (610, 220, 0.6), (1450, 500, 0.3)]; MUS = [(62, 40, 1.2), (130, 60, 1.0), (300, 130, 0.45), (820, 380, 0.14)]; DSL = [(58, 45, 1.2), (115, 60, 0.7), (310, 160, 0.35), (1200, 600, 0.12)]; BIK = [(110, 60, 0.8), (240, 100, 0.9), (720, 260, 0.5), (1900, 700, 0.25)]
def eng(n, rs, fi, res, **k):
    for i, rpm in enumerate(rs): REG[f'e_{n}_{i}'] = (lambda rpm=rpm, i=i: engine(rpm, fi, max(int(1.15 / (120.0 / rpm)), 6), res, 80 + i + hash_(n), **k))
def hash_(s): return sum(ord(c) * (i + 3) for i, c in enumerate(s)) % 900
eng('car', [850, 2300, 4600], I4, CAR, hiss=0.10); eng('sport', [950, 3200, 6400], V6, SPT, drive=1.9, hiss=0.14); eng('muscle', [750, 2200, 4600], V8, MUS, drive=2.2, rough=0.07); eng('truck', [620, 1400, 2300], V6, DSL, clat=0.55, rough=0.05, drive=1.8); eng('bike', [1100, 3600, 8000], TW, BIK, drive=2.0, rough=0.06)
@reg()
def skid_l():
    d = 2.2; t = T(d); j = filt(noise(d, 91), None, 14) * 9; x = np.zeros_like(t)
    for f, a in [(720, 1), (1090, 0.8), (1460, 0.55), (2210, 0.3)]: x += a * np.sign(np.sin(2 * pi * np.cumsum(f * (1 + 0.045 * j)) / SR)) * 0.4
    x = filt(x, 500, 3200) + filt(noise(d, 92), 600, 3800) * 0.55; return norm(loop(x * (0.8 + 0.25 * filt(noise(d, 93), None, 18) * 6), 0.3), 0.7)
@reg()
def road_l(): d = 3.0; return norm(loop(filt(noise(d, 94), 50, 420) * 1.2 + filt(noise(d, 95), 420, 1700) * 0.22, 0.5), 0.7)
@reg()
def dirt_l(): d = 2.4; r = rng(96); x = filt(noise(d, 96), 120, 900); [place(x, filt(rng(i).standard_normal(160), 1200) * np.exp(-np.arange(160) / 30), r.uniform(0, d - 0.01), r.uniform(0.1, 0.8)) for i in range(260)]; return norm(loop(x, 0.4), 0.7)
@reg()
def wind_l(): d = 4.0; m = 0.6 + 0.4 * filt(noise(d, 97), None, 1.2) * 14; return norm(loop(filt(noise(d, 98), 260, 1300) * m + filt(noise(d, 99), 1300, 4200) * 0.16, 0.8), 0.6)
def hornl(fs, seed, br=1.0): d = 0.9; t = np.arange(int(SR * d)) / SR; x = sum(sum(np.sin(2 * pi * round(f * d) / d * h * t + h) / h ** (1.0 / br) for h in range(1, 9)) for f in fs); return norm(sat(x * 0.5, 1.6), 0.7)
@reg()
def horn_0_l(): return hornl([410, 515], 1)
@reg()
def horn_1_l(): return hornl([350, 440], 2, 1.2)
@reg()
def horn_2_l(): return hornl([196, 247, 294], 3, 1.5)
@reg()
def siren_l(): d = 4.8; t = np.arange(int(SR * d)) / SR; f = 960 + 480 * (-np.cos(2 * pi * t / d)) ; ph = 2 * pi * np.cumsum(f) / SR; ph *= round(ph[-1] / (2 * pi)) * 2 * pi / ph[-1]; x = sum(np.sin(h * ph) / h for h in (1, 2, 3, 4, 5)); return norm(filt(sat(x, 1.4), 400, 5200), 0.6)
@reg()
def yelp_l(): d = 1.2; t = np.arange(int(SR * d)) / SR; f = 700 + 900 * np.abs(((t * 1 / 0.3) % 1.0)) ; ph = 2 * pi * np.cumsum(f) / SR; return norm(filt(sat(sum(np.sin(h * ph) / h for h in (1, 2, 3)), 1.4), 400, 5200), 0.55)
@reg()
def door_open(): o = np.zeros(int(0.45 * SR)); t = T(0.12); place(o, modal(t, [640, 1130, 1980], [0.016, 0.012, 0.007], [1, 0.8, 0.5], 1) + filt(noise(0.12, 101), 500, 4000) * np.exp(-t / 0.008), 0.0, 1.0); place(o, filt(noise(0.3, 102), 200, 1200) * np.hanning(int(0.3 * SR)), 0.09, 0.16); return norm(o, 0.7)
@reg()
def door_close(): t = T(0.5); return norm(sweep(t, 130, 58, 0.03) * env(t, 0.002, 0.07) * 1.8 + filt(noise(0.5, 103), 180, 1500) * env(t, 0.001, 0.03) * 1.3 + modal(t, [340, 760, 1420], [0.05, 0.03, 0.014], [0.6, 0.5, 0.4], 2), 0.85)
@reg()
def ignition():
    d = 1.15; t = T(d); w = 0.5 + 0.5 * np.sign(np.sin(2 * pi * 9.5 * t)) * 0.7; st = filt(noise(d, 104), 300, 2600) * 0.6 + np.sin(2 * pi * 172 * t) * 0.7 + np.sin(2 * pi * 516 * t) * 0.3; x = st * w * np.where(t < 0.62, 1, 0); e = REG['e_car_0'](); place(x, np.tile(e, 3) * np.minimum(T(len(e) * 3 / SR) / 0.05, 1), 0.60, 1.3); return norm(tail(x, 0.3), 0.75)
@reg()
def winch(): d = 1.4; t = T(d); f = 210 + 40 * np.minimum(t / 0.3, 1); x = filt(np.sign(np.sin(2 * pi * np.cumsum(f) / SR)), 200, 2600) * 0.6 + filt(noise(d, 105), 900, 4000) * 0.25 * (0.6 + 0.4 * np.sign(np.sin(2 * pi * 23 * t))); return norm(tail(x * np.minimum(t / 0.05, 1), 0.15), 0.6)
@reg()
def beep_l(): t = np.arange(int(SR * 1.0)) / SR; return norm(np.sin(2 * pi * 1250 * t) * (t < 0.5) + 0.3 * np.sin(2 * pi * 2500 * t) * (t < 0.5), 0.4)
@reg()
def pop(): t = T(0.5); return norm(filt(noise(0.5, 106), 200, 5000) * env(t, 0.0005, 0.02) * 2 + filt(noise(0.5, 107), 2000, 8000) * env(t, 0.01, 0.13) * 0.5, 0.85)
@reg()
def spray_l(): return norm(loop(filt(noise(1.2, 108), 2600, 9000), 0.2), 0.4)
# ---------------------------------------------------------------- feet
def foot(seed, lo, hi, k, d=0.13, grit=0.0):
    t = T(d); x = filt(noise(d, seed), lo, hi) * env(t, 0.0015, 0.014 * k) + sweep(t, 130, 62, 0.012) * env(t, 0.001, 0.022) * 0.8; place(x, filt(noise(d, seed + 1), lo * 1.3, hi) * env(t, 0.003, 0.016 * k), 0.045, 0.45)
    if grit: r = rng(seed); [place(x, filt(rng(i + seed).standard_normal(90), 1500) * np.exp(-np.arange(90) / 18), r.uniform(0, d - 0.01), r.uniform(0.1, 0.5) * grit) for i in range(26)]
    return norm(tail(x, 0.02), 0.6)
for i in range(4): REG[f'step_{i}'] = (lambda i=i: foot(120 + i * 3, 280 + 40 * i, 3200, 1.0, 0.13, 0.25)); REG[f'grass_{i}'] = (lambda i=i: foot(140 + i * 3, 700, 5200, 2.2, 0.2, 0.9)); REG[f'wood_{i}'] = (lambda i=i: norm(foot(160 + i * 3, 140, 1500, 1.4, 0.2) + modal(T(0.2), [150 + 12 * i, 310, 560], [0.04, 0.03, 0.02], [0.8, 0.5, 0.3], i) * 0.6, 0.65))
# ---------------------------------------------------------------- places
def birds(d, n, seed, lo=2600, hi=5200):
    x = np.zeros(int(d * SR)); r = rng(seed)
    for i in range(n):
        at = r.uniform(0, d - 1.2); f = r.uniform(lo, hi); g = r.uniform(0.15, 0.8); s = r.uniform(0.05, 0.13)
        for k in range(r.integers(2, 7)): q = T(s); u = q / s; w = f * (1 + 0.22 * np.sin(2 * pi * u * r.uniform(0.5, 1.6)) * r.choice([-1, 1])); place(x, np.sin(2 * pi * np.cumsum(w) / SR) * np.hanning(len(q)), at + k * s * r.uniform(1.2, 1.9), g)
    return x
@reg()
def a_city_l():
    d = 14.0; t = T(d); x = filt(noise(d, 201), 35, 260) * (1 + 0.5 * filt(noise(d, 202), None, 0.5) * 20) + filt(noise(d, 203), 260, 1200) * 0.14; r = rng(204)
    for i in range(9): q = T(3.2); m = np.exp(-((q - 1.6) / r.uniform(0.35, 0.8)) ** 2); place(x, filt(rng(210 + i).standard_normal(len(q)), 150, 900) * m, r.uniform(0, d - 3.3), r.uniform(0.25, 0.8))
    for i in range(3): q = T(0.4); place(x, room(sum(np.sin(2 * pi * f * q) for f in (400, 505)) * np.hanning(len(q)), 0.8, 0.8, 1500), r.uniform(0, d - 2), 0.035)
    return norm(loop(x, 2.0), 0.6)
@reg()
def a_park_l(): d = 14.0; return norm(loop(filt(noise(d, 221), 300, 1500) * 0.10 * (1 + 0.6 * filt(noise(d, 222), None, 0.4) * 20) + room(birds(d, 26, 223), 0.7, 0.35, 7000)[:int(d * SR)] * 0.55, 2.0), 0.5)
@reg()
def a_night_l():
    d = 9.0; t = T(d); x = np.zeros_like(t)
    for f, rt, ph, g in [(4300, 2.6, 0.0, 0.5), (4720, 2.1, 0.4, 0.35), (3900, 3.1, 0.7, 0.25)]: x += np.sin(2 * pi * f * t) * (np.sin(2 * pi * 32 * t) > 0) * np.clip(np.sin(2 * pi * (round(rt * (d - 1)) / (d - 1) * t + ph)) * 3 - 1, 0, 1) * g
    return norm(loop(filt(x, 3000, 7000) + filt(noise(d, 231), 60, 380) * 0.4, 1.0), 0.4)
@reg()
def a_sea_l():
    d = 16.0; t = T(d); x = np.zeros_like(t); r = rng(241)
    for i in range(5): at = i * 3.0 + r.uniform(0, 0.7); q = T(4.2); m = np.exp(-((q - 1.5) / 0.75) ** 2) + 0.55 * np.exp(-np.maximum(q - 1.5, 0) / 0.9) * (q > 1.5); place(x, (filt(rng(242 + i).standard_normal(len(q)), 120, 900) + filt(rng(252 + i).standard_normal(len(q)), 900, 5200) * 0.35 * np.roll(m, int(0.25 * SR))) * m, at, r.uniform(0.7, 1.0))
    return norm(loop(x + filt(noise(d, 262), 60, 420) * 0.35, 2.0), 0.65)
@reg()
def a_rain_l():
    d = 7.0; x = filt(noise(d, 271), 900, 8000) * 0.5 + filt(noise(d, 272), 200, 900) * 0.25; r = rng(273)
    for i in range(1500): q = T(0.012); place(x, np.sin(2 * pi * r.uniform(1800, 7000) * q) * np.exp(-q / 0.0022), r.uniform(0, d - 0.02), r.exponential(0.35))
    return norm(loop(x, 1.0), 0.55)
@reg()
def a_port_l():
    d = 12.0; t = T(d); x = filt(noise(d, 281), 30, 200) + np.sin(2 * pi * 50 * t) * 0.12 + np.sin(2 * pi * 100 * t) * 0.07; r = rng(282); c = clang()
    for i in range(6): place(x, filt(c, 200, 1500), r.uniform(0, d - 1.6), r.uniform(0.05, 0.2))
    q = T(2.6); place(x, room(filt(sat(sum(np.sin(2 * pi * 98 * h * q) / h for h in range(1, 7)), 1.2), 60, 500) * np.minimum(np.minimum(q / 0.3, (2.6 - q) / 0.5), 1), 1.4, 0.9, 700), 5.0, 0.22); return norm(loop(x, 1.6), 0.6)
@reg()
def gull():
    x = np.zeros(int(2.6 * SR)); r = rng(291)
    for i, at in enumerate([0.05, 0.42, 0.74, 1.02, 1.3, 1.62]): s = 0.24 if i else 0.34; q = T(s); u = q / s; f = 900 + 900 * np.sin(pi * np.minimum(u * 1.15, 1)) ** 0.7 - 260 * u; ph = 2 * pi * np.cumsum(f) / SR; place(x, (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph)) * np.sin(pi * u) ** 0.6, at, 1 - i * 0.12)
    return norm(room(x, 0.9, 0.35, 5000), 0.5)
@reg()
def thunder(): d = 5.0; t = T(d); x = filt(noise(d, 301), 25, 240) * (env(t, 0.03, 0.5) + 0.7 * np.exp(-((t - 1.1) / 0.5) ** 2) + 0.5 * np.exp(-((t - 2.2) / 0.8) ** 2)) * 2 + filt(noise(d, 302), 300, 2400) * env(t, 0.006, 0.12) * 0.5; return norm(tail(sat(x, 1.3), 1.2), 0.85)
@reg()
def crowd_l():
    d = 10.0; r = rng(311); x = np.zeros(int(d * SR))
    for v in range(16):                                    # many small voices, never words
        f0 = r.uniform(95, 230); t0 = r.uniform(0, 1.0)
        while t0 < d - 0.5: s = r.uniform(0.09, 0.26); q = T(s); ph = 2 * pi * np.cumsum(f0 * (1 + 0.08 * np.sin(2 * pi * q * r.uniform(1, 4)))) / SR; y = sum(np.sin(h * ph) / h for h in range(1, 14)); y = filt(y, r.uniform(350, 700), r.uniform(900, 2300), 1); place(x, y * np.hanning(len(q)), t0, r.uniform(0.2, 1)); t0 += s + (r.exponential(0.06) if r.random() < 0.8 else r.uniform(0.4, 1.4))
    return norm(loop(room(x, 0.6, 0.5, 2500)[:len(x)], 1.2), 0.5)
# ---------------------------------------------------------------- interface
def bell(f, d, at=0.0, tot=0.5, br=0.35): x = np.zeros(int(tot * SR)); t = T(d * 4); place(x, (np.sin(2 * pi * f * t) + br * np.sin(4 * pi * f * t) + br * 0.4 * np.sin(6.02 * pi * f * t)) * env(t, 0.002, d), at); return x
@reg()
def ui_click(): t = T(0.06); return norm(modal(t, [1700, 2900], [0.008, 0.005], [1, 0.5]) + filt(noise(0.06, 1), 2000) * np.exp(-t / 0.002) * 0.3, 0.45)
@reg()
def ui_move(): return norm(bell(980, 0.012, 0, 0.07), 0.3)
@reg()
def ui_open(): t = T(0.2); return norm(filt(noise(0.2, 2), 600, 3000) * np.exp(-((t - 0.07) / 0.035) ** 2) * 0.6 + bell(520, 0.03, 0.04, 0.2) + bell(780, 0.03, 0.08, 0.2), 0.42)
@reg()
def ui_close(): t = T(0.2); return norm(filt(noise(0.2, 3), 500, 2400) * np.exp(-((t - 0.06) / 0.035) ** 2) * 0.6 + bell(780, 0.025, 0.02, 0.2) + bell(520, 0.03, 0.06, 0.2), 0.4)
@reg()
def ui_cash(): x = np.zeros(int(0.7 * SR)); [place(x, modal(T(0.4), [f, f * 1.48, f * 2.31], [0.08, 0.05, 0.03], [1, 0.6, 0.35], i), at, g) for i, (f, at, g) in enumerate([(2350, 0.0, 0.7), (3140, 0.07, 1.0), (2790, 0.13, 0.5)])]; return norm(x, 0.5)
@reg()
def ui_no(): return norm(filt(sum(np.sin(2 * pi * 196 * h * T(0.24)) / h for h in (1, 3, 5)) * (T(0.24) % 0.12 < 0.085), None, 1800), 0.4)
@reg()
def ui_win():
    x = np.zeros(int(2.8 * SR))
    for i, (n, at) in enumerate([(62, 0), (66, 0.12), (69, 0.24), (74, 0.40), (78, 0.40), (81, 0.56)]): f = 440 * 2 ** ((n - 69) / 12); place(x, bell(f, 0.32, 0, 1.6, 0.5) + bell(f * 1.003, 0.32, 0, 1.6, 0.4), at, 0.6)
    q = T(1.6); place(x, sum(filt(sat(np.sin(2 * pi * 440 * 2 ** ((n - 69) / 12) * q) * 2, 1.5), None, 1500) for n in (38, 50, 57)) * env(q, 0.02, 0.5) * 0.35, 0.40); return norm(tail(room(x, 1.0, 0.3, 6000), 0.4), 0.65)
@reg()
def ui_pickup(): return norm(bell(880, 0.05, 0, 0.4) + bell(1318, 0.09, 0.07, 0.4), 0.45)
@reg()
def ui_heat(): t = T(0.7); return norm(filt(noise(0.7, 5), 80, 400) * env(t, 0.003, 0.1) * 1.4 + bell(466, 0.09, 0.02, 0.7, 0.7) + bell(622, 0.16, 0.16, 0.7, 0.7), 0.55)
@reg()
def ui_spotted(): return norm(bell(740, 0.06, 0, 0.5, 0.8) + bell(740 * 1.41, 0.13, 0.07, 0.5, 0.8), 0.5)
@reg()
def ui_mark(): return norm(bell(660, 0.06, 0, 0.5) + bell(990, 0.12, 0.08, 0.5), 0.45)
@reg()
def ui_tick(): return norm(bell(587, 0.09, 0, 0.35, 0.5), 0.55)
@reg()
def ui_go(): return norm(bell(1174, 0.24, 0, 0.9, 0.5) + bell(1177, 0.24, 0, 0.9, 0.4), 0.6)
@reg()
def ui_ring(): t = T(1.5); g = (np.sin(2 * pi * 11 * t) > -0.2) * ((t % 0.75) < 0.42); return norm((np.sin(2 * pi * 1046 * t) + 0.7 * np.sin(2 * pi * 1318 * t)) * filt(g.astype(float), None, 120), 0.38)
@reg()
def ui_shutter(): o = np.zeros(int(0.25 * SR)); q = T(0.05); c = filt(noise(0.05, 7), 1200, 8000) * np.exp(-q / 0.005); place(o, c, 0.0, 1.0); place(o, c, 0.07, 0.8); return norm(o, 0.55)
@reg()
def ui_eat(): o = np.zeros(int(0.8 * SR)); r = rng(8); [place(o, filt(rng(i + 20).standard_normal(int(0.07 * SR)), 500, 4200) * env(T(0.07), 0.004, 0.014), at + r.uniform(0, 0.02), g) for i, (at, g) in enumerate([(0.02, 1), (0.07, 0.5), (0.26, 0.8), (0.31, 0.5), (0.5, 0.7), (0.56, 0.3)])]; return norm(o, 0.5)
@reg()
def can(): o = np.zeros(int(0.9 * SR)); place(o, knock(), 0.0, 0.8); place(o, clang(), 0.18, 0.35); place(o, filt(noise(0.3, 9), 2500, 9000) * env(T(0.3), 0.004, 0.07), 0.55, 0.6); return norm(tail(o, 0.1), 0.6)
@reg()
def eat(): return ui_eat()
@reg()
def groan():                                             # fifteen hundred tons of steel giving way under water
    t = T(9.0); r = rng(91); o = np.zeros(len(t))
    for f, a, p in ((46, 1.0, 0.0), (71, 0.8, 1.3), (113, 0.55, 2.1), (168, 0.35, 0.4), (263, 0.18, 3.0)): w = 1 + 0.05 * np.sin(2 * pi * 0.23 * t + p) + 0.035 * filt(r.standard_normal(len(t)), None, 1.6) * 6; o += a * np.sin(2 * pi * np.cumsum(f * w) / SR) * (0.35 + 0.65 * np.clip(np.sin(2 * pi * 0.31 * t + p * 2), 0, 1) ** 2)
    rub = filt(r.standard_normal(len(t)), 180, 900) * np.clip(filt(r.standard_normal(len(t)), None, 5) * 9, 0, 1) ** 1.5; gur = filt(r.standard_normal(len(t)), 90, 700) * (0.4 + 0.6 * np.clip(filt(r.standard_normal(len(t)), 3, 14) * 14, 0, 1)); e = np.minimum(t / 0.6, 1) * np.clip((9.0 - t) / 2.4, 0, 1)
    return norm(room(sat(o * 0.7 + rub * 1.2, 1.6), 1.6, 0.4)[:len(t)] * e + gur * 0.55 * e, 0.8)
@reg()
def flutter():                                           # a handful of birds going up at once
    o = np.zeros(int(1.5 * SR)); r = rng(77)
    for b in range(6):
        at = r.uniform(0, 0.22); per = r.uniform(0.060, 0.078)
        for i in range(15): n = T(0.055); place(o, filt(r.standard_normal(len(n)), 260, 2600) * env(n, 0.006, 0.012), at + i * per * (1 + 0.012 * i) + r.uniform(0, 0.006), np.exp(-i / 6.5) * r.uniform(0.6, 1.0))
    return norm(tail(o, 0.2), 0.5)
@reg()
def static(): t = T(0.35); return norm(filt(noise(0.35, 10), 400, 6000) * np.hanning(len(t)) + np.sin(2 * pi * np.cumsum(500 + 2500 * t) / SR) * np.hanning(len(t)) * 0.25, 0.4)
# ---------------------------------------------------------------- shops from the inside
@reg()
def shopbell():                                        # a small brass bell on a spring above the door, struck twice
    o = np.zeros(int(1.5 * SR)); t = T(1.3); q = modal(t, [2093, 2111, 3420, 5580, 7230], [0.34, 0.30, 0.17, 0.08, 0.05], [1, 0.7, 0.5, 0.26, 0.14], 4); [place(o, q[:int((1.3 - a) * SR)], a, g) for a, g in ((0.0, 0.8), (0.13, 1.0), (0.29, 0.45), (0.47, 0.18))]; return norm(tail(o, 0.2), 0.42)
@reg()
def shopdoor():                                        # latch, then the breath of the closer
    o = np.zeros(int(0.9 * SR)); t = T(0.12); place(o, modal(t, [410, 980, 2300], [0.03, 0.016, 0.008], [1, 0.7, 0.4], 3) + filt(noise(0.12, 31), 900, 6000) * np.exp(-t / 0.006) * 0.5, 0.0, 0.8); q = T(0.75); place(o, filt(noise(0.75, 32), 160, 900) * np.exp(-((q - 0.26) / 0.17) ** 2), 0.07, 0.5); place(o, sweep(q, 88, 60, 0.3) * np.exp(-((q - 0.22) / 0.14) ** 2), 0.07, 0.22); return norm(tail(o, 0.1), 0.5)
@reg()
def shopalarm():                                       # one ring of an old electromechanical burglar bell
    t = T(1.7); g = (np.sin(2 * pi * 21 * t) > 0.2).astype(float); g = filt(g, None, 400); x = modal(t, [1480, 1523, 2790, 4120], [9, 9, 9, 9], [1, 0.8, 0.6, 0.35], 6) * (0.35 + g) + filt(noise(1.7, 33), 2500, 7000) * g * 0.12; k = np.minimum(t / 0.01, 1) * np.minimum((1.7 - t) / 0.22, 1); return norm(x * np.clip(k, 0, 1), 0.7)
@reg()
def washer_l():                                        # a row of drums: motor hum, water, something with buttons going round
    n = 6.4; t = T(n); x = 0.5 * np.sin(2 * pi * 50 * t) + 0.22 * np.sin(2 * pi * 100 * t + 1) + filt(noise(n, 34), 60, 420) * (0.35 + 0.25 * np.sin(2 * pi * t / 1.5)) ; s = filt(noise(n, 35), 500, 2600) * np.clip(np.sin(2 * pi * t / 1.5 + 0.6), 0, 1) ** 2 * 0.30; o = x + s; r = rng(36)
    for a in np.arange(0.2, n - 0.3, 0.75): place(o, filt(r.standard_normal(int(0.16 * SR)), 70, 330) * env(T(0.16), 0.004, 0.035), a + r.uniform(0, 0.05), r.uniform(0.8, 1.5)); place(o, modal(T(0.05), [2400, 3900], [0.006, 0.004], [1, 0.5], int(a * 9)), a + 0.09 + r.uniform(0, 0.08), 0.10)
    return norm(loop(o, 0.4), 0.5)
@reg()
def arcade_l():                                        # four cabinets playing to nobody
    n = 8.4; o = np.zeros(int(n * SR)); r = rng(37); sq = lambda f, d: np.sign(np.sin(2 * pi * f * T(d))) * np.exp(-T(d) / (d * 0.6))
    for i, a in enumerate(np.arange(0, n - 0.3, 0.14)): place(o, sq([262, 330, 392, 523, 440, 349][(i * 5 + i // 8) % 6] * (2 if i % 16 < 8 else 1), 0.10), a, 0.22)
    for k in range(9): a = r.uniform(0, n - 0.8); f0 = r.uniform(500, 1500); place(o, np.sign(sweep(T(0.35), f0, f0 * r.choice([0.3, 2.2]), 0.12)) * np.exp(-T(0.35) / 0.12), a, 0.35)
    for k in range(5): a = r.uniform(0, n - 0.8); place(o, filt(r.standard_normal(int(0.4 * SR)), 200, 3000) * env(T(0.4), 0.002, 0.09), a, 0.8)
    return norm(loop(filt(o, 120, 5200) + filt(noise(n, 38), 60, 260) * 0.10, 0.4), 0.42)
@reg()
def fridge_l():                                        # the cooler at the back
    n = 4.4; t = T(n); return norm(loop(np.sin(2 * pi * 50 * t) + 0.6 * np.sin(2 * pi * 100 * t + 0.4) + 0.18 * np.sin(2 * pi * 200 * t) + filt(noise(n, 39), 90, 700) * 0.55, 0.4), 0.35)
@reg()
def shatter():                                         # a whole shop window coming down
    o = np.zeros(int(1.9 * SR)); r = rng(40); t = T(0.5); place(o, filt(r.standard_normal(len(t)), 900, 12000) * env(t, 0.001, 0.05), 0.0, 1.6); place(o, sweep(t, 190, 70, 0.04) * env(t, 0.002, 0.06), 0.0, 0.9)
    for i in range(70): a = 0.04 + r.exponential(0.30); f = r.uniform(2300, 8800); d = r.uniform(0.02, 0.10); place(o, modal(T(0.3), [f, f * 1.53, f * 2.21], [d, d * 0.6, d * 0.35], [1, 0.6, 0.35], i), min(a, 1.5), r.uniform(0.08, 0.42) * np.exp(-a * 1.3))
    return norm(tail(room(o, 0.5, 0.12)[:len(o)], 0.2), 0.85)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); L = sys.argv[1:] or list(REG); s = 0; b = 0
    for n in L:
        x = REG[n](); assert np.isfinite(x).all(), n; s += len(x) / SR; sf.write(OUT + n + '.wav', x.astype(np.float32), SR, subtype='PCM_16'); b += len(x) * 2
        if len(sys.argv) > 1: print(n, round(len(x) / SR, 2), 'peak', round(float(np.abs(x).max()), 2), 'rms', round(float(np.sqrt((x ** 2).mean())), 3), 'dc', round(float(x.mean()), 4), 'seam', round(float(abs(x[0] - x[-1])), 3))
    print(len(L), 'sounds', round(s, 1), 's', round(b / 1e6, 1), 'MB raw')
