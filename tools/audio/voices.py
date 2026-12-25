"""Records every spoken line of the game with the open Kokoro-82M voice model (Apache-2.0), offline.
Usage: voices.py make [story|radio|street]   (cached, can be stopped and continued)
       voices.py pack                         -> game/audio/voice/*.bin + index.json"""
import sys, os, json, hashlib, re, time, io
import numpy as np, soundfile as sf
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
SHOUT = {'scream', 'help', 'pain', 'angry', 'freeze', 'shoot', 'chase', 'taunt', 'carjack', 'nearmiss', 'crash', 'road', 'arrest', 'insult_fight', 'horn', 'taxi_hit', 'taxi_fast', 'gunseen', 'robbed', 'jack', 'kill', 'hurt', 'shot'}
LOUD = {'m1_fight', 'm3_alarm', 'm3_out', 'm2_chase', 'm4_near', 'm4_far', 'm5_start', 'm5_mid', 'm5_last', 'm6_crow', 'm7_police', 'm8_race', 'm8_in', 'm9_gate', 'm9_deck', 'm9_crow', 'job_race', 'lead_hurt', 'lead_cops'}
GRUNT = ["Ugh!", "Agh!", "Oof!", "Ah!", "Hngh!"]
def jobs(what):
    """-> list of (clip name, pack, voice, text, shout)"""
    J = []
    if what in ('story', 'all'):
        d = json.load(open(G + 'missions/script.json'))
        for k, L in d.items():
            for i, (s, t) in enumerate(L):
                need = s in ('lead', 'sib') or '{' in t; pk = 'story_' + (re.match(r'm\d', k).group(0) if re.match(r'm\d_', k) else 'misc')
                for suf, lead, sib in ((('_j', 'jude', 'wren'), ('_w', 'wren', 'jude')) if need else (('', '', ''),)):
                    v = {'lead': lead, 'sib': sib}.get(s, s); x = t.replace('{lead}', lead.capitalize()).replace('{sib}', sib.capitalize()); J.append(('%s_%d%s' % (k, i, suf), pk, v, x, k in LOUD and s != 'nadia'))
        for v in ('jude', 'wren'):
            for i, t in enumerate(GRUNT): J.append(('%s_grunt_%d' % (v, i), 'story_misc', v, t, True))
    if what in ('radio', 'all'):
        d = json.load(open(G + 'audio/radio.json')); src = open(G + 'core/econ.gd').read(); a = src.index('const NEWS'); news = re.findall(r'\["([^"]{20,})", "(?:\w+)", [\d.]+, \d\]', src[a:a + 4000]); assert len(news) == 15, len(news); d['news'] = [['nadia', t] for t in news]
        for k, L in d.items():
            for i, (v, t) in enumerate(L): J.append(('%s_%d' % (k, i), 'radio', v, t, False))
    if what in ('street', 'all'):
        d = json.load(open(G + 'people/lines.json')); who = {'civ': ['ma', 'mb', 'mc', 'fa', 'fb', 'fc', 'oldm', 'oldf'], 'cop': ['copm', 'copf'], 'gang': ['ganga', 'gangb'], 'ally': ['abena', 'tully'], 'shop': ['fa', 'mb'], 'hero': ['jude', 'wren']}
        for g, vs in who.items():
            for v in vs:
                for k, L in d[g].items():
                    for i, t in enumerate(L): J.append(('%s_%s_%s_%d' % (v, g, k, i), 'v_' + v, v, t, k in SHOUT))
        for v in ('ma', 'mb', 'mc', 'fa', 'fb', 'fc', 'oldm', 'oldf', 'copm', 'copf', 'ganga', 'gangb'):
            for i, t in enumerate(GRUNT[:4]): J.append(('%s_grunt_%d' % (v, i), 'v_' + v, v, t, True))
    return J
