---
name: blender-story-reel
description: "Make a short story reel or film in Blender with rigged cartoon characters (dialogue, lip sync, props in hands, furniture, several shots) and get it past a picky human reviewer the first time. Use when building or reviewing character shots, posing hands that hold a phone/glass/cup, fixing fingers or thumbs that look wrong, adding lip sync from a voice track, dressing characters (vests, kameez, shalwar, hair, beard), seating characters on chairs and benches, or before starting any long render. Built from a real list of corrections a client made; read references/corrections-log.md before the first review."
metadata:
  version: 1.5.2
---

# Blender story reel

A reviewer watches the reel at phone size and catches what you passed in review: a thumb bent backwards, a phone floating through fingers, a glass that reads as a computer mouse, a collar merged with the chin, lips that never close. Every rule here comes from a correction a real reviewer made. Follow the loop and the checklist, and render only after both are clean.

## The loop: review → fix → re-review → only then render

1. **Render review stills before any long render.** For every shot: start, middle, end, and every pose change (gesture keys, prop pick-ups). Render at ≥50 % resolution with the real shot camera (`scripts/render_stills.py`).
2. **Crop-zoom every risky region.** Do not judge from a contact sheet. Zoom on faces, both hands, every held prop, every place a body touches furniture, and the hairline. Zoom crops at 2–3× are where the reviewer's eye goes.
3. **Ask the viewer test, not the "does it touch" test.** For each crop ask: *would a viewer instantly recognise the object and the grip?* Also: *does this hand look like the other characters' hands?* If one character differs in colour or shape, that is the bug.
4. **Run the solid-body pass** (`scripts/check_solids.py`) on EVERY frame (step 1): held props vs the holder's skin with no wrist exemption, fingers inside box props, arms through the own body (also mid-transition), glasses vs brows and head. Then `scripts/check_overlap.py` for hands and legs vs furniture. Make the check fail on the reported frame before trusting it to pass a fix: a check that passes visible penetration is broken.
5. **Fix, then re-render the same stills and re-check.** Keep looping until a full pass finds nothing. Never say "all fine" while the overlap pass still flags something real.
6. **Long render last.** Render only the shots a fix touches: project the changed parts into each shot camera to find them. Delete stale frames first if the renderer skips existing files. If the voice or timing changed, first stop any render still running from the old build (check the process list for leftover Blender processes).
7. **After the render, check again.** If you re-rendered after a fix, first confirm the changed shots really rendered: a resumable script skips cached frames, so clear the cached PNGs of changed shots and compare one frame against its review still. Zoom the final frames at the same spots before handing over.

When the reviewer sends a screenshot, first check whether it comes from an **old** version. Then fix the cause in the build script, not in the render.

## Checklist: things reviewers caught (details in references/corrections-log.md)

**Hands and grips** (most corrections were here)
- A hand-back mesh (glove, wrist cuff) in a different colour from the fingers makes fingers read as stumps. Tint it to the finger skin.
- Never apply one big curl to every phalanx. Real grips are graded, and per finger. For a phone: knuckle 0–20°, middle 85–105°, tip 55–85°; the pinky needs more knuckle. Solve the curls against the prop with overlap = 0 (`scripts/solve_grip.py`).
- Zero overlap is not a grip. The prop's back must touch the palm (≤ 2 mm) and every fingertip must touch the prop (tip bone ~ one finger-radius away). Render a view down the prop's long axis: if you see air between palm and prop, or fingers hooked over nothing, it is a claw. Put the prop's far edge at the middle finger joints, not just past the knuckles.
- "Moves like a motor": a forearm or wrist spinning about its own axis between two gesture keys. Two poses built from rest, each with its own palm roll, can be 180° apart. Build the second pose from the first (minimal swing, no re-roll), and scan every transition with `scripts/check_twist.py`.
- A free hand at rest lies palm DOWN on the thigh, the fingers in a flat-ish cascade (more flex from index to pinky) that drapes onto the cloth and stops at it. Never use a palm-up rest with straight, evenly curled fingers ("robot hand"). Solve the contact against the character's own trousers with triangle overlap, and check every frame with `scripts/check_lap.py` (run `selftest` first). Fix palm-down↔palm-up spin with timing (about 0.7–0.85 s, forearm takes about two thirds of the turn), not by flipping the rest pose.
- A held prop is never parked at head height between gestures: it rests in the hand on the lap or thigh and rises only for the line that needs it.
- The thumb must wrap the prop or lie along its side, never fold backwards under the hand.
- Find the palm from ANATOMY, never from a test curl: right palm = (index knuckle - pinky knuckle) x finger direction, left = finger x (index - pinky). A test curl only tells you which way +rotation moves the tip, and that can be extension. Then run `scripts/check_hand_anatomy.py` on every holding pose: prop on the palm side, fingers flexed forwards, thumb where you meant it (up for a glass). Pose palm rolls with that axis, not with a generic "Z = thumb" rule. It can differ between the left and right hands of the same rig.
- A phone lies across the palm, with the fingers over its far edge. It is never on the back of the hand, and never between straight fingers.
- A glass stands upright in the fist: thumb up, glass axis along the thumb-side wrist axis, fingers keyed to close only once it is held.
- A hand-held glass must be taller than the fist (about 10 cm) or it disappears in front shots; a sip puts the rim at the mouth.
- Choose a free hand's rest palm to match its gestures (palm-up rest for palm-up asks): a palm-down rest to a palm-up gesture spins the wrist.
- Gesture poses for the free hand must not reset the arm that holds the prop. Build gesture poses as "holding pose + other arm".
- Solve every grip by contact (`scripts/contact_grip.py`): seat the prop on the palm first (lift it along the palm normal until it touches no skin), then curl each finger until it touches, never into it. Cap the thumb. Unhide keyed-hidden props while solving (stale matrices).
- A gesture that reaches the own head (slap, scratch, salute) needs an intermediate "hand up and out" key and a ray-cast target on the skin; check the frames BETWEEN the keys.

