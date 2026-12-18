# Hands and grips

Hands caused most of the reviewer's corrections. A hand looks wrong for one of four reasons: a colour break, uniform over-curl, a backwards thumb, or a prop on the wrong side of the hand.

## 1. Look for a colour break first

Before touching bones, render a close-up of every character's hand under shot light and compare them.
- If the back of one character's hand differs from its fingers (a separate glove, cuff or palm mesh with its own colour), the fingers read as stumps at phone size.
- Fix it by giving that mesh a copy of the finger material with a MULTIPLY mix on Base Color, tuned until the tones match.

```python
fm = bpy.data.materials['<finger material>']; gm = fm.copy(); nt = gm.node_tree
bs = nt.nodes['<Principled BSDF name>']
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
nt.links.new(bs.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (0.45, 0.26, 0.19, 1)
nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
for s in bpy.data.objects['<hand-back mesh>'].material_slots: s.material = gm
```

## 2. Find the real palm side and curl axis numerically

Do not assume an axis. Rigs differ, and the left and right hands of one rig can differ (for example, a mirrored arm chain).

```python
# move the middle fingertip by a test curl; the axis it moves along (in wrist space) is the palm normal
tip0 = wrist_inv @ (rig.matrix_world @ mid3.tail)
for pb in (mid1, mid2, mid3): local_rot(pb, (1, 0, 0), sign * radians(45))
tip1 = wrist_inv @ (rig.matrix_world @ mid3.tail)   # e.g. x went 0.04 -> -0.09: the palm faces -X
```

Also check which chain drives the deform bones: look at the constraints on `ORG-`/`DEF-` (for example `COPY_TRANSFORMS` from `FK-…`). Posing a chain that drives nothing changes nothing.

Check the bone `rotation_mode` before resetting rotations in a probe. Resetting `rotation_quaternion` on an XYZ-euler bone silently does nothing.

## 3. Graded curls, solved against the prop

Real grips are not uniform. Starting points (degrees, per phalanx 1/2/3):

| Grip | Knuckle | Middle | Tip | Thumb |
|---|---|---|---|---|
| Phone across palm | 0–10 | 50–70 | 20 | swing base ~30–45° to lie along the phone's side |
| Glass in fist (r ≈ 3 cm) | 20–30 | 40–50 | 20–30 | opposes the fingers on the far side |
| Relaxed open hand | 5–10 | 10–15 | 5–10 | slight |

Then run `scripts/solve_grip.py`. It places the prop on the palm side and grid-searches the curls for zero BVH overlap, with the fingertips just past the prop's front face. It then solves the thumb the same way.

## 4. The thumb

- Pose the thumb's **base** bone (`Thumb1`) to swing it. Curling only `Thumb2`/`Thumb3` about the finger axis often folds it backwards.
- Accept a thumb pose only after viewing it from every shot camera that sees the hand. A thumb that looks right from the front can point at the camera like a stump from the side.

## 5. Props in hand

- **Phone:** lies across the palm, with the screen facing the character or the camera as the story needs, and the fingers over the far edge. Parent it to the wrist bone, keeping its world matrix.
- **Glass:** stands upright. Its axis follows the wrist's thumb-side axis (flip it if it points down), and it is offset along the palm normal. Key the fingers open → closed over about 0.5 s when it is picked up, and only in that shot.
- **Gestures with the free hand:** the gesture pose dict = holding pose + the gesturing arm. Otherwise the holding arm snaps back to rest and the prop dangles at the knee.

## 6. Verify

- Close-up camera per wrist: place it at `hand + (shot_cam - hand).normalized() * 0.4–0.5 m`, looking at the hand. Render it for each shot direction.
- `scripts/check_overlap.py`: the prop must not intersect the owner's body away from the wrists.
- Viewer test: would someone instantly say "he is holding a phone/glass"?
