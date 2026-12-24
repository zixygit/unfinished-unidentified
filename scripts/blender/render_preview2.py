import bpy
import os

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="C:/Users/CLICK/Desktop/project work/anti/assets/models/aldric.glb")

# Find all mesh objects
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print("Meshes:", [o.name for o in meshes])

# Compute bounding box of all meshes
import mathutils
minv = mathutils.Vector((1e9,1e9,1e9))
maxv = mathutils.Vector((-1e9,-1e9,-1e9))
for o in meshes:
    for v in o.bound_box:
        wv = o.matrix_world @ mathutils.Vector(v)
        minv.x = min(minv.x, wv.x); minv.y = min(minv.y, wv.y); minv.z = min(minv.z, wv.z)
        maxv.x = max(maxv.x, wv.x); maxv.y = max(maxv.y, wv.y); maxv.z = max(maxv.z, wv.z)
center = (minv + maxv) / 2
size = maxv - minv
print("Min:", minv, "Max:", maxv, "Center:", center, "Size:", size)

# Camera
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (center.x + size.x + 2, center.y - size.y - 2, center.z + size.z + 2)
# point at center
import math
direction = center - cam.location
rot_quat = direction.to_track_quat('-Z', 'Y')
cam.rotation_euler = rot_quat.to_euler()
bpy.context.scene.camera = cam
cam_data.lens = 50

# Light
light_data = bpy.data.lights.new("Light", 'SUN')
light = bpy.data.objects.new("Light", light_data)
bpy.context.collection.objects.link(light)
light.rotation_euler = (0.8, 0.3, 0.5)
light_data.energy = 4.0

# World bg
world = bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.12, 0.10, 0.14, 1)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in dir(bpy.types) else 'CYCLES'
# try eevee
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    try:
        scene.render.engine = 'BLENDER_EEVEE'
    except Exception:
        scene.render.engine = 'CYCLES'
scene.render.resolution_x = 512
scene.render.resolution_y = 512
scene.render.filepath = "C:/Users/CLICK/Desktop/project work/anti/assets/generated/3d/aldric_preview2.png"
os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)