**Props**
- Close-ups of a held prop focus on the prop object (`dof.focus_object`), not a fixed distance: when the prop moves, a fixed focus goes soft.
- A push-in on a hand-held screen: parent the camera to the prop and key it in the prop's space, starting close (about 25 cm), or the screen drifts off-frame and the holder's head blocks the start.
- Every screen or sign uses the language the audience reads (ask once); English app screenshots for an English market, with toasts and status bar removed.
- Glass must look like glass: very low alpha (~0.06), low specular, blended, with visible tea inside. An opaque white glass reads as a mouse.
- Check that no later line in the script overrides a material setting you just changed (search for the material name).
- `hide_render` keyframes override manual hides. In probes, hide with scale or mute the F-curve.

**Faces, hair, lip sync**
- Glasses: the eyes must read through the lenses at phone size. Rim top bar below the brows, temples over the ear roots, lids open enough. Zoom 100 % on the eyes. Squint keys at most ~25 % behind glasses.
- Lip sync must be phoneme-driven: lips close on m/b/p, round on o/u, wide on i/e. Amplitude-only jaw never closes and the reviewer notices (`scripts/phonemes.py` + `scripts/lipsync_visemes.py`).
- After making a character bald, hunt down every hair object (main groom, the "messy" variant, proxies, peach fuzz). One tuft at the temple gets caught.
- A beard that does not read as a beard at phone size: remove it rather than ship it.

**Clothes**
- Vests and jackets: stand-up collars must be even all round, never higher at the back (it looks worn backwards). Keep a visible gap between collar and chin (otherwise "merged with skin"). Use a thin dark metal zip, not a pale strip. Puffer vests hang straight and boxy; they are not body-paint tight.
- Shalwar falls straight from the kameez hem to the ankle: no calf bulge, no knee pinch. The kameez flares slightly, has soft folds and side slits, and loose trouser legs must not poke out of it.
- Small accessories (a pen behind the ear) must not cross the ear or the head. Measure the clearance.

**Staging**
- Chairs face the table: check each prop's facing against the character's facing numerically (one set was 40° off).
- Legs, knees and hands vs table legs, edges and armrests: the overlap pass finds these. Fix by moving or scaling furniture, not by bending the body.
- Measure reach before writing any contact into the script. A seated character's wrist reaches about upper arm + forearm from the shoulder (about 0.5 m on these rigs). Characters on chairs and a bench around a small table could not touch it at all. Turn "slams it on the table" into "throws it on the table", and "sweeps the slips off" into a dismissive wave, before posing. Pose contacts with a two-bone reach (aim upper arm and forearm at a target with an elbow pole), not by guessing directions.
- Check every character's hands with `scripts/check_hand_anatomy.py` before the first pose, not only the one that was corrected. The palm axis differs per rig (Snow: right -X, left +X; Vincent: +Z on both; Einar: right +X, left -X), so roll hands with the measured axis.
- Props in hands: ray-cast the palm surface before placing a prop; the bone line is not the skin. A phone shown to camera lies back-down on the palm with the screen facing away; check that the screen plane is on the side away from the palm. When a held prop disappears, hide its children too.
- Close-ups: a line said to camera needs the speaker's look on that shot's camera and props beside the face, not in front of it. A gesture uses the hand nearer the shot camera. A prop the joke depends on must be readable: big, one dark mark, enough depth of field.
- Review stills: one Blender process per shot. Excluding and re-including character collections in one session loses the characters.
- Mixing art styles in one cast (realistic next to Pixar-like) reads as two films. Pick characters in one style. If a character has a non-human part (a robot arm), mirror the human arm instead.
- Skin tones for South Asian characters: warm brown. Re-check all characters together after changing one.

