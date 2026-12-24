"""Build 19 bespoke dark-gothic prop, weapon, hazard, architecture, NPC & pickup 3D models.

Models exported to assets/models/:
  Upgraded existing props & weapons:
    1. blood_altar.glb       - Gothic sacrificial ossuary altar w/ claw chalice & candles
    2. tombstone.glb         - Weathered carved trefoil cross headstone w/ root & skull
    3. chapel_pillar.glb     - Fluted clustered gothic column w/ chains & hanging banner
    4. pendulum_blade.glb    - Crescent executioner scythe-pendulum w/ bolted truss arm
    5. torch.glb             - Forged wrought-iron caged wall brazier w/ coals & flames
    6. flintlock.glb         - Ornate dark walnut & brass flintlock pistol
    7. cleaver.glb           - Wide notched gothic butcher cleaver greatsword
  Brand-new entities & world props:
    8. checkpoint_shrine.glb - Wayside gothic gallows-lantern sanctuary shrine
    9. loot_crate.glb        - Iron-bound arched ossuary reliquary chest
   10. iron_spikes.glb       - Twisted cemetery spear-palisade spike trap
   11. iron_gate.glb         - Gothic pointed-arch spiked portcullis gate
   12. lever_switch.glb      - Rusted floor cogwheel iron lever mechanism
   13. bell_ringer_npc.glb   - Brother Toma: shrouded pilgrim w/ cracked hand-bell & staff
   14. torch_oil.glb         - Wire-caged amber tallow oil flask
   15. ammo_pouch.glb        - Leather flintlock powder horn & silvered shot pouch
   16. heart_relic.glb       - Thorny gold-caged crimson heart reliquary
   17. eclipse_coin.glb      - Embossed Pale Conjunction gold eclipse medallion
   18. eclipse_portal.glb    - Abyssal Chapel archway portal w/ ajar doors & eclipse sigil
   19. spring_pad.glb        - Helical iron-coil cursed launch plate
"""

import math
import os
import random
import sys
import bpy
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import model_lib as ml
from build_creeps import _build_cleaver_geometry


def _melted_candle(name, base, height=0.22, r=0.028, M=None, lit=True):
    b = Vector(base)
    parts = [ml.make_tube(f"{name}_body", [b, b + Vector((0, 0, height))], [r * 1.08, r * 0.92], segs=8, mat=M["wax"])]
    # Wax drips along sides
    for i, a in enumerate([0.4, 2.2, 4.1]):
        dx, dy = math.cos(a) * r, math.sin(a) * r
        dl = height * (0.45 + 0.16 * i)
        parts.append(ml.make_tube(f"{name}_dr_{i}", [b + Vector((dx, dy, height * 0.92)), b + Vector((dx * 1.12, dy * 1.12, height - dl))],
                                  [r * 0.28, r * 0.12], segs=5, mat=M["wax"]))
    if lit:
        parts.append(ml.make_tube(f"{name}_wick", [b + Vector((0, 0, height)), b + Vector((0, 0, height + 0.03))], 0.004, segs=4, mat=M["void"]))
        parts.extend(ml.make_flame_cluster(f"{name}_fl", base=b + Vector((0, 0, height + 0.025)), height=0.11, radius=0.026, count=3,
                                           seed=int(abs(b.x * 100 + b.y * 50)) + 1, mat_outer=M["flame_outer"], mat_core=M["flame_core"]))
    return parts


# ============================================================================
# 1. BLOOD ALTAR (upgraded)
# ============================================================================
def build_blood_altar():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone"]
    dark_s = M["stone_dark"]
    iron = M["dark_iron"]
    blood = M["blood"]
    crimson = M["crimson_cloth"]
    gold = M["gold"]
    bone = M["bone"]

    parts = []
    # Stepped carved gothic stone plinth
    parts.append(ml.make_beveled_box("ba_step1", loc=(0, 0, 0.10), size=(1.88, 1.12, 0.20), bevel=0.035, mat=dark_s))
    parts.append(ml.make_beveled_box("ba_step2", loc=(0, 0, 0.30), size=(1.56, 0.88, 0.20), bevel=0.03, mat=stone))
    parts.append(ml.make_beveled_box("ba_body", loc=(0, 0, 0.68), size=(1.32, 0.72, 0.56), bevel=0.025, mat=stone))
    parts.append(ml.make_beveled_box("ba_slab", loc=(0, 0, 1.02), size=(1.54, 0.90, 0.14), bevel=0.03, mat=dark_s))

    # Flanking carved relief arches & corner skulls on altar facade
    for s in (-1, 1):
        parts.append(ml.make_beveled_box(f"ba_pil_{s}", loc=(s * 0.58, -0.36, 0.68), size=(0.14, 0.10, 0.56), bevel=0.015, mat=dark_s))
        parts.extend(ml.make_skull(f"ba_sk_{s}", loc=(s * 0.58, -0.38, 1.16), rot=(0, 0, s * -0.2), scale=0.68, mat=bone, void_mat=M["void"]))

    # Draped tattered crimson altar cloth with tarnished gold hem border
    parts.append(ml.make_cloth_panel("ba_cloth_f", [(-0.34, -0.46, 1.10), (-0.17, -0.47, 1.10), (0, -0.47, 1.10), (0.17, -0.47, 1.10), (0.34, -0.46, 1.10)],
                                     length=0.72, drop_vec=(0, -0.02, -1), flare=0.02, tatter=0.22, wave_amp=0.02, seed=9, mat=crimson))
    parts.append(ml.make_beveled_box("ba_cloth_top", loc=(0, 0, 1.10), size=(0.68, 0.92, 0.03), bevel=0.008, mat=crimson))
    parts.append(ml.make_beveled_box("ba_gold_trim", loc=(0, -0.475, 1.08), size=(0.68, 0.025, 0.035), bevel=0.004, mat=gold))

    # Central iron claw-supported blood basin chalice overflowing with glowing crimson gore!
    bowl_prof = [(0.16, 0.0), (0.12, 0.08), (0.09, 0.16), (0.28, 0.28), (0.32, 0.36), (0.27, 0.37), (0.24, 0.29), (0.04, 0.26)]
    parts.append(ml.make_lathe("ba_bowl", bowl_prof, loc=(0, 0, 1.11), segs=18, mat=iron))
    # 4 curved claw struts supporting basin
    for i in range(4):
        a = (i / 4.0) * 2.0 * math.pi + math.pi * 0.25
        pts = [(math.cos(a) * 0.22, math.sin(a) * 0.22, 1.10),
               (math.cos(a) * 0.34, math.sin(a) * 0.34, 1.24),
               (math.cos(a) * 0.30, math.sin(a) * 0.30, 1.45)]
        parts.append(ml.make_tube(f"ba_claw_{i}", ml.catmull_rom(pts, 3), [0.032, 0.026, 0.014], segs=6, mat=gold))
    # Crimson liquid pool + dripping blood rivers down front!
    parts.append(ml.make_sphere_deformed("ba_pool", loc=(0, 0, 1.43), scale=(0.25, 0.25, 0.035), subdiv=2, mat=blood))
    parts.extend(ml.make_flame_cluster("ba_fl", base=(0, 0, 1.45), height=0.38, radius=0.14, count=6, seed=18,
                                       mat_outer=M["eye_red"], mat_core=M["flame_core"]))
    parts.append(ml.make_tube("ba_drip", [(0, -0.30, 1.43), (0.02, -0.45, 1.10), (0.02, -0.47, 0.62)], [0.024, 0.018, 0.008], segs=6, mat=blood))

    # Flanking tallow candles
    parts.extend(_melted_candle("ba_c1", (-0.42, 0.24, 1.09), 0.28, 0.032, M))
    parts.extend(_melted_candle("ba_c2", (-0.54, 0.14, 1.09), 0.18, 0.026, M))
    parts.extend(_melted_candle("ba_c3", (0.44, 0.22, 1.09), 0.26, 0.030, M))
    parts.extend(_melted_candle("ba_c4", (0.56, 0.06, 1.09), 0.16, 0.024, M))

    # Iron chain loops draping from corners
    parts.append(ml.make_chain("ba_chL", (-0.70, -0.36, 0.96), (-0.28, -0.40, 0.56), link_len=0.075, wire_r=0.012, sag=0.12, mat=iron))
    parts.append(ml.make_chain("ba_chR", (0.70, -0.36, 0.96), (0.28, -0.40, 0.56), link_len=0.075, wire_r=0.012, sag=0.12, mat=iron))

    ml.finalize_and_export("blood_altar", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.15)


