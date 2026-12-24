"""Shared high-craft sculptural bmesh modeling and PBR material library for Wicked Iron.

Blender 5.2 compatible. All coordinates use:
  X = left/right (+X = character's left, -X = character's right)
  Y = depth (-Y = forward facing camera, +Y = back; exports to Godot +Z forward)
  Z = up (feet/base grounded at Z = 0.0)
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

TEX_DIR = "C:/Users/CLICK/Desktop/project work/anti/assets/models/textures"
MODEL_OUT = "C:/Users/CLICK/Desktop/project work/anti/assets/models"

_IMAGE_CACHE = {}
_MAT_CACHE = {}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _IMAGE_CACHE.clear()
    _MAT_CACHE.clear()


def _load_image(filename, colorspace="sRGB"):
    path = os.path.join(TEX_DIR, filename)
    key = (path, colorspace)
    if key in _IMAGE_CACHE and _IMAGE_CACHE[key].name in bpy.data.images:
        return _IMAGE_CACHE[key]
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    img.pack()
    _IMAGE_CACHE[key] = img
    return img


def get_pbr_mat(
    name,
    tex_prefix=None,
    base_color=(0.5, 0.5, 0.5),
    metallic=0.0,
    roughness=0.65,
    normal_strength=1.0,
    tint=None,
    emission_color=None,
    emission_strength=0.0,
    alpha=1.0,
    uv_scale=1.0,
):
    if name in _MAT_CACHE and _MAT_CACHE[name].name in bpy.data.materials:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (250, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission_color is not None and emission_strength > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength

    if tex_prefix:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-850, 0)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.location = (-650, 0)
        mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

        alb_node = nt.nodes.new("ShaderNodeTexImage")
        alb_node.location = (-380, 260)
        alb_node.image = _load_image(f"{tex_prefix}_albedo.png", "sRGB")
        nt.links.new(mp.outputs["Vector"], alb_node.inputs["Vector"])

        if tint is not None:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.location = (-80, 260)
            mix.inputs["Factor"].default_value = 1.0
            mix.inputs[7].default_value = (*tint, 1.0)
            nt.links.new(alb_node.outputs["Color"], mix.inputs[6])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(alb_node.outputs["Color"], bsdf.inputs["Base Color"])

        rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_rough.png")
        if os.path.exists(rgh_path):
            rgh_node = nt.nodes.new("ShaderNodeTexImage")
            rgh_node.location = (-380, -20)
            rgh_node.image = _load_image(f"{tex_prefix}_rough.png", "Non-Color")
            nt.links.new(mp.outputs["Vector"], rgh_node.inputs["Vector"])
            nt.links.new(rgh_node.outputs["Color"], bsdf.inputs["Roughness"])

        nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")
        if os.path.exists(nrm_path) and normal_strength > 0.0:
            nrm_node = nt.nodes.new("ShaderNodeTexImage")
            nrm_node.location = (-380, -300)
            nrm_node.image = _load_image(f"{tex_prefix}_normal.png", "Non-Color")
            nt.links.new(mp.outputs["Vector"], nrm_node.inputs["Vector"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.location = (-80, -300)
            nm.inputs["Strength"].default_value = normal_strength
            nt.links.new(nrm_node.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)

    if alpha < 0.999:
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else None

    _MAT_CACHE[name] = mat
    return mat


def material_palette():
    """Shared cohesive Wicked Iron dark-gothic material palette."""
    return {
        "rusted_iron": get_pbr_mat("WI_RustedIron", "rusted_iron", metallic=0.72, normal_strength=1.15, uv_scale=1.2),
        "dark_iron": get_pbr_mat("WI_DarkIron", "dark_iron", metallic=0.78, normal_strength=1.1, uv_scale=1.3),
        "blade_steel": get_pbr_mat("WI_BladeSteel", "blade_steel", metallic=0.88, normal_strength=0.9, uv_scale=1.1),
        "bone": get_pbr_mat("WI_Bone", "cracked_bone", metallic=0.0, normal_strength=1.25, uv_scale=1.4),
        "bone_dark": get_pbr_mat("WI_BoneDark", "cracked_bone", metallic=0.0, tint=(0.68, 0.60, 0.50), normal_strength=1.2, uv_scale=1.4),
        "bone_mask": get_pbr_mat("WI_BoneMask", "cracked_bone", metallic=0.05, tint=(1.05, 1.0, 0.94), normal_strength=1.35, uv_scale=1.2),
        "stone": get_pbr_mat("WI_Stone", "gothic_stone", metallic=0.0, normal_strength=1.35, uv_scale=0.9),
        "stone_dark": get_pbr_mat("WI_StoneDark", "gothic_stone", metallic=0.0, tint=(0.55, 0.52, 0.50), normal_strength=1.4, uv_scale=1.0),
        "crimson_cloth": get_pbr_mat("WI_CrimsonCloth", "crimson_cloth", metallic=0.0, normal_strength=1.0, uv_scale=1.5),
        "ash_cloth": get_pbr_mat("WI_AshCloth", "ash_cloth", metallic=0.0, normal_strength=1.1, uv_scale=1.4),
        "ivory_cloth": get_pbr_mat("WI_IvoryCloth", "ivory_cloth", metallic=0.0, normal_strength=0.95, uv_scale=1.4),
        "bog_flesh": get_pbr_mat("WI_BogFlesh", "bog_flesh", metallic=0.0, normal_strength=1.35, uv_scale=1.3),
        "bog_hair": get_pbr_mat("WI_BogHair", "dark_oak", metallic=0.0, tint=(0.35, 0.36, 0.25), normal_strength=1.1, uv_scale=2.0),
        "charred": get_pbr_mat("WI_Charred", "charred_flesh", metallic=0.05, normal_strength=1.4, uv_scale=1.3),
        "wood": get_pbr_mat("WI_Wood", "dark_oak", metallic=0.0, normal_strength=1.1, uv_scale=1.3),
        "gold": get_pbr_mat("WI_Gold", "tarnished_gold", metallic=0.88, normal_strength=0.85, uv_scale=1.2),
        "spectral": get_pbr_mat("WI_Spectral", "spectral_shroud", metallic=0.05, tint=(0.60, 0.85, 0.94), normal_strength=0.95, emission_color=(0.18, 0.65, 0.82), emission_strength=0.75, uv_scale=1.2),
        "spectral_cloth": get_pbr_mat("WI_SpectralCloth", "spectral_shroud", metallic=0.0, tint=(0.30, 0.48, 0.56), normal_strength=1.15, emission_color=(0.10, 0.34, 0.44), emission_strength=0.22, uv_scale=1.2),
        "blood": get_pbr_mat("WI_Blood", "crimson_blood", metallic=0.05, normal_strength=0.85, uv_scale=1.5),
        "chitin": get_pbr_mat("WI_Chitin", "pale_chitin", metallic=0.05, normal_strength=1.25, uv_scale=1.3),
        "leather": get_pbr_mat("WI_Leather", "aged_leather", metallic=0.0, normal_strength=1.0, uv_scale=1.6),
        "membrane": get_pbr_mat("WI_Membrane", "bat_membrane", metallic=0.0, normal_strength=1.2, uv_scale=1.4),
        "void": get_pbr_mat("WI_Void", base_color=(0.012, 0.010, 0.012), roughness=0.95, metallic=0.0),
        "wax": get_pbr_mat("WI_Wax", base_color=(0.80, 0.71, 0.52), roughness=0.44, metallic=0.0),
        "oil_amber": get_pbr_mat("WI_OilAmber", base_color=(0.86, 0.36, 0.04), roughness=0.14, metallic=0.0, emission_color=(0.95, 0.38, 0.04), emission_strength=0.58),
        "flame_outer": get_pbr_mat("WI_FlameOuter", base_color=(0.92, 0.16, 0.02), roughness=0.32, emission_color=(1.0, 0.18, 0.02), emission_strength=2.2),
        "flame_core": get_pbr_mat("WI_FlameCore", base_color=(1.0, 0.58, 0.12), roughness=0.22, emission_color=(1.0, 0.62, 0.12), emission_strength=3.1),
        "ember": get_pbr_mat("WI_Ember", base_color=(0.92, 0.18, 0.03), roughness=0.48, emission_color=(1.0, 0.22, 0.03), emission_strength=2.1),
        "eye_red": get_pbr_mat("WI_EyeRed", base_color=(1.0, 0.10, 0.06), roughness=0.2, emission_color=(1.0, 0.10, 0.06), emission_strength=3.2),
        "eye_amber": get_pbr_mat("WI_EyeAmber", base_color=(1.0, 0.58, 0.10), roughness=0.2, emission_color=(1.0, 0.56, 0.10), emission_strength=2.8),
        "eye_green": get_pbr_mat("WI_EyeGreen", base_color=(0.32, 0.96, 0.18), roughness=0.2, emission_color=(0.30, 0.95, 0.16), emission_strength=2.4),
        "eye_cyan": get_pbr_mat("WI_EyeCyan", base_color=(0.30, 0.88, 1.0), roughness=0.2, emission_color=(0.28, 0.86, 1.0), emission_strength=2.8),
        "silver": get_pbr_mat("WI_Silver", "blade_steel", metallic=0.95, tint=(1.2, 1.22, 1.28), normal_strength=0.5, uv_scale=1.5),
        "feather_ivory": get_pbr_mat("WI_FeatherIvory", "ivory_cloth", metallic=0.0, tint=(0.96, 0.92, 0.84), normal_strength=1.1, uv_scale=1.6),
        "feather_char": get_pbr_mat("WI_FeatherChar", "ash_cloth", metallic=0.0, tint=(0.42, 0.36, 0.32), normal_strength=1.15, uv_scale=1.6),
        "eclipse_core": get_pbr_mat("WI_EclipseCore", base_color=(0.01, 0.008, 0.012), roughness=0.22, metallic=0.1, emission_strength=0.0),
        "eclipse_rim": get_pbr_mat("WI_EclipseRim", base_color=(1.0, 0.62, 0.18), roughness=0.25, emission_color=(1.0, 0.58, 0.14), emission_strength=2.6),
        "enraged_fissure": get_pbr_mat("WI_EnragedFissure", base_color=(1.0, 0.16, 0.03), roughness=0.3, emission_color=(1.0, 0.20, 0.03), emission_strength=3.4),
    }


def new_obj_from_bm(name, bm, mat=None, smooth=True, collection=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    if collection is not None:
        collection.objects.link(obj)
    else:
        bpy.context.collection.objects.link(obj)
    if mat is not None:
        mesh.materials.append(mat)
    return obj


def _frame_along(tangent):
    t = tangent.normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
    n = t.cross(ref).normalized()
    b = t.cross(n).normalized()
    return n, b


def make_tube(name, points, radii, segs=12, mat=None, cap_start=True, cap_end=True,
              twist=0.0, scale_xy=None, smooth=True, close_loop=False):
    """Lofted smooth organic/mechanical tube along a 3D polyline with variable radius."""
    pts = [Vector(p) for p in points]
    if isinstance(radii, (int, float)):
        rads = [float(radii)] * len(pts)
    else:
        src = list(radii)
        if len(src) == len(pts):
            rads = src
        elif len(src) == 1:
            rads = [float(src[0])] * len(pts)
        else:
            # Smoothly resample radii list to match interpolated points length
            rads = []
            for i in range(len(pts)):
                t = (i / float(max(1, len(pts) - 1))) * (len(src) - 1)
                idx = min(len(src) - 2, int(t))
                frac = t - idx
                rads.append(src[idx] * (1.0 - frac) + src[idx + 1] * frac)
    bm = bmesh.new()
    rings = []
    n_prev = None
    b_prev = None
    for i, p in enumerate(pts):
        if close_loop:
            t = (pts[(i + 1) % len(pts)] - pts[(i - 1) % len(pts)])
        elif i == 0:
            t = pts[1] - pts[0]
        elif i == len(pts) - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        if t.length < 1e-6:
            t = Vector((0, 0, 1))
        t.normalize()
        if n_prev is None:
            n, b = _frame_along(t)
        else:
            # Parallel transport to prevent flipping
            proj = n_prev - t * n_prev.dot(t)
            if proj.length < 1e-5:
                n, b = _frame_along(t)
            else:
                n = proj.normalized()
                b = t.cross(n).normalized()
        n_prev, b_prev = n, b
        r = rads[i]
        sx, sy = (1.0, 1.0) if scale_xy is None else (scale_xy[i] if isinstance(scale_xy, list) else scale_xy)
        ring = []
        ang_off = twist * (i / max(1, len(pts) - 1))
        for j in range(segs):
            a = (j / segs) * 2.0 * math.pi + ang_off
            co = p + n * (math.cos(a) * r * sx) + b * (math.sin(a) * r * sy)
            ring.append(bm.verts.new(co))
        rings.append(ring)

    ring_count = len(rings) if close_loop else len(rings) - 1
    for i in range(ring_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % len(rings)]
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    if not close_loop:
        if cap_start and rads[0] > 1e-5:
            bm.faces.new(list(reversed(rings[0])))
        if cap_end and rads[-1] > 1e-5:
            bm.faces.new(rings[-1])
    return new_obj_from_bm(name, bm, mat=mat, smooth=smooth)


def catmull_rom(pts, samples_per_seg=4):
    """Smooth polyline interpolation through control points."""
    p = [Vector(x) for x in pts]
    if len(p) < 2:
        return p
    ext = [p[0] + (p[0] - p[1])] + p + [p[-1] + (p[-1] - p[-2])]
    out = []
    for i in range(len(p) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for s in range(samples_per_seg):
            t = s / float(samples_per_seg)
            t2, t3 = t * t, t * t * t
            v = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out.append(v)
    out.append(p[-1])
    return out


def make_spike(name, base, tip, r_base=0.04, r_tip=0.004, segs=8, mid_offset=(0, 0, 0), mat=None, smooth=True):
    b = Vector(base)
    t = Vector(tip)
    m1 = b.lerp(t, 0.35) + Vector(mid_offset) * 0.8
    m2 = b.lerp(t, 0.72) + Vector(mid_offset) * 0.55
    pts = [b, m1, m2, t]
    rads = [r_base, r_base * 0.68, r_base * 0.32, r_tip]
    return make_tube(name, pts, rads, segs=segs, mat=mat, cap_start=True, cap_end=True, smooth=smooth)


def make_lathe(name, profile_rz, loc=(0, 0, 0), rot=(0, 0, 0), segs=20, mat=None,
               flute_amp=0.0, flute_count=0, cap_bottom=True, cap_top=True, smooth=True):
    """Surface of revolution around local Z axis; profile_rz = [(r, z), ...]."""
    bm = bmesh.new()
    rings = []
    rot_m = Euler(rot, "XYZ").to_matrix().to_4x4()
    loc_v = Vector(loc)
    for r, z in profile_rz:
        ring = []
        for j in range(segs):
            a = (j / segs) * 2.0 * math.pi
            rr = r + flute_amp * math.cos(a * flute_count) if (flute_count > 0 and r > 0.002) else r
            v = loc_v + (rot_m @ Vector((math.cos(a) * rr, math.sin(a) * rr, z)))
            ring.append(bm.verts.new(v))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    if cap_bottom and profile_rz[0][0] > 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top and profile_rz[-1][0] > 1e-4:
        bm.faces.new(rings[-1])
    return new_obj_from_bm(name, bm, mat=mat, smooth=smooth)


def make_sphere_deformed(name, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1),
                         subdiv=2, deform_fn=None, mat=None, smooth=True):
    """Subdivided icosphere with optional procedural deformation function."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    if deform_fn is not None:
        for v in bm.verts:
            v.co = Vector(deform_fn(v.co))
    xform = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1.0))
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return new_obj_from_bm(name, bm, mat=mat, smooth=smooth)


