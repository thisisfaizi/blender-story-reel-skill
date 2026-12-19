"""Catch "motor" arms: a forearm or wrist that spins about its own axis between two gesture keys.

Usage:  blender -b scene.blend -P check_twist.py -- config.json

config.json:
{
  "frames": [1, 1564],            # range to scan
  "step": 2,                      # sample every N frames
  "max_deg_per_frame": 6,         # twist faster than this is flagged (6 deg/frame = 180 deg/s at 30 fps)
  "max_total_deg": 100,           # twist summed over one continuous move is flagged above this
  "bones": {"RIG-name": ["FK-Forearm.R", "FK-Wrist.R"], "RIG-other": ["forearm_fk_L", "hand_fk_L"]}
}
Measures only the twist part (swing-twist about the bone's own Y axis) of each bone's local rotation, so bending an
elbow or raising an arm is not flagged; turning the forearm or hand around itself is. A human forearm and wrist turn
about 150-180 degrees in total, and much less in a casual gesture. A pose transition that needs more means the two
poses roll the hand opposite ways: build the second pose from the first (aim with minimal swing, no palm re-roll).
Prints FLAG lines and TWIST_DONE <flags>.
"""
import bpy, sys, json, math

cfg = json.load(open(sys.argv[sys.argv.index('--') + 1]))
sc = bpy.context.scene
f0, f1 = cfg.get('frames', [sc.frame_start, sc.frame_end]); step = cfg.get('step', 2)
RATE = cfg.get('max_deg_per_frame', 6.0); TOTAL = cfg.get('max_total_deg', 100.0)
flags = 0
for rig_name, bones in cfg['bones'].items():
    rig = bpy.data.objects[rig_name]
    for b in bones:
        pb = rig.pose.bones[b]; prev = None; run = 0.0; run_start = None
        for f in range(f0, f1 + 1, step):
            sc.frame_set(f); q = pb.matrix_basis.to_quaternion()
            if prev is not None:
                tw = math.degrees(prev.rotation_difference(q).to_swing_twist('Y')[1])
                tw = (tw + 180) % 360 - 180
                rate = abs(tw) / step
                if rate > RATE:
                    flags += 1; print(f"FLAG rate {rig_name}:{b} f{f - step}-{f} {rate:.1f} deg/frame")
                if abs(tw) > 0.5:
                    run_start = run_start or f - step; run += tw
                else:
                    if abs(run) > TOTAL:
                        flags += 1; print(f"FLAG total {rig_name}:{b} f{run_start}-{f} {run:.0f} deg")
                    run = 0.0; run_start = None
            prev = q
        if abs(run) > TOTAL:
            flags += 1; print(f"FLAG total {rig_name}:{b} f{run_start}-{f1} {run:.0f} deg")
print("TWIST_DONE", flags)