# ============================================================================
# 2. TOMBSTONE (upgraded weathered gothic trefoil cross)
# ============================================================================
def build_tombstone():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone"]
    dark_s = M["stone_dark"]
    bone = M["bone"]

    parts = []
    # Cracked earth & base plinth
    parts.append(ml.make_sphere_deformed("tb_mound", loc=(0, 0, 0.06), scale=(0.68, 0.44, 0.16), subdiv=2, mat=dark_s))
    parts.append(ml.make_beveled_box("tb_base", loc=(0, 0, 0.16), size=(0.94, 0.36, 0.20), bevel=0.03, mat=stone))
    # Tilted carved Gothic pointed-arch slab with chipped shoulder
    slab_poly = [(-0.36, 0.0), (-0.38, 0.72), (-0.30, 0.96), (-0.18, 1.06), (-0.14, 1.18),
                 (0.0, 1.38), (0.14, 1.18), (0.18, 1.06), (0.28, 0.94), (0.34, 0.80), (0.36, 0.0)]
    parts.append(ml.make_extruded_poly("tb_slab", slab_poly, thickness=0.17, plane="XZ", loc=(0, 0, 0.24), rot=(0.04, 0.07, 0.0), bevel=0.02, mat=stone))
    # Recessed gothic cross relief
    cr_m = Matrix.Translation((0, -0.095, 0.84)) @ Euler((0.04, 0.07, 0), "XYZ").to_matrix().to_4x4()
    cv = ml.make_beveled_box("tb_cv", loc=(0, 0, 0.04), size=(0.08, 0.045, 0.76), bevel=0.01, mat=M["dark_iron"])
    ch = ml.make_beveled_box("tb_ch", loc=(0, 0, 0.20), size=(0.40, 0.045, 0.08), bevel=0.01, mat=M["dark_iron"])
    for o in (cv, ch):
        o.matrix_world = cr_m @ o.matrix_world
        parts.append(o)
    # Gothic cross crown finial
    parts.append(ml.make_beveled_box("tb_top_v", loc=(0.09, -0.02, 1.68), rot=(0.04, 0.07, 0), size=(0.08, 0.08, 0.28), bevel=0.012, mat=dark_s))
    parts.append(ml.make_beveled_box("tb_top_h", loc=(0.09, -0.02, 1.72), rot=(0.04, 0.07, 0), size=(0.24, 0.08, 0.08), bevel=0.012, mat=dark_s))
    # Gnarled creeping dead root hugging the corner
    rpts = ml.catmull_rom([(-0.48, -0.18, 0.05), (-0.36, -0.12, 0.26), (-0.34, -0.10, 0.56), (-0.18, -0.11, 0.76)], 3)
    parts.append(ml.make_tube("tb_root", rpts, [0.048, 0.036, 0.024, 0.008], segs=7, mat=M["wood"]))
    # Resting graveyard skull & stub candle
    parts.extend(ml.make_skull("tb_sk", loc=(0.30, -0.22, 0.22), rot=(0.18, -0.25, 0.55), scale=0.66, mat=bone, void_mat=M["void"]))
    parts.extend(_melted_candle("tb_cnd", (-0.28, -0.20, 0.22), 0.14, 0.026, M, lit=True))

    ml.finalize_and_export("tombstone", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.2)


# ============================================================================
# 3. CHAPEL PILLAR (upgraded clustered fluted gothic column)
# ============================================================================
def build_chapel_pillar():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone"]
    dark_s = M["stone_dark"]
    iron = M["dark_iron"]
    crimson = M["crimson_cloth"]

    parts = []
    # Stepped octagonal plinth base
    parts.append(ml.make_lathe("cp_b1", [(0.58, 0.0), (0.58, 0.18), (0.50, 0.26), (0.48, 0.38), (0.40, 0.48)], segs=8, mat=dark_s, smooth=False))
    parts.append(ml.make_lathe("cp_ring0", [(0.38, 0.48), (0.42, 0.54), (0.36, 0.60)], segs=16, mat=stone))
    # Main fluted gothic core shaft + 4 engaged colonnette shafts!
    parts.append(ml.make_lathe("cp_core", [(0.30, 0.58), (0.29, 1.85), (0.28, 3.10)], segs=20, flute_amp=0.022, flute_count=10, mat=stone))
    for i in range(4):
        a = (i / 4.0) * 2.0 * math.pi
        cx, cy = math.cos(a) * 0.27, math.sin(a) * 0.27
        parts.append(ml.make_tube(f"cp_col_{i}", [(cx, cy, 0.50), (cx, cy, 3.10)], [0.088, 0.082], segs=10, mat=dark_s))
    # Mid-shaft iron reinforcement band & hanging shackles
    parts.append(ml.make_lathe("cp_band", [(0.36, 1.72), (0.38, 1.78), (0.38, 1.90), (0.36, 1.96)], segs=16, mat=iron))
    parts.append(ml.make_chain("cp_ch1", (-0.36, -0.10, 1.82), (-0.42, -0.18, 1.08), link_len=0.08, wire_r=0.013, sag=0.02, mat=iron))
    parts.append(ml.make_chain("cp_ch2", (0.36, -0.10, 1.82), (0.42, -0.18, 1.24), link_len=0.08, wire_r=0.013, sag=0.02, mat=iron))
    # Carved stepped corbel capital
    parts.append(ml.make_lathe("cp_cap", [(0.34, 3.06), (0.42, 3.20), (0.54, 3.38), (0.56, 3.52), (0.56, 3.66)], segs=8, mat=dark_s, smooth=False))
    # Tattered crimson sanctuary banner hanging from iron crossbar
    parts.append(ml.make_tube("cp_bbar", [(-0.42, -0.40, 2.94), (0.42, -0.40, 2.94)], 0.024, segs=8, mat=iron))
    parts.append(ml.make_cloth_panel("cp_ban", [(-0.28, -0.40, 2.94), (-0.14, -0.40, 2.94), (0, -0.40, 2.94), (0.14, -0.40, 2.94), (0.28, -0.40, 2.94)],
                                     length=1.42, drop_vec=(0, -0.02, -1), flare=0.04, tatter=0.38, wave_amp=0.03, seed=66, mat=crimson))

    ml.finalize_and_export("chapel_pillar", ml.flatten_parts(parts), ground_z=0.0, uv_scale=0.95)