def make_beveled_box(name, loc=(0, 0, 0), rot=(0, 0, 0), size=(1, 1, 1), bevel=0.03, segs=2, mat=None, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(sx, sy, sz) * 0.35),
                        segments=segs, affect="EDGES", clamp_overlap=True)
    xform = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return new_obj_from_bm(name, bm, mat=mat, smooth=smooth)


def make_extruded_poly(name, pts_2d, thickness=0.06, plane="XZ", loc=(0, 0, 0), rot=(0, 0, 0),
                       bevel=0.008, bevel_edge=False, mat=None, smooth=False):
    """Extrude a 2D closed polygon with optional chamfer/blade bevel."""
    bm = bmesh.new()
    half = thickness * 0.5
    front = []
    back = []
    for u, v in pts_2d:
        if plane == "XZ":
            front.append(bm.verts.new((u, -half, v)))
            back.append(bm.verts.new((u, half, v)))
        elif plane == "YZ":
            front.append(bm.verts.new((-half, u, v)))
            back.append(bm.verts.new((half, u, v)))
        else:
            front.append(bm.verts.new((u, v, half)))
            back.append(bm.verts.new((u, v, -half)))
    try:
        bm.faces.new(front)
        bm.faces.new(list(reversed(back)))
    except ValueError:
        pass
    n = len(pts_2d)
    for i in range(n):
        inext = (i + 1) % n
        bm.faces.new((front[i], front[inext], back[inext], back[i]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    if bevel > 0.0:
        edges = [e for e in bm.edges if len(e.link_faces) == 2]
        bmesh.ops.bevel(bm, geom=edges, offset=min(bevel, thickness * 0.35),
                        segments=1, affect="EDGES", clamp_overlap=True)
    xform = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return new_obj_from_bm(name, bm, mat=mat, smooth=smooth)


def make_blade_mesh(name, spine_pts, edge_pts, thickness=0.05, loc=(0, 0, 0), rot=(0, 0, 0), mat=None):
    """True wedge-ground blade from spine curve (thick) tapering to sharp cutting edge."""
    assert len(spine_pts) == len(edge_pts)
    bm = bmesh.new()
    n = len(spine_pts)
    half = thickness * 0.5
    sl, sr, ed = [], [], []
    for i in range(n):
        sp = Vector(spine_pts[i])
        ep = Vector(edge_pts[i])
        t = (1.0 - 0.55 * (i / max(1, n - 1))) * half
        sl.append(bm.verts.new((sp.x, sp.y - t, sp.z)))
        sr.append(bm.verts.new((sp.x, sp.y + t, sp.z)))
        ed.append(bm.verts.new((ep.x, ep.y, ep.z)))
    for i in range(n - 1):
        bm.faces.new((sl[i], sl[i + 1], ed[i + 1], ed[i]))
        bm.faces.new((sr[i], ed[i], ed[i + 1], sr[i + 1]))
        bm.faces.new((sl[i], sr[i], sr[i + 1], sl[i + 1]))
    # Caps
    bm.faces.new((sl[0], ed[0], sr[0]))
    bm.faces.new((sl[-1], sr[-1], ed[-1]))
    xform = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return new_obj_from_bm(name, bm, mat=mat, smooth=False)


def make_cloth_panel(name, top_row, length=0.8, rows=9, drop_vec=(0, 0.18, -1.0),
                     flare=0.22, wave_amp=0.055, wave_freq=1.6, tatter=0.22,
                     thickness=0.016, seed=1, mat=None):
    """Draped solidified cloth cape/cloak/tabard/shroud with jagged tattered hem."""
    rng = random.Random(seed)
    top = [Vector(p) for p in top_row]
    cols = len(top)
    center = sum(top, Vector((0, 0, 0))) / max(1, cols)
    dv = Vector(drop_vec).normalized()
    # per-column tatter length multiplier
    col_len = [1.0 - (rng.random() * tatter if (i % 2 == 1 or rng.random() < 0.65) else 0.0) for i in range(cols)]
    # make bottom look ripped in sharp peaks
    for i in range(1, cols - 1, 2):
        col_len[i] *= rng.uniform(0.76, 0.96)

    bm = bmesh.new()
    grid_f = []
    grid_b = []
    for r in range(rows):
        tv = r / float(rows - 1)
        rf = []
        rb = []
        for c in range(cols):
            tc = (c / float(max(1, cols - 1))) * 2.0 - 1.0
            base_p = top[c]
            out_dir = (base_p - center)
            out_dir.z = 0.0
            if out_dir.length > 1e-4:
                out_dir.normalize()
            cl = length * col_len[c]
            wave = math.sin(tc * math.pi * wave_freq + tv * 4.2 + seed) * wave_amp * (0.3 + 0.7 * tv)
            sway = math.cos(tv * 2.8 + seed * 0.7) * wave_amp * 0.6 * tv
            p = base_p + dv * (cl * tv) + out_dir * (flare * tv * (0.3 + 0.7 * abs(tc)))
            p.y += wave + sway
            p.x += math.sin(tv * 3.1 + tc * 2.2) * wave_amp * 0.35 * tv
            th = thickness * (1.0 - 0.55 * tv)
            rf.append(bm.verts.new(p + Vector((0, -th * 0.5, 0))))
            rb.append(bm.verts.new(p + Vector((0, th * 0.5, 0))))
        grid_f.append(rf)
        grid_b.append(rb)

    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid_f[r][c], grid_f[r][c + 1], grid_f[r + 1][c + 1], grid_f[r + 1][c]))
            bm.faces.new((grid_b[r][c], grid_b[r + 1][c], grid_b[r + 1][c + 1], grid_b[r][c + 1]))
    # Stitch edges
    for r in range(rows - 1):
        bm.faces.new((grid_f[r][0], grid_f[r + 1][0], grid_b[r + 1][0], grid_b[r][0]))
        bm.faces.new((grid_f[r][-1], grid_b[r][-1], grid_b[r + 1][-1], grid_f[r + 1][-1]))
    for c in range(cols - 1):
        bm.faces.new((grid_f[0][c], grid_b[0][c], grid_b[0][c + 1], grid_f[0][c + 1]))
        bm.faces.new((grid_f[-1][c], grid_f[-1][c + 1], grid_b[-1][c + 1], grid_b[-1][c]))
    return new_obj_from_bm(name, bm, mat=mat, smooth=True)


