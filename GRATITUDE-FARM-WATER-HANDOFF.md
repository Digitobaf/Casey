# Gratitude Farm: Pollux water animation retained

The accepted water-animation baseline was the exact `farm.js` from the supplied **Gratitude-Farm-Water-Animation.zip**:

- Path: `assets/apps/gratitude-farm/farm.js`
- Size: 114,672 bytes
- SHA-256: `42e426732ca17b79a41bb539d6103eef9b11405b7b55ae90ce1e40e894e4a29f`

The current farm adds the diary delete shortcut on top of that baseline; the water block remains unchanged. All three title-heart corrections remain. Pollux's only additions are the marked `POLLUX WATER ANIMATION v4` block and its `water();` call in the hot-spring draw step. Source/build inputs now retain the same additions; rebuilding must not discard them. The pool and river animate behind the existing characters/steam. Existing audio, journal keys, farm interactions, other apps and media are unchanged.

If this supplied file is already installed on the PC, **no further installation or download is needed**. Future edits should start from this version or the newer actual installed file.

The small repository update archive includes only farm.js, its manifest record, selective merge hunks and this note. For a known older farm.js with SHA-256 `ad64a46b98c12948b56612349e3b1b25080c8c2c5a5a1eb75d139fda1966bd79`, back up the installed file and manifest before replacing farm.js. If there are newer local edits, merge only `updates/gratitude-farm-water-v4/patches.json` instead. Update only farm.js's record in the installed manifest, recalculating its checksum when merging local edits; keep every other record and all metadata. Do not replace the whole installed manifest. Reload the whole Casey page with Ctrl+F5, keeping the current launcher, browser profile and localhost origin. No new assets are needed.

Verification: exact script comparison; first visible title bar has the unclipped heart while animal loading is blocked; 16 distinct pool and river layers across 16 sampled times; every recoloured pixel passes the existing water-colour mask; opaque pixel colours; no journal/storage changes or browser exceptions.
