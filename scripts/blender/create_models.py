import bpy
import bmesh
import math
import os

OUT = "C:/Users/CLICK/Desktop/project work/anti/assets/models"

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    # remove orphan data
    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)

def make_mat(name, color, roughness=0.7, metallic=0.1):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat

def add_prim(op, loc, rot=(0,0,0), scale=(1,1,1), mat=None, name=None):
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

def join_all(parts, name):
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    r = bpy.context.active_object
    r.name = name
    for poly in r.data.polygons:
        poly.use_smooth = False
    return r

def export(name):
    path = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True)
    print("Exported:", path)

# ---------- Iron Executioner ----------
def build_executioner():
    reset()
    m_armor = make_mat("IE_Armor", (0.22,0.20,0.18), 0.5, 0.4)
    m_dark = make_mat("IE_Dark", (0.10,0.08,0.07), 0.7, 0.2)
    m_mask = make_mat("IE_Mask", (0.85,0.82,0.78), 0.4, 0.1)
    m_chain = make_mat("IE_Chain", (0.30,0.28,0.26), 0.4, 0.8)
    m_cloth = make_mat("IE_Cloth", (0.28,0.06,0.05), 0.8, 0.0)
    m_eye = make_mat("IE_Eye", (0.9,0.15,0.1), 0.3, 0.0)
    parts=[]
    # legs (heavy)
    for s in (-1,1):
        thigh = add_prim(bpy.ops.mesh.primitive_cylinder_add, (s*0.22,0,0.45), scale=(0.16,0.16,0.30), mat=m_armor, name=f"thigh_{s}")
        parts.append(thigh)
        shin = add_prim(bpy.ops.mesh.primitive_cylinder_add, (s*0.22,0,0.05), scale=(0.14,0.14,0.22), mat=m_armor, name=f"shin_{s}")
        parts.append(shin)
        boot = add_prim(bpy.ops.mesh.primitive_cube_add, (s*0.22,0.08,-0.22), scale=(0.16,0.20,0.10), mat=m_dark, name=f"boot_{s}")
        parts.append(boot)
    # pelvis
    pelvis = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,0.85), scale=(0.40,0.28,0.20), mat=m_armor, name="pelvis")
    parts.append(pelvis)
    # torso (broad)
    torso = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,1.35), scale=(0.50,0.32,0.55), mat=m_armor, name="torso")
    parts.append(torso)
    # pauldrons
    for s in (-1,1):
        p = add_prim(bpy.ops.mesh.primitive_uv_sphere_add, (s*0.55,0,1.65), scale=(0.22,0.18,0.16), mat=m_armor, name=f"pauldron_{s}")
        parts.append(p)
    # neck
    neck = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,1.75), scale=(0.16,0.16,0.12), mat=m_dark, name="neck")
    parts.append(neck)
    # head
    head = add_prim(bpy.ops.mesh.primitive_uv_sphere_add, (0,0,1.95), scale=(0.24,0.22,0.26), mat=m_dark, name="head")
    parts.append(head)
    # mask (cracked bone, covers face)
    mask = add_prim(bpy.ops.mesh.primitive_cube_add, (0,-0.18,1.95), scale=(0.26,0.12,0.30), mat=m_mask, name="mask")
    parts.append(mask)
    # mask horns
    for s in (-1,1):
        horn = add_prim(bpy.ops.mesh.primitive_cone_add, (s*0.18,-0.05,2.25), rot=(0.3,s*0.4,0), scale=(0.06,0.06,0.22), mat=m_mask, name=f"horn_{s}")
        parts.append(horn)
    # eyes (glowing red slits)
    for s in (-1,1):
        eye = add_prim(bpy.ops.mesh.primitive_cube_add, (s*0.08,-0.26,2.0), scale=(0.04,0.02,0.02), mat=m_eye, name=f"eye_{s}")
        parts.append(eye)
    # cape/cloth
    cape = add_prim(bpy.ops.mesh.primitive_plane_add, (0,0.30,1.2), rot=(1.4,0,0), scale=(0.7,0.1,1.0), mat=m_cloth, name="cape")
    parts.append(cape)
    # chains (horizontal bars)
    for i in range(3):
        chain = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0.32,1.5-i*0.25), rot=(1.57,0,0), scale=(0.02,0.02,0.35), mat=m_chain, name=f"chain_{i}")
        parts.append(chain)
    # arms
    for s in (-1,1):
        ua = add_prim(bpy.ops.mesh.primitive_cylinder_add, (s*0.62,0,1.45), scale=(0.14,0.14,0.30), mat=m_armor, name=f"upperarm_{s}")
        parts.append(ua)
        la = add_prim(bpy.ops.mesh.primitive_cylinder_add, (s*0.70,0,1.05), scale=(0.12,0.12,0.26), mat=m_armor, name=f"lowerarm_{s}")
        parts.append(la)
        hand = add_prim(bpy.ops.mesh.primitive_cube_add, (s*0.72,0,0.72), scale=(0.10,0.08,0.10), mat=m_dark, name=f"hand_{s}")
        parts.append(hand)
    # weapon: huge cleaver in right hand
    cleaver_blade = add_prim(bpy.ops.mesh.primitive_cube_add, (0.95,0,1.1), rot=(0,0.2,0.6), scale=(0.06,0.02,0.7), mat=m_chain, name="cleaver_blade")
    parts.append(cleaver_blade)
    cleaver_guard = add_prim(bpy.ops.mesh.primitive_cube_add, (0.80,0,0.45), rot=(0,0.2,0.6), scale=(0.18,0.03,0.06), mat=m_chain, name="cleaver_guard")
    parts.append(cleaver_guard)
    cleaver_handle = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0.76,0,0.35), rot=(0,0.2,0.6), scale=(0.03,0.03,0.16), mat=m_dark, name="cleaver_handle")
    parts.append(cleaver_handle)
    obj = join_all(parts, "IronExecutioner")
    export("iron_executioner")

