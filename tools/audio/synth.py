"""A small studio in numpy: drums, basses, keys, plucked strings, brass, organ, reverb, echo, mixing."""
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
SR = 44100; pi = np.pi
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
def rng(s): return np.random.default_rng(s)
def tt(d): return np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    ny = SR / 2; ax = 0
    if lo and hi: return sosfilt(butter(o, [lo / ny, min(hi / ny, 0.98)], 'band', output='sos'), x, axis=ax)
    return sosfilt(butter(o, lo / ny, 'high', output='sos'), x, axis=ax) if lo else sosfilt(butter(o, min(hi / ny, 0.98), 'low', output='sos'), x, axis=ax)
def adsr(d, a, dc, s, r):                              # d = held time; the note rings on for r
    t = tt(d + r); e = np.minimum(t / max(a, 1e-4), 1); e = np.where(t > a, s + (1 - s) * np.exp(-(t - a) / max(dc, 1e-4)), e); rel = np.clip((t - d) / max(r, 1e-4), 0, 1); return e * (1 - rel) ** 2
def sat(x, k): return np.tanh(x * k) / np.tanh(k)
_N = rng(99).standard_normal(SR * 12)
def nz(n, seed=0): i = (seed * 7919) % (len(_N) - n - 1); return _N[i:i + n].copy()
# ------------------------------------------------------------ drums
def kick(f=52, d=0.34, click=0.5, drive=1.6, top=150): t = tt(d); fr = f + top * np.exp(-t / 0.022); x = np.sin(2 * pi * np.cumsum(fr) / SR) * np.exp(-t / (d * 0.36)); x += filt(nz(len(t), 1), 1200, 6000) * np.exp(-t / 0.003) * click; return sat(x * np.minimum(1, (d - t) / 0.03), drive)
def snare(f=185, d=0.24, wire=1.0, snap=1.0, hi=8500): t = tt(d); return sat((np.sin(2 * pi * f * t) + 0.6 * np.sin(2 * pi * f * 1.62 * t)) * np.exp(-t / 0.045) * 0.7 + filt(nz(len(t), 2), 900, hi) * np.exp(-t / (0.055 * wire)) * 0.62 + filt(nz(len(t), 3), 2500) * np.exp(-t / 0.004) * 0.6 * snap, 1.4)
def clap(d=0.3): t = tt(d); e = sum(np.where(t >= a, np.exp(-(t - a) / 0.007), 0) for a in (0, 0.011, 0.023)) + np.where(t >= 0.03, np.exp(-(t - 0.03) / 0.07), 0) * 0.8; return filt(nz(len(t), 4), 900, 5200) * e * 0.75
def rim(): t = tt(0.09); return (np.sin(2 * pi * 1720 * t) * np.exp(-t / 0.007) + np.sin(2 * pi * 820 * t) * np.exp(-t / 0.012) + filt(nz(len(t), 5), 2000) * np.exp(-t / 0.002) * 0.5) * 0.7
def hat(d=0.05, tone=0.4, seed=0):
    t = tt(d * 5); x = sum(np.sign(np.sin(2 * pi * f * t + f)) for f in (3170, 4153, 5437, 6211, 7990, 9013)) / 6; return filt(x * tone + nz(len(t), 6 + seed) * 0.55, 7200) * np.exp(-t / d) * 0.75
