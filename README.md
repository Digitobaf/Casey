# Casey's Room

The development home for Casey's Room, moved from `Digitobaf/RandomProjects`.
The editable app is `Caseys-Room-with-Mood-Ring.html`; its public media stays
external under `assets/`.

## Cloud setup

Use Node.js 22 or newer and Python 3. From the repository root:

```sh
npm ci
npm run verify
npm start
```

`npm ci` installs the existing AIM helper dependencies. `npm start` launches a
visual preview on `0.0.0.0:3000`. It needs no API key and serves only the app and
its public asset routes. The normal AIM helper, Windows launcher, animations,
audio, storage keys and game logic are unchanged.

Set `CASEY_PREVIEW_PORT` if the Cloud environment requires a different port.
The preview does not connect the AIM characters to a live model.

## Local artwork and fonts

Some original Gratitude Farm media, Lara artwork and Cork Board fonts are
intentionally imported locally and excluded from public Git. They remain in
the existing installation and original workspace. The shared manifest's
147 local-only entries are listed in `docs/local-media.json`; the asset
check reports their absence without hiding other missing or modified files.
Use the existing selective installers and original local sources when those
features are needed. `python3 tools/verify-repository-assets.py --require-local`
also checks that those local imports are present before making a full package.

## Existing Windows installation

Keep using **Start AIM.cmd** from the permanent Casey's Room folder and
`http://127.0.0.1:43187/` with the same browser profile. Keep private `.env`,
character profiles, ROMs, music-directory settings and browser saves local.

The installed version may contain newer changes from another assistant.
Use selective update kits and the workflow in `ASSET-WORKFLOW.md` when updating
that installation. A fresh development checkout is not a replacement for it.

## Sources and history

`docs/repository-migration.json` records the exact source revision and which
files were retained. This repository starts with a clean development snapshot;
the old ZIP releases and historical commits remain in `RandomProjects`.
Historical patch builders that name old commit IDs still refer to that older
repository. Fetch an individual historical revision there only when needed.

The current runtime, public media, helper tests, selective installers and
development tools are included. The documented standalone SimPom and Penny
Library source folders, plus legacy TamaScape and Typewriter documents, are
retained. Read `AGENTS.md` and `ASSET-WORKFLOW.md` before making changes.

Recent Penny Library art handoffs are linked in `docs/PENNY-ARTWORK-HANDOFFS.md`.
They are reviewed art packages, not automatic replacements for Pollux's runtime.
