"""Rig and animate the upgraded Iron Executioner (Marshal Halvar) with smooth multi-bone skinning.

Exports assets/models/iron_executioner_rigged.glb with 6 looping/action clips:
  Idle, Walk, Run, Attack, Hit, Death
Compatible with Godot 4 AnimationPlayer & scenes/3d/iron_executioner_animated.tscn.
"""

import math
import os
import bpy
import mathutils
from mathutils import Vector

SRC = "C:/Users/CLICK/Desktop/project work/anti/assets/models/iron_executioner.glb"
OUT = "C:/Users/CLICK/Desktop/project work/anti/assets/models/iron_executioner_rigged.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
if not meshes:
    raise RuntimeError("No mesh found in iron_executioner.glb")
bpy.ops.object.select_all(action="DESELECT")
for m in meshes:
    m.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
mesh = bpy.context.active_object
mesh.name = "IronExecutionerMesh"

# Ensure feet sit cleanly at Z = 0, centered on X/Y
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for v in mesh.data.vertices:
    w = mesh.matrix_world @ v.co
    mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
    mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
cx = (mn.x + mx.x) * 0.5
shift = Vector((-cx, 0.0, -mn.z))
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for v in mesh.data.vertices:
    v.co += shift
mesh.data.update()

# Measure height scale (expected ~2.6m)
height = mx.z - mn.z
print(f"Rigging Iron Executioner height={height:.2f}m, verts={len(mesh.data.vertices)}")

# Create properly proportioned armature matching build_creeps.py Halvar coordinates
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


add_bone("root", (0, 0.04, 0.0), (0, 0.04, 0.95))
add_bone("pelvis", (0, 0.04, 0.95), (0, 0.04, 1.24), "root")
add_bone("spine", (0, 0.02, 1.24), (0, -0.02, 1.56), "pelvis")
add_bone("chest", (0, -0.02, 1.56), (0, -0.04, 2.02), "spine")
add_bone("neck", (0, -0.04, 2.02), (0, -0.09, 2.18), "chest")
add_bone("head", (0, -0.09, 2.18), (0, -0.10, 2.58), "neck")

# +X = character's left, -X = character's right (weapon hand!)
add_bone("shoulder.L", (0.14, 0.0, 1.88), (0.54, 0.02, 1.86), "chest")
add_bone("upper_arm.L", (0.54, 0.02, 1.86), (0.70, -0.06, 1.32), "shoulder.L")
add_bone("lower_arm.L", (0.70, -0.06, 1.32), (0.64, -0.26, 0.96), "upper_arm.L")
add_bone("hand.L", (0.64, -0.26, 0.96), (0.64, -0.36, 0.80), "lower_arm.L")

add_bone("shoulder.R", (-0.14, 0.0, 1.86), (-0.54, 0.0, 1.82), "chest")
add_bone("upper_arm.R", (-0.54, 0.0, 1.82), (-0.70, 0.06, 1.30), "shoulder.R")
add_bone("lower_arm.R", (-0.70, 0.06, 1.30), (-0.56, -0.22, 0.95), "upper_arm.R")
add_bone("hand.R", (-0.56, -0.22, 0.95), (-0.56, -0.58, 0.80), "lower_arm.R")

add_bone("thigh.L", (0.27, 0.04, 1.02), (0.30, -0.05, 0.56), "pelvis")
add_bone("shin.L", (0.30, -0.05, 0.56), (0.29, 0.03, 0.14), "thigh.L")
add_bone("foot.L", (0.29, 0.03, 0.14), (0.31, -0.24, 0.05), "shin.L")

add_bone("thigh.R", (-0.27, 0.04, 1.02), (-0.30, -0.02, 0.56), "pelvis")
add_bone("shin.R", (-0.30, -0.02, 0.56), (-0.29, 0.07, 0.14), "thigh.R")
add_bone("foot.R", (-0.29, 0.07, 0.14), (-0.31, -0.18, 0.05), "shin.R")

