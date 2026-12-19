# Current Casey integration (v17 UI)

The approved original-game UI now also runs as a transparent Casey widget. Its integrated runtime is `assets/apps/simpom/`, with host-only CSS/bridge files and audio visibility hooks. The latest supplied Casey HTML includes the desktop/taskbar integration block. The original standalone app under `previews/simpom/` remains independent. See `SIMPOM-INTEGRATION.md` and `previews/simpom-casey/VERIFICATION.json`. The supplied tomato desktop icon is selected; no icon remains pending.

The notes below describe the earlier standalone v9 release; current layout and install instructions are in `COMPACT-UI.md` and the integration handoff.

# SimPom v9 — glossy artwork UI, local music and object fixes

127 objects. Standalone widget, still separate from Casey's Room. The current UI implements the approved glossy blue/cream style with real controls over generated artwork skins. Live (people) starts/resumes; Buy (chair) opens the image catalog; Build (house) opens all settings. No separate Start button. Durations is a Build shortcut. Pause/Reset remain. The timer keeps counting in Buy/Build while object audio is suppressed.

## Install and reconcile

Use `SimPom-UI-Music-Update.zip`: extract beside the existing SimPom.html, keep assets, run Apply SimPom Update.cmd, reopen the same HTML. This kit requires the v7 media and contains only matching small runtime code plus 95 new media files: 90 lossless booth recordings, three UI art assets and two original font files extracted from the previous stylesheet. It never re-exports the old picks/audio bundle. Runtime lives under updates/simpom-v9 until the installer validates it and the installed files. It then backs up code in _simpom-backups and installs the complete matching runtime. Unknown newer player/object/behavior code stops before writes. Extra old media remains untouched. No private files, save exports, launcher, origin or storage keys change.

## Current layout

SimPom.html — DOM/script order and three functional modes.
style.css — artwork-backed responsive layout; external original fonts.
player.js — timer, selection cue, mode mixer, TV/recording playlists, views/zoom.
catalog-music.js / .css — local-folder playback and settings controls.
objects.js — source sprites, descriptions/prices and selected sound metadata.
behaviors.js — editable per-object recipes, 2x/native/stable rendering rules.
render-model.js / rendering.js — original-source compositor and fixed bodies.
motion-masks.js — compiled frame/view masks and fixed fit bounds.
upscales.js — 24 retained enhanced sets; no new object-frame AI redraws.
assets/manifest.json — current immutable media paths, bytes and SHA-256.
assets/images, audio, fonts — content-hash media, never overwritten in place.
SYNC-v9.json, VERIFICATION.json, OBJECT-NOTES.md — handoff and test results.

Always share the small changed code and only new media. The installed version is authoritative; reconcile newer local changes. Never distribute private profiles, keys, ROMs, saves or backups. Keep using the same file path/browser for this standalone app, or the same origin when served. The storage key is sims-pomodoro-mockup:v3. Reload restores a paused timer and preferences.

## Music and modes

The music folder picker is in Build. It uses the browser's local directory input and current-track File URL; no upload, data embedding, copied library, IndexedDB or stored permission. Selecting the parent Music folder filters Build/Buy subfolders. Direct/custom folders use supported MP3/OGG/WAV/M4A/AAC/FLAC/Opus files. Shuffle avoids immediate repeats. Sound/Volume affect both modes; hidden pages pause audio. Old URLs are revoked on track changes, folder replacement and closing. Reopening requires reselecting the folder. See LOCAL-MUSIC.md. Only Live plays object audio, including click effects; Buy keeps its selection cue. New picks wait for Live after purchase. Mode switching preserves the timer deadline and resumes ambience without replaying ignition effects.

## Object fixes

All four TV screens use vector contours at 4x composition resolution, avoiding enlarged pixel-mask stairs. Their bodies stay fixed; channel artwork/audio stays selected as before. XLR8R uses its native sprite capped at 2x. Fruitally Perfect reuses that motor loop. Cacophonator has 15 coherent programmes: rock and male/female pop/ballads in three intensities. Each has genre introduction, matching intro, A/B/C performance, outro and producer feedback; programmes shuffle. Clicking plays one of four jingles. 93 original sound variants are reachable; seven denied-interaction voices are excluded. New FLAC files were decoded back to exact original PCM and compared. The TV playlist still shuffles its distinct original segments. Sound specs remain data-driven. Recipe timings can be edited in behaviors.js.

Zoom/view controls work; zoom never enlarges beyond the object's fit/native cap. Default zoom is 1, so original-at-2x requests are exact. Frame fit never changes during animation. Body/animation masks need rebuilding after geometry or frame choices change, not for timing/audio-only edits. Build settings retain enhanced/sharp preferences.

## Validation

Tests use a temporary loopback server and generated music fixtures, never the user's Firefox profile. No developer tools are runtime dependencies. Current checks: test-buy-mode.py, test-local-music.py, test-ui-v9.py, test-tv-edges.py, test-food-processor.py, test-recording-variety.py and test-revisions.py under tools/simpom. They cover modes/settings, local playback/privacy, original 2x sizing, TV cabinet stability/animation in all views, coherent recording stages, real FLAC playback, all configured pose/view renders, media checksums, saved durations, selection sequencing and narrow screens. The installer is tested against exact v7 code with deliberately older CSS, repeat install, corrupted media, unknown code and rollback on a simulated copy failure.

These earlier pending items are now complete: the supplied tomato icon and v17 Casey integration.
