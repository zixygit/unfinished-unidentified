# Asset Swap & Drop-In Guide — Wick & Iron

This project decouples gameplay logic from art/audio assets and enforces **global nearest-neighbor pixel filtering** (`textures/canvas_textures/default_texture_filter=0` in `project.godot`) so mixed CC0 / free dark-gothic packs blend cleanly beneath a single `CanvasModulate` + `PointLight2D` + parchment/vignette post-processing shader stack.

Raw unimported packs (if stored temporarily) live under `assets/packs/` (ignored by Godot via `.gdignore`). Active Phase 1 fallback sprites live under `assets/art/` and `assets/audio/`. Phase 2 drop-in folders are pre-created below and ready for your approved packs.

---

## 1. Visual & Atmosphere Pipeline (Phase 1 & 2 Active)
- **Auto-Detection Bridge (`AssetBridge`):** [asset_bridge.gd](scripts/autoload/asset_bridge.gd) scans the Phase 2 folders below at startup via `DirAccess` — so **zero broken paths** exist while placeholders run, and dropping in **Fantasy Knight** (`_Idle.png`/`_Run.png`/etc.), **Gotfridus / Font Kit III** (`.ttf`/`.otf`), **GothicVania** backgrounds, **Town NPCs**, or **Halloween UI Sounds / Church SFX** (`.wav`/`.ogg`) automatically binds them without changing hitboxes or scene references.
- **Global Pixel Filtering:** `Nearest` (`0`) enabled globally in `project.godot`. Keep individual PNG import settings at default / mipmaps **off**.
- **Post-Processing Shader:** [gothic_atmosphere.gdshader](assets/shaders/gothic_atmosphere.gdshader) inside [gothic_atmosphere.tscn](scenes/effects/gothic_atmosphere.tscn) (`CanvasLayer` layer `40`, `gl_compatibility` safe) applies warm desaturated sepia/parchment grading, animated grain, and Mind/Torch-driven vignette.
- **2D Lighting & Shadows:**
  - Every level dims under a warm-charcoal `CanvasModulate` (`Color(0.24, 0.20, 0.17)` -> `Color(0.09, 0.07, 0.07)`).
  - [gothic_tileset.tres](assets/art/tiles/gothic_tileset.tres) uses `occlusion_layer_0` polygons on terrain so the player's flickering amber `PointLight2D` torch and flintlock muzzle flash cast real 2D shadows.

---

## 2. Phase 2 Target Drop-In Structure (`<approved_assets>`)

Place extracted pack PNG / TTF / WAV / OGG files directly into the pre-created folders below:

### Hero (`Fantasy Knight` by aamatniekss)
- **Folder:** `assets/characters/fantasy_knight/`
- **Expected files:** Drop sprite sheets / strips (`_Idle.png`, `_Run.png`, `_Jump.png`, `_Fall.png`, `_Dash.png`, `_Roll.png`, `_Attack.png`, `_Attack2.png`, `_AttackNoMovement.png`, `_Hit.png`, `_Death.png`, etc.).
- **Animation Contract (`resources/characters/*.tres` & `scenes/entities/player.tscn`):**
  Every character `SpriteFrames` already defines these 12 exact clip keys:
  `idle`, `run`, `jump`, `fall`, `dash`, `roll`, `attack_1`, `attack_2`, `attack_3`, `shoot`, `hurt`, `death`.
- **Import / Sizing Note:** Fantasy Knight frames are typically `120×80` px; on `Visuals/AnimatedSprite2D`, set `scale` so the knight aligns with the `34×50` collision box (`CollisionShape2D` in `scenes/entities/player.tscn` does not need resizing when centered).

### Level 1 — Ruined Town & Cemetery
- **Tileset (`16×16` px):** `assets/tilesets/cemetery_town/` (GothicVania Cemetery & Town tilesheets).
- **Parallax Backgrounds:** `assets/backgrounds/cemetery/` and `assets/backgrounds/town/` (Cemetery statues/graves/mountains + Town 2-layer gothic skyline).
- **Props & Lore NPCs:** `assets/props/town/` and `assets/props/cemetery/` (barrels, graves, statues, 4 animated Town NPCs), plus `assets/props/halloween_119/` (`Halloween: 119 Pixel Art Props`).
- **Enemies:** `assets/enemies/cemetery/` (Skeleton) and `assets/enemies/town/`.

### Level 2 — Sunken Dark Swamp
- **Tileset (`16×16` px):** `assets/tilesets/swamp/` (GothicVania Swamp tilesheet).
- **Parallax Backgrounds:** `assets/backgrounds/swamp/` (3-layer swamp parallax).
- **Enemies:** `assets/enemies/swamp/` (Spider, Swamp Thing, Ghost).

### Level 3 — The Abyssal Chapel & Final Boss
- **Tileset (`16×16` px):** `assets/tilesets/church/` (GothicVania Church tileset — *requires CC-BY-3.0 credit in `CREDITS.md`*).
- **Loopable Backgrounds:** `assets/backgrounds/church/`.
- **Enemies & Boss:**
  - `assets/enemies/church/` (Angel, Burning Ghoul, Skeleton Wizard).
  - `assets/enemies/executioner/` (`Undead Executioner` by DarkPixel-Kronovi: idle, attack, summon, skill, death sheets).

> **16×16 Tile Scale Tip:** World collision blocks use `64×64` px grid units. For `16×16` tilesets, set `TileMapLayer.scale = Vector2(4, 4)` (or build a `16×16` TileSet scaled `4×` on layer nodes) so `16×16` artwork snaps cleanly to existing collision proportions without changing jump physics.

### UI, Fonts & Audio
- **GUI Frames & Bars (`Dark Dwellers GUI`):** `assets/ui/dark_dwellers/`
- **Fonts (`Gotfridus` & `Tiny RPG - Font Kit III`):** `assets/fonts/gotfridus/` and `assets/fonts/font_kit_3/` (wired into `assets/art/ui/game_theme.tres` in Phase 2).
- **Audio:**
  - `assets/audio/halloween_ui/` (`Halloween UI Sounds`: creaking doors, church bells, coffin knocks, organ sting).
  - `assets/audio/church_sfx/` (GothicVania Church Pack included SFX).
  - `assets/audio/music/` (ambient/boss `.ogg` loops).
