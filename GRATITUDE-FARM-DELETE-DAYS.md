# Gratitude Farm: delete saved diary days

## Install the small update

1. Extract this ZIP into `C:\Users\ADMIN\Documents\Casey's Room\`, retaining its subfolders.
2. Run **Add Gratitude Farm Delete Shortcut.cmd** and wait for **Done**.
3. Press **Ctrl+F5** in the whole Casey browser tab, then reopen Gratitude Farm.

Keep the existing launcher, browser profile and localhost address. There are no new media files and no server restart is required.

## Use it

Open **Diary**. Use **Left/Right** to choose a saved day, then press **Delete**. The existing diary canvas asks for confirmation: **Enter** deletes that day and its three joys; **Esc** cancels. The shortcut appears in the diary footer. There are no new buttons.

Only the viewed saved entry is removed, including when several entries share a date. A separate unfinished draft and other saved days are retained. If deleting the currently completed day, its matching completed draft is cleared too so the deleted day does not return. Pete can keep resting in the hot spring. Unsaved three-joy reviews cannot be deleted through this shortcut. A failed browser storage write keeps the entry intact and reports the failure.

## For future updates / Pollux

The updater merges only eight recognized snippets in the installed `assets/apps/gratitude-farm/farm.js` and recalculates that actual installed file's manifest record. It preserves unrelated farm code, including the accepted `POLLUX WATER ANIMATION v4` block and title-heart fixes. Actual changed files are backed up under `_migration-backups/gratitude-delete-days-*`; repeated runs make no writes. Unknown target snippets stop before changes, and a failed file write restores the originals.

Do not replace the whole installed farm or manifest with an older copy. Merge the included `updates/gratitude-farm-delete-days-v1/patches.json` if reconciling newer local work. The same changes are part of the current source/build inputs and future initial-integration kit. Main HTML, host icons, other programs, profiles, media and storage keys are unchanged.
