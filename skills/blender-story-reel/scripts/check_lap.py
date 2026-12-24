"""Hands (and props resting on a lap) vs the character's own trousers, every frame: resting fingertips must stop AT the
cloth, never sink into it. Tests real triangles (BVH overlap), not points: single-point inside/outside tests against an
open cloth mesh give wrong answers both ways (fingers 10 cm away reported "inside", sunk fingers reported clear).

Usage:  blender -b scene.blend -P check_lap.py -- config.json [selftest]

config.json:
{
  "frames": [1, 1254], "step": 1,
  "pairs": [
    {"label": "old man R hand", "hand": [{"object": "GEO-fingers"}, {"object": "GEO-glove"}],
                                "lap":  [{"object": "GEO-pants"}]},
    {"label": "boy L hand", "hand": [{"object": "GEO-body", "groups": ["Finger", "Hand"], "suffix": ".L"}],
                            "lap":  [{"object": "GEO-pants"}]},
    {"label": "one-mesh body L hand", "hand": [{"object": "GEO-body", "groups": ["fing_", "hand_"], "suffix": "_L"}],
                                      "lap":  [{"object": "GEO-body", "not_groups": ["fing_", "hand_", "arm"]}]}
  ]
}
A part with "groups" keeps the faces whose vertices' dominant vertex group contains one of them (and ends with "suffix");
"not_groups" keeps the faces with none of them. Bodies deformed by a mesh-deform cage may carry few bone weights:
check the printed face counts, and label faces by distance to the finger bones instead if a count is tiny.
selftest raises every lap surface 4 cm after evaluation: resting hands MUST then be flagged, or the check is broken.
(Moving the lap object does nothing when it follows the body through deform modifiers.)
Prints FACES, FLAG lines and LAP_SUMMARY.
"""
import bpy, sys, json, bmesh
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(A[0])); LIFT = 0.04 if 'selftest' in A else 0.0
sc = bpy.context.scene
F0, F1 = cfg.get('frames', [sc.frame_start, sc.frame_end]); STEP = cfg.get('step', 1)
for o in bpy.data.objects:                 # speed: measure on the cage (surfaces move < 2 mm)
    for m in getattr(o, 'modifiers', []):
        if m.type == 'SUBSURF': m.show_viewport = False
def keep_fn(part):
    g, suf, ng = part.get('groups'), part.get('suffix', ''), part.get('not_groups')
    if g: return lambda name: any(k in name for k in g) and name.endswith(suf)
    if ng: return lambda name: not any(k in name for k in ng)
    return None
def tree(part, dg, dz=0.0):
    o = bpy.data.objects[part['object']]; keep = keep_fn(part)
    ev = o.evaluated_get(dg); me = ev.to_mesh(); bm = bmesh.new(); bm.from_mesh(me)
    bm.transform(Matrix.Translation((0, 0, dz)) @ o.matrix_world)
    if keep and o.vertex_groups:
        dl = bm.verts.layers.deform.verify(); names = [g.name for g in o.vertex_groups]
        def ok(v):
            d = v[dl]
            if not d: return False
            gi = max(d.items(), key=lambda kv: kv[1])[0]
            return gi < len(names) and keep(names[gi])
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(ok(v) for v in f.verts)], context='FACES_ONLY')
    n = len(bm.faces); t = BVHTree.FromBMesh(bm) if n else None; bm.free(); ev.to_mesh_clear(); return t, n
sc.frame_set(F0); dg = bpy.context.evaluated_depsgraph_get()
print("FACES", {p['label']: [tree(h, dg)[1] for h in p['hand']] + ['|'] + [tree(l, dg)[1] for l in p['lap']] for p in cfg['pairs']})
worst = {}
for f in range(F0, F1 + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for p in cfg['pairs']:
        if any(bpy.data.objects[h['object']].hide_render for h in p['hand']): continue
        hs = [tree(h, dg)[0] for h in p['hand']]; ls = [tree(l, dg, LIFT)[0] for l in p['lap']]
        hit = sum(len(a.overlap(b)) for a in hs for b in ls if a and b)
        if hit:
            print(f"FLAG lap f{f} {p['label']}: {hit} triangle pairs")
            worst[p['label']] = max(worst.get(p['label'], (0, 0)), (hit, f))
print("LAP_SUMMARY", {k: f"max {v[0]} pairs at f{v[1]}" for k, v in worst.items()} or "clean")
