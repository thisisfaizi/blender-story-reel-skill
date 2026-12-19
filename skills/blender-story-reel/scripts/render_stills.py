"""Render review stills at given frames (the scene camera, or markers' bound cameras) plus optional close-ups at bones.

Usage:  blender -b scene.blend -P render_stills.py -- OUT_DIR PCT SAMPLES FRAME [FRAME ...] [--close RIG:BONE ...]

Each FRAME gives OUT_DIR/f_00030.png. With --close, it also renders a 50 mm close-up camera 0.45 m from each bone's
tail, on the line toward the shot camera, so the close-up shows what the viewer sees: OUT_DIR/f_00030_BONE.png.
Then crop-zoom faces, hands, props and every body/furniture contact before deciding anything.
"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
close = []
if '--close' in a:
    i = a.index('--close'); close = [x.split(':') for x in a[i + 1:]]; a = a[:i]
out, pct, spp, frames = a[0], int(a[1]), int(a[2]), [int(x) for x in a[3:]]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; sc.render.resolution_percentage = pct
try: sc.eevee.taa_render_samples = spp
except Exception: pass
try: sc.cycles.samples = spp
except Exception: pass
cd = bpy.data.cameras.new('REVIEW-close'); cd.lens = 50
cc = bpy.data.objects.new('REVIEW-close', cd); sc.collection.objects.link(cc)
for f in frames:
    sc.frame_set(f); shot_cam = sc.camera
    sc.render.filepath = f"{out}/f_{f:05d}.png"; bpy.ops.render.render(write_still=True)
    for rig_name, bone in close:
        rig = bpy.data.objects[rig_name]; p = rig.matrix_world @ rig.pose.bones[bone].tail
        v = (shot_cam.matrix_world.to_translation() - p).normalized()
        cc.location = p + v * 0.45; cc.rotation_euler = (p - cc.location).to_track_quat('-Z', 'Y').to_euler()
        # Markers bound to cameras switch sc.camera back to the shot camera at render time, so unbind them for the
        # close-up (otherwise the "close-up" silently comes out as the wide shot) and bind them again afterwards.
        bound = [(m, m.camera) for m in sc.timeline_markers if m.camera]
        for m, _ in bound: m.camera = None
        sc.camera = cc; bpy.context.view_layer.update()
        sc.render.filepath = f"{out}/f_{f:05d}_{bone.replace('.', '_')}.png"; bpy.ops.render.render(write_still=True)
        for m, c in bound: m.camera = c
        sc.camera = shot_cam
print("STILLS_DONE", len(frames))
