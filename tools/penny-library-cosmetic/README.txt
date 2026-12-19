PENNY LIBRARY - MONITOR/SILL AND REVISED CHECKED-OUT AUDIO

Extract into your existing Casey's Room folder, keeping subfolders. Run Update Penny Library.cmd. Wait for Done, then press Ctrl+F5 on the whole Casey page.

This selective update smooths both monitor cutout outlines and the shop arch, gently softens the existing monitor glass rim pixels, aligns the sill edge, and removes the artificial dark band before a patron arrives. It switches the checked-out sound list to the five recordings from Checked Out Revised.7z, unchanged in original archive order. The existing cycling behavior is retained. The previous sound files are left in place but no longer referenced by this list.

The updater patches only six SVG/CSS/markup fragments in the current game HTML and the checkedOut sound array in the current config. It adds the revised recordings under new checksum filenames and merges only their manifest records plus the two affected code checksums. It includes no replacement game page, game logic, window wrapper, host code, resize/drag code, artwork, book lists, other program or main Casey HTML. All unrelated bytes in both installed files are retained, including Pollux's text scaling, layouts, art references and current gameplay changes.

No saved progress is read or modified, no backups are created, and no media is downloaded. Repeat runs are safe. Unfamiliar monitor geometry or sound lists stop before writing installed code. Keep the existing launcher and localhost address.
