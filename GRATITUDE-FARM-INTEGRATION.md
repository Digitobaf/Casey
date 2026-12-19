# Gratitude Farm in Casey's Room

Gratitude Farm is an independent desktop program with a cow-head icon and its own taskbar button. Its existing XP window is the only visible frame. Drag, resize, maximize, minimize, close and reopen work through the same window controls. Minimizing or closing pauses its media and audio; reopening resumes the existing iframe and day. Media loads only when the farm is first opened. The game image fills its content area.

The child app lives in `assets/apps/gratitude-farm/`; the desktop bridge is `gratitude-farm-host.js` and `.css`. The append-only loader block is in `assets/runtime/asset-loader.js`. Main HTML, Lara, SimPom, Cork Board artwork/TV/catalog, private profiles and existing browser saves are retained. The only helper change adds the standard `.bin` media type for the native indexed font, retaining existing traversal, range and public-directory protections. The cow icon draws a head crop from the already imported calm front-facing cow sprite; it does not regenerate Pete or the animals.

The reviewed day sequence remains: automatic PS1 boot and original title, three startup watering cycles, three joys and animal visits, diary save, then the nighttime hot spring indefinitely. Sound starts enabled. The supplied farm theme, independent BGM crate controls and replacement loop2.mp3 spring ambience remain. Dog pickup is removed; optional dog visits produce a heart without logging a joy. The logged-joy response contains only “A joy remembered.” The local date/time, calm native sprites and existing walking remain.

Farm storage keys stay `hmGratitudeFarmJournal.v1` and `hmGratitudeOutdoorMockup.v1`. Within Casey they use its existing same-origin browser storage. Do not change the launcher, origin or browser profile. Browser storage from a separate file:// or preview origin is not silently imported; retain/export that diary before moving between origins. This installation does not clear either store or write personal diary data into files or Git.

## Install into the actual existing folder

Extract `previews/Caseys-Room-Gratitude-Farm-Integration.zip` inside the current Casey folder. Keep the owner's existing `Gratitude-Farm.html` (or outdoor mockup), original gfarm ZIPs and supplied loose music/effects beside the command or in Downloads. No original game media is included in the public ZIP. The importer reuses matching bytes locally, verifies every checksum, and never replaces the standalone farm.

For both requested updates, put TheScore.woff2 and SilenceBear.woff2 in `fonts/` beside the commands or in Downloads, then run **Apply Farm and Note Fonts.cmd**. The separate **Add Gratitude Farm to Casey.cmd** and **Add Cork Board Fonts.cmd** commands remain available. Each selective installer backs up the actual changed files, validates inputs before writes, preserves local additions, verifies writes, rolls back a failed step and accepts a repeat installation. A missing source or unknown conflicting code stops before that step changes app files.

Restart the existing **Start AIM.cmd** launcher once for the additional binary MIME type. Continue using `http://127.0.0.1:43187/` and the existing browser profile. Reload Casey and double-click the cow-head Gratitude Farm icon. No ROM, private profile, chat credential or browser save is included or changed.

## Verification and rebuilding

`test-casey.py` exercises the real desktop, automatic console/title, dragging, maximization, filled game view, audio suspension, same-iframe reopen, all three joys, diary save and the hot-spring loop. `test-casey-installer.py` checks exact local media import, append-only loading, backups, idempotence, missing inputs and rollback. Font behavior and its selective installer are covered by `tools/corkboard/test-note-fonts.py`; ordinary note editing is also checked at .72 desktop scale.

`build-casey.py --farm PATH --ui-zip PATH` externalizes the reviewed private `Gratitude-Farm.html` into small app code/config and checksum-named local assets. Source media remain ignored under `assets/gratitude-farm/`. It changes synchronous base64 reads into reads of preloaded local bytes, including the indexed font, and appends the isolated desktop bridge. No original image/audio/video bytes enter public app code. `build-casey-kit.py` packages only app code, import metadata, generated spring/heart artwork and the installers. Keep the existing standalone build and media handoff rules for further day-sequence work.

For a missing heart at startup, use the small `Caseys-Room-Gratitude-Farm-Title-Heart.zip` and run **Fix Gratitude Farm Title Heart.cmd**. It patches three title-initialization snippets in the installed farm, preserving local water animation changes. The first visible XP title bar now includes the existing glossy heart while animal/video preparation continues. No new media is needed.

The accepted Pollux water animation v4 is part of the working farm and its source/build inputs. Preserve its marked block and draw call. It changes no audio, sprites, interactions or saves. The supplied PC manifest also contains newer unrelated app records; merge only the farm record rather than replacing that installed manifest. See `GRATITUDE-FARM-WATER-HANDOFF.md`.

Saved diary days can be removed with **Delete** while viewing the day, then **Enter** to confirm or **Esc** to cancel. There is no new button. For an existing installation, use `Caseys-Room-Gratitude-Farm-Delete-Days.zip` and run **Add Gratitude Farm Delete Shortcut.cmd**, then Ctrl+F5. The selective updater preserves installed water animations and local metadata; see `GRATITUDE-FARM-DELETE-DAYS.md`.

Joy prompts now focus automatically when this program is active; typing early starts the entry without dropping the first character. After saving, click the spring hut to visit the farm and the farmhouse to return, without writing another day. These visits retain the saved entry/draft and use the existing spring entrance and scene audio. The small `Caseys-Room-Gratitude-Farm-Flow.zip` merges only the typing/return-visit snippets; run **Update Gratitude Farm Flow.cmd**, then Ctrl+F5. See `GRATITUDE-FARM-FLOW-UPDATE.md`.

The farmhouse repair uses the most recent saved day when the current session has opened another draft. It retains that draft and resumes it on return from the spring. Use `Caseys-Room-House-and-Crystal-Archive.zip`; this also performs the separately requested Crystal Ball retirement by archiving and removing only its actual installed module. See `CASEY-HOUSE-AND-ARCHIVE-UPDATE.md`.
