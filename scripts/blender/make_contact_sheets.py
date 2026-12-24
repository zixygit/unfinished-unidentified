"""Build labeled 2D contact sheet grids of rendered 3D previews for fast visual QA."""

import os
from PIL import Image, ImageDraw

BASE = "C:/Users/CLICK/Desktop/project work/anti/assets/generated/3d"
OUT_DIR = "C:/Users/CLICK/Desktop/project work/anti/assets/generated/3d/sheets"
os.makedirs(OUT_DIR, exist_ok=True)

SHEETS = {
    "creeps_1": ["iron_executioner", "iron_executioner_enraged", "hollow_footman", "penitent_zealot", "marsh_stalker", "ironclad_templar"],
    "creeps_2": ["crypt_gargoyle", "pale_spider", "mire_ghost", "burning_ghoul", "fallen_angel"],
    "props_1": ["blood_altar", "tombstone", "chapel_pillar", "pendulum_blade", "torch", "flintlock", "cleaver", "checkpoint_shrine", "loot_crate"],
    "props_2": ["iron_spikes", "iron_gate", "lever_switch", "bell_ringer_npc", "torch_oil", "ammo_pouch", "heart_relic", "eclipse_coin", "eclipse_portal", "spring_pad"],
}


def make_sheet(sheet_name, names, cols=3):
    imgs = []
    for n in names:
        p = os.path.join(BASE, f"{n}_preview.png")
        if os.path.exists(p):
            imgs.append((n, Image.open(p).convert("RGB").resize((384, 384), Image.LANCZOS)))
    if not imgs:
        return
    rows = (len(imgs) + cols - 1) // cols
    pad = 8
    label_h = 26
    canvas = Image.new("RGB", (cols * (384 + pad) + pad, rows * (384 + label_h + pad) + pad), (16, 14, 18))
    draw = ImageDraw.Draw(canvas)
    for idx, (n, im) in enumerate(imgs):
        r = idx // cols
        c = idx % cols
        x = pad + c * (384 + pad)
        y = pad + r * (384 + label_h + pad)
        canvas.paste(im, (x, y))
        draw.rectangle([x, y + 384, x + 384, y + 384 + label_h], fill=(28, 22, 24))
        draw.text((x + 10, y + 390), n.replace("_", " ").upper(), fill=(235, 198, 120))
    out_p = os.path.join(OUT_DIR, f"{sheet_name}.png")
    canvas.save(out_p)
    print("Saved sheet:", out_p)


if __name__ == "__main__":
    for sn, nl in SHEETS.items():
        make_sheet(sn, nl, cols=3)