def make_chain(name, p0, p1, link_len=0.085, wire_r=0.013, sag=0.06, segs_ring=10, segs_wire=6, mat=None):
    """Real interlocking torus chain links along a sagging catenary curve."""
    a = Vector(p0)
    b = Vector(p1)
    chord = b - a
    total = chord.length
    if total < 1e-4:
        return None
    step = link_len * 0.68
    n_links = max(2, int(total / step))
    bm = bmesh.new()
    for i in range(n_links):
        t = (i + 0.5) / n_links
        pos = a.lerp(b, t)
        pos.z -= sag * 4.0 * t * (1.0 - t)
        # local tangent
        t_next = min(1.0, t + 0.03)
        t_prev = max(0.0, t - 0.03)
        p_next = a.lerp(b, t_next)
        p_next.z -= sag * 4.0 * t_next * (1.0 - t_next)
        p_prev = a.lerp(b, t_prev)
        p_prev.z -= sag * 4.0 * t_prev * (1.0 - t_prev)
        tan = (p_next - p_prev).normalized()
        n, bn = _frame_along(tan)
        if i % 2 == 1:
            n, bn = bn, -n
        # oblong link loop
        rx = link_len * 0.48
        ry = link_len * 0.30
        rings = []
        for k in range(segs_ring):
            th = (k / segs_ring) * 2.0 * math.pi
            cp = pos + tan * (math.cos(th) * rx) + n * (math.sin(th) * ry)
            radial = (tan * math.cos(th) + n * math.sin(th)).normalized()
            ring = []
            for j in range(segs_wire):
                ph = (j / segs_wire) * 2.0 * math.pi
                v = cp + radial * (math.cos(ph) * wire_r) + bn * (math.sin(ph) * wire_r)
                ring.append(bm.verts.new(v))
            rings.append(ring)
        for k in range(segs_ring):
            kn = (k + 1) % segs_ring
            for j in range(segs_wire):
                jn = (j + 1) % segs_wire
                bm.faces.new((rings[k][j], rings[kn][j], rings[kn][jn], rings[k][jn]))
    return new_obj_from_bm(name, bm, mat=mat, smooth=True)


