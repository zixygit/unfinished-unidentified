import bpy
import os

# Clear and load the model
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="C:/Users/CLICK/Desktop/project work/anti/assets/models/aldric.glb")

# Camera
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (3, 2.5, 4)
cam.rotation_euler = (1.0, 0, 0.7)
bpy.context.scene.camera = cam
cam_data.lens = 35

# Light
light_data = bpy.data.lights.new("Light", 'SUN')
light = bpy.data.objects.new("Light", light_data)
bpy.context.collection.objects.link(light)
light.rotation_euler = (0.8, 0.2, 0.5)
light_data.energy = 3.0

# World bg
world = bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.05, 0.04, 0.06, 1)

# Render settings
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 512
scene.render.resolution_y = 512
scene.render.filepath = "C:/Users/CLICK/Desktop/project work/anti/assets/generated/3d/aldric_preview.png"
os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)
