"""Build sculpted dark-gothic Aldric (hero) and Aldric Corrupted 3D models faithful to hero_idle.png.

Exports to assets/models/:
  - aldric.glb
  - aldric_corrupted.glb
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import model_lib as ml
from build_creeps import _armored_leg, _armored_arm


def _build_greatsword(M, scale=1.0, prefix="gs"):
    """Notched gothic bastard greatsword oriented along +Z (grip at Z=0, tip at Z=1.52)."""
    steel = M["blade_steel"]
    dark = M["dark_iron"]
    leather = M["leather"]
    parts = []
    # Faceted iron wheel pommel + long leather-wrapped grip
    parts.append(ml.make_sphere_deformed(f"{prefix}_pom", loc=(0, 0, -0.26 * scale), scale=(0.052 * scale, 0.044 * scale, 0.052 * scale), subdiv=2, mat=dark))
    parts.append(ml.make_tube(f"{prefix}_grip", [(0, 0, -0.24 * scale), (0, 0, 0.14 * scale)], [0.028 * scale, 0.032 * scale], segs=9, mat=leather))
    # Swept gothic crossguard
    guard_pts = ml.catmull_rom([(-0.22 * scale, 0, 0.12 * scale), (-0.11 * scale, 0, 0.16 * scale), (0, 0, 0.17 * scale), (0.11 * scale, 0, 0.16 * scale), (0.22 * scale, 0, 0.12 * scale)], 3)
    parts.append(ml.make_tube(f"{prefix}_guard", guard_pts, [0.018 * scale, 0.024 * scale, 0.032 * scale, 0.024 * scale, 0.018 * scale], segs=7, mat=dark))
    # Tapered double-edged notched blade (wide faces in XZ plane, sharp edges along ±X!)
    bm = bmesh.new()
    segs = [
        (0.18, 0.068, 0.022),
        (0.55, 0.062, 0.019),
        (0.84, 0.050, 0.016),  # battle notch narrowing
        (0.92, 0.056, 0.016),
        (1.28, 0.038, 0.011),
        (1.56, 0.002, 0.003),
    ]
    rings = []
    for z, hw, ht in segs:
        if hw < 0.005:
            rings.append([bm.verts.new((0, 0, z * scale))])
        else:
            rings.append([
                bm.verts.new((-hw * scale, 0, z * scale)),
                bm.verts.new((0, -ht * scale, z * scale)),
                bm.verts.new((hw * scale, 0, z * scale)),
                bm.verts.new((0, ht * scale, z * scale)),
            ])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r1) == 1:
            tip = r1[0]
            for j in range(4):
                bm.faces.new((r0[j], r0[(j + 1) % 4], tip))
        else:
            for j in range(4):
                jn = (j + 1) % 4
                bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    bm.faces.new(list(reversed(rings[0])))
    parts.append(ml.new_obj_from_bm(f"{prefix}_blade", bm, mat=steel, smooth=False))
    # Central iron fuller rib
    parts.append(ml.make_tube(f"{prefix}_fuller", [(0, 0, 0.19 * scale), (0, 0, 1.05 * scale)], [0.017 * scale, 0.007 * scale], segs=6, mat=dark))
    return parts


def _build_holster_flintlock(M, prefix="hf"):
    wood = M["wood"]
    gold = M["gold"]
    steel = M["blade_steel"]
    parts = []
    pts = ml.catmull_rom([(-0.08, 0, 0.14), (-0.02, 0, 0.06), (0.04, 0, -0.04), (0.08, 0, -0.18)], 3)
    parts.append(ml.make_tube(f"{prefix}_st", pts, [0.032, 0.028, 0.025, 0.018], segs=8, scale_xy=(0.65, 1.15), mat=wood))
    parts.append(ml.make_sphere_deformed(f"{prefix}_butt", loc=(-0.09, 0, 0.15), scale=(0.030, 0.026, 0.032), subdiv=1, mat=gold))
    parts.append(ml.make_tube(f"{prefix}_brl", [(0.01, -0.02, 0.02), (0.10, -0.02, -0.22)], [0.022, 0.018], segs=8, mat=steel))
    parts.append(ml.make_beveled_box(f"{prefix}_lk", loc=(0.0, -0.035, 0.04), size=(0.055, 0.016, 0.040), bevel=0.005, mat=gold))
    return parts


def build_aldric(corrupted=False):
    ml.reset_scene()
    M = ml.material_palette()
    name = "aldric_corrupted" if corrupted else "aldric"

    if corrupted:
        armor = ml.get_pbr_mat("AL_CorrArmor", "rusted_iron", metallic=0.72, tint=(0.54, 0.78, 0.56), normal_strength=1.2, uv_scale=1.2)
        dark = ml.get_pbr_mat("AL_CorrDark", "dark_iron", metallic=0.78, tint=(0.48, 0.68, 0.50), normal_strength=1.1, uv_scale=1.3)
        steel = ml.get_pbr_mat("AL_CorrSteel", "blade_steel", metallic=0.88, tint=(0.62, 0.88, 0.64), emission_color=(0.10, 0.34, 0.14), emission_strength=0.18, normal_strength=0.95, uv_scale=1.2)
        crimson = ml.get_pbr_mat("AL_CorrScarf", "crimson_cloth", metallic=0.0, tint=(0.45, 0.68, 0.44), normal_strength=1.0, uv_scale=1.4)
        cloak = ml.get_pbr_mat("AL_CorrCloak", "ash_cloth", metallic=0.0, tint=(0.40, 0.54, 0.42), normal_strength=1.15, uv_scale=1.3)
        eye_m = M["eye_green"]
    else:
        armor = ml.get_pbr_mat("AL_Armor", "blade_steel", metallic=0.84, tint=(0.86, 0.79, 0.70), normal_strength=1.1, uv_scale=1.2)
        dark = M["dark_iron"]
        steel = M["blade_steel"]
        crimson = M["crimson_cloth"]
        cloak = M["ash_cloth"]
        eye_m = M["void"]

    skin = ml.get_pbr_mat("AL_Skin", base_color=(0.42, 0.31, 0.25) if not corrupted else (0.28, 0.35, 0.27), roughness=0.78, metallic=0.0)
    leather = M["leather"]
    gold = M["gold"]

    parts = []

    # 1. Strong grounded armored knight stance
    for s, fy, ky in [(-1, -0.05, -0.03), (1, 0.08, 0.02)]:
        parts.extend(_armored_leg(f"al_leg_{s}", s,
                                  (s * 0.165, 0.02, 0.96),
                                  (s * 0.175, ky - 0.02, 0.52),
                                  (s * 0.17, fy + 0.03, 0.12),
                                  (s * 0.18, fy - 0.21, 0.05),
                                  thigh_r=0.105, shin_r=0.088, armor_mat=armor, dark_mat=dark, rim_mat=steel, spike_knee=False))

    # 2. Pelvis, mail hauberk skirt, layered fauld tassets & crimson tabard
    parts.append(ml.make_beveled_box("al_pelv", loc=(0, 0.02, 0.99), size=(0.42, 0.28, 0.22), bevel=0.045, mat=dark, smooth=True))
    belt_pts = ml.catmull_rom([(-0.24, 0.02, 1.07), (-0.16, -0.17, 1.05), (0, -0.20, 1.03), (0.16, -0.17, 1.05), (0.24, 0.02, 1.07), (0, 0.18, 1.08), (-0.24, 0.02, 1.07)], 3)
    parts.append(ml.make_tube("al_belt", belt_pts, 0.036, segs=8, mat=leather))
    parts.append(ml.make_beveled_box("al_buckle", loc=(0, -0.215, 1.03), size=(0.08, 0.032, 0.072), bevel=0.008, mat=gold))
    # Side steel tasset plates + front tattered crimson waist strip
    for s in (-1, 1):
        parts.append(ml.make_beveled_box(f"al_tasset_{s}", loc=(s * 0.22, -0.02, 0.88), rot=(0, -s * 0.14, 0), size=(0.11, 0.24, 0.24), bevel=0.015, mat=armor))
    parts.append(ml.make_cloth_panel("al_tab", [(-0.10, -0.19, 1.04), (0, -0.21, 1.04), (0.10, -0.19, 1.04)],
                                     length=0.50, drop_vec=(0, -0.03, -1), flare=0.05, tatter=0.34, seed=17, mat=crimson))

    # 3. Sculpted fluted Gothic cuirass breastplate
    def cuirass_def(v):
        x, y, z = v.x, v.y, v.z
        w = 1.0 + 0.26 * max(0.0, z)
        d = 0.86 + 0.20 * (1.0 - abs(z))
        if y < -0.2:
            y -= 0.16 * math.exp(-(x * 2.8) ** 2) * (1.0 - abs(z) * 0.4)
        return (x * 0.26 * w, y * 0.20 * d, z * 0.30)

    parts.append(ml.make_sphere_deformed("al_chest", loc=(0, 0.0, 1.36), rot=(0.08, 0, 0), subdiv=3, deform_fn=cuirass_def, mat=armor))
    # Leather cross-strap bandolier
    parts.append(ml.make_tube("al_band", [(-0.22, -0.15, 1.56), (0.04, -0.21, 1.34), (0.22, -0.16, 1.08)], 0.022, segs=6, mat=leather))

    # 4. Layered weathered steel pauldrons seated flush onto shoulders (zero gap!)
    parts.extend(ml.make_pauldron("al_pL", side=1, center=(0.29, 0.0, 1.48), scale=0.92, spikes=0, mat=armor, rim_mat=steel, seed=1))
    parts.extend(ml.make_pauldron("al_pR", side=-1, center=(-0.29, 0.0, 1.48), scale=0.92, spikes=0, mat=armor, rim_mat=steel, seed=2))

    # 5. Thick crimson neck scarf cowl + billowing wind-swept tail + tattered dark ash cloak!
    sc_pts = ml.catmull_rom([(-0.21, 0.0, 1.66), (-0.16, -0.19, 1.60), (0, -0.22, 1.57), (0.16, -0.19, 1.60), (0.21, 0.0, 1.66), (0, 0.19, 1.70), (-0.21, 0.0, 1.66)], 3)
    parts.append(ml.make_tube("al_scarf", sc_pts, 0.072, segs=10, mat=crimson))
    parts.append(ml.make_cloth_panel("al_stail", [(-0.14, 0.20, 1.64), (0, 0.23, 1.66), (0.14, 0.20, 1.64)],
                                     length=0.58, drop_vec=(0.12, 0.72, -0.55), flare=0.14, tatter=0.38, wave_amp=0.06, seed=28, mat=crimson))
    parts.append(ml.make_cloth_panel("al_cloak", [(-0.32, 0.18, 1.62), (-0.16, 0.24, 1.66), (0, 0.26, 1.68), (0.16, 0.24, 1.66), (0.32, 0.18, 1.62)],
                                     length=1.28, rows=10, drop_vec=(0, 0.56, -0.82), flare=0.30, wave_amp=0.09, tatter=0.38, thickness=0.020, seed=39, mat=cloak))

    # 6. Head: scarred stern jaw peeking out from GOTHIC SALLET HELMET w/ flared tail & shadowed visor slit!
    parts.append(ml.make_sphere_deformed("al_face", loc=(0, -0.05, 1.80), scale=(0.125, 0.135, 0.155), subdiv=3, mat=skin))
    # Subtle scar on cheek
    parts.append(ml.make_tube("al_scar", [(0.055, -0.175, 1.80), (0.078, -0.168, 1.73)], 0.006, segs=4, mat=crimson))
    # Glowing/shadowed eyes recessed under visor brow
    for s in (-1, 1):
        parts.append(ml.make_sphere_deformed(f"al_eye_{s}", loc=(s * 0.048, -0.172, 1.83), scale=(0.022, 0.015, 0.012), subdiv=1, mat=eye_m))

    # Swept Sallet helmet dome + flared lobster-tail neck guard + crisp peaked visor brim!
    def sallet_def(v):
        x, y, z = v.x, v.y, v.z
        sx = 0.165
        sy = 0.185
        sz = 0.175
        if z < -0.15 and y > -0.1:
            # iconic flared swept sallet tail behind head
            y += 0.58 * (-z - 0.15)
            sx *= 1.15
        if y < -0.25 and z < 0.05:
            # peaked visor prow jutting forward
            y -= 0.42 * (0.1 - abs(z))
            sx *= 0.88
        return (x * sx, y * sy, z * sz)

    parts.append(ml.make_sphere_deformed("al_helm", loc=(0, -0.01, 1.88), rot=(0.14, 0, 0), subdiv=3, deform_fn=sallet_def, mat=armor))
    # Angled medieval sallet visor hooding eyes tightly + cheek guards + lower chin jaw exposed!
    parts.append(ml.make_beveled_box("al_visor_brow", loc=(0, -0.155, 1.835), rot=(0.72, 0, 0), size=(0.25, 0.14, 0.095), bevel=0.016, mat=steel))
    parts.append(ml.make_beveled_box("al_visor_slit", loc=(0, -0.190, 1.805), rot=(0.18, 0, 0), size=(0.20, 0.032, 0.022), bevel=0.002, mat=eye_m))
    for s in (-1, 1):
        parts.append(ml.make_beveled_box(f"al_cheek_{s}", loc=(s * 0.115, -0.09, 1.77), rot=(0.22, s * -0.18, s * 0.25), size=(0.045, 0.14, 0.12), bevel=0.008, mat=armor))
    # Subtle grim mouth/chin shadow & central dorsal crest ridge
    parts.append(ml.make_beveled_box("al_mouth", loc=(0, -0.165, 1.735), size=(0.068, 0.018, 0.010), bevel=0.002, mat=dark))
    crest_pts = ml.catmull_rom([(0, -0.18, 1.90), (0, -0.09, 2.04), (0, 0.08, 2.02), (0, 0.24, 1.82)], 3)
    parts.append(ml.make_tube("al_crest", crest_pts, [0.014, 0.024, 0.020, 0.012], segs=6, mat=steel))

    # 7. Articulated armored arms tucked snugly inside pauldrons
    parts.extend(_armored_arm("al_armR", -1, (-0.30, 0.0, 1.46), (-0.38, 0.04, 1.15), (-0.33, -0.15, 0.90),
                              upper_r=0.086, fore_r=0.074, armor_mat=armor, dark_mat=dark, rim_mat=steel))
    parts.extend(ml.make_hand_clawed("al_handR", (-0.33, -0.15, 0.90), down=(0.0, -0.45, -0.88), scale=0.72, claw_len=0.03, mat=dark))

    parts.extend(_armored_arm("al_armL", 1, (0.30, 0.0, 1.46), (0.38, -0.02, 1.16), (0.33, -0.18, 0.92),
                              upper_r=0.086, fore_r=0.074, armor_mat=armor, dark_mat=dark, rim_mat=steel))
    parts.extend(ml.make_hand_clawed("al_handL", (0.33, -0.18, 0.92), down=(0.0, -0.45, -0.88), scale=0.72, claw_len=0.03, mat=dark))

    # 8. Notched iron greatsword held low-back-angled (iconic Berserk/hero_idle silhouette!)
    gs_parts = _build_greatsword(M if not corrupted else {**M, "blade_steel": steel, "dark_iron": dark}, scale=0.92, prefix="al_gs")
    gs_xf = (
        Matrix.Translation((-0.34, -0.19, 0.84))
        @ Euler((0.0, 0.0, 0.12), "XYZ").to_matrix().to_4x4()
        @ Euler((-2.25, 0.0, 0.0), "XYZ").to_matrix().to_4x4()
        @ Euler((0.0, 0.0, 1.5708), "XYZ").to_matrix().to_4x4()
    )
    for p in gs_parts:
        p.matrix_world = gs_xf @ p.matrix_world
        parts.append(p)

    # 9. Belt-holstered walnut & brass flintlock pistol on left hip!
    fl_parts = _build_holster_flintlock(M, prefix="al_fl")
    fl_xf = Matrix.Translation((0.23, -0.15, 0.96)) @ Euler((0.20, 0.12, 0.40), "XYZ").to_matrix().to_4x4()
    for p in fl_parts:
        p.matrix_world = fl_xf @ p.matrix_world
        parts.append(p)

    ml.finalize_and_export(name, ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.35)


if __name__ == "__main__":
    build_aldric(corrupted=False)
    build_aldric(corrupted=True)
    print("ALDRIC MODELS DONE")