def make_padlock(name, loc, rot=(0, 0, 0), scale=1.0, mat=None, void_mat=None):
    parts = []
    body = make_beveled_box(f"{name}_body", loc=(0, 0, 0), size=(0.095, 0.042, 0.11), bevel=0.012, segs=2, mat=mat)
    shackle_pts = catmull_rom([(-0.028, 0, 0.045), (-0.028, 0, 0.095), (0, 0, 0.112), (0.028, 0, 0.095), (0.028, 0, 0.045)], 4)
    shackle = make_tube(f"{name}_shackle", shackle_pts, 0.011, segs=8, mat=mat)
    parts.extend([body, shackle])
    if void_mat:
        kh = make_beveled_box(f"{name}_kh", loc=(0, -0.021, -0.005), size=(0.014, 0.008, 0.036), bevel=0.002, segs=1, mat=void_mat)
        kh2 = make_sphere_deformed(f"{name}_kh2", loc=(0, -0.022, 0.012), scale=(0.012, 0.006, 0.012), subdiv=1, mat=void_mat)
        parts.extend([kh, kh2])
    xf = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((scale, scale, scale, 1.0))
    for p in parts:
        p.matrix_world = xf @ p.matrix_world
    return parts


def make_skull(name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, jaw_open=0.0, mat=None, void_mat=None, eye_mat=None):
    """Sculpted anatomical gothic skull with cranium, brow, cheekbones, deep sockets, nose, teeth, jaw."""
    parts = []

    def cran_def(v):
        x, y, z = v.x, v.y, v.z
        # Slightly narrow temples, elongate front-to-back, flatten bottom
        sx = 0.86 - (0.10 if z < -0.1 else 0.0)
        sy = 1.04
        sz = 0.96
        if y < -0.2 and z > 0.12 and z < 0.35:
            # subtle brow ridge projection
            y -= 0.12 * math.exp(-((z - 0.22) * 8.0) ** 2) * math.exp(-(x * 1.4) ** 2)
        if y < -0.25 and abs(x) > 0.18 and abs(x) < 0.56 and z > -0.16 and z < 0.18:
            # recess eye sockets slightly
            d = math.exp(-((abs(x) - 0.34) * 5.0) ** 2 - ((z - 0.02) * 5.5) ** 2)
            y += 0.20 * d
        if y < -0.35 and abs(x) > 0.32 and z < -0.05 and z > -0.40:
            # cheekbones flare
            x *= 1.12
        if z < -0.55:
            z = -0.55 + (z + 0.55) * 0.25
        return (x * sx * 0.16, y * sy * 0.17, z * sz * 0.17)

    cran = make_sphere_deformed(f"{name}_cran", loc=(0, 0.01, 0.02), subdiv=3, deform_fn=cran_def, mat=mat)
    parts.append(cran)

    # Maxilla / upper jaw muzzle
    maxilla = make_beveled_box(f"{name}_max", loc=(0, -0.115, -0.088), size=(0.145, 0.105, 0.072), bevel=0.025, segs=2, mat=mat, smooth=True)
    parts.append(maxilla)

    # Recessed dark eye sockets + optional glowing pinpricks
    for s in (-1, 1):
        sock = make_sphere_deformed(f"{name}_sock_{s}", loc=(s * 0.056, -0.135, 0.012), scale=(0.040, 0.030, 0.038), subdiv=2, mat=void_mat or mat)
        parts.append(sock)
        if eye_mat:
            ey = make_sphere_deformed(f"{name}_eye_{s}", loc=(s * 0.056, -0.152, 0.012), scale=(0.015, 0.010, 0.013), subdiv=1, mat=eye_mat)
            parts.append(ey)
        # Cheekbone zygomatic arch
        ck = make_tube(f"{name}_cheek_{s}",
                       [(s * 0.085, -0.125, -0.042), (s * 0.122, -0.068, -0.038), (s * 0.112, 0.018, -0.032)],
                       [0.022, 0.020, 0.016], segs=8, mat=mat)
        parts.append(ck)

    # Nasal cavity
    nose = make_spike(f"{name}_nose", (0, -0.156, -0.060), (0, -0.150, -0.008), r_base=0.023, r_tip=0.006, segs=6, mat=void_mat or mat, smooth=False)
    parts.append(nose)

    # Upper teeth row
    for i in range(6):
        ang = ((i / 5.0) - 0.5) * 1.15
        tx = math.sin(ang) * 0.058
        ty = -0.122 - math.cos(ang) * 0.042
        tooth = make_beveled_box(f"{name}_ut_{i}", loc=(tx, ty, -0.128), size=(0.015, 0.012, 0.026), bevel=0.003, segs=1, mat=mat, smooth=True)
        parts.append(tooth)

    # Hinged lower mandible jaw
    jaw_pivot = Vector((0, -0.025, -0.055))
    jaw_rot = Euler((jaw_open, 0, 0), "XYZ").to_matrix().to_4x4()
    jaw_pts = catmull_rom([(-0.088, -0.02, -0.08), (-0.072, -0.132, -0.145), (0, -0.165, -0.158), (0.072, -0.132, -0.145), (0.088, -0.02, -0.08)], 3)
    jaw = make_tube(f"{name}_jaw", jaw_pts, [0.024, 0.022, 0.026, 0.022, 0.024], segs=8, mat=mat)
    jaw_parts = [jaw]
    for i in range(5):
        ang = ((i / 4.0) - 0.5) * 1.0
        tx = math.sin(ang) * 0.052
        ty = -0.122 - math.cos(ang) * 0.040
        jt = make_beveled_box(f"{name}_lt_{i}", loc=(tx, ty, -0.136), size=(0.013, 0.011, 0.020), bevel=0.002, segs=1, mat=mat, smooth=True)
        jaw_parts.append(jt)
    for jp in jaw_parts:
        jp.matrix_world = Matrix.Translation(jaw_pivot) @ jaw_rot @ Matrix.Translation(-jaw_pivot) @ jp.matrix_world
        parts.append(jp)

    xf = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((scale, scale, scale, 1.0))
    for p in parts:
        p.matrix_world = xf @ p.matrix_world
    return parts


