"""Solid-body check over EVERY frame: nothing may pass through anything. Replaces the old wrist-exempt overlap pass.

Usage:  blender -b scene.blend -P check_solids.py -- config.json [step] [f0] [f1]

  prop    held prop vs the holder's skin: BVH triangle overlap, NO exemption near the wrist (a grip touches, it
          does not intersect). Also checks children of the prop (screens, labels, bands).
  box     finger bone points inside a box prop (a finger hidden inside the phone body).
  limb    arm/hand skin more than `depth` inside the own torso/head surface (also mid-transition: run step 1).
          Body parts come from the REST pose by nearest bone, not vertex groups: some rigs deform the body with a
          mesh-deform cage and carry no bone weights. The shoulder half of the upper arm is skipped (armpit contact).
  read    from the shot camera: a limb's root joint hidden behind the own torso while the rest of the limb shows in
          front of it = the arm seems to come out of the chest, even with no 3D intersection.
  brow    eyebrow hair segments crossing glasses rims;  glass: rims/temples cutting the head (nose, ears).

config.json:
{
  "characters": {
    "a": {"rig": "RIG-Snow", "uarm": ["FK-UpperArm.L", "FK-UpperArm.R"], "farm": ["FK-Forearm.L", "FK-Forearm.R"],
          "hand": ["FK-Wrist.L", "FK-Wrist.R"], "thigh": ["FK-Thigh.L", "FK-Thigh.R"], "knee": ["FK-Knee.L", "FK-Knee.R"],
          "foot": ["FK-Foot.L", "FK-Foot.R"], "chest": "FK-Chest", "neck": "FK-Neck", "head": "FK-Head",
          "fingers_re": "^FK-Finger_(Index|Middle|Ring|Pinky)[123]\\\\.[LR]$|^FK-Finger_Thumb[23]\\\\.[LR]$"}
  },
  "held": {"PROP-phone": "a"},          # prop -> owner
  "boxes": ["PROP-phone"],              # held props that are solid boxes (finger points must stay outside)
  "shots": [{"id": "S01", "f0": 1, "f1": 60, "chars": ["a"], "cam": "CAM-S01"}],   # optional
  "glasses": {"rims": ["GEO-glasses_rim.L", "GEO-glasses_temple.L"], "brows": ["GEO-eyebrows"], "head": "GEO-head", "owner": "a"},
  "skip_torso_words": ["eye", "teeth", "tongue", "hair", "brow", "lash", "beard", "stache", "pants", "shoe", "boot", "finger", "glove", "sleeve"],
  "depth": 0.02
}
Prints FLAG lines grouped into frame ranges, then "SOLIDS_DONE flags N". Make it FAIL on the frame a reviewer
reported before trusting it to pass a fix. A flag may be allowed only after you project its vertices onto the
rendered still and see nothing pass through (typical: a sleeve pressed against the side of a vest when the arm rests
on the body). Never allow one from the numbers alone.
"""
import bpy, sys, json, re, bmesh
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(A[0]))
STEP = int(A[1]) if len(A) > 1 else 1
sc = bpy.context.scene
F0 = int(A[2]) if len(A) > 2 else sc.frame_start; F1 = int(A[3]) if len(A) > 3 else sc.frame_end
CH = cfg['characters']
SH = cfg.get('shots') or [{'id': 'ALL', 'f0': sc.frame_start, 'f1': sc.frame_end, 'chars': list(CH)}]
HELD = cfg.get('held', {}); BOXES = set(cfg.get('boxes', []))
SKIP = tuple(cfg.get('skip_torso_words', ['eye', 'teeth', 'tongue', 'gums', 'hair', 'brow', 'lash', 'beard', 'stache',
                                          'pants', 'shoe', 'boot', 'finger', 'glove', 'sleeve', 'prop']))
NOARM = ('eye', 'cornea', 'teeth', 'tongue', 'gums', 'hair', 'brow', 'lash', 'stache', 'beard')
DEPTH = cfg.get('depth', 0.02); NEAR = 0.10
RIG = {n: bpy.data.objects[c['rig']] for n, c in CH.items()}
for o in bpy.data.objects:                 # speed: measure without subdivision
    for m in getattr(o, 'modifiers', []):
        if m.type == 'SUBSURF': m.show_viewport = False
