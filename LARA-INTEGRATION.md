# Lara in Casey’s Room

Lara is an independent desktop-pet module in `assets/apps/lara-pet.js` and `lara-pet.css`. `lara-manifest.json` retains Pollux’s v3 orthographic-view data, with local hashed artwork URLs. No main HTML file is changed, including `CASEY'S ROOM MAIN.html`. The only existing runtime edit is the small additive registration in `assets/runtime/asset-loader.js`; it loads the module only in the top-level Casey desktop after DOM readiness.

The program has its own desktop icon, Start entry, task button, overlay, pie menu and `caseysRoomLara:v1` storage key. Its listeners and CSS are scoped to its own elements. Casey’s window positions are read from `.win`, `.aim-window`, `[data-lara-surface]` and visible dialog frames; the module does not change other programs’ code, window positions or save data. The overlay is transparent and ignores pointer events except for the current sprite’s alpha silhouette and menu buttons.

## Artwork and installation

Use **`lara-pet-v3-full.zip`**. Each move has `views` and a `default_view`. The supplied pale blue-grey outfit is unchanged. Display scale stays **0.65**, 30% larger than the initial 0.5 preview.

Artwork stays under the ignored `assets/lara/` folder. The public kit contains code and metadata; its installer imports the 144 referenced PNG/MP3 files from Pollux’s local ZIP, validating every checksum. Existing local media and manifest records are retained. The repository shared manifest registers the module without publishing the game media.

For development, run `python tools/lara-pet/prepare.py <extracted-v3-folder>`, then `python tools/lara-pet/build.py`. Existing PCs extract **Caseys-Room-Lara-v3.zip** into their Casey folder, run **Update Lara to v3.cmd**, select **lara-pet-v3-full.zip**, then reload Casey. The same installer also supports first-time installation. Known v2 Lara code is upgraded; unknown local Lara edits are refused. No helper restart or HTML replacement is needed. The Windows picker extracts only named media entries using .NET ZIP support. An extracted pack folder is accepted for development/testing.

## Animation and edge placement

A single accumulator runs the manifest at 15 fps. Parts retain their first-frame offsets, per-frame root motion, one-shot/loop behavior, end displacement and sound events. Air parts use the supplied game-frame gravity and horizontal physics; falling selects the first crossed visible surface or taskbar floor. Images are loaded on demand, with idle/walk pinned and a bounded decoded-image cache.

Grounded poses use the selected view’s `anchor_px`, the standing sole plane. Side views face right: logical facing +1 is unmirrored, -1 mirrors the sheet and dx. Front and back views stay unmirrored. Apply `[dx,dy]` root-motion pairs, with dy unchanged by facing. Air physics uses the selected view’s direction map. Screen-left/right moves use their front/back defaults and retain the named direction regardless of the previous walking heading.

Held poses map the selected back view’s `gripAnchor.per_frame` to the grabbed world coordinate. A steady hang uses **[78.4, 12.9]** from the v3 metadata. The ledge is the outer frame’s `getBoundingClientRect().top`, converted to Casey desktop coordinates; Lara draws in front. Every grab plays all 17 frames and its listed cues.

Handstand, pull-up and ladder-top align frame 0’s grip, then hold the sprite top-left fixed for the complete baked climb. They do not relock later hand positions or add the end displacement. At completion, `standOnLedge.feet_from_ledge` places front-view idle relative to the grabbed edge. Moving windows translate the fixed origin too. Ladder loops use the supplied per-frame vertical motion and wall-contact line; mount end displacement applies once. Reaching the top starts grab, hang, then the full pull-up. No ladder graphic is added.

Standing/hanging Lara follows a supported window’s movement. Hidden/closed windows release her into the side-view fall/landing sequence. Navigation requested during a fall or pull-up is queued until she is grounded, so it cannot cancel a landing or reverse the intended facing. Window edges with insufficient headroom can be hung from; the user can move the window down before pulling up.

## Controls and lifecycle

Click: hop reaction when idle. Right-click: pie menu with movement, acrobatics, floor, climbing and pistols categories, plus Mute, Pause and Close. Drag: raise hands under the cursor; drop near a window top to hang, elsewhere to fall. Up from a hang performs the handstand, Left/Right shimmy, Down drops. Double-click unoccupied desktop space to navigate, or a window top to approach/climb/pull up. The task button hides/reopens the pet. Sounds use manifest frame events at low volume and honor Mute; Close and hidden browser tabs stop the pet’s sounds. Reduced motion disables autonomous wandering while retaining explicitly requested moves.

## Validation

`tools/lara-pet/test-installer.py <extracted-v3-pack>` checks fresh install; add `--upgrade` for existing v2. Both check all HTML/private/other-app preservation, append-only loader integration, manifest merging, media hashes, payload refusal, rollback, idempotence and refusal of unknown local Lara code. `test-interactions.py`, `test-anchors.py`, `test-climb.py`, `test-directions.py` and `test-sheets.py` use Casey’s actual public asset server and accept `--report-dir`. They check all 120 sheets, actual window interactions, measured grip placement, fixed-origin pull-ups and final feet offsets, view-aware directions for both headings, vector ladder travel, the crawl/pickup floor plane, and frame-timed cues. Empty source sound lists stay silent. Pistol draw fires its cue at frame 5, every firing loop at frame 0, and holster at frame 8. Pickup plays the supplied aha at frame 15; handstand/pull-up use climb at 7, ladder-top at 11.

## Selective pistol sound update

Existing v3 installs use `previews/Caseys-Room-Lara-Pistol-Sounds.zip`, run **Apply Lara Pistol Sounds.cmd**, select **lara-pistol-sounds-handoff.zip** (or the original full v3 pack), then reload Casey. The installer patches only the nine pistol `sounds` arrays in the actual installed manifest, imports three checksum-verified MP3s and merges only their media records. Other local metadata and all JS/CSS/HTML remain intact. It backs up changed files, rolls back failed writes, is idempotent, and preserves conflicting custom pistol cues for reconciliation. The existing frame player already emits a cue each time the five-frame firing loop wraps; no runtime behavior change was needed.

`tools/lara-pistol-sounds/prepare.py <handoff.zip>` applies the three cues to the canonical manifest and local media catalog without adopting unrelated data from the handoff manifest. Run after the base v3 importer if rebuilding from original source. `build.py` creates the small code-only patch kit. `test-installer.py` tests preservation and failure paths; `test-sounds.py --report-dir <dir>` tests frame cues, repeated shots, volume, mute, real MP3 decoding and unchanged pickup in all three views against the actual app player.
