"""Phonemes + loudness + speaker segments -> per-frame mouth values per character.

Usage:  python lipsync_visemes.py voice.wav phonemes.json segments.json mouth.json [--fps 30]
segments.json: [["ali", 0.0, 7.5], ["sara", 7.66, 12.9], ...]   (who speaks when, seconds)
mouth.json: {"ali": [open 0..1 per frame], "ali_rw": [round -1 .. wide +1 per frame], ..., "fps": 30, "frames": N}
Key it in Blender: jaw = base + JAWMAX * open (about 13-15 deg); each lip corner moves along (corner - mouth centre)
by 0.28*rw (wide) or 0.34*rw (round). Some rigs move the corner the other way: test the sign on one still first.
Needs numpy and soundfile.
"""
import sys, json, numpy as np, soundfile as sf

A, PHF, SEGF, OUT = sys.argv[1:5]
FPS = int(sys.argv[sys.argv.index('--fps') + 1]) if '--fps' in sys.argv else 30
PH = json.load(open(PHF)); SEG = json.load(open(SEGF))
x, sr = sf.read(A); x = x.mean(1) if x.ndim > 1 else x
N = int(np.ceil(len(x) / sr * FPS)); LEAD = 1   # shapes lead the sound by one frame
hop = sr // FPS; win = hop * 2; env = np.zeros(N)
for i in range(N):   # speech-band loudness per frame
    s = max(0, i * hop - hop // 2); seg = x[s:s + win]
    if len(seg) < 16: continue
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / sr)
    env[i] = np.sqrt(np.mean(sp[(f > 250) & (f < 3200)] ** 2))
db = 20 * np.log10(env + 1e-6)
V = {}   # (jaw open, round(-)/wide(+), closure)
for p in ('a', 'aː', 'ɑ', 'ɑː', 'æ', 'aɪ', 'aʊ'): V[p] = (1.0, 0.1, 0)
for p in ('ɛ', 'ə', 'ʌ', 'ɐ'): V[p] = (0.7, 0.2, 0)
for p in ('ɔ', 'ɔː', 'ɔɪ'): V[p] = (0.7, -0.6, 0)
for p in ('e', 'eː', 'eɪ'): V[p] = (0.55, 0.7, 0)
for p in ('o', 'oː', 'oʊ'): V[p] = (0.55, -0.8, 0)
for p in ('i', 'iː', 'ɪ', 'j'): V[p] = (0.3, 0.9, 0)
for p in ('u', 'uː', 'ʊ', 'y', 'w'): V[p] = (0.28, -1.0, 0)
for p in ('p', 'b', 'm', 'pʰ', 'bʰ'): V[p] = (0.0, 0.0, 1)
for p in ('f', 'v', 'ʋ'): V[p] = (0.1, 0.2, 0)
for p in ('ʃ', 'ʒ', 'tʃ', 'dʒ'): V[p] = (0.2, -0.5, 0)
DEFAULT = (0.22, 0.1, 0)
out = {}
for who in sorted({s[0] for s in SEG}):
    op = np.zeros(N); rw = np.zeros(N); closed = np.zeros(N, bool); speaking = np.zeros(N, bool)
    for sp, a, b in SEG:
        if sp != who: continue
        i0, i1 = int(a * FPS), min(N, int(b * FPS) + 1); speaking[i0:i1] = True
        d = db[i0:i1]; lo, hi = np.percentile(d, 15), np.percentile(d, 95)
        gain = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
        ph = [(t, p) for t, p in PH if a - 0.05 <= t <= b]
        for k, (t, p) in enumerate(ph):
            f0 = max(i0, int(round(t * FPS)) - LEAD)
            t1 = ph[k + 1][0] if k + 1 < len(ph) else min(b, t + 0.25)
            f1 = max(f0 + 1, min(i1, int(round(t1 * FPS)) - LEAD))
            o, r, c = V.get(p, DEFAULT)
            if c: closed[f0:min(f0 + 3, f1 + 1)] = True; rw[f0:f1] = 0.0; continue
            op[f0:f1] = o; rw[f0:f1] = r
        op[i0:i1] *= 0.45 + 0.55 * gain            # loudness only scales the opening
        op[i0:i1][gain < 0.06] = 0.0               # pauses inside a line: mouth rests shut
    op[~speaking] = 0.0; rw[~speaking] = 0.0
    sm = np.zeros(N); rs = np.zeros(N); cur = rc = 0.0
    for i in range(N):                              # fast attack, slower release
        cur += (op[i] - cur) * (0.7 if op[i] > cur else 0.55); sm[i] = cur
        rc += (rw[i] - rc) * 0.45; rs[i] = rc
    sm[closed] = 0.0                                # hard closures after smoothing
    out[who] = [round(float(v), 3) for v in sm]; out[who + '_rw'] = [round(float(v), 3) for v in rs]
    print(who, "speaking frames", int(speaking.sum()), "closures", int(closed.sum()))
out.update(fps=FPS, frames=N, segments=SEG)
json.dump(out, open(OUT, "w")); print("WROTE", OUT, N)
