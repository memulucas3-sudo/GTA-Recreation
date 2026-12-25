"""Engines: every firing is a pressure knock with its own burst of hot noise; the exhaust answers with its pipe resonances, the intake breathes, valves tick. All sums are circular, so the loops have no seam.
e_<class>_<0..2> = foot down, o_<class>_<0..2> = foot off. python3 engine.py [names]"""
import numpy as np, sys, os, soundfile as sf
SR = 32000; OUT = '/home/user/saltline/game/audio/sfx/'
I4 = [(0, 1), (.25, .92), (.5, 1.05), (.75, .88)]; V8 = [(0, 1), (.13, .66), (.25, .93), (.37, 1.04), (.5, .60), (.62, 1.0), (.75, .70), (.88, .90)]; V6 = [(i / 6, g) for i, g in enumerate((1, .93, 1.04, .88, .98, .94))]; TW = [(0, 1), (.38, .92)]; I6 = [(i / 6, g) for i, g in enumerate((1, .95, 1.03, .92, .99, .96))]
#        rpm of the three loops    firing  pipe m  refl  peaks (Hz, width, gain)                                    knock ms  noise  intake  valves  drive  bright
K = dict(car=((850, 2300, 4600), I4, 2.6, .55, ((105, 60, 1.0), (240, 90, .7), (620, 260, .5), (1700, 900, .35)), .75, .55, .35, .30, 1.6, 1.0),
    sport=((950, 3200, 6400), V6, 1.7, .62, ((130, 70, .8), (330, 120, 1.0), (880, 300, .9), (2400, 1100, .7)), .45, .75, .60, .22, 2.4, 1.5),
    muscle=((750, 2200, 4600), V8, 2.2, .66, ((70, 40, 1.1), (155, 70, 1.0), (430, 170, .8), (1250, 600, .45)), .85, .70, .50, .28, 2.8, 1.15),
    truck=((620, 1400, 2300), I6, 3.4, .50, ((62, 45, 1.1), (140, 70, .8), (380, 170, .6), (1500, 800, .5)), .9, .60, .45, 1.0, 2.0, 1.1),
    bike=((1100, 3600, 8000), TW, 1.1, .60, ((140, 70, .7), (360, 130, 1.0), (1000, 380, .9), (2900, 1400, .6)), .5, .75, .55, .35, 2.4, 1.5))
def add(o, x, i): n = len(o); k = (int(i) + np.arange(len(x))) % n; np.add.at(o, k, x)
def loop(name, idx, load):
    rp, fire, pipe, refl, peaks, ms, nz, inl, val, drive, bright = K[name]; rpm = rp[idx]; per = 120.0 / rpm; cyc = max(int(round(1.7 / per)), 8); n = int(round(per * cyc * SR)); r = np.random.default_rng(sum(map(ord, name)) * 7 + idx * 3 + int(load * 2))
    press = np.zeros(n); turb = np.zeros(n); tick = np.zeros(n); breath = np.zeros(n); gap = per / len(fire); tau = min(ms / 1000, gap * .22); soft = .035 + .05 * (idx == 0) + .04 * (1 - load)
    t = np.arange(int(min(gap * 2.2, .03) * SR)) / SR; knock = (t / tau) * np.exp(1 - t / tau) - .32 * (t / (tau * 4)) * np.exp(1 - t / (tau * 4)); tt = np.arange(int(min(gap * 1.6, .02) * SR)) / SR; vt = np.arange(int(.004 * SR)) / SR
    for c in range(cyc):
        for a, g in fire:
            g *= 1 + r.normal(0, soft * 1.6); p = (c + a) * per * SR + r.normal(0, soft * .05 * gap * SR); add(press, knock * g * (.55 + .45 * load), p); add(turb, r.standard_normal(len(tt)) * np.exp(-tt / (tau * 2.6)) * g, p + tau * SR * .5); add(breath, np.hanning(max(int(gap * SR * .9), 8)) * g, p + gap * SR * .45)
            for q in (.3, .8): add(tick, r.standard_normal(len(vt)) * np.exp(-vt / .0006) * r.uniform(.4, 1.0), p + q * gap * SR + r.normal(0, gap * SR * .02))
    f = np.fft.rfftfreq(n, 1 / SR); w = 2j * np.pi * f; F = np.fft.rfft; lp = lambda c, o=2: 1 / (1 + (f / c) ** (2 * o)) ** .5; hp = lambda c, o=2: (f / c) ** o / (1 + (f / c) ** (2 * o)) ** .5
    ex = 1 / (1 + refl * np.exp(-w * 2 * pipe / 380.0) * lp(1500, 1)); mu = sum(g / (1 + 1j * (f - c) * 2 / b) for c, b, g in peaks) + .10
    A = (F(press) * 1.0 + F(turb) * nz * (.30 + .5 * load) * lp(5200, 1)) * ex * mu * hp(38, 1); o = np.fft.irfft(A, n); o /= np.abs(o).max(); o = np.tanh(o * drive * (.55 + .7 * load)) ; O = F(o) * (1 + bright * .9 * hp(900, 1))
    I = F(np.random.default_rng(5 + idx).standard_normal(n) * (.25 + breath / breath.max())) * (np.exp(-((f - 420) / 260) ** 2) + .7 * np.exp(-((f - 1150) / 520) ** 2) + .18 * hp(2000, 1) * lp(7000, 1)); i = np.fft.irfft(I, n); i /= rms(i); v = np.fft.irfft(F(tick) * hp(2300, 2) * lp(8500, 1), n); v /= rms(v)
    o = np.fft.irfft(O * lp(9500, 2), n); o /= rms(o); x = o + i * inl * (.25 + .75 * load) * .8 + v * val * .22 * (1.35 - .5 * load); h = np.fft.irfft(F(x) * hp(230, 1), n); x = x / rms(h) * .125; x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .36 * np.tanh((np.abs(x) - .6) / .36)), x); return x
def rms(x): return np.sqrt((x * x).mean()) + 1e-9
if __name__ == '__main__':
    dst = os.environ.get('DST', OUT); os.makedirs(dst, exist_ok=True)
    for name in sys.argv[1:] or K:
        for i in range(3):
            for ld, p in ((1.0, 'e'), (0.0, 'o')): x = loop(name, i, ld); sf.write('%s/%s_%s_%d.wav' % (dst, p, name, i), x, SR, subtype='PCM_16'); print(p, name, i, '%.2f s peak %.2f seam %.3f' % (len(x) / SR, np.abs(x).max(), abs(x[0] - x[-1])), end=' | ')
