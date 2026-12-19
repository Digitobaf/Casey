# Casey's Room: shared folder and update workflow

Development repository: https://github.com/Digitobaf/Casey. Historical source-commit links still point to RandomProjects and remain valid. Use the current repository for new development and releases. See README.md for Cloud setup.

## One-time conversion on the Windows PC

Permanent folder: `C:\Users\ADMIN\Documents\Casey's Room\`

1. Close the black **Start AIM** launcher window.
2. Extract **Caseys-Room-Migration.zip into that permanent folder**, keeping its subfolders. This kit does **not** contain a replacement Casey's Room HTML or replacement server.mjs.
3. Double-click **Split Media.cmd**. It uses the Node.js already installed for AIM. No download, new account, or API request is needed.
4. Wait for **Done**, then launch with **Start AIM.cmd** as usual.

The converter reads **the HTML currently installed on this PC**, not a potentially older repository export. It extracts the media, patches the existing server only to add the assets route, and keeps the original HTML and server in `_migration-backups/<timestamp>/`. It does not read or change `.env`, `abby-profile.txt`, `mercer-profile.txt`, the ROM, Firefox storage, SDK dependencies, or model choices. Running it again does nothing once conversion has completed. If it cannot recognize the installed server or safely convert the document, it stops before replacing the installed HTML/server. Public asset files already extracted may remain if a conversion stops.

Keep using **http://127.0.0.1:43187/**, with the same Firefox profile. The scheme, host, port, storage keys, IndexedDB databases, and same-origin app frames remain unchanged. mGBA games and saves remain in that origin; the local `.gba` file stays private in the main folder. Do not launch the HTML directly as a file or change the port.

## Folder layout after conversion

```text
Casey's Room/
  Caseys-Room-with-Mood-Ring.html    # Main code + markup; editable, about 2.13 MiB in the tested build
  Start AIM.cmd
  Set Gemini Key.cmd
  Edit Abby.cmd
  Edit Mercer.cmd
  Split Media.cmd                  # One-time converter; safe to leave here
  ASSET-WORKFLOW.md
  AIM setup.txt
  aim-local/
    server.mjs                     # Existing local server, with an added /assets/ route
    asset-server.mjs               # Static files, MIME types, ranges and cache policy
    launch.mjs                     # Existing launcher; same localhost origin
    ...                            # Existing SDK/helper files
    .env                           # PRIVATE: existing key/config, never distribute
    abby-profile.txt               # PRIVATE: retain existing edits
    mercer-profile.txt             # PRIVATE: retain existing edits
  assets/
    manifest.json                  # Media paths, SHA-256 checksums, sizes, source/layout version
    runtime/asset-loader.js         # Small shared loader for legacy audio references
    apps/tamascape.html             # TamaScape code/config/animations; no embedded media
    images/<hash>.webp|png|svg      # Artwork for the other apps
    audio/<hash>.mp3|wav|ogg        # UI effects and loops
    video/<hash>.mp4               # Original monitor/laptop star loop
    fonts/<hash>.woff|woff2|ttf     # Embedded fonts, now external
    data/<hash>.wasm|gz             # Emulator core and packed glyph data
    tamascape/
      images/<hash>.webp           # Tama skins, scenes, animation artwork
      audio/<hash>.mp3|ogg         # Tama interface sounds and ambience
    ...                            # Any previously existing local assets remain intact
  tools/split-casey-assets.mjs
  _migration-backups/<timestamp>/   # Original HTML/server; private, excluded from Git and HTTP
  <your game>.gba                   # PRIVATE: retain locally; excluded from Git/packages
