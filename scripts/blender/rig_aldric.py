"""Rig and animate the upgraded Aldric hero model with smooth multi-bone skinning.

Exports assets/models/aldric_rigged.glb with 6 NLA animation clips:
  Idle, Walk, Run, Attack, Hit, Death
Compatible with Godot 4 AnimationPlayer & scenes/3d/aldric_animated.tscn.
"""

import math
import bpy
import mathutils
from mathutils import Vector

SRC = "C:/Users/CLICK/Desktop/project work/anti/assets/models/aldric.glb"
OUT = "C:/Users/CLICK/Desktop/project work/anti/assets/models/aldric_rigged.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for m in meshes:
    m.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
mesh = bpy.context.active_object
mesh.name = "AldricMesh"

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for v in mesh.data.vertices:
    w = mesh.matrix_world @ v.co
    mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
    mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
shift = Vector((-(mn.x + mx.x) * 0.5, 0.0, -mn.z))
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for v in mesh.data.vertices:
    v.co += shift
mesh.data.update()
print(f"Rigging Aldric height={mx.z - mn.z:.2f}m, verts={len(mesh.data.vertices)}")

arm_data = bpy.data.armatures.new("Armature")
arm_obj = bpy.data.objects.new("Armature", arm_data)
bpy.context.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
arm_obj.select_set(True)

bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones


def add_bone(name, head, tail, parent=None):
    b = eb.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    if parent:
        b.parent = eb[parent]
    return b


add_bone("root", (0, 0.02, 0.0), (0, 0.02, 0.90))
add_bone("pelvis", (0, 0.02, 0.90), (0, 0.02, 1.12), "root")
add_bone("spine", (0, 0.02, 1.12), (0, 0.0, 1.36), "pelvis")
add_bone("chest", (0, 0.0, 1.36), (0, 0.0, 1.66), "spine")
add_bone("neck", (0, 0.0, 1.66), (0, -0.02, 1.78), "chest")
add_bone("head", (0, -0.02, 1.78), (0, -0.02, 2.08), "neck")

add_bone("shoulder.L", (0.10, 0.0, 1.54), (0.34, 0.0, 1.48), "chest")
add_bone("upper_arm.L", (0.34, 0.0, 1.48), (0.42, -0.02, 1.16), "shoulder.L")
add_bone("lower_arm.L", (0.42, -0.02, 1.16), (0.34, -0.20, 0.92), "upper_arm.L")
add_bone("hand.L", (0.34, -0.20, 0.92), (0.34, -0.32, 0.80), "lower_arm.L")

add_bone("shoulder.R", (-0.10, 0.0, 1.54), (-0.34, 0.0, 1.48), "chest")
add_bone("upper_arm.R", (-0.34, 0.0, 1.48), (-0.42, 0.05, 1.15), "shoulder.R")
add_bone("lower_arm.R", (-0.42, 0.05, 1.15), (-0.34, -0.16, 0.90), "upper_arm.R")
add_bone("hand.R", (-0.34, -0.16, 0.90), (-0.34, -0.30, 0.78), "lower_arm.R")

add_bone("thigh.L", (0.165, 0.02, 0.96), (0.175, 0.0, 0.52), "pelvis")
add_bone("shin.L", (0.175, 0.0, 0.52), (0.17, 0.11, 0.12), "thigh.L")
add_bone("foot.L", (0.17, 0.11, 0.12), (0.18, -0.13, 0.05), "shin.L")

add_bone("thigh.R", (-0.165, 0.02, 0.96), (-0.175, -0.05, 0.52), "pelvis")
add_bone("shin.R", (-0.175, -0.05, 0.52), (-0.17, -0.02, 0.12), "thigh.R")
add_bone("foot.R", (-0.17, -0.02, 0.12), (-0.18, -0.26, 0.05), "shin.R")

bpy.ops.object.mode_set(mode="OBJECT")

segs = [(b.name, arm_obj.matrix_world @ b.head_local, arm_obj.matrix_world @ b.tail_local) for b in arm_data.bones]
for b in arm_data.bones:
    mesh.vertex_groups.new(name=b.name)


def dist_seg(p, a, b):
    ab = b - a
    ap = p - a
    t = max(0.0, min(1.0, ap.dot(ab) / (ab.dot(ab) + 1e-9)))
    return (p - (a + ab * t)).length


for v in mesh.data.vertices:
    wp = mesh.matrix_world @ v.co
    # Lock greatsword trailing back-right strictly to hand.R so it never bends!
    if wp.x < -0.26 and wp.y > 0.12 and wp.z < 1.05:
        mesh.vertex_groups["hand.R"].add([v.index], 1.0, "REPLACE")
        continue
    # Keep billowing back cloak moving with chest/spine instead of legs
    if wp.y > 0.24 and wp.z < 1.55 and wp.x > -0.26:
        mesh.vertex_groups["chest" if wp.z > 0.95 else "spine"].add([v.index], 1.0, "REPLACE")
        continue
    dists = []
    for bname, a, b in segs:
        if bname == "root":
            continue
        if wp.x > 0.14 and bname.endswith(".R"):
            continue
        if wp.x < -0.14 and bname.endswith(".L"):
            continue
        dists.append((dist_seg(wp, a, b), bname))
    dists.sort(key=lambda x: x[0])
    top = dists[:2]
    ws = [1.0 / ((d + 0.04) ** 4.0) for d, _ in top]
    tot = sum(ws)
    for (d, bn), w in zip(top, ws):
        nw = w / tot
        if nw > 0.05:
            mesh.vertex_groups[bn].add([v.index], nw, "REPLACE")

bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.parent_set(type="ARMATURE")

