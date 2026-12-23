# Credits & Licenses — Wick & Iron

This project transforms the official **Godot Foundation Platformer 2D Demo** (`2d/platformer` from `godotengine/godot-demo-projects`) into a dark-gothic 2D survival platformer (`Wick & Iron`). Every codebase and asset pack license is documented below.

---

## 1. Base Code License (MIT License)

Copyright (c) 2014-present Godot Engine contributors.
Copyright (c) 2007-2014 Juan Linietsky, Ariel Manzur.

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

*(Original MIT file preserved in [LICENSE.md](LICENSE.md). Original demo background track referenced in [README.md](README.md): "Pompy" by Hubert Lamontagne / madbr, archived in `legacy_demo/` with `.gdignore`.)*

---

## 2. Target Gothic Asset Stack (Drop-In Ready under `assets/`)

The architecture, shaders, `AssetBridge` auto-loader, animation contracts, and biome folders are wired for the packs below. Packs marked *Awaiting Drop-In* use CC0 placeholder visuals/audio below until placed into their folders.

| Pack | Author / Creator | License & Specific Restrictions | Target Folder(s) |
|------|------------------|---------------------------------|------------------|
| **GothicVania Church Pack** *(Required Attribution)* | Ansimuz (Luis Zuno) | **CC-BY-3.0 (Attribution Required)** — Credit *"GothicVania Church Pack by Ansimuz (Luis Zuno)"* in `CREDITS.md` and in-game Credits. | `assets/tilesets/church/`, `assets/backgrounds/church/`, `assets/enemies/church/`, `assets/audio/church_sfx/` |
| **GothicVania Cemetery** | Ansimuz (Luis Zuno) | **CC0 1.0 Universal (Public Domain)** | `assets/tilesets/cemetery_town/`, `assets/backgrounds/cemetery/`, `assets/enemies/cemetery/`, `assets/props/cemetery/` |
| **GothicVania Town** | Ansimuz (Luis Zuno) | **CC0 1.0 Universal (Public Domain)** | `assets/tilesets/cemetery_town/`, `assets/backgrounds/town/`, `assets/props/town/`, `assets/enemies/town/` |
| **GothicVania Swamp** | Ansimuz (Luis Zuno) | **Free for Commercial Use & Edits Permitted** | `assets/tilesets/swamp/`, `assets/backgrounds/swamp/`, `assets/enemies/swamp/` |
| **Fantasy Knight** *(Hero)* | aamatniekss | **Free for Commercial Use** (credit optional). **Restrictions:** Do **NOT** redistribute/resell standalone sprite files and do **NOT** use for AI/ML training. | `assets/characters/fantasy_knight/` |
| **Undead Executioner** *(Boss)* | DarkPixel-Kronovi | **Free for Commercial Use, Editable** (credit optional). | `assets/enemies/executioner/` |
| **Tiny RPG – Dark Dwellers GUI** | Tiny RPG / Creator | **Commercial/Project Use per Pack License** — Verify bundled license file when dropping into folder. | `assets/ui/dark_dwellers/` |
| **Tiny RPG – Font Kit III** | Tiny RPG / Creator | **Commercial/Project Use per Pack License** — Verify bundled license file when dropping into folder. | `assets/fonts/font_kit_3/` |
| **Gotfridus** *(Gothic Pixel Font)* | Pack Author | **Open / Free Font License** — Verify bundled font license when dropping into folder. | `assets/fonts/gotfridus/` |
| **Halloween: 119 Pixel Art Props** | Pack Author | **CC0 1.0 Universal (Public Domain)** | `assets/props/halloween_119/` |
| **Halloween UI Sounds** | Audio Pack Author | **Royalty-Free / Pack License** — Verify bundled license file when dropping into folder. | `assets/audio/halloween_ui/` |

---

## 3. Active Fallback Visual Assets (CC0 1.0 Public Domain)