```

Names use the first 24 hexadecimal characters of SHA-256. Identical assets within a group share one file. The manifest lists current extracted assets; previous unrelated files under assets are not automatically deleted.

## Rules for all assistants

- **The installed version is authoritative.** Migration preserves the local version. Do not overwrite it with a repository HTML if another assistant has made newer changes locally.
- After the first conversion, share **the small HTML, assets/manifest.json, and assets/apps/tamascape.html** to reconcile versions. Share changed helper files too if they were edited. Never share `.env`, private profiles, ROMs, browser saves, backups, or `node_modules`.
- Edit **Caseys-Room-with-Mood-Ring.html** directly for main code, markup, and app styles. The old `src/Caseys-Room.template.html` is retired; do not recreate the embedded HTML export.
- Edit **assets/apps/tamascape.html** for TamaScape code/config. Preserve existing animation code, scene behavior, volume, and audio gain unless a change is explicitly requested. The separate legacy standalone `TamaScape.html` is not the embedded app's source.
- Put new media in the relevant assets subfolder. Keep media external. Do not paste base64 images/audio into the main HTML or child apps.
- **Never overwrite a hashed media file in place.** Write a new hash-named file and update references plus the manifest. Browsers cache hashed media as immutable. HTML, JS and the manifest use `no-store` so code edits show after reload.
- Use root-relative URLs such as `/assets/images/<hash>.webp`. They work from the main document and same-origin app frames. SVG artwork used as an image may retain its own self-contained raster layers; do not externalize those nested layers without browser testing.
- For new audio code, use `await CaseyAssets.arrayBuffer('/assets/audio/<hash>.mp3')` with Web Audio, or a normal URL with HTMLAudioElement. The migration retains a small `#,<encoded-reference>` fragment on old data-URI audio references so existing `.split(',')[1]` decoders remain compatible. The shared loader fetches the actual sound asynchronously at decode time; it does not preload all media or change sound gain/timing.
- Do not rename storage keys, clear site data, change the origin, replace profiles, include private files, or disturb mGBA persistence as part of packaging.

## Future delivery: changed files only

The one-time migration kit extracts existing media locally, so the user does not need another full 80 MB download to switch layouts.

For later updates, send only the changed HTML/helper/app-code files and any new media they reference. A code-only update needs no image/audio download if all referenced media are already present. If media changes, include just the new hash-named files. Extract updates into the existing folder and replace the included files; do not erase the folder or assets directory. Close the launcher before replacing helper/server code.

Repository packager: `python tools/build-caseys-room.py --base <last-delivered-split-commit>` creates `Caseys-Room-update.zip` containing code and media added/changed since that split-layout commit. It also validates asset checksums. `Caseys-Room-Code.zip` is a small code package requiring its matching media set, not a migration kit. `--full` is an optional new-install bundle, not the normal update workflow.

The initial tested split contains **331 extracted media files**, a **2.13 MiB main HTML**, and a **30 KiB TamaScape code file**. Counts/sizes can differ for a newer local version. The converter leaves newer local content intact rather than substituting this tested build.

## Abby/Mercer voice policy and combined laptop fix

Chat delivery code now lives in `aim-local/character-voice.mjs`, imported by the helper. Shared delivery rules remain neutral; Abby and Mercer have separate voice instructions. Profiles in `abby-profile.txt` and `mercer-profile.txt` still load each turn and remain private. Current delivery/context rules override conflicting old stock examples and old locations without rewriting those files. The main HTML's sticker rule is `body.bezel:not(.laptop-mode) #nickSticker`.

For an existing installation, use `Caseys-Room-Chat-and-Laptop-Fixes.zip`: close the Start AIM launcher window, extract into the permanent folder, run `Apply Chat and Laptop Fixes.cmd`, restart `Start AIM.cmd`, then reload Firefox. The ZIP contains installer tools plus `updates/chat-laptop-fixes-v1/character-voice.mjs`; it contains no replacement main HTML, no replacement server and no private profiles. The installer validates the actual installed helper/HTML first, backs up changed files under `_migration-backups/chat-laptop-<timestamp>/`, patches only the targeted helper bindings/instruction assembly/output ceiling and sticker selector, and installs the public voice module. A higher custom output ceiling is retained. Unknown layouts or a different existing voice module stop before modifying installed code. Existing sticker fixes and repeated runs are accepted.

Preserve this module in future helper packaging. Keep personal biography/preferences in the private profiles, and adapt the public voice policy for behavior changes. Do not re-export personal profiles or overwrite another assistant's newer installed helper with a repository copy.

## SimPom integration

SimPom now runs from `assets/apps/simpom/` as a transparent Casey desktop widget. Its media is external and registered in the shared manifest. The approved standalone source remains under `previews/simpom/`. See `SIMPOM-INTEGRATION.md` for the host bridge, window/storage/audio behavior, installer and future update boundaries.

