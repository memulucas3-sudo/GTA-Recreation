"""An ear for the voices: which words, which feeling, which noises does a clip carry? Uses the open SenseVoice model.
ear.py FILE...      or import hear(samples, rate) -> dict(text, emo {name: share}, event {name: share})"""
import sys, os, re, numpy as np
from scipy.signal import resample_poly
M = '/opt/src/tts/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17/'
EMO = dict(happy=25001, sad=25002, angry=25003, neutral=25004, fear=25005, disgust=25006, surprise=25007, unknown=25009)
EVT = dict(speech=24993, music=24995, laugh=24997, cry=25010, sneeze=25011, breath=25012, cough=25013)
_s = None
def _load():
    global _s
    if _s is None:
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('EAR', '2')); o.log_severity_level = 3
        m = ort.InferenceSession(M + 'model.int8.onnx', o, providers=['CPUExecutionProvider']); q = m.get_modelmeta().custom_metadata_map; f = lambda k: np.array([float(x) for x in q[k].split(',')], np.float32)
        T = {}
        for l in open(M + 'tokens.txt', encoding='utf8'):
            a = l.rstrip('\n').rsplit(' ', 1)
            if len(a) == 2: T[int(a[1])] = a[0]
        _s = (m, f('neg_mean'), f('inv_stddev'), T)
    return _s
def feat(a, sr):
    import kaldi_native_fbank as knf
    if sr != 16000: a = resample_poly(a, 16000 // np.gcd(16000, sr), sr // np.gcd(16000, sr))
    o = knf.FbankOptions(); o.frame_opts.dither = 0; o.frame_opts.snip_edges = False; o.frame_opts.window_type = 'hamming'; o.frame_opts.samp_freq = 16000; o.mel_opts.num_bins = 80
    b = knf.OnlineFbank(o); b.accept_waveform(16000, (np.asarray(a, np.float32) * 32768).tolist()); b.input_finished()
    F = np.stack([b.get_frame(i) for i in range(b.num_frames_ready)]); 
    if len(F) < 7: F = np.concatenate([F, np.repeat(F[-1:], 7 - len(F), 0)])
    n = (len(F) - 7) // 6 + 1; return np.stack([F[i * 6:i * 6 + 7].reshape(-1) for i in range(n)])
def hear(a, sr=24000):
    m, mu, sd, T = _load(); a = np.concatenate([np.zeros(sr // 8), np.asarray(a, float), np.zeros(sr // 8)]); x = ((feat(a, sr) + mu) * sd).astype(np.float32)[None]
    L = m.run(None, dict(x=x, x_length=np.array([x.shape[1]], np.int32), language=np.array([4], np.int32), text_norm=np.array([15], np.int32)))[0][0]
    def part(row, D): v = np.array([row[i] for i in D.values()], float); v = np.exp(v - v.max()); v /= v.sum(); return {k: round(float(q), 3) for k, q in zip(D, v)}
    ids = L[4:].argmax(-1); out = []; last = 0
    for i in ids:
        if i != last and i != 0: out.append(T.get(int(i), ''))
        last = i
    return dict(text=''.join(out).replace('\u2581', ' ').strip(), emo=part(L[1], EMO), event=part(L[2], EVT))
def words(t): return re.findall(r"[a-z']+", re.sub('[\u2018\u2019]', "'", t.lower()))
def miss(said, heard):
    """share of the words that did not come through"""
    from difflib import SequenceMatcher
    a, b = ''.join(words(said)).replace("'", ''), ''.join(words(heard)).replace("'", ''); return 0.0 if not a else 1.0 - sum(q.size for q in SequenceMatcher(None, a, b, False).get_matching_blocks()) / len(a)
if __name__ == '__main__':
    import soundfile as sf
    for f in sys.argv[1:]:
        a, sr = sf.read(f); a = a if a.ndim == 1 else a.mean(1); q = hear(a, sr); print(os.path.basename(f), q['text'], '|', {k: v for k, v in q['emo'].items() if v > 0.04}, {k: v for k, v in q['event'].items() if v > 0.1})