def key(j): return hashlib.md5(json.dumps([V[j[2]], j[3], j[4], 3], sort_keys=True).encode()).hexdigest()[:20]
def say(t): return t.replace('...', '…').replace('Er,', 'Uh,').replace('Er.', 'Uh.').replace('setts', 'cobbles')
def polish(a, shout):
    a = a.astype(np.float64); e = np.convolve(np.abs(a), np.ones(480) / 480, 'same'); on = np.nonzero(e > max(e.max() * 0.018, 1e-4))[0]
    if len(on): a = a[max(on[0] - 700, 0):on[-1] + 2200]
    a = sosfilt(butter(2, 75, 'highpass', fs=SR, output='sos'), a)
    if shout:
        b = sosfilt(butter(1, [1400, 5200], 'bandpass', fs=SR, output='sos'), a); a = a + b * 0.9
    p = np.sqrt(np.convolve(a * a, np.ones(720) / 720, 'same') + 1e-9); ref = np.percentile(p, 88); g = (np.maximum(p, ref * 0.2) / ref) ** (-0.42 if shout else -0.28); a = a * g          # evens out the level
    a = a / (np.percentile(np.sqrt(np.convolve(a * a, np.ones(2400) / 2400, 'same')), 85) + 1e-9) * (0.20 if shout else 0.165)
    if shout: a = np.tanh(a * 1.9) / 1.5
    a = np.tanh(a * 1.05); n = 160; a[:n] *= np.linspace(0, 1, n); m = min(1200, len(a) // 4); a[-m:] *= np.linspace(1, 0, m) ** 1.5; return a.astype(np.float32)
def make(what):
    import onnxruntime as ort; from kokoro_onnx import Kokoro
    o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('THREADS', '3')); o.inter_op_num_threads = 1
    k = Kokoro.from_session(ort.InferenceSession('/opt/src/kokoro/kokoro-v1.0.onnx', o, providers=['CPUExecutionProvider']), '/opt/src/kokoro/voices-v1.0.bin'); st = {}
    J = [j for j in jobs(what) if not os.path.exists(C + key(j) + '.flac')]; print(what, 'to do', len(J), flush=True); t0 = time.time(); tot = 0
    for n, j in enumerate(J):
        f = C + key(j) + '.flac'
        if os.path.exists(f): continue
        mix, spd, pit = V[j[2]]
        if j[2] not in st: st[j[2]] = sum(k.get_voice_style(v) * w for v, w in mix.items()).astype(np.float32)
        p = pit * (1.055 if j[4] else 1.0); s = spd * (1.08 if j[4] else 1.0); lang = 'en-gb' if max(mix, key=mix.get)[0] == 'b' else 'en-us'
        a, sr = k.create(say(j[3]), voice=st[j[2]], speed=float(np.clip(s / p, 0.6, 1.8)), lang=lang)
        if abs(p - 1) > 0.004: a = resample_poly(a, 1000, int(round(1000 * p)))
        a = polish(a, j[4]); sf.write(f, a, SR, subtype='PCM_16'); tot += len(a) / SR
        if n % 50 == 49: print(n + 1, 'of', len(J), 'speech %.0f s' % tot, 'took %.0f s' % (time.time() - t0), flush=True)
    print(what, 'finished', len(J), 'speech %.0f s' % tot, 'took %.0f s' % (time.time() - t0), flush=True)
def pack():
    os.makedirs(OUT, exist_ok=True); ix = {}; B = {}; miss = 0; secs = 0
    for j in jobs('all'):
        f = C + key(j) + '.flac'
        if not os.path.exists(f): miss += 1; continue
        a, _ = sf.read(f, dtype='float32'); q = io.BytesIO(); sf.write(q, a, SR, format='OGG', subtype='VORBIS', compression_level=0.72 if not j[1].startswith('story') else 0.62); b = q.getvalue(); buf = B.setdefault(j[1], bytearray())
        w = SR // 20; n = len(a) // w + 1; e = np.array([np.sqrt(np.mean(a[i * w:(i + 1) * w] ** 2)) if len(a[i * w:(i + 1) * w]) else 0 for i in range(n)]); env = ''.join(str(int(min(9, x * 34))) for x in e)
        ix[j[0]] = [j[1], len(buf), len(b), round(len(a) / SR, 2), env]; buf += b; secs += len(a) / SR
    for f in os.listdir(OUT): os.remove(OUT + f)
    for k, b in B.items(): open(OUT + k + '.bin', 'wb').write(b)
    json.dump(ix, open(OUT + 'index.json', 'w'), separators=(',', ':')); print('clips', len(ix), 'missing', miss, 'minutes %.1f' % (secs / 60), 'MB %.1f' % (sum(map(len, B.values())) / 1e6))
if __name__ == '__main__':
    os.makedirs(C, exist_ok=True)
    if sys.argv[1] == 'make':
        for w in sys.argv[2:] or ['story', 'radio', 'street']: make(w)
    elif sys.argv[1] == 'count':
        for w in ('story', 'radio', 'street'): J = jobs(w); print(w, len(J), 'clips', len(set(map(key, J))), 'different', sum(len(j[3]) for j in J), 'letters')
    else: pack()
