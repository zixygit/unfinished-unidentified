import os
from PIL import Image

BASE = "C:/Users/CLICK/Desktop/project work/anti"
SPRITES = BASE + "/assets/generated/sprites"
OUT = BASE + "/assets/generated/sprite_sheets"
os.makedirs(OUT, exist_ok=True)

MODELS = [d for d in os.listdir(SPRITES) if os.path.isdir(os.path.join(SPRITES, d))]

for m in MODELS:
    frames = []
    d = os.path.join(SPRITES, m)
    for i in range(8):
        p = os.path.join(d, f"{m}_{i:02d}.png")
        if os.path.exists(p):
            frames.append(Image.open(p).convert("RGBA"))
    if not frames:
        continue
    w, h = frames[0].size
    cols, rows = 4, 2
    sheet = Image.new("RGBA", (w*cols, h*rows), (0,0,0,0))
    for idx, f in enumerate(frames):
        x = (idx % cols) * w
        y = (idx // cols) * h
        sheet.paste(f, (x, y), f)
    sheet.save(os.path.join(OUT, f"{m}_sheet.png"))
    print("Sheet:", m)
print("DONE")