# ============================================================================
# 4. PENDULUM BLADE (upgraded crescent executioner scythe-pendulum)
# ============================================================================
def build_pendulum_blade():
    ml.reset_scene()
    M = ml.material_palette()
    dark = M["dark_iron"]
    iron = M["rusted_iron"]
    steel = M["blade_steel"]

    parts = []
    # Top riveted pivot mount & cog wheel
    parts.append(ml.make_beveled_box("pb_bracket", loc=(0, 0, 2.75), size=(0.46, 0.36, 0.24), bevel=0.03, mat=dark))
    parts.append(ml.make_lathe("pb_wheel", [(0.24, -0.10), (0.26, -0.06), (0.26, 0.06), (0.24, 0.10)], loc=(0, 0, 2.66), rot=(math.pi * 0.5, 0, 0), segs=16, flute_amp=0.028, flute_count=10, mat=iron))
    # Twin bolted truss rod arm
    for sx in (-0.065, 0.065):
        parts.append(ml.make_tube(f"pb_arm_{sx}", [(sx, 0, 2.66), (sx * 0.7, 0, 0.62)], [0.028, 0.032], segs=8, mat=dark))
    for i in range(6):
        z = 0.85 + i * 0.30
        parts.append(ml.make_beveled_box(f"pb_br_{i}", loc=(0, 0, z), size=(0.18, 0.08, 0.05), bevel=0.008, mat=iron))
    # Central iron collar + counter-spike
    parts.append(ml.make_sphere_deformed("pb_hub", loc=(0, 0, 0.62), scale=(0.17, 0.14, 0.17), subdiv=2, mat=dark))
    parts.append(ml.make_spike("pb_bspk", (0, 0, 0.48), (0, 0, 0.10), r_base=0.06, r_tip=0.008, segs=6, mat=steel))

    # Sweeping double-edged crescent scythe blade!
    spine_pts, edge_pts = [], []
    n = 15
    for i in range(n):
        t = (i / float(n - 1)) * 2.0 - 1.0  # -1..1
        ang = t * 1.18
        sx = math.sin(ang) * 0.82
        sz = 0.82 - math.cos(ang) * 0.34
        ex = math.sin(ang) * 1.14
        ez = 0.82 - math.cos(ang) * 0.78
        spine_pts.append((sx, 0, sz))
        edge_pts.append((ex, 0, ez))
    parts.append(ml.make_blade_mesh("pb_blade", spine_pts, edge_pts, thickness=0.065, mat=steel))
    parts.append(ml.make_tube("pb_spine_rim", spine_pts, 0.032, segs=7, mat=dark))
    # Flanking side-point spikes
    for s in (-1, 1):
        parts.append(ml.make_spike(f"pb_tip_{s}", (s * 0.76, 0, 0.68), (s * 1.16, 0, 0.78), r_base=0.04, r_tip=0.005, segs=6, mat=steel))

    ml.finalize_and_export("pendulum_blade", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.15)


# ============================================================================
# 5. TORCH / WALL BRAZIER (upgraded forged caged sconce)
# ============================================================================
def build_torch():
    ml.reset_scene()
    M = ml.material_palette()
    dark = M["dark_iron"]
    iron = M["rusted_iron"]
    wood = M["wood"]

    parts = []
    # Forged curved oak/iron handle tapering into iron collar
    parts.append(ml.make_tube("tr_handle", [(0, 0, 0.0), (0, 0, 0.72), (0, 0, 0.84)], [0.038, 0.056, 0.088], segs=10, mat=wood))
    parts.append(ml.make_sphere_deformed("tr_pom", loc=(0, 0, 0.02), scale=(0.062, 0.062, 0.062), subdiv=2, mat=dark))
    for z in (0.28, 0.56):
        parts.append(ml.make_lathe(f"tr_band_{z}", [(0.052, z - 0.02), (0.062, z), (0.052, z + 0.02)], segs=10, mat=iron))
    # Flared riveted wrought-iron caged basket bowl
    parts.append(ml.make_lathe("tr_cup", [(0.075, 0.80), (0.14, 0.86), (0.18, 0.94), (0.15, 0.96), (0.08, 0.86)], segs=12, mat=dark))
    ring_top = [(math.cos(a) * 0.24, math.sin(a) * 0.24, 1.18) for a in [i / 12.0 * 2.0 * math.pi for i in range(13)]]
    parts.append(ml.make_tube("tr_ring", ring_top, 0.018, segs=6, mat=iron, close_loop=True))
    for i in range(6):
        a = (i / 6.0) * 2.0 * math.pi
        p0 = (math.cos(a) * 0.14, math.sin(a) * 0.14, 0.88)
        p1 = (math.cos(a) * 0.25, math.sin(a) * 0.25, 1.04)
        p2 = (math.cos(a) * 0.24, math.sin(a) * 0.24, 1.18)
        parts.append(ml.make_tube(f"tr_rib_{i}", [p0, p1, p2], 0.016, segs=6, mat=dark))
        parts.append(ml.make_spike(f"tr_spk_{i}", p2, (math.cos(a) * 0.29, math.sin(a) * 0.29, 1.29), r_base=0.018, r_tip=0.003, segs=5, mat=dark))
    # Pitch coal bed + multi-plume roaring flame
    parts.append(ml.make_sphere_deformed("tr_coals", loc=(0, 0, 1.02), scale=(0.17, 0.17, 0.10), subdiv=2, mat=M["ember"]))
    parts.extend(ml.make_flame_cluster("tr_fl", base=(0, 0, 1.06), height=0.58, radius=0.17, count=8, seed=12,
                                       mat_outer=M["flame_outer"], mat_core=M["flame_core"]))
    # Dripping pitch icicles beneath rim
    for a in (0.3, 2.0, 3.8, 5.1):
        p = Vector((math.cos(a) * 0.19, math.sin(a) * 0.19, 0.94))
        parts.append(ml.make_tube(f"tr_pitch_{a:.1f}", [p, p + Vector((0, 0, -0.18))], [0.018, 0.004], segs=5, mat=M["void"]))

    ml.finalize_and_export("torch", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.5)


