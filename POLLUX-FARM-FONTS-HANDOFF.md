# Pollux: exact Casey asset transfer

Use app code and inventory from the same repository revision as this handoff. Merge into the actual currently installed Casey folder. This is a transfer inventory and code handoff; original game and font binaries are not inside this list ZIP.

## Transfer exactly these files

1. **7 new app files:**

- `assets/apps/gratitude-farm-host.js`
- `assets/apps/gratitude-farm-host.css`
- `assets/apps/gratitude-farm/farm.js`
- `assets/apps/gratitude-farm/data.json`
- `assets/apps/gratitude-farm/farm.css`
- `assets/apps/gratitude-farm/Gratitude-Farm.html`
- `assets/apps/gratitude-farm/icon.json`

2. **144 farm media files**, retaining their exact checksum filenames under `assets/gratitude-farm/`. Every destination, byte count, SHA-256 and available original-source hint is in `pollux-transfer.json` and the spreadsheet-friendly `pollux-transfer.csv`. Transfer every listed file; the current loader expects this complete set.
3. **2 original font files**, copied unchanged to these destinations:

- `TheScore.woff2` → `assets/corkboard/fonts/6107b152db2d653b2116fa1f.woff2`
- `SilenceBear.woff2` → `assets/corkboard/fonts/049e63527112ed68c13c9bd8.woff2`

The complete inventory is **153 files / 76,082,418 bytes**. Those are app code and assets, separate from the following five selective merges.

## Merge these code changes

- Append `tools/gratitude-farm/casey/loader.js` to the installed `assets/runtime/asset-loader.js` once.
- Add the `.bin` MIME entry to the installed `aim-local/asset-server.mjs`.
- Apply only the note-font JS/CSS hunks from `updates/corkboard-fonts-v1/patches.json`. Keep all unrelated Cork Board changes and the TV breathing block.
- Merge the 153 inventory records into the existing `assets/manifest.json` by destination path, using only `path`, `bytes`, `sha256` and `mime` from each record. `group` and `source` are handoff notes. Keep existing manifest metadata and other assets.

Keep the main Casey HTML, Lara, SimPom, profiles, browser data and original standalone farm. Use the existing launcher, Firefox profile and `http://127.0.0.1:43187/`. Restart the existing launcher after the MIME change. The installer in `Caseys-Room-Gratitude-Farm-Integration.zip` performs these checks, backups and merges; it does not contain the original media.

## Where to obtain the farm assets

If `assets/gratitude-farm/` is already prepared, the inventory is the exact transfer list. Otherwise, use the integration importer to extract matching media locally from the original **Gratitude-Farm.html** or **Gratitude-Farm-Outdoor-Mockup.html** and the owner's gfarm ZIPs. The desktop cow head now uses an existing calm cow sprite; it needs no separate UI atlas. Generated spring/heart artwork is already included in the integration kit.

The current source-program checksum is `8478790970f00fbba4478c9dc85df5fa6b336222a80baaa717fab1d44c73f201`. A current complete farm HTML supplies all game media. The earlier verified installer test also provided `gfarm_part3_ui.zip`. Older HTML versions may need matching files from the original packs or loose inputs below. The importer verifies every required checksum and reports missing inputs before changing that step's app files.

Original packs to keep available when using older source HTML:

- `gfarm_part1_sprites.zip`
- `gfarm_part2_sound_title.zip`
- `gfarm_part3_ui.zip`
- `gfarm_part4_animals.zip`
- `gfarm_pete_dog_animals.zip`
- `codex_handoff_hm_gratitude.zip`

Loose media filenames used by this build (already embedded files can be reused instead):

- `ImItpMcTDFo_2m28-3m15.mp4`
- `btn_feeding_chicken_short.mp4`
- `btn_gameplay_ImItpMcTDFo_640x480.mp4`
- `btn_title_640x480.mp4`
- `footstep_single.wav`
- `footsteps_run_loop.wav`
- `footsteps_walk_loop.wav`
- `jump.wav`
- `loop2.mp3`
- `vidssave.com Harvest Moon Back to Nature Spring Theme Song 128KBPS.mp3`
- `watering_crops.wav`

The rejected dog-pickup reference video and `loop_clean.mp3` are not required. `loop2.mp3` is the current hot-spring loop. Dog visits are heart-only; the three logged joys still lead to the diary and nighttime hot spring. The confirmation panel contains only “A joy remembered.”

For an already integrated farm, the icon correction is only the three files listed in `POLLUX-FARM-ICON-FIX.md`. Do not repeat the full integration or font transfer.

The current farm includes Pollux water animation v4 and the startup title-heart fix. See `GRATITUDE-FARM-WATER-HANDOFF.md`; retain both in later updates.

Diary deletion is now available with Delete, Enter to confirm, and Esc to cancel. Keep it alongside the water/title-heart changes; see `GRATITUDE-FARM-DELETE-DAYS.md`.

The current farm also supports immediate typing and saved-day visits between the farmhouse and hot-spring hut. See `GRATITUDE-FARM-FLOW-UPDATE.md`; retain these changes in later updates.

The farmhouse return now works with a new/unfinished draft or without the original session link. Crystal Ball is retired and archived; Automaton stays active. See `CASEY-HOUSE-AND-ARCHIVE-UPDATE.md`.
