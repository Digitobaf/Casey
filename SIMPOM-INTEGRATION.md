# SimPom in Casey's Room

Current integration uses the approved original-game v17 UI, including native console pixels, C mode markers, equal 100px attached Buy/Build bands, catalog side arrows and settings border insets. The widget is transparent. The supplied tomato uses the existing 32×32 desktop icon image box. The object stage remains 300px wide and is offset 40px right. The console has no left inset and can sit flush against the screen edge. Its closed visible bounds are 340px wide; the open dock extends to 641px. It only scales down if the full widget cannot fit the desktop.

## Sources and boundaries

- `Caseys-Room-with-Mood-Ring.html`: the supplied current installed HTML, including its newer Fridge Poetry edit, plus the isolated `BEGIN CASEY SIMPOM PROGRAM v1` block. `tools/simpom-casey/desktop-program.html` is the matching installer insertion block; keep them identical.
- `assets/apps/simpom/`: integrated HTML, code, stylesheet and immutable media. The app runs in a same-origin iframe through Casey's existing `/assets/` route. `casey-widget.css` removes the standalone page background/margins. `casey-widget.js` reports visible bounds so the empty area above the dock does not intercept desktop clicks.
- The integrated `player.js` uses host visibility only to skip hidden drawing. Object sounds, sound-sequence timing and catalog music continue while minimized or in another browser tab; the wall-clock timer continues. Standalone sources under `previews/simpom/` remain independent.
- `aim-local/asset-server.mjs` adds only CSS and FLAC MIME entries. Its traversal, symlink, range, cache and method checks are retained. No `server.mjs`, chat code or profile changes.
- `assets/manifest.json` retains existing Casey media and app entries and adds 2,697 immutable SimPom media entries plus one supplied tomato. TamaScape is byte-identical to the supplied file. Future code packages include all integrated runtime files via `SIMPOM_CODE` in `tools/build-caseys-room.py`.

## Window and persistence

Double-click the desktop icon to open. Drag unoccupied console artwork to move it. Taskbar click minimizes/restores; right-click the widget or taskbar button for Minimize/Close. A clipped host bounds the interactive area without adding window chrome. Position uses `caseysSimPom:window:v1`; timer preferences keep `sims-pomodoro-mockup:v3`. The integrated app uses Casey's existing localhost origin; a standalone file-origin preference store is separate.

Minimizing retains the timer deadline and playing audio. Switching browser tabs also keeps audio going. Restoring preserves the current audio element and playback position. Closing saves a paused timer, stops audio, releases local music resources and destroys the iframe. Music files are not copied or uploaded. The local helper now remembers the chosen folder path and restores its playlist on reopen. Unrelated localStorage/IndexedDB and other apps are untouched.

## Delivery and validation

Deliver `previews/Caseys-Room-SimPom-Integration.zip`, built with `python tools/simpom-casey/build.py`. It contains matching runtime code, a small insertion block, an installer, media checksums and the new tomato. It reuses the existing standalone media locally; do not deliver the general whole-media Casey update ZIP for this integration.

Close Start AIM, extract into the existing Casey folder, run `Apply SimPom to Casey.cmd`, choose the existing standalone SimPom.html, wait for Done, restart Start AIM and reload the usual Firefox origin. Installer validates all payload/source media before replacing code, merges the actual installed manifest, inserts into the actual installed HTML, selectively adds CSS/FLAC support and creates backups. Unknown runtime conflicts stop; failed code copying restores prior code; repeat installs are safe. Private files and the standalone app are retained.

`tools/simpom-casey/test-integration.py` runs the actual public asset handler and checks desktop/taskbar behavior, transparency, original dock geometry, click-through area, local music continuation, timer continuity, dragging, close/reopen, storage, screen bounds, CSS/FLAC responses and traversal protection. `test-installer.py` checks corruption, unknown newer code, preservation of unrelated newer HTML edits, rollback, backups, private sentinel files and idempotence. Reports are under `previews/simpom-casey/VERIFICATION.json`.

## Console placement and next-track update

`Apply SimPom Console Update.cmd` selectively patches the current host startup line, visibility bounds, host CSS and local music module. It retains newer unrelated HTML edits and every existing media-manifest entry, including Pollux’s reported moonlit-bedroom OGG. It never writes TamaScape or object/player code. The original large fast-forward art is replaced at runtime with an accessible next-track button using the same native sprite. It advances the chosen Build/Buy music playlist by mouse or keyboard, preserves shuffle/no immediate repeats and does not reset the timer. It is disabled in Live and without playable folder music.