def ride(d=0.9): t = tt(d); return (filt(sum(np.sin(2 * pi * f * t + f) for f in (3057, 4211, 5123, 6547, 7793, 9371)) / 6, 2500) * np.exp(-t / 0.28) * 0.6 + filt(nz(len(t), 11), 5500) * np.exp(-t / 0.16) * 0.13 + np.sin(2 * pi * 2900 * t) * np.exp(-t / 0.012) * 0.3)
def crash(d=2.4): t = tt(d); return filt(nz(len(t), 12) + sum(np.sin(2 * pi * f * t + f) for f in (2917, 4307, 5881, 7411)) * 0.25, 2600) * np.exp(-t / 0.55) * 0.42
def shaker(d=0.06, seed=0): t = tt(d * 2); return filt(nz(len(t), 13 + seed), 4800, 12000) * np.sin(pi * np.minimum(t / (d * 2), 1)) ** 2 * 0.5
def drum(f, d=0.3, bend=0.35, slap=0.2): t = tt(d * 1.6); fr = f * (1 + bend * np.exp(-t / 0.018)); return np.sin(2 * pi * np.cumsum(fr) / SR) * np.exp(-t / (d * 0.4)) + filt(nz(len(t), 14), 700, 4200) * np.exp(-t / 0.006) * slap
def brush(d=0.22, seed=0): t = tt(d); return filt(nz(len(t), 15 + seed), 1500, 8200) * (np.minimum(t / 0.012, 1) * np.exp(-t / (d * 0.3))) * 0.4
def bell2(f, d=0.12): t = tt(d * 3); return (np.sin(2 * pi * f * t) + 0.6 * np.sin(2 * pi * f * 1.51 * t) + 0.3 * np.sin(2 * pi * f * 2.76 * t)) * np.exp(-t / d) * 0.5
# ------------------------------------------------------------ notes
def saws(n, d, cut=2200, q=0.0, a=0.005, dec=0.4, s=0.7, r=0.08, det=0.0, envk=0.0, envd=0.2, voices=1, odd=False, seed=0):
    """Additive saw/square through a moving low-pass: cut falls from cut*(1+envk) to cut"""
    f = hz(n); e = adsr(d, a, dec, s, r); t = tt(d + r); fc = cut * (1 + envk * np.exp(-t / envd)); o = np.zeros((len(t), 2)); g = rng(seed + n)
    for v in range(voices):
        dt = det * ((v / max(voices - 1, 1)) * 2 - 1) if voices > 1 else 0.0; ff = f * 2 ** (dt / 1200); H = int(min(cut * (1 + envk) * 2.4, 15000) / ff) + 1; H = min(H, 70); x = np.zeros(len(t)); ph = g.uniform(0, 2 * pi)
        for h in range(1, H + 1, 2 if odd else 1): w = h * ff / fc; x += np.sin(2 * pi * ff * h * t + ph * h) / h / (1 + w ** 4) * (1 + q * np.exp(-((w - 1) / 0.25) ** 2))
        p = 0.5 + (0.42 * dt / max(det, 1e-6) if voices > 1 else 0.0); o[:, 0] += x * np.cos(p * pi / 2); o[:, 1] += x * np.sin(p * pi / 2)
    return o * e[:, None] / voices ** 0.6
def sub(n, d, a=0.006, r=0.05, grit=0.25, dec=1.2, s=0.75): t = tt(d + r); f = hz(n); return sat((np.sin(2 * pi * f * t) + grit * np.sin(4 * pi * f * t) + grit * 0.5 * np.sin(6 * pi * f * t)) * adsr(d, a, dec, s, r), 1.4)
def rhodes(n, d, v=0.8, r=0.35): t = tt(d + r); f = hz(n); k = np.exp(-t / (1.5 * (60 / max(n, 30)) ** 1.5)); m = np.sin(2 * pi * f * t) * (0.9 * v * np.exp(-t / 0.35) + 0.25); x = np.sin(2 * pi * f * t + m) * k + np.sin(2 * pi * f * 14.0 * t) * np.exp(-t / 0.045) * 0.07 * v + 0.3 * np.sin(4 * pi * f * t) * k ** 2; return x * adsr(d, 0.003, 9, 1, r) * (0.4 + 0.6 * v)
def piano(n, d, v=0.8, r=0.25):
    f = hz(n); t = tt(d + r); x = np.zeros(len(t)); B = 0.0003 * 2 ** ((n - 60) / 14); L = 2.6 * 2 ** ((60 - n) / 22)
    for h in range(1, int(min(26, 11000 / f)) + 1):
        fh = f * h * np.sqrt(1 + B * h * h); a = (1 / h ** (1.15 + 0.5 * (1 - v))) * (0.55 + 0.45 * abs(np.sin(pi * h * 0.13)) * 1.4); x += a * (np.sin(2 * pi * fh * t) + 0.55 * np.sin(2 * pi * fh * 1.0006 * t + 1)) * (0.75 * np.exp(-t / (L / h ** 0.75) * 2.2) + 0.25 * np.exp(-t / (L / h ** 0.5)))
    x += filt(nz(len(t), n), 300, 2600) * np.exp(-t / 0.012) * 0.22 * v; return x * adsr(d, 0.002, 9, 1, r) * (0.3 + 0.7 * v) * 0.6