def make_ribcage(name, center=(0, 0, 1.15), height=0.52, width=0.34, depth=0.25,
                 pairs=5, hunch=0.14, mat=None, inner_mat=None):
    parts = []
    c = Vector(center)
    # Vertebral spine column with jagged dorsal processes
    spine_pts = []
    for i in range(pairs + 2):
        t = i / float(pairs + 1)
        z = c.z - height * 0.55 + t * height * 1.15
        y = c.y + depth * 0.55 + math.sin(t * math.pi) * hunch
        spine_pts.append((c.x, y, z))
    parts.append(make_tube(f"{name}_spine", spine_pts, 0.036, segs=8, mat=mat))
    for i, sp in enumerate(spine_pts[1:-1]):
        tip = (sp[0], sp[1] + 0.075, sp[2] - 0.015)
        parts.append(make_spike(f"{name}_sp_{i}", sp, tip, r_base=0.022, r_tip=0.005, segs=6, mat=mat))

    # Curved rib pairs
    for i in range(pairs):
        t = i / float(max(1, pairs - 1))
        z = c.z - height * 0.42 + t * height * 0.88
        w = width * (0.72 + 0.34 * math.sin(t * math.pi * 0.85))
        d = depth * (0.78 + 0.25 * math.sin(t * math.pi * 0.9))
        sy = c.y + depth * 0.50 + math.sin(t * math.pi) * hunch
        gap = 0.055 if i < 2 else (0.032 + 0.045 * (1.0 - t))
        for s in (-1, 1):
            rpts = catmull_rom([
                (c.x + s * 0.025, sy, z + 0.02),
                (c.x + s * w * 0.85, sy - d * 0.25, z - 0.01),
                (c.x + s * w * 0.95, sy - d * 0.95, z - 0.06),
                (c.x + s * gap, sy - d * 1.32, z - 0.07),
            ], 3)
            rads = [0.020 - 0.005 * (k / len(rpts)) for k in range(len(rpts))]
            parts.append(make_tube(f"{name}_rib_{i}_{s}", rpts, rads, segs=7, scale_xy=(0.75, 1.35), mat=mat))

    # Sternum plate at front
    parts.append(make_beveled_box(f"{name}_stern", loc=(c.x, c.y - depth * 0.72, c.z + height * 0.08),
                                  size=(0.06, 0.028, height * 0.58), bevel=0.010, segs=2, mat=mat, smooth=True))
    if inner_mat:
        parts.append(make_sphere_deformed(f"{name}_core", loc=(c.x, c.y - 0.02, c.z - 0.02),
                                          scale=(width * 0.56, depth * 0.52, height * 0.44), subdiv=2, mat=inner_mat))
    return parts


