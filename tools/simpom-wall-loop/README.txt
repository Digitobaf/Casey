STRANGLED EBULLIENCE WALL: REPLACEMENT LOOP

Extract into your existing Casey's Room folder, keeping the folders.
Run Replace SimPom Wall Loop.cmd, reload Casey and reopen SimPom.
No launcher restart or music-folder reselection is needed.

Replaces only the wall's previous bubbles clip with your original
squeak-clip-loop.wav (11.5 seconds), looping during its running Live timer.
The supplied WAV bytes are retained without transcoding or volume changes.
Background audio, animation and every other object remain unchanged.

This patches only the wall's sound entry in installed objects.js, adds
one hashed WAV and merges its manifest record. No HTML, player, music,
behavior, server, other app or private file is replaced. Existing unrelated
local edits and all previous manifest records are preserved. Changed files
are backed up under _migration-backups/simpom-wall-loop-*. Repeating is safe.
