# Changelog

## v0.999  (final name; includes the changes of "v0.9 beta - revision 6" plus the one below)
**Changed: the end-credits font is now plain colour.** The credits letters had two greys
(light fill plus dark shading on one side of each stroke), which looked stripy on screen.

* Redux draws the credits font (bank 5 $4B70, 32 tiles) with colour 1 = light fill and
  colour 2 = dark shading. Every colour-2 pixel of the 28 grey-text tiles (palette 7) is now
  colour 1 (bit planes: low' = low | high, high' = 0). The 4 red "- -" mark tiles
  (palette 3) are untouched. Result: plain light-grey letters of the same shape.
* stage2/patches.py: 26 small commented byte patches (only tiles that actually change).
* THE END screen: the ":" in "TIME 02:54" (credits numbers font, tile 20) was dark brown and
  hard to see; it is now the same light grey as the word "TIME" (1 more byte patch).
  The word "TIME" uses the credits font, so the plain-colour fix above covers it.
* Checked in the emulator with your credits state ("TEAM METROID" screen): before = stripy,
  after = solid light grey. Nothing else in the ROM changed.
* The tester finished a full playthrough without issue, so the "beta" label is dropped:
  the build is named v0.999. Older entries below keep their original names.
* build.py: EXPECT_V10_SHA256 updated (see README for the checksums).

## v0.9 beta - revision 6
**Pausing in the final fight (Queen Metroid) now works.** Revision 5 only ignored Start
there (so "you can't pause at all"); revision 6 gives a plain freeze-pause instead.

How it works:
* The Map Hack's map pause screen still cannot run in the Queen's room (see revision 5).
  So in that room Start does not open the map: the game just freezes until Start is
  pressed again, and then carries on. Nothing is redrawn or reloaded, so the fight is
  untouched. No map in that room; music keeps playing while frozen.
* asm/rom0_stubs.asm, pause_gate ($3A50, still inside the old 29-byte slot): pose
  faceScreen -> refuse (as before); not Queen's room -> normal map pause; Queen's room
  -> loop "halt; read joypad (main_readInput $2452); wait for Start" then return.
  The caller patch at $2D09 (stage2/patches.py) is unchanged from revision 5.
* Verified in the emulator with your boss state: after Start the picture is identical
  60 frames later (frozen), a second Start resumes the fight; map pause still opens in
  normal rooms (areas 3 and 6 states).
* build.py: EXPECT_V10_SHA256 updated to the revision-6 ROM.

## v0.9 beta - revision 5
**Fixed: pressing Start in the final fight (Queen Metroid's room) gave a blank screen
and the game looked frozen.** Start is now cleanly ignored there.

Cause:
* Redux deliberately allows pausing in the Queen's room (queen_roomFlag [$D08B] == $11).
* The Map Hack's pause screen is not the vanilla one: it loads the map tiles over VRAM
  and rebuilds the window. The Queen's room cannot take that (her graphics share the
  VRAM and the room has its own screen setup), so the map never drew. The screen was
  black (palette shadow [$D07E] stuck at $FF) while the game sat in the pause code.
* Vanilla Metroid II and the original Map Hack do not allow pausing there at all.

Change:
* ROM0 $2D09 (tryPausing): "ld a,[$D020] / cp $13 / ret z" -> "call pause_gate / ret z / nop / nop".
* asm/rom0_stubs.asm: new pause_gate at $3A50 (reuses the dead legacy_minigame slot, all
  later stub addresses unchanged). It refuses the pause (Z set) if [$D08B] == $11 or the
  old pose check ($D020 == $13) applies.
* stage2/patches.py: the 6-byte patch at $2D09, commented.
* Everywhere else pausing / map / minigame behave as before. Checked in the emulator with
  your boss state (game keeps running after Start) and a normal room (map opens).
* build.py: EXPECT_V10_SHA256 updated to the revision-5 ROM (bda682f7...13dc2).
* Side effect to know: you cannot pause during the Queen fight (same as the original game).

## v0.9 beta - revision 4
**Fixed: the Samus portrait on SAVE SELECT (SAMUS DATA) looked wrong in a slot whose
save has the Varia suit** (yellow-green wash over the whole suit).

Cause:
* The Map Hack swaps in a different portrait for a slot that has the Varia suit: four
  tiles ($5B-$5E, the shoulders, helmet and chest top) replace $80,$81,$82,$84.
* The colours of the portrait are fixed per screen position (BG palettes 1 and 7,
  see asm/ssA.asm), tuned for the power-suit tiles. The Varia art uses the four
  colour numbers the other way round (colour 3 = outline, colour 1 = highlight;
  the power suit uses 1 = outline, 3 = highlight), so colour 3 (pale lime) flooded
  the Varia suit.

Change (asm/ssA_tiles.inc, the four records for $95B0-$95E0 = tiles $5B-$5E):
* Colour numbers 1 and 3 are swapped in the pixel data of those four tiles
  (plane-0 byte unchanged, plane-1 byte := plane-1 XOR plane-0). No palette,
  attribute or code change; the power-suit portrait is untouched.
* Result: red/orange suit, yellow shoulders and a lime visor, like the power suit.
* Only these 30 data bytes (plus the ROM checksum) differ from revision 3.
  Verified by loading a real save (Varia in slot 1) in the emulator and comparing the
  screen before/after: only the Varia portrait changed.
* build.py: EXPECT_V10_SHA256 updated to the revision-4 ROM
  (39e30a45...5143).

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