def make_flame_cluster(name, base=(0, 0, 0), height=0.42, radius=0.16, count=7, seed=1,
                       mat_outer=None, mat_core=None):
    rng = random.Random(seed)
    parts = []
    b = Vector(base)
    for i in range(count):
        ang = (i / count) * 2.0 * math.pi + rng.uniform(-0.25, 0.25)
        r = radius * rng.uniform(0.15, 0.72)
        h = height * rng.uniform(0.60, 1.18)
        ox = math.cos(ang) * r
        oy = math.sin(ang) * r
        pts = [
            b + Vector((ox, oy, 0.0)),
            b + Vector((ox * 1.15 + rng.uniform(-0.04, 0.04), oy * 1.15 + rng.uniform(-0.04, 0.04), h * 0.35)),
            b + Vector((ox * 0.5 + rng.uniform(-0.06, 0.06), oy * 0.5 + rng.uniform(-0.05, 0.05), h * 0.72)),
            b + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.04, 0.04), h)),
        ]
        r0 = radius * rng.uniform(0.32, 0.48)
        rads = [r0, r0 * 0.85, r0 * 0.38, 0.005]
        parts.append(make_tube(f"{name}_fo_{i}", pts, rads, segs=7, mat=mat_outer))
    if mat_core:
        cpts = [b + Vector((0, 0, 0.02)), b + Vector((0.01, -0.01, height * 0.28)), b + Vector((0, 0, height * 0.58))]
        parts.append(make_tube(f"{name}_fc", cpts, [radius * 0.55, radius * 0.38, 0.012], segs=8, mat=mat_core))
    return parts


def make_helical_coil(name, center=(0, 0, 0), radius=0.22, height=0.28, turns=3.0, tube_r=0.025,
                      steps=36, mat=None):
    c = Vector(center)
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        a = t * turns * 2.0 * math.pi
        pts.append(c + Vector((math.cos(a) * radius, math.sin(a) * radius, (t - 0.5) * height)))
    return make_tube(name, pts, tube_r, segs=8, mat=mat)


def make_rivets_along(name, pts, radius=0.018, mat=None):
    bm = bmesh.new()
    for p in pts:
        m = Matrix.Translation(p) @ Matrix.Diagonal((radius, radius, radius, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=m)
    return new_obj_from_bm(name, bm, mat=mat, smooth=True)


def make_pauldron(name, side=1, center=(0.48, 0, 1.56), scale=1.0, spikes=0,
                  mat=None, rim_mat=None, spike_mat=None, seed=1):
    """Curved multi-layered gothic shoulder armor with riveted rim & optional tapered spikes."""
    rng = random.Random(seed)
    parts = []
    c = Vector(center)
    for layer in range(2):
        rad = (0.24 - layer * 0.032) * scale
        z_off = -layer * 0.145 * scale
        tilt = 0.28 + layer * 0.12
        bm = bmesh.new()
        u_segs, v_segs = 10, 6
        grid = []
        for vi in range(v_segs):
            vt = vi / float(v_segs - 1)
            phi = 0.10 + vt * (1.28 if layer == 0 else 0.72)
            row = []
            for ui in range(u_segs):
                ut = (ui / float(u_segs - 1)) - 0.5
                th = ut * math.pi * (0.98 if layer == 0 else 0.88)
                lx = side * math.sin(phi) * math.cos(th) * rad * 1.18
                ly = math.sin(phi) * math.sin(th) * rad * 1.08
                lz = math.cos(phi) * rad * 0.92 + z_off
                # slight outward flare at rim
                if vi == v_segs - 1:
                    lx *= 1.09
                    ly *= 1.06
                row.append(bm.verts.new(c + Vector((lx, ly, lz))))
            grid.append(row)
        for vi in range(v_segs - 1):
            for ui in range(u_segs - 1):
                bm.faces.new((grid[vi][ui], grid[vi][ui + 1], grid[vi + 1][ui + 1], grid[vi + 1][ui]))
        # Solidify plate
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.028 * scale)
        p_obj = new_obj_from_bm(f"{name}_l{layer}", bm, mat=mat, smooth=True)
        parts.append(p_obj)
        # Riveted trim arc on front/outer rim
        if rim_mat and layer == 0:
            rim_pts = [c + Vector((side * math.sin(1.36) * math.cos((u / 7.0 - 0.5) * math.pi * 0.98) * rad * 1.25,
                                   math.sin(1.36) * math.sin((u / 7.0 - 0.5) * math.pi * 0.98) * rad * 1.12,
                                   math.cos(1.36) * rad * 0.92 + z_off)) for u in range(8)]
            parts.append(make_tube(f"{name}_rim", rim_pts, 0.017 * scale, segs=6, mat=rim_mat))
            parts.append(make_rivets_along(f"{name}_riv", rim_pts[::2], radius=0.016 * scale, mat=rim_mat))

    # Spikes radiating from top dome
    if spikes > 0:
        for i in range(spikes):
            ang_y = (i / float(max(1, spikes - 1)) - 0.5) * 1.25 if spikes > 1 else 0.0
            phi = 0.25 + (i % 2) * 0.42 + rng.uniform(-0.08, 0.08)
            dir_v = Vector((side * math.sin(phi) * math.cos(ang_y),
                            math.sin(phi) * math.sin(ang_y),
                            math.cos(phi))).normalized()
            bp = c + dir_v * (0.20 * scale)
            slen = (0.20 + (0.06 if i % 2 == 0 else -0.02)) * scale
            tp = bp + dir_v * slen
            parts.append(make_spike(f"{name}_spk_{i}", bp, tp, r_base=0.036 * scale, r_tip=0.004,
                                    segs=7, mat=spike_mat or rim_mat or mat))
    return parts


