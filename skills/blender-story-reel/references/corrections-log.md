# Corrections log

Each entry is a correction a human reviewer made on a real 9:16 dialogue reel: three rigged cartoon characters at a roadside tea stall, a phone and a tea glass held in hand, and Urdu voice-over. Format: **Seen** (the reviewer's words or what they saw) → **Cause** → **Fix** → **Check that catches it next time**.

Append new entries at the bottom. Keep them generic.

---

## Characters and casting

### 1. Realistic characters rejected
- **Seen:** "I don't like these characters, let's move to cartoons but realistic."
- **Cause:** photoreal humans (MakeHuman, BlenderKit) fall into the uncanny valley at reel size.
- **Fix:** use the stylised Blender Studio characters (Snow, Vincent, Einar; CC-BY), recoloured and dressed for the story.
- **Check:** show a lineup board of the whole cast, in one style, before dressing anyone.

### 2. Robot arm on the old man
- **Seen:** "Make his arm original, like his other arm."
- **Cause:** Einar ships with a robotic left arm.
- **Fix:** delete every robot part. Mirror the human right arm (sleeve, glove, fingers) and its bones to the left, and patch the jacket's shoulder hole with a mirrored copy. Test the new arm by bending it.
- **Check:** render front, back and top views of the shoulder with the arm lowered and raised.

### 3. Beard that did not read as a beard
- **Seen:** "This is not a beard at all; better fix his face and remove the beard."
- **Fix:** removed it; clean-shaven face.
- **Check:** at phone size, would a viewer name the feature? If not, remove it.

### 4. Skin tone
- **Seen:** "Make their colours/skin tone a bit brown."
- **Fix:** warm brown for all three characters, including lips and arms so the body matches the face. Re-check the bald scalp highlight too.
- **Check:** lineup board under the shot lighting, all characters side by side.

### 5. Mixed art styles
- **Seen:** (raised during casting) one realistic character next to two Pixar-like ones reads as two different films.
- **Fix:** tone down the outlier, or pick a character in the shared style.

---

## Clothes

### 6. Vests wrong
- **Seen:** "Vests are not correct."
- **Cause:** a thin, body-hugging shell with jagged cut edges and a large white V.
- **Fix:** give the garment thickness, use clean straight cuts and the original hem and neck edges, and remove the V. The waistcoat got a fitted body, a narrow front V, a button placket and pockets.

### 7. Puffer vest looks worn backwards
- **Seen:** "The puffer jacket is looking the opposite side."
- **Cause:** the collar was low at the front and high at the back, like a hood.
- **Fix:** make the stand-up collar even all the way round, with the zip running up to the top of the collar.
- **Check:** front and back views side by side. The collar height must match.

### 8. Collar close-up wrong
- **Seen:** "Not correct looking from here."
- **Cause:** a thick tube collar standing away from the neck, and a pale strip for the zip.
- **Fix:** a thin collar close to the neck and a dark metal zip line with a puller.

### 9. Collar merged with skin
- **Seen:** "It's looking merged with skin."
- **Cause:** the chin sank into the front of the collar.
- **Fix:** lower the front of the collar and leave a visible neck gap.
- **Check:** a side close-up of chin and collar, plus a numeric distance from the chin to the collar.

### 10. Vest painted onto the body
- **Seen:** "Still."
- **Cause:** the vest followed every body contour (chest, belly, waist), so it looked painted on.
- **Fix:** the vest hangs straight and boxy from the chest, with a visible gap in side view and even quilting.
- **Check:** look at the side view of every garment and ask whether cloth would really drape like that.

### 11. Kameez shape
- **Seen:** "The young man's kameez is not right from here."
- **Cause:** loose shalwar legs poked out under the kameez as round blobs, and the kameez was a straight box.
- **Fix:** keep the shalwar hidden under the kameez, flare the kameez slightly with soft folds, and curve the hem up at the sides with slits.

### 12. Pen through the ear
- **Seen:** "Pencil crossing ear."
- **Fix:** tuck it between the ear and the head, then measure the clearance from both (about 0.5 mm).
- **Check:** numeric distance, plus side, top and back zooms.

### 13. Shalwar legs
- **Seen:** "Fix legs" (with lines drawn on the screenshot).
- **Cause:** the trousers bulged at the calf and pinched in at the knee.
- **Fix:** a straight fall from the kameez hem to the ankle, front and back, with a slight gather at the ankle, soft folds and a gap between the legs.

---

## Staging and furniture

### 14. Chairs facing the wrong way; hands through armrests; chair post through a thigh
- **Seen:** "All have issues, why don't you first see the images by zoom-in and decide yourself before render?"
- **Cause:** chairs were 40° off the characters' facing, and contact was judged from full-size sheets.
- **Fix:** compute each chair's facing from the seat to the table, and pose against it. Zoom every body/furniture contact.
- **Check:** numeric facing check, plus `check_overlap.py` hands/legs vs furniture.

### 15. Legs through the table, knees in its edge
- **Seen:** found by the numeric overlap pass after the reviewer caught other overlaps.
- **Fix:** narrow the table (scale x 0.84), move it back, and move one chair out.
- **Check:** `check_overlap.py`. Normal seat compression of trousers is the only flag that is allowed.

---

## Hands and props

### 16. Phone dangling through fingers at the knee
- **Seen:** "Are you blind, why these errors?" (screenshot of a hand at the knee)
- **Cause:** a gesture pose for the other hand reset the phone arm to its rest pose.
- **Fix:** build every gesture pose as the holding pose plus the gesturing arm.
- **Check:** render a still at every gesture key, not just three per shot.

### 17. The chai glass looked like a computer mouse
- **Seen:** "What is this?"
- **Cause:** the glass was opaque white and lay flat along the fingers.
- **Fix:** a clear glass (alpha 0.06, low specular, blended, backface culling) with tea visible inside, held upright in the fist with the thumb up. The fingers are keyed to close once it is in the hand.
- **Second cause:** a later line in the build script reset alpha to 0.22. Search for every assignment to the material.
- **Check:** "Would a viewer instantly recognise the object?"

### 18. Hair tuft left on a bald head
- **Seen:** "Remove this part of hair, make him bald, keep the beard only."
- **Fix:** hide the main groom **and** its "messy" variant. Keep the beard, eyebrows and lashes.
- **Check:** zoom on the temples and the back of the head from every shot camera.

### 19. Lip sync not perfect
- **Seen:** "The lip sync is not perfect."
- **Cause:** the jaw followed loudness only, so it never closed and never rounded.
- **Fix:** a phoneme-driven pipeline (see `lip-sync.md`): lips close for about 3 frames on m/b/p, round on o/u and wide on i/e. Shapes lead the sound by 1 frame, and loudness only scales the opening.
- **Check:** a test clip with audio; step frame by frame through words with m/b/p.

### 20. Fingers look like stumps ("toonda"); the thumb bends back
- **Seen:** "The old man's hands are not correct, the thumb and fingers are like stumps, and the other characters' hands are fine." Then: "Original hands of humans don't move like his hands."
- **Causes:**
  1. Einar's hand-back is a separate pale-beige "glove" mesh next to dark-brown fingers, so at reel size the fingers looked cut off.
  2. Every phalanx was curled 66°, giving tight sausage fists.
  3. The thumb was curled about the wrong axis and folded backwards under the hand.
  4. The phone was placed on the wrong side: the right hand's palm faces the opposite local axis from the left.
- **Fix:**
  - Tint the glove material: multiply its base colour by about (0.45, 0.26, 0.19) to match the fingers.
  - Use graded curls (0 / 70 / 20°), solved against the phone with zero overlap.
  - Swing the thumb at its base bone so it lies along the phone's side.
  - Put the phone across the palm on the side the fingers actually curl toward.
- **Check:** compare this character's hands with the others' hands in colour and shape. Render a close-up camera aimed at each wrist from each shot's direction.

---

## Delivery

### 21. Credits at the end
- **Seen:** "Credits are not needed at the end of the video; if needed, only characters, small, not Blender."
- **Fix:** remove the on-screen credit. Put the CC-BY attribution in the post caption.

### 22. Reviewer screenshots from an old version
- **Seen:** the reviewer marked issues while the old MP4 was playing and the fix was still rendering.
- **Fix:** when you play an old version, say clearly that it is old. Reply with crops from the new frames.

---

## Tooling (found while testing the scripts)

### 23. Close-up came out as the wide shot
- **Seen:** the hand "close-up" was the wide shot. Timeline markers bound to cameras switch `scene.camera` back to the shot camera at render time.
- **Fix:** `render_stills.py` unbinds the markers for the close-up and binds them back afterwards. In your own scripts, check every close-up image before trusting it: if it looks like the wide shot, markers are the cause.

### 24. Auto palm side flipped on an already-curled hand
- **Seen:** the grip solver said the palm faced +X, but the curled fingertips sit at -X. Adding 45° to every joint of an already-curled finger wrapped the tip past the palm and flipped the sign.
- **Fix:** test the palm side with a small 10° turn of the first finger bone only, measured at that bone's tail. Check `PALM_AXIS` against where the curled fingertips actually are before using a solution.

---

## Hands and props (second round)

### 25. Arm and hand "move like a motor"
- **Seen:** "0:16 to 0:18 [old man] hand arms move like motor." In one second the wrist turned about 380° and the forearm about 230°.
- **Cause:** both gesture poses were built from the rest pose, each with its own palm roll. The forearm ended about 180° apart and the wrist 168°, so the interpolation spun the hand around its own axis. Euler compatibility did not help, because the poses themselves were 180° apart (not a 360° wrap).
- **Fix:** build the second pose from the first (`'from': 'phone_R'`). Aim the arm with minimal swing and drop the palm re-roll. Twist went from 180° to 0°.
- **Check:** `scripts/check_twist.py` on every gesture range. Measure twist only (swing-twist about the bone's Y), because elbow bending is fine.

### 26. Phone held in a claw, not a hand
- **Seen:** "still finger not correct." Seen from behind, the fingers looked straight and spread over the phone.
- **Cause:** the phone's far edge sat just past the knuckles. The proximal phalanges (4.7 cm) ran straight past it and the curl (0/70/20) hooked in the air, 2–3 cm from the phone. The overlap check passed because nothing touched at all.
- **Fix:** keep the phone back flush on the palm (2 mm). Solve the curls per finger so each fingertip bone is about 9 mm (one finger radius) from the phone, with zero overlap: index/middle 0/85/85, ring 0/105/55, pinky 20/95/55.
- **Check:** render a camera looking down the prop's long axis, plus front and back views. Air between the palm and the prop, or fingertips not on the prop, means it is not a grip.

### 27. Re-render that rendered nothing
- **Seen:** after a fix, the "re-render" of four shots finished in 3 minutes and the MP4 still showed the old hands.
- **Cause:** the resumable render script skips frames whose PNGs already exist in its per-shot cache. Deleting only the final JPGs made it copy the old PNGs again.
- **Fix:** after any scene change, move aside the cached PNGs of every changed shot, not only the final plates.
- **Check:** a re-render that finishes much faster than seconds-per-frame × frames did nothing. Compare one changed frame against the review still before building the video.

### 28. Thumb "on the bottom", over and over: the whole hand was inside out
- **Seen:** "0:44 to 0:48 [old man's] thumbs are not correct; 0:30-0:32 the thumb is on the bottom of the hand but his arm is right ... I corrected you 100s of times." Earlier rounds had already fixed the finger curls and the motor spin, and the reviewer still saw wrong hands.
- **Cause:** the palm side had been taken from a test curl, which only shows the direction of +rotation. On this rig +rotation was flexion, but the helper's sign was -1, so the "palm" found was the back of the hand. The phone sat on the back of the hand, every grip curl bent the fingers backwards (a fist-like shape that passes a quick look), the palm roll used the wrong axis, and both thumbs pointed down. Measured: pinky knuckle above index above thumb (z 1.149 / 1.097 / 1.075); fingertip flex -0.026 m.
- **Fix:** derive the palm from the knuckles (right: (index - pinky) x fingers; left: fingers x (index - pinky)), take the flex sign as the one that moves the finger toward that palm, roll the wrists with that axis, put the props on that side, re-solve the grips and thumbs (thumb over the near edge onto the screen; around the glass near the rim).
- **Check:** `scripts/check_hand_anatomy.py` reported 14 flags on the old scene and 0 on the fixed one. Look at the actual hand from the shot camera: nails and knuckle wrinkles belong on the back of the fingers.

### 30. Review stills with whole characters missing
- **Seen:** in a set of review stills rendered in one Blender process, five of nine shots had empty seats and a held glass floating in the air.
- **Cause:** the still renderer hid the characters each shot did not need by excluding their collections, then re-included them for the next shot. Re-including an excluded collection in the same session did not bring the characters back.
- **Fix:** render one Blender process per shot (or per group of frames from one shot), as the final render script already did.
- **Check:** every still shows every character its shot lists. An empty seat in a review still is a renderer bug before it is a staging bug.

### 31. Hiding a held prop left its children floating
- **Seen:** after a stack of slips left the hand, its top slip and rubber band stayed in the air where the hand had been.
- **Cause:** visibility was keyed on the parent object only. Children keep their own hide flags.
- **Fix:** key visibility on the object and all its `children_recursive`.

### 32. Phone with the screen facing the palm
- **Seen:** in the phone insert shot the screen pointed into the hand, the hand was nearly flat and the phone floated about 3 cm off it.
- **Cause:** the attach helper set the prop's local +Z to the palm normal, and the screen plane was on the prop's +Z face. The offset was taken from the wrist bone, not from the palm surface.
- **Fix:** ray-cast from above the wrist down the palm axis to find the real palm surface (about 1.2 cm above the bone line on this rig). Lay the phone back-down on the palm with the screen facing away, top toward the fingertips, and keep the fingers straight enough that no tip rises through it. A palm-up "showing" hold reads better on camera than a curled grip for an insert shot.
- **Check:** render the insert from the shot camera and from the side. Look for the screen, a hand under it and no air between them.

### 33. Close-up of a speaker who turns away
- **Seen:** in a close-up, the speaker's head turned toward the listener (look-at with a yaw clamp), so the camera saw the side and back of his head, and his raised hand crossed his face.
- **Fix:** for a line said to camera, aim his look at the shot camera for that line. Hold a prop beside the face on the camera side, not in front of it. Set the close-up camera explicitly from the head position, facing direction and side vector.
- **Also:** a gesture for one shot must use the hand nearer that shot's camera. On an over-the-shoulder reverse, the far hand gesturing toward the other character is hidden behind the body.

### 34. Hero prop the viewer must read
- **Seen:** a slip with a handwritten number, the joke of the scene, rendered as a blur of grey lines.
- **Fix:** scale the prop up (10 x 14.6 cm instead of 7.5 x 11), make the one mark that matters big and dark, and stop the lens down (f/4.5) so the prop and the face are both sharp.

### 35. New voice track, old render still running
- **Seen:** after the voice was replaced, a background render started on the old timing was still alive, stuck on its first shot with the old scene loaded. It would have written frames that no longer match the new audio.
- **Fix:** when the voice or timing changes, stop every render still running from the old build, then delete all cached frames (the per-shot PNGs and the final plates), and only then rebuild and render. Check with the process list, not only the task list: a render whose parent shell was stopped can leave its Blender child running.

### 36. "You have no solid things": a slip through the fingers, a phone through the fingers
- **Seen:** the reviewer froze four frames: a paper slip passing through the hand, fingers passing through a phone, glasses cutting through eyebrow hair, and an arm passing through the owner's body. All four had passed the old overlap pass.
- **Cause:** the old pass skipped everything within 16 cm of the wrist, as "normal grip contact". So the one place where props and fingers meet was never checked. A check that passes on footage with visible penetration is broken, not lenient.
- **Fix:** `scripts/check_solids.py` with no contact exemption, at step 1: triangle overlap of every held prop (and its children) against the holder's skin; finger bone points inside box props; arm skin inside the own torso/head (body parts from the rest pose by nearest bone, because some rigs deform through a mesh-deform cage and carry no bone weights); a camera-side "read" test; brow hair vs glasses rims; glasses vs head. Make it fail on the reported frame first, then fix until it passes.

### 37. Grips that touch, not intersect
- **Seen:** a flat curl preset left fingertips inside the phone and the slip floating in front of open fingers.
- **Fix:** `scripts/contact_grip.py`. Fingers are capsules (radius ~8–10 mm); the prop is a box or cylinder in its own space. Each finger curls in 2° steps until the next step would bring it closer than its radius, and a finger that starts inside opens first. Cap thumbs (~35°) so a thumb with nothing to touch does not fold into the palm. Before solving: straighten the fingers, then move the prop along the palm normal until it touches no skin (`lift_clear`, skipping the thumb that will close on top), then solve. Key the solved curls per prop phase (stack, empty hand, slip) with a short blend between.
- **Gotcha:** a keyed-hidden prop is not evaluated, so its `matrix_world` is stale while hidden. Unhide it for the solve. To re-place a bone-parented prop, clear its parent, set the world matrix from the bone, and re-parent keeping the world matrix; multiplying the old `matrix_world` piles offsets on offsets.
- **Phone:** rest it on the palm heel and tip it up onto the relaxed fingertips (here 12°) instead of laying it flat across a curled hand, where the thumb root cuts its edge.

### 38. Arm through the body during a gesture
- **Seen:** a forehead slap. Both keys were clean, but in the 15 frames between them the forearm swept through the chest.
- **Fix:** aim the slap at a ray-cast point on the forehead (rotated by the head's pitch at that moment, because the character looks down), add an intermediate "hand up and out" key before the contact key, and pull the elbow pole outward. Run the limb check at step 1 over every transition; stills at the keys never show it.

### 39. Glasses hiding the eyes, rims through the brows and ears
- **Seen:** at phone size the eyes were not visible behind the glasses, and the bushy brows passed through the rim.
- **Cause:** the rim's top bar sat on the eye line, and the brows came down over it. Squinted lids made it worse.
- **Fix:** tip the frame front down a few degrees about the ear-rest pivot (compute the front point from the rim mesh, not the object origin, or the angle comes out several times too big), move it a few mm forward, and open the lids a few mm. Raise each temple about its hinge until it rides over the ear root instead of cutting it. Do not move brow bones driven through a lattice: the brow hair breaks. Check with 100 % crops of the eyes from the shot camera.

### 40. Screen text in the wrong language
- **Seen:** the phone screen showed a right-to-left UI; the reviewer wanted the English app.
- **Fix:** use real English app screenshots for every screen texture. Remove transient overlays (snackbars, "undo" toasts) and the status bar, and fill the gaps with the background colour, keeping the screen aspect. Ask once which UI language the market sees; do not guess from the dialogue language.

### 41. Fixing one thing broke three others (found only by re-reviewing every shot)
- **Seen:** after the contact fixes: (a) the phone insert went fully soft, because its camera focused at a fixed distance that matched the OLD phone position; (b) a glass raised 2 cm to be readable put the thumb over its rim, cutting the thick glove although the finger-capsule solve said it was clear; (c) the "English" phone screen still carried one Urdu word on a button label; (d) a "narrow the eyes" acting key (55 % closed) made the eyes vanish behind the glasses again.
- **Fix:** (a) focus a close-up on the prop object itself (`dof.focus_object`), never on a number; (b) after the capsule solve, open each finger at mesh level until the prop cuts no skin (`open_until_clear`), thumb first; (c) read every label on a screen texture at full size, not just the headline; (d) cap squints at about 25 % for a character with glasses.
- **Rule:** after any fix, re-render review stills of EVERY shot, not only the one fixed, and re-run the solid check at step 1.

### 42. The only copy of the project was on a USB drive that died mid-render
- **Seen:** the scene, rigs, set and fix scripts lived only on an external exFAT USB drive. It dropped off the bus during the final render; after that it showed up for a few seconds and disconnected on every read, on two Mac ports and on a Windows laptop. Days of fixes became unreachable one step before delivery.
- **Cause:** a single copy on removable flash, with a long render writing thousands of frames to the same drive (heat and constant writes are what flash controllers fail under). exFAT on macOS also adds `._*` files that confuse frame counters.
- **Fix:** keep the project (scripts, .blend files, textures, voice stems) on the internal disk, or mirror it there at least after every working session (`rsync -a --exclude '._*'`). Render frames to the internal disk, not to a USB stick. Keep scripts in a git repo with an off-machine remote. If a drive starts dropping: stop all writes, do not run repair/format, copy the most important folder first, one small folder at a time, from a USB 2.0 port.

### 43. A held glass vanished inside a big fist (found in self-review)
- **Seen:** in a front medium shot the chai glass was hidden: only a fist showed, and the "sip" read as a fist raised to the chest.
- **Cause:** an 8.5 cm glass in a large cartoon hand is shorter than the fist, and the raised pose stopped at the chest.
- **Fix:** make a hand-held glass taller than the fist (about 10 cm, so its rim and base show above and below), and pose a sip with the rim at the mouth, not at the chin. Zoom the still: the glass and its tea must be visible in every shot that has the hand.

### 44. A screen push-in drifted off the phone and started inside the holder's head (found in self-review)
- **Seen:** the push-in on a hand-held phone showed the phone at the frame edge, and its first frames were a blur.
- **Cause:** the camera was keyed in world space from one sampled pose; chest noise and gesture keys moved the phone a few cm, which is a lot at 20–30 cm. Started 36 cm out along the screen normal, the camera sat inside the head of the character looking at the screen.
- **Fix:** parent the push-in camera to the phone and key it in the phone's own space (eye on the screen normal, up = the phone's long axis). Keep the start distance short (about 25 cm, wider lens) so nothing comes between the camera and the screen.

### 45. A palm-up ask from a palm-down rest spun the wrist (found by `check_twist.py`)
- **Seen:** the twist check flagged 8–10°/frame on the free hand each time it went from resting on the thigh (palm down) to an open "asking" hand (palm up).
- **Fix (superseded by 46):** pick the rest pose's palm to match the gestures it alternates with. An old man resting a hand palm-up on his thigh, then lifting it palm-up to ask, never spins. Re-run the twist check after any pose-table change.
- **Update:** the reviewer rejected the palm-up rest (correction 46). Keep the palm-down rest and fix the spin with timing instead: give each rest↔ask move about 0.7–0.85 s and let the forearm carry about two thirds of the turn (a real forearm does the pronation). That brought the check from 14°/frame to 0 flags.

### 46. Resting hands looked like robot hands, and the fingertips sank into the trousers
- **Seen:** a seated character's free hand lay palm-up on the knee with straight, evenly curled fingers: "a hand with no tissues or bones". From another angle only the fingertip pads showed, poking out of the trouser cloth.
- **Cause:** the rest pose was chosen to avoid a wrist spin (correction 45), not from how a seated person rests a hand. All fingers had one uniform curl, and nothing tested the fingers against the character's own trousers (the solid check skipped trousers and fingers).
- **Fix:** a free hand at rest lies palm DOWN on the thigh, the wrist on top of the thigh about halfway to the knee, the hand along the thigh and tipped a little toward the other leg. Fingers rest in a cascade: on a surface they are nearly flat (knuckle about 5–11°, middle joint 12–18°, tip 5–8°), flexing a little more from index to pinky, and then drape over the curve of the thigh. Solve it by contact: lower the palm until its faces first touch the cloth, then back off 2 mm. Curl each finger from the cascade in 2° steps until it touches the cloth (at most about +30°). A finger that starts in the cloth opens at most about 8–12°; if it is still in, raise the hand 2 mm and solve again, never bend it backwards. Give asking gestures the same cascade, softer, and key the finger snapshot (rest or open) with every gesture key.
- **Check:** `scripts/check_lap.py` on every frame: hand faces vs trouser faces as real triangles. Run it with `selftest` first: it must flag the resting hands when the trousers are lifted 4 cm.

### 47. Point inside/outside tests on cloth gave wrong answers in both directions (found while fixing 46)
- **Seen:** a solver that used the nearest-face normal said fingers 10 cm above the thigh were "inside". A ray-parity version said the same; the triangle-overlap check disagreed with both.
- **Cause:** trousers are an open, layered mesh. Far from the surface the nearest-face normal is no guide, and a ray can leave through an inner layer.
- **Fix:** test contact with the same triangle overlap the check uses: label the hand's faces per finger and palm by distance to their bones, with the hand lifted in the air. For a one-mesh body, label lap faces as everything far from both arms. Solve against those faces. A solver and a check that measure differently will disagree, and the check is the one the reviewer agrees with.

### 48. A held prop parked at head height for the whole episode
- **Seen:** the slip-pad hand stayed raised beside the character's head in every shot, the elbow thrust back ("why is he in this posture").
- **Cause:** an earlier episode's short wind-up pose was reused as the hold pose for the whole episode.
- **Fix:** between gestures, a held prop rests where a real person keeps it. A pad or phone sits in the hand on the lap or thigh, near the knee, palm in and up, so the prop is visible. Raise it only for the line that needs it, and solve the grip in a pose clear of the lap (the grip is in the hand's own space).

---

## Audience data (after posting)

### 29. Good reach, but almost nobody saw the offer
- **Seen:** a 53 s dialogue reel got about 3x the account's usual reach, almost all from non-followers. Average watch time was 14 s, and the WhatsApp number only appeared on the end card at 49 s. Shares and saves were 0.
- **Cause:** the story held people for the problem set-up, but the product name came at 10 s, the product on screen at 17 s and the call to action at 49 s, long after most viewers had left.
- **Fix:** a 30 s cut built from the same rendered frames, with no new render. Keep the hook line, the product line, the two lines that show the product working and the closing call-to-action shot, and drop the set-up chatter. Cut only at dialogue pauses (find them with silence detection on the voice stem, -38 dB, 80 ms) and at shot boundaries, so picture and voice stay in sync. Cut the final mix at the same frame numbers with 25–30 ms fades. Add an optional small contact strip in the lower third (above the platform caption zone, about 470 px from the bottom on 1080x1920, clear of the right-hand button column) that hides when the end card starts.
- **Check:** transcribe the cut (whisper.cpp large-v3-turbo handles Urdu) and confirm every line is complete. Frame count of the cut = the sum of the kept pieces; audio duration must match it exactly.
