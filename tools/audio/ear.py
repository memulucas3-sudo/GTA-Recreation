"""An ear for the voices: which words, which feeling, which noises does a clip carry? Uses the open SenseVoice model through sherpa-onnx.
ear.py FILE...      or import hear(samples, rate)"""
import sys, os, re, glob, numpy as np
M = '/opt/src/tts/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17/'
_r = None
def _rec(threads=2):
    global _r
    if _r is None:
        import sherpa_onnx
        _r = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=M + 'model.int8.onnx', tokens=M + 'tokens.txt', language='en', use_itn=True, num_threads=threads)
    return _r
def hear(a, sr=24000):
    """-> dict(text, emotion, event)"""
    r = _rec(); s = r.create_stream(); s.accept_waveform(sr, np.asarray(a, np.float32)); r.decode_stream(s); q = s.result
    return dict(text=q.text, emotion=getattr(q, 'emotion', '').strip('<|>'), event=getattr(q, 'event', '').strip('<|>'))
def words(t): return re.findall(r"[a-z']+", re.sub(r'[\u2018\u2019]', "'", t.lower()))
def miss(said, heard):
    """share of the words that did not come through"""
    from difflib import SequenceMatcher
    a, b = words(said), words(heard); return 0.0 if not a else 1.0 - sum(m.size for m in SequenceMatcher(None, a, b, False).get_matching_blocks()) / len(a)
if __name__ == '__main__':
    import soundfile as sf
    for f in sys.argv[1:]:
        a, sr = sf.read(f); a = a if a.ndim == 1 else a.mean(1); print(os.path.basename(f), hear(a, sr))
