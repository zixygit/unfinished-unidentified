"""Render refreshed 8-angle transparent sprite sheets using EEVEE 3-point AgX gothic lighting."""

import math
import os
import bpy
from mathutils import Vector

MODELS = [
    "aldric", "aldric_corrupted",
    "iron_executioner", "iron_executioner_enraged",
    "torch", "flintlock", "cleaver",
    "blood_altar", "tombstone", "chapel_pillar", "pendulum_blade",
]
BASE = "C:/Users/CLICK/Desktop/project work/anti"
MODEL_DIR = BASE + "/assets/models"
OUT_ROOT = BASE + "/assets/generated/sprites"
ANGLES = 8


def setup_scene(center, radius):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 256
    scene.render.resolution_y = 256
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX" if "AgX" in [e.identifier for e in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    scene.view_settings.exposure = 0.35

    world = bpy.data.worlds.new("SpriteWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.04, 0.035, 0.045, 1.0)
    bg.inputs[1].default_value = 0.75

    d = radius * 3.4
    for name, loc, energy, color, sz in [
        ("Key", (center.x - d * 0.85, center.y - d * 0.95, center.z + d * 0.72), d * d * 18.0, (1.0, 0.84, 0.64), radius * 1.4),
        ("Rim", (center.x + d * 0.95, center.y + d * 0.85, center.z + d * 0.65), d * d * 24.0, (0.68, 0.82, 1.0), radius * 1.2),
        ("Fill", (center.x + d * 0.75, center.y - d * 0.70, center.z - radius * 0.2), d * d * 6.5, (0.82, 0.56, 0.48), radius * 1.8),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.color = color
        ld.size = sz
        lobj = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lobj)
        lobj.location = Vector(loc)
        lobj.rotation_euler = (center - lobj.location).to_track_quat("-Z", "Y").to_euler()


def render_model(name):
    glb = os.path.join(MODEL_DIR, f"{name}.glb")
    if not os.path.exists(glb):
        print("MISSING:", glb)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for b in o.bound_box:
            w = o.matrix_world @ Vector(b)
            mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
    center = (mn + mx) * 0.5
    size = mx - mn
    radius = max(size.x, size.y, size.z, 0.2) * 0.62
    setup_scene(center, radius)

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 56
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    out_dir = os.path.join(OUT_ROOT, name)
    os.makedirs(out_dir, exist_ok=True)
    dist = radius * 3.85
    for i in range(ANGLES):
        ang = (i / ANGLES) * 2.0 * math.pi - math.pi * 0.5
        cam.location = (center.x + math.cos(ang) * dist, center.y + math.sin(ang) * dist, center.z + radius * 0.30)
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = os.path.join(out_dir, f"{name}_{i:02d}.png")
        bpy.ops.render.render(write_still=True)
    print("Rendered 8 angles:", name)


if __name__ == "__main__":
    for m in MODELS:
        render_model(m)
    print("ALL SPRITES DONE")
