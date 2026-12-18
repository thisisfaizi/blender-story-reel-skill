"""Numeric intersection pass over a whole animation: held props vs their owner's body, hands/legs vs furniture.

Usage:  blender -b scene.blend -P check_overlap.py -- config.json

config.json:
{
  "step": 6,                                   # check every Nth frame
  "characters": {                              # name -> rig object and the bones used as hand/knee locations
    "a": {"rig": "RIG-Snow", "wrists": ["FK-Wrist.L", "FK-Wrist.R"], "knees": ["FK-Knee.L", "FK-Knee.R"]}
  },
  "props": {"PROP-phone_a": "a"},              # held prop object -> owner
  "furniture_keywords": ["chair", "table", "bench", "stool"],
  "seat_keywords": ["bench", "stool"],         # leg contact with these is normal sitting, not flagged
  "shots": [{"id": "S01", "f0": 1, "f1": 60, "chars": ["a"]}],   # optional; default = all characters, whole range
  "prop_wrist_max": 0.16, "hand_radius": 0.13, "knee_radius": 0.28, "knee_min_z": 0.47
}
Prints FLAG lines and "OVERLAP_DONE flags N". Typical allowed flag: trousers compressing into a chair seat.
"""
import bpy, sys, json, bmesh
from mathutils.bvhtree import BVHTree

cfg = json.load(open(sys.argv[sys.argv.index('--') + 1]))
sc = bpy.context.scene
STEP = cfg.get('step', 6)
CH = cfg['characters']
SH = cfg.get('shots') or [{'id': 'ALL', 'f0': sc.frame_start, 'f1': sc.frame_end, 'chars': list(CH)}]
FKEY = [k.lower() for k in cfg.get('furniture_keywords', ['chair', 'table', 'bench'])]
SEAT = [k.lower() for k in cfg.get('seat_keywords', ['bench'])]
PW, HR, KR, KZ = cfg.get('prop_wrist_max', 0.16), cfg.get('hand_radius', 0.13), cfg.get('knee_radius', 0.28), cfg.get('knee_min_z', 0.47)


def body_meshes(rig):
    return [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render
            and (o.parent == rig or any(m.type == 'ARMATURE' and m.object == rig for m in o.modifiers))]


def bvh(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    t = BVHTree.FromBMesh(bm); bm.free(); ev.to_mesh_clear()
    return t


FURN = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and any(k in o.name.lower() for k in FKEY)]
BODY = {n: body_meshes(bpy.data.objects[c['rig']]) for n, c in CH.items()}
print("FURN", [o.name for o in FURN][:30])
flags = 0
for s in SH:
    for f in range(s['f0'], s['f1'] + 1, STEP):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for n in s.get('chars', list(CH)):
            c = CH[n]; rig = bpy.data.objects[c['rig']]
            wrists = [rig.matrix_world @ rig.pose.bones[b].head for b in c['wrists']]
            knees = [rig.matrix_world @ rig.pose.bones[b].head for b in c.get('knees', [])]
            bt = {o.name: bvh(o, dg) for o in BODY[n]}
            for pn, owner in cfg.get('props', {}).items():
                po = bpy.data.objects.get(pn)
                if owner != n or not po or po.hide_render or po.scale.length < 1e-4: continue
                pt = bvh(po, dg); cen = po.matrix_world.to_translation()
                dmin = min((cen - w).length for w in wrists)
                for bn, t in bt.items():
                    pairs = pt.overlap(t)
                    if pairs and (dmin > PW or any(k in bn.lower() for k in ('pants', 'trouser', 'leg', 'shalwar'))):
                        print(f"FLAG prop {s['id']} f{f} {pn} x {bn} pairs={len(pairs)} wrist_d={dmin:.2f}"); flags += 1
            for fo in FURN:
                ft = bvh(fo, dg); seat = any(k in fo.name.lower() for k in SEAT)
                for o in BODY[n]:
                    pairs = bt[o.name].overlap(ft)
                    if not pairs: continue
                    me = o.evaluated_get(dg).to_mesh(); bad_hand = bad_leg = 0
                    for i, _ in pairs[:2000]:
                        p = o.matrix_world @ me.polygons[i].center
                        if min((p - w).length for w in wrists) < HR: bad_hand += 1
                        elif not seat and p.z > KZ and any((p - k).length < KR for k in knees): bad_leg += 1
                    o.evaluated_get(dg).to_mesh_clear()
                    if bad_hand or bad_leg:
                        print(f"FLAG furn {s['id']} f{f} {n}:{o.name} x {fo.name} hand={bad_hand} leg={bad_leg}"); flags += 1
print("OVERLAP_DONE flags", flags)