def make_hand_clawed(name, wrist, forward=(0, -1, 0), down=(0, 0, -1), scale=1.0,
                     claw_len=0.14, mat=None, claw_mat=None):
    """Sculpted gaunt skeletal/demonic hand anchored flush to wrist with 4 splayed curved claws."""
    w = Vector(wrist)
    dn = Vector(down).normalized()
    # Keep knuckles spread neatly across horizontal X unless reaching almost sideways
    ref_x = Vector((1, 0, 0)) if abs(dn.x) < 0.85 else Vector((0, 1, 0))
    side = dn.cross(ref_x).normalized()  # downward/inward curl axis
    lat = side.cross(dn).normalized()    # horizontal knuckle-spread axis
    parts = []
    # Orient palm seamlessly along dn from wrist forward (zero floating gap!)
    palm_tip = w + dn * (0.095 * scale)
    parts.append(make_tube(f"{name}_palm", [w - dn * (0.020 * scale), palm_tip],
                           [0.036 * scale, 0.044 * scale], segs=8, scale_xy=(0.65, 1.35), mat=mat))
    for i, spread in enumerate([-0.038, -0.013, 0.013, 0.038]):
        k = palm_tip + lat * (spread * scale)
        f1 = k + dn * (0.058 * scale) + side * (0.014 * scale)
        f2 = f1 + dn * (0.045 * scale) + side * (0.038 * scale)
        ct = f2 + dn * (claw_len * 0.55 * scale) + side * (claw_len * 0.30 * scale)
        parts.append(make_tube(f"{name}_f_{i}", [k, f1, f2], [0.013 * scale, 0.010 * scale, 0.007 * scale], segs=6, mat=mat))
        parts.append(make_spike(f"{name}_cl_{i}", f2, ct, r_base=0.009 * scale, r_tip=0.002, segs=6,
                                mid_offset=dn * 0.012 * scale, mat=claw_mat or mat))
    # Thumb anchored on wrist-side of palm
    tk = w + dn * (0.045 * scale) + lat * (0.038 * scale)
    t1 = tk + dn * (0.042 * scale) + lat * (0.030 * scale)
    tt = t1 + dn * (0.060 * scale) + side * (0.025 * scale)
    parts.append(make_tube(f"{name}_thumb", [tk, t1], [0.014 * scale, 0.009 * scale], segs=6, mat=mat))
    parts.append(make_spike(f"{name}_tcl", t1, tt, r_base=0.010 * scale, r_tip=0.002, segs=6, mat=claw_mat or mat))
    return parts


def make_bat_wing(name, shoulder, side=1, span=1.25, height=0.85,
                  bone_mat=None, mem_mat=None, claw_mat=None):
    """Articulated bat/gargoyle wing with bone forearm, thumb claw, 4 radiating finger struts, scalloped membrane."""
    sh = Vector(shoulder)
    elbow = sh + Vector((side * span * 0.28, 0.14, -height * 0.08))
    wrist = sh + Vector((side * span * 0.56, -0.02, height * 0.44))
    parts = []
    parts.append(make_tube(f"{name}_arm", [sh, elbow, wrist], [0.048, 0.038, 0.030], segs=8, mat=bone_mat))
    # Thumb hook
    parts.append(make_spike(f"{name}_hook", wrist, wrist + Vector((side * 0.05, -0.10, 0.18)),
                            r_base=0.022, r_tip=0.004, segs=6, mat=claw_mat or bone_mat))
    # 4 finger tips radiating outward and down
    tips = [
        sh + Vector((side * span * 1.00, 0.10, height * 0.52)),
        sh + Vector((side * span * 0.96, 0.20, height * 0.02)),
        sh + Vector((side * span * 0.72, 0.26, -height * 0.36)),
        sh + Vector((side * span * 0.38, 0.22, -height * 0.48)),
    ]
    hip = sh + Vector((side * 0.08, 0.10, -height * 0.38))
    for i, tp in enumerate(tips):
        mid = wrist.lerp(tp, 0.48) + Vector((0, -0.03, 0.06))
        parts.append(make_tube(f"{name}_fg_{i}", [wrist, mid, tp], [0.020, 0.014, 0.006], segs=6, mat=bone_mat))

    # Scalloped membrane panels between consecutive struts
    bm = bmesh.new()
    anchors = tips + [hip]
    for i in range(len(anchors) - 1):
        a = anchors[i]
        b = anchors[i + 1]
        rows = 5
        cols = 6
        grid = []
        for r in range(rows):
            tr = r / float(rows - 1)
            row = []
            for c in range(cols):
                tc = c / float(cols - 1)
                p = wrist.lerp(a.lerp(b, tc), tr)
                # scalloped inward curve along trailing edge
                scallop = math.sin(tc * math.pi) * 0.22 * (tr ** 1.4)
                dir_in = (wrist - p).normalized() if (wrist - p).length > 1e-4 else Vector((0, 0, 1))
                p = p + dir_in * scallop
                p.y += math.sin(tc * math.pi) * 0.07 * tr
                row.append(bm.verts.new(p))
            grid.append(row)
        for r in range(rows - 1):
            for c in range(cols - 1):
                bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.014)
    parts.append(new_obj_from_bm(f"{name}_mem", bm, mat=mem_mat, smooth=True))
    return parts


