# The Penny Library sounds

Configure all paths and volume in `../config.js`.

- `deeper.mp3`: original supplied stamp sound.
- `bell_short.mp3`: original supplied bell sound.
- `not-in-catalog/`: five supplied replies for books not in the catalog.
- `checked-out/`: five supplied replies for books already checked out.
- `denied/`: inactive general replies, retained as original assets and not referenced by the game.

Typing uses a quiet synthesized key click. The penny animation is silent. Supplied recordings are used without trimming or processing. Each decline advances only its reason-specific track cycle, even when sound is muted. Both playback cursors persist independently across days and reloads. Only missing or checked-out books can be declined; an expired card must be renewed.