# ============================================================================
# 6. FLINTLOCK (upgraded gothic walnut & brass pistol)
# ============================================================================
def build_flintlock():
    ml.reset_scene()
    M = ml.material_palette()
    wood = M["wood"]
    gold = M["gold"]
    steel = M["blade_steel"]
    dark = M["dark_iron"]

    parts = []
    # Graceful curved dark walnut stock & butt
    stock_pts = ml.catmull_rom([(-0.56, 0, 0.02), (-0.42, 0, 0.16), (-0.22, 0, 0.24), (0.08, 0, 0.25), (0.40, 0, 0.26)], 4)
    parts.append(ml.make_tube("fl_stock", stock_pts, [0.072, 0.062, 0.056, 0.052, 0.036], segs=10, scale_xy=(0.56, 1.15), mat=wood))
    # Ornate brass buttcap
    parts.append(ml.make_sphere_deformed("fl_butt", loc=(-0.58, 0, 0.0), scale=(0.058, 0.050, 0.078), subdiv=2, mat=gold))
    # Tapered octagonal-to-round iron barrel with flared muzzle & sight bead
    parts.append(ml.make_tube("fl_barrel", [(-0.08, 0, 0.305), (0.28, 0, 0.305), (0.64, 0, 0.305), (0.68, 0, 0.305)],
                              [0.044, 0.036, 0.032, 0.042], segs=8, mat=steel, smooth=False))
    # Brass barrel bands + under-barrel ramrod
    for x in (0.14, 0.42):
        parts.append(ml.make_lathe(f"fl_band_{x}", [(0.048, -0.02), (0.050, 0.02)], loc=(x, 0, 0.28), rot=(0, math.pi * 0.5, 0), segs=10, mat=gold))
    parts.append(ml.make_tube("fl_ram", [(0.04, 0, 0.228), (0.60, 0, 0.228)], 0.011, segs=6, mat=dark))
    # Flintlock mechanism plate, curved swan-neck hammer, flint shard, frizzen pan
    parts.append(ml.make_beveled_box("fl_plate", loc=(-0.02, -0.040, 0.275), size=(0.24, 0.022, 0.082), bevel=0.008, mat=gold))
    ham_pts = ml.catmull_rom([(-0.08, -0.058, 0.29), (-0.11, -0.062, 0.36), (-0.06, -0.062, 0.41), (-0.02, -0.062, 0.39)], 3)
    parts.append(ml.make_tube("fl_hammer", ham_pts, [0.015, 0.013, 0.016, 0.012], segs=6, mat=dark))
    parts.append(ml.make_beveled_box("fl_flint", loc=(-0.005, -0.062, 0.39), rot=(0, 0.4, 0), size=(0.036, 0.020, 0.022), bevel=0.004, mat=M["stone"]))
    parts.append(ml.make_beveled_box("fl_friz", loc=(0.05, -0.058, 0.33), rot=(0, -0.2, 0), size=(0.022, 0.028, 0.068), bevel=0.004, mat=steel))
    # Curved trigger guard & trigger
    tg_pts = ml.catmull_rom([(-0.24, 0, 0.19), (-0.20, 0, 0.11), (-0.08, 0, 0.11), (-0.02, 0, 0.20)], 3)
    parts.append(ml.make_tube("fl_tguard", tg_pts, 0.012, segs=6, mat=gold))
    parts.append(ml.make_tube("fl_trig", [(-0.14, 0, 0.21), (-0.16, 0, 0.14)], 0.009, segs=6, mat=dark))

    ml.finalize_and_export("flintlock", ml.flatten_parts(parts), ground_z=0.0, uv_scale=2.0, center_xy=True)


# ============================================================================
# 7. CLEAVER (standalone upgraded)
# ============================================================================
def build_cleaver():
    ml.reset_scene()
    M = ml.material_palette()
    parts = _build_cleaver_geometry(M, scale=1.0, prefix="cleaver")
    ml.finalize_and_export("cleaver", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.4, center_xy=True)


# ============================================================================
# 8. CHECKPOINT SHRINE (wayside gothic gallows-lantern sanctuary)
# ============================================================================
def build_checkpoint_shrine():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone"]
    dark_s = M["stone_dark"]
    iron = M["dark_iron"]
    gold = M["gold"]

    parts = []
    # Cracked stepped stone base + skull & candles
    parts.append(ml.make_lathe("ck_s1", [(0.62, 0.0), (0.60, 0.18), (0.48, 0.24), (0.44, 0.42), (0.34, 0.50)], segs=8, mat=dark_s, smooth=False))
    parts.extend(ml.make_skull("ck_sk", loc=(0.24, -0.32, 0.24), rot=(0.12, 0.0, -0.35), scale=0.62, mat=M["bone"], void_mat=M["void"]))
    parts.extend(_melted_candle("ck_c1", (-0.28, -0.28, 0.22), 0.18, 0.025, M))
    # Wrought-iron curved shepherd-hook gallows post
    post_pts = ml.catmull_rom([(0, 0, 0.48), (0, 0, 1.35), (0, -0.02, 2.05), (0, -0.18, 2.42), (0, -0.44, 2.46), (0, -0.58, 2.30)], 4)
    parts.append(ml.make_tube("ck_post", post_pts, [0.068, 0.052, 0.044, 0.038, 0.032, 0.022], segs=8, mat=iron))
    # Decorative scroll curl bracket
    sc_pts = ml.catmull_rom([(0, -0.02, 1.92), (0, -0.24, 2.08), (0, -0.36, 2.32), (0, -0.28, 2.40)], 3)
    parts.append(ml.make_tube("ck_scroll", sc_pts, 0.020, segs=6, mat=iron))
    # Hanging chain + hexagonal Gothic sanctuary lantern!
    parts.append(ml.make_chain("ck_chain", (0, -0.58, 2.30), (0, -0.58, 1.92), link_len=0.065, wire_r=0.011, sag=0.0, mat=iron))
    lc = Vector((0, -0.58, 1.66))
    parts.append(ml.make_lathe("ck_roof", [(0.02, 0.30), (0.14, 0.22), (0.24, 0.12), (0.18, 0.10)], loc=lc, segs=6, mat=iron, smooth=False))
    parts.append(ml.make_lathe("ck_base", [(0.16, -0.18), (0.19, -0.14), (0.12, -0.26), (0.02, -0.30)], loc=lc, segs=6, mat=iron, smooth=False))
    for i in range(6):
        a = (i / 6.0) * 2.0 * math.pi
        parts.append(ml.make_tube(f"ck_bar_{i}", [lc + Vector((math.cos(a) * 0.16, math.sin(a) * 0.16, -0.14)),
                                                  lc + Vector((math.cos(a) * 0.19, math.sin(a) * 0.19, 0.11))], 0.014, segs=5, mat=gold))
    # Glowing amber sanctuary flame core inside lantern!
    parts.append(ml.make_sphere_deformed("ck_glow", loc=lc + Vector((0, 0, -0.02)), scale=(0.095, 0.095, 0.115), subdiv=2, mat=M["oil_amber"]))
    parts.extend(ml.make_flame_cluster("ck_fl", base=lc + Vector((0, 0, -0.04)), height=0.18, radius=0.05, count=4, seed=44,
                                       mat_outer=M["flame_outer"], mat_core=M["flame_core"]))

    ml.finalize_and_export("checkpoint_shrine", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.15)


