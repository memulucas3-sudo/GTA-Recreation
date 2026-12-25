"""Acting for the open Kokoro voice model: the network is cut in three (cut_voice() below), and between the parts the length of every sound,
the melody and the force are shaped the way a frightened, furious or amused person would do it. What the throat does (roughness, breath,
pressure, trembling) is added afterwards."""
import os, sys, numpy as np
from scipy.signal import butter, sosfilt, resample_poly, lfilter
W = '/opt/src/tts/'; SR = 24000
VOWEL = set('AIOQWYaeiouæɐɑɒɔəɚɛɜɝɪʊʌᵊᵻøɘɵʉœ'); BREAK = set(',.!?;:—…')
_m = {}
def model(threads=None):
    if not _m:
        import onnxruntime as ort; from kokoro_onnx.tokenizer import Tokenizer
        o = ort.SessionOptions(); o.intra_op_num_threads = int(threads or os.environ.get('THREADS', '3')); o.inter_op_num_threads = 1; o.log_severity_level = 3
        for k in 'ABC': _m[k] = ort.InferenceSession(W + 'k%s.onnx' % k, o, providers=['CPUExecutionProvider'])
        _m['v'] = dict(np.load('/opt/src/kokoro/voices-v1.0.bin')); _m['t'] = Tokenizer(); _m['mean'] = np.mean([_m['v'][n] for n in _m['v'] if n[:2] in ('af', 'am', 'bf', 'bm')], 0)
    return _m
def style(mix, sty=1.0, tim=1.0):
    """voice from a mix {name: weight}; sty pushes the way of speaking, tim the colour of the voice away from the average speaker"""
    m = model(); s = sum(m['v'][n] * w for n, w in mix.items()) / sum(mix.values()); a = m['mean']; k = np.concatenate([np.full(128, tim), np.full(128, sty)]); return (a + (s - a) * k).astype(np.float32)
# how a feeling sounds. rate: speed; st: pitch in semitones; rng: melody width; acc / acc_len / acc_n: stressed syllables higher, longer, stronger; decl: semitones per second downwards;
# fin: last quarter second; trem (+hz): shaking; loud: force inside the network; pit: size of the throat; press: tense, bright voice; rough: rasp; air: breath; shake: loudness trembling
NEUTRAL = dict(rate=1.0, st=0.0, rng=1.0, acc=0.0, acc_len=1.0, acc_n=0.0, decl=0.0, fin=0.0, trem=0.0, hz=6.5, loud=0.0, pit=1.0, press=0.0, rough=0.0, air=0.0, shake=0.0, sty=1.0, tim=1.0, gap=1.0, jit=0.0)
def parts(text, ref, lang, rate):
    m = model(); ph = text[1:] if text.startswith('\x01') else m['t'].phonemize(text, lang); tk = m['t'].tokenize(ph)[:508]; r = ref[len(tk)].reshape(1, 256)
    dur, d, t = m['A'].run(None, dict(tokens=np.array([[0, *tk, 0]], np.int64), style=r, speed=np.array([rate], np.float32))); return ph, tk, r, dur, d, t
