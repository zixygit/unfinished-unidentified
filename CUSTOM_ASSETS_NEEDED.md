# Custom Assets & Design Handoff Guide

All core gameplay systems are now implemented and decoupled via Godot `Resource` files (`WeaponData`, `CharacterData`) and modular entity scenes.
Whenever you create or gather custom art, weapons, characters, or design documents, drop them in (or send them to me) using the specifications below—none of the core physics or hitboxes will break.

---

## 1. Playable Characters (`assets/art/player/` + `resources/characters/*.tres`)
Each character is driven by a `CharacterData` resource (`scripts/resources/character_data.gd`).
- **What to provide per character:**
  - **Sprite frames or sheet** (PNG, transparent background):
    - Recommended frame size: **`128×256` px** (or uniform square like **`128×128` px** — we only adjust visual `scale`/`offset` on `AnimatedSprite2D`, never the hitbox).
    - **Required animations:**
      1. `idle` (1–4 frames)
      2. `walk` / `run` (2–8 frames)
      3. `jump` (1–2 frames; optional `fall` / `dash`)
      4. `hit` (1 frame)
    - **Optional HUD portrait:** `128×128` px icon for Character Select & HUD.
  - **Design doc / stats (optional):** Character name, short tagline, HP (`3–5`), speed feel (Balanced / Speedster / Tank), special ability notes.

---

## 2. Custom Weapons & Projectiles (`assets/art/items/` or `assets/art/weapons/` + `resources/weapons/*.tres`)
Each weapon is driven by a `WeaponData` resource (`scripts/resources/weapon_data.gd`).
- **What to provide per weapon:**
  - **Weapon / Pickup Icon:** `64×64` or `128×128` px PNG (shown on pickups and the HUD).
  - **Projectile Sprite:** `32×32` or `64×64` px PNG (laser bolt, plasma orb, boomerang, grenade, rocket, etc.).
  - **Optional Muzzle / Held Weapon Sprite:** `64×32` px PNG (aligned horizontally facing right).
  - **Optional SFX:** `.ogg` or `.wav` firing sound.
  - **Stats / concept notes:** Fire rate, projectile speed, spread/pellets, gravity arc, damage, special effects (piercing, bouncing, explosive — easy to extend on `PlayerBullet`).

---

## 3. Custom Enemies & Bosses (`assets/art/enemies/`)
Currently using Kenney CC0 sprites (`slimeGreen`, `bee`, `barnacle`, `slimeBlock`).
- **Standard Enemy (`128×128` px frames):**
  - `idle` / `walk` (2–4 frames)
  - `attack` (1–2 frames, for shooters/chargers)
  - `hit` & `dead` (1 frame each)
- **Boss (`256×256` px or `128×128` px frames):**
  - `idle`, `telegraph` (wind-up), `attack`/`dash`, `hit`, `dead`.
  - **Boss concept doc:** Boss name, arena mechanics, attack phases, weak points.

---

## 4. Environment, Backgrounds & UI (`assets/art/tiles/`, `assets/art/backgrounds/`, `assets/art/ui/`)
- **Tilemaps:** `128×128` px grid (or `64×64` px) with transparent background; include left/mid/right tops, inner fill, 45° left/right slope tiles, and one-way half platforms.
- **Parallax Backgrounds:** Seamless horizontal `1024×1024` or `1920×1080` PNG layers (sky, far mountains, mid trees/buildings).
- **UI & Branding:** Game Logo (`400×120`+ PNG), custom Heart icons (`64×64`), Coin/Gem icons (`64×64`), Panel 9-slice frames.

---

## 5. Story / Design Documents You Can Share
- **World & Theme GDD** (biome names, story blurb, tone, title screen text).
- **Weapon & Character Roster** (names, stats, unlock order).
- **Level Layout Sketches / Progression Notes** (secret rooms, puzzle switches, boss phases).