bpy.ops.object.mode_set(mode="OBJECT")

# Smooth distance-blended skinning (cleaver verts locked rigidly to hand.R so it never bends!)
bones = [b for b in arm_data.bones if b.name != "root"]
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
    # Lock the giant cleaver extending far in front of right hand strictly to hand.R
    if wp.x < -0.34 and wp.y < -0.44 and wp.z < 1.18:
        mesh.vertex_groups["hand.R"].add([v.index], 1.0, "REPLACE")
        continue
    # Smoothly blend nearest 2 bones (softness controlled by power 4)
    dists = []
    for bname, a, b in segs:
        if bname == "root":
            continue
        # Don't let legs pull far-back cape verts
        if wp.y > 0.24 and bname.startswith(("thigh", "shin", "foot")):
            continue
        # Enforce side separation for limbs
        if wp.x > 0.18 and bname.endswith(".R"):
            continue
        if wp.x < -0.18 and bname.endswith(".L"):
            continue
        d = dist_seg(wp, a, b)
        dists.append((d, bname))
    dists.sort(key=lambda x: x[0])
    top = dists[:2]
    ws = [1.0 / ((d + 0.04) ** 4.0) for d, _ in top]
    tot = sum(ws)
    for (d, bn), w in zip(top, ws):
        nw = w / tot
        if nw > 0.05:
            mesh.vertex_groups[bn].add([v.index], nw, "REPLACE")

# Parent mesh to armature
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


# 1. Idle (heavy dread breathing + menacing subtle sway)
act_idle = bpy.data.actions.new("Idle")
arm_obj.animation_data.action = act_idle
for f in range(1, 49, 4):
    t = (f - 1) / 48.0 * 2.0 * math.pi
    kf("chest", f, (0.04 * math.sin(t), 0.0, 0.025 * math.cos(t)))
    kf("spine", f, (0.02 * math.sin(t), 0.0, 0.0))
    kf("head", f, (0.04 * math.sin(t - 0.5), 0.0, 0.04 * math.sin(t * 0.5)))
    kf("upper_arm.R", f, (0.03 * math.sin(t), 0.0, -0.02))
    kf("upper_arm.L", f, (-0.025 * math.sin(t), 0.0, 0.02))
act_idle.use_fake_user = True

# 2. Walk (ponderous heavy executioner march)
act_walk = bpy.data.actions.new("Walk")
arm_obj.animation_data.action = act_walk
for f in range(1, 29, 2):
    t = (f - 1) / 28.0 * 2.0 * math.pi
    kf("thigh.L", f, (0.36 * math.sin(t), 0, 0))
    kf("thigh.R", f, (0.36 * math.sin(t + math.pi), 0, 0))
    kf("shin.L", f, (max(0.0, 0.38 * math.sin(t + math.pi)) * 0.65, 0, 0))
    kf("shin.R", f, (max(0.0, 0.38 * math.sin(t)) * 0.65, 0, 0))
    kf("upper_arm.L", f, (-0.28 * math.sin(t), 0, 0))
    kf("upper_arm.R", f, (0.14 * math.sin(t), 0, -0.04))
    kf("chest", f, (0.05 + 0.03 * math.sin(t * 2), 0, 0.06 * math.sin(t)))
    kf("head", f, (-0.03 * math.sin(t * 2), 0, -0.04 * math.sin(t)))
act_walk.use_fake_user = True

# 3. Run (charging heavy lunge)
act_run = bpy.data.actions.new("Run")
arm_obj.animation_data.action = act_run
for f in range(1, 19, 2):
    t = (f - 1) / 18.0 * 2.0 * math.pi
    kf("thigh.L", f, (0.62 * math.sin(t), 0, 0))
    kf("thigh.R", f, (0.62 * math.sin(t + math.pi), 0, 0))
    kf("shin.L", f, (max(0.0, 0.62 * math.sin(t + math.pi)) * 0.75, 0, 0))
    kf("shin.R", f, (max(0.0, 0.62 * math.sin(t)) * 0.75, 0, 0))
    kf("upper_arm.L", f, (-0.52 * math.sin(t), 0, 0))
    kf("upper_arm.R", f, (-0.25 + 0.20 * math.sin(t), 0, -0.10))
    kf("chest", f, (0.18 + 0.05 * math.sin(t * 2), 0, 0.09 * math.sin(t)))
    kf("spine", f, (0.08, 0, 0))
