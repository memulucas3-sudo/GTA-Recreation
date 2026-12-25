"""Kyutai's open Pocket TTS (weights CC-BY 4.0) through sherpa-onnx: speaks a line in the voice and mood of a reference recording."""
import numpy as np, os
D = '/opt/src/tts/sherpa-onnx-pocket-tts-int8-2026-01-26/'; SR = 24000; _t = None
def tts():
    global _t
    if _t is None:
        import sherpa_onnx as s
        p = s.OfflineTtsPocketModelConfig(lm_flow=D + 'lm_flow.int8.onnx', lm_main=D + 'lm_main.int8.onnx', encoder=D + 'encoder.onnx', decoder=D + 'decoder.int8.onnx', text_conditioner=D + 'text_conditioner.onnx', vocab_json=D + 'vocab.json', token_scores_json=D + 'token_scores.json')
        _t = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(pocket=p, num_threads=int(os.environ.get('THREADS', '3')), debug=False, provider='cpu')))
    return _t
def speak(text, ref, sr=SR, seed=1, temp=0.7, steps=2, tail=3):
    import sherpa_onnx as s
    g = s.GenerationConfig(); g.reference_audio = np.asarray(ref, np.float32); g.reference_sample_rate = sr; g.num_steps = steps; g.extra = dict(seed=str(seed), temperature=str(temp), max_reference_audio_len='14', frames_after_eos=str(tail))
    a = tts().generate(text, g); return np.array(a.samples, dtype=float), a.sample_rate