For the initial integration, deliver `Caseys-Room-SimPom-Integration.zip` and run `Apply SimPom to Casey.cmd` in the installed Casey folder. It reuses media locally from the standalone SimPom folder and patches actual installed files with backups, preserving newer unrelated edits. Do not replace the user's HTML with a whole-code export or send the general whole-media update ZIP for this step. The public asset handler additionally permits CSS and FLAC with their correct MIME types. All previous route protections remain.

## Remembered SimPom music directory

SimPom’s local helper now remembers the user-selected music directory in `aim-local/.aim-runtime/simpom-music.json` and streams only indexed audio from that directory. Keep this private local state out of packages and Git, together with session.json. The files remain at the user’s chosen location. The runtime is `aim-local/simpom-music.mjs`, registered through three selective server insertions; include it in future helper code packages. Use the dedicated remembered-music installer for existing PCs and restart Start AIM afterward. Main HTML, Tama and the shared media manifest are unchanged by this feature.

## Automaton is separate from Crystal Ball

Automaton lives in `assets/apps/automaton.js` and `automaton.css`. It has its own desktop icon, Start entry, task button, window IDs/classes and `caseysRoomAutomaton:v1` position key. Crystal Ball has been retired from Casey at the user’s request and its code is retained under `archive/crystal-ball/`. Keep its referenced assets and `caseysRoomCrystalBall:v1` key for restoration. Automaton remains active and independent. The shared immutable lettering, font and reveal sound are reused without modification.

For existing PCs, extract `Caseys-Room-Automaton.zip`, run `Add Automaton to Casey.cmd`, and reload Casey. The installer adds only a link/script registration to the actual installed HTML, new app files and missing images; it merges media records into the installed manifest. It retains every original HTML byte, including newer local apps, and backs up actual changed files. Do not replace the user's HTML/server with a whole-code export for this addition. Automaton's transparent tent, silent mechanical idle, spinning coin and inset readings belong to this program only; window controls are in its right-click menu.

## Lara desktop pet

Lara is isolated in `assets/apps/lara-pet.js`, `lara-pet.css` and `lara-manifest.json`. Its only shared runtime registration is the append-only block in `assets/runtime/asset-loader.js`; do not modify any main HTML, especially `CASEY'S ROOM MAIN.html`. Existing programs and their code/storage are independent. See `LARA-INTEGRATION.md` for animation, window surfaces, grip placement and packaging.

Use Pollux’s **lara-pet-v3-full.zip** and version-3 view metadata. Side sheets face right; front/back stay unmirrored. Grip points anchor held poses; fixed-origin pull-ups finish at `standOnLedge` feet offsets. Display scale stays 0.65. Imported hash-named artwork stays local under `assets/lara/`. **Update Lara to v3.cmd** imports the 144 referenced PNG/MP3s, upgrades known v2 Lara code and merges local media records while preserving all unrelated installed bytes. The public code kit is `previews/Caseys-Room-Lara-v3.zip`; it contains no game media. No HTML file, helper, profile or save is replaced.

For an existing Lara v3 installation, the pistol sound correction has a smaller selective kit: `previews/Caseys-Room-Lara-Pistol-Sounds.zip`. **Apply Lara Pistol Sounds.cmd** patches only installed pistol cue arrays, imports the three local MP3s from Pollux’s handoff ZIP (or original v3 full pack), and merges their media entries. It retains all unrelated manifest metadata and changes no JS, CSS, HTML or saves. The full v3 code kit includes the corrected cues for future installs.

## Cork Board widget

For the ceramic tray scrollbar and house highlight correction, use the small `Caseys-Room-Cork-Board-Tray-Fix.zip`. Run **Fix Cork Board Tray.cmd**, then press Ctrl+F5 in the whole Casey page. It patches only recognized Cork Board JS/CSS snippets, retaining every unrelated byte including Pollux's TV breathing extension. The track is continuous, the rounded thumb has transparent surroundings, and the house shows no hover/return/focus box. Existing click/drag, catalog, artwork and saves remain. The command backs up actual files, checks syntax/writes, rolls back failures and reports whether the active localhost server serves the patched folder. No main HTML, shared loader, media, config or other app is replaced.