# ---------- Weapons/Props ----------
def build_props():
    reset()
    m_metal = make_mat("P_Metal", (0.40,0.36,0.32), 0.4, 0.7)
    m_wood = make_mat("P_Wood", (0.30,0.20,0.10), 0.8, 0.0)
    m_flame = make_mat("P_Flame", (1.0,0.6,0.15), 0.3, 0.0)
    m_stone = make_mat("P_Stone", (0.45,0.42,0.38), 0.8, 0.0)
    m_cloth = make_mat("P_Cloth", (0.28,0.06,0.05), 0.8, 0.0)
    # Torch
    reset()
    parts=[]
    handle = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,0.4), scale=(0.05,0.05,0.5), mat=m_wood, name="torch_handle")
    parts.append(handle)
    cup = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,0.95), scale=(0.09,0.09,0.12), mat=m_metal, name="torch_cup")
    parts.append(cup)
    flame = add_prim(bpy.ops.mesh.primitive_cone_add, (0,0,1.15), scale=(0.10,0.10,0.22), mat=m_flame, name="torch_flame")
    parts.append(flame)
    obj = join_all(parts, "Torch")
    export("torch")
    # Flintlock
    reset()
    parts=[]
    barrel = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,0.0), rot=(0,1.57,0), scale=(0.025,0.025,0.35), mat=m_metal, name="flint_barrel")
    parts.append(barrel)
    stock = add_prim(bpy.ops.mesh.primitive_cube_add, (-0.22,0,-0.02), scale=(0.22,0.06,0.08), mat=m_wood, name="flint_stock")
    parts.append(stock)
    trigger = add_prim(bpy.ops.mesh.primitive_cube_add, (-0.05,-0.06,-0.06), scale=(0.03,0.02,0.04), mat=m_metal, name="flint_trigger")
    parts.append(trigger)
    lock = add_prim(bpy.ops.mesh.primitive_cube_add, (0.0,0.06,0.04), scale=(0.08,0.04,0.05), mat=m_metal, name="flint_lock")
    parts.append(lock)
    obj = join_all(parts, "Flintlock")
    export("flintlock")
    # Cleaver (standalone)
    reset()
    parts=[]
    blade = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,0.5), scale=(0.05,0.015,0.6), mat=m_metal, name="cleaver_blade")
    parts.append(blade)
    guard = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,-0.12), scale=(0.16,0.02,0.05), mat=m_metal, name="cleaver_guard")
    parts.append(guard)
    handle = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,-0.28), scale=(0.025,0.025,0.18), mat=m_wood, name="cleaver_handle")
    parts.append(handle)
    obj = join_all(parts, "Cleaver")
    export("cleaver")
    # Blood Altar
    reset()
    parts=[]
    base = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,0.15), scale=(0.6,0.4,0.15), mat=m_stone, name="altar_base")
    parts.append(base)
    top = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,0.35), scale=(0.5,0.3,0.08), mat=m_stone, name="altar_top")
    parts.append(top)
    bowl = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,0.48), scale=(0.18,0.18,0.10), mat=m_metal, name="altar_bowl")
    parts.append(bowl)
    flame = add_prim(bpy.ops.mesh.primitive_cone_add, (0,0,0.62), scale=(0.12,0.12,0.20), mat=m_flame, name="altar_flame")
    parts.append(flame)
    # altar cloth draped
    cloth = add_prim(bpy.ops.mesh.primitive_plane_add, (0,0.32,0.30), rot=(1.3,0,0), scale=(0.4,0.1,0.3), mat=m_cloth, name="altar_cloth")
    parts.append(cloth)
    obj = join_all(parts, "BloodAltar")
    export("blood_altar")

