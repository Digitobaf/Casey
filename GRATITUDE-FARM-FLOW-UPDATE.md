# Gratitude Farm: easy typing and saved-day visits

## Apply the small update

1. Extract this ZIP into `C:\Users\ADMIN\Documents\Casey's Room\`, keeping its subfolders.
2. Run **Update Gratitude Farm Flow.cmd** and wait for **Done**.
3. Press **Ctrl+F5** in the whole Casey tab, then reopen Gratitude Farm.

Keep the current launcher, browser profile and localhost address. No new assets or server restart are needed.

## Typing a joy

When watering ends or Pete finishes an animal visit, the next joy is ready to type. You can also start typing during watering, or after clicking back into the farm; the first character and spaces are retained. Native keyboard paste works too. Enter still logs the joy. Returning from Diary resumes typing. The farm does not take keyboard focus away from another program.

## Visiting after the day is saved

Click the **hut at the hot spring** to visit the farm. Click the **farmhouse** to return to the hot spring. Pete uses the existing door/jump entrance when returning. You can repeat the trip, walk around and love the dog without logging the day again. The saved entry and draft are unchanged. The farm theme and hot-spring ambience switch with the scene.

There are no new buttons. The existing **New entry** control still starts a genuinely new entry; visiting the farm does not. The house return is available after the day has been written in the diary. Water animations, title-heart and the diary delete shortcut are retained.

## Update boundary / Pollux

This updater merges 13 recognized snippets into the actual installed `assets/apps/gratitude-farm/farm.js`. It works on the accepted Pollux water version and on that version with the later diary-delete update. It backs up actual farm.js/manifest files, preserves unrelated local code and manifest metadata, updates only farm.js's checksum, supports repeated runs, and rolls back failed file writes. Unknown snippets stop before changes.

Do not replace the installed farm or whole manifest with an older copy. For a manual merge use `updates/gratitude-farm-flow-v1/patches.json`. The canonical source and Casey builder also retain these changes in future builds. Main HTML, host icons, other programs, media, private files and browser storage keys are unchanged.
