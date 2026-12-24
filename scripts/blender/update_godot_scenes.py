"""Create/refresh Godot 4 scenes/3d/<name>_3d.tscn showcase scenes for every model in assets/models/."""

import os

OUT_DIR = "C:/Users/CLICK/Desktop/project work/anti/scenes/3d"
os.makedirs(OUT_DIR, exist_ok=True)

# (name, cam_y, cam_z, key_color, fill_color)
MODELS = [
    # Hero
    ("aldric", 1.35, 3.8, (1.0, 0.86, 0.64), (0.48, 0.36, 0.34)),
    ("aldric_corrupted", 1.35, 3.8, (0.68, 1.0, 0.64), (0.28, 0.58, 0.30)),
    # Boss & Creeps
    ("iron_executioner", 1.5, 4.6, (1.0, 0.78, 0.50), (0.72, 0.24, 0.20)),
    ("iron_executioner_enraged", 1.5, 4.6, (1.0, 0.56, 0.30), (0.95, 0.20, 0.14)),
    ("hollow_footman", 1.15, 3.6, (1.0, 0.80, 0.56), (0.55, 0.30, 0.28)),
    ("penitent_zealot", 1.35, 3.9, (1.0, 0.76, 0.48), (0.75, 0.28, 0.22)),
    ("marsh_stalker", 1.1, 3.7, (0.85, 0.92, 0.72), (0.35, 0.55, 0.32)),
    ("ironclad_templar", 1.35, 4.1, (1.0, 0.82, 0.56), (0.65, 0.42, 0.25)),
    ("crypt_gargoyle", 1.15, 4.2, (0.92, 0.80, 0.65), (0.45, 0.32, 0.42)),
    ("pale_spider", 0.65, 3.4, (0.90, 0.95, 0.76), (0.35, 0.62, 0.30)),
    ("mire_ghost", 1.25, 3.7, (0.75, 0.90, 1.0), (0.28, 0.58, 0.72)),
    ("burning_ghoul", 1.35, 3.9, (1.0, 0.62, 0.32), (0.92, 0.28, 0.12)),
    ("fallen_angel", 1.45, 4.8, (1.0, 0.88, 0.64), (0.65, 0.38, 0.34)),
    # Upgraded Props & Weapons
    ("blood_altar", 1.05, 3.4, (1.0, 0.72, 0.48), (0.85, 0.20, 0.20)),
    ("tombstone", 0.95, 3.2, (0.88, 0.86, 0.82), (0.40, 0.46, 0.52)),
    ("chapel_pillar", 1.9, 5.4, (1.0, 0.80, 0.58), (0.55, 0.30, 0.28)),
    ("pendulum_blade", 1.5, 4.4, (0.92, 0.82, 0.72), (0.60, 0.28, 0.28)),
    ("torch", 0.95, 2.8, (1.0, 0.72, 0.36), (0.65, 0.28, 0.14)),
    ("flintlock", 0.35, 2.2, (1.0, 0.84, 0.62), (0.45, 0.38, 0.32)),
    ("cleaver", 0.95, 2.8, (0.95, 0.86, 0.76), (0.65, 0.26, 0.22)),
    # New Props, Hazards, NPC & Pickups
    ("checkpoint_shrine", 1.4, 4.2, (1.0, 0.80, 0.44), (0.52, 0.38, 0.26)),
    ("loot_crate", 0.58, 2.3, (1.0, 0.82, 0.56), (0.48, 0.34, 0.26)),
    ("iron_spikes", 0.72, 2.8, (0.94, 0.86, 0.78), (0.58, 0.24, 0.22)),
    ("iron_gate", 1.35, 4.4, (0.92, 0.82, 0.70), (0.45, 0.36, 0.34)),
    ("lever_switch", 0.65, 2.5, (1.0, 0.80, 0.56), (0.52, 0.32, 0.24)),
    ("bell_ringer_npc", 1.25, 3.8, (1.0, 0.82, 0.56), (0.48, 0.52, 0.58)),
    ("torch_oil", 0.58, 2.1, (1.0, 0.76, 0.38), (0.65, 0.34, 0.14)),
    ("ammo_pouch", 0.42, 1.9, (1.0, 0.84, 0.60), (0.45, 0.42, 0.40)),
    ("heart_relic", 0.48, 2.0, (1.0, 0.72, 0.56), (0.85, 0.18, 0.18)),
    ("eclipse_coin", 0.50, 2.0, (1.0, 0.82, 0.46), (0.52, 0.38, 0.22)),
    ("eclipse_portal", 2.25, 6.2, (1.0, 0.80, 0.50), (0.48, 0.38, 0.56)),
    ("spring_pad", 0.52, 2.4, (1.0, 0.82, 0.54), (0.55, 0.36, 0.24)),
]


def to_pascal(s):
    return "".join(w.capitalize() for w in s.split("_"))


for name, cy, cz, kc, fc in MODELS:
    node_name = to_pascal(name) + "3D"
    tscn = f"""[gd_scene load_steps=3 format=3]

[ext_resource type="PackedScene" path="res://assets/models/{name}.glb" id="1_model"]

[sub_resource type="Environment" id="Environment_1"]
background_mode = 1
background_color = Color(0.05, 0.04, 0.06, 1)
ambient_light_source = 2
ambient_light_color = Color(0.32, 0.27, 0.22, 1)
ambient_light_energy = 0.45

[node name="{node_name}" type="Node3D" script="res://scripts/3d/rotate_model.gd"]

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Environment_1")

[node name="DirectionalLight3D" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.866, -0.354, 0.354, 0, 0.707, 0.707, -0.5, -0.612, 0.612, 0, 4, 2)
light_color = Color({kc[0]}, {kc[1]}, {kc[2]}, 1)
light_energy = 1.35
shadow_enabled = true

[node name="FillLight" type="OmniLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -2, 2, 1)
light_color = Color({fc[0]}, {fc[1]}, {fc[2]}, 1)
light_energy = 0.9
omni_range = 7.0

[node name="Model" parent="." instance=ExtResource("1_model")]

[node name="Camera3D" type="Camera3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 0.985, -0.174, 0, 0.174, 0.985, 0, {cy}, {cz})
fov = 40.0
"""
    path = os.path.join(OUT_DIR, f"{name}_3d.tscn")
    with open(path, "w", encoding="utf-8") as f:
        f.write(tscn)
print(f"WROTE {len(MODELS)} Godot 3D scenes in {OUT_DIR}")
