LARA PISTOL SOUNDS

1. Extract this small code kit into your existing Casey's Room folder.
2. Run Apply Lara Pistol Sounds.cmd.
3. If asked, choose lara-pistol-sounds-handoff.zip (Pollux's new ZIP).
   lara-pet-v3-full.zip also contains the same three clips and works.
4. Reload Casey. No Start AIM restart is needed.

Draw plays at frame 5. Fire plays at frame 0 on every firing loop.
Holster plays at frame 8. All use Lara's existing low volume and Mute.
The fix applies to side, front and back views.

Only the pistol sound arrays in the installed Lara v3 manifest are
patched. Three sound files are imported locally to assets/lara/audio/
under checksum names, and merged into the installed media manifest.
Everything else in those manifests is preserved. Existing Lara JS,
CSS, images, movement, menu, HTML, other programs and saves are unchanged.
Backups are under _migration-backups/lara-pistol-sounds-*.
Repeated runs are safe. The public code kit contains no game audio.
