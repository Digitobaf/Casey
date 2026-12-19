# Pollux: Gratitude Farm shortcut correction

For Casey with Gratitude Farm already installed, update only:

- `assets/apps/gratitude-farm-host.css`
- `assets/apps/gratitude-farm-host.js`
- `assets/apps/gratitude-farm/icon.json`

These three current files are included in `Caseys-Room-Gratitude-Farm-Icon-Fix.zip`. If the installed host has newer local edits, merge only the hunks in `updates/gratitude-farm-icon-v1/icon.patch` instead of replacing those edits. The changes reset browser button styling, match the desktop label font/spacing, and draw the head of the existing calm cow at its original aspect ratio. The taskbar uses the same corrected artwork.

Update only these three records in the installed `assets/manifest.json`, using `updates/gratitude-farm-icon-v1/manifest-records.json`; retain existing records, extra record fields, and all other manifest metadata. Back up the three installed files and manifest first.

No media transfer is needed. The icon reuses the already installed `assets/gratitude-farm/images/33db0804116d0dd982bbcf15.png` (SHA-256 `33db0804116d0dd982bbcf153eaaae541cd903e44973650a719697da998abb0c`). Keep that file unchanged. The previous muted UI atlas can remain on disk.

Do not rerun the initial farm installer over an existing farm; it deliberately protects differing app files. Do not change the main Casey HTML, loader, helper, gameplay, other programs, fonts, saves, browser profile, or localhost address. Reload the whole Casey page with Ctrl+F5 after the three-file correction. Selection and dragging remain handled by Casey's existing desktop controls.
