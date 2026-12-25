"""Records every spoken line of the game with the open Kokoro-82M voice model (Apache-2.0), offline, acted out by acting.py with the feelings of feel.py;
the ear (ear.py) picks the best of several takes. Cries, grunts and screams are recordings of real people (cries.py, CC0).
Usage: voices.py make [story|radio|street]   (cached, can be stopped and continued)
       voices.py pack                         -> game/audio/voice/*.bin + index.json"""
import sys, os, json, hashlib, re, time, io
import numpy as np, soundfile as sf; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import feel
from scipy.signal import resample_poly, butter, sosfilt
R = '/home/user/saltline/'; G = R + 'game/'; C = R + 'build/voice/'; OUT = G + 'audio/voice/'; SR = 24000
# voice: {style vectors to blend}, speaking speed, pitch
V = {
 'jude': ({'am_michael': .75, 'am_fenrir': .25}, 1.04, 0.975), 'wren': ({'af_sarah': .6, 'af_heart': .4}, 1.05, 0.985),
 'abena': ({'af_kore': .55, 'bf_emma': .45}, 0.98, 0.93), 'tully': ({'am_puck': .8, 'am_liam': .2}, 1.12, 1.035), 'nadia': ({'bf_emma': 1.0}, 1.0, 1.0),
 'haran': ({'bf_isabella': .6, 'af_nova': .4}, 1.0, 0.935), 'pell': ({'bm_george': 1.0}, 0.95, 0.95), 'crow': ({'am_onyx': .6, 'am_fenrir': .4}, 1.02, 0.90),
 'mama': ({'af_aoede': .5, 'bf_isabella': .5}, 0.93, 0.90), 'tallya': ({'am_echo': .5, 'am_fenrir': .5}, 1.05, 0.93), 'tallyb': ({'am_onyx': .4, 'am_eric': .6}, 1.06, 0.96),
 'ma': ({'am_michael': .4, 'am_eric': .6}, 1.06, 1.0), 'mb': ({'am_puck': .5, 'am_adam': .5}, 1.08, 1.03), 'mc': ({'bm_fable': .6, 'am_liam': .4}, 1.04, 0.97),
 'fa': ({'af_nova': .5, 'af_sarah': .5}, 1.08, 1.02), 'fb': ({'af_kore': .4, 'af_aoede': .6}, 1.05, 0.99), 'fc': ({'bf_emma': .4, 'af_bella': .6}, 1.07, 1.03),
 'oldm': ({'bm_george': .4, 'bm_lewis': .6}, 0.94, 0.93), 'oldf': ({'bf_isabella': .6, 'bf_lily': .4}, 0.93, 0.95), 'copm': ({'am_fenrir': .6, 'am_michael': .4}, 1.1, 0.95), 'copf': ({'af_kore': .5, 'bf_isabella': .5}, 1.1, 0.98),
 'ganga': ({'am_echo': .4, 'am_fenrir': .6}, 1.08, 0.94), 'gangb': ({'am_onyx': .6, 'am_puck': .4}, 1.1, 0.96), 'gangf': ({'af_nicole': .15, 'af_sarah': .85}, 1.08, 0.97),
 'moss': ({'am_puck': .3, 'am_santa': .1, 'am_eric': .6}, 1.02, 0.94), 'barge': ({'bm_lewis': .5, 'bm_daniel': .5}, 0.95, 0.88), 'bea': ({'af_bella': .5, 'af_aoede': .5}, 0.97, 0.92), 'ilva': ({'af_nicole': .7, 'bf_lily': .3}, 0.95, 0.98),
 'ad1': ({'am_adam': .4, 'am_michael': .6}, 1.1, 1.0), 'ad2': ({'bm_daniel': 1.0}, 1.12, 1.03), 'ad3': ({'af_heart': 1.0}, 1.06, 1.0), 'ad4': ({'bf_alice': .5, 'bf_emma': .5}, 1.06, 1.02), 'ad5': ({'bm_george': .7, 'bm_daniel': .3}, 0.98, 0.92),
}
MALE = {'jude', 'tully', 'pell', 'crow', 'tallya', 'tallyb', 'ma', 'mb', 'mc', 'oldm', 'copm', 'ganga', 'gangb', 'moss', 'barge', 'ad1', 'ad2', 'ad5'}
CRY = dict(tully='mb', abena='fb', tallya='ganga', tallyb='gangb', crow='gangb', pell='oldm', nadia='fc', haran='copf', mama='oldf')       # who lends the cries to the others
def jobs(what):
    """-> list of (clip name, pack, voice, text, feeling)"""
    J = []
    if what in ('story', 'all'):
        d = json.load(open(G + 'missions/script.json'))
        for k, L in d.items():
            for i, (s, t) in enumerate(L):
                need = s in ('lead', 'sib') or '{' in t; pk = 'story_' + (re.match(r'm\d', k).group(0) if re.match(r'm\d_', k) else 'misc')
                for suf, lead, sib in ((('_j', 'jude', 'wren'), ('_w', 'wren', 'jude')) if need else (('', '', ''),)):
                    v = {'lead': lead, 'sib': sib}.get(s, s); x = t.replace('{lead}', lead.capitalize()).replace('{sib}', sib.capitalize()); J.append(('%s_%d%s' % (k, i, suf), pk, v, x, feel.story(k, i)))
    if what in ('radio', 'all'):
        d = json.load(open(G + 'audio/radio.json')); src = open(G + 'core/econ.gd').read(); a = src.index('const NEWS'); news = re.findall(r'\["([^"]{20,})", "(?:\w+)", [\d.]+, \d\]', src[a:a + 4000]); assert len(news) == 15, len(news); d['news'] = [['nadia', t] for t in news]
        for k, L in d.items():
            for i, (v, t) in enumerate(L): J.append(('%s_%d' % (k, i), 'radio', v, t, feel.radio(k, v)))
    if what in ('street', 'all'):
        d = json.load(open(G + 'people/lines.json')); who = {'civ': ['ma', 'mb', 'mc', 'fa', 'fb', 'fc', 'oldm', 'oldf'], 'cop': ['copm', 'copf'], 'gang': ['ganga', 'gangb'], 'ally': ['abena', 'tully'], 'shop': ['fa', 'mb'], 'hero': ['jude', 'wren']}
        for g, vs in who.items():
            for v in vs:
                for k, L in d[g].items():
                    for i, t in enumerate(L): J.append(('%s_%s_%s_%d' % (v, g, k, i), 'v_' + v, v, t, feel.street(g, k, i, t)))
    return J
