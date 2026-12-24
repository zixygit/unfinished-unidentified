import bpy, os, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="C:/Users/CLICK/Desktop/project work/anti/assets/models/iron_executioner.glb")
meshes=[o for o in bpy.data.objects if o.type=='MESH']
minv=mathutils.Vector((1e9,1e9,1e9)); maxv=mathutils.Vector((-1e9,-1e9,-1e9))
for o in meshes:
    for v in o.bound_box:
        wv=o.matrix_world@mathutils.Vector(v)
        minv.x=min(minv.x,wv.x);minv.y=min(minv.y,wv.y);minv.z=min(minv.z,wv.z)
        maxv.x=max(maxv.x,wv.x);maxv.y=max(maxv.y,wv.y);maxv.z=max(maxv.z,wv.z)
center=(minv+maxv)/2; size=maxv-minv
cam_data=bpy.data.cameras.new("Cam"); cam=bpy.data.objects.new("Cam",cam_data)
bpy.context.collection.objects.link(cam)
cam.location=(center.x+size.x+2, center.y-size.y-2, center.z+size.z+1)
direction=center-cam.location
cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam; cam_data.lens=40
ld=bpy.data.lights.new("L",'SUN'); l=bpy.data.objects.new("L",ld); bpy.context.collection.objects.link(l)
l.rotation_euler=(0.8,0.3,0.5); ld.energy=4.0
world=bpy.data.worlds.new("W"); bpy.context.scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes.get("Background"); bg.inputs[0].default_value=(0.05,0.04,0.06,1)
scene=bpy.context.scene
try: scene.render.engine='BLENDER_EEVEE_NEXT'
except: 
    try: scene.render.engine='BLENDER_EEVEE'
    except: scene.render.engine='CYCLES'
scene.render.resolution_x=512; scene.render.resolution_y=512
scene.render.filepath="C:/Users/CLICK/Desktop/project work/anti/assets/generated/3d/iron_executioner_preview.png"
os.makedirs(os.path.dirname(scene.render.filepath),exist_ok=True)
bpy.ops.render.render(write_still=True)
print("Rendered", scene.render.filepath)