# ---------- Environment ----------
def build_env():
    # Tombstone
    reset()
    m_stone = make_mat("E_Stone", (0.48,0.46,0.42), 0.85, 0.0)
    m_moss = make_mat("E_Moss", (0.25,0.35,0.18), 0.9, 0.0)
    parts=[]
    base = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,0.08), scale=(0.5,0.12,0.08), mat=m_stone, name="tomb_base")
    parts.append(base)
    stone = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,0.55), scale=(0.35,0.10,0.55), mat=m_stone, name="tomb_stone")
    parts.append(stone)
    top = add_prim(bpy.ops.mesh.primitive_uv_sphere_add, (0,0,1.15), scale=(0.36,0.10,0.12), mat=m_stone, name="tomb_top")
    parts.append(top)
    moss = add_prim(bpy.ops.mesh.primitive_plane_add, (0.15,0.11,0.7), rot=(0,0.6,0), scale=(0.2,0.01,0.25), mat=m_moss, name="tomb_moss")
    parts.append(moss)
    obj = join_all(parts, "Tombstone")
    export("tombstone")
    # Chapel pillar
    reset()
    m_marble = make_mat("E_Marble", (0.55,0.50,0.46), 0.5, 0.1)
    parts=[]
    base = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,0.12), scale=(0.35,0.35,0.12), mat=m_marble, name="pillar_base")
    parts.append(base)
    shaft = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,1.2), scale=(0.18,0.18,1.0), mat=m_marble, name="pillar_shaft")
    parts.append(shaft)
    cap = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,2.3), scale=(0.32,0.32,0.15), mat=m_marble, name="pillar_cap")
    parts.append(cap)
    obj = join_all(parts, "ChapelPillar")
    export("chapel_pillar")
    # Pendulum blade
    reset()
    m_iron = make_mat("E_Iron", (0.32,0.30,0.28), 0.4, 0.8)
    parts=[]
    arm = add_prim(bpy.ops.mesh.primitive_cylinder_add, (0,0,1.8), scale=(0.03,0.03,0.6), mat=m_iron, name="pendulum_arm")
    parts.append(arm)
    pivot = add_prim(bpy.ops.mesh.primitive_uv_sphere_add, (0,0,2.4), scale=(0.08,0.08,0.08), mat=m_iron, name="pendulum_pivot")
    parts.append(pivot)
    blade = add_prim(bpy.ops.mesh.primitive_cube_add, (0,0,1.0), scale=(0.04,0.02,0.35), mat=m_iron, name="pendulum_blade")
    parts.append(blade)
    obj = join_all(parts, "PendulumBlade")
    export("pendulum_blade")

build_executioner()
build_props()
build_env()
print("ALL DONE")
