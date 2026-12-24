# Wicked Iron (Unfinished WIP)

A dark-gothic 2D survival platformer built in **Godot 4.8** (`gl_compatibility`), inspired by *Darkest Dungeon* and *Fear & Hunger*, transformed from the MIT-licensed [Godot Foundation Platformer 2D Demo](GODOT_DEMO_REPO_README.md).

> **Keep your torch burning or be consumed by Dread.**

---

## Core Systems & Atmosphere

- **2D Gothic Atmosphere Pipeline:** Warm-charcoal `CanvasModulate` darkness per biome, flickering amber `PointLight2D` torch & flintlock muzzle illumination, terrain `LightOccluder2D` shadow casting, and a `gl_compatibility`-safe post-processing shader ([gothic_atmosphere.gdshader](assets/shaders/gothic_atmosphere.gdshader)) adding warm sepia/parchment grading, film grain, and Mind-driven vignette.
- **Tight Survival Platformer Controls:** Slopes, coyote time, jump buffering, variable jump height, grounded **Roll** vs. single mid-air **Dash** with i-frames, 3-hit **Iron Cleaver** combo (3rd hit heavy cleave + parry deflect on enemy occult bolts), limited-ammo firearms (**Flintlock**, **Heavy Crossbow**, **Blunderbuss**), and brief hitstop/screen shake.
- **Body, Mind / Torchlight & Checkpoints:** Torch Oil refills Mind and flares torchlight; dropping below `26%` triggers **Affliction** (`DREAD` / `PARANOID` / `FRACTURED`), tightening screen vignette and causing periodic darkness damage at `0%`. Lantern Shrines restore Torchlight, top up ammo, and provide Mercy Kindling (`+1 Body`) when at 1 HP. **Blood Altars** let you sacrifice 1 Body for full Torchlight and +4 Shot.
- **3 Playable Archetypes (`CharacterData`):** *Witch Hunter*, *Shrouded Zealot*, and *Oathbreaker*, each with distinct stats and sprites.

---

## 3-Level Biome Campaign

1. **Level 1 — Ruined Town & Cemetery (`scenes/levels/level_01.tscn`):** Slopes, Haunted Town Lore NPCs (*Hollow Bell-Ringer*, *The Ash-Widow*), Cemetery Skeletons, Ironclad Templar, crumbling ledges, 3 stone inscriptions.
2. **Level 2 — Sunken Dark Swamp (`scenes/levels/level_02.tscn`):** Tighter darkness, pouncing *Swamp Spiders*, sludge-throwing *Swamp Things*, torch-draining *Swamp Ghosts*, Cultist Acolytes, Blood Altar & Iron Gate puzzle, pendulum blade traps.
3. **Level 3 — The Abyssal Chapel (`scenes/levels/level_03.tscn`):** Gauntlet of *Burning Ghouls* (cinder death-burst), blinking *Skeleton Wizards*, diving *Fallen Angels*, culminating in a 2-phase **The Undead Executioner** boss battle behind a locked Sanctuary Gate.

---

## Controls

| Action | Keys / Mouse |
|---|---|
| Move | `A` / `D` or `Left` / `Right` (stick / D-pad) |
| Jump (Variable, buffered, coyote time) | `Space` / `W` / `Up` / Pad `A` |
| Up / Down | `W` / `S` or `Up` / `Down` (stick / D-pad) |
| Drop Through One-Way Ledge | Hold `Down` + Jump |
| Roll (Floor) / Air Dash (i-frames) | `Shift` / `C` / Pad `B` |
| Iron Cleaver 3-Hit Combo & Parry Deflect | `J` / `K` / Left Mouse / Pad `X` |
| Up-Slash / Air Down-Thrust (Pogo) | Hold `Up` + Cleave / Hold `Down` + Cleave in mid-air |
| Flintlock Shot (Aim Up / Down) | `U` / `L` / Right Mouse / Pad `Y` |
| Flask Heal (2 charges, refilled at shrines) | `F` / `R` / Pad `LB` |
| Cycle Weapon | `Q` / Pad `R3` |
| Talk / Pull Lever / Blood Altar | `E` / Pad `RB` |
| Pause / Fullscreen | `Esc` / Pad `Start` / `F11` or `Alt+Enter` |

---

## Drop-In Asset Pipeline (`AssetBridge`)

Phase 1–3 currently run out of the box on decoupled **CC0 1.0 Kenney & OpenGameArt** assets while enforcing global `Nearest` pixel filtering. External dark-gothic packs can be dropped into pre-created folders under `assets/` (documented in [ASSET_GUIDE.md](ASSET_GUIDE.md)) and are picked up dynamically by [asset_bridge.gd](scripts/autoload/asset_bridge.gd) without breaking hitboxes or scene references.

---

## Running in Godot

1. Open [project.godot](project.godot) in **Godot 4.8**.
2. Wait for initial asset import, then press **F5** to launch from [title_screen.tscn](scenes/ui/title_screen.tscn).

---

## Licenses & Credits

- **Base Engine & Demo Code:** MIT License ([LICENSE.md](LICENSE.md)) — *Original Godot 2D Platformer Demo music reference: "Pompy" by Hubert Lamontagne / madbr ([GODOT_DEMO_REPO_README.md](GODOT_DEMO_REPO_README.md)).*
- **Full Asset & License Registry:** See [CREDITS.md](CREDITS.md) (explicitly tracks **GothicVania Church Pack** CC-BY-3.0 attribution, **Fantasy Knight** no-standalone-resale/no-AI-training terms, and all CC0 assets).
