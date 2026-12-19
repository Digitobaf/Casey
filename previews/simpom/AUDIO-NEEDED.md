# Audio status — v7

The requested fireplace loop and all three specified TV channels have now been supplied by Pollux and implemented. Nothing remains pending from that audio list.

- Existing fireplace + new Modesto: `fireplace_burning_loop` / original `FIREPLACE_LOOP.wav`, after one-shot match and ignition.
- Wall-Mounted TV: Action (`tv_action_exp`, 20 distinct recordings).
- Trottco: Cartoons (`tv_cartoon_cheap`, 60).
- Soma: Romance (`tv_romance_exp`, 18).
- New Monochrome TV: Mystery/horror (`tv_mystery_mod`, 16).

TV stations rotate distinct segments before reshuffling; they do not endlessly repeat one random segment. The source contained duplicate identical recordings, which were deduplicated. All supplied audio bytes are preserved; no unrelated replacement loops are used.

The rejected `fire_burning` / burning-Sim sound stays unreferenced. Old immutable files may remain unused on disk. Preserve private folders and existing assets when installing updates. See README-for-Pollux.md and PICKS-AND-AUDIO-v7.md for the current handoff.