If the revisions installer had no visible effect, use `Caseys-Room-Cork-Board-Installer-Fix.zip` over the previous update, run **Apply Cork Board Revisions.cmd**, then press Ctrl+F5 in Casey. The merge retains Pollux’s exact TV breathing CSS and its existing local sprite path. This small repair accepts the uploaded Pollux version, valid partial-fix combinations, finds nested targets/payloads, validates installed files against the active served copy, and writes **Cork Board Update Result.txt**. It preserves unknown local code, does not switch launchers and never clears browser data. The corrected full revisions ZIP includes the same installer; existing runtime/media are unchanged in this repair.

For the queued Cork Board revisions, extract `Caseys-Room-Cork-Board-Revisions.zip`, run **Apply Cork Board Revisions.cmd**, and reload Casey. It provides square note corners, fixed-size photo pushpins, the supplied discard sound, the supplied 25-compartment selection tray with scrolling, and 31 new designs (76 total). The updater merges the catalog/media fields while preserving current board/pack/font paths, custom metadata/designs, old media records, saved boards, loader, HTML, Lara and other apps. Earlier note-edit, sharp-pack and immediate-clear behavior remains. Use this selective kit for the existing installation, not a whole-code export.

For the independent high-resolution Post-it pack, extract `Caseys-Room-Cork-Board-Sharp-Post-its.zip`, run **Sharpen Cork Board Post-its.cmd**, and reload Casey. It installs one regenerated 1254 × 1254 texture, patches only its renderer/load/init snippets, merges two config fields and one media record, and preserves existing note-edit/clear fixes, all other code, current board artwork, fonts and saves. Its canvas overrides the global crisp-edges setting with smooth rendering; shelf geometry and all five colors remain unchanged.

For native Post-it double-click editing and immediate clearing, extract `Caseys-Room-Cork-Board-Notes-Fix.zip`, run **Fix Cork Board Notes.cmd**, and reload Casey. This patch changes only the affected lines of the actual installed Cork Board JS. It preserves unrelated newer local code, artwork, CSS/config, shared files, other apps and saved boards. It supports all three prior releases; no earlier update needs to be reapplied. Egg-man and Clear Board actions now run without confirmation.

For the new supplied board artwork, extract `Caseys-Room-Cork-Board-New-Board.zip` into the existing folder, run **Update Cork Board Artwork.cmd**, and reload Casey. It supports both earlier Cork Board releases, retains their controls and sound effects, maps the new TV to image import, and favors special-pin designs not already placed. It preserves installed HTML, loader, all other apps, existing media/metadata and browser saves; it adds only the required new media records. The PNG remains byte-for-byte identical to the supplied `new board.png`.

For the existing Cork Board controls correction, use the small `Caseys-Room-Cork-Board-Controls.zip`, run **Update Cork Board.cmd**, then reload Casey. It updates only Cork Board JS/CSS/config and adds the two supplied paper/house sounds with their new manifest records. Existing manifest records, saved boards, fonts, the loader, main HTML and all other apps are preserved. The house supplies random pins directly, the egg man clears after confirmation, and the three original top pins minimize, maximize/restore and close. The original Post-it package artwork remains visible while its paper color cycles.

Cork Board is isolated in `assets/apps/corkboard.js`, `corkboard.css` and `corkboard.json`; its artwork is the complete widget shell, without window chrome. Its only shared runtime hook is an appended loader block. Main HTML and all existing app code remain unchanged; Lara is outside the scope of this work. See `CORKBOARD-INTEGRATION.md` for storage, controls and selective installation. Webcomic is imported locally and excluded from public packages. For an existing installation, extract `Caseys-Room-Cork-Board.zip` into the permanent Casey folder, run **Add Cork Board to Casey.cmd**, select the original `webcomic.zip`/`Webcomic.ttf` if prompted, and reload Casey. The installer imports the font locally, backs up actual changes, merges only new asset/app records and appends only its loader block. It does not replace any main HTML, helper, existing program or save data. The kit includes the exact supplied board, all 45 approved designs and the drop sound. Keep the same localhost address and browser profile.

## Crystal Ball retirement and farmhouse repair

Use `Caseys-Room-House-and-Crystal-Archive.zip` for the requested removal and farmhouse return correction. Run **Apply Casey House and Archive Update.cmd**, then Ctrl+F5. The updater archives the actual installed Crystal Ball blocks before removing only their style/script IDs from the actual main HTML. It retains shared media, all unrelated main code, local metadata and browser data. The farm correction recognizes a saved day while a new or unfinished draft is open and resumes that draft after a visit to the hot spring. Both components back up actual changed files; no replacement main HTML is distributed. See `CASEY-HOUSE-AND-ARCHIVE-UPDATE.md`.

