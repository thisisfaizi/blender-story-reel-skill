# Lip sync from a voice track

An amplitude-only jaw (mouth opens with loudness) is the first thing a reviewer calls "not perfect": the lips never close and never round. Use phonemes.

## Pipeline

1. **Phonemes:** `scripts/phonemes.py audio16k.wav phonemes.json`
   - Uses the model `facebook/wav2vec2-xlsr-53-espeak-cv-ft`, which is multilingual and works for Urdu/Hindi/Punjabi.
   - Decodes greedy CTC with `vocab.json` read directly, so the `phonemizer` package (needs espeak) is not required.
   - Processes the audio in 20 s chunks with 1 s overlap. Needs torch, transformers, soundfile and huggingface_hub.
2. **Speaker segments:** write who speaks when, as `[[name, t0, t1], ...]`. Get the times from the script timing or ASR segments.
3. **Visemes:** `scripts/lipsync_visemes.py audio.wav phonemes.json segments.json mouth.json --fps 30`
   - Output: per character, `open` (0..1 jaw) and `<name>_rw` (-1 round … +1 wide) per frame.
4. **Key it in Blender:**
   - Jaw rotation = `base + JAWMAX * open`, with JAWMAX around 13–15° for Rigify-style faces.
   - Lip corners move along the corner-from-mouth-centre direction by `0.28*rw` (wide) or `0.34*rw` (round).

## Viseme table (jaw open, round(-)/wide(+), closure)

| Phonemes | open | rw | note |
|---|---|---|---|
| a aː ɑ æ aɪ aʊ | 1.0 | 0.1 | |
| ɛ ə ʌ ɐ | 0.7 | 0.2 | |
| ɔ ɔː | 0.7 | -0.6 | |
| e eː eɪ | 0.55 | 0.7 | |
| o oː oʊ | 0.55 | -0.8 | |
| i iː ɪ j | 0.3 | 0.9 | |
| u uː ʊ w | 0.28 | -1.0 | |
| p b m pʰ bʰ | 0 | 0 | lips closed for 3 frames |
| f v ʋ | 0.1 | 0.2 | |
| ʃ ʒ tʃ dʒ | 0.2 | -0.5 | |
| everything else | 0.22 | 0.1 | |

## Rules that made it read right

- Shapes **lead** the sound by 1 frame.
- Loudness only scales the opening (`0.45 + 0.55 * gain`). Below a gain of 0.06 inside a line, the mouth rests shut.
- Smooth the curve with a fast attack (0.7) and a slower release (0.55). Apply hard closures after smoothing so they are not blurred away.
- Outside the speaker's segments the mouth is exactly closed. Check what the jaw value 0 means on each rig (closed on all three rigs here).
- Some rigs move the corner control the opposite way (Vincent). Test the sign with a still before keying the whole film.

## Check

Make a test clip of two dialogue shots with audio. Step frame by frame through words with m/b/p: the lips must meet.
