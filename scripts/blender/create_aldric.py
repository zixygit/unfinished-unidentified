import bpy
import bmesh
import math

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

def make_material(name, color, roughness=0.7, metallic=0.1):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat

# Materials
mat_armor = make_material("Armor", (0.18, 0.16, 0.14), 0.6, 0.3)
mat_cloak = make_material("Cloak", (0.25, 0.08, 0.06), 0.8, 0.0)
mat_skin = make_material("Skin", (0.62, 0.48, 0.38), 0.7, 0.0)
mat_scar = make_material("Scar", (0.75, 0.2, 0.15), 0.6, 0.0)
mat_metal = make_material("Metal", (0.35, 0.32, 0.30), 0.4, 0.7)
mat_wood = make_material("Wood", (0.30, 0.20, 0.10), 0.8, 0.0)
mat_neck = make_material("NeckWrap", (0.55, 0.10, 0.08), 0.7, 0.0)
mat_eye = make_material("Eye", (0.9, 0.85, 0.7), 0.3, 0.0)

def add_primitive(op, loc, rot=(0,0,0), scale=(1,1,1), mat=None, name=None):
    op()
    obj = bpy.context.active_object
    obj.location = loc
    obj.rotation_euler = rot
    obj.scale = scale
    if mat:
        obj.data.materials.append(mat)
    if name:
        obj.name = name
    return obj

def join_objects(objs, name):
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    result = bpy.context.active_object
    result.name = name
    return result

# ---- Build Aldric low-poly ----
parts = []

# Torso (armor chest)
torso = add_primitive(bpy.ops.mesh.primitive_cube_add, (0,0,1.1), scale=(0.35,0.22,0.45), mat=mat_armor, name="torso")
parts.append(torso)

# Pelvis
pelvis = add_primitive(bpy.ops.mesh.primitive_cube_add, (0,0,0.6), scale=(0.30,0.20,0.18), mat=mat_armor, name="pelvis")
parts.append(pelvis)

# Head
head = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, (0,0,1.75), scale=(0.22,0.20,0.24), mat=mat_skin, name="head")
parts.append(head)

# Hood/helmet (dark)
hood = add_primitive(bpy.ops.mesh.primitive_cone_add, (0,0,1.85), rot=(0,0,0), scale=(0.26,0.26,0.30), mat=mat_armor, name="hood")
parts.append(hood)

# Eyes (small spheres)
for x in (-0.07, 0.07):
    eye = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, (x, -0.18, 1.78), scale=(0.04,0.03,0.04), mat=mat_eye, name="eye")
    parts.append(eye)

# Scar on face (small red plane)
scar = add_primitive(bpy.ops.mesh.primitive_plane_add, (0.12, -0.19, 1.72), rot=(0, 0.3, 0), scale=(0.06,0.01,0.12), mat=mat_scar, name="scar")
parts.append(scar)

# Neck wrap (crimson)
neck = add_primitive(bpy.ops.mesh.primitive_torus_add, (0,0,1.52), scale=(0.18,0.18,0.06), mat=mat_neck, name="neckwrap")
parts.append(neck)

# Arms
for side in (-1, 1):
    # upper arm
    ua = add_primitive(bpy.ops.mesh.primitive_cylinder_add, (side*0.42, 0, 1.25), scale=(0.09,0.09,0.22), mat=mat_armor, name=f"upperarm_{side}")
    ua.rotation_euler = (0, side*0.3, 0)
    parts.append(ua)
    # lower arm
    la = add_primitive(bpy.ops.mesh.primitive_cylinder_add, (side*0.52, 0, 0.95), scale=(0.07,0.07,0.20), mat=mat_armor, name=f"lowerarm_{side}")
    parts.append(la)
    # hand
    hand = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, (side*0.55, 0, 0.72), scale=(0.07,0.06,0.07), mat=mat_skin, name=f"hand_{side}")
    parts.append(hand)

# Legs
for side in (-1, 1):
    thigh = add_primitive(bpy.ops.mesh.primitive_cylinder_add, (side*0.16, 0, 0.35), scale=(0.11,0.11,0.22), mat=mat_armor, name=f"thigh_{side}")
    parts.append(thigh)
    shin = add_primitive(bpy.ops.mesh.primitive_cylinder_add, (side*0.16, 0, 0.05), scale=(0.09,0.09,0.18), mat=mat_armor, name=f"shin_{side}")
    parts.append(shin)
    boot = add_primitive(bpy.ops.mesh.primitive_cube_add, (side*0.16, 0.05, -0.18), scale=(0.10,0.14,0.08), mat=mat_metal, name=f"boot_{side}")
    parts.append(boot)

# Cloak (tattered) - a few planes
cloak_main = add_primitive(bpy.ops.mesh.primitive_plane_add, (0, 0.15, 0.9), rot=(1.3, 0, 0), scale=(0.55, 0.1, 0.7), mat=mat_cloak, name="cloak_main")
parts.append(cloak_main)
cloak_l = add_primitive(bpy.ops.mesh.primitive_plane_add, (-0.25, 0.2, 0.8), rot=(1.3, 0, 0.4), scale=(0.25, 0.1, 0.55), mat=mat_cloak, name="cloak_l")
parts.append(cloak_l)
cloak_r = add_primitive(bpy.ops.mesh.primitive_plane_add, (0.25, 0.2, 0.8), rot=(1.3, 0, -0.4), scale=(0.25, 0.1, 0.55), mat=mat_cloak, name="cloak_r")
parts.append(cloak_r)

# Greatsword (held in right hand, angled)
sword_blade = add_primitive(bpy.ops.mesh.primitive_cube_add, (0.75, 0, 1.0), rot=(0, 0.3, 0.5), scale=(0.04,0.015,0.55), mat=mat_metal, name="sword_blade")
parts.append(sword_blade)
sword_guard = add_primitive(bpy.ops.mesh.primitive_cube_add, (0.62, 0, 0.55), rot=(0, 0.3, 0.5), scale=(0.12,0.02,0.04), mat=mat_metal, name="sword_guard")
parts.append(sword_guard)
sword_handle = add_primitive(bpy.ops.mesh.primitive_cylinder_add, (0.58, 0, 0.45), rot=(0, 0.3, 0.5), scale=(0.025,0.025,0.12), mat=mat_wood, name="sword_handle")
parts.append(sword_handle)

# Flintlock at belt
flint = add_primitive(bpy.ops.mesh.primitive_cube_add, (-0.25, -0.15, 0.7), scale=(0.12,0.04,0.06), mat=mat_metal, name="flintlock")
parts.append(flint)
flint_barrel = add_primitive(bpy.ops.mesh.primitive_cylinder_add, (-0.25, -0.22, 0.7), rot=(1.57,0,0), scale=(0.015,0.015,0.12), mat=mat_metal, name="flint_barrel")
parts.append(flint_barrel)

# Join all
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
char = bpy.context.active_object
char.name = "Aldric"

# Set origin to feet
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
# move origin to bottom
char.location.z = 0.25

# Smooth shading off (flat low-poly)
for poly in char.data.polygons:
    poly.use_smooth = False

# Export
out_path = "C:/Users/CLICK/Desktop/project work/anti/assets/models/aldric.glb"
import os
os.makedirs(os.path.dirname(out_path), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
print("Exported:", out_path)