## Penny Library

Penny Library runs independently under `assets/apps/penny-library/` with the supplied brick frame and no footer. Its only shared hook is one appended Penny Library block in `assets/runtime/asset-loader.js`; main HTML and other apps remain unchanged. See `PENNY-LIBRARY-INTEGRATION.md` for sources, window/storage behavior and checks.

Extract the small `previews/Caseys-Room-Penny-Library.zip` into the existing Casey folder, run **Add Penny Library to Casey.cmd**, then Ctrl+F5 in Casey. The selective installer reuses matching local media and downloads only missing reviewed files from a pinned commit, verifies checksums before writes, merges only its manifest entries, preserves actual unrelated loader bytes and is safe to rerun. It creates no backup copies and never replaces a main HTML, helper, launcher, private file or browser save. Runtime media is installed once and the game then works locally offline.

For an already-installed Penny Library, use the code-only `previews/Caseys-Room-Penny-Library-Resize.zip`, run **Resize Penny Library.cmd**, then Ctrl+F5. The lower-right brick grip resizes, while double-clicking the title expands outside the desktop or restores it. The live game and draft stay intact; size/mode are remembered. This selective update changes only five window files and their existing manifest records, with no media download or shared-loader/main-HTML/other-program changes.

Use `previews/Caseys-Room-Penny-Library-Resize-Fix.zip` for the corner-drag correction. It supersedes the first resize patch, supports both delivered versions, and reuses the same **Resize Penny Library.cmd**. Its host-owned grip grows even from the initial fit-height size; oversized scenes scroll. The corrected Windows argument and optional live served-file check prevent a misleading successful install in the wrong copy. It remains a code-only update with no media downloads or unrelated file changes.

The small `previews/Caseys-Room-Penny-Library-Window-Lift.zip` adds free upward positioning. Run **Lift Penny Library Window.cmd**, then Ctrl+F5. Grab an empty booth area or the side bricks around the middle to move the title above the top edge. The same window/draft and negative placement persist; gameplay controls remain separate. No media or other-program update is needed.

The owner supplied a newer Pollux Penny Library code snapshot in `penny-library-code.zip`. For its monitor/sill cosmetics and revised checked-out recordings, use only `previews/Penny-Library-Monitor-and-Checked-Out-Audio.zip` and **Update Penny Library.cmd**. It patches six literal SVG/CSS/markup fragments in the actual installed game HTML and only the checkedOut array in the actual config. It adds the five original recordings from `Checked Out Revised.7z` under new checksum filenames and merges only those manifest records and the two affected code checksums. Four recordings are unchanged from the previous set; `new.mp3` replaces the fifth. Existing cycling is retained. It includes no replacement page, config, host/window controller, game logic, artwork or data lists. Preserve Pollux's resizing, dragging, daily request mix, renewals, font sizing, warp and tea steam; the older repository app source must not replace the owner's current version. This selective update is the authoritative delta from that snapshot; carry its two literal patches and sound references forward before preparing future full app packages. See `tools/penny-library-cosmetic/` for exact fragments, uploaded-code checksums and verification. No main HTML, shared loader, launcher, browser save or other program is changed.

For the additional final closing recordings, use `previews/Penny-Library-More-Closing-Audio.zip` and **Add Penny Library Closing Sounds.cmd**. It appends NC 1–5 from `More Closing.7z` to the actual installed `sounds.closing.variants` array, retaining the original five entries (ten final variants), the first and second closing clips, saved cursor and tea timing. It preserves all unrelated config bytes, including the revised checked-out set, and changes no game/HTML/window/host files. It adds only the five checksum-named MP3s and their manifest records, with no backups or media downloads. This audio-only delta works before or after the monitor/audio update; carry both deltas forward before preparing any future full app package from the older canonical source. Repeat runs add no duplicates.

The later `Penny-Library-Closing-Audio-Fix.zip` interleaves NC 1, original 1, NC 2, original 2, etc., rather than placing all new endings after the original five. It retains the saved cursor and checks the active localhost config plus all five new MP3s. This repair is also included in the returns update; use this repair for further installations rather than the earlier append-only kit.

