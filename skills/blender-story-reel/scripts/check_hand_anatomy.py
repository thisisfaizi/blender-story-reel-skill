"""Check that a posed hand is anatomically right: thumb on the side you meant, prop in the PALM, fingers bent forwards.

Usage:  blender -b scene.blend -P check_hand_anatomy.py -- config.json

config.json:
{
  "frames": [40, 931, 1366],
  "hands": [
    {"rig": "RIG-einar", "side": "R", "wrist": "FK-Wrist.R",
     "index1": "FK-Finger_Index1.R", "middle1": "FK-Finger_Middle1.R", "middle3": "FK-Finger_Middle3.R",
     "pinky1": "FK-Finger_Pinky1.R", "thumb1": "FK-Finger_Thumb1.R",
     "prop": "PROP-phone", "thumb_up": true}
  ]
}
Give the bone names explicitly (pattern matching picks face or helper bones such as Cheek_Middle1 or DSP-POLE-*).

For each frame and hand it prints:
  palm_local   the wrist-local anatomical palm normal (right: (index-pinky) x fingers; left: fingers x (index-pinky))
  flex         middle fingertip offset along the palm normal; NEGATIVE = fingers bent backwards
  prop_side    prop centre offset along the palm normal; NEGATIVE = prop on the back of the hand
  thumb_z      thumb base height minus pinky knuckle height (world); NEGATIVE = thumb below the pinky
and FLAG lines for every failure, then ANATOMY_DONE <flags>. Run it after posing and before any long render.
"""
import bpy, sys, json
from mathutils import Vector

cfg = json.load(open(sys.argv[sys.argv.index('--') + 1]))
sc = bpy.context.scene
flags = 0
for f in cfg['frames']:
    sc.frame_set(f)
    for h in cfg['hands']:
        r = bpy.data.objects[h['rig']]; W = r.matrix_world; P = r.pose.bones
        hd = lambda n: W @ P[h[n]].head
        w = hd('wrist'); m1 = hd('middle1'); F = (m1 - w).normalized()
        R = hd('index1') - hd('pinky1'); R = (R - F * R.dot(F)).normalized()
        palm = (R.cross(F) if h['side'] == 'R' else F.cross(R)).normalized()
        Mi = (W @ P[h['wrist']].matrix).to_3x3().inverted()
        pl = (Mi @ palm).normalized()
        flex = ((W @ P[h['middle3']].tail) - m1).dot(palm)
        tz = hd('thumb1').z - hd('pinky1').z
        line = f"{f} {h['rig']}:{h['wrist']} palm_local {tuple(round(v, 2) for v in pl)} flex {flex:+.3f} thumb_z {tz:+.3f}"
        bad = []
        if flex < 0: bad.append('fingers bent backwards')
        if h.get('thumb_up') and tz < 0: bad.append('thumb below the pinky')
        if h.get('prop'):
            side = (bpy.data.objects[h['prop']].matrix_world.to_translation() - (w + m1) / 2).dot(palm)
            line += f" prop_side {side:+.3f}"
            if side < 0: bad.append('prop on the back of the hand')
        print("HAND", line)
        for b in bad:
            flags += 1; print("FLAG", f, h['wrist'], b)
print("ANATOMY_DONE", flags)
