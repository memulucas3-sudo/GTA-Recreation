"""Seventeen original pieces for the radio, the title screen and the chases: python3 music.py [names] -> game/audio/music/*.ogg"""
import numpy as np, sys, os, soundfile as sf, time
from multiprocessing import Pool
import synth as S
from synth import *
OUT = '/home/user/saltline/game/audio/music/'; SONGS = {}
def song(f): SONGS[f.__name__] = f; return f
def chords(o, bus, inst, bar, notes, beats, dur, g=1.0, spread=0.35, strum=0.0, **k):
    for i, n in enumerate(notes): o.put(bus, inst(n, dur * o.b, **k), o.at(bar, beats) + i * strum, g, (i / max(len(notes) - 1, 1) * 2 - 1) * spread)
def line(o, bus, inst, bar, seq, g=1.0, pan=0.0, **k):          # seq: [(beat, note, length, loud)]
    for q in seq: o.put(bus, inst(q[1], q[2] * o.b, **k), o.at(bar + int(q[0] // o.beats), q[0] % o.beats), g * (q[3] if len(q) > 3 else 1.0), pan)
KIT = {'k': (kick(), 1.0, 0), 's': (snare(), 0.8, 0.05), 'h': (lambda i: hat(0.035, 0.4, i % 5), 0.34, 0.25), 'O': (lambda i: hat(0.2, 0.4, i % 3), 0.3, 0.25), 'c': (clap(), 0.7, -0.08), 'r': (rim(), 0.4, -0.25), 'S': (lambda i: shaker(0.05, i % 6), 0.4, -0.3), 'R': (ride(), 0.32, 0.35), 'C': (crash(), 0.6, -0.3)}
def crackle(o, g=0.05):
    r = rng(8); n = o.L; x = np.zeros(n); i = r.integers(0, n, n // 5200); x[i] = r.uniform(-1, 1, len(i)) * r.exponential(0.5, len(i)); y = filt(x, 900, 7000) * 3 + filt(nz(min(n, SR * 11), 3).repeat(1)[np.arange(n) % (SR * 11)], 1500, 6500) * 0.02; o.put('dust', y, 0, g)
# ------------------------------------------------------------------------------------------ Undertow: slow, dusty
@song
def undertow_1():                                                # Low Tide Line
    o = Song(84, 32, swing=0.34, seed=1); C = [([53, 57, 60, 64], 38), ([53, 57, 62, 65], 34), ([53, 58, 62, 69], 31), ([55, 61, 65, 70], 33)]; kit = dict(KIT, k=(kick(50, 0.36, 0.3, 1.8, 110), 1.0, 0), s=(snare(172, 0.26, 1.1, 0.7, 6000), 0.8, 0.05))
    for b in range(32):
        ch, ro = C[b % 4]; full = 4 <= b < 28; A = b // 8
        chords(o, 'keys', rhodes, b, ch, 0, 1.7, 0.30, v=0.75, strum=0.012); chords(o, 'keys', rhodes, b, ch[1:], 2.5, 1.2, 0.22, v=0.5)
        if full and b not in (15, 23): o.drums(b, {'k': 'x..-..x...x.....' if b % 2 else 'x.....x...x..-..', 's': '....x..-....x.-.' if b % 4 != 3 else '....x..-.-..x-o-', 'h': 'x.o-x.o-x.o-x.oo'}, kit)
        elif b >= 2 and b < 4 or b in (15, 23): o.drums(b, {'h': 'x.o-x.o-x.o-x.oo'}, kit)
        if b >= 4: line(o, 'bass', sub, b, [(0, ro, 1.3), (1.5, ro, 0.4, 0.8), (2.5, ro + 7, 0.6, 0.9), (3.25, ro + 12, 0.3, 0.7), (3.5, ro + 10, 0.4, 0.75)] if b % 2 == 0 else [(0, ro, 1.6), (2.25, ro + 12, 0.3, 0.7), (2.5, ro, 0.9), (3.5, C[(b + 1) % 4][1] - 1, 0.45, 0.8)], 0.34)
        if A in (1, 3): line(o, 'lead', brass, b, [[(0.5, 69, 0.9), (1.5, 72, 0.4), (2, 74, 1.6)], [(0.5, 77, 0.4), (1, 76, 0.4), (1.5, 74, 1.9)], [(0.5, 70, 0.4), (1, 72, 0.4), (1.5, 74, 0.9), (2.75, 69, 1.0)], [(0, 67, 0.9), (1, 65, 0.45), (1.5, 64, 2.0)]][b % 4], 0.20, 0.15, v=0.35)
        if A == 2: line(o, 'glass', vibes, b, [(i * 0.5 + 0.25, ch[(i * 3 + b) % 4] + 12, 0.4, 0.9 - 0.1 * (i % 3)) for i in range(0, 7, 1 + b % 2)], 0.16, -0.3)
    crackle(o); o.duck('keys', 0.3, 0.12); o.verb('keys', 0.16, 1.4); o.verb('lead', 0.4, 2.2, 3500); o.echo('lead', 0.75, 0.4, 0.3); o.echo('glass', 0.75, 0.5, 0.4) if 'glass' in o.bus else 0; o.verb('drums', 0.07, 0.6, 5000); return o.mix({'drums': 0.95, 'bass': 1.0, 'keys': 0.95}, 0.16, low=1.15)
@song
def undertow_2():                                                # Harbour Lights, Wrong Boat
    o = Song(74, 28, swing=0.2, seed=2); C = [([52, 59, 64, 67], 28), ([52, 57, 60, 66], 33), ([50, 57, 62, 66], 26), ([51, 57, 59, 63], 35)]; kit = dict(KIT, k=(kick(44, 0.5, 0.25, 2.2, 90), 1.0, 0), s=(snare(150, 0.34, 1.7, 0.5, 5200), 0.85, 0))
    trem = lambda n, d, **k: pluck(n, d, 0.45, 0.9975, 0.4) * (0.62 + 0.38 * np.sin(2 * pi * 5.6 * tt(d + 0.4)))
    for b in range(28):
        ch, ro = C[(b // 2) % 4]; full = 4 <= b < 26
        if b % 2 == 0: chords(o, 'pad', lambda n, d, **k: saws(n, d, 900, voices=4, det=14, a=0.7, dec=3, s=0.8, r=1.2), b, ch, 0, 7.4, 0.13)
        if full and not 14 <= b < 16: o.drums(b, {'k': 'x.........x.....' if b % 2 == 0 else 'x..o......x..x..', 's': '........x.......' if b % 4 != 3 else '........x....-o.', 'h': '..x...x...x...x.', 'r': '...-.....-....-.'}, kit)
        if b >= 2: line(o, 'bass', lambda n, d: saws(n, d, 240, a=0.012, dec=1.4, s=0.55, r=0.1)[:, 0] + sub(n, d, r=0.1) * 0.7, b, [(0, ro + 12, 1.4), (1.75, ro + 12, 0.2, 0.6), (2.5, ro + 19, 0.7, 0.85), (3.5, ro + 15, 0.4, 0.7)], 0.30)
        if b >= 6: line(o, 'gtr', trem, b, [[(0, 76, 1.5), (1.5, 74, 0.5), (2, 71, 1.9)], [(0.5, 69, 0.5), (1, 71, 0.5), (1.5, 74, 2.2)], [(0, 72, 1.5), (1.5, 71, 0.5), (2, 69, 1.9)], [(0.5, 66, 0.5), (1, 69, 0.5), (1.5, 71, 2.4)]][b % 4], 0.34, 0.25)
        if 16 <= b < 26: line(o, 'str', lambda n, d: saws(n, d, 2100, voices=4, det=10, a=0.3, dec=2, s=0.9, r=0.6), b, [(0, [79, 78, 76, 75][(b // 2) % 4], 3.8)], 0.10)
    crackle(o, 0.04); o.verb('gtr', 0.45, 2.6, 4200); o.echo('gtr', 1.0, 0.35, 0.25); o.verb('pad', 0.3, 2.4); o.verb('drums', 0.14, 1.1, 4200); o.verb('str', 0.4, 2.6) if 'str' in o.bus else 0; return o.mix({'drums': 1.0, 'pad': 1.0, 'gtr': 0.9}, 0.155, low=1.2)
@song
def undertow_3():                                                # Rent's Due
    o = Song(92, 36, swing=0.42, seed=3); kit = dict(KIT, k=(kick(54, 0.28, 0.5, 2.2, 130), 1.05, 0), s=(snare(196, 0.2, 0.9, 1.2, 7000), 0.95, 0)); P = [[60, 63, 67, 70], [56, 60, 63, 67], [58, 62, 65, 68], [55, 59, 62, 65]]; R = [36, 32, 34, 31]
    for b in range(36):
        i = b % 4; full = b >= 4 and b % 12 != 11
        for at, g in [(0, 1), (0.75, 0.6), (1.5, 0.9), (2.75, 0.7)] if b % 2 == 0 else [(0, 1), (1.25, 0.7), (2.5, 0.8)]: chords(o, 'keys', piano, b, P[i], at, 0.32, 0.22 * g, v=0.75)
        if full: o.drums(b, {'k': ['x.....x.x.......', 'x..x....x.x.....', 'x.....x..x......', 'x..x..x.....x...'][b % 4], 's': '....x.......x..-', 'h': 'x.x.x.x.x.x.x.x.', 'O': '..............o.' if b % 4 == 3 else '................'}, kit)
        r = R[i]
        if b >= 4: line(o, 'bass', lambda n, d: pluck(n, d, 0.25, 0.9985, 0.05, body=False) + sub(n, d) * 0.45, b, [(0, r + 12, 0.7), (0.75, r + 12, 0.4, 0.7), (1.5, r + 15, 0.4, 0.8), (2, r + 12, 0.6), (2.75, r + 19, 0.4, 0.8), (3.25, r + 17, 0.5, 0.7)], 0.38)
        if b >= 12 and b % 4 in (1, 3): [line(o, 'horn', brass, b, [(1.5, n, 0.25), (2, n + (2 if b % 4 == 3 else 0), 0.7)], 0.17, p, v=0.85) for n, p in ((67, -0.3), (72, 0.3), (75, 0.1))]
        if 20 <= b < 32: line(o, 'lead', flute, b, [[(0, 79, 0.7), (0.75, 77, 0.3), (1, 75, 0.9), (2.5, 72, 1.2)], [(0.5, 75, 0.4), (1, 74, 0.4), (1.5, 72, 1.2), (3, 70, 0.8)], [(0, 74, 0.7), (1, 77, 0.9), (2.25, 79, 1.4)], [(0.5, 82, 0.4), (1, 79, 0.9), (2, 77, 0.4), (2.5, 74, 1.3)]][i], 0.20, -0.2)
    crackle(o, 0.06); o.fx('keys', lambda x: filt(x, 170, 5200)); o.verb('keys', 0.12, 0.9); o.verb('horn', 0.2, 1.3); o.echo('lead', 0.75, 0.4, 0.3); o.verb('drums', 0.06, 0.5); return o.mix({}, 0.165, low=1.1)
# ------------------------------------------------------------------------------------------ Crane FM: four to the floor
HK = dict(KIT, k=(kick(50, 0.30, 0.6, 2.4, 170), 1.15, 0))
@song
def crane_1():                                                   # Twist Lock
    o = Song(124, 48, seed=4); C = [([57, 60, 64, 67, 71], 33), ([53, 57, 60, 64, 67], 29), ([55, 59, 60, 64, 67], 36), ([55, 59, 62, 64, 69], 31)]
    for b in range(48):
        ch, ro = C[(b // 2) % 4]; brk = 24 <= b < 32; lo = b >= 8 and not brk
        o.drums(b, {'k': 'x...x...x...x...' if not brk else ('x...............' if b == 24 else '................'), 'c': '....x.......x...' if b >= 8 and not brk else '................', 'O': '..x...x...x...x.' if b >= 4 and not brk else '................', 'S': 'x-o-x-o-x-o-x-o-' if b >= 8 else '................', 'C': 'x...............' if b in (8, 32) else '................'}, HK)
        for at in ([0.5, 1.75, 3.0] if b % 2 == 0 else [0.25, 1.5, 2.75, 3.5]): chords(o, 'stab', lambda n, d: saws(n, d, 1500 + (b % 16) * 90, voices=3, det=11, a=0.003, dec=0.12, s=0.25, r=0.12, envk=0.8, envd=0.06), b, ch, at, 0.22, 0.085)
        if b >= 16: chords(o, 'pad', lambda n, d: saws(n, d, 700 + 60 * (b % 8), voices=4, det=16, a=0.25, dec=3, s=0.9, r=0.4), b, ch[:4], 0, 3.9, 0.06)
        if lo: line(o, 'bass', lambda n, d: saws(n, d, 420, a=0.004, dec=0.16, s=0.5, r=0.04, envk=1.6, envd=0.05)[:, 0] + sub(n, d, r=0.04) * 0.7, b, [(0.5, ro, 0.35), (1.5, ro, 0.35), (1.75, ro + 12, 0.18, 0.7), (2.5, ro, 0.35), (3.25, ro + 7, 0.2, 0.8), (3.5, ro, 0.35)], 0.34)
        if b >= 24: line(o, 'arp', lambda n, d: saws(n, d, 2600, a=0.002, dec=0.08, s=0.15, r=0.1, odd=True, envk=0.6, envd=0.05), b, [(i * 0.25, ch[(i * 2 + (i // 5)) % 5] + 12, 0.12, 0.6 + 0.4 * (i % 3 == 0)) for i in range(16)], 0.10 if not brk else 0.13)
    o.duck('stab', 0.45); o.duck('pad', 0.85, 0.2); o.duck('bass', 0.5, 0.08); o.duck('arp', 0.4); o.echo('stab', 0.75, 0.5, 0.35); o.echo('arp', 0.75, 0.55, 0.45, 4200); o.verb('pad', 0.3, 2.2); o.verb('stab', 0.2, 1.6); return o.mix({}, 0.18, low=1.1)
@song
def crane_2():                                                   # Gantry
    o = Song(127, 48, seed=5); L = [33, 33, 45, 33, 36, 33, 33, 48, 33, 45, 33, 40, 33, 33, 43, 36]; A = [1, 0.5, 0.8, 0.6, 1, 0.4, 0.7, 0.9, 1, 0.8, 0.5, 0.9, 0.6, 0.5, 1, 0.8]
    for b in range(48):
        brk = 28 <= b < 32; cut = 260 + 1500 * (0.5 - 0.5 * np.cos(2 * pi * b / 16)) * (1 if b >= 8 else 0.4) + (600 if b >= 32 else 0)
        o.drums(b, {'k': 'x...x...x...x...' if not brk else '................', 'c': '....x.......x...' if b >= 16 and not brk else '................', 'h': '..x-..x-..x-..x-' if b >= 4 else '................', 'r': '...x..x....x..x.' if b >= 8 else '................', 'O': '..x...x...x...x.' if b >= 16 and not brk else '................', 'R': 'x.x.x.x.x.x.x.x.' if b >= 32 else '................'}, HK)
        line(o, 'acid', lambda n, d: saws(n, d, cut, q=2.2, a=0.002, dec=0.12, s=0.35, r=0.03, envk=1.4, envd=0.07)[:, 0], b, [(i * 0.25, L[i] + (12 if (b // 4) % 4 == 3 and i % 4 == 2 else 0), 0.2, A[i]) for i in range(16)], 0.26)
        if b >= 4 and not brk: line(o, 'sub', sub, b, [(0.5, 33, 0.3), (1.5, 33, 0.3), (2.5, 33, 0.3), (3.5, 33 if b % 4 != 3 else 36, 0.3)], 0.26)
        if b >= 16 and b % 4 == 0: chords(o, 'dark', lambda n, d: saws(n, d, 1100, voices=5, det=22, a=0.02, dec=0.5, s=0.2, r=0.8, envk=1.5, envd=0.3), b, [57, 60, 63, 67] if b % 8 else [57, 60, 64, 69], 0.75, 0.6, 0.13)
        if b % 16 == 15: x = filt(nz(int(4 * o.b * SR), 3), 1200, 9000) * np.linspace(0, 1, int(4 * o.b * SR)) ** 2; o.put('rise', x, o.at(b, 0), 0.10)
        for i, c in enumerate('..x..x....x.x...' if b >= 20 else ''):
            if c == 'x': o.put('perc', drum(196 if i % 2 else 262, 0.16, 0.2, 0.1), o.at(b, i / 4), 0.22, 0.4 if i % 4 else -0.4)
    o.fx('acid', lambda x: np.tanh(x * 3.0) * 0.4); o.duck('acid', 0.35, 0.07); o.duck('dark', 0.6); o.echo('dark', 0.75, 0.6, 0.55); o.verb('dark', 0.35, 3.0); o.echo('perc', 0.75, 0.4, 0.3); o.verb('drums', 0.05, 0.5); return o.mix({}, 0.18, low=1.1)
@song
def crane_3():                                                   # Stack 'Em High
    o = Song(122, 48, seed=6); C = [([56, 60, 63, 65], 29), ([56, 60, 61, 65], 25), ([55, 60, 63, 68], 32), ([55, 58, 63, 67], 27)]
    for b in range(48):
        ch, ro = C[b % 4]; brk = 20 <= b < 24; full = b >= 8 and not brk
        o.drums(b, {'k': 'x...x...x...x...' if b >= 4 and not brk else '................', 'c': '....x.......x...' if full else '................', 'O': '..x...x...x...x.' if full else '................', 'S': 'xooxxooxxooxxoox' if b >= 4 else '................'}, HK)
        for at, g in [(0, 1), (0.75, 0.8), (1.5, 0.9), (2.25, 0.7), (3, 0.9), (3.5, 0.7)]: chords(o, 'keys', piano, b, ch + [ch[0] + 12], at, 0.26, 0.15 * g, v=0.9)
        if full: line(o, 'bass', lambda n, d: organ(n + 12, d, (8, 5, 3, 1, 0, 0), click=0.4) + sub(n + 12, d) * 0.4, b, [(0.5, ro, 0.3), (1, ro + 12, 0.2, 0.7), (1.5, ro, 0.3), (2.5, ro, 0.3), (3, ro + 7, 0.2, 0.8), (3.5, ro + 12, 0.3)], 0.34)
        if 24 <= b: line(o, 'lead', lambda n, d: saws(n, d, 3200, voices=3, det=9, a=0.01, dec=0.3, s=0.7, r=0.1), b, [[(0, 72, 0.7), (0.75, 75, 0.7), (1.5, 77, 1.4)], [(0, 77, 0.4), (0.5, 75, 0.4), (1, 72, 0.9), (2.5, 70, 1.2)], [(0, 72, 0.7), (0.75, 75, 0.7), (1.5, 80, 1.4), (3.25, 79, 0.5)], [(0, 79, 0.9), (1, 75, 0.9), (2, 70, 1.6)]][b % 4], 0.13, 0.1)
        if b >= 16 and b % 2 == 0: chords(o, 'str', lambda n, d: saws(n, d, 1800, voices=4, det=12, a=0.15, dec=2, s=0.9, r=0.4), b, [ch[1] + 12, ch[3] + 12], 0, 7.6, 0.06)
    o.duck('keys', 0.35); o.duck('str', 0.7, 0.2) if 'str' in o.bus else 0; o.verb('keys', 0.14, 1.2); o.echo('lead', 0.75, 0.45, 0.35, 4000); o.verb('lead', 0.2, 1.8); return o.mix({}, 0.18, low=1.08)
# ------------------------------------------------------------------------------------------ The Slipway: guitars
RK = dict(KIT, k=(kick(58, 0.26, 0.9, 2.2, 120), 1.1, 0), s=(snare(190, 0.3, 1.3, 1.3, 9000), 1.0, 0), t=(drum(120, 0.4, 0.3, 0.3), 0.8, -0.3), T=(drum(86, 0.5, 0.3, 0.3), 0.9, 0.3))
def power(o, bus, bar, root, beat, d, g, mute=False, drive=7.0, br=4300):
    for side in (-0.85, 0.85):
        x = sum(pluck(n, d * o.b, 0.75 if not mute else 0.45, 0.9978 if not mute else 0.972, 0.05, seed=int(side * 3) + 5, body=False) for n in (root, root + 7, root + 12)); o.put(bus, amp(x * 0.5, drive, br), o.at(bar, beat), g, side, 0.006)
@song
def slipway_1():                                                 # Bar Tab at the End of the World
    o = Song(138, 56, seed=7); R = [40, 43, 45, 48]; V = [40, 40, 45, 43]
    for b in range(56):
        ch = 8 <= b % 24 < 24 and (b % 24) >= 16 or b >= 48; intro = b < 4; rt = (R if ch else V)[(b // (1 if ch else 2)) % 4]
        if not intro: o.drums(b, {'k': 'x.....x.x.x.....' if not ch else 'x.x...x.x.x...x.', 's': '....x.......x...' if b % 8 != 7 else '....x...x.x.x.xx', 'h': 'x.x.x.x.x.x.x.x.' if not ch else '................', 'R': 'x...x...x...x...' if ch else '................', 'C': 'x...............' if b % 8 == 0 else '................', 't': '................' if b % 8 != 7 else '..........x.....', 'T': '................' if b % 8 != 7 else '..............x.'}, RK)
        if ch: [power(o, 'gtr', b, rt, a, l, 0.30) for a, l in [(0, 1.4), (1.5, 0.45), (2, 0.9), (3, 0.9)]]
        else: [power(o, 'gtr', b, rt, a * 0.5, 0.42, 0.24, a not in (0, 3, 6)) for a in range(8)]
        if not intro: line(o, 'bass', lambda n, d: amp(pluck(n, d, 0.5, 0.998, 0.03, body=False) * 0.7, 2.2, 2600) + sub(n, d, r=0.03) * 0.3, b, [(i * 0.5, rt - 12, 0.46, 1 if i % 2 == 0 else 0.8) for i in range(8)], 0.30)
        if ch or intro: line(o, 'lead', lambda n, d: amp(pluck(n, d, 0.9, 0.999, 0.1, body=False), 5.5, 5200), b, [[(0, 76, 0.9), (1, 79, 0.45), (1.5, 76, 0.9), (2.5, 74, 1.4)], [(0, 74, 0.45), (0.5, 76, 0.9), (2, 71, 1.9)], [(0, 76, 0.9), (1, 79, 0.45), (1.5, 81, 0.9), (2.5, 83, 1.4)], [(0, 81, 0.45), (0.5, 79, 0.9), (1.5, 76, 0.45), (2, 74, 1.9)]][b % 4], 0.16, 0.1)
    o.verb('drums', 0.16, 0.9, 7000); o.verb('lead', 0.25, 1.4); o.echo('lead', 0.5, 0.3, 0.22); o.verb('gtr', 0.05, 0.6); return o.mix({'gtr': 0.95}, 0.185)
@song
def slipway_2():                                                 # Knuckle Joint
    o = Song(96, 36, swing=0.5, seed=8); kit = dict(RK, k=(kick(50, 0.34, 0.6, 2.0, 110), 1.15, 0), c=(clap(), 0.6, 0.0)); riff = [(0, 45, 0.7), (0.75, 48, 0.2), (1, 50, 0.45), (1.5, 48, 0.4), (2, 45, 0.9), (3, 43, 0.4), (3.5, 45, 0.45)]; rif2 = [(0, 50, 0.7), (0.75, 53, 0.2), (1, 55, 0.45), (1.5, 53, 0.4), (2, 50, 0.9), (3, 48, 0.4), (3.5, 50, 0.45)]; rif3 = [(0, 52, 0.9), (1, 50, 0.9), (2, 48, 0.45), (2.5, 45, 1.3)]
    form = [0, 0, 0, 0, 1, 1, 0, 0, 2, 1, 0, 0]; gt = lambda n, d: amp(pluck(n, d, 0.7, 0.9985, 0.06, body=False) * 0.8, 4.2, 3800)
    for b in range(36):
        f = form[b % 12]; q = [riff, rif2, rif3][f]; 
        for p in (-0.7, 0.7): line(o, 'gtr', gt, b, q, 0.30, p)
        o.drums(b, {'k': 'x...x...x...x...' if b < 12 else 'x..x..x.x..x....', 'c': '....x.......x...', 's': '................' if b < 12 else '....x..-....x..-', 'S': 'x.ox.ox.ox.ox.ox'[:16]}, kit)
        if b >= 4: line(o, 'bass', lambda n, d: pluck(n, d, 0.35, 0.9985, 0.05, body=False) + sub(n, d) * 0.5, b, [(a, n - 12, l) for a, n, l in q], 0.36)
        if b >= 12: line(o, 'harp', reed, b, [[(0.5, 69, 0.4), (1, 72, 0.9), (2.5, 74, 1.2)], [(0, 76, 0.4), (0.5, 74, 0.4), (1, 72, 0.4), (1.5, 69, 2.0)], [(1, 79, 0.9), (2, 76, 0.4), (2.5, 74, 1.2)], [(0, 72, 0.9), (1, 69, 0.4), (1.5, 67, 0.4), (2, 69, 1.8)]][b % 4], 0.22, 0.2, br=0.09)
    o.fx('harp', lambda x: np.tanh(x * 3) * 0.4); o.verb('harp', 0.25, 1.2, 4000); o.verb('drums', 0.15, 0.8, 5000); o.verb('gtr', 0.10, 0.9); return o.mix({}, 0.175, low=1.1)
@song
def slipway_3():                                                 # The Ferry's Late Again
    o = Song(164, 64, seed=9); R = [38, 45, 47, 43]; B = [47, 43, 38, 45]
    for b in range(64):
        s = (b // 16) % 4; br = s == 2; rt = (B if br else R)[b % 4]; half = br and b % 16 < 8
        o.drums(b, {'k': 'x.....x.x.....x.' if half else 'x...x...x.x.x...', 's': '........x.......' if half else ('..x...x...x...x.' if b % 8 != 7 else '..x...x.x.x.xxxx'), 'h': '................' if half else 'x.x.x.x.x.x.x.x.', 'R': 'x...x...x...x...' if half else '................', 'C': 'x...............' if b % 8 == 0 else '................'}, RK)
        if half: power(o, 'gtr', b, rt, 0, 3.8, 0.30)
        else: [power(o, 'gtr', b, rt, a * 0.5, 0.46, 0.25 if a % 4 else 0.29) for a in range(8)]
        line(o, 'bass', lambda n, d: amp(pluck(n, d, 0.6, 0.998, 0.03, body=False) * 0.7, 2.6, 3000) + sub(n, d, r=0.03) * 0.3, b, [(i * 0.5, rt - 12 + (12 if i == 7 else 0), 0.46) for i in range(8)], 0.30)
        if s in (1, 3): line(o, 'lead', lambda n, d: amp(pluck(n, d, 0.9, 0.999, 0.05, body=False), 5, 5600), b, [[(0, 74, 0.5), (0.5, 78, 0.5), (1, 81, 1.0), (2, 78, 1.0), (3, 74, 1)], [(0, 73, 0.5), (0.5, 76, 0.5), (1, 81, 1.0), (2, 76, 1.9)], [(0, 74, 0.5), (0.5, 78, 0.5), (1, 83, 1.0), (2, 81, 0.5), (2.5, 78, 1.4)], [(0, 79, 1.0), (1, 78, 0.5), (1.5, 76, 0.5), (2, 74, 1.9)]][b % 4], 0.17, 0.0)
    o.verb('drums', 0.12, 0.7, 7000); o.verb('lead', 0.2, 1.2); return o.mix({}, 0.19)
# ------------------------------------------------------------------------------------------ Kelp Sound: dub and afrobeat
def skank(o, bar, ch, beats, g=0.2, inst=None):
    for a in beats: chords(o, 'skank', inst or (lambda n, d: pluck(n, d, 0.7, 0.985, 0.03)), bar, ch, a, 0.16, g, 0.5, 0.004)
@song
def kelp_1():                                                    # Rope and Water
    o = Song(144, 56, seed=10); kit = dict(KIT, k=(kick(46, 0.42, 0.3, 1.8, 80), 1.15, 0), r=(rim(), 0.75, 0.0)); A = ([57, 60, 64], 33); D = ([57, 62, 65], 38); G = ([55, 59, 62], 31); prog = [A, A, D, D, A, A, G, A]
    bl = lambda n, d: sub(n, d, 0.01, 0.06, 0.12, 2.0, 0.8)
    for b in range(56):
        ch, ro = prog[b % 8]; drop = b % 16 >= 12 and b > 12; dub = 24 <= b < 32
        if not dub or b % 2 == 0: skank(o, b, ch, [1, 3] if not dub else [1], 0.26)
        if b >= 4 and not drop: o.drums(b, {'k': '........x.......', 'r': '........x.......' if b % 8 != 7 else '..x...x.x...x.x.', 'h': 'x..ox..ox..ox..o', 'O': '......o.........' if b % 4 == 3 else '................'}, kit)
        elif drop: o.drums(b, {'h': 'x..ox..ox..ox..o'}, kit)
        if b >= 4: line(o, 'bass', bl, b, [[(0, ro + 12, 0.9), (1.5, ro + 12, 0.4), (2, ro + 15, 0.9), (3, ro + 17, 0.45), (3.5, ro + 19, 0.45)], [(0, ro + 19, 0.9), (1, ro + 17, 0.9), (2, ro + 12, 1.8)]][b % 2], 0.50)
        chords(o, 'bub', lambda n, d: organ(n, d, (0, 4, 8, 2, 0, 0), click=0.3), b, ch, 0.5, 0.2, 0.07, 0.3) if b >= 8 else None; chords(o, 'bub', lambda n, d: organ(n, d, (0, 4, 8, 2, 0, 0), click=0.3), b, ch, 2.5, 0.2, 0.07, 0.3) if b >= 8 else None
        if b >= 16 and b % 16 < 8: line(o, 'mel', reed, b, [[(0, 76, 1.4), (1.5, 74, 0.45), (2, 72, 1.4)], [(0, 69, 2.8)], [(0, 74, 0.9), (1, 77, 0.9), (2, 76, 0.9), (3, 74, 0.9)], [(0, 72, 0.9), (1, 74, 2.4)], [(0, 76, 1.4), (1.5, 79, 0.45), (2, 81, 1.8)], [(0, 79, 0.9), (1, 76, 2.4)], [(0, 74, 0.9), (1, 71, 0.9), (2, 67, 1.4)], [(0, 69, 3.4)]][b % 8], 0.24, -0.1)
    o.echo('skank', 1.5, 0.55, 0.5, 2600, 350); o.verb('skank', 0.15, 1.6, 3800); o.echo('mel', 1.5, 0.5, 0.45, 2200, 300); o.verb('mel', 0.3, 2.0); o.verb('drums', 0.10, 1.2, 4500); return o.mix({'bass': 1.1}, 0.165, low=1.25)
@song
def kelp_2():                                                    # Market Day
    o = Song(108, 40, swing=0.12, seed=11); kit = dict(KIT, k=(kick(54, 0.26, 0.5, 1.8, 110), 1.0, 0), s=(snare(200, 0.18, 0.7, 1.0, 7000), 0.6, 0), a=(bell2(820, 0.06), 0.3, 0.45), A=(bell2(612, 0.07), 0.3, 0.45), g=(drum(196, 0.22, 0.2, 0.35), 0.5, -0.4), G=(drum(146, 0.28, 0.2, 0.3), 0.55, -0.4)); g1 = lambda n, d: pluck(n, d, 0.6, 0.990, 0.03, seed=2); g2 = lambda n, d: pluck(n, d, 0.5, 0.988, 0.03, seed=5)
    for b in range(40):
        full = b >= 4; o.drums(b, {'S': 'xooxooxoxooxooxo', 'a': 'x..x...x..x.....', 'A': '..............x.' if b % 2 else '............x...', 'g': '..x..x....x..x..' if full else '................', 'G': '.......x.......x' if full else '................', 'k': 'x..x..x...x..x..' if full else '................', 's': '....x..-.-..x.-.' if full else '................', 'O': '..x...x...x...x.' if b >= 8 else '................'}, kit)
        four = (b // 4) % 4 == 3; ro = 33 if four else 28
        line(o, 'bass', lambda n, d: pluck(n, d, 0.3, 0.998, 0.04, body=False) + sub(n, d, r=0.04) * 0.6, b, [(0, ro + 12, 0.4), (0.75, ro + 12, 0.2, 0.7), (1, ro + 15, 0.4), (1.75, ro + 17, 0.4), (2.5, ro + 19, 0.4), (3, ro + 17, 0.2, 0.8), (3.25, ro + 15, 0.4)], 0.40)
        line(o, 'g1', g1, b, [(i * 0.25, [64, 67, 71, 67, 69, 67, 64, 62][(i * 3 + (4 if four else 0)) % 8] + (2 if four and i % 5 == 0 else 0), 0.16, 0.9 if i % 3 == 0 else 0.6) for i in range(16) if i % 4 != 3], 0.17, -0.5); line(o, 'g2', g2, b, [(a, n + (2 if four else 0), 0.14) for a, n in [(0.5, 76), (0.75, 74), (1.5, 71), (2.25, 74), (2.5, 76), (3.5, 71)]], 0.18, 0.5)
        if b >= 8 and (b // 8) % 2 == 1: [line(o, 'horn', brass, b, [(a, n + p + (0 if not four else 2), l) for a, n, l in [[(0, 64, 0.3), (0.5, 67, 0.3), (1, 69, 0.9), (2.5, 71, 0.3), (3, 69, 0.8)], [(0.5, 67, 0.3), (1, 64, 1.4)]][b % 2]], 0.15, pn, v=0.9) for p, pn in ((0, -0.3), (7, 0.3), (12, 0.0))]
        if 24 <= b < 32: r = rng(b); line(o, 'keys', rhodes, b, [(i * 0.5 + r.choice([0, 0.25]), int(r.choice([71, 74, 76, 78, 79, 81, 83])), 0.4, r.uniform(0.6, 1)) for i in range(7) if r.random() < 0.8], 0.24, 0.1, v=0.9)
    o.verb('horn', 0.18, 1.2); o.verb('drums', 0.07, 0.7); o.echo('g2', 0.75, 0.3, 0.2); o.verb('keys', 0.2, 1.4) if 'keys' in o.bus else 0; return o.mix({}, 0.175, low=1.1)
@song
def kelp_3():                                                    # Slow Ferry Home
    o = Song(78, 28, seed=12); kit = dict(KIT, k=(kick(48, 0.36, 0.35, 1.8, 90), 1.1, 0), r=(rim(), 0.6, 0.0), s=(snare(210, 0.16, 0.7, 0.8, 6000), 0.7, 0)); C = [([60, 64, 67], 36), ([57, 60, 64], 33), ([57, 62, 65], 38), ([55, 59, 62], 31)]
    for b in range(28):
        ch, ro = C[b % 4]; skank(o, b, ch + [ch[0] + 12], [0.5, 1.5, 2.5, 3.5], 0.22); chords(o, 'bub', lambda n, d: organ(n, d, (0, 5, 8, 3, 0, 1), click=0.2), b, ch, 0, 3.8, 0.035, 0.4)
        if b >= 2: o.drums(b, {'k': '........x.......' if (b // 8) % 2 == 0 else 'x...x...x...x...', 'r': '........x.......', 'h': 'x.o.x.o.x.o.x.oo', 's': '..............-x' if b % 4 == 3 else '................'}, kit)
        line(o, 'bass', lambda n, d: sub(n, d, 0.01, 0.06, 0.12, 2, 0.8), b, [(0, ro, 0.9), (1, ro + 7, 0.45), (1.5, ro + 12, 0.45), (2, ro, 0.9), (3, ro + 4 if b % 4 in (0, 3) else ro + 3, 0.45), (3.5, ro + 7, 0.45)], 0.46)
        if b >= 8: line(o, 'lead', lambda n, d: organ(n, d, (0, 2, 8, 5, 3, 2)), b, [[(0, 79, 1.4), (1.5, 76, 0.45), (2, 72, 1.4)], [(0.5, 76, 0.45), (1, 74, 0.45), (1.5, 72, 2.2)], [(0, 74, 0.9), (1, 77, 0.9), (2, 81, 1.4), (3.5, 79, 0.4)], [(0, 79, 0.9), (1, 74, 0.9), (2, 71, 1.7)]][b % 4], 0.12, 0.2)
        if b >= 16: line(o, 'sing', flute, b, [[(0, 72, 3.4)], [(0, 72, 1.8), (2, 71, 1.7)], [(0, 69, 1.8), (2, 74, 1.7)], [(0, 71, 3.4)]][b % 4], 0.13, -0.25)
    o.echo('skank', 0.75, 0.45, 0.35); o.echo('lead', 0.75, 0.4, 0.3); o.verb('lead', 0.2, 1.6); o.verb('drums', 0.1, 1.0, 4500); o.verb('sing', 0.4, 2.2) if 'sing' in o.bus else 0; return o.mix({}, 0.16, low=1.2)
# ------------------------------------------------------------------------------------------ Lantern: late and quiet
bassu = lambda n, d: pluck(n, d, 0.18, 0.9988, 0.1, body=True) + sub(n, d, 0.01, 0.1, 0.1, 0.6, 0.3) * 0.25
@song
def lantern_1():                                                 # Closing Time, Officially
    o = Song(66, 28, swing=0.5, seed=13); kit = {'b': (lambda i: brush(0.26, i % 5), 0.6, 0.2), 'R': (ride(), 0.4, 0.35), 'k': (kick(48, 0.25, 0.1, 1.2, 50), 0.35, 0)}; C = [([56, 60, 63, 67], 29), ([56, 62, 67, 72], 34), ([55, 58, 62, 65], 27), ([52, 58, 63, 68], 36), ([56, 60, 63, 67], 29), ([53, 59, 62, 68], 31), ([55, 58, 63, 67], 36), ([54, 60, 64, 69], 33)]
    mel = [[(0, 79, 1.2), (1.5, 77, 0.4), (2, 75, 1.6)], [(0.5, 74, 0.4), (1, 75, 0.4), (1.5, 77, 0.4), (2, 74, 1.7)], [(0, 70, 1.4), (1.5, 74, 0.4), (2, 77, 1.7)], [(0.5, 76, 0.4), (1, 75, 0.4), (1.5, 73, 0.4), (2, 70, 1.6)], [(0, 72, 0.9), (1, 75, 0.4), (1.5, 79, 2.2)], [(0, 80, 0.9), (1, 77, 0.4), (1.5, 74, 0.9), (3, 71, 0.9)], [(0, 72, 1.9), (2.5, 67, 1.2)], [(0, 69, 0.9), (1, 72, 0.9), (2, 76, 1.8)]]
    for b in range(28):
        ch, ro = C[b % 8]; solo = 16 <= b < 24; chords(o, 'keys', piano, b, ch, 0, 1.6, 0.20, 0.3, 0.018, v=0.45); chords(o, 'keys', piano, b, ch[1:], 2.5, 1.2, 0.14, 0.3, 0.012, v=0.35)
        if b >= 2: o.drums(b, {'b': 'o.-.x.-.o.-.x.-.' if not solo else 'o.-.x.--o.-.x-o-', 'R': 'x...x..ox...x..o' if solo else 'x.......x.......', 'k': 'x.......-.......'}, kit)
        nx = C[(b + 1) % 8][1]; line(o, 'bass', bassu, b, [(0, ro + 12, 1.7), (2, ro + 19, 1.3), (3.5, nx + 11, 0.4, 0.7)] if not solo else [(0, ro + 12, 0.9), (1, ro + 16 if b % 8 in (1, 2, 5) else ro + 15, 0.9), (2, ro + 19, 0.9), (3, nx + 13, 0.9)], 0.40)
        if b >= 4 and not solo: line(o, 'mel', piano, b, mel[b % 8], 0.34, 0.1, v=0.7)
        if solo: r = rng(b + 4); S_ = [n for n in range(67, 88) if (n - ch[0]) % 12 in {(x - ch[0]) % 12 for x in ch} | {2, 9}]; k = r.integers(0, len(S_) - 5); line(o, 'mel', vibes, b, [(i * 0.5, S_[int(np.clip(k + [0, 1, 2, 4, 3, 2, 1, 2][i] * r.choice([1, 1, -1]), 0, len(S_) - 1))], 0.6, r.uniform(0.6, 1)) for i in range(8) if r.random() < 0.8], 0.30, -0.2)
    o.verb('keys', 0.22, 1.8, 4500); o.verb('mel', 0.28, 2.0, 5000); o.verb('drums', 0.12, 1.0); return o.mix({}, 0.13)
@song
def lantern_2():                                                 # Fog on the Line
    o = Song(56, 24, seed=14); C = [[49, 56, 60, 63, 68], [48, 55, 60, 63, 68], [46, 53, 60, 61, 65], [42, 54, 58, 61, 65]]; r = rng(3)
    for b in range(24):
        ch = C[(b // 2) % 4]
        if b % 2 == 0: chords(o, 'pad', lambda n, d: saws(n, d, 620, voices=5, det=18, a=2.4, dec=6, s=0.9, r=2.6), b, ch, 0, 7.4, 0.12, 0.6); line(o, 'low', sub, b, [(0, ch[0] - 12, 7.0)], 0.20, a=0.8, r=1.5, grit=0.1)
        if b >= 2:
            for i in range(5):
                if r.random() < 0.72: o.put('bells', vibes(int(r.choice(ch[1:])) + 12 * int(r.choice([1, 1, 2])), 2.2), o.at(b, i * 0.75 + r.choice([0, 0.25])), r.uniform(0.08, 0.2), r.uniform(-0.6, 0.6))
        if b >= 8 and b % 4 in (0, 2): line(o, 'cry', lambda n, d: pluck(n, d, 0.35, 0.9992, 1.0), b, [(0.5, ch[3] + 12, 1.4), (2, ch[4] + 12, 1.9)] if b % 4 == 0 else [(1, ch[4] + 12, 0.9), (2, ch[2] + 12, 1.9)], 0.24, 0.3)
    n = o.L; w = filt(nz(min(n, SR * 11), 5)[np.arange(n) % (SR * 11)], 250, 900) * (0.5 + 0.5 * np.sin(2 * pi * np.arange(n) / SR / 9.0)); o.put('sea', w, 0, 0.05); o.verb('pad', 0.5, 4.5, 3500); o.echo('bells', 1.5, 0.6, 0.5, 4000, 400); o.verb('bells', 0.6, 4.0, 6000); o.verb('cry', 0.6, 3.6, 4500); return o.mix({}, 0.12, 4.0)
@song
def lantern_3():                                                 # Last Tram, Take Your Time
    o = Song(96, 48, beats=3, seed=15); kit = {'b': (lambda i: brush(0.2, i % 5), 0.6, 0.2), 'R': (ride(), 0.35, 0.35)}; C = [([58, 62, 65, 69], 31), ([58, 64, 69, 74], 36), ([57, 60, 64, 67], 29), ([57, 62, 65, 70], 34), ([55, 58, 62, 64], 28), ([55, 61, 64, 70], 33), ([57, 60, 65, 69], 38), ([57, 60, 66, 69], 38)]
    mel = [[(0, 74, 1.9), (2, 77, 0.9)], [(0, 76, 0.9), (1, 74, 0.9), (2, 70, 0.9)], [(0, 72, 2.8)], [(0, 70, 0.9), (1, 74, 1.8)], [(0, 71 + 5, 1.9), (2, 74, 0.9)], [(0, 73, 0.9), (1, 70, 0.9), (2, 67, 0.9)], [(0, 69, 2.8)], [(1, 72, 0.9), (2, 74, 0.9)]]
    for b in range(48):
        ch, ro = C[b % 8]; sec = b // 16; chords(o, 'keys', piano, b, ch, 1, 0.7, 0.15, 0.3, 0.01, v=0.4); chords(o, 'keys', piano, b, ch[1:], 2, 0.7, 0.12, 0.3, 0.01, v=0.3)
        line(o, 'bass', bassu, b, [(0, ro + 12, 1.6), (2, ro + 19, 0.8, 0.8)], 0.40)
        if b >= 4: o.drums(b, {'b': 'o...x.-.x.-.', 'R': 'x.......-...' if sec < 2 else 'x...x..ox...'}, kit)
        if b >= 8 and sec != 1: line(o, 'mel', piano if sec == 0 else vibes, b, mel[b % 8], 0.32, 0.1)
        if sec == 1: line(o, 'mel', reed, b, [(a, n - 12 if n > 76 else n, l) for a, n, l in mel[(b * 3 + 1) % 8 if b % 2 else b % 8]] if b % 4 != 3 else [(0, ch[2] + 12, 2.4)], 0.22, -0.15, br=0.1)
    o.verb('keys', 0.22, 1.8, 4500); o.verb('mel', 0.3, 2.1, 5000); o.verb('drums', 0.12, 1.0); return o.mix({}, 0.13)
# ------------------------------------------------------------------------------------------ title and chases
@song
def theme():                                                     # Saltline
    o = Song(80, 32, seed=16); C = [([50, 57, 62, 65], 38), ([48, 57, 60, 65], 29), ([46, 53, 58, 65], 34), ([48, 55, 60, 64], 36)]; g = lambda n, d: pluck(n, d, 0.42, 0.9985, 0.5) * (0.65 + 0.35 * np.sin(2 * pi * 5.3 * tt(d + 0.5))); M = [[(0, 69, 1.4), (1.5, 74, 0.45), (2, 77, 1.9)], [(0, 76, 0.9), (1, 72, 0.9), (2, 69, 1.9)], [(0, 70, 1.4), (1.5, 74, 0.45), (2, 77, 0.9), (3, 81, 0.9)], [(0, 79, 1.4), (1.5, 76, 0.45), (2, 72, 1.9)]]; kit = {'k': (kick(42, 0.7, 0.3, 2.4, 80), 1.1, 0), 'T': (drum(74, 0.7, 0.4, 0.4), 0.9, 0.25), 't': (drum(98, 0.5, 0.4, 0.4), 0.7, -0.25), 'S': (lambda i: shaker(0.05, i % 6), 0.3, -0.3), 'C': (crash(), 0.5, 0)}
    for b in range(32):
        ch, ro = C[(b // 2) % 4]; big = 16 <= b < 30
        if b % 2 == 0: chords(o, 'pad', lambda n, d: saws(n, d, 800 if not big else 1500, voices=5, det=15, a=0.6, dec=4, s=0.9, r=1.2), b, ch, 0, 7.6, 0.10, 0.6)
        line(o, 'pulse', lambda n, d: saws(n, d, 360 + 260 * (b % 8) / 8 + (300 if big else 0), a=0.004, dec=0.14, s=0.3, r=0.05, envk=1.0, envd=0.06)[:, 0] + sub(n, d) * 0.5, b, [(i * 0.5, ro if i % 4 != 3 else ro + 12, 0.4, 1.0 if i % 2 == 0 else 0.7) for i in range(8)], 0.26 if b >= 4 else 0.13)
        if b >= 8: line(o, 'gtr', g, b, M[(b // 2) % 4] if b % 2 == 0 else [(0.5, M[(b // 2) % 4][-1][1] - 12, 2.8, 0.6)], 0.40, 0.2)
        if big: line(o, 'str', lambda n, d: saws(n, d, 2600, voices=5, det=12, a=0.18, dec=3, s=0.9, r=0.5), b, [(a, n + 12, l) for a, n, l in M[(b // 2) % 4]] if b % 2 == 0 else [(0, M[(b // 2) % 4][-1][1] + 12, 3.0, 0.7)], 0.09)
        o.drums(b, {'k': 'x.......x..x....' if big else ('x...............' if b >= 8 else '................'), 'T': '......x.......x.' if big else '................', 't': '..............xx' if big and b % 4 == 3 else '................', 'S': 'x-o-x-o-x-o-x-o-' if b >= 12 and b < 30 else '................', 'C': 'x...............' if b in (16, 24) else '................'}, kit)
    o.verb('gtr', 0.5, 3.0, 4500); o.echo('gtr', 0.75, 0.4, 0.25); o.verb('pad', 0.35, 3.0); o.verb('drums', 0.3, 2.2, 3500); o.verb('str', 0.45, 2.8); return o.mix({}, 0.15, 3.0, low=1.1)
@song
def chase():                                                     # Lights in the Mirror
    o = Song(142, 40, seed=17); kit = dict(HK, T=(drum(82, 0.4, 0.5, 0.5), 0.9, 0.3), t=(drum(110, 0.32, 0.5, 0.5), 0.8, -0.3), s=(snare(180, 0.26, 1.1, 1.3, 8500), 0.95, 0)); ro = [38, 38, 41, 36]
    for b in range(40):
        r = ro[(b // 2) % 4]; hot = b >= 16; o.drums(b, {'k': 'x..x..x.x..x..x.' if b >= 4 else 'x.......x.......', 's': '....x.......x...' if b >= 8 else '................', 'T': 'x..x..x...x..x..', 't': '.x..x..x.x..x.xx' if b % 4 == 3 else '..x....x....x...', 'h': 'x-o-x-o-x-o-x-o-' if b >= 4 else '................', 'C': 'x...............' if b % 16 == 0 else '................'}, kit)
        line(o, 'bass', lambda n, d: np.tanh(saws(n, d, 620 + 500 * (b % 8) / 8, q=1.2, a=0.002, dec=0.1, s=0.4, r=0.03, envk=1.2, envd=0.05)[:, 0] * 2.4) * 0.5 + sub(n, d, r=0.03) * 0.4, b, [(i * 0.25, r + (12 if i % 8 == 6 else 0) + (1 if i % 16 == 15 else 0), 0.2, 1.0 if i % 4 == 0 else 0.7) for i in range(16)], 0.34)
        if b % 2 == 0: chords(o, 'stab', lambda n, d: saws(n, d, 2200, voices=4, det=18, a=0.004, dec=0.25, s=0.3, r=0.25, envk=1.4, envd=0.12), b, [r + 24, r + 27, r + 31, r + 36], 0, 0.5, 0.13)
        if hot: power(o, 'gtr', b, r, 0, 1.4, 0.22); power(o, 'gtr', b, r, 1.5, 0.45, 0.22); power(o, 'gtr', b, r + (3 if b % 4 == 1 else 0), 2, 1.8, 0.22)
        if hot and b % 8 >= 4: line(o, 'lead', lambda n, d: saws(n, d, 3000, voices=3, det=14, a=0.005, dec=0.3, s=0.7, r=0.1), b, [[(0, 74, 0.7), (0.75, 77, 0.7), (1.5, 81, 1.4), (3, 80, 0.9)], [(0, 81, 0.7), (0.75, 77, 0.7), (1.5, 74, 2.2)]][b % 2], 0.13)
    o.duck('bass', 0.4, 0.06); o.duck('gtr', 0.25, 0.08); o.echo('stab', 0.75, 0.5, 0.4); o.verb('drums', 0.1, 0.8); o.echo('lead', 0.5, 0.4, 0.3); return o.mix({}, 0.185)
def make(n):
    try: return _make(n)
    except Exception as e: import traceback; return n, 0, 0, 0, 0, 0, traceback.format_exc()[-700:]
def _make(n):
    t = time.time(); x = SONGS[n](); assert np.isfinite(x).all(), n; sf.write('/tmp/_%s.wav' % n, x.astype(np.float32), SR); w = sf.SoundFile(OUT + n + '.ogg', 'w', SR, 2, format='OGG', subtype='VORBIS', compression_level=0.72)
    for i in range(0, len(x), 65536): w.write(x[i:i + 65536].astype(np.float32))
    w.close(); os.remove('/tmp/_%s.wav' % n); return n, len(x) / SR, os.path.getsize(OUT + n + '.ogg') / 1e6, float(np.sqrt((x ** 2).mean())), float(np.abs(x).max()), time.time() - t
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); L = sys.argv[1:] or list(SONGS)
    with Pool(2) as p:
        for r in p.imap_unordered(make, L): print('%-11s %5.1f s  %.2f MB  rms %.3f  peak %.2f  took %.0f s' % r[:6], *r[6:], flush=True)
