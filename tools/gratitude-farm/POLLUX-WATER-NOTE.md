# Gratitude Farm: hot spring water animation (Pollux)

Built on top of Codex's title-bar edit of farm.js (sha ad64a46b...). All three title-bar changes are kept.

## Changed files
- `assets/apps/gratitude-farm/farm.js` (107,933 -> 114,672 bytes, sha256 42e426732ca17b79a41bb539d6103eef9b11405b7b55ae90ce1e40e894e4a29f)
  - New self-contained block marked `POLLUX WATER ANIMATION v4 — begin/end`, inside the hot spring section, just before `window.FarmSpring=...`.
  - One added call, `water();`, in the hot spring draw step, after the background and before the steam.
  - Adds a read-only `window.FarmWater.status()` for debugging.
- `assets/manifest.json`: only the farm.js entry changed (bytes and sha256). All other entries are untouched.

## What it does
- River: thin broken ripple lines along the current that ease in and out in place (5 shades, sine easing), plus about a quarter dark troughs and in-place glints. The texture drifts downstream 1 px at a time (~3.75 px/s). Redrawn every frame, using continuous time.
- Pool: slow light and dark patches, rings under the three steam vents, and rings around Pete while he soaks. Updates at 8 fps.
- Only water-coloured pixels inside the existing pool and river outlines are recoloured, using solid colours with no alpha blending. Rocks, fence, grass, Pete, steam and the clock box are never painted over.
- Cost is about 0.27 ms per frame.

## Not changed
Saves (`hmGratitudeFarmJournal.v1`), audio, sprites and media, data.json, host js/css, icon.json, the loader, MAIN.html and other apps. No new assets.

Note: re-running the farm installer would restore a farm.js without the water block.
