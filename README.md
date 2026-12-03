# Pride Furniture for 1.12.2 — PREVIEW

A big furniture mod for **Minecraft 1.12.2** (Forge / Cleanroom) — and the furniture actually **works**.
Every piece is modelled in **Blockbench**, all original art. **450+ pieces** and growing. Free for everyone.

> **PREVIEW / beta.** Version 1.2.0 adds ~350 new pieces that have been play-tested, but expect bugs.
> Please **[report them here](../../issues/new?template=bug_report.md)**.

![Pride Furniture gallery](docs/images/all_furniture.png)

## New in 1.2.0 — Decocraft-style deco that *works* (95 blocks + 6 foods)
- **Blinds, roller blinds and curtains** — raise / lower, tilt the slats; stacked and side-by-side sets move
  together and roll row by row; redstone = raised. They really block light (closed 0, tilted ~6, raised full).
- **Spinning fans** (ceiling, desk, box) that blow items and mobs around.
- **Dimmable lights** — sneak-click for 100 / 75 / 50 / 25 %, or let the redstone strength set the brightness.
- **Radios, boombox and jukebox** that play music discs; **CRT TV, arcade cabinet and laptop** with GIF screens.
- **Kitchen machines** — deep fryer, popcorn machine, juicer, ice maker, waffle iron, slow cooker, stand mixer,
  chest freezer, water cooler (6 new foods).
- **Plushies** (hug one for Regeneration), **vending / gumball / claw machines**, **mailbox** (the flag goes up when
  mail arrives; it also writes a small JSON outbox file in the world folder for server web hooks).
- **Gym** — trampoline, treadmill, exercise bike, punching bag (each gives a buff).
- **Growing pots** — tomato, strawberry and flower pots you can harvest.
- **Holidays** — Christmas tree, wreath, stocking, snowman, **gift boxes that keep their contents**.
- **Medical / school / store** — IV stand, first-aid kit, **chalkboard** (writes a Book & Quill page), digital clock,
  lockers, cash register, shopping cart and more.

## Also new: batch 2 (254 pieces)
Shelves, living room, bedroom and office: beds (single to canopy, bunk and loft beds), sofas, sectionals, recliners,
dining sets, dressers, wardrobes, desks, filing cabinets, pianos (grand, upright), grandfather clock, library
shelves, chandeliers and pendant lights, patio furniture, record player, safe, trophy case, armor mannequin,
sword rack and lots more — in several woods and colours.

## Screenshots
| | |
|---|---|
| ![Showroom](docs/images/room_overview.png) | ![Blinds closed / tilted / raised](docs/images/blinds_sheet.png) |
| ![GIF screens and kitchen machines](docs/images/screens.png) | ![Gym and holidays](docs/images/gym_holidays.png) |
| ![Yard](docs/images/yard.png) | ![Grand piano](docs/images/53_piano_grand_black.png) |

## Everything from 1.0 / 1.1
- **Kitchen** — base cabinets, drawers, sink cabinets, wall cabinets, glass cabinets and pantries in 5 finishes
  (white shaker, oak, walnut, sage, navy). **Countertops are separate**: put a cabinet down, then right-click it
  with a countertop (granite, marble, butcher block, quartz, black, concrete). Cabinets are real storage and work
  with hoppers/pipes.
- **Fridges, cheap to fancy** — basic, bottom-freezer, side-by-side, retro 50s, mini, wine, glass-door drinks
  fridge, and a **smart fridge with a screen that plays GIFs** (drop your own into `config/pridefurniture/screens/`).
  Freezers turn water buckets into ice.
- **Appliances, each with its own job** — stove/oven (cooks raw food, 4 at once), microwave, toaster (bread → toast),
  coffee maker (cocoa + water → coffee: Speed + Haste), blender (fruit → smoothie), kettle (water → tea),
  dishwasher (fills bottles, washes dye out), **trash compactor** (crushes items into Trash Cubes), trash can,
  range hood with a light.
- **Bathroom** — toilet (sit, go, stand up to flush), shower (turn it on and stand in it to get clean), bathtub
  (fill it and soak to heal), vanities, mirror, medicine cabinet, towel rack, hamper, washer, dryer, scale.
- **Needs** (optional) — bladder, bowel and hygiene meters with small on-screen bars; the bathroom fixes them.
- **Living room & office** — sofas and armchairs you can sit on, glass coffee table, TV and gaming PC with GIF
  screens, bookshelf (powers enchanting), lamps that light up, fireplace, rug, plants, wall clock, **desk globe**
  (spin it!), computer desk, office chair, **fish tank**.
- **Gloss Tiles (new, experimental)** — glossy floor tiles in all 16 dye colours that show a mirror image of you and
  of mobs, dropped items and arrows standing on them, **no shaders needed** (stencil mask + mirrored entity pass +
  glaze). Craft 8 from 4 plain quartz blocks, 4 glass panes and a dye. Options in the mod config: `glossReflections`
  (on/off), `glossStrength` (0 = plain tile, 1 = perfect mirror), `glossRange` (how far away tiles still reflect; they
  fade out over the last third) and `glossPlayerOnly` (performance mode: only you are reflected). `/pfgloss <0-3>`
  (op) shows debug views of the reflection mask. The reflection is still new and has not been checked in every
  setup yet; please report anything that looks wrong.
- **Spiral staircases** (oak, walnut, wrought iron, white & gold) — walkable steps; stack them and each block turns
  to continue the spiral.
- **Furniture Workbench** — every piece is made here, in a catalog with tabs, search, a 3D preview and
  have/need ingredient counts.

## Download
See **[Releases](../../releases)**. Drop the jar into a 1.12.2 Forge or Cleanroom `mods/` folder.

## How it's made
Each model is described as a list of boxes (`tools/specs.py`), built and painted in Blockbench by a small helper,
and exported straight into the mod. Code is MIT — see `LICENSE`.

## Requirements
- Minecraft **1.12.2** with **Forge 14.23.5.2860+** or **[Cleanroom](https://github.com/CleanroomMC/Cleanroom)**
- Standalone. Big packs: it adds many block ids, so use RoughlyEnoughIDs / JustEnoughIDs.

## Known issues
- Not yet tested on a dedicated multiplayer server.
- Gloss Tiles reflections are still experimental.
- Many new block ids (batch 2 + batch 3 together are ~350 blocks).

## Please report bugs!
Found something broken? **[Open an issue](../../issues/new?template=bug_report.md)** with your `logs/latest.log`
and mod list. Every report helps.

## Credits & license
- All code, models and textures are our own — **MIT** (see `LICENSE`). Ideas for batch 3 were inspired by what
  people love in Decocraft; no Decocraft code or art is used.
- Made with AI (Claude Opus 5.5), directed by Josie. Built with [Claude Code](https://claude.com/claude-code) and
  [Blockbench](https://www.blockbench.net).