For the returns workflow, use `previews/Penny-Library-Returns-Station.zip` and **Add Penny Library Returns Station.cmd**. This is a selective delta against the owner's Pollux snapshot plus the prior monitor corrections, not a replacement app export. It adds a ledger script before the existing game registration and a scene script after it, six literal hooks in actual game.js, the closing-array repair, and only required media/manifest entries. All four host/window controllers and their resize/drag behavior remain byte-identical. The exact original returns scene and slip PNGs are retained; the slip's surrounding wood is masked by SVG at display time.

Returns persist separately under `PENNY_LIBRARY_CONFIG.storageKey + '.returns.v1'`. Two to four outstanding loans are chosen randomly each day; their thuds follow distinct service-progress positions without replaying past arrivals on reload. The tea becomes a turn-left hotspot after closing completes. The bag reveals the pending stack; entering a matching title and borrower checks a book back in, removes its slip/spine, and synchronously updates both the game's checked and coKeys sets. Approved loans record actual borrowers/cards. Successful check-ins show the green terminal signal and play the supplied soft click once; thuds and paper sounds use the existing game audio system. Existing static checked-out titles are seeded with names from the current patron list. Pending returns, stack and input drafts survive reload/day changes; the original save and title-history keys are retained. Future complete packages must carry this delta and the preceding owner-specific cosmetic/audio patches forward rather than reinstating the older canonical app source. See `tools/penny-library-returns/` for media checksums, exact hooks and ledger/browser/installer verification.

For the small returns appearance/close-up revision, use `previews/Penny-Library-Returns-Revision.zip` and **Revise Penny Library Returns.cmd**. Seven literal edits in the two actual returns scripts suppress the terminal's native focus outline, apply a muted warm display grade only to the returns photo, and make the brass RETURNS sign return to loans with tea cleared for that day. This tea state persists in the existing returns ledger and resets naturally for the next day. No game, HTML, media, window/host controller, resize/drag code, other program or original save is replaced. The updated full returns kit includes the same changes and accepts the known first-release module checksums.

The smaller engraved plaque is delivered in `previews/Penny-Library-Smaller-Sign.zip`; run **Refine Penny Library Sign.cmd**. It uses an image-generated brick-wall/plaque patch only over the old sign strip, with feathered edges and the existing warm grade. The slim satin brass plaque has fine title-case serif lettering and discreet screws; its hotspot retains the sign's return-to-loans/cleared-tea behavior. The kit supports the original returns release and the prior small revision through literal patches, preserving all other script bytes. One new immutable PNG is installed; no existing art, game/HTML, controller, resize/drag code or save is replaced. The full returns kit includes the plaque and accepts known earlier module hashes.

The owner then chose the ORIGINAL RETURNS sign at exactly 50% width and height. Use `previews/Penny-Library-Half-Size-Sign.zip` and **Refine Penny Library Sign.cmd**. This supersedes the generated-design plaque: SVG crops the untouched original scene sign and renders it at half size, while a feathered clean-brick patch covers its previous large version. Original lettering, brass, rivets, color grade, click action and tea clearing are retained. Existing returns/window/game behavior and saves are preserved.

The half-size plaque background was found to contain a second plaque. Use `previews/Penny-Library-Plaque-Fix.zip` and **Fix Penny Library Plaque.cmd** to replace only its URL with the visually verified clean-brick texture (9c1dec8a3f09769bb598b77b.webp), preserving the single original SVG plaque. This is a one-fragment fix with no tea, keyboard, flower navigation or catalog changes. Apply it after the older full/half-size kits. Other preview work is preserved separately under /workspace/penny-tea-preview and was not shipped.

For the previously previewed keyboard, flowers and repeat-history revisions, use `previews/Penny-Library-Navigation-and-Variety.zip` and **Update Penny Library Navigation.cmd**. Four literal edits add backslash-next-return (retaining current unfinished input and the loans bell shortcut), a post-closing hydrangeas hotspot that works with the tea gone, and a correction that stops checked-out fallback requests clearing the general title history. Only returns-station.js, game.js and their own checksum entries change. Catalog:1,001 unique titles; a 75-day simulation gives750 distinct approved requests. Checked-out denials can repeat within their smaller inventory. All current plaque corrections, saved state, HTML/config/media, host/window resizing/dragging and other programs are retained. No tea animation is included. Apply this small delta after the older base returns kit; future full builds use the updated templates.
