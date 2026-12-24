import bpy, os, math, mathutils

MODELS = [
    "aldric", "iron_executioner", "torch", "flintlock", "cleaver",
    "blood_altar", "tombstone", "chapel_pillar", "pendulum_blade",
    "aldric_corrupted", "iron_executioner_enraged",
]
BASE = "C:/Users/CLICK/Desktop/project work/anti"
MODEL_DIR = BASE + "/assets/models"
OUT_ROOT = BASE + "/assets/generated/sprites"
ANGLES = 8

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def setup_scene():
    world = bpy.data.worlds.new("W")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.0, 0.0, 0.0, 0.0)  # transparent
    # EEVEE transparent
    bpy.context.scene.render.film_transparent = True
    try:
        bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        try:
            bpy.context.scene.render.engine = 'BLENDER_EEVEE'
        except Exception:
            bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.render.resolution_x = 256
    bpy.context.scene.render.resolution_y = 256
    # sun
    ld = bpy.data.lights.new("Sun", 'SUN')
    l = bpy.data.objects.new("Sun", ld)
    bpy.context.collection.objects.link(l)
    l.rotation_euler = (0.9, 0.3, 0.5)
    ld.energy = 3.0
    # fill
    ld2 = bpy.data.lights.new("Fill", 'SUN')
    l2 = bpy.data.objects.new("Fill", ld2)
    bpy.context.collection.objects.link(l2)
    l2.rotation_euler = (1.2, -0.8, 0.0)
    ld2.energy = 1.2

def render_model(name):
    reset()
    setup_scene()
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODEL_DIR, name + ".glb"))
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    minv = mathutils.Vector((1e9,1e9,1e9)); maxv = mathutils.Vector((-1e9,-1e9,-1e9))
    for o in meshes:
        for v in o.bound_box:
            wv = o.matrix_world @ mathutils.Vector(v)
            for i in range(3):
                minv[i] = min(minv[i], wv[i]); maxv[i] = max(maxv[i], wv[i])
    center = (minv + maxv) / 2
    size = maxv - minv
    radius = max(size.x, size.y, size.z) * 1.6
    out_dir = os.path.join(OUT_ROOT, name)
    os.makedirs(out_dir, exist_ok=True)
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam_data.lens = 50
    for i in range(ANGLES):
        ang = (i / ANGLES) * 2 * math.pi
        cam.location = (center.x + radius * math.cos(ang),
                        center.y + radius * math.sin(ang),
                        center.z + radius * 0.45)
        direction = center - cam.location
        cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.render.filepath = os.path.join(out_dir, f"{name}_{i:02d}.png")
        bpy.ops.render.render(write_still=True)
    print("Rendered", name)

for m in MODELS:
    render_model(m)
print("ALL SPRITES DONE")