**Delivery**
- No credits or tool names on screen unless asked. Put CC-BY attribution in the post caption, e.g. "Characters: Snow, Vincent, Einar © Blender Foundation | studio.blender.org (CC-BY)".
- No text in scenes except the end card.
- Plan the reel for a 14 s attention span: problem in the first 3 s, product name and screen by 10–12 s, total 25–30 s. A 50 s+ story puts the call to action where few viewers reach it. If a long cut is already rendered, re-edit it from the same frames at dialogue pauses (correction 29). A small contact strip through the reel is fine when the owner asks for it.
- Keep the project and the render output on the internal disk (or mirror it there every session), never only on a USB drive; keep scripts in git (correction 42).
- Back up the previous MP4 before overwriting it. Report what changed and what is still rendering.

## References

- `references/corrections-log.md`: every correction, with what the reviewer saw, the root cause, the fix, and the check that would have caught it. **Append to it after every new correction.**
- `references/hands-and-grips.md`: how to find palm axes, solve a grip, and pose the thumb; per-rig notes.
- `references/lip-sync.md`: the phoneme → viseme pipeline, the viseme table, and rig mouth controls.
- `references/blender-studio-characters.md`: practical notes on the CC-BY Blender Studio characters Snow, Vincent and Einar (bones, meshes, gotchas).

## Headless Blender that hangs at start
If `blender -b` prints nothing and sits at 0% CPU in state U, run `sample <pid>` at once. One cause: Blender lists mounted volumes at start, and a stuck network mount blocks that call forever (`fsmenu_read_system` → `getattrlist`). Even `--factory-startup` hangs; `--version` does not. Get the mount fixed or unmounted (ask the owner first), then rerun.

## Scripts (run with `blender -b file.blend -P script.py -- args`)

- `scripts/check_solids.py`: nothing passes through anything, every frame: props vs holder, fingers in boxes, arm through body, glasses vs brows/head.
- `scripts/contact_grip.py`: importable contact grip solver (finger capsules vs box/cylinder props) and `lift_clear` to seat a prop on the palm.
- `scripts/check_overlap.py`: numeric BVH overlap pass driven by a small JSON config (furniture).
- `scripts/check_hand_anatomy.py`: flags a prop on the back of the hand, fingers bent backwards, or a thumb below the pinky.
- `scripts/solve_grip.py`: grid-search finger curls (and the thumb) so a held prop has zero overlap and the fingertips wrap its far edge.
- `scripts/check_twist.py`: flags forearm/wrist twist that is too fast or too large between gesture keys (the "motor arm").
- `scripts/check_lap.py`: hands and lap props vs the character's own trousers, every frame, as real triangles; `selftest` proves it can fail.
- `scripts/render_stills.py`: render chosen frames at review resolution, plus 50 mm close-ups at named bones. Each close-up must really be close: if it looks like the wide shot, camera-bound markers won.
- Check the solver's `PALM_AXIS` against where the curled fingertips actually sit before you apply a grip.
- `scripts/phonemes.py` (plain Python with torch and transformers): audio → timed phonemes (wav2vec2 espeak CTC; no phonemizer needed). Run it with `HF_HUB_OFFLINE=1` once the model is cached: otherwise the script can write its output and then never exit, waiting on a Hugging Face background thread, which stalls a pipeline that chains the next step after it.
- `scripts/lipsync_visemes.py` (plain Python): phonemes + loudness + speaker segments → per-frame jaw open and corner round/wide values per character.

## Keeping this skill current

Each time a reviewer corrects something:
1. Add an entry to `references/corrections-log.md`.
2. Add a one-line rule to the checklist above if it is new.
3. If a script would have caught it, extend the script.

Keep entries generic: no client names, contact details or local paths.
