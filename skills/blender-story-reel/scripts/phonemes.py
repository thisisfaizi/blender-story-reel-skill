"""Audio -> timed phonemes with wav2vec2 espeak CTC (multilingual; works for Urdu/Hindi). No phonemizer/espeak needed.

Usage:  python phonemes.py voice_16k_mono.wav phonemes.json
Needs: torch, transformers, soundfile, huggingface_hub. Resample to 16 kHz first (ffmpeg -ar 16000 -ac 1).
Output: [[time_s, phone], ...]
"""
import sys, json, soundfile as sf, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor
from huggingface_hub import hf_hub_download

A, OUT = sys.argv[1], sys.argv[2]
M = "facebook/wav2vec2-xlsr-53-espeak-cv-ft"
fe = Wav2Vec2FeatureExtractor.from_pretrained(M)
VOC = {v: k for k, v in json.load(open(hf_hub_download(M, 'vocab.json'))).items()}   # decode ids ourselves
model = Wav2Vec2ForCTC.from_pretrained(M).eval()
x, sr = sf.read(A); x = x.mean(1) if x.ndim > 1 else x
assert sr == 16000, f"resample to 16 kHz first (got {sr})"
out = []; step = 20 * sr   # 20 s chunks, 1 s overlap
for s in range(0, len(x), step - sr):
    seg = x[s:s + step]
    with torch.no_grad(): lg = model(fe(seg, sampling_rate=sr, return_tensors="pt").input_values).logits[0]
    ids = lg.argmax(-1).numpy(); dt = len(seg) / sr / len(ids); prev = None
    for i, t in enumerate(VOC.get(int(j), '<unk>') for j in ids):
        if t != prev and t not in ('<pad>', '<s>', '</s>', '<unk>', '|'):
            tt = s / sr + i * dt
            if (s == 0 or i * dt >= 0.5) and (not out or tt > out[-1][0] + 1e-3 or out[-1][1] != t):
                out.append([round(tt, 3), t])
        prev = t
    if s + step >= len(x): break
out.sort(); json.dump(out, open(OUT, "w"))
print("PHONES", len(out), " ".join(p for _, p in out[:60]))