def shot_of(f): return next((s for s in SH if s['f0'] <= f <= s['f1']), None)
def owned(n):
    r = RIG[n]
    return [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.name not in HELD
            and (o.parent == r or any(m.type == 'ARMATURE' and m.object == r for m in o.modifiers))]
OWN = {n: owned(n) for n in CH}
def seg_d(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9))); return (p - (a + ab * t)).length
TORSO, ARMV = {}, {}
for n, c in CH.items():                    # rest-pose classification by nearest bone
    r = RIG[n]; W = r.matrix_world; B = r.data.bones
    def segs(names): return [(W @ B[b].head_local, W @ B[b].tail_local) for b in names if b in B]
    arm = list(c['uarm']) + list(c['farm']) + list(c['hand'])
    arm += [ch.name for h in c['hand'] if h in B for ch in B[h].children_recursive]
    tor = [c['chest'], c['neck'], c['head']]; pb = B.get(c['chest'])
    for _ in range(3):
        pb = pb.parent if pb else None
        if pb and pb.length > 0.03: tor.append(pb.name)
    S = [('arm', s) for s in segs(arm)] + [('leg', s) for s in segs(list(c['thigh']) + list(c['knee']) + list(c['foot']))] + [('tor', s) for s in segs(tor)]
    uarm = {tuple(W @ B[b].head_local): W @ B[b].tail_local for b in c['uarm'] if b in B}
    side = {}
    for i in (0, 1):
        for b in [c['uarm'][i], c['farm'][i], c['hand'][i]] + ([x.name for x in B[c['hand'][i]].children_recursive] if c['hand'][i] in B else []):
            if b in B: side[tuple(W @ B[b].head_local)] = i
    r.data.pose_position = 'REST'; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    TORSO[n], ARMV[n] = {}, {}
    for o in OWN[n]:
        nm = o.name.lower()
        if any(k in nm for k in NOARM): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world; cls = []; av = []
        for v in me.vertices:
            p = M @ v.co; k, (sa, sb) = min(S, key=lambda ks: seg_d(p, *ks[1])); cls.append(k == 'tor')
            if k == 'arm':
                if tuple(sa) in uarm and (p - sa).dot(sb - sa) / (sb - sa).length_squared < 0.5: continue
                av.append((v.index, side.get(tuple(sa), 0)))
        if not any(k in nm for k in SKIP): TORSO[n][o.name] = cls
        if av: ARMV[n][o.name] = av
        ev.to_mesh_clear()
    r.data.pose_position = 'POSE'; bpy.context.view_layer.update()
def mesh_bvh(o, dg, keep=None):
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    if me is None: ev.to_mesh_clear(); return None
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    if keep is not None and len(keep) == len(bm.verts):
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(keep[v.index] for v in f.verts)], context='FACES_ONLY')
    bm.normal_update(); t = BVHTree.FromBMesh(bm) if bm.faces else None
    bm.free(); ev.to_mesh_clear(); return t
FRE = {n: re.compile(c['fingers_re']) for n, c in CH.items() if c.get('fingers_re')}
def finger_pts(n, hand):
    r = RIG[n]; out = []
    for pb in r.pose.bones:
        if n in FRE and FRE[n].match(pb.name) and pb.name[-1] == hand[-1]:
            h = r.matrix_world @ pb.head; t = r.matrix_world @ pb.tail; out += [h, h.lerp(t, 0.5), t]
    return out