| Pack | Author / Source | License | Location |
|------|-----------------|---------|----------|
| **Platformer Pack Redux** (Base Geometry, Spritesheets, HUD, Items) | Kenney (www.kenney.nl) | CC0 1.0 | `assets/art/` & `assets/packs/kenney_platformer_pack_redux/` |
| **Platformer Pack Medieval** (Castle/Crypt Tiles & Props) | Kenney (www.kenney.nl) | CC0 1.0 | `assets/art/tiles/medieval_tilesheet.png`, `assets/packs/kenney_medieval/` |
| **1-Bit Pack** (Gothic Characters, Monsters, Weapons, Relics, Braziers, Altars, NPCs) | Kenney (www.kenney.nl) | CC0 1.0 | `assets/art/props/dungeon_1bit_colored.png`, `assets/packs/kenney_1bit_pack/` |
| **1-Bit Platformer Pack** (Monochrome Silhouette Tiles) | Kenney (www.kenney.nl) | CC0 1.0 | `assets/art/tiles/monochrome_1bit_packed.png`, `assets/packs/kenney_1bit/` |
| **Platformer Art: Pixel Redux** (Optional Swap Pack) | Kenney (www.kenney.nl) | CC0 1.0 | `assets/packs/kenney_pixel_redux/` |
| **Kenney Mini Square Font** | Kenney (www.kenney.nl) | CC0 1.0 | `assets/art/ui/kenney_mini_square.ttf` |

---

## 4. Active Fallback Audio Assets (CC0 1.0 Public Domain)

### Sound Effects (`assets/audio/sfx/`)
| File | Source Pack | Author | License |
|------|-------------|--------|---------|
| `stone_step.ogg` (`footstep05.ogg`) | RPG Audio | Kenney | CC0 1.0 |
| `oil_refill.ogg` (`cloth1.ogg`) | RPG Audio | Kenney | CC0 1.0 |
| `shrine_light.ogg` (`metalClick.ogg`) | RPG Audio | Kenney | CC0 1.0 |
| `iron_gate.ogg` (`doorOpen_1.ogg`) | RPG Audio | Kenney | CC0 1.0 |
| `flintlock_dry.ogg` (`handleSmallLeather2.ogg`) | RPG Audio | Kenney | CC0 1.0 |
| `flintlock.ogg` (`impactMining_004.ogg`) | Impact Sounds | Kenney | CC0 1.0 |
| `heavy_land.ogg` (`impactWood_heavy_001.ogg`) | Impact Sounds | Kenney | CC0 1.0 |
| `crate_break.ogg` (`impactWood_medium_002.ogg`) | Impact Sounds | Kenney | CC0 1.0 |
| `heartbeat.ogg` (`impactSoft_heavy_002.ogg`) | Impact Sounds | Kenney | CC0 1.0 |
| `whisper_hit.ogg` (`impactPunch_heavy_000.ogg`) | Impact Sounds | Kenney | CC0 1.0 |
| `enemy_hit.ogg`, `enemy_destroy.ogg`, `boss_hit.ogg` | Impact Sounds | Kenney | CC0 1.0 |
| `boss_defeat.ogg`, `jump.ogg`, `shoot.ogg`, `coin_pickup.ogg`, `powerup.ogg`, `checkpoint.ogg`, `player_hurt.ogg` | Digital Audio | Kenney | CC0 1.0 |
| `ui_click.ogg`, `ui_confirm.ogg`, `ui_back.ogg`, `ui_pause.ogg` | Interface Sounds | Kenney | CC0 1.0 |

### Jingles (`assets/audio/jingles/`)
| File | Source Pack | Author | License |
|------|-------------|--------|---------|
| `level_clear.ogg`, `game_over.ogg`, `victory.ogg` (`jingles_NES03/08/12.ogg`) | Music Jingles | Kenney | CC0 1.0 |

### Background Music (`assets/audio/music/`)
All music tracks below are sourced from the CC0 OpenGameArt archive (`zuujis-cc0/opengameart-music`).

| File | Original Track | Source | License |
|------|----------------|--------|---------|
| `gothic_title.ogg` | `Dark Forest Waltz - Demo.ogg` | OpenGameArt (10-track-modern-chiptune-demo) | CC0 1.0 |
| `gothic_ruins.ogg` | `select_forest_bpm85_0.ogg` | OpenGameArt (8bit-action-stage-select) | CC0 1.0 |
| `gothic_crypt.ogg` | `select_underground_bpm80_0.ogg` | OpenGameArt (8bit-action-stage-select) | CC0 1.0 |
| `gothic_chapel.ogg` | `select_castle_bpm95_0.ogg` | OpenGameArt (8bit-action-stage-select) | CC0 1.0 |
| `level_03_boss.ogg` | `8bit_action_final_boss_battle_bpm185_0.ogg` | OpenGameArt (8bit-action-final-boss-battle) | CC0 1.0 |
| `victory_theme.ogg` | `8bit_action_ending_bpm112_0.ogg` | OpenGameArt (8bit-action-ending) | CC0 1.0 |