arm_obj.animation_data_create()
bpy.context.scene.render.fps = 24
ALL_BONES = [b.name for b in arm_data.bones if b.name != "root"]


def kf(bone_name, frame, rot=(0, 0, 0)):
    pb = arm_obj.pose.bones[bone_name]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = mathutils.Euler(rot, "XYZ")
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def reset_pose(frame):
    for b in ALL_BONES:
        kf(b, frame, (0, 0, 0))


# Idle (calm resolute breathing)
act_idle = bpy.data.actions.new("Idle")
arm_obj.animation_data.action = act_idle
for f in range(1, 49, 4):
    t = (f - 1) / 48.0 * 2.0 * math.pi
    kf("chest", f, (0.03 * math.sin(t), 0, 0.015 * math.cos(t)))
    kf("head", f, (0.025 * math.sin(t - 0.6), 0, 0.02 * math.sin(t * 0.5)))
    kf("upper_arm.R", f, (0.02 * math.sin(t), 0, 0))
    kf("upper_arm.L", f, (-0.02 * math.sin(t), 0, 0))
act_idle.use_fake_user = True

# Walk
act_walk = bpy.data.actions.new("Walk")
arm_obj.animation_data.action = act_walk
for f in range(1, 25, 2):
    t = (f - 1) / 24.0 * 2.0 * math.pi
    kf("thigh.L", f, (0.42 * math.sin(t), 0, 0))
    kf("thigh.R", f, (0.42 * math.sin(t + math.pi), 0, 0))
    kf("shin.L", f, (max(0.0, 0.45 * math.sin(t + math.pi)) * 0.65, 0, 0))
    kf("shin.R", f, (max(0.0, 0.45 * math.sin(t)) * 0.65, 0, 0))
    kf("upper_arm.L", f, (-0.32 * math.sin(t), 0, 0))
    kf("upper_arm.R", f, (0.20 * math.sin(t), 0, 0))
    kf("chest", f, (0.06 + 0.02 * math.sin(t * 2), 0, 0.04 * math.sin(t)))
act_walk.use_fake_user = True

# Run
act_run = bpy.data.actions.new("Run")
arm_obj.animation_data.action = act_run
for f in range(1, 17, 2):
    t = (f - 1) / 16.0 * 2.0 * math.pi
    kf("thigh.L", f, (0.72 * math.sin(t), 0, 0))
    kf("thigh.R", f, (0.72 * math.sin(t + math.pi), 0, 0))
    kf("shin.L", f, (max(0.0, 0.72 * math.sin(t + math.pi)) * 0.80, 0, 0))
    kf("shin.R", f, (max(0.0, 0.72 * math.sin(t)) * 0.80, 0, 0))
    kf("upper_arm.L", f, (-0.58 * math.sin(t), 0, 0))
    kf("upper_arm.R", f, (0.28 * math.sin(t) - 0.15, 0, 0))
    kf("chest", f, (0.20 + 0.04 * math.sin(t * 2), 0, 0.07 * math.sin(t)))
act_run.use_fake_user = True

# Attack (fast sweeping greatsword slash)
act_attack = bpy.data.actions.new("Attack")
arm_obj.animation_data.action = act_attack
reset_pose(1)
kf("chest", 5, (-0.18, 0, -0.22))
kf("upper_arm.R", 5, (-1.40, 0.22, -0.28))
kf("lower_arm.R", 5, (-0.35, 0, 0))
kf("chest", 10, (0.26, 0, 0.26))
kf("upper_arm.R", 10, (0.88, -0.22, 0.15))
kf("lower_arm.R", 10, (0.22, 0, 0))
reset_pose(18)
act_attack.use_fake_user = True

# Hit
act_hit = bpy.data.actions.new("Hit")
arm_obj.animation_data.action = act_hit
reset_pose(1)
kf("chest", 3, (-0.28, 0, 0))
kf("spine", 3, (-0.15, 0, 0))
kf("head", 3, (-0.22, 0, 0))
kf("upper_arm.L", 3, (0.45, 0, 0.35))
kf("upper_arm.R", 3, (0.35, 0, -0.25))
reset_pose(12)
act_hit.use_fake_user = True

# Death
act_death = bpy.data.actions.new("Death")
arm_obj.animation_data.action = act_death
reset_pose(1)
kf("thigh.L", 10, (0.7, 0, 0)); kf("thigh.R", 10, (0.7, 0, 0))
kf("shin.L", 10, (-0.9, 0, 0)); kf("shin.R", 10, (-0.9, 0, 0))
kf("chest", 10, (0.4, 0, 0))
kf("thigh.L", 22, (1.15, 0, 0)); kf("thigh.R", 22, (1.15, 0, 0))
kf("shin.L", 22, (-1.2, 0, 0)); kf("shin.R", 22, (-1.2, 0, 0))
kf("chest", 22, (1.2, 0, 0)); kf("spine", 22, (0.6, 0, 0))
kf("upper_arm.L", 22, (0.85, 0, 0.85)); kf("upper_arm.R", 22, (0.85, 0, -0.85))
kf("chest", 30, (1.2, 0, 0)); kf("spine", 30, (0.6, 0, 0))
act_death.use_fake_user = True

for act in (act_idle, act_walk, act_run, act_attack, act_hit, act_death):
    track = arm_obj.animation_data.nla_tracks.new()
    track.name = act.name
    strip = track.strips.new(act.name, 1, act)
    strip.name = act.name

arm_obj.animation_data.action = act_idle

bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
arm_obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=OUT,
    export_format="GLB",
    use_selection=True,
    export_yup=True,
    export_animations=True,
    export_nla_strips=True,
    export_materials="EXPORT",
)
print("EXPORTED RIGGED:", OUT)
