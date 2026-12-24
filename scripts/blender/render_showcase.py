"""Render dramatic dark-gothic beauty previews and transparent side-profile runtime sprites for all models."""

import math
import os
import sys
import bpy
from mathutils import Vector

BASE = "C:/Users/CLICK/Desktop/project work/anti"
MODEL_DIR = BASE + "/assets/models"
PREVIEW_DIR = BASE + "/assets/generated/3d"
SPRITE_HD_DIR = BASE + "/assets/generated/sprites_hd"
os.makedirs(PREVIEW_DIR, exist_ok=True)
os.makedirs(SPRITE_HD_DIR, exist_ok=True)

CREEPS = [
    "iron_executioner",
    "iron_executioner_enraged",
    "hollow_footman",
    "penitent_zealot",
    "marsh_stalker",
    "ironclad_templar",
    "crypt_gargoyle",
    "pale_spider",
    "mire_ghost",
    "burning_ghoul",
    "fallen_angel",
]

PROPS = [
    "blood_altar",
    "tombstone",
    "chapel_pillar",
    "pendulum_blade",
    "torch",
    "flintlock",
    "cleaver",
    "checkpoint_shrine",
    "loot_crate",
    "iron_spikes",
    "iron_gate",
    "lever_switch",
    "bell_ringer_npc",
    "torch_oil",
    "ammo_pouch",
    "heart_relic",
    "eclipse_coin",
    "eclipse_portal",
    "spring_pad",
]


def setup_engine(res=512, transparent=False):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.view_settings.view_transform = "AgX" if "AgX" in [e.identifier for e in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    scene.view_settings.exposure = 0.35

    world = bpy.data.worlds.new("GothicWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.045, 0.040, 0.052, 1.0)
    bg.inputs[1].default_value = 0.85


def add_area_light(name, loc, target, energy, color, size=2.2):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    obj = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(loc)
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return obj


def frame_model(name):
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
    return center, size, radius, mn.z


def render_one(name, mode="preview"):
    glb_path = os.path.join(MODEL_DIR, f"{name}.glb")
    if not os.path.exists(glb_path):
        print("MISSING:", glb_path)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)

    is_trans = (mode == "sprite")
    res = 512
    setup_engine(res=res, transparent=is_trans)
    center, size, radius, min_z = frame_model(name)

    # Dark gothic studio floor disc for beauty preview (catches shadows!)
    if mode == "preview":
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius * 2.2, depth=0.04, location=(center.x, center.y, min_z - 0.02))
        floor = bpy.context.active_object
        mat = bpy.data.materials.new("FloorMat")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.075, 0.068, 0.072, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.72
        floor.data.materials.append(mat)

    # 3-point warm-torch key + pale-eclipse rim + cool-crypt fill!
    d = radius * 3.4
    add_area_light("Key", (center.x - d * 0.85, center.y - d * 0.95, center.z + d * 0.72), center, energy=d * d * 18.0, color=(1.0, 0.84, 0.64), size=radius * 1.4)
    add_area_light("Rim", (center.x + d * 0.95, center.y + d * 0.85, center.z + d * 0.65), center, energy=d * d * 24.0, color=(0.68, 0.82, 1.0), size=radius * 1.2)
    add_area_light("Fill", (center.x + d * 0.75, center.y - d * 0.70, center.z - radius * 0.2), center, energy=d * d * 6.5, color=(0.82, 0.56, 0.48), size=radius * 1.8)

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 58
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    dist = radius * 3.85
    if mode == "sprite":
        # Crisp side-3/4 game silhouette (character faces left in 2D side-scroller, matching boss_warden/enemies!)
        # In Blender coords, model faces -Y; camera on +X slightly -Y shows right-to-left facing profile!
        cam.location = (center.x + dist * 0.92, center.y - dist * 0.34, center.z + radius * 0.14)
        out_path = os.path.join(SPRITE_HD_DIR, f"{name}.png")
    else:
        # Heroic 3/4 front-left beauty shot
        ang = -math.pi * 0.5 - 0.52
        cam.location = (center.x + math.cos(ang) * dist, center.y + math.sin(ang) * dist, center.z + radius * 0.42)
        out_path = os.path.join(PREVIEW_DIR, f"{name}_preview.png")

    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED [{mode}] {name} -> {out_path}")


def main():
    mode = os.environ.get("RENDER_MODE", "preview")
    only = os.environ.get("RENDER_ONLY", "").strip()
    targets = only.split(",") if only else (CREEPS + PROPS)
    for t in targets:
        render_one(t, mode=mode)
    print("ALL RENDERS DONE")


if __name__ == "__main__":
    main()
