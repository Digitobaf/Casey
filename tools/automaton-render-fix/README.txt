AUTOMATON DISPLAY FIX

Extract into your existing Casey's Room folder, keeping the tools folder.
Run Fix Automaton Display.cmd, reload Casey, then reopen Automaton.
No launcher restart is needed.

The first integration accidentally drew the tent from its 64-pixel desktop
icon and re-keyed the already-transparent icon's edges. This caused the
blur and colored fringes. This update points the tent renderer at the
original 1254-pixel artwork, preserves existing alpha, and enables smooth
image display for Automaton only. The full-size PNG is already installed;
no tent-artwork download is needed. This update also changes the desktop
and taskbar icon to the gold coin and adds your supplied clink-first-only
clip, played once as the coin enters the ball's slot.

Only the targeted Automaton code/CSS changes, new coin PNG and MP3, and
their media records are applied. Other Automaton edits are retained.
Crystal Ball, the main HTML, server, profiles, chat history, Tama and
SimPom stay unchanged. Existing manifest entries are preserved. Existing
artwork is checked but never modified. Previous files are backed up in
_migration-backups/automaton-display-*.
Repeating the fix is safe.