def pluck(n, d, bright=0.6, decay=0.996, r=0.08, seed=0, body=True, pick=0.13):
    f = hz(n); N = max(int(SR / f - 0.5), 4); g = rng(n * 13 + seed); ex = g.uniform(-1, 1, N); ex = lfilter([1 - 0.92 * (1 - bright)], [1, -0.92 * (1 - bright)], ex); k = max(int(N * pick), 1); ex = ex - np.roll(ex, k) * 0.8; L = int((d + r) * SR); x = np.zeros(L); x[:N] = ex[:min(N, L)]; a = np.zeros(N + 2); a[0] = 1; b = SR / f - 0.5 - N; a[N] = -decay * (1 - b) * 0.5; a[N + 1] = -decay * 0.5
    a[N] = -decay * 0.5 * (1 - b) - 0.0; a[N + 1] = -decay * 0.5 * (1 + b); y = lfilter([1], a, x); y /= max(np.abs(y).max(), 1e-6)
    if body: y = y + filt(y, 90, 260) * 0.5
    return y * adsr(d, 0.0008, 99, 1, r)
def organ(n, d, bars=(8, 6, 8, 2, 0, 3), r=0.05, click=0.12, leslie=6.4):
    t = tt(d + r); f = hz(n); v = 1 + 0.0035 * np.sin(2 * pi * leslie * t); ph = 2 * pi * f * np.cumsum(v) / SR; x = sum(b / 8 * np.sin(ph * m) for b, m in zip(bars, (0.5, 1.5, 1, 2, 3, 4))); x += filt(nz(len(t), n), 1500) * np.exp(-t / 0.004) * click; return x * adsr(d, 0.006, 9, 1, r) * (1 + 0.18 * np.sin(2 * pi * leslie * t + 1)) * 0.4
