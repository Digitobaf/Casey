PORCINA FOOD + LOOPING FRIDGE DRONE

Extract this ZIP into C:\Users\ADMIN\Documents\Casey's Room\,
keeping its folders. Run Apply SimPom Porcina Food.cmd, then reload
Casey and reopen SimPom. No launcher restart is required.

This selectively patches object 42c078b3 in the installed objects.js and
behaviors.js. Other object entries, timer controls, music-folder settings,
main HTML, TamaScape and AIM helpers are preserved. The installer adds
only this fridge's missing PNGs and their manifest records; it preserves
newer manifest entries, including Pollux's bedroom audio.

Closed: no food layers. Opening/closing step N: layers [0,N]. The fridge
drone loops while the timer runs and continues through the door animation.
Pause, reset and mode switching retain their existing audio behavior.

The 18 food images supplied by Pollux are retained unchanged. Eight
derived front-view layers restore the original moving-door pixels over
interior food, then add Pollux's corresponding door-shelf food. This
adapts the old mockup to the current base-then-layers render order without
changing the shared renderer. No artwork is repainted or rescaled.

Previous code/manifest are saved under _migration-backups/simpom-porcina-*.
Repeating the update is safe. Unrecognized Porcina sprites/animations,
incomplete payloads and conflicting hash-named media stop before changes.
