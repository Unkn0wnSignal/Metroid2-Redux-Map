# Changelog

## v0.9 beta - revision 3
**Fixed: background textures turning white/blue after firing the ice beam
(until you pause and unpause).**

Cause:
* The Map Hack stores a flag "map/pause screen is open" in WRAM byte $C0A0.
  Whenever that flag is non-zero, the VBlank handler and the LCD interrupt
  rewrite the background palette with the map's blue/white palette.
* $C000-$C09F is the sprite (OAM) buffer: 40 sprites x 4 bytes. The game's
  sprite writers have no limit check, so if more than 40 sprites are queued in
  one frame (ice-beam shots + enemies + Samus) the surplus lands on $C0A0 for
  that frame. The Game Boy never shows sprites 41+, so vanilla never noticed.
* For that one frame the game thought the map was open, wrote the map palette
  into the background, and nothing restored the area palette until the next
  pause. I reproduced the mechanism by forcing $C0A0 to 1 for a single frame.

Change (5 two-byte patches, `stage2/patches.py` section "6c"):
* The flag now lives in HRAM $FFDD (an unused byte) instead of $C0A0. The
  opcodes are unchanged, only the address operand: $C0A0 -> $FFDD in the five
  places that use it (VBlank handler, MH_palUpdate, map entry, map exit, pause
  handler).
* Checked: identical screens and RAM over 150 random-input gameplay segments;
  pause, Samus screen and map open/close behave as in v0.9 beta.

Note: the other Map Hack variables just above $C0A0 ($C0A1-$C0B0 saved palette,
$C0F1-$C0F6) share the same spill-over area. They are only read after being
written during a pause, so they are not affected in practice; moving them is
possible if you ever see a problem there.

## v0.9 beta - revision 2
**Fixed: locked-map "waves" screen had the wrong colours from area 3 onward**
("FIND SAVE POINT TO UNLOCK MAP" screen).

Cause (all in Map Hack bank 25, ROM bank 25 of this build):
* The Map Hack stores one "map unlocked" flag per area in the byte at $C4D8.
* Two routines convert the current map index ($C47B) to the flag number using a
  small (index, flag) table: the one that runs when a save point unlocks a map
  (table at bank 25 $448A) and the palette routine that decides whether the
  locked-map colours are needed (table at $47A4).
* The map screens in bank 19 look at different flags than those tables for some
  map indexes (index 4 -> flag 2, indexes 8 and 9 -> flag 3, index $E -> flag 6,
  index $F always locked).  The tables did not list them, so they fell back to
  flag 0 (= area 1).  As soon as area 1's map was unlocked, the palette routine
  thought the area-3 map was unlocked too, skipped the locked-map colours, and
  the waves were drawn with the wrong colour order and black edges.  Areas 1-2
  were listed correctly, which is why only level 3 and later looked wrong.

Change (3 small byte patches, `stage2/patches.py` section "6b"):
* New, corrected (index, flag) table at bank 25 $7A90 (unused space).
* Both routines now point at it ($448A -> $7A90 and $47A4 -> $7A90).
* Side effect (intended): a save point in those areas now sets the flag the map
  screen actually checks, so unlock and display agree.
* Nothing else changes; areas 1-2 behave exactly as in v0.9 beta.

Not changed: the ice-beam "white textures" report is being investigated
separately.

## v0.9 beta - revision 1 (first release candidate)
First release: Metroid2-Redux + Map Hack v0.9 beta port.
