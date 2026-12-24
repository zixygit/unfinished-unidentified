"""Convert transparent 512x512 Blender renders into crisp inked 256x256 Godot runtime sprites."""

import os
from PIL import Image, ImageFilter

SRC_DIR = "C:/Users/CLICK/Desktop/project work/anti/assets/generated/sprites_hd"
ENEMY_OUT = "C:/Users/CLICK/Desktop/project work/anti/assets/generated/runtime/enemies"
PROP_OUT = "C:/Users/CLICK/Desktop/project work/anti/assets/generated/runtime/props"
os.makedirs(ENEMY_OUT, exist_ok=True)
os.makedirs(PROP_OUT, exist_ok=True)

# 6 creeps currently using 16x16 1-bit placeholders (grounded=True aligns feet near bottom edge)
NEW_ENEMIES = [
    ("ironclad_templar", True, True),
    ("crypt_gargoyle", False, True),
    ("pale_spider", True, True),
    ("mire_ghost", False, True),
    ("burning_ghoul", True, True),
    ("fallen_angel", False, True),
]

PROPS = [
    "blood_altar", "tombstone", "chapel_pillar", "pendulum_blade", "torch",
    "flintlock", "cleaver", "checkpoint_shrine", "loot_crate", "iron_spikes",
    "iron_gate", "lever_switch", "bell_ringer_npc", "torch_oil", "ammo_pouch",
    "heart_relic", "eclipse_coin", "eclipse_portal", "spring_pad",
]


def add_ink_outline(img, color=(14, 10, 10, 255), thickness=2):
    alpha = img.getchannel("A")
    # Dilate alpha mask slightly to form dark-gothic ink contour matching concept art!
    mask = alpha.filter(ImageFilter.MaxFilter(thickness * 2 + 1))
    outline = Image.new("RGBA", img.size, (0, 0, 0, 0))
    solid = Image.new("RGBA", img.size, color)
    outline.paste(solid, (0, 0), mask)
    outline.alpha_composite(img)
    return outline


def process_sprite(name, out_path, grounded=True, flip_right=False, size=256, pad=10):
    src = os.path.join(SRC_DIR, f"{name}.png")
    if not os.path.exists(src):
        print("MISSING SRC:", src)
        return
    im = Image.open(src).convert("RGBA")
    if flip_right:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    max_dim = size - pad * 2
    w, h = im.size
    s = min(max_dim / float(max(1, w)), max_dim / float(max(1, h)))
    nw, nh = max(1, int(round(w * s))), max(1, int(round(h * s)))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox = (size - nw) // 2
    oy = (size - pad - nh) if grounded else ((size - nh) // 2)
    canvas.paste(im, (ox, oy), im)
    canvas = add_ink_outline(canvas, color=(18, 12, 12, 235), thickness=1)
    canvas.save(out_path)
    print("Saved runtime sprite:", out_path)


if __name__ == "__main__":
    for name, grounded, flip_r in NEW_ENEMIES:
        process_sprite(name, os.path.join(ENEMY_OUT, f"{name}.png"), grounded=grounded, flip_right=flip_r)
    for name in PROPS:
        process_sprite(name, os.path.join(PROP_OUT, f"{name}.png"), grounded=True, flip_right=False)
    print("ALL RUNTIME SPRITES EXPORTED")
