# Changelog

## 1.2.0 - 2026-12-03

**PREVIEW** release — about 350 new furniture pieces, all our own models.

### Added
- **Batch 3 — Decocraft-style deco that works (95 blocks + 6 foods):** blinds / roller blinds / curtains (raise, lower, tilt; sets move together; redstone = raised; real light blocking), spinning ceiling / desk / box fans that blow items and mobs, dimmable lights (sneak = 100/75/50/25 %, redstone strength = brightness), radios / boombox / jukebox that play discs, CRT TV / arcade / laptop GIF screens, deep fryer, popcorn machine, juicer, ice maker, waffle iron, slow cooker, stand mixer, chest freezer, water cooler, plushies (hug = Regeneration), vending / gumball / claw machines, mailbox with flag (+ JSON web-hook outbox in the world folder), trampoline, treadmill / exercise bike / punching bag buffs, growing tomato / strawberry / flower pots, Christmas tree and holiday deco, gift boxes that keep their contents, IV stand, first-aid kit, chalkboard (writes a Book & Quill page), digital clock.
- **Batch 2 (254 pieces):** shelves, living room, bedroom and office furniture — beds, sofas, sectionals, dining sets, dressers, wardrobes, desks, pianos, clocks, lights, patio sets and more.

### Fixed
- Living / show aquarium models failed to load.
- Turntable music kept playing after the block was broken.
- Venetian blind slats now cover the full block (no gap).

**Known issues:** not tested on a dedicated server yet; many new block ids (use REID/JEID in big packs).

**Please report bugs** in the Issues tab (attach `logs/latest.log`).

Made with AI (Claude Opus 5.5), directed by Josie.

## 1.1.0 - 2026-10-07

### Added
- **Gloss Tiles (experimental)**: glossy floor tiles in all 16 dye colours that show a mirror image of players and mobs standing on them, without shaders. The reflection uses a stencil mask plus a mirrored entity pass and a glaze layer. This feature is new and has not been fully verified in every setup yet, so please report anything that looks wrong.
  - Crafted as 8 tiles from 4 plain quartz blocks, 4 glass panes and 1 dye.
  - Config: `glossReflections` (on/off), `glossStrength` (0 = plain tile, 1 = perfect mirror, default 0.45), `glossRange` (4-64 blocks, default 24, fades out over the last third), `glossPlayerOnly` (performance mode: only you are reflected).
  - Reflects players, mobs, dropped items and projectiles. Creatures that are off-screen and tiles seen from below are skipped to save frame time.
  - `/pfgloss <0-3>` (op) debug views: normal, mirror without clipping, show the tile mask, mask without depth test.

### Fixed
- Gloss tile recipes only accept the plain quartz block (not chiseled or pillar quartz).
- Reflections no longer disappear under Celeritas (the vanilla frustum test was stale there and hid every creature).