def mood(j): return feel.M[j[4]][0 if j[2] in MALE else 1]
def key(j): return hashlib.md5(json.dumps([V[j[2]], j[3], j[4], mood(j), 6], sort_keys=True).encode()).hexdigest()[:20]
def say(t): return t.replace('...', '…').replace('Er,', 'Uh,').replace('Er.', 'Uh.').replace('setts', 'cobbles')
def polish(a, m):
    loud = m in feel.LOUD; soft = m in feel.QUIET; a = a.astype(np.float64); e = np.convolve(np.abs(a), np.ones(480) / 480, 'same'); on = np.nonzero(e > max(e.max() * 0.018, 1e-4))[0]
    if len(on): a = a[max(on[0] - 700, 0):on[-1] + 2200]
    a = sosfilt(butter(2, 75, 'highpass', fs=SR, output='sos'), a); p = np.sqrt(np.convolve(a * a, np.ones(720) / 720, 'same') + 1e-9); ref = np.percentile(p, 88); a = a * (np.maximum(p, ref * 0.2) / ref) ** (-0.34 if loud else -0.24)          # evens out the level
    a = a / (np.percentile(np.sqrt(np.convolve(a * a, np.ones(2400) / 2400, 'same')), 85) + 1e-9) * (0.21 if loud else (0.125 if soft else 0.165)); a = np.tanh(a * (1.7 if loud else 1.05)) / (1.4 if loud else 1.0)
    n = 160; a[:n] *= np.linspace(0, 1, n); m = min(1200, len(a) // 4); a[-m:] *= np.linspace(1, 0, m) ** 1.5; return a.astype(np.float32)
AH = re.compile(r"^(?:A+r?g+h+|A+h+|Argh|Ow+|Ugh)(?:[!,.]|\.\.\.|…)+\s*")
_c = {}
MANY = set('AXPFBOSHGU')
def take(j, takes=0):
    """speaks one line several times and keeps what the ear likes best -> (samples, score, words missed)"""
    import acting, ear
    c, pk, v, t, m = j; mix, spd, pit = V[v]; kw = dict(mood(j)); kw['pit'] = kw.get('pit', 1.0) * pit; kw['rate'] = kw.get('rate', 1.0) * spd; lang = 'en-gb' if max(mix, key=mix.get)[0] == 'b' else 'en-us'; h0 = int(hashlib.md5(c.encode()).hexdigest()[:8], 16); x = t; cry = None
    q = AH.match(t)
    if q and m in 'OAKPX' and len(t) - q.end() > 3:
        import cries
        if not _c: _c.update(cries.cries())
        k = 'ow' if m in 'OAPX' else 'ugh'; cry = _c['%s_%s_%d' % (CRY.get(v, v), k, h0 % cries.N[k])]; x = t[q.end():]
    best = None; tx = say(x); takes = takes or (3 if m in MANY else 2)
    for n in range(takes):
        r = np.random.default_rng(h0 + n); k = dict(kw)
        if n:
            for a, w in (('st', .8), ('rng', .16), ('acc', .5), ('acc_len', .06), ('fin', .8), ('rate', .05), ('sty', .12)): k[a] = k.get(a, dict(acc=0, acc_len=1, st=0, rng=1, fin=0, rate=1, sty=1)[a]) + r.normal(0, w)
        y = acting.act(tx, mix, lang, seed=h0 % 9973 + n, **k); h = ear.hear(y / (np.abs(y).max() + 1e-9) * .6, SR); mi = ear.miss(tx, h['text']); s = sum(h['emo'].get(a, 0) * w for a, w in feel.WANT[m].items()) - 3.0 * max(mi - .05, 0)
        if best is None or s > best[1]: best = (y, s, mi)
        if s > .5 or m not in MANY and mi < .08: break
    a = polish(best[0], m)
    if cry is not None: g = int(SR * .07); a = np.concatenate([cry * 1.05, np.zeros(g, np.float32), a])
    return a, best[1], best[2]
def _one(j):
    f = C + key(j) + '.flac'
    if os.path.exists(f): return None
    a, s, mi = take(j); sf.write(f + '.tmp', a, SR, format='FLAC', subtype='PCM_16'); os.replace(f + '.tmp', f); return j[0], j[4], round(float(s), 2), round(float(mi), 2), len(a) / SR
def make(what):
    from concurrent.futures import ProcessPoolExecutor
    os.environ.setdefault('THREADS', '1'); os.environ.setdefault('EAR', '1'); J = [j for j in jobs(what) if not os.path.exists(C + key(j) + '.flac')]; seen = set(); J = [j for j in J if not (key(j) in seen or seen.add(key(j)))]; print(what, 'to do', len(J), flush=True); t0 = time.time(); tot = 0; n = 0; log = open(C + 'takes.log', 'a')
    if int(os.environ.get('MAX', '0')): J = J[::max(len(J) // int(os.environ['MAX']), 1)]
    with ProcessPoolExecutor(int(os.environ.get('JOBS', '3'))) as ex:
        for q in ex.map(_one, J, chunksize=4):
            n += 1
            if q: tot += q[4]; log.write(json.dumps(q) + '\n'); log.flush()
            if n % 100 == 0: print(n, 'of', len(J), 'speech %.0f s' % tot, 'took %.0f s' % (time.time() - t0), flush=True)
    print(what, 'finished', len(J), 'speech %.0f s' % tot, 'took %.0f s' % (time.time() - t0), flush=True)
def pack():
    import cries; os.makedirs(OUT, exist_ok=True); ix = {}; B = {}; miss = 0; secs = 0; A = []
    for j in jobs('all'):
        f = C + key(j) + '.flac'
        if not os.path.exists(f): miss += 1; continue
        A.append((j[0], j[1], f, 2 if j[4] in feel.LOUD else (0 if j[4] in feel.QUIET else 1)))
    for n, y in cries.cries().items(): v, k, _ = n.split('_'); A.append((n, 'v_' + v, y, 2 if k in ('yell', 'ow', 'die') else 1))
    for name, pk, f, far in A:
        a = sf.read(f, dtype='float32')[0] if isinstance(f, str) else f; j = (name, pk); q = io.BytesIO(); sf.write(q, a, SR, format='OGG', subtype='VORBIS', compression_level=0.72 if not j[1].startswith('story') else 0.62); b = q.getvalue(); buf = B.setdefault(j[1], bytearray())
        w = SR // 20; n = len(a) // w + 1; e = np.array([np.sqrt(np.mean(a[i * w:(i + 1) * w] ** 2)) if len(a[i * w:(i + 1) * w]) else 0 for i in range(n)]); env = ''.join(str(int(min(9, x * 34))) for x in e)
        ix[j[0]] = [j[1], len(buf), len(b), round(len(a) / SR, 2), env, far]; buf += b; secs += len(a) / SR
    for f in os.listdir(OUT): os.remove(OUT + f)
    for k, b in B.items(): open(OUT + k + '.bin', 'wb').write(b)
    json.dump(ix, open(OUT + 'index.json', 'w'), separators=(',', ':')); print('clips', len(ix), 'missing', miss, 'minutes %.1f' % (secs / 60), 'MB %.1f' % (sum(map(len, B.values())) / 1e6))
if __name__ == '__main__':
    os.makedirs(C, exist_ok=True)
    if sys.argv[1] == 'make':
        for w in sys.argv[2:] or ['story', 'radio', 'street']: make(w)
    elif sys.argv[1] == 'count':
        for w in ('story', 'radio', 'street'): J = jobs(w); print(w, len(J), 'clips', len(set(map(key, J))), 'different', sum(len(j[3]) for j in J), 'letters', 'still to record', len({key(j) for j in J if not os.path.exists(C + key(j) + '.flac')}))
    else: pack()