# ============================================================================
# 9. LOOT CRATE (iron-bound arched ossuary reliquary chest)
# ============================================================================
def build_loot_crate():
    ml.reset_scene()
    M = ml.material_palette()
    wood = M["wood"]
    iron = M["rusted_iron"]
    dark = M["dark_iron"]
    gold = M["gold"]

    parts = []
    # Main beveled dark-oak chest body
    parts.append(ml.make_beveled_box("lc_body", loc=(0, 0, 0.30), size=(1.04, 0.64, 0.54), bevel=0.025, mat=wood))
    # Arched barrel lid
    lid_prof = [(-0.34, 0.0), (-0.34, 0.12), (-0.24, 0.24), (0.0, 0.30), (0.24, 0.24), (0.34, 0.12), (0.34, 0.0)]
    parts.append(ml.make_extruded_poly("lc_lid", lid_prof, thickness=1.08, plane="YZ", loc=(0, 0, 0.57), bevel=0.015, mat=wood))
    # Forged iron corner & center straps + domed rivets
    for x in (-0.49, 0.0, 0.49):
        parts.append(ml.make_beveled_box(f"lc_str_{x}", loc=(x, 0, 0.30), size=(0.075, 0.69, 0.56), bevel=0.01, mat=iron))
        lid_strap = [(-0.365, -0.02), (-0.365, 0.13), (-0.255, 0.26), (0, 0.325), (0.255, 0.26), (0.365, 0.13), (0.365, -0.02)]
        parts.append(ml.make_extruded_poly(f"lc_lstr_{x}", lid_strap, thickness=0.075, plane="YZ", loc=(x, 0, 0.57), bevel=0.008, mat=dark))
        for z in (0.14, 0.30, 0.46):
            parts.append(ml.make_sphere_deformed(f"lc_rv_{x}_{z}", loc=(x, -0.355, z), scale=(0.022, 0.018, 0.022), subdiv=1, mat=gold))
    # Skull lock-plate clasp on front!
    parts.append(ml.make_beveled_box("lc_lockp", loc=(0, -0.36, 0.50), size=(0.18, 0.045, 0.22), bevel=0.012, mat=gold))
    parts.extend(ml.make_skull("lc_sk", loc=(0, -0.39, 0.51), scale=0.42, mat=M["bone"], void_mat=M["void"]))
    # Side iron carry handles
    for s in (-1, 1):
        ring = [(s * 0.56, math.cos(a) * 0.10, 0.32 + math.sin(a) * 0.10) for a in [i / 12.0 * 2.0 * math.pi for i in range(13)]]
        parts.append(ml.make_tube(f"lc_hdl_{s}", ring, 0.018, segs=6, mat=dark, close_loop=True))

    ml.finalize_and_export("loot_crate", ml.flatten_parts(parts), ground_z=0.0, uv_scale=0.62)


# ============================================================================
# 10. IRON SPIKES (cemetery spear-palisade trap)
# ============================================================================
def build_iron_spikes():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone_dark"]
    iron = M["rusted_iron"]
    steel = M["blade_steel"]

    parts = []
    # Cracked stone curb base
    parts.append(ml.make_beveled_box("is_curb", loc=(0, 0, 0.08), size=(1.32, 0.44, 0.16), bevel=0.025, mat=stone))
    parts.append(ml.make_beveled_box("is_rail", loc=(0, 0, 0.19), size=(1.24, 0.24, 0.07), bevel=0.01, mat=iron))
    # Uneven jagged wrought-iron spear spikes with barbed collars
    specs = [(-0.50, 0.04, 0.72, -0.05), (-0.30, -0.06, 0.96, 0.04), (-0.10, 0.05, 1.12, -0.02),
             (0.10, -0.05, 0.88, 0.06), (0.30, 0.04, 1.06, -0.04), (0.50, -0.03, 0.76, 0.05)]
    for i, (px, py, h, lean) in enumerate(specs):
        parts.append(ml.make_spike(f"is_spk_{i}", (px, py, 0.18), (px + lean, py * 0.5, 0.18 + h), r_base=0.048, r_tip=0.004, segs=6, mat=steel))
        # Barbed cross-fins near spike tip
        tz = 0.18 + h * 0.62
        tx = px + lean * 0.62
        parts.append(ml.make_beveled_box(f"is_barb_{i}", loc=(tx, py * 0.6, tz), rot=(0, lean * 2.5, 0.2 * i), size=(0.14, 0.024, 0.038), bevel=0.004, mat=iron))

    ml.finalize_and_export("iron_spikes", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.5)


# ============================================================================
# 11. IRON GATE (gothic pointed-arch spiked portcullis)
# ============================================================================
def build_iron_gate():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone"]
    dark_s = M["stone_dark"]
    iron = M["dark_iron"]
    steel = M["rusted_iron"]

    parts = []
    # Stone side pilasters
    for s in (-1, 1):
        parts.append(ml.make_beveled_box(f"ig_pil_{s}", loc=(s * 0.78, 0, 1.15), size=(0.28, 0.34, 2.30), bevel=0.03, mat=stone))
        parts.append(ml.make_beveled_box(f"ig_cap_{s}", loc=(s * 0.78, 0, 2.34), size=(0.38, 0.42, 0.16), bevel=0.025, mat=dark_s))
    # Pointed lintel top beam
    parts.append(ml.make_beveled_box("ig_lintel", loc=(0, 0, 2.38), size=(1.94, 0.36, 0.22), bevel=0.03, mat=dark_s))
    # Heavy forged iron vertical bars + drop spikes
    for i in range(7):
        x = -0.54 + i * 0.18
        parts.append(ml.make_tube(f"ig_bar_{i}", [(x, 0, 0.24), (x, 0, 2.28)], 0.028, segs=8, mat=iron))
        parts.append(ml.make_spike(f"ig_drop_{i}", (x, 0, 0.28), (x, 0, 0.0), r_base=0.036, r_tip=0.004, segs=6, mat=steel))
    # Horizontal riveted crossbars + central skull medallion
    for z in (0.58, 1.32, 2.02):
        parts.append(ml.make_beveled_box(f"ig_xb_{z}", loc=(0, 0, z), size=(1.32, 0.085, 0.08), bevel=0.01, mat=steel))
    parts.append(ml.make_sphere_deformed("ig_med", loc=(0, -0.05, 1.32), scale=(0.18, 0.04, 0.18), subdiv=2, mat=iron))
    parts.extend(ml.make_skull("ig_sk", loc=(0, -0.09, 1.32), scale=0.68, mat=M["bone"], void_mat=M["void"]))

    ml.finalize_and_export("iron_gate", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.0)


