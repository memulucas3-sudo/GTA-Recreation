"""Port Maren's people: heads, hair, clothes and shoes. `python3 people.py head jude` builds one part."""
from heads import *
HEADS = dict(
    jude=dict(sex=1, age=0.53, race=(0.10, 0.08, 0.82), det={'nose/nose-hump-incr': 0.35, 'nose/nose-width2-incr': 0.2, 'chin/chin-width-incr': 0.35, 'chin/chin-prominent-incr': 0.3, 'cheek/*-cheek-bones-incr': 0.45, 'cheek/*-cheek-volume-decr': 0.35, 'eyes/*-eye-height2-decr': 0.35, 'head/head-rectangular': 0.35, 'mouth/mouth-scale-horiz-incr': 0.15, 'eyebrows/eyebrows-trans-down': 0.35, 'mouth/mouth-angles-up': 0.45, 'mouth/mouth-upperlip-height-incr': 0.2, 'mouth/mouth-lowerlip-height-incr': 0.15}, stubble=0.85, brow=1.25, iris=(0.12, 0.20, 0.24), scar=[((0.030, 0.026, 0.02), (0.040, 0.010, 0.02))], hair_h=0.060),
    wren=dict(sex=0, age=0.52, race=(0.12, 0.10, 0.78), det={'nose/nose-hump-incr': 0.2, 'nose/nose-scale-vert-decr': 0.2, 'cheek/*-cheek-bones-incr': 0.5, 'chin/chin-prominent-incr': 0.2, 'chin/chin-width-decr': 0.15, 'eyes/*-eye-scale-incr': 0.25, 'mouth/mouth-upperlip-volume-incr': 0.3, 'mouth/mouth-lowerlip-volume-incr': 0.3, 'head/head-oval': 0.4, 'mouth/mouth-angles-up': 0.5, 'eyes/*-eye-height2-decr': 0.2}, brow=1.2, iris=(0.13, 0.21, 0.24), freckles=0.8, makeup=0.35, hair_h=0.058),
)
if __name__ == '__main__':
    import time
    for n in sys.argv[2:]:
        t = time.time(); d = dict(HEADS[n]); V, L, A, B, fit = head(n, d.pop('sex'), d.pop('age'), d.pop('race'), d.pop('det'), **d); write_part('head_' + n, L, A, B, dict(kind='head', sex=HEADS[n]['sex'], fit=fit)); print(n, [len(s['body']['I']) for s in L], round(time.time() - t, 1), 's')