The new sprite offset is CSS only; source pixels, canvas size and native size caps do not change. The host measures the object and console as separate boxes, and requests a fresh measurement on load so reopening at the edge remains flush.

## Native reset button

The smaller fast-forward arrow at native (123,134), 20×15px, now invokes the existing `data-action=reset` path through a real button created by `game-panel-controls.js`. It restores the active phase to its configured duration and pauses, preserving phase/cycle preferences and completion count. The larger arrow retains next-music-track behavior. `Apply SimPom Reset Button.cmd` patches only the installed control helper and host CSS; no player code, main HTML, manifest or Tama files are written.

## Remembered music folder

The latest local helper remembers the selected music directory in private `aim-local/.aim-runtime/simpom-music.json`. Only `{version:1,folder:<absolute path>}` is stored. Do not distribute this file or the rest of `.aim-runtime`. Music remains in its original folder; none is copied into assets, browser storage or delivery packages. The existing Windows Music button now opens a native folder picker through Casey’s helper, once per folder choice.

`aim-local/simpom-music.mjs` serves authenticated same-origin library/folder requests and streams only opaque-ID audio entries inside the selected directory. It supports ranges and all existing music formats; symlink escapes and arbitrary file paths are rejected. `server.mjs` has three small integration insertions. The original asset routes, session/origin restrictions and chat implementation are retained. `tools/build-caseys-room.py` includes the new runtime module for future packages.

The integrated catalog music module automatically restores the folder on widget reopen, page reload and helper restart, retains the shuffled next-track behavior and respects mode, Sound, music-enabled and volume settings; visibility no longer silences it. Browser autoplay restrictions can still require one Music click to start playback; no folder reselection is needed. The older file-input path remains a session-only fallback outside the authenticated Casey helper.

Install `Caseys-Room-SimPom-Remember-Music.zip`: close Start AIM, extract into the permanent folder, run `Apply SimPom Remember Music.cmd`, restart Start AIM and reload Firefox, then choose the folder once in Build. The selective installer backs up code, preserves newer unrelated server edits and private state, refuses unknown playlist code, and rolls back failed writes. It does not touch Tama, main HTML, shared manifest, player/object logic or console controls.

## Background audio and Strangled Ebullience wall

`Apply SimPom Background Audio.cmd` selectively patches the installed player and catalog-music code and only object `384c487b` in the object/behavior data. It installs the supplied bubbles MP3 unchanged under a new hashed path and merges one manifest record. The wall loops this sound during its running Live timer, with normal pause, reset, mode, volume and object-switch behavior. Porcina and all other objects retain their data.

Hidden visuals are skipped while the sequence clock continues to process current sound transitions. Active media and playlist end handlers are independent of host/document visibility. Restoring does not replay or duplicate audio. Closing still stops audio and destroys the iframe; no helper restart or folder reselection is needed. The main HTML, window host, standalone preview, other apps, helper, profiles and private remembered-folder state are not changed.

The dedicated installer backs up changed files, preserves newer unrelated local edits and manifest records, rejects unknown layouts/corrupt payloads before mutation, rolls back failed writes and is idempotent. `tools/simpom-background-audio/` contains the installer and lifecycle/media regression checks.

The wall loop was subsequently replaced with the user’s 11.5-second `squeak-clip-loop.wav`. `Replace SimPom Wall Loop.cmd` patches only that object’s sound definition and merges one hashed WAV record; it retains the prior background-audio behavior and all animation code.

## Live Mode trim correction

The integrated host stylesheet hides `.sp-panel::after` only under `data-mode="live"`. That native LivePatch contains the white curve and silver catalog end piece; hiding it reveals the original UniversalBack teal edge. Buy and Build Mode overlays, connectors and controls are unchanged, as are standalone previews.

Deliver `previews/Caseys-Room-SimPom-Live-Trim-Fix.zip`: extract inside the existing Casey folder, run **Fix SimPom Live Mode Trim.cmd**, then press Ctrl+F5 in the whole Casey page and reopen SimPom. The installer appends one CSS rule to the actual installed `casey-widget.css`, retaining every previous byte and backing it up. It finds the installed parent folder or known Documents location, handles CRLF/BOM, is idempotent, verifies written bytes and restores failed writes. No media, manifest, HTML, player/audio/timer logic, saved preferences, shared files, Lara or other apps change. Actual in-Casey captures confirm the clean Live edge and pixel-identical Buy/Build consoles; mode switching, minimize/restore and timer preferences were checked. Installer and browser results are in `tools/simpom-live-trim/VERIFICATION.json`.
