# blender-story-reel

A Claude Code / AI-agent skill for making short story reels and films in Blender with rigged cartoon characters, built from a real reviewer's corrections. It holds:
- a review → fix → re-review loop to follow before any long render;
- a checklist of every mistake a human reviewer actually caught: hands that look like stumps, thumbs bent backwards, a glass that reads as a computer mouse, lips that never close, collars merged with the chin, and more;
- scripts that catch those mistakes automatically.

## Install

```bash
git clone https://github.com/thisisfaizi/blender-story-reel-skill.git
ln -s "$PWD/blender-story-reel-skill/skills/blender-story-reel" ~/.claude/skills/blender-story-reel
```

## What's inside

- `SKILL.md`: the loop and the checklist.
- `references/corrections-log.md`: each correction, with what the reviewer saw, the cause, the fix, and the check that catches it.
- `references/hands-and-grips.md`, `references/lip-sync.md`, `references/blender-studio-characters.md`.
- `scripts/check_overlap.py`: a numeric BVH overlap pass (props vs bodies, bodies vs furniture).
- `scripts/solve_grip.py`: solves natural finger and thumb curls around a held prop with zero overlap.
- `scripts/render_stills.py`: review stills plus close-ups aimed at bones.
- `scripts/check_twist.py`: catches forearms and wrists that spin about their own axis between gesture keys.
- `scripts/check_hand_anatomy.py`: catches a prop on the back of the hand, fingers bent backwards, or a thumb below the pinky.
- `scripts/phonemes.py` + `scripts/lipsync_visemes.py`: phoneme-driven lip sync from a voice track; works for Urdu and Hindi.

The skill is written for the rust-blender-mcp / headless `blender -b` workflow, and works with any Blender 4.x–5.x.

## Changes

- 1.0.0: first version, 22 corrections from one dialogue reel.
- 1.0.1: tested solve_grip.py and render_stills.py on a real scene. Fixed the close-up camera being overridden by camera-bound markers, and the auto palm side flipping on an already-curled hand (corrections 23–24).
- 1.1.0: corrections 25–27 (motor-spinning arm, claw grip). New `scripts/check_twist.py`; grip rules now require palm and fingertip contact.
- 1.2.0: correction 28 (hand inside out: prop on the back of the hand, fingers bent backwards, thumb down). Palm side now comes from the knuckles, not a test curl; `solve_grip.py` uses it and the measured flex sign. New `scripts/check_hand_anatomy.py`. Fixed the Einar wrist-axis note.
- 1.3.0: correction 29 from audience data (14 s average watch time, call to action at 49 s). Story length and call-to-action timing rule; recipe for a 30 s re-cut from rendered frames at dialogue pauses.
- 1.3.1: measure reach before staging contacts (seated characters could not touch the table); check every rig's palm axis, not only the corrected one; a stuck network mount hangs headless Blender at start.
- 1.4.0: corrections 30–34 from a second episode: review stills losing characters, children of a hidden prop left floating, phone screen facing the palm, a close-up speaker turning away, an unreadable hero prop. Run phonemes.py offline so it exits.
- 1.4.1: correction 35: stop renders from an old voice/timing build and clear all cached frames before rendering the new one.
- 1.5.0: corrections 36–40 ("you have no solid things"): new `scripts/check_solids.py` (no contact exemption, every frame, arm through body, glasses vs brows/head) and `scripts/contact_grip.py` (fingers curl until they touch; seat the prop on the palm first). Slap/scratch gestures need a ray-cast target and an in-between key; glasses must show the eyes; screens in the audience's language.
- 1.5.1: correction 41: a fix can break other shots (prop focus at a fixed distance, thumb on a raised glass, a stray Urdu label, a squint behind glasses). `open_until_clear` mesh pass in `contact_grip.py`; allow a solid-check flag only after projecting it onto the still.
- 1.5.2: correction 42: never keep the only copy of a project on a USB drive or render frames to one; mirror to the internal disk and keep scripts in git.
- 1.5.3: corrections 43–45 from self-review: a glass hidden in a big fist, a screen push-in that must be parented to the phone, a palm-down rest spinning the wrist into palm-up asks.
- 1.5.4: corrections 46–48 from review: resting hands palm down in a draped cascade, solved and checked against the character's own trousers with triangle overlap (new `scripts/check_lap.py`); point tests on cloth are unreliable; held props rest on the lap, not at head height. Correction 45's palm-up rest is superseded.

## Credits

Character notes refer to the CC-BY characters Snow, Vincent and Einar © Blender Foundation | studio.blender.org.

MIT License.