def brass(n, d, v=0.8, r=0.1, seed=0): t = tt(d + r); f = hz(n); vib = 1 + 0.006 * np.sin(2 * pi * 5.3 * t) * np.clip((t - 0.25) / 0.3, 0, 1); ph = 2 * pi * f * np.cumsum(vib * (1 - 0.03 * np.exp(-t / 0.02))) / SR; fc = (700 + 2600 * v * (1 - np.exp(-t / 0.05)) * (0.65 + 0.35 * np.exp(-t / 0.25))); x = sum(np.sin(h * ph + seed) / h ** 0.9 / (1 + (h * f / fc) ** 3) for h in range(1, int(min(28, 9000 / f)) + 1)); return x * adsr(d, 0.035, 0.3, 0.8, r) * 0.55
def reed(n, d, r=0.08, br=0.05): t = tt(d + r); f = hz(n); vib = 1 + 0.005 * np.sin(2 * pi * 4.8 * t) * np.clip((t - 0.15) / 0.3, 0, 1); ph = 2 * pi * f * np.cumsum(vib) / SR; x = sum(np.sin(h * ph) * a for h, a in zip(range(1, 10), (1, 0.55, 0.7, 0.35, 0.4, 0.2, 0.22, 0.1, 0.1))) + filt(nz(len(t), n), 1200, 5000) * br; return x * adsr(d, 0.045, 0.6, 0.85, r) * 0.32
def flute(n, d, r=0.12): t = tt(d + r); f = hz(n); vib = 1 + 0.006 * np.sin(2 * pi * 5 * t) * np.clip((t - 0.2) / 0.3, 0, 1); ph = 2 * pi * f * np.cumsum(vib) / SR; return (np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph) + filt(nz(len(t), n), f * 0.8, f * 3.5) * 0.07) * adsr(d, 0.05, 0.6, 0.85, r) * 0.6
def vibes(n, d, r=0.8): t = tt(d + r); f = hz(n); return (np.sin(2 * pi * f * t) * np.exp(-t / 1.3) + 0.35 * np.sin(2 * pi * f * 4 * t) * np.exp(-t / 0.22) + 0.10 * np.sin(2 * pi * f * 9.9 * t) * np.exp(-t / 0.05)) * (1 + 0.35 * np.sin(2 * pi * 5.2 * t)) * adsr(d, 0.002, 9, 1, r) * 0.6
def amp(x, drive=6.0, bright=4200): y = filt(x, 110); y = np.tanh(y * drive) * 0.7 + np.tanh(y * drive * 0.35 + 0.15) * 0.3; y = filt(y, 85, bright); return y + filt(y, 1500, 3000) * 0.5 + filt(y, 90, 200) * 0.35
# ------------------------------------------------------------ desk
class Song:
    def __init__(s, bpm, bars, beats=4, swing=0.0, seed=1): s.b = 60.0 / bpm; s.beats = beats; s.bars = bars; s.L = int((bars * beats * s.b + 3.5) * SR); s.bus = {}; s.sw = swing; s.g = rng(seed); s.kicks = []
    def at(s, bar, beat): e = beat * 4; i = int(np.floor(e + 1e-6)); sw = s.sw * s.b * 0.25 if (i % 2 == 1 and s.sw) else 0.0; return (bar * s.beats + beat) * s.b + sw
    def put(s, bus, x, t, g=1.0, pan=0.0, hum=0.004):
        B = s.bus.setdefault(bus, np.zeros((s.L, 2), np.float32)); i = int(max(t + s.g.normal(0, hum), 0) * SR); n = min(len(x), s.L - i)
        if n <= 0: return
        if x.ndim == 1: a = (pan + 1) * pi / 4; B[i:i + n, 0] += x[:n] * g * np.cos(a) * 1.2; B[i:i + n, 1] += x[:n] * g * np.sin(a) * 1.2
        else: B[i:i + n] += x[:n] * g * np.array([1 - max(pan, 0), 1 + min(pan, 0)])
    def drums(s, bar, pat, kit, bus='drums', vol=1.0):
        """pat: {'k': 'x...x...'} with x loud, o soft, - ghost; any length divides the bar"""
        for k, p in pat.items():
            p = p.replace(' ', ''); n = len(p)
            for i, c in enumerate(p):
                if c in '.': continue
                v = {'x': 1.0, 'o': 0.62, '-': 0.3}[c] * (1 + s.g.normal(0, 0.05)); f, g, pan = kit[k][0], kit[k][1], kit[k][2]; t = s.at(bar, i * s.beats / n) if n % 16 == 0 else (bar * s.beats + i * s.beats / n) * s.b; x = f(i + bar) if callable(f) else f
                if k == 'k': s.kicks.append(t)
                s.put(bus, x, t, v * g * vol, pan, 0.0 if k == 'k' else 0.0025)
    def duck(s, bus, k=0.6, rel=0.18):
        e = np.zeros(s.L); n = int(rel * 5 * SR); c = np.exp(-np.arange(n) / (rel * SR))
        for t in s.kicks: i = int(t * SR); m = min(n, s.L - i); e[i:i + m] = np.maximum(e[i:i + m], c[:m]) if m > 0 else 0
        s.bus[bus] *= (1 - k * e)[:, None].astype(np.float32)
    def fx(s, bus, f): s.bus[bus] = f(s.bus[bus]).astype(np.float32)
    def verb(s, bus, wet=0.2, d=1.8, hi=5500, pre=0.02, lo=180):
        n = int(d * SR); ir = np.stack([rng(5).standard_normal(n), rng(6).standard_normal(n)], 1) * np.exp(-tt(d)[:n] / (d * 0.2))[:, None]; ir = filt(filt(ir, None, hi), lo); ir /= np.sqrt((ir ** 2).sum(0)); x = s.bus[bus]; p = int(pre * SR); y = np.stack([fftconvolve(x[:, c], ir[:, c])[:s.L - p] for c in (0, 1)], 1); s.bus[bus] = x.copy(); s.bus[bus][p:] += (y * wet).astype(np.float32)
    def echo(s, bus, beats=0.75, fb=0.45, wet=0.35, hi=2600, lo=250, n=7):
        x = s.bus[bus]; y = x.copy(); z = x; d = int(beats * s.b * SR)
        for i in range(n):
            z = filt(z, lo, hi) * (fb if i else wet); z = np.concatenate([np.zeros((d, 2), np.float32), z[:-d]]); z = z[:, ::-1] if i % 2 == 0 else z; y = y + z
        s.bus[bus] = y.astype(np.float32)
    def mix(s, g, rms=0.165, end=2.5, low=1.0):
        m = sum(s.bus[k] * g.get(k, 1.0) for k in s.bus); m = filt(m, 28); 
        if low != 1.0: m = m + filt(m, None, 110) * (low - 1)
        m += filt(m, 7500) * 0.18; w = int(0.02 * SR); e = np.sqrt(np.maximum(np.convolve((m ** 2).mean(1), np.ones(w) / w, 'same'), 1e-9)); th = np.percentile(e, 70); gr = np.where(e > th, (e / th) ** -0.35, 1.0); m = m * np.convolve(gr, np.ones(w) / w, 'same')[:, None]; n = int((s.bars * s.beats * s.b + end) * SR); m = m[:n]; k = int(end * SR); m[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
        m *= rms / np.sqrt((m ** 2).mean()); return np.tanh(m * 1.15) / 1.15 * 0.96