# ============================================================================
# 12. LEVER SWITCH (rusted floor cogwheel mechanism)
# ============================================================================
def build_lever_switch():
    ml.reset_scene()
    M = ml.material_palette()
    dark = M["dark_iron"]
    iron = M["rusted_iron"]
    gold = M["gold"]

    parts = []
    parts.append(ml.make_beveled_box("lv_base", loc=(0, 0, 0.08), size=(0.76, 0.44, 0.16), bevel=0.025, mat=dark))
    # Toothed iron cogwheel half-arc housing
    parts.append(ml.make_lathe("lv_cog", [(0.24, -0.07), (0.28, -0.05), (0.28, 0.05), (0.24, 0.07)],
                               loc=(0, 0, 0.22), rot=(math.pi * 0.5, 0, 0), segs=16, flute_amp=0.032, flute_count=10, mat=iron))
    # Lever arm angled sharply with skull grip!
    arm_p = Vector((0.38, 0, 0.92))
    parts.append(ml.make_tube("lv_arm", [(0, 0, 0.22), arm_p], [0.038, 0.032], segs=8, mat=iron))
    parts.append(ml.make_tube("lv_grip", [arm_p, arm_p + Vector((0.06, 0, 0.14))], 0.044, segs=8, mat=M["leather"]))
    parts.extend(ml.make_skull("lv_sk", loc=arm_p + Vector((0.10, -0.02, 0.24)), rot=(0, 0.42, 0), scale=0.56, mat=M["bone"], void_mat=M["void"], eye_mat=M["eye_amber"]))
    # Side rivets
    parts.append(ml.make_rivets_along("lv_riv", [(-0.28, -0.18, 0.16), (0.28, -0.18, 0.16), (-0.28, 0.18, 0.16), (0.28, 0.18, 0.16)], radius=0.022, mat=gold))

    ml.finalize_and_export("lever_switch", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.5)


# ============================================================================
# 13. BELL-RINGER NPC (Brother Toma — shrouded pilgrim w/ hand-bell & lantern staff)
# ============================================================================
def build_bell_ringer_npc():
    ml.reset_scene()
    M = ml.material_palette()
    ash = M["ash_cloth"]
    dark = M["dark_iron"]
    gold = M["gold"]
    wood = M["wood"]
    bone = M["bone_dark"]

    parts = []
    # Draped stooped monastic robe reaching floor
    robe_prof = [(0.42, 0.0), (0.38, 0.28), (0.32, 0.72), (0.27, 1.16), (0.30, 1.48), (0.18, 1.62)]
    parts.append(ml.make_lathe("br_robe", robe_prof, loc=(0, 0.04, 0.0), segs=18, flute_amp=0.032, flute_count=8, mat=ash))
    # Heavy draped cowl cape + sagging hood concealing gaunt skull!
    parts.append(ml.make_cloth_panel("br_cape", [(-0.34, 0.12, 1.56), (-0.16, 0.24, 1.62), (0.16, 0.24, 1.62), (0.34, 0.12, 1.56)],
                                     length=1.18, drop_vec=(0, 0.12, -1), flare=0.18, tatter=0.25, seed=88, mat=ash))
    parts.extend(ml.make_skull("br_skull", loc=(0, -0.14, 1.68), rot=(0.34, 0, 0), scale=0.92, mat=bone, void_mat=M["void"], eye_mat=M["eye_amber"]))
    hood_pts = ml.catmull_rom([(0, -0.14, 1.58), (0, -0.10, 1.84), (0, 0.12, 1.94), (0, 0.34, 1.76)], 3)
    parts.append(ml.make_tube("br_hood", hood_pts, [0.23, 0.23, 0.16, 0.05], segs=12, scale_xy=(1.02, 1.14), mat=ash))
    # Rope cincture waist belt
    parts.append(ml.make_tube("br_rope", [(-0.29, 0.02, 0.98), (0, -0.26, 0.94), (0.29, 0.02, 0.98), (0, 0.28, 1.00), (-0.29, 0.02, 0.98)],
                              0.028, segs=7, mat=M["ivory_cloth"]))
    # Right hand holding cracked tarnished IRON HAND-BELL aloft!
    parts.append(ml.make_tube("br_aR", [(-0.28, 0.0, 1.44), (-0.38, -0.22, 1.24), (-0.34, -0.44, 1.32)], [0.068, 0.054, 0.044], segs=8, mat=ash))
    bell_c = Vector((-0.34, -0.48, 1.16))
    parts.append(ml.make_tube("br_bhdl", [bell_c + Vector((0, 0, 0.26)), bell_c + Vector((0, 0, 0.10))], 0.018, segs=6, mat=wood))
    bell_prof = [(0.15, -0.10), (0.12, -0.02), (0.095, 0.08), (0.06, 0.14), (0.02, 0.16)]
    parts.append(ml.make_lathe("br_bell", bell_prof, loc=bell_c, segs=14, mat=gold))
    parts.append(ml.make_sphere_deformed("br_clap", loc=bell_c + Vector((0, 0, -0.12)), scale=(0.032, 0.032, 0.040), subdiv=1, mat=dark))
    # Left hand leaning on crooked pilgrim lantern staff
    parts.append(ml.make_tube("br_aL", [(0.28, 0.0, 1.44), (0.40, -0.16, 1.18), (0.44, -0.32, 1.14)], [0.068, 0.054, 0.044], segs=8, mat=ash))
    st_pts = ml.catmull_rom([(0.44, -0.32, 0.0), (0.44, -0.32, 1.18), (0.44, -0.34, 1.88), (0.44, -0.52, 2.08), (0.44, -0.66, 1.98)], 3)
    parts.append(ml.make_tube("br_staff", st_pts, [0.026, 0.030, 0.028, 0.024, 0.016], segs=7, mat=wood))
    # Tiny glowing pilgrim lantern hanging off crook
    parts.append(ml.make_chain("br_lch", (0.44, -0.66, 1.98), (0.44, -0.66, 1.76), link_len=0.05, wire_r=0.009, sag=0.0, mat=dark))
    parts.append(ml.make_sphere_deformed("br_lant", loc=(0.44, -0.66, 1.66), scale=(0.075, 0.075, 0.095), subdiv=2, mat=M["oil_amber"]))
    parts.append(ml.make_lathe("br_lcap", [(0.02, 1.78), (0.11, 1.72)], loc=(0.44, -0.66, 0.0), segs=6, mat=dark))

    ml.finalize_and_export("bell_ringer_npc", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.2)


# ============================================================================
# 14. TORCH OIL FLASK (pickup)
# ============================================================================
def build_torch_oil():
    ml.reset_scene()
    M = ml.material_palette()
    amber = M["oil_amber"]
    iron = M["dark_iron"]
    cork = M["wood"]

    parts = []
    # Bulbous ribbed amber glass tallow flask
    prof = [(0.02, 0.0), (0.20, 0.04), (0.28, 0.22), (0.24, 0.42), (0.10, 0.56), (0.09, 0.72), (0.13, 0.76)]
    parts.append(ml.make_lathe("to_flask", prof, segs=16, mat=amber))
    # Strapped iron wire cage bands
    for z, r in [(0.16, 0.275), (0.36, 0.265), (0.58, 0.115)]:
        parts.append(ml.make_lathe(f"to_band_{z}", [(r - 0.01, z - 0.02), (r + 0.018, z), (r - 0.01, z + 0.02)], segs=14, mat=iron))
    for i in range(4):
        a = (i / 4.0) * 2.0 * math.pi
        pts = [(math.cos(a) * 0.21, math.sin(a) * 0.21, 0.04), (math.cos(a) * 0.29, math.sin(a) * 0.29, 0.24),
               (math.cos(a) * 0.26, math.sin(a) * 0.26, 0.42), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.58)]
        parts.append(ml.make_tube(f"to_wire_{i}", ml.catmull_rom(pts, 3), 0.014, segs=6, mat=iron))
    # Cork stopper & dripping wax seal + cloth wick
    parts.append(ml.make_tube("to_cork", [(0, 0, 0.74), (0, 0, 0.88)], [0.075, 0.088], segs=10, mat=cork))
    parts.append(ml.make_tube("to_wick", [(0, 0, 0.88), (0.04, -0.02, 0.98), (0.09, -0.04, 1.02)], 0.014, segs=6, mat=M["ivory_cloth"]))
    parts.extend(ml.make_flame_cluster("to_fl", base=(0.09, -0.04, 1.02), height=0.14, radius=0.04, count=3, seed=7,
                                       mat_outer=M["flame_outer"], mat_core=M["flame_core"]))

    ml.finalize_and_export("torch_oil", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.8, center_xy=True)


