# Blender Studio characters: practical notes

Free CC-BY characters from studio.blender.org. Attribution is legally required. Put "Characters: Snow, Vincent, Einar © Blender Foundation | studio.blender.org (CC-BY)" in the post caption, unless the client wants it on screen.

## Snow (Rigify-style)

- **Arm and leg FK:** `FK-UpperArm.L/R`, `FK-Forearm.L/R`, `FK-Wrist.L/R`, `FK-Thigh.L/R`, `FK-Knee.L/R`, `FK-Foot.L/R`.
- **IK/FK switch:** the `Properties` bone, keys `ik_left_upperarm`… Set it to 0 for FK posing.
- **Fingers:** `FK-Finger_(Index|Middle|Ring|Pinky)[123].L/R`, `FK-Finger_Thumb[23].L/R`.
- **Face:** jaw `Jaw` (0 = closed), lip corners `ACT-Lips_Corner.L/R`, upper lids `MSTR-Eyelid_Upper.L/R`.
- **Look:** Pixar-like; it reads well as a young South Asian man with warm brown skin and black hair.

## Vincent (BlenRig)

- **FK bones:** `arm_fk_L`, `forearm_fk_L`, `hand_fk_L`, `thigh_fk_L`, `shin_fk_L`, `foot_fk_L` (and `_R`).
- **IK/FK:** per-limb property bones (`properties_arm_L` → `ik_arm_L`…).
- **Gotcha:** `hand_fk_*` has a COPY_TRANSFORMS from the IK pivot. Mute it, or hand poses never take.
- **Fingers:** `fing_(ind|mid|ring|lit)_[234]_L/R`, `fing_thumb_[23]_L/R`.
- **Mouth:** jaw via `mouth_ctrl` location (down = open). The corner control `mouth_corner_L/R` moves **opposite** to the Rigify rigs.
- **Gotcha:** the file has a large backdrop that pushes auto-framed cameras far away; hide it.
- **Look:** remove the glasses if the brief has none. A thin beard may not read at phone size.

## Einar (Rigify-style, realistic proportions)

- **Robotic left arm:** to make him fully human, mirror the right arm and its bones (a new `HUM-…L` chain), patch the jacket shoulder, and delete every robot part.
- **Fingers:** the FK chain drives the deform bones (`ORG-` copies `FK-`). On the mirrored left arm the `HUM-` chain is the live one.
- **Wrist axes (measured from the knuckles and checked by rendering the open hand from both sides):** right `FK-Wrist.R`: the palm faces local **+X**; on the mirrored left `HUM-Wrist.L` the palm faces **-X**. On both, the thumb side is local **-Z** and Y runs along the fingers. A **positive** local-X rotation flexes every finger bone (both hands), although `finger_sign()`-style heuristics return -1 here. An earlier version of this note had all three backwards, which put the phone on the back of his hand with the fingers bent backwards and the thumb pointing down.
- **Hands:** the hand-back is a separate `GEO-einar_glove(.L)` mesh. With the finger material it renders pale beige next to dark fingers and reads as stumps. Tint it (see hands-and-grips.md).
- **Bald look:** hide `GEO-einar_hair` **and** `GEO-einar_hair.messy`, and hide the `*.proxy` groom meshes. Keep the beard, eyebrows and lashes.
- **Other gotchas:**
  - The finger material has a "grease" mask; zero it for a clean look.
  - The eyelid ACTION constraints have no target; mute them or the eyes stay shut.
  - His narrow eyes read as closed behind glasses; lift the upper lids.
  - The jacket sleeve buttons float off a moving arm; hide them.
- **Style:** more realistic than Snow or Vincent. Keep him in a shared look (similar skin shader settings) or pick another cartoon character.

## All three

- **Groom density:** hair curves look thin at phone size, so raise the strand radius.
- **Colour:** tune skin and cloth under the shot lighting you will actually render with, not under a separate bright review rig, or the albedos will not transfer.
