"""Solve a natural grip: place a prop across the palm and search graded finger curls (and the thumb) for zero overlap.

Usage:  blender -b scene.blend -P solve_grip.py -- config.json

config.json:
{
  "frame": 1004,
  "rig": "RIG-einar",
  "wrist": "FK-Wrist.R",
  "fingers": {"Index": ["FK-Finger_Index1.R", "FK-Finger_Index2.R", "FK-Finger_Index3.R"], "Middle": [...], "Ring": [...], "Pinky": [...]},
  "thumb": ["FK-Finger_Thumb1.R", "FK-Finger_Thumb2.R", "FK-Finger_Thumb3.R"],
  "hand_meshes": ["GEO-einar_glove", "GEO-einar_fingers"],
  "prop": "PROP-phone",
  "prop_thickness": 0.009,
  "palm_axis": "auto"          # or "+X" / "-X": the wrist-local axis the palm faces
}
Starts from the pose at "frame" (so remove any old curl first). Prints the best curls, the thumb angles and the prop
placement. Apply them in your build script, parent the prop to the wrist, and render close-ups from every shot camera.
"""
import bpy, sys, json, math, bmesh, itertools
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

cfg = json.load(open(sys.argv[sys.argv.index('--') + 1]))
sc = bpy.context.scene; sc.frame_set(cfg['frame'])
r = bpy.data.objects[cfg['rig']]; P = r.pose.bones; W = P[cfg['wrist']]
FING = {k: [P[b] for b in v] for k, v in cfg['fingers'].items()}
ALLF = [p for v in FING.values() for p in v]
T = [P[b] for b in cfg['thumb']]
ph = bpy.data.objects[cfg['prop']]; HALF = cfg.get('prop_thickness', 0.009) / 2
upd = bpy.context.view_layer.update


def local_rot(pb, axis, ang):
    q = Quaternion(Vector(axis), ang)
    if pb.rotation_mode == 'QUATERNION': pb.rotation_quaternion = pb.rotation_quaternion @ q
    else: pb.rotation_euler = (pb.rotation_euler.to_matrix() @ q.to_matrix()).to_euler(pb.rotation_mode)


def finger_sign(pb):   # Rigify-style: positive local X rotation curls toward the palm when bone Z points down
    z = pb.bone.matrix_local.to_3x3() @ Vector((0, 0, 1))
    return 1.0 if z.dot(Vector((0, 0, -1))) > 0 else -1.0


def snap(ps): return {p.name: (p.rotation_mode, p.rotation_quaternion.copy(), p.rotation_euler.copy()) for p in ps}
def restore(ps, s):
    for p in ps:
        m, q, e = s[p.name]
        if m == 'QUATERNION': p.rotation_quaternion = q
        else: p.rotation_euler = e


base = snap(ALLF + T)
Mw = lambda: r.matrix_world @ W.matrix
# palm axis: the side the first middle-finger bone's tip moves to under a small curl. Only the first joint and only
# 10 degrees, measured at that bone's own tail, so curls already in the pose cannot wrap the tip past the palm and
# flip the answer (a 45-degree curl on every joint of an already-curled finger did exactly that).
if cfg.get('palm_axis', 'auto') == 'auto':
    m0 = FING.get('Middle', list(FING.values())[0])[0]
    t0 = Mw().inverted() @ (r.matrix_world @ m0.tail)
    local_rot(m0, (1, 0, 0), finger_sign(m0) * math.radians(10))
    upd(); t1 = Mw().inverted() @ (r.matrix_world @ m0.tail); restore(ALLF, base); upd()
    PS = 1.0 if (t1.x - t0.x) > 0 else -1.0
else:
    PS = 1.0 if cfg['palm_axis'].startswith('+') else -1.0
print("PALM_AXIS", '+X' if PS > 0 else '-X')


def place(along, out):
    M = Mw(); y = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); palm = PS * (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    x = y.cross(palm).normalized(); ph.parent = None
    ph.matrix_world = Matrix.Translation(M.to_translation() + y * along + palm * out) @ Matrix((y, -x, palm)).transposed().to_4x4()


def bvh_of(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    t = BVHTree.FromBMesh(bm); bm.free(); ev.to_mesh_clear(); return t


def overlap():
    upd(); dg = bpy.context.evaluated_depsgraph_get(); pt = bvh_of(ph, dg)
    return sum(len(pt.overlap(bvh_of(bpy.data.objects[n], dg))) for n in cfg['hand_meshes'])


def palm_local(v):
    q = Mw().inverted() @ v; return Vector((PS * q.x, q.y, PS * q.z))


def set_pose(c, th=(0, 0, 0, 0)):
    restore(ALLF + T, base)
    for bs in FING.values():
        for p, a in zip(bs, c): local_rot(p, (1, 0, 0), finger_sign(p) * math.radians(a))
    ax, az, ay, tc = th
    local_rot(T[0], (1, 0, 0), math.radians(ax)); local_rot(T[0], (0, 0, 1), math.radians(az)); local_rot(T[0], (0, 1, 0), math.radians(ay))
    for p in T[1:]: local_rot(p, (1, 0, 0), finger_sign(p) * math.radians(tc))


res = []
for along, out in itertools.product((0.07, 0.085, 0.10), (0.038, 0.044, 0.050)):
    place(along, out)
    for c in itertools.product((0, 10, 20), (30, 50, 70, 90), (20, 40, 60)):
        set_pose(c); ov = overlap()
        tipx = sum(palm_local(r.matrix_world @ bs[-1].tail).x for bs in FING.values()) / len(FING)
        front = out + HALF
        res.append((ov, abs(tipx - front - 0.006), along, out, c))
res.sort(key=lambda t: (t[0], t[1]))
for t in res[:6]: print("GRIP overlap=%d tipgap=%.3f along=%.3f out=%.3f curls=%s" % t)
ov, _, along, out, c = res[0]
place(along, out)
tb = []
for th in itertools.product(range(-60, 61, 15), range(-60, 61, 15), (-30, 0, 30), (0, 15, 30)):
    set_pose(c, th); o = overlap(); tip = palm_local(r.matrix_world @ T[-1].tail)
    s = abs(tip.x - (out + HALF + 0.007)) * 3 + abs(tip.y - along) * 0.5 + max(0, abs(tip.z) - 0.07)
    tb.append((o, round(s, 3), th))
tb.sort(key=lambda t: (t[0], t[1]))
for t in tb[:6]: print("THUMB overlap=%d score=%.3f base_x,base_z,base_y,curl=%s" % t)
print("CHOSEN", json.dumps(dict(along=along, out=out, palm_axis='+X' if PS > 0 else '-X', curls=c, thumb=tb[0][2])))