# ============================================================================
# 15. AMMO POUCH (leather powder horn & silvered shot pouch)
# ============================================================================
def build_ammo_pouch():
    ml.reset_scene()
    M = ml.material_palette()
    leather = M["leather"]
    gold = M["gold"]
    silver = M["silver"]
    bone = M["bone"]

    parts = []
    # Main cinched leather pouch
    parts.append(ml.make_sphere_deformed("ap_bag", loc=(-0.10, 0, 0.24), scale=(0.24, 0.16, 0.24), subdiv=2, mat=leather))
    # Folded strap flap + brass buckle
    parts.append(ml.make_beveled_box("ap_flap", loc=(-0.10, -0.14, 0.32), rot=(0.2, 0, 0), size=(0.30, 0.06, 0.22), bevel=0.02, mat=leather))
    parts.append(ml.make_beveled_box("ap_buck", loc=(-0.10, -0.18, 0.24), size=(0.10, 0.03, 0.09), bevel=0.008, mat=gold))
    # Curved carved black-powder horn resting diagonally beside pouch
    hpts = ml.catmull_rom([(0.06, 0.04, 0.08), (0.24, 0.0, 0.18), (0.34, -0.04, 0.42), (0.26, -0.06, 0.62)], 3)
    parts.append(ml.make_tube("ap_horn", hpts, [0.10, 0.085, 0.052, 0.026], segs=10, mat=bone))
    parts.append(ml.make_tube("ap_cap", [(0.26, -0.06, 0.62), (0.24, -0.07, 0.69)], 0.030, segs=8, mat=gold))
    # Gleaming silvered lead musket balls clustered at front base
    for bx, by, bz in [(-0.02, -0.22, 0.07), (0.09, -0.24, 0.06), (0.03, -0.28, 0.06), (-0.12, -0.25, 0.06)]:
        parts.append(ml.make_sphere_deformed(f"ap_ball_{bx:.2f}_{by:.2f}", loc=(bx, by, bz), scale=(0.058, 0.058, 0.058), subdiv=2, mat=silver))

    ml.finalize_and_export("ammo_pouch", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.8, center_xy=True)


# ============================================================================
# 16. HEART RELIC (thorny gold-caged crimson blood-heart reliquary)
# ============================================================================
def build_heart_relic():
    ml.reset_scene()
    M = ml.material_palette()
    blood = M["blood"]
    gold = M["gold"]
    dark = M["dark_iron"]

    parts = []
    # Sculpted SEAMLESS parametric 3D blood-heart reliquary (zero seam creases!)
    def heart_def(v):
        x, y, z = v.x, v.y, v.z
        # Elongate bottom into classic gothic heart apex, push top lobes apart
        t = (z + 1.0) * 0.5  # 0 bottom -> 1 top
        lobe_split = 0.36 * (t ** 2.2) * (1.0 - max(0.0, t - 0.85) * 3.0)
        dip = 0.24 * math.exp(-(x * 4.2) ** 2) * max(0.0, z)
        sx = (0.34 * math.pow(max(0.06, t), 0.55) + 0.06) * (1.0 + 0.22 * math.sin(t * math.pi))
        hx = x * sx + math.copysign(lobe_split * abs(x), x) * 0.24
        hy = y * (0.24 * math.pow(max(0.08, t), 0.52) + 0.03)
        hz = z * 0.32 - dip * 0.26 + 0.36
        return (hx, hy, hz)

    parts.append(ml.make_sphere_deformed("hr_body", loc=(0, 0, 0), subdiv=4, deform_fn=heart_def, mat=blood))
    # Pulsing glowing core halo rings wrapping tightly in golden thorny cage!
    for tilt in ((0.45, 0.35, 0), (-0.45, -0.35, 0)):
        m = Matrix.Translation((0, 0, 0.36)) @ Euler(tilt, "XYZ").to_matrix().to_4x4()
        ring = [(math.cos(a) * 0.32, math.sin(a) * 0.32, 0.0) for a in [i / 20.0 * 2.0 * math.pi for i in range(21)]]
        o = ml.make_tube(f"hr_ring_{tilt[0]}", ring, 0.018, segs=7, mat=gold, close_loop=True)
        o.matrix_world = m @ o.matrix_world
        parts.append(o)
        for i in range(0, 20, 4):
            p = Vector(ring[i])
            out = p.normalized()
            parts.append(ml.make_spike(f"hr_th_{tilt[0]}_{i}", m @ p, m @ (p + out * 0.11), r_base=0.016, r_tip=0.002, segs=5, mat=dark))
    # Sunburst top crown
    parts.append(ml.make_lathe("hr_crown", [(0.06, 0.56), (0.14, 0.64), (0.04, 0.80)], segs=8, mat=gold))

    ml.finalize_and_export("heart_relic", ml.flatten_parts(parts), ground_z=0.0, uv_scale=2.0, center_xy=True)


# ============================================================================
# 17. ECLIPSE COIN (embossed Pale Conjunction medallion)
# ============================================================================
def build_eclipse_coin():
    ml.reset_scene()
    M = ml.material_palette()
    gold = M["gold"]
    rim = M["eclipse_rim"]
    core = M["eclipse_core"]

    parts = []
    # Thick beveled coin disc facing forward (-Y)
    parts.append(ml.make_lathe("ec_disc", [(0.02, -0.055), (0.38, -0.055), (0.42, -0.03), (0.42, 0.03), (0.38, 0.055), (0.02, 0.055)],
                               loc=(0, 0, 0.44), rot=(math.pi * 0.5, 0, 0), segs=24, mat=gold))
    # Black-sun eclipse center inlay on both faces + glowing corona ring!
    for sy in (-0.062, 0.062):
        parts.append(ml.make_sphere_deformed(f"ec_sun_{sy}", loc=(0, sy, 0.44), scale=(0.19, 0.022, 0.19), subdiv=2, mat=core))
        ring = [(math.cos(a) * 0.215, sy, 0.44 + math.sin(a) * 0.215) for a in [i / 20.0 * 2.0 * math.pi for i in range(21)]]
        parts.append(ml.make_tube(f"ec_cor_{sy}", ring, 0.018, segs=6, mat=rim, close_loop=True))
    # Radial notched rim rays
    for i in range(8):
        a = (i / 8.0) * 2.0 * math.pi
        p0 = (math.cos(a) * 0.36, 0, 0.44 + math.sin(a) * 0.36)
        p1 = (math.cos(a) * 0.48, 0, 0.44 + math.sin(a) * 0.48)
        parts.append(ml.make_spike(f"ec_ray_{i}", p0, p1, r_base=0.042, r_tip=0.008, segs=5, mat=gold))

    ml.finalize_and_export("eclipse_coin", ml.flatten_parts(parts), ground_z=0.0, uv_scale=2.0, center_xy=True)


