CHICKEN MOVEMENT CHECK - NEW RIP, CALM POSES ONLY

This is a separate, silent validation study for gfarm_pete_dog_animals.zip.
It does not update the farm, Pete's approved walking, any diary, Casey,
Lara, Cork Board, SimPom or other programs. No browser storage is written.
Use the owner-only Cloud preview at /chicken/ on the configured port 3000.
The existing farm remains at /. No installation is needed for review.

SCOPE AND HONEST LIMIT
The source README says frame order is unverified and feet anchors are not
provided. This study proposes a small grouping of the hen frames and adds
explicit ground anchors. It is a candidate cycle for visual assessment,
not a claim that the exact in-game order, timing and root motion have been
recovered. Review one chicken before spending more work on the whole farm.
The UI around it is a neutral animation study, not a recreation of the
game's title or diary UI.

INCLUDED POSES
- Standing: front 001, rear 002.
- Walking candidates: front 003/004/005/004, rear 006/007/008/007.
- Pecking: front 015/016/017/016/015, rear 018/019/020/019/018.
- Left/right mirrors of the two game views provide four isometric headings.

Only those 14 PNGs are imported. No reaction, alarm, hurt or wide-eyed pose
is selectable. In particular, frames 009-014 and 023-029 are not imported.
Unclassified states are excluded rather than chosen at random. This calm
whitelist is required for any later animal integration as well.

Images retain the original source pixel dimensions. Nothing stretches a
pose to match a different frame's bounding box. The feet anchors put the
lowest visible pixel at the ground point. Horizontal pivots stay consistent
within each view. A small ground shadow stays in contact with that point;
there is no artificial floating/bouncing effect. Travel follows the four
isometric headings, with walking frames tied to distance traveled. The
initial cadence/stride are provisional until reviewed against the game.

CONTROLS
Roam follows a small circuit, with stops and gentle pecks. Rest and Peck
hold her in place. The direction buttons show a resting view. Arrow keys
walk her; click the ground to choose a destination. Pause freezes the
animation and position, Replay returns to the initial state. Show feet
guide displays the ground point. Closer view magnifies the same unfiltered
pose so the face and ground contact are easy to inspect.

The supplied chicken recording is shown separately, before pickup, with
sound muted. Play reference loops that short section. It supplies visual
context; it does not establish an exact walk cadence by itself. There are
no replacement footsteps, drop sounds or other guessed effects here.

REBUILD LOCALLY ON THE CLOUD COMPUTER
python tools/gratitude-farm/chicken-study/build.py \
  --sprites /path/to/gfarm_pete_dog_animals.zip \
  --reference /path/to/btn_feeding_chicken_short.mp4 \
  --out /private/path/Chicken-Study.html

The builder verifies every imported PNG and the reference recording by
SHA-256 and size. The private HTML embeds those local sources and makes
no external requests. Keep it private. The public code ZIP contains only
code and import metadata, not the game images or recording.