GL = cfg.get('glasses')
flags = {}
def flag(kind, key, f, msg): flags.setdefault((kind, key), []).append((f, msg))
for f in range(F0, F1 + 1, STEP):
    s = shot_of(f)
    if not s: continue
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for n in s['chars']:
        r = RIG[n]; c = CH[n]
        props = [bpy.data.objects.get(p) for p, ow in HELD.items() if ow == n]
        props = [p for p in props if p and not p.hide_render]
        if props:
            skin = {o.name: mesh_bvh(o, dg) for o in OWN[n]}
            for po in props:
                for part in [po] + [x for x in po.children_recursive if x.type == 'MESH' and not x.hide_render]:
                    pt = mesh_bvh(part, dg)
                    for sn, st in skin.items():
                        if pt and st:
                            ov = pt.overlap(st)
                            if ov: flag('prop', f"{n}:{part.name} x {sn}", f, len(ov))
                if po.name in BOXES:
                    Mi = po.matrix_world.inverted(); hx, hy, hz = [d / 2 for d in po.dimensions]
                    for hb in c['hand']:
                        for p in finger_pts(n, hb):
                            q = Mi @ p
                            if abs(q.x) < hx and abs(q.y) < hy and abs(q.z) < hz + 0.002: flag('box', f"{n}:{hb} finger in {po.name}", f, round(q.z, 4))
        tb = [(nm, mesh_bvh(bpy.data.objects[nm], dg, k)) for nm, k in TORSO[n].items()]
        tb = [(nm, t) for nm, t in tb if t]
        deep = {0: [], 1: []}
        for o in OWN[n]:
            if o.name not in ARMV[n]: continue
            ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world; V = me.vertices
            for vi, side in ARMV[n][o.name][::2]:
                if vi >= len(V): continue
                p = M @ V[vi].co
                for tn, t in tb:
                    if tn == o.name and 'body' not in tn.lower(): continue   # clothing vs its own lining/seam
                    hit = t.find_nearest(p, NEAR)
                    if hit[0] is not None and (p - hit[0]).dot(hit[1]) < -DEPTH: deep[side].append(-(p - hit[0]).dot(hit[1]))
            ev.to_mesh_clear()
        for i in (0, 1):
            if len(deep[i]) >= 5: flag('limb', f"{n}:{'LR'[i]} arm skin inside torso/head", f, f"{len(deep[i])} verts, {max(deep[i]) * 100:.1f} cm deep")
        cam = bpy.data.objects.get(s.get('cam', '')) if s.get('cam') else sc.camera
        if cam and tb:
            E = cam.matrix_world.to_translation()
            def blocked(p):
                d = p - E; L = d.length; d = d / L
                return any(t.ray_cast(E, d, L - 0.015)[0] is not None for _, t in tb)
            def over_torso(p):
                d = (p - E).normalized(); return any(t.ray_cast(p + d * 0.015, d, 0.6)[0] is not None for _, t in tb)
            for i in (0, 1):
                for seg in ('uarm', 'farm'):
                    pb = r.pose.bones[c[seg][i]]; a = r.matrix_world @ pb.head; b = r.matrix_world @ pb.tail
                    if seg == 'uarm': a = a.lerp(b, 0.25)
                    if blocked(a) and all(not blocked(m) and over_torso(m) for m in (a.lerp(b, 0.6), a.lerp(b, 0.85))):
                        flag('read', f"{n}:{'LR'[i]} {seg} seems to come out of the body ({cam.name})", f, 'root hidden')
        if GL and GL.get('owner') == n:
            rims = [bpy.data.objects[x] for x in GL.get('rims', []) if x in bpy.data.objects]
            rb = [t for t in (mesh_bvh(o, dg) for o in rims) if t]
            hits = 0
            for bn in GL.get('brows', []):
                bo = bpy.data.objects.get(bn)
                if not bo or bo.type != 'CURVES': continue
                cv = bo.evaluated_get(dg).data; P = [bo.matrix_world @ p.position for p in cv.points]
                for cu in cv.curves:
                    for k in range(cu.first_point_index, cu.first_point_index + cu.points_length - 1):
                        d = P[k + 1] - P[k]; L = d.length
                        if L > 1e-6 and any(t.ray_cast(P[k], d / L, L)[0] is not None for t in rb): hits += 1
            if hits: flag('brow', f"{n}: brow hair through the glasses", f, hits)
            ho = bpy.data.objects.get(GL.get('head', ''))
            if ho:
                ht = mesh_bvh(ho, dg); ov = sum(len(t.overlap(ht)) for t in rb)
                if ov: flag('glass', f"{n}: glasses cut the head (nose/ears)", f, ov)
def ranges(fs):
    fs = sorted(fs); out = []; a = b = fs[0]
    for x in fs[1:]:
        if x - b <= STEP: b = x
        else: out.append((a, b)); a = b = x
    out.append((a, b)); return ', '.join(f"{a}-{b}" if a != b else f"{a}" for a, b in out)
total = 0
for (kind, key), lst in sorted(flags.items()):
    total += len(lst); e = lst[len(lst) // 2]
    print(f"FLAG {kind:5s} {key:55s} frames {ranges([x[0] for x in lst])}  e.g. f{e[0]}: {e[1]}")
print("SOLIDS_DONE flags", total)