# ============================================================================
# 18. ECLIPSE PORTAL (level_goal Abyssal Chapel archway + ajar doors + sigil)
# ============================================================================
def build_eclipse_portal():
    ml.reset_scene()
    M = ml.material_palette()
    stone = M["stone"]
    dark_s = M["stone_dark"]
    iron = M["dark_iron"]
    wood = M["wood"]
    bone = M["bone"]

    parts = []
    # Stepped base threshold
    parts.append(ml.make_beveled_box("ep_step", loc=(0, 0, 0.12), size=(2.68, 1.05, 0.24), bevel=0.035, mat=dark_s))
    # Gothic masonry side pillars
    for s in (-1, 1):
        parts.append(ml.make_beveled_box(f"ep_pil_{s}", loc=(s * 1.02, 0, 1.56), size=(0.48, 0.62, 2.68), bevel=0.04, mat=stone))
        parts.append(ml.make_beveled_box(f"ep_base_{s}", loc=(s * 1.02, 0, 0.38), size=(0.62, 0.72, 0.30), bevel=0.03, mat=dark_s))
    # Pointed Gothic arch voussoir segments!
    for s in (-1, 1):
        pts = ml.catmull_rom([(s * 1.02, 0, 2.75), (s * 0.88, 0, 3.38), (s * 0.44, 0, 3.92), (0, 0, 4.18)], 4)
        parts.append(ml.make_tube(f"ep_arch_{s}", pts, [0.28, 0.26, 0.25, 0.26], segs=8, scale_xy=(0.95, 1.25), mat=stone, smooth=False))
    # Keystone skull at apex
    parts.extend(ml.make_skull("ep_key_sk", loc=(0, -0.34, 4.02), scale=1.08, mat=bone, void_mat=M["void"], eye_mat=M["eye_amber"]))
    # Twin heavy dark-oak & iron-strapped double doors swung slightly ajar!
    for s in (-1, 1):
        hinge = Vector((s * 0.78, 0.08, 1.48))
        d_rot = Euler((0, 0, s * 0.48), "XYZ").to_matrix().to_4x4()
        door = ml.make_beveled_box(f"ep_door_{s}", loc=(-s * 0.38, 0, 0), size=(0.74, 0.12, 2.52), bevel=0.018, mat=wood)
        s1 = ml.make_beveled_box(f"ep_str1_{s}", loc=(-s * 0.38, -0.068, 0.55), size=(0.72, 0.025, 0.09), bevel=0.006, mat=iron)
        s2 = ml.make_beveled_box(f"ep_str2_{s}", loc=(-s * 0.38, -0.068, -0.55), size=(0.72, 0.025, 0.09), bevel=0.006, mat=iron)
        for o in (door, s1, s2):
            o.matrix_world = Matrix.Translation(hinge) @ d_rot @ o.matrix_world
            parts.append(o)
    # Floating Pale Eclipse Sigil portal glowing inside archway!
    parts.append(ml.make_sphere_deformed("ep_core", loc=(0, 0.18, 2.02), scale=(0.56, 0.08, 0.86), subdiv=3, mat=M["eclipse_core"]))
    ring = [(math.cos(a) * 0.62, 0.12, 2.02 + math.sin(a) * 0.62) for a in [i / 24.0 * 2.0 * math.pi for i in range(25)]]
    parts.append(ml.make_tube("ep_ring", ring, 0.036, segs=8, mat=M["eclipse_rim"], close_loop=True))

    ml.finalize_and_export("eclipse_portal", ml.flatten_parts(parts), ground_z=0.0, uv_scale=0.85)


# ============================================================================
# 19. SPRING PAD (cursed helical iron-coil launch plate)
# ============================================================================
def build_spring_pad():
    ml.reset_scene()
    M = ml.material_palette()
    dark = M["dark_iron"]
    iron = M["rusted_iron"]
    stone = M["stone_dark"]
    gold = M["gold"]

    parts = []
    parts.append(ml.make_lathe("sp_base", [(0.62, 0.0), (0.62, 0.14), (0.50, 0.20)], segs=8, mat=stone, smooth=False))
    parts.append(ml.make_helical_coil("sp_coil", center=(0, 0, 0.42), radius=0.30, height=0.44, turns=3.2, tube_r=0.045, mat=iron))
    parts.append(ml.make_lathe("sp_plate", [(0.52, 0.60), (0.54, 0.68), (0.48, 0.72), (0.04, 0.72)], segs=8, mat=dark, smooth=False))
    # Glowing amber rune cross inset on top launch plate
    parts.append(ml.make_beveled_box("sp_rx", loc=(0, 0, 0.73), size=(0.56, 0.08, 0.025), bevel=0.005, mat=M["eclipse_rim"]))
    parts.append(ml.make_beveled_box("sp_ry", loc=(0, 0, 0.73), size=(0.08, 0.56, 0.025), bevel=0.005, mat=M["eclipse_rim"]))
    for i in range(8):
        a = (i / 8.0) * 2.0 * math.pi
        parts.append(ml.make_sphere_deformed(f"sp_rv_{i}", loc=(math.cos(a) * 0.44, math.sin(a) * 0.44, 0.72), scale=(0.032, 0.032, 0.022), subdiv=1, mat=gold))

    ml.finalize_and_export("spring_pad", ml.flatten_parts(parts), ground_z=0.0, uv_scale=1.35)


def build_all():
    builders = [
        ("blood_altar", build_blood_altar),
        ("tombstone", build_tombstone),
        ("chapel_pillar", build_chapel_pillar),
        ("pendulum_blade", build_pendulum_blade),
        ("torch", build_torch),
        ("flintlock", build_flintlock),
        ("cleaver", build_cleaver),
        ("checkpoint_shrine", build_checkpoint_shrine),
        ("loot_crate", build_loot_crate),
        ("iron_spikes", build_iron_spikes),
        ("iron_gate", build_iron_gate),
        ("lever_switch", build_lever_switch),
        ("bell_ringer_npc", build_bell_ringer_npc),
        ("torch_oil", build_torch_oil),
        ("ammo_pouch", build_ammo_pouch),
        ("heart_relic", build_heart_relic),
        ("eclipse_coin", build_eclipse_coin),
        ("eclipse_portal", build_eclipse_portal),
        ("spring_pad", build_spring_pad),
    ]
    only = os.environ.get("BUILD_ONLY", "").strip()
    filter_set = set(only.split(",")) if only else None
    for bname, fn in builders:
        if filter_set and bname not in filter_set:
            continue
        print(f"=== Building {bname} ===")
        fn()
    print("ALL PROPS DONE")


if __name__ == "__main__":
    build_all()