def make_feather_wing(name, shoulder, side=1, span=1.55, height=1.1,
                      bone_mat=None, feather_mat=None, tip_mat=None, seed=1):
    """Multi-layered sculpted angelic wing with arched spine and overlapping curved feather blades."""
    rng = random.Random(seed)
    sh = Vector(shoulder)
    arch = catmull_rom([
        sh,
        sh + Vector((side * span * 0.24, 0.14, height * 0.36)),
        sh + Vector((side * span * 0.56, 0.22, height * 0.62)),
        sh + Vector((side * span * 0.88, 0.30, height * 0.50)),
    ], 4)
    parts = [make_tube(f"{name}_arch", arch, [0.055 * (1.0 - 0.55 * i / len(arch)) + 0.018 for i in range(len(arch))],
                       segs=8, mat=bone_mat)]
    # Primary feathers (long outer)
    for layer, (n_feath, flen_mul, fwid, y_off) in enumerate([(12, 1.0, 0.075, 0.02), (9, 0.62, 0.068, -0.025)]):
        for i in range(n_feath):
            t = 0.14 + 0.84 * (i / float(max(1, n_feath - 1)))
            idx = min(len(arch) - 1, int(t * (len(arch) - 1)))
            root = arch[idx] + Vector((0, y_off, -0.02))
            ang = -0.95 + t * 1.15
            flen = (0.42 + 0.62 * math.sin(t * math.pi * 0.92)) * flen_mul * (1.0 + rng.uniform(-0.08, 0.08))
            if side == -1 and layer == 0 and i in (3, 7):
                flen *= 0.62  # tattered broken seraph wing silhouette!
            fdir = Vector((side * (0.28 + 0.62 * t), 0.18 + 0.06 * layer, -0.78 + 0.35 * t)).normalized()
            fside = Vector((-fdir.z * side, 0.15, fdir.x * side)).normalized()
            tip = root + fdir * flen + Vector((side * 0.06, 0.08, -0.06 * t))
            mid = root.lerp(tip, 0.55) + Vector((0, -0.04, 0.02))
            bm = bmesh.new()
            v0 = bm.verts.new(root - fside * (fwid * 0.4))
            v1 = bm.verts.new(root + fside * (fwid * 0.4))
            v2 = bm.verts.new(mid + fside * fwid)
            v3 = bm.verts.new(mid - fside * fwid)
            vt = bm.verts.new(tip)
            bm.faces.new((v0, v1, v2, v3))
            bm.faces.new((v3, v2, vt))
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.014)
            fmat = tip_mat if (tip_mat and layer == 0 and i % 4 == 2) else feather_mat
            parts.append(new_obj_from_bm(f"{name}_f_{layer}_{i}", bm, mat=fmat, smooth=True))
    return parts


def apply_box_uvs(obj, scale=1.5):
    """Deterministic cubic world-space UV projection so seamless PBR maps never stretch."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x, co.y
            elif ax >= ay:
                u, v = co.y, co.z
            else:
                u, v = co.x, co.z
            loop[uv_layer].uv = (u * scale, v * scale)
    bm.to_mesh(mesh)
    bm.free()


def finalize_and_export(name, parts, ground_z=0.0, uv_scale=1.25, out_dir=MODEL_OUT,
                        center_xy=False, keep_separate=False, export_glb=True):
    """Join parts (preserving material slots), apply box UVs, ground at Z=ground_z, export .glb."""
    parts = [p for p in parts if p is not None and p.type == "MESH"]
    if not parts:
        raise RuntimeError(f"No mesh parts for {name}")
    # Flatten lists if nested
    flat = []
    for p in parts:
        if isinstance(p, (list, tuple)):
            flat.extend([x for x in p if x is not None and x.type == "MESH"])
        else:
            flat.append(p)
    parts = flat

    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    if not keep_separate and len(parts) > 1:
        bpy.ops.object.join()
        obj = bpy.context.active_object
        obj.name = name
    else:
        obj = parts[0]

    # Ground bottom Z
    objs = [obj] if not keep_separate else parts
    mn_z = min((o.matrix_world @ Vector(b)).z for o in objs for b in o.bound_box)
    mn_x = min((o.matrix_world @ Vector(b)).x for o in objs for b in o.bound_box)
    mx_x = max((o.matrix_world @ Vector(b)).x for o in objs for b in o.bound_box)
    mn_y = min((o.matrix_world @ Vector(b)).y for o in objs for b in o.bound_box)
    mx_y = max((o.matrix_world @ Vector(b)).y for o in objs for b in o.bound_box)
    shift = Vector((-(mn_x + mx_x) * 0.5 if center_xy else 0.0,
                    -(mn_y + mx_y) * 0.5 if center_xy else 0.0,
                    ground_z - mn_z))
    for o in objs:
        for v in o.data.vertices:
            v.co += shift
        o.data.update()
        apply_box_uvs(o, scale=uv_scale)

    if export_glb:
        os.makedirs(out_dir, exist_ok=True)
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        out_path = os.path.join(out_dir, f"{name}.glb")
        bpy.ops.export_scene.gltf(
            filepath=out_path,
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_texcoords=True,
            export_normals=True,
            export_materials="EXPORT",
        )
        tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in objs)
        print(f"EXPORTED {name}.glb  ({tris} tris, {len(objs[0].data.materials)} mats)")
    return obj


def flatten_parts(*items):
    out = []
    for it in items:
        if it is None:
            continue
        if isinstance(it, (list, tuple)):
            out.extend(flatten_parts(*it))
        else:
            out.append(it)
    return out