def act(text, mix, lang='en-us', seed=0, raw=False, **kw):
    P = dict(NEUTRAL); P.update(kw); m = model(); rnd = np.random.default_rng(seed); ref = style(mix, P['sty'], P['tim']); pit = P['pit']
    ph, tk, r, dur, d, t = parts(text, ref, lang, float(np.clip(P['rate'] / pit, 0.5, 2.0))); inv = {v: k for k, v in m['t'].vocab.items()}; S = [''] + [inv.get(i, '') for i in tk] + ['']; D = dur.reshape(-1).astype(float).copy(); N = len(S)
    # --- which sounds carry the stress, and which of them the weight of the sentence
    st = np.zeros(N); 
    for i in range(N):
        if S[i] in 'ˈˌ' and S[i]:
            j = i + 1
            while j < N and S[j] not in VOWEL and S[j] not in BREAK and S[j] != ' ': j += 1
            if j < N and S[j] in VOWEL: st[j] = 1.0 if S[i] == 'ˈ' else 0.45
    ph_id = np.cumsum([1 if c in BREAK else 0 for c in S])
    for q in np.unique(ph_id):                                          # one word in every phrase gets more than the others: mostly the last stressed one
        L = [i for i in range(N) if ph_id[i] == q and st[i] >= 1.0]
        if L: k = L[-1] if len(L) < 3 or rnd.random() < 0.62 else L[int(rnd.integers(0, len(L) - 1))]; st[k] = 1.7
    f = np.ones(N)
    for i in range(N):
        if st[i] > 0:
            f[i] *= 1 + (P['acc_len'] - 1) * st[i]
            if i + 1 < N and S[i + 1] == 'ː': f[i + 1] *= 1 + (P['acc_len'] - 1) * st[i]
        elif S[i] in BREAK or S[i] == ' ' and i and S[i - 1] in BREAK: f[i] *= P['gap']
    x = D * f; x[1:-1] *= 1 + rnd.normal(0, 0.05 + 0.10 * P['jit'], N - 2).clip(-0.25, 0.3); D2 = np.maximum(np.round(x + np.cumsum(x - np.round(x)) * 0), 1); 
    dn = D2.reshape(dur.shape).astype(dur.dtype); f0, n = m['B'].run(None, {'/encoder/Clip_output_0': dn, '/encoder/Transpose_output_0': d, 'style': r}); F = f0.reshape(-1).astype(float); E = n.reshape(-1).astype(float); T = len(F); ed = np.concatenate([[0], np.cumsum(D2)]) * 2; tm = np.arange(T) / 80.0
    # --- melody: semitones around the middle of the speaker, wider, bent, lifted on the stresses
    v = F > 55; mid = np.median(F[v]) if v.any() else 120.0; s = np.where(v, 12 * np.log2(np.maximum(F, 30) / mid), 0.0); s = s * P['rng'] + P['st']
    if v.any(): t0, t1 = tm[v][0], tm[v][-1]; s -= P['decl'] * (tm - (t0 + t1) / 2); s += P['fin'] * np.clip((tm - (t1 - 0.30)) / 0.30, 0, 1) ** 1.3
    for i in range(N):
        if st[i] > 0:
            c = (ed[i] + ed[min(i + 1, N)]) / 2; wd = max((ed[min(i + 1, N)] - ed[i]) * 0.75, 7.0); b = np.exp(-((np.arange(T) - c) / wd) ** 2); s += P['acc'] * st[i] * b; E += P['acc_n'] * st[i] * b * np.abs(E).max()
    if P['trem'] > 0: ph0 = np.cumsum(P['hz'] * (1 + 0.25 * np.convolve(rnd.normal(0, 1, T), np.ones(24) / 5, 'same')) / 80.0) * 2 * np.pi; s += P['trem'] * np.sin(ph0)
    if P['jit'] > 0: s += P['jit'] * np.convolve(rnd.normal(0, 1, T + 8), np.ones(9) / 3, 'same')[:T]
    top = 12 * np.log2(520.0 / mid) if mid > 150 else 12 * np.log2(400.0 / mid); s = np.where(s > top, top + (s - top) * 0.25, s)
    F2 = np.where(v, mid * 2 ** (s / 12), F); E2 = E * (1 + P['loud']); 
    y = m['C'].run(None, {'/encoder/Clip_output_0': dn, '/encoder/text_encoder/Transpose_2_output_0': t, '/encoder/Reshape_output_0': F2.reshape(f0.shape).astype(np.float32), '/encoder/Reshape_1_output_0': E2.reshape(n.shape).astype(np.float32), 'style': r})[0].reshape(-1).astype(float)
    if abs(pit - 1) > 0.004: y = resample_poly(y, 1000, int(round(1000 * pit)))
    return y if raw else throat(y, P, rnd)
def env(x, ms): n = max(int(SR * ms / 1000), 1); return np.sqrt(np.convolve(x * x, np.ones(n) / n, 'same') + 1e-10)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'bandpass', fs=SR, output='sos'), x)
def throat(y, P, rnd):
    y = y / (np.abs(y).max() + 1e-9) * 0.7; t = np.arange(len(y)) / SR; e = env(y, 25)
    if P['rough'] > 0:                                                  # rasp: the folds collide at 60-110 Hz on top of the note, strongest where the voice is loudest
        c = np.convolve(rnd.normal(0, 1, len(y) // 200 + 4), np.ones(6) / 2.4, 'same'); hz = 78 * 2 ** (np.interp(t, np.arange(len(c)) * 200 / SR, c) * 0.35); m = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(hz) / SR); k = P['rough'] * np.clip((e / (np.percentile(e, 92) + 1e-9)) - 0.25, 0, 1); y = y * (1 - k * m); g = bp(y, 900, 6500); y = y + np.tanh(g * 5) * 0.12 * k
    if P['press'] > 0:                                                  # a loud voice is bright: less chest, more 1-5 kHz
        lo = sosfilt(butter(1, 420, 'lowpass', fs=SR, output='sos'), y); hi = bp(y, 1100, 5200, 1); k = P['press'] * np.clip(e / (np.percentile(e, 85) + 1e-9), 0.3, 1.2); y = y - lo * 0.45 * k + hi * 1.5 * k
    if P['air'] > 0: nz = rnd.normal(0, 1, len(y)); nz = bp(nz, 1500, 7500, 1); y = y * (1 - 0.35 * P['air']) + nz * env(y, 18) * 0.55 * P['air']
    if P['shake'] > 0: y = y * (1 - P['shake'] * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(P['hz'] * (1 + 0.15 * np.sin(t * 5.1))) / SR)))
    return y
def cut_voice():
    import onnx; from onnx.utils import Extractor
    e = Extractor(onnx.shape_inference.infer_shapes(onnx.load('/opt/src/kokoro/kokoro-v1.0.onnx'))); c, d, t, f, n = '/encoder/Clip_output_0', '/encoder/Transpose_output_0', '/encoder/text_encoder/Transpose_2_output_0', '/encoder/Reshape_output_0', '/encoder/Reshape_1_output_0'
    for k, i, o in (('A', ['tokens', 'style', 'speed'], [c, d, t]), ('B', [c, d, 'style'], [f, n]), ('C', [c, t, f, n, 'style'], ['audio'])): onnx.save(e.extract_model(i, o), W + 'k%s.onnx' % k)