act_run.use_fake_user = True

# 4. Attack (massive windup + brutal overhead cleaver slam)
act_attack = bpy.data.actions.new("Attack")
arm_obj.animation_data.action = act_attack
reset_pose(1)
kf("chest", 7, (-0.22, 0, -0.18))
kf("upper_arm.R", 7, (-1.65, 0.25, -0.30))
kf("lower_arm.R", 7, (-0.45, 0, 0))
kf("hand.R", 7, (-0.20, 0, 0))
kf("upper_arm.L", 7, (-0.55, 0, 0.35))
kf("chest", 12, (0.34, 0, 0.22))
kf("spine", 12, (0.18, 0, 0.12))
kf("upper_arm.R", 12, (0.95, -0.25, 0.12))
kf("lower_arm.R", 12, (0.28, 0, 0))
kf("hand.R", 12, (0.35, 0, 0))
kf("upper_arm.L", 12, (0.42, 0, 0.28))
kf("chest", 16, (0.30, 0, 0.18))
kf("upper_arm.R", 16, (0.85, -0.20, 0.10))
reset_pose(24)
act_attack.use_fake_user = True

# 5. Hit (heavy stagger recoil)
act_hit = bpy.data.actions.new("Hit")
arm_obj.animation_data.action = act_hit
reset_pose(1)
kf("chest", 4, (-0.30, 0, -0.08))
kf("spine", 4, (-0.18, 0, 0))
kf("head", 4, (-0.28, 0, 0.12))
kf("upper_arm.L", 4, (0.48, 0, 0.35))
kf("upper_arm.R", 4, (0.35, 0, -0.25))
reset_pose(14)
act_hit.use_fake_user = True

# 6. Death (drops to knees, collapses forward freeing mask)
act_death = bpy.data.actions.new("Death")
arm_obj.animation_data.action = act_death
reset_pose(1)
kf("thigh.L", 10, (0.65, 0, 0)); kf("thigh.R", 10, (0.65, 0, 0))
kf("shin.L", 10, (-0.85, 0, 0)); kf("shin.R", 10, (-0.85, 0, 0))
kf("chest", 10, (0.35, 0, 0)); kf("head", 10, (0.42, 0, 0))
kf("upper_arm.R", 10, (0.65, 0, -0.45)); kf("upper_arm.L", 10, (0.55, 0, 0.45))
kf("thigh.L", 22, (1.15, 0, 0)); kf("thigh.R", 22, (1.15, 0, 0))
kf("shin.L", 22, (-1.25, 0, 0)); kf("shin.R", 22, (-1.25, 0, 0))
kf("chest", 22, (1.12, 0, 0)); kf("spine", 22, (0.55, 0, 0))
kf("head", 22, (0.40, 0, 0.25))
kf("upper_arm.R", 22, (0.85, 0, -0.95)); kf("upper_arm.L", 22, (0.85, 0, 0.95))
kf("thigh.L", 32, (1.15, 0, 0)); kf("thigh.R", 32, (1.15, 0, 0))
kf("shin.L", 32, (-1.25, 0, 0)); kf("shin.R", 32, (-1.25, 0, 0))
kf("chest", 32, (1.12, 0, 0)); kf("spine", 32, (0.55, 0, 0))
kf("upper_arm.R", 32, (0.85, 0, -0.95)); kf("upper_arm.L", 32, (0.85, 0, 0.95))
act_death.use_fake_user = True

# Push all actions as NLA strips so Blender glTF exporter exports EVERY animation clip!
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
