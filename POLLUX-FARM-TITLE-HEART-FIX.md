# Gratitude Farm: heart from the first title bar

Extract this small ZIP into the existing Casey folder, retaining its subfolders, then run **Fix Gratitude Farm Title Heart.cmd**. Press **Ctrl+F5** in the whole Casey page afterward. Keep the existing launcher, Firefox profile and localhost address.

The patch changes only three snippets in the installed `assets/apps/gratitude-farm/farm.js` and updates that file's checksum/size in the existing manifest. It prepares the existing heart before animal/video readiness and reveals the XP chrome after the heart is drawn. There are no replacement farm files or new assets in this ZIP.

For Pollux: preserve any water/steam/river animation work. Apply only `updates/gratitude-farm-title-heart-v1/patches.json` if merging manually; do not replace the entire farm.js with another version. The command retains unrelated installed code, including local additions, and calculates the manifest checksum from the patched installed file. It backs up both actual files under `_migration-backups/`, accepts repeated runs, and stops before changes if the target snippets differ. Main HTML, host icon, gameplay, audio, other apps, saves and private files stay unchanged.
