"""Build all 10 unique dark-gothic creep & boss 3D models for Wicked Iron.

Models exported to assets/models/:
  1. iron_executioner.glb          (Boss: Marshal Halvar - upgraded from concept art)
  2. iron_executioner_enraged.glb  (Boss Phase 2: cracked glowing molten mask & armor)
  3. hollow_footman.glb            (Act I crawler_enemy: risen Cohort spearman)
  4. penitent_zealot.glb           (Act I/III shooter_enemy: chained censer inquisitor)
  5. marsh_stalker.glb             (Act II swamp_thing: spine-crested bog fiend)
  6. ironclad_templar.glb          (Act I/III shield_knight: tower-shield cathedral sentinel)
  7. crypt_gargoyle.glb            (Act I flyer_enemy: horned bat-wing gargoyle)
  8. pale_spider.glb               (Act II swamp_spider: skull-carapace cavern spider)
  9. mire_ghost.glb                (Act II swamp_ghost: shackled weeping drowned specter)
 10. burning_ghoul.glb             (Act III burning_ghoul: iron-caged tallow martyr)
 11. fallen_angel.glb              (Act III fallen_angel: blindfolded broken-halo seraph)
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import model_lib as ml


def _armored_leg(name, side, hip, knee, ankle, toe, thigh_r=0.125, shin_r=0.105,
                 armor_mat=None, dark_mat=None, rim_mat=None, spike_knee=False):
    parts = []
    # Thigh cuisse
    parts.append(ml.make_tube(f"{name}_th", [hip, knee], [thigh_r, thigh_r * 0.86], segs=10, mat=armor_mat))
    # Poleyn (curved knee cop)
    parts.append(ml.make_sphere_deformed(f"{name}_kp", loc=Vector(knee) + Vector((0, -thigh_r * 0.58, 0.01)),
                                         scale=(thigh_r * 0.72, thigh_r * 0.62, thigh_r * 0.78), subdiv=2, mat=rim_mat or armor_mat))
    if spike_knee:
        parts.append(ml.make_spike(f"{name}_kspk", Vector(knee) + Vector((0, -thigh_r * 0.9, 0.0)),
                                   Vector(knee) + Vector((0, -thigh_r * 1.9, 0.08)), r_base=0.032, r_tip=0.004, segs=6, mat=rim_mat or armor_mat))
    # Greave shin
    parts.append(ml.make_tube(f"{name}_sh", [knee, ankle], [shin_r * 1.05, shin_r * 0.78], segs=10, mat=armor_mat))
    # Shin central ridge band
    parts.append(ml.make_tube(f"{name}_band", [Vector(knee).lerp(Vector(ankle), 0.3), Vector(knee).lerp(Vector(ankle), 0.85)],
                              [0.025, 0.020], segs=6, mat=rim_mat or dark_mat))
    # Armored sabaton boot
    boot_pts = [Vector(ankle) + Vector((0, 0.06, 0.01)), Vector(ankle) + Vector((0, -0.05, -0.02)), Vector(toe)]
    parts.append(ml.make_tube(f"{name}_boot", boot_pts, [shin_r * 0.95, shin_r * 1.05, shin_r * 0.58],
                              segs=9, scale_xy=(1.05, 0.70), mat=dark_mat or armor_mat))
    return parts


def _armored_arm(name, side, shoulder, elbow, wrist, upper_r=0.105, fore_r=0.09,
                 armor_mat=None, dark_mat=None, rim_mat=None):
    parts = []
    parts.append(ml.make_tube(f"{name}_ua", [shoulder, elbow], [upper_r, upper_r * 0.82], segs=10, mat=dark_mat or armor_mat))
    # Elbow couter
    parts.append(ml.make_sphere_deformed(f"{name}_el", loc=Vector(elbow) + Vector((side * 0.03, 0.04, 0.0)),
                                         scale=(upper_r * 0.82, upper_r * 0.78, upper_r * 0.78), subdiv=2, mat=rim_mat or armor_mat))
    # Flared vambrace gauntlet
    parts.append(ml.make_tube(f"{name}_fa", [elbow, wrist], [fore_r * 0.90, fore_r * 1.06], segs=10, mat=armor_mat))
    parts.append(ml.make_tube(f"{name}_cuff", [Vector(wrist) + (Vector(elbow) - Vector(wrist)) * 0.22, wrist],
                              [fore_r * 1.18, fore_r * 1.12], segs=10, mat=rim_mat or dark_mat))
    return parts


# ============================================================================
# 1 & 2. IRON EXECUTIONER (Marshal Halvar) + Enraged Phase 2 Variant
# ============================================================================
def build_iron_executioner(enraged=False):
    ml.reset_scene()
    M = ml.material_palette()
    name = "iron_executioner_enraged" if enraged else "iron_executioner"
    armor = M["rusted_iron"]
    dark = M["dark_iron"]
    steel = M["blade_steel"]
    mask_mat = M["bone_mask"]
    cloth = M["ash_cloth"]
    crimson = M["crimson_cloth"]
    blood = M["blood"]
    eye_m = M["enraged_fissure"] if enraged else M["void"]
    trim_m = M["enraged_fissure"] if enraged else M["dark_iron"]

    parts = []

    # Heavy stance legs (slight crouch)
    for s in (-1, 1):
        hip = (s * 0.27, 0.04, 1.02)
        knee = (s * 0.30, -0.05 if s == 1 else -0.02, 0.56)
        ankle = (s * 0.29, 0.03 if s == 1 else 0.07, 0.14)
        toe = (s * 0.31, -0.24 if s == 1 else -0.18, 0.07)
        parts.extend(_armored_leg(f"leg_{s}", s, hip, knee, ankle, toe,
                                  thigh_r=0.175, shin_r=0.145, armor_mat=armor, dark_mat=dark, rim_mat=steel, spike_knee=True))

    # Pelvis / waist mail skirt + tattered lower tabard strips
    parts.append(ml.make_beveled_box("pelvis", loc=(0, 0.04, 1.06), size=(0.74, 0.44, 0.30), bevel=0.06, segs=2, mat=dark, smooth=True))
    belt_pts = ml.catmull_rom([(-0.42, 0.04, 1.18), (-0.30, -0.24, 1.15), (0, -0.30, 1.12), (0.30, -0.24, 1.15), (0.42, 0.04, 1.18), (0, 0.28, 1.20), (-0.42, 0.04, 1.18)], 3)
    parts.append(ml.make_tube("belt", belt_pts, 0.055, segs=8, mat=M["leather"]))
    parts.append(ml.make_beveled_box("belt_buckle", loc=(0, -0.32, 1.12), size=(0.14, 0.06, 0.12), bevel=0.015, mat=steel))

    # Layered front/side/back tattered skirts
    parts.append(ml.make_cloth_panel("skirt_front", [(-0.28, -0.26, 1.12), (-0.14, -0.30, 1.12), (0, -0.31, 1.12), (0.14, -0.30, 1.12), (0.28, -0.26, 1.12)],
                                     length=0.68, drop_vec=(0, -0.06, -1.0), flare=0.14, tatter=0.34, seed=11, mat=cloth))
    for s in (-1, 1):
        parts.append(ml.make_cloth_panel(f"skirt_s_{s}", [(s * 0.36, -0.18, 1.16), (s * 0.40, 0.0, 1.16), (s * 0.36, 0.18, 1.16)],
                                         length=0.62, drop_vec=(s * 0.12, 0.04, -1.0), flare=0.12, tatter=0.32, seed=20 + s, mat=crimson if s == 1 else cloth))

    # Broad hunched torso breastplate
    def chest_def(v):
        x, y, z = v.x, v.y, v.z
        w = 1.0 + 0.32 * max(0.0, z)
        d = 0.85 + 0.25 * (1.0 - abs(z))
        # keel ridge at front center
        if y < -0.2:
            y -= 0.16 * math.exp(-(x * 2.5) ** 2) * (1.0 - abs(z) * 0.5)
        return (x * 0.46 * w, y * 0.34 * d, z * 0.48)

    parts.append(ml.make_sphere_deformed("chest", loc=(0, -0.02, 1.62), rot=(0.14, 0, 0), subdiv=3, deform_fn=chest_def, mat=armor))
    # Torn shroud draped across chest
    parts.append(ml.make_cloth_panel("chest_shroud", [(-0.42, -0.26, 1.92), (-0.18, -0.34, 1.88), (0.10, -0.34, 1.90), (0.38, -0.26, 1.94)],
                                     length=0.72, drop_vec=(0, -0.04, -1.0), flare=0.06, tatter=0.38, wave_amp=0.04, seed=31, mat=cloth))

    # Huge asymmetrical spiked pauldrons (iconic Halvar silhouette!)
    parts.extend(ml.make_pauldron("pauld_L", side=1, center=(0.56, 0.02, 1.88), scale=1.35, spikes=6,
                                  mat=armor, rim_mat=steel, spike_mat=steel, seed=1))
    parts.extend(ml.make_pauldron("pauld_R", side=-1, center=(-0.54, 0.0, 1.85), scale=1.18, spikes=4,
                                  mat=armor, rim_mat=steel, spike_mat=steel, seed=2))

    # Real interlocked crisscrossing iron chains across chest + hanging padlock (proud of shroud!)
    parts.append(ml.make_chain("ch_x1", (-0.42, -0.34, 1.88), (0.38, -0.39, 1.24), link_len=0.11, wire_r=0.020, sag=0.07, mat=steel))
    parts.append(ml.make_chain("ch_x2", (0.42, -0.34, 1.88), (-0.38, -0.39, 1.24), link_len=0.11, wire_r=0.020, sag=0.07, mat=steel))
    parts.append(ml.make_chain("ch_waist", (-0.42, -0.34, 1.28), (0.42, -0.34, 1.28), link_len=0.10, wire_r=0.018, sag=0.09, mat=steel))
    parts.extend(ml.make_padlock("lock_chest", loc=(0.0, -0.45, 1.48), rot=(0.12, 0.0, 0.14), scale=1.25, mat=dark, void_mat=M["void"]))

    # Draped ragged mantle / executioner cape from hunchback shoulders
    parts.append(ml.make_cloth_panel("cape", [(-0.52, 0.24, 2.02), (-0.28, 0.32, 2.08), (0, 0.36, 2.10), (0.28, 0.32, 2.08), (0.52, 0.24, 2.02)],
                                     length=1.42, rows=10, drop_vec=(0, 0.24, -1.0), flare=0.28, wave_amp=0.09, tatter=0.35, thickness=0.024, seed=44, mat=cloth))

    # Hunched neck wrap & hood
    neck_pts = ml.catmull_rom([(-0.24, 0.02, 2.06), (-0.18, -0.22, 2.02), (0, -0.28, 2.00), (0.18, -0.22, 2.02), (0.24, 0.02, 2.06), (0, 0.24, 2.12), (-0.24, 0.02, 2.06)], 3)
    parts.append(ml.make_tube("cowl", neck_pts, 0.11, segs=10, mat=cloth))

    # Head & iconic hood pushed slightly forward
    def hood_def(v):
        x, y, z = v.x, v.y, v.z
        if y > 0.1:
            y *= 1.38
            z -= 0.18 * (y ** 2)
        return (x * 0.26, y * 0.29, z * 0.30)

    parts.append(ml.make_sphere_deformed("hood", loc=(0, -0.09, 2.26), rot=(0.24, 0, 0), subdiv=3, deform_fn=hood_def, mat=cloth))

    # Sculpted weeping cracked bone mask (angular jaw, pronounced brow & deeper sockets)
    def mask_def(v):
        x, y, z = v.x, v.y, v.z
        if y > 0.06:
            y = 0.06
        sx = 0.235 * (0.90 + 0.18 * math.exp(-((z - 0.16) * 2.4) ** 2))
        if z < -0.12:
            sx *= 0.62 + 0.38 * max(0.0, 1.0 + (z + 0.12))
        if y < -0.15 and abs(x) > 0.14 and abs(x) < 0.65 and z > 0.0 and z < 0.36:
            d = math.exp(-((abs(x) - 0.38) * 5.0) ** 2 - ((z - 0.18) * 5.6) ** 2)
            y += 0.44 * d
        if y < -0.22 and abs(x) < 0.17 and z > -0.32 and z < 0.28:
            y -= 0.24 * math.exp(-(x * 7.8) ** 2) * (0.72 + 0.28 * (0.28 - z))
        if y < -0.24 and abs(x) < 0.38 and z > -0.60 and z < -0.32:
            y += 0.14 * math.exp(-((z + 0.46) * 14.0) ** 2)
        return (x * sx, y * 0.20, z * 0.335)

    mask_loc = Vector((0, -0.24, 2.24))
    parts.append(ml.make_sphere_deformed("bone_mask", loc=mask_loc, rot=(0.22, 0, 0), subdiv=3, deform_fn=mask_def, mat=mask_mat))
    # Iron rivet band strapping mask to skull
    strap_pts = ml.catmull_rom([(-0.22, -0.18, 2.38), (-0.25, -0.02, 2.36), (0, 0.20, 2.30), (0.25, -0.02, 2.36), (0.22, -0.18, 2.38)], 3)
    parts.append(ml.make_tube("mask_strap", strap_pts, 0.018, segs=6, mat=dark))
    # Dark weeping eye sockets + blood tears streaming down cheek!
    for s in (-1, 1):
        parts.append(ml.make_sphere_deformed(f"mask_eye_{s}", loc=(s * 0.078, -0.405, 2.29), scale=(0.046, 0.026, 0.038), subdiv=2, mat=eye_m))
        # blood tear streams
        tear_pts = [(s * 0.080, -0.418, 2.265), (s * 0.092, -0.422, 2.18), (s * 0.098, -0.400, 2.08)]
        parts.append(ml.make_tube(f"tear_{s}", tear_pts, [0.013, 0.010, 0.004], segs=6, mat=M["enraged_fissure"] if enraged else blood))
    # Mask diagonal crack seam
    parts.append(ml.make_tube("mask_crack", [(-0.08, -0.405, 2.50), (-0.03, -0.428, 2.40), (-0.07, -0.420, 2.31), (-0.05, -0.405, 2.18)],
                              [0.005, 0.008, 0.007, 0.004], segs=5, mat=trim_m))

    # Molten fissures on enraged variant
    if enraged:
        parts.append(ml.make_tube("enr_cr1", [(-0.22, -0.34, 1.72), (-0.06, -0.39, 1.56), (0.04, -0.38, 1.38)], 0.018, segs=6, mat=M["enraged_fissure"]))
        parts.append(ml.make_tube("enr_cr2", [(0.18, -0.33, 1.82), (0.08, -0.39, 1.62), (0.20, -0.35, 1.44)], 0.014, segs=6, mat=M["enraged_fissure"]))
        parts.extend(ml.make_flame_cluster("enr_fl_L", base=(0.56, 0.04, 2.05), height=0.45, radius=0.14, count=5, seed=9,
                                           mat_outer=M["flame_outer"], mat_core=M["flame_core"]))
        parts.extend(ml.make_flame_cluster("enr_fl_R", base=(-0.54, 0.02, 2.02), height=0.38, radius=0.12, count=4, seed=10,
                                           mat_outer=M["flame_outer"], mat_core=M["flame_core"]))

    # Arms (left heavy gauntlet closed, right arm gripping colossal cleaver)
    parts.extend(_armored_arm("arm_L", 1, (0.58, 0.0, 1.78), (0.72, -0.06, 1.32), (0.64, -0.26, 0.96),
                              upper_r=0.145, fore_r=0.125, armor_mat=armor, dark_mat=dark, rim_mat=steel))
    parts.extend(ml.make_hand_clawed("hand_L", (0.64, -0.26, 0.96), forward=(0, -1, 0), down=(-0.15, -0.4, -1), scale=1.25, claw_len=0.06, mat=dark, claw_mat=steel))

    parts.extend(_armored_arm("arm_R", -1, (-0.56, 0.0, 1.75), (-0.70, 0.06, 1.30), (-0.56, -0.22, 0.95),
                              upper_r=0.145, fore_r=0.125, armor_mat=armor, dark_mat=dark, rim_mat=steel))
    parts.extend(ml.make_hand_clawed("hand_R", (-0.56, -0.22, 0.95), forward=(0, -1, 0), down=(0.1, -0.6, -0.8), scale=1.25, claw_len=0.05, mat=dark, claw_mat=steel))

    # MASSIVE NOTCHED BUTCHER CLEAVER: spin blade edge forward (-Y) first, then pitch tip forward-down!
    cl_parts = _build_cleaver_geometry(M, scale=1.18, prefix="boss_cl")
    cl_xf = (
        Matrix.Translation((-0.58, -0.24, 0.92))
        @ Euler((0.0, 0.0, -0.18), "XYZ").to_matrix().to_4x4()
        @ Euler((2.08, 0.0, 0.0), "XYZ").to_matrix().to_4x4()
        @ Euler((0.0, 0.0, 1.5708), "XYZ").to_matrix().to_4x4()
    )
    for p in cl_parts:
        p.matrix_world = cl_xf @ p.matrix_world
        parts.append(p)

    ml.finalize_and_export(name, ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.15)


def _build_cleaver_geometry(M, scale=1.0, prefix="cl"):
    """Detailed notched gothic butcher cleaver oriented along +Z (grip at Z=0, blade tip at Z=1.55)."""
    steel = M["blade_steel"]
    dark = M["dark_iron"]
    leather = M["leather"]
    parts = []
    # Flared iron pommel & leather-wrapped handle along -Z to +0.2
    parts.append(ml.make_sphere_deformed(f"{prefix}_pom", loc=(0, 0, -0.26 * scale), scale=(0.065 * scale, 0.055 * scale, 0.055 * scale), subdiv=2, mat=dark))
    parts.append(ml.make_tube(f"{prefix}_grip", [(0, 0, -0.24 * scale), (0, 0, 0.24 * scale)], [0.042 * scale, 0.048 * scale], segs=10, mat=leather))
    # Cross-cord leather ridges
    for i in range(6):
        z = (-0.18 + i * 0.072) * scale
        parts.append(ml.make_tube(f"{prefix}_wrap_{i}", [(-0.044 * scale, 0, z), (0, -0.048 * scale, z + 0.015 * scale), (0.044 * scale, 0, z), (0, 0.048 * scale, z - 0.015 * scale), (-0.044 * scale, 0, z)],
                                  0.009 * scale, segs=5, mat=dark))
    # Riveted bolster tang
    parts.append(ml.make_beveled_box(f"{prefix}_bolster", loc=(0, 0, 0.28 * scale), size=(0.13 * scale, 0.08 * scale, 0.09 * scale), bevel=0.012 * scale, mat=dark))
    # Wedge-ground wide butcher blade with jagged notches!
    spine_pts = [
        (0.03 * scale, 0, 0.28 * scale),
        (0.04 * scale, 0, 0.58 * scale),
        (0.05 * scale, 0, 0.88 * scale),
        (0.055 * scale, 0, 1.18 * scale),
        (0.05 * scale, 0, 1.48 * scale),
    ]
    edge_pts = [
        (-0.18 * scale, 0, 0.30 * scale),
        (-0.22 * scale, 0, 0.58 * scale),
        (-0.20 * scale, 0, 0.72 * scale),  # dramatic combat notch!
        (-0.28 * scale, 0, 1.16 * scale),
        (-0.34 * scale, 0, 1.44 * scale),
    ]
    parts.append(ml.make_blade_mesh(f"{prefix}_blade", spine_pts, edge_pts, thickness=0.058 * scale, mat=steel))
    # Spine iron reinforcement strip + rivets
    parts.append(ml.make_tube(f"{prefix}_sp", spine_pts, 0.022 * scale, segs=6, mat=dark))
    # Hanging hole ring emblem near blade tip
    hole_pts = [(math.cos(a) * 0.045 * scale - 0.09 * scale, 0, math.sin(a) * 0.045 * scale + 1.32 * scale)
                for a in [i / 12.0 * 2.0 * math.pi for i in range(13)]]
    parts.append(ml.make_tube(f"{prefix}_hole", hole_pts, 0.012 * scale, segs=6, mat=M["void"], close_loop=True))
    return parts


# ============================================================================
# 3. HOLLOW FOOTMAN (Act I crawler_enemy — faithful to hollow_footman.png)
# ============================================================================
def build_hollow_footman():
    ml.reset_scene()
    M = ml.material_palette()
    armor = M["rusted_iron"]
    dark = M["dark_iron"]
    steel = M["blade_steel"]
    bone = M["bone"]
    crimson = M["crimson_cloth"]
    ash = M["ash_cloth"]
    wood = M["wood"]

    parts = []
    # Slight hunched staggering gait
    for s, fy, ky in [(-1, -0.06, -0.04), (1, 0.14, 0.04)]:
        parts.extend(_armored_leg(f"hf_leg_{s}", s, (s * 0.17, 0.02, 0.88), (s * 0.19, ky, 0.48),
                                  (s * 0.18, fy + 0.05, 0.11), (s * 0.19, fy - 0.18, 0.05),
                                  thigh_r=0.095, shin_r=0.082, armor_mat=armor, dark_mat=dark, rim_mat=steel))

    # Pelvis & ragged tabard strips
    parts.append(ml.make_beveled_box("hf_pelv", loc=(0, 0.03, 0.92), size=(0.40, 0.28, 0.20), bevel=0.04, mat=dark, smooth=True))
    parts.append(ml.make_cloth_panel("hf_tab_f", [(-0.18, -0.15, 0.96), (0, -0.18, 0.96), (0.18, -0.15, 0.96)],
                                     length=0.52, drop_vec=(0, -0.06, -1), flare=0.08, tatter=0.35, seed=3, mat=ash))
    parts.append(ml.make_cloth_panel("hf_tab_b", [(-0.20, 0.18, 0.96), (0, 0.21, 0.96), (0.20, 0.18, 0.96)],
                                     length=0.58, drop_vec=(0, 0.12, -1), flare=0.14, tatter=0.35, seed=4, mat=ash))

    # Exposed bony spine/ribcage peeking beneath dented rusted breastplate
    parts.extend(ml.make_ribcage("hf_ribs", center=(0, -0.04, 1.24), height=0.42, width=0.20, depth=0.15, pairs=4, hunch=0.16, mat=bone, inner_mat=M["void"]))
    parts.append(ml.make_beveled_box("hf_plate", loc=(0, -0.14, 1.32), rot=(0.24, 0, 0), size=(0.44, 0.18, 0.36), bevel=0.06, mat=armor, smooth=True))
    # Leather belt
    parts.append(ml.make_tube("hf_belt", [(-0.24, 0.02, 1.00), (0, -0.18, 0.98), (0.24, 0.02, 1.00), (0, 0.20, 1.02), (-0.24, 0.02, 1.00)],
                              0.032, segs=7, mat=M["leather"]))

    # Iconic spiked left pauldron + smaller right pauldron
    parts.extend(ml.make_pauldron("hf_pL", side=1, center=(0.32, -0.04, 1.48), scale=0.88, spikes=4,
                                  mat=armor, rim_mat=steel, spike_mat=steel, seed=12))
    parts.extend(ml.make_pauldron("hf_pR", side=-1, center=(-0.30, -0.04, 1.46), scale=0.72, spikes=0,
                                  mat=armor, rim_mat=steel, seed=13))

    # Tattered crimson neck scarf + back cloak rag
    sc_pts = ml.catmull_rom([(-0.18, -0.02, 1.56), (-0.12, -0.20, 1.50), (0, -0.24, 1.48), (0.12, -0.20, 1.50), (0.18, -0.02, 1.56), (0, 0.14, 1.62), (-0.18, -0.02, 1.56)], 3)
    parts.append(ml.make_tube("hf_scarf", sc_pts, 0.055, segs=8, mat=crimson))
    parts.append(ml.make_cloth_panel("hf_rag", [(-0.20, 0.14, 1.58), (0, 0.20, 1.60), (0.20, 0.14, 1.58)],
                                     length=0.52, drop_vec=(0, 0.34, -1), flare=0.14, tatter=0.38, seed=14, mat=crimson))

    # Hunched skeletal head with open screaming jaw + cracked rusted kettle-helm!
    parts.extend(ml.make_skull("hf_skull", loc=(0, -0.20, 1.72), rot=(0.24, 0, 0), scale=1.08, jaw_open=0.34,
                               mat=bone, void_mat=M["void"], eye_mat=M["eye_red"]))
    # Classic wide-brimmed Gothic kettle-helm
    helm_prof = [(0.02, 0.22), (0.10, 0.20), (0.165, 0.14), (0.195, 0.04), (0.275, -0.04), (0.26, -0.06), (0.18, 0.0), (0.16, 0.06)]
    parts.append(ml.make_lathe("hf_helm", helm_prof, loc=(0, -0.17, 1.76), rot=(0.18, 0, 0), segs=18, mat=armor))
    parts.append(ml.make_rivets_along("hf_hriv", [(math.cos(a) * 0.22, -0.17 + math.sin(a) * 0.22, 1.75) for a in [i / 8.0 * 2.0 * math.pi for i in range(8)]], radius=0.014, mat=steel))

    # Gaunt bony upper arms + armored vambrace gauntlets two-handing a jagged spear!
    parts.append(ml.make_tube("hf_uaL", [(0.28, -0.04, 1.44), (0.34, -0.20, 1.14)], 0.036, segs=7, mat=bone))
    parts.append(ml.make_tube("hf_faL", [(0.34, -0.20, 1.14), (0.22, -0.44, 0.94)], [0.055, 0.062], segs=8, mat=armor))
    parts.append(ml.make_tube("hf_uaR", [(-0.26, -0.04, 1.42), (-0.32, -0.16, 1.12)], 0.036, segs=7, mat=bone))
    parts.append(ml.make_tube("hf_faR", [(-0.32, -0.16, 1.12), (-0.18, -0.36, 0.90)], [0.055, 0.062], segs=8, mat=armor))
    parts.extend(ml.make_hand_clawed("hf_hL", (0.22, -0.44, 0.94), scale=0.72, claw_len=0.04, mat=dark))
    parts.extend(ml.make_hand_clawed("hf_hR", (-0.18, -0.36, 0.90), scale=0.72, claw_len=0.04, mat=dark))

    # Two-handed wooden spear pointing straight forward (-Y)!
    sp_start = Vector((-0.02, 0.78, 0.92))
    sp_tip_base = Vector((0.02, -0.92, 0.86))
    parts.append(ml.make_tube("hf_shaft", [sp_start, sp_tip_base], [0.024, 0.026], segs=8, mat=wood))
    parts.append(ml.make_tube("hf_collar", [sp_tip_base + Vector((0, 0.14, 0.0)), sp_tip_base], [0.034, 0.040], segs=8, mat=dark))
    # Jagged leaf spearhead blade
    sh_poly = [(-0.04, 0.0), (-0.075, -0.14), (-0.045, -0.22), (-0.06, -0.28), (0.0, -0.52), (0.055, -0.26), (0.072, -0.13), (0.04, 0.0)]
    parts.append(ml.make_extruded_poly("hf_head", sh_poly, thickness=0.022, plane="XY", loc=(0.02, -0.92, 0.86), bevel=0.008, mat=steel))

    ml.finalize_and_export("hollow_footman", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.35)


# ============================================================================
# 4. PENITENT ZEALOT (Act I/III shooter_enemy — faithful to penitent_zealot.png)
# ============================================================================
def build_penitent_zealot():
    ml.reset_scene()
    M = ml.material_palette()
    ash = M["ash_cloth"]
    crimson = M["crimson_cloth"]
    ivory = M["ivory_cloth"]
    bone = M["bone"]
    dark = M["dark_iron"]
    iron = M["rusted_iron"]
    wood = M["wood"]

    parts = []
    # Scuffed leather boots peeking under tattered robe hem
    for s, fy in [(-1, -0.05), (1, 0.12)]:
        parts.append(ml.make_tube(f"pz_boot_{s}", [(s * 0.15, fy + 0.06, 0.24), (s * 0.15, fy + 0.04, 0.07), (s * 0.16, fy - 0.18, 0.04)],
                                  [0.065, 0.072, 0.048], segs=8, mat=M["leather"]))

    # Tapered tattered split liturgical robe
    robe_prof = [(0.42, 0.14), (0.37, 0.42), (0.29, 0.78), (0.24, 1.08), (0.29, 1.38), (0.24, 1.56), (0.14, 1.62)]
    parts.append(ml.make_lathe("pz_robe", robe_prof, loc=(0, 0.02, 0.0), segs=16, mat=ivory, flute_amp=0.032, flute_count=7))
    # Torn outer tattered dark shawl/mantle over shoulders & arms
    parts.append(ml.make_cloth_panel("pz_cape", [(-0.34, 0.12, 1.56), (-0.16, 0.24, 1.60), (0.16, 0.24, 1.60), (0.34, 0.12, 1.56)],
                                     length=0.95, drop_vec=(0, 0.16, -1), flare=0.22, tatter=0.38, seed=21, mat=ash))
    # Crimson central stole band down chest
    parts.append(ml.make_cloth_panel("pz_stole", [(-0.085, -0.26, 1.52), (0, -0.28, 1.52), (0.085, -0.26, 1.52)],
                                     length=1.18, drop_vec=(0, -0.05, -1), flare=0.04, tatter=0.28, seed=22, mat=crimson))

    # Heavy penitent chains coiled around torso + hanging padlock!
    parts.append(ml.make_chain("pz_c1", (-0.30, -0.18, 1.48), (0.28, -0.24, 1.24), link_len=0.08, wire_r=0.014, sag=0.07, mat=iron))
    parts.append(ml.make_chain("pz_c2", (0.28, -0.18, 1.48), (-0.28, -0.25, 1.22), link_len=0.08, wire_r=0.014, sag=0.07, mat=iron))
    parts.append(ml.make_chain("pz_c3", (-0.28, -0.22, 1.02), (0.28, -0.22, 1.02), link_len=0.075, wire_r=0.013, sag=0.09, mat=dark))
    parts.extend(ml.make_padlock("pz_lock", loc=(0.0, -0.34, 1.28), rot=(0.12, 0, -0.15), scale=1.0, mat=dark, void_mat=M["void"]))
    parts.extend(ml.make_padlock("pz_lock2", loc=(-0.26, -0.14, 0.88), rot=(0, 0.3, 0.4), scale=0.82, mat=dark, void_mat=M["void"]))

    # Iconic bent pointed executioner/penitent hood + shadowed hollow skull!
    parts.extend(ml.make_skull("pz_skull", loc=(0, -0.15, 1.72), rot=(0.18, 0, 0), scale=1.02, jaw_open=0.16,
                               mat=bone, void_mat=M["void"], eye_mat=M["eye_amber"]))
    hood_pts = ml.catmull_rom([(0, -0.12, 1.60), (0, -0.06, 1.82), (0, 0.08, 2.04), (0, 0.24, 2.26), (0.04, 0.34, 2.40)], 3)
    hood_rads = [0.22, 0.21, 0.16, 0.085, 0.014]
    parts.append(ml.make_tube("pz_hood", hood_pts, hood_rads, segs=12, scale_xy=(1.02, 1.15), mat=ash))
    # Draped cowl collar
    parts.append(ml.make_tube("pz_cowl", [(-0.22, 0.0, 1.56), (0, -0.24, 1.50), (0.22, 0.0, 1.56), (0, 0.20, 1.62), (-0.22, 0.0, 1.56)],
                              0.085, segs=9, mat=ash))

    # Bandaged skeletal arms gripping the spiked brazier-censer staff
    parts.append(ml.make_tube("pz_uaL", [(0.26, -0.02, 1.44), (0.32, -0.20, 1.18)], 0.052, segs=8, mat=ash))
    parts.append(ml.make_tube("pz_faL", [(0.32, -0.20, 1.18), (0.16, -0.44, 1.00)], [0.045, 0.038], segs=8, mat=ivory))
    parts.append(ml.make_tube("pz_uaR", [(-0.26, -0.02, 1.44), (-0.30, -0.18, 1.16)], 0.052, segs=8, mat=ash))
    parts.append(ml.make_tube("pz_faR", [(-0.30, -0.18, 1.16), (-0.14, -0.34, 0.94)], [0.045, 0.038], segs=8, mat=ivory))

    # Long spiked iron-caged brazier-censer staff!
    st_a = Vector((-0.02, 0.56, 0.88))
    st_b = Vector((0.02, -0.78, 1.08))
    parts.append(ml.make_tube("pz_staff", [st_a, st_b], [0.026, 0.032], segs=8, mat=wood))
    # Iron collar & spiked cage brazier head
    cage_c = st_b + Vector((0.0, -0.14, 0.02))
    parts.append(ml.make_tube("pz_col1", [st_b + Vector((0, 0.06, -0.01)), st_b + Vector((0, -0.04, 0.01))], [0.045, 0.075], segs=10, mat=iron))
    # 8 curved wrought-iron cage ribs around glowing ember core
    for i in range(8):
        a = (i / 8.0) * 2.0 * math.pi
        p0 = st_b + Vector((math.cos(a) * 0.065, -0.03, math.sin(a) * 0.065))
        p1 = cage_c + Vector((math.cos(a) * 0.135, 0.0, math.sin(a) * 0.135))
        p2 = cage_c + Vector((math.cos(a) * 0.065, -0.14, math.sin(a) * 0.065))
        parts.append(ml.make_tube(f"pz_bar_{i}", [p0, p1, p2], 0.012, segs=6, mat=dark))
        if i % 2 == 0:
            parts.append(ml.make_spike(f"pz_cspk_{i}", p1, cage_c + Vector((math.cos(a) * 0.21, 0.0, math.sin(a) * 0.21)), r_base=0.018, r_tip=0.003, segs=6, mat=iron))
    # Tip spike + glowing amber-red ember core inside cage!
    parts.append(ml.make_spike("pz_tip", cage_c + Vector((0, -0.14, 0)), cage_c + Vector((0, -0.28, 0.02)), r_base=0.036, r_tip=0.004, segs=6, mat=iron))
    parts.append(ml.make_sphere_deformed("pz_ember", loc=cage_c, scale=(0.085, 0.085, 0.085), subdiv=2, mat=M["ember"]))
    parts.extend(ml.make_flame_cluster("pz_fl", base=cage_c + Vector((0, 0, 0.06)), height=0.22, radius=0.075, count=4, seed=5,
                                       mat_outer=M["flame_outer"], mat_core=M["flame_core"]))

    ml.finalize_and_export("penitent_zealot", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.3)


# ============================================================================
# 5. MARSH STALKER (Act II swamp_thing — faithful to marsh_stalker.png)
# ============================================================================
def build_marsh_stalker():
    ml.reset_scene()
    M = ml.material_palette()
    flesh = M["bog_flesh"]
    bone = M["bone"]
    hair = M["bog_hair"]
    void = M["void"]
    claw = M["dark_iron"]

    parts = []
    # Digitigrade crouching beast legs
    for s in (-1, 1):
        hip = (s * 0.20, 0.30, 0.90)
        knee = (s * 0.24, 0.02, 0.56)
        hock = (s * 0.22, 0.44, 0.30)
        foot = (s * 0.22, 0.20, 0.05)
        lpts = ml.catmull_rom([hip, knee, hock, foot], 3)
        parts.append(ml.make_tube(f"ms_leg_{s}", lpts, [0.115, 0.082, 0.055, 0.048], segs=9, mat=flesh))
        # Clawed toes
        for ti, tx in enumerate([-0.055, -0.018, 0.02, 0.058]):
            tb = Vector(foot) + Vector((tx, -0.04, 0.0))
            parts.append(ml.make_spike(f"ms_toe_{s}_{ti}", tb, tb + Vector((tx * 0.4, -0.17, -0.03)), r_base=0.018, r_tip=0.003, segs=6, mat=claw))

    # Hunched arched gaunt spine torso!
    torso_pts = ml.catmull_rom([(0, 0.34, 0.88), (0, 0.28, 1.18), (0, 0.08, 1.48), (0, -0.22, 1.54), (0, -0.44, 1.38)], 4)
    torso_rads = [0.17, 0.14, 0.24, 0.26, 0.13]
    parts.append(ml.make_tube("ms_torso", torso_pts, torso_rads, segs=12, scale_xy=(0.95, 1.05), mat=flesh))

    # Prominent curved jagged dorsal spine crest plates down entire back!
    for i in range(12):
        t = i / 11.0
        idx = min(len(torso_pts) - 1, int(t * (len(torso_pts) - 1)))
        bp = torso_pts[idx] + Vector((0, 0.04, torso_rads[min(len(torso_rads) - 1, int(t * (len(torso_rads) - 1)))] * 0.65))
        sh = 0.12 + 0.11 * math.sin(t * math.pi)
        tip = bp + Vector((0, 0.14, sh))
        parts.append(ml.make_spike(f"ms_dsp_{i}", bp, tip, r_base=0.038, r_tip=0.005, segs=6, mid_offset=(0, 0.03, 0.02), mat=bone))

    # Exposed curved pale ribcage jutting from gaunt bog flesh!
    for i in range(5):
        z = 1.10 + i * 0.082
        y_back = 0.20 - i * 0.055
        for s in (-1, 1):
            rpts = ml.catmull_rom([(s * 0.04, y_back, z + 0.04), (s * 0.26, y_back - 0.12, z), (s * 0.22, y_back - 0.30, z - 0.08), (s * 0.07, y_back - 0.36, z - 0.11)], 3)
            parts.append(ml.make_tube(f"ms_rib_{i}_{s}", rpts, 0.021, segs=7, mat=bone))

    # Dripping peat/tendon strands hanging beneath belly & arms
    rng = random.Random(77)
    for i in range(10):
        px = rng.uniform(-0.26, 0.26)
        py = rng.uniform(-0.22, 0.22)
        pz = rng.uniform(1.05, 1.38)
        hlen = rng.uniform(0.18, 0.42)
        pts = [(px, py, pz), (px + rng.uniform(-0.04, 0.04), py + rng.uniform(-0.04, 0.04), pz - hlen * 0.5), (px, py, pz - hlen)]
        parts.append(ml.make_tube(f"ms_tend_{i}", pts, [0.016, 0.010, 0.003], segs=5, mat=flesh))

    # Gaunt sunken skull head reaching forward + wet stringy swamp hair draped off skull!
    parts.extend(ml.make_skull("ms_head", loc=(0, -0.54, 1.36), rot=(0.30, 0, 0), scale=1.22, jaw_open=0.45,
                               mat=flesh, void_mat=void, eye_mat=M["eye_green"]))
    for i in range(11):
        ang = (i / 10.0 - 0.5) * 1.9
        sx = math.sin(ang) * 0.15
        sy = -0.44 + math.cos(ang) * 0.11
        sz = 1.48
        pts = ml.catmull_rom([(sx, sy, sz), (sx * 1.25, sy + 0.10, sz - 0.22), (sx * 1.15, sy + 0.16, sz - 0.48), (sx * 1.05, sy + 0.20, sz - 0.64)], 3)
        parts.append(ml.make_tube(f"ms_hair_{i}", pts, [0.018, 0.012, 0.007, 0.002], segs=5, mat=hair))

    # Long dragging oversized arms ending in splayed clawed hands!
    for s, offy in [(-1, -0.14), (1, 0.08)]:
        sh = (s * 0.28, -0.20, 1.44)
        el = (s * 0.42, -0.12 + offy * 0.3, 0.96)
        wr = (s * 0.36, -0.34 + offy, 0.42)
        parts.append(ml.make_tube(f"ms_arm_{s}", ml.catmull_rom([sh, el, wr], 3), [0.10, 0.072, 0.056], segs=9, mat=flesh))
        parts.extend(ml.make_hand_clawed(f"ms_hnd_{s}", wr, forward=(s * 0.15, -1, 0), down=(0, -0.32, -1), scale=1.32, claw_len=0.22, mat=flesh, claw_mat=claw))

    ml.finalize_and_export("marsh_stalker", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.25)


# ============================================================================
# 6. IRONCLAD TEMPLAR (Act I/III shield_knight — UNIQUE cathedral sentinel)
# ============================================================================
def build_ironclad_templar():
    ml.reset_scene()
    M = ml.material_palette()
    dark = M["dark_iron"]
    iron = M["rusted_iron"]
    steel = M["blade_steel"]
    gold = M["gold"]
    crimson = M["crimson_cloth"]

    parts = []
    # Solid pillar-like plated legs
    for s in (-1, 1):
        parts.extend(_armored_leg(f"it_leg_{s}", s, (s * 0.21, 0.02, 0.98), (s * 0.22, -0.02, 0.54),
                                  (s * 0.22, 0.04, 0.12), (s * 0.23, -0.20, 0.06),
                                  thigh_r=0.14, shin_r=0.12, armor_mat=dark, dark_mat=iron, rim_mat=gold, spike_knee=False))

    # Tabard & tassets
    parts.append(ml.make_beveled_box("it_pelv", loc=(0, 0.02, 1.04), size=(0.56, 0.36, 0.24), bevel=0.04, mat=iron, smooth=True))
    parts.append(ml.make_cloth_panel("it_tab_f", [(-0.18, -0.21, 1.06), (0, -0.23, 1.06), (0.18, -0.21, 1.06)],
                                     length=0.66, drop_vec=(0, -0.04, -1), flare=0.06, tatter=0.22, seed=41, mat=crimson))
    parts.append(ml.make_cloth_panel("it_tab_b", [(-0.20, 0.22, 1.06), (0, 0.24, 1.06), (0.20, 0.22, 1.06)],
                                     length=0.72, drop_vec=(0, 0.08, -1), flare=0.10, tatter=0.26, seed=42, mat=crimson))

    # Fluted cuirass breastplate + gold cross trim
    parts.append(ml.make_lathe("it_torso", [(0.26, 1.08), (0.31, 1.32), (0.34, 1.62), (0.26, 1.80), (0.14, 1.86)],
                               loc=(0, 0, 0), segs=16, flute_amp=0.018, flute_count=8, mat=dark))
    parts.append(ml.make_beveled_box("it_cross_v", loc=(0, -0.33, 1.46), size=(0.045, 0.03, 0.42), bevel=0.008, mat=gold))
    parts.append(ml.make_beveled_box("it_cross_h", loc=(0, -0.33, 1.56), size=(0.24, 0.03, 0.045), bevel=0.008, mat=gold))

    # Layered cathedral pauldrons with subtle gold edging
    parts.extend(ml.make_pauldron("it_pL", side=1, center=(0.44, 0.0, 1.72), scale=1.08, spikes=2, mat=dark, rim_mat=gold, spike_mat=steel, seed=5))
    parts.extend(ml.make_pauldron("it_pR", side=-1, center=(-0.44, 0.0, 1.72), scale=1.08, spikes=2, mat=dark, rim_mat=gold, spike_mat=steel, seed=6))

    # Iconic Gothic pointed Great-Helm with glowing cruciform visor slit + BROKEN IRON HALO CREST!
    helm_prof = [(0.19, 1.80), (0.20, 1.98), (0.185, 2.16), (0.11, 2.30), (0.02, 2.38)]
    parts.append(ml.make_lathe("it_helm", helm_prof, loc=(0, -0.02, 0.0), segs=12, mat=steel))
    # Cruciform visor ridge & glowing amber slit seated flush against helm cone
    parts.append(ml.make_beveled_box("it_vis_v", loc=(0, -0.185, 2.04), rot=(0.14, 0, 0), size=(0.04, 0.065, 0.28), bevel=0.006, mat=gold))
    parts.append(ml.make_beveled_box("it_vis_h", loc=(0, -0.185, 2.08), rot=(0.14, 0, 0), size=(0.24, 0.065, 0.04), bevel=0.006, mat=gold))
    parts.append(ml.make_beveled_box("it_eye_slit", loc=(0, -0.198, 2.08), rot=(0.14, 0, 0), size=(0.19, 0.03, 0.022), bevel=0.002, mat=M["eye_amber"]))
    # Broken spiked iron halo crown behind helm!
    halo_pts = [(math.cos(a) * 0.34, 0.14, 2.16 + math.sin(a) * 0.34) for a in [(-0.2 + i / 10.0 * 1.4) * math.pi for i in range(11)]]
    parts.append(ml.make_tube("it_halo", halo_pts, 0.022, segs=7, mat=gold))
    for i in range(1, 10, 2):
        p = Vector(halo_pts[i])
        out = (p - Vector((0, 0.14, 2.16))).normalized()
        parts.append(ml.make_spike(f"it_hspk_{i}", p, p + out * 0.16, r_base=0.022, r_tip=0.003, segs=6, mat=gold))

    # Right arm holding heavy spiked cathedral flail/mace
    parts.extend(_armored_arm("it_armR", -1, (-0.44, 0, 1.66), (-0.54, -0.06, 1.24), (-0.48, -0.28, 1.00),
                              upper_r=0.11, fore_r=0.095, armor_mat=dark, dark_mat=iron, rim_mat=gold))
    parts.append(ml.make_tube("it_mace_h", [(-0.48, -0.28, 0.72), (-0.48, -0.28, 1.48)], [0.026, 0.032], segs=8, mat=M["wood"]))
    parts.append(ml.make_chain("it_flail_ch", (-0.48, -0.28, 1.48), (-0.48, -0.34, 1.18), link_len=0.075, wire_r=0.013, sag=0.01, mat=steel))
    orb_c = Vector((-0.48, -0.34, 1.08))
    parts.append(ml.make_sphere_deformed("it_flail_orb", loc=orb_c, scale=(0.115, 0.115, 0.115), subdiv=2, mat=iron))
    for dir_v in [(1,0,0), (-1,0,0), (0,1,0), (0,-1,0), (0,0,1), (0,0,-1), (0.7,0.7,0), (-0.7,-0.7,0), (0.7,-0.7,0), (-0.7,0.7,0)]:
        dv = Vector(dir_v).normalized()
        parts.append(ml.make_spike(f"it_fs_{dv.x:.1f}_{dv.y:.1f}_{dv.z:.1f}", orb_c + dv * 0.09, orb_c + dv * 0.21, r_base=0.024, r_tip=0.004, segs=6, mat=steel))

    # Left arm carrying MASSIVE RIVETED TOWER/KITE SHIELD (signature silhouette!)
    parts.extend(_armored_arm("it_armL", 1, (0.44, 0, 1.66), (0.48, -0.10, 1.24), (0.34, -0.36, 1.16),
                              upper_r=0.11, fore_r=0.095, armor_mat=dark, dark_mat=iron, rim_mat=gold))
    sh_poly = [(-0.34, 0.72), (-0.36, 0.42), (-0.28, -0.05), (-0.14, -0.46), (0.0, -0.68), (0.14, -0.46), (0.28, -0.05), (0.36, 0.42), (0.34, 0.72), (0.0, 0.78)]
    sh_loc = Vector((0.36, -0.46, 1.12))
    sh_rot = (0.06, 0.0, -0.36)
    parts.append(ml.make_extruded_poly("it_shield", sh_poly, thickness=0.065, plane="XZ", loc=sh_loc, rot=sh_rot, bevel=0.015, mat=dark))
    # Shield gold cruciform boss & iron rivets
    sh_m = Matrix.Translation(sh_loc) @ Euler(sh_rot, "XYZ").to_matrix().to_4x4()
    cv = ml.make_beveled_box("it_sh_cv", loc=(0, -0.042, 0.08), size=(0.085, 0.036, 1.15), bevel=0.01, mat=gold)
    ch = ml.make_beveled_box("it_sh_ch", loc=(0, -0.042, 0.28), size=(0.56, 0.036, 0.085), bevel=0.01, mat=gold)
    boss = ml.make_sphere_deformed("it_sh_boss", loc=(0, -0.055, 0.28), scale=(0.11, 0.065, 0.11), subdiv=2, mat=steel)
    for o in (cv, ch, boss):
        o.matrix_world = sh_m @ o.matrix_world
        parts.append(o)

    ml.finalize_and_export("ironclad_templar", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.2)


# ============================================================================
# 7. CRYPT GARGOYLE (Act I flyer_enemy — UNIQUE horned bat-wing gargoyle)
# ============================================================================
def build_crypt_gargoyle():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone_dark"]
    bone = M["bone_dark"]
    mem = M["membrane"]
    claw = M["dark_iron"]

    parts = []
    # Hunched muscular stone-and-flesh hovering torso
    body_pts = ml.catmull_rom([(0, 0.26, 0.85), (0, 0.08, 1.12), (0, -0.16, 1.32), (0, -0.34, 1.38)], 3)
    parts.append(ml.make_tube("cg_body", body_pts, [0.11, 0.17, 0.22, 0.12], segs=10, scale_xy=(0.95, 1.05), mat=stone))
    parts.extend(ml.make_ribcage("cg_ribs", center=(0, -0.06, 1.16), height=0.34, width=0.18, depth=0.14, pairs=4, hunch=0.10, mat=bone))

    # Horned bat-gargoyle skull head + sweeping curved devil horns + pointed ears!
    parts.extend(ml.make_skull("cg_head", loc=(0, -0.44, 1.38), rot=(0.28, 0, 0), scale=1.08, jaw_open=0.42,
                               mat=stone, void_mat=M["void"], eye_mat=M["eye_red"]))
    for s in (-1, 1):
        hpts = ml.catmull_rom([(s * 0.11, -0.40, 1.50), (s * 0.24, -0.22, 1.72), (s * 0.30, 0.04, 1.88), (s * 0.22, 0.24, 1.96)], 3)
        parts.append(ml.make_tube(f"cg_horn_{s}", hpts, [0.046, 0.032, 0.018, 0.004], segs=7, mat=bone))
        # Pointed bat ears
        parts.append(ml.make_spike(f"cg_ear_{s}", (s * 0.13, -0.38, 1.44), (s * 0.28, -0.30, 1.62), r_base=0.042, r_tip=0.006, segs=6, mat=stone))

    # Sweeping colossal scalloped bat wings angled higher for organic shoulder integration!
    for s in (-1, 1):
        parts.extend(ml.make_bat_wing(f"cg_wing_{s}", shoulder=(s * 0.13, -0.02, 1.30), side=s, span=1.38, height=1.08,
                                      bone_mat=stone, mem_mat=mem, claw_mat=claw))

    # Hanging crouched talon legs ready to swoop!
    for s in (-1, 1):
        lpts = ml.catmull_rom([(s * 0.14, 0.18, 0.88), (s * 0.20, -0.06, 0.62), (s * 0.18, 0.12, 0.34), (s * 0.18, -0.04, 0.16)], 3)
        parts.append(ml.make_tube(f"cg_leg_{s}", lpts, [0.075, 0.052, 0.036, 0.030], segs=8, mat=stone))
        for ti, tx in enumerate([-0.045, 0.0, 0.045]):
            bp = Vector((s * 0.18 + tx, -0.04, 0.16))
            parts.append(ml.make_spike(f"cg_tal_{s}_{ti}", bp, bp + Vector((tx * 0.6, -0.14, -0.11)), r_base=0.016, r_tip=0.003, segs=6, mat=claw))

    # Long barbed whip tail curling underneath
    tpts = ml.catmull_rom([(0, 0.28, 0.84), (0, 0.56, 0.66), (0.12, 0.72, 0.38), (0.28, 0.60, 0.14), (0.36, 0.36, 0.06)], 4)
    parts.append(ml.make_tube("cg_tail", tpts, [0.058, 0.040, 0.028, 0.018, 0.012], segs=7, mat=stone))
    parts.append(ml.make_extruded_poly("cg_barb", [(-0.07, 0), (0, -0.22), (0.07, 0), (0, 0.04)],
                                       thickness=0.018, plane="XY", loc=(0.36, 0.36, 0.06), rot=(0.2, 0, -0.5), bevel=0.004, mat=claw))

    ml.finalize_and_export("crypt_gargoyle", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.3)


# ============================================================================
# 8. PALE CAVERN SPIDER (Act II swamp_spider — UNIQUE skull-carapace horror!)
# ============================================================================
def build_pale_spider():
    ml.reset_scene()
    M = ml.material_palette()
    chitin = M["chitin"]
    bone = M["bone"]
    dark = M["dark_iron"]
    eye_g = M["eye_green"]
    void = M["void"]

    parts = []
    # Huge bulbous abdomen shaped like an eerie CRACKED HUMAN SKULL carapace!
    def abd_def(v):
        x, y, z = v.x, v.y, v.z
        sx = 0.46 * (1.0 - 0.18 * max(0.0, y))
        sy = 0.56
        sz = 0.44 * (0.85 + 0.25 * (1.0 - abs(y)))
        # Indent two chilling dorsal skull-eye depressions on the carapace!
        if z > 0.25 and abs(x) > 0.12 and abs(x) < 0.62 and y > -0.45 and y < 0.25:
            d = math.exp(-((abs(x) - 0.34) * 5.0) ** 2 - ((y + 0.10) * 4.5) ** 2)
            z -= 0.28 * d
        return (x * sx, y * sy, z * sz)

    parts.append(ml.make_sphere_deformed("sp_abd", loc=(0, 0.52, 0.64), rot=(0.22, 0, 0), subdiv=3, deform_fn=abd_def, mat=bone))
    # Dark skull-carapace hollows on back of abdomen + fungal spore nodules
    for s in (-1, 1):
        parts.append(ml.make_sphere_deformed(f"sp_beye_{s}", loc=(s * 0.15, 0.42, 0.96), scale=(0.085, 0.095, 0.032), subdiv=2, mat=void))
        parts.append(ml.make_sphere_deformed(f"sp_pust_{s}", loc=(s * 0.30, 0.72, 0.80), scale=(0.075, 0.075, 0.065), subdiv=2, mat=eye_g))
    parts.append(ml.make_spike("sp_bnose", (0, 0.58, 0.98), (0, 0.68, 0.94), r_base=0.042, r_tip=0.008, segs=5, mat=void, smooth=False))
    # Dorsal ridge spikes along abdomen edge
    for i in range(4):
        for s in (-1, 1):
            bp = (s * 0.34, 0.28 + i * 0.16, 0.74 - i * 0.05)
            parts.append(ml.make_spike(f"sp_asp_{i}_{s}", bp, (bp[0] + s * 0.12, bp[1] + 0.06, bp[2] + 0.14), r_base=0.025, r_tip=0.003, segs=6, mat=dark))

    # Angled chitin cephalothorax
    parts.append(ml.make_sphere_deformed("sp_ceph", loc=(0, -0.22, 0.52), scale=(0.30, 0.34, 0.24), subdiv=3, mat=chitin))
    # 6 glowing acid-green eyes clustered across brow!
    eye_layout = [(-0.07, -0.52, 0.59, 0.042), (0.07, -0.52, 0.59, 0.042),
                  (-0.15, -0.49, 0.57, 0.028), (0.15, -0.49, 0.57, 0.028),
                  (-0.10, -0.50, 0.65, 0.024), (0.10, -0.50, 0.65, 0.024)]
    for idx, (ex, ey, ez, er) in enumerate(eye_layout):
        parts.append(ml.make_sphere_deformed(f"sp_eye_{idx}", loc=(ex, ey, ez), scale=(er, er * 0.75, er), subdiv=1, mat=eye_g))
    # Curved venomous black fangs (chelicerae)
    for s in (-1, 1):
        parts.append(ml.make_spike(f"sp_fang_{s}", (s * 0.10, -0.48, 0.44), (s * 0.06, -0.68, 0.20),
                                   r_base=0.052, r_tip=0.005, segs=7, mid_offset=(s * 0.05, -0.06, 0.02), mat=dark))

    # 8 articulated arched predatory legs with leg spines!
    leg_angles = [-1.05, -0.48, 0.15, 0.78]
    for s in (-1, 1):
        for li, ang in enumerate(leg_angles):
            ca, sa = math.cos(ang), math.sin(ang)
            hip = Vector((s * 0.24, -0.22 + sa * 0.22, 0.52))
            knee = hip + Vector((s * (0.42 + 0.08 * (li in (1, 2))), sa * 0.36 - 0.08 * (li == 0), 0.56 - li * 0.05))
            mid = hip + Vector((s * (0.78 + 0.12 * (li in (1, 2))), sa * 0.68 - 0.18 * (li == 0), 0.26))
            tip = Vector((s * (0.94 + 0.14 * (li in (1, 2))), hip.y + sa * 0.88 - 0.32 * (li == 0), 0.0))
            pts = ml.catmull_rom([hip, knee, mid, tip], 3)
            rads = [0.048 * (1.0 - 0.78 * (i / len(pts))) + 0.008 for i in range(len(pts))]
            parts.append(ml.make_tube(f"sp_leg_{s}_{li}", pts, rads, segs=7, mat=chitin if li % 2 == 0 else dark))
            # Leg chitin spines
            parts.append(ml.make_spike(f"sp_lsp_{s}_{li}", knee, knee + Vector((s * 0.06, 0.0, 0.15)), r_base=0.018, r_tip=0.003, segs=5, mat=bone))

    ml.finalize_and_export("pale_spider", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.3)


# ============================================================================
# 9. MIRE GHOST (Act II swamp_ghost — UNIQUE shackled drowned specter)
# ============================================================================
def build_mire_ghost():
    ml.reset_scene()
    M = ml.material_palette()
    spec = M["spectral_cloth"]
    glow = M["spectral"]
    bone = M["bone"]
    dark = M["dark_iron"]
    cyan = M["eye_cyan"]

    parts = []
    # Swirling spiraled burial-shroud tail (tapered wisps, NO legs!)
    swirl_pts = ml.catmull_rom([(0, 0.18, 0.08), (0.14, 0.22, 0.36), (-0.08, 0.10, 0.68), (0.04, 0.02, 1.04), (0, -0.02, 1.38)], 4)
    swirl_rads = [0.02, 0.14, 0.24, 0.28, 0.22]
    parts.append(ml.make_tube("mg_core_tail", swirl_pts, swirl_rads, segs=12, mat=spec))

    # 6 spiraling tattered shroud ribbons swirling dramatically around the waist/tail
    for i in range(6):
        ang0 = (i / 6.0) * 2.0 * math.pi
        pts = []
        for k in range(8):
            t = k / 7.0
            a = ang0 + t * 2.2
            rad = (0.34 - t * 0.22) * (1.0 + 0.15 * math.sin(k * 1.4))
            pts.append((math.cos(a) * rad, math.sin(a) * rad + t * 0.14, 1.34 - t * 1.18))
        parts.append(ml.make_tube(f"mg_rib_{i}", pts, [0.055 * (1.0 - t * 0.72) for t in [k / 7.0 for k in range(8)]],
                                  segs=6, scale_xy=(0.35, 1.4), mat=spec))

    # Glowing cyan spectral ribcage core glowing inside chest shroud!
    parts.extend(ml.make_ribcage("mg_ribs", center=(0, -0.04, 1.42), height=0.38, width=0.20, depth=0.14, pairs=4, hunch=0.10, mat=bone, inner_mat=glow))

    # Tragic bowed shrouded hood + weeping porcelain-skull face
    parts.extend(ml.make_skull("mg_head", loc=(0, -0.14, 1.78), rot=(0.32, 0, 0), scale=1.0, jaw_open=0.28,
                               mat=bone, void_mat=M["void"], eye_mat=cyan))
    # Tear wisps glowing cyan beneath eyes
    for s in (-1, 1):
        parts.append(ml.make_tube(f"mg_tear_{s}", [(s * 0.06, -0.29, 1.77), (s * 0.09, -0.32, 1.62), (s * 0.12, -0.26, 1.48)],
                                  [0.012, 0.008, 0.002], segs=5, mat=cyan))
    # Sharp pointed gothic mourning hood sweeping gracefully back (no round helmet look!)
    hood_pts = ml.catmull_rom([(0, -0.10, 1.66), (0, -0.04, 1.94), (0, 0.14, 2.18), (0.04, 0.38, 2.24), (0.08, 0.68, 1.92), (0.10, 0.92, 1.56)], 4)
    parts.append(ml.make_tube("mg_hood", hood_pts, [0.22, 0.21, 0.15, 0.09, 0.045, 0.012], segs=12, scale_xy=(0.88, 1.18), mat=spec))

    # Reaching bony drowned arms + HEAVY RUSTY DROWNING SHACKLES & TRAILING CHAINS!
    for s, fy in [(-1, -0.58), (1, -0.46)]:
        sh = (s * 0.26, -0.02, 1.56)
        el = (s * 0.38, -0.26, 1.38)
        wr = (s * 0.28, fy, 1.44 + (0.06 if s == 1 else -0.04))
        parts.append(ml.make_tube(f"mg_arm_{s}", ml.catmull_rom([sh, el, wr], 3), [0.044, 0.030, 0.024], segs=7, mat=bone))
        # Flowing sleeve shroud hanging from arms
        parts.append(ml.make_cloth_panel(f"mg_sl_{s}", [sh, el, wr], length=0.46, drop_vec=(0, 0.16, -1), flare=0.06, tatter=0.42, seed=60 + s, mat=spec))
        parts.extend(ml.make_hand_clawed(f"mg_hnd_{s}", wr, forward=(0, -1, 0), down=(0, -0.9, -0.3), scale=0.88, claw_len=0.14, mat=bone, claw_mat=cyan))
        # Iron drowning cuff + dangling chain links
        parts.append(ml.make_tube(f"mg_cuff_{s}", [(wr[0] - 0.035, wr[1] + 0.04, wr[2]), (wr[0] + 0.035, wr[1] + 0.04, wr[2])], 0.042, segs=10, mat=dark))
        parts.append(ml.make_chain(f"mg_ch_{s}", (wr[0], wr[1] + 0.04, wr[2] - 0.04), (wr[0] + s * 0.08, wr[1] + 0.16, 0.62), link_len=0.08, wire_r=0.013, sag=0.02, mat=dark))

    ml.finalize_and_export("mire_ghost", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.2)


# ============================================================================
# 10. BURNING GHOUL (Act III burning_ghoul — UNIQUE iron-caged tallow martyr)
# ============================================================================
def build_burning_ghoul():
    ml.reset_scene()
    M = ml.material_palette()
    char = M["charred"]
    dark = M["dark_iron"]
    bone = M["bone_dark"]
    wax = M["wax"]
    fl_o = M["flame_outer"]
    fl_c = M["flame_core"]

    parts = []
    # Desperate wide forward lunging stance (solid charred limbs, planted feet)
    for s, fy, fz in [(-1, -0.26, 0.44), (1, 0.26, 0.48)]:
        lpts = ml.catmull_rom([(s * 0.17, 0.02, 0.90), (s * 0.21, fy * 0.52 - 0.10, fz), (s * 0.19, fy, 0.06)], 3)
        parts.append(ml.make_tube(f"bg_leg_{s}", lpts, [0.105, 0.078, 0.056], segs=8, mat=char))
        parts.append(ml.make_tube(f"bg_foot_{s}", [(s * 0.19, fy + 0.06, 0.06), (s * 0.20, fy - 0.16, 0.04)], [0.062, 0.042], segs=7, scale_xy=(1.1, 0.65), mat=char))

    # Hunched charred torso ripped open with glowing deep-ember core recessed behind ribs!
    parts.append(ml.make_tube("bg_pelv", [(0, 0.08, 0.88), (0, -0.02, 1.08)], [0.18, 0.15], segs=10, mat=char))
    parts.extend(ml.make_ribcage("bg_ribs", center=(0, -0.08, 1.28), height=0.44, width=0.25, depth=0.18, pairs=5, hunch=0.18, mat=char, inner_mat=M["ember"]))

    # ICONIC MARTYRDOM IRON BRAZIER-CAGE bolted directly around shoulders & spine!
    ring_b = [(math.cos(a) * 0.34, 0.02 + math.sin(a) * 0.28, 1.48) for a in [i / 12.0 * 2.0 * math.pi for i in range(13)]]
    ring_t = [(math.cos(a) * 0.42, 0.08 + math.sin(a) * 0.34, 1.88) for a in [i / 12.0 * 2.0 * math.pi for i in range(13)]]
    parts.append(ml.make_tube("bg_cage_b", ring_b, 0.022, segs=7, mat=dark, close_loop=True))
    parts.append(ml.make_tube("bg_cage_t", ring_t, 0.024, segs=7, mat=dark, close_loop=True))
    for i in range(0, 12, 2):
        parts.append(ml.make_tube(f"bg_cbar_{i}", [ring_b[i], ring_t[i]], 0.018, segs=6, mat=dark))
        parts.append(ml.make_spike(f"bg_cspk_{i}", ring_t[i], (ring_t[i][0] * 1.15, ring_t[i][1] * 1.1, ring_t[i][2] + 0.14), r_base=0.022, r_tip=0.003, segs=6, mat=dark))

    # Dripping melted covenant tallow wax candles fused across the cage rim!
    for i in [1, 5, 7, 11]:
        p = Vector(ring_t[i])
        parts.append(ml.make_tube(f"bg_wax_{i}", [p, p + Vector((0, 0, -0.22))], [0.028, 0.008], segs=6, mat=wax))
        parts.append(ml.make_tube(f"bg_cnd_{i}", [p, p + Vector((0, 0, 0.14))], [0.024, 0.022], segs=7, mat=wax))

    # Screaming charred skull tilted back in agony + blazing crown of fire!
    parts.extend(ml.make_skull("bg_head", loc=(0, -0.26, 1.62), rot=(0.38, 0, 0), scale=1.08, jaw_open=0.52,
                               mat=char, void_mat=M["void"], eye_mat=fl_c))

    # Roaring multi-plume Covenant flames erupting from shoulders, cage, chest, and crown!
    parts.extend(ml.make_flame_cluster("bg_fl_top", base=(0, 0.04, 1.82), height=0.72, radius=0.22, count=9, seed=31, mat_outer=fl_o, mat_core=fl_c))
    parts.extend(ml.make_flame_cluster("bg_fl_L", base=(0.30, 0.02, 1.56), height=0.45, radius=0.12, count=5, seed=32, mat_outer=fl_o, mat_core=fl_c))
    parts.extend(ml.make_flame_cluster("bg_fl_R", base=(-0.30, 0.02, 1.56), height=0.42, radius=0.12, count=5, seed=33, mat_outer=fl_o, mat_core=fl_c))

    # Clawing outstretched charred arms reaching forward!
    for s, offz in [(-1, 0.08), (1, -0.06)]:
        sh = (s * 0.25, -0.04, 1.44)
        el = (s * 0.36, -0.34, 1.32 + offz)
        wr = (s * 0.28, -0.68, 1.36 + offz)
        parts.append(ml.make_tube(f"bg_arm_{s}", ml.catmull_rom([sh, el, wr], 3), [0.068, 0.046, 0.036], segs=7, mat=char))
        parts.extend(ml.make_hand_clawed(f"bg_hnd_{s}", wr, forward=(0, -1, 0), down=(0, -0.9, -0.4), scale=0.95, claw_len=0.15, mat=bone, claw_mat=dark))

    # Smoldering bandage rags fluttering behind
    parts.append(ml.make_cloth_panel("bg_rag", [(-0.18, 0.16, 1.02), (0, 0.18, 1.02), (0.18, 0.16, 1.02)],
                                     length=0.58, drop_vec=(0, 0.55, -0.82), flare=0.12, tatter=0.40, seed=55, mat=M["ash_cloth"]))

    ml.finalize_and_export("burning_ghoul", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.35)


# ============================================================================
# 11. FALLEN ANGEL (Act III fallen_angel — UNIQUE weeping broken-halo seraph)
# ============================================================================
def build_fallen_angel():
    ml.reset_scene()
    M = ml.material_palette()
    ivory = M["ivory_cloth"]
    gold = M["gold"]
    dark = M["dark_iron"]
    bone = M["bone_mask"]
    blood = M["blood"]
    f_iv = M["feather_ivory"]
    f_ch = M["feather_char"]

    parts = []
    # Suspended draped priestly robes tapering downward in mid-air hover!
    robe_prof = [(0.06, 0.12), (0.20, 0.42), (0.34, 0.78), (0.24, 1.12), (0.20, 1.38), (0.24, 1.62), (0.14, 1.72)]
    parts.append(ml.make_lathe("fa_robe", robe_prof, loc=(0, 0.04, 0.0), segs=18, flute_amp=0.030, flute_count=8, mat=ivory))
    # Torn trailing ribbon streamers underneath
    for i in range(4):
        a = (i / 4.0) * 2.0 * math.pi + 0.4
        px, py = math.cos(a) * 0.24, math.sin(a) * 0.20 + 0.04
        parts.append(ml.make_cloth_panel(f"fa_strm_{i}", [(px - 0.05, py, 0.62), (px, py, 0.62), (px + 0.05, py, 0.62)],
                                         length=0.58, drop_vec=(math.cos(a) * 0.25, 0.22, -1), flare=0.04, tatter=0.28, seed=70 + i, mat=ivory))
    # Crimson liturgical chest band with iron stitching
    parts.append(ml.make_cloth_panel("fa_stole", [(-0.075, -0.22, 1.66), (0, -0.24, 1.66), (0.075, -0.22, 1.66)],
                                     length=1.12, drop_vec=(0, -0.05, -1), flare=0.03, tatter=0.24, seed=77, mat=M["crimson_cloth"]))

    # Sculpted weeping porcelain-masked head tilted slightly skyward + crimson blindfold!
    parts.append(ml.make_sphere_deformed("fa_head", loc=(0, -0.04, 1.92), rot=(-0.18, 0, 0), scale=(0.155, 0.175, 0.215), subdiv=3, mat=bone))
    parts.append(ml.make_tube("fa_blind", [(-0.16, -0.06, 1.95), (-0.12, -0.19, 1.96), (0, -0.225, 1.965), (0.12, -0.19, 1.96), (0.16, -0.06, 1.95), (0, 0.14, 1.93), (-0.16, -0.06, 1.95)],
                              0.036, segs=8, mat=M["crimson_cloth"]))
    # Blood tears beneath blindfold
    for s in (-1, 1):
        parts.append(ml.make_tube(f"fa_tear_{s}", [(s * 0.058, -0.205, 1.92), (s * 0.068, -0.208, 1.82), (s * 0.062, -0.19, 1.73)],
                                  [0.010, 0.007, 0.002], segs=5, mat=blood))

    # SHATTERED TILTED THORNY GOLD-AND-IRON HALO glowing warmly behind skull!
    halo_c = Vector((0.04, 0.16, 2.08))
    halo_m = Matrix.Translation(halo_c) @ Euler((0.20, -0.24, 0.0), "XYZ").to_matrix().to_4x4()
    hpts = [(math.cos(a) * 0.44, 0.0, math.sin(a) * 0.44) for a in [(-0.18 + i / 18.0 * 1.72) * math.pi for i in range(19)]]
    halo = ml.make_tube("fa_halo", hpts, 0.022, segs=8, mat=gold)
    halo.matrix_world = halo_m @ halo.matrix_world
    parts.append(halo)
    # Glowing inner halo ring arcs
    ih = ml.make_tube("fa_ihalo", [(p[0] * 0.84, 0, p[2] * 0.84) for p in hpts], 0.010, segs=6, mat=M["eclipse_rim"])
    ih.matrix_world = halo_m @ ih.matrix_world
    parts.append(ih)
    # Radiating iron thorns on halo
    for i in range(0, 19, 2):
        p = Vector(hpts[i])
        out = p.normalized()
        spk = ml.make_spike(f"fa_hspk_{i}", halo_m @ (p * 0.98), halo_m @ (p + out * (0.24 if i % 4 == 0 else 0.14)),
                            r_base=0.018, r_tip=0.003, segs=5, mat=gold if i % 4 == 0 else dark)
        parts.append(spk)

    # COLOSSAL MULTI-LAYERED FEATHERED SERAPH WINGS (asymmetrical singed/broken tips!)
    for s in (-1, 1):
        parts.extend(ml.make_feather_wing(f"fa_wing_{s}", shoulder=(s * 0.16, 0.16, 1.62), side=s,
                                          span=1.62, height=1.18, bone_mat=gold, feather_mat=f_iv, tip_mat=f_ch, seed=80 + s))

    # Graceful arms holding a gilded barbed reliquary spear diagonally across chest
    parts.append(ml.make_tube("fa_aL", [(0.24, 0.0, 1.56), (0.34, -0.18, 1.32), (0.14, -0.34, 1.24)], [0.055, 0.042, 0.032], segs=8, mat=ivory))
    parts.append(ml.make_tube("fa_aR", [(-0.24, 0.0, 1.56), (-0.36, -0.16, 1.36), (-0.18, -0.32, 1.50)], [0.055, 0.042, 0.032], segs=8, mat=ivory))
    # Reliquary Spear held angled to the side so weeping blindfolded face stays completely unobstructed!
    sp0 = Vector((0.40, -0.28, 0.54))
    sp1 = Vector((0.30, -0.34, 2.10))
    parts.append(ml.make_tube("fa_spear", [sp0, sp1], [0.020, 0.022], segs=8, mat=gold))
    sdir = (sp1 - sp0).normalized()
    parts.append(ml.make_spike("fa_sp_tip", sp1 - sdir * 0.04, sp1 + sdir * 0.42, r_base=0.055, r_tip=0.004, segs=6, mat=M["blade_steel"]))
    # Sunburst crossguard ring at spearhead base
    parts.append(ml.make_sphere_deformed("fa_sp_orb", loc=sp1 - sdir * 0.06, scale=(0.065, 0.065, 0.065), subdiv=2, mat=M["eclipse_rim"]))

    ml.finalize_and_export("fallen_angel", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.25)


def build_all():
    builders = [
        ("iron_executioner", lambda: build_iron_executioner(enraged=False)),
        ("iron_executioner_enraged", lambda: build_iron_executioner(enraged=True)),
        ("hollow_footman", build_hollow_footman),
        ("penitent_zealot", build_penitent_zealot),
        ("marsh_stalker", build_marsh_stalker),
        ("ironclad_templar", build_ironclad_templar),
        ("crypt_gargoyle", build_crypt_gargoyle),
        ("pale_spider", build_pale_spider),
        ("mire_ghost", build_mire_ghost),
        ("burning_ghoul", build_burning_ghoul),
        ("fallen_angel", build_fallen_angel),
    ]
    only = os.environ.get("BUILD_ONLY", "").strip()
    filter_set = set(only.split(",")) if only else None
    for bname, fn in builders:
        if filter_set and bname not in filter_set:
            continue
        print(f"=== Building {bname} ===")
        fn()
    print("ALL CREEPS DONE")


if __name__ == "__main__":
    build_all()
