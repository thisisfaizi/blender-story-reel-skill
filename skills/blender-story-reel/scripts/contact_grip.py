"""Contact grip helpers, imported by a build script (not run on their own).

  solve_finger(rig, chain, flex, solids, radius)  curl one finger until it TOUCHES the prop, never into it.
      Fingers are capsules around their bones (radius = finger thickness / 2, about 8-10 mm); the prop is a Solid:
      a box (phone, card, paper stack: Solid(obj, 'box')) or a cylinder (glass: Solid(obj, 'cyl', rad=, hh=)).
      A finger that starts inside the prop opens until it is clear. Thumbs: cap hi (~35 deg) so a thumb with nothing
      to touch does not fold into the palm, and allow lo down to about -60 deg so it can lift onto the prop.
  lift_clear(props, skins, direction, skip=('Thumb',))  move a held prop along the palm normal until it no longer
      intersects the hand mesh (rests ON the palm). Pass skip for the parts that will close on top of it.

  open_until_clear(rig, chain, flex, props, skins)  final mesh-level pass: open a finger (thumb first) in 2 deg steps
      until no prop triangle cuts the skin. Needed where a glove or sleeve is thicker than the finger capsule.

Order that works: place the prop -> straighten the fingers -> lift_clear -> solve each finger -> open_until_clear
-> key the result.
Unhide keyed-hidden props while solving: Blender does not evaluate a hidden object, so its matrix is stale.
For a prop parented to a bone, re-place it by recomputing its world matrix from the bone (set parent None, set
matrix_world, re-parent with the world matrix kept) rather than multiplying an existing matrix_world.
"""
import bpy, math
from mathutils import Vector, Matrix

def box_sd(q, half):
    d = Vector((abs(q.x) - half[0], abs(q.y) - half[1], abs(q.z) - half[2]))
    return Vector((max(d.x, 0), max(d.y, 0), max(d.z, 0))).length + min(max(d.x, d.y, d.z), 0.0)

def cyl_sd(q, rad, hh):
    dr = math.hypot(q.x, q.y) - rad; dz = abs(q.z) - hh
    return math.hypot(max(dr, 0), max(dz, 0)) + min(max(dr, dz), 0.0)

class Solid:
    """a prop as a solid in its local space: kind 'box' (half extents) or 'cyl' (radius, half height, axis = local Z)"""
    def __init__(self, obj, kind='box', half=None, rad=None, hh=None, min_half=0.0004):
        self.obj = obj; self.kind = kind
        if kind == 'box':
            h = half or [d / 2 for d in obj.dimensions]
            self.half = [max(x, min_half) for x in h]
        else:
            self.rad = rad; self.hh = hh
    def sd(self, p_world):
        q = self.obj.matrix_world.inverted() @ p_world
        return box_sd(q, self.half) if self.kind == 'box' else cyl_sd(q, self.rad, self.hh)

def chain_clearance(rig, chain, solids, samples=6):
    W = rig.matrix_world; m = 9.0
    for b in chain:
        pb = rig.pose.bones[b]; h = W @ pb.head; t = W @ pb.tail
        for k in range(samples):
            p = h.lerp(t, k / (samples - 1))
            for s in solids: m = min(m, s.sd(p))
    return m

def solve_finger(rig, chain, flex, solids, radius, gap=0.0015, step=math.radians(2.0),
                 lo=math.radians(-30), hi=math.radians(100), weights=None, upd=None):
    """curl `chain` (bone names, root to tip) from its current pose: as far as it goes while every point of the
    finger axis stays at least radius+gap away from every solid. flex(pose_bone, angle) bends one joint toward the palm.
    Returns the chosen extra angle (negative = had to open) and the final clearance."""
    upd = upd or (lambda: bpy.context.view_layer.update())
    w = weights or [1.0] * len(chain)
    pbs = [rig.pose.bones[b] for b in chain]
    base = [(pb.rotation_mode, pb.rotation_quaternion.copy(), pb.rotation_euler.copy()) for pb in pbs]
    def setc(a):
        for pb, (mode, q, e), wk in zip(pbs, base, w):
            pb.rotation_quaternion = q; pb.rotation_euler = e
            flex(pb, a * wk)
        upd()
    need = radius + gap
    a = 0.0; setc(a); c = chain_clearance(rig, chain, solids)
    if c < need:                       # starts inside or too close: open until clear
        while a > lo:
            a -= step; setc(a); c = chain_clearance(rig, chain, solids)
            if c >= need: break
        return a, c
    while a + step <= hi:              # curl until the next step would touch
        setc(a + step); c2 = chain_clearance(rig, chain, solids)
        if c2 < need: break
        a += step; c = c2
    setc(a); return a, c

def _bvh(o, dg, skip=()):
    """world BVH of the evaluated mesh; skip = vertex-group name parts whose faces are left out (e.g. the thumb)"""
    import bmesh
    from mathutils.bvhtree import BVHTree
    ev = o.evaluated_get(dg); me = ev.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    if skip and o.vertex_groups:
        dl = bm.verts.layers.deform.verify(); names = [g.name for g in o.vertex_groups]
        def skipped(v):
            d = v[dl]
            if not d: return False
            gi = max(d.items(), key=lambda kv: kv[1])[0]
            return gi < len(names) and any(k in names[gi] for k in skip)
        kill = [f for f in bm.faces if any(skipped(v) for v in f.verts)]
        import bmesh as _b; _b.ops.delete(bm, geom=kill, context='FACES_ONLY')
    t = BVHTree.FromBMesh(bm); bm.free(); ev.to_mesh_clear(); return t

def lift_clear(props, skins, direction, step=0.0015, max_steps=24, skip=()):
    """move the held prop(s) along `direction` (world, e.g. the palm normal) in small steps until no face of the prop
    intersects any skin mesh: the prop rests ON the hand instead of sinking into the palm. Returns the distance moved."""
    hid = [(o, o.hide_viewport) for o in props]
    for o, _ in hid: o.hide_viewport = False
    d = direction.normalized(); moved = 0.0
    for k in range(max_steps + 1):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        st = [_bvh(s, dg, skip) for s in skins]
        hit = sum(len(_bvh(p, dg).overlap(t)) for p in props for t in st)
        if not hit: break
        for o in props:
            if o.parent is None or o.parent_type == 'BONE' or o.parent.type == 'ARMATURE':
                o.matrix_world = Matrix.Translation(d * step) @ o.matrix_world
        moved += step
    for o, h in hid: o.hide_viewport = h
    bpy.context.view_layer.update()
    return moved, hit

def open_until_clear(rig, chain, flex, props, skins, step=math.radians(2.0), max_steps=20, upd=None, skip=()):
    """final mesh-level pass: the capsule solve can pass while a thick glove or sleeve still cuts the prop.
    Open `chain` in small steps until no triangle of the props intersects the skin meshes. Returns degrees opened."""
    upd = upd or (lambda: bpy.context.view_layer.update())
    pbs = [rig.pose.bones[b] for b in chain]; k = 0
    for k in range(max_steps + 1):
        upd(); dg = bpy.context.evaluated_depsgraph_get()
        st = [_bvh(s, dg, skip) for s in skins]
        if not sum(len(_bvh(p, dg).overlap(t)) for p in props for t in st): break
        if k == max_steps: break
        for pb in pbs: flex(pb, -step)
    return math.degrees(step) * k
