# ============================================================================
#  patches.py  -  STAGE 2 patch list:  "stage-1 ROM" -> Metroid 2 (Redux+Map v0.999)
# ============================================================================
#  Each entry is  (file_offset, expected_old_hex, new_hex, "why")  and is applied
#  to the stage-1 ROM by build.py, which refuses to patch if the old bytes are
#  not what is expected (so a wrong base ROM is caught immediately).
#
#  Offsets are FILE offsets. bank N, address A  ->  N*0x4000 + (A-0x4000) for N>0.
#  Code that is assembled from the .asm files (ROM0 stubs, bank-1 name stub,
#  ssA / ssB helpers) is NOT listed here; build.py assembles and injects it.
#  Checksums ($014D header, $014E-F global) are recomputed by build.py.
# ============================================================================
PATCHES = []
def P(off, old, new, why):
    PATCHES.append((off, bytes.fromhex(old), bytes.fromhex(new), why))

# ---------------------------------------------------------------------------
# 1. GAME-MODE DISPATCH TABLE (ROM0 $0312, 2 bytes per mode, used by rst $28)
# ---------------------------------------------------------------------------
#  Modes $0F / $10 / $11 are re-pointed at the new ROM0 stubs in rom0_stubs.asm
#  ($3AC1 minigame, $3A6D name_screen, $3A95 scroller).  Mode $0A already
#  pointed at $3A2E (slot_screen).
P(0x330, '8f3aa33a013b', 'c13a6d3a953a', 'dispatch table: mode $0F->$3AC1 minigame, $10->$3A6D name screen, $11->$3A95 scroller')

# ---------------------------------------------------------------------------
# 2. BANK 1 : createNewSave hook (stub itself is in bank1_name_stub.asm)
# ---------------------------------------------------------------------------
P(0x4eb4, '3e02e09bc9', 'c3c57a0000', 'createNewSave tail "ld a,2;ldh [$9b],a;ret" -> "jp $7AC5; nop; nop" (copies typed name, see bank1_name_stub.asm)')

# ---------------------------------------------------------------------------
# 3. BANK 5 : title-screen menu now enters the SAVE SELECT (mode $0A) screen
# ---------------------------------------------------------------------------
#  was: ld a,$15 / ld [$cec0],a / ld a,$12 / ld [$cedc],a   (start-game path)
#  now: ld a,$0A / ldh [$9b],a / ld a,$FF / ld [$d07e],a / ret
#  [$FF9B]=game mode, [$D07E]=screen state ($FF = "needs full setup").
P(0x17084, '15eac0ce3e12eadcce', '0ae09b3effea7ed0c9', 'title menu START -> game mode $0A (SAMUS DATA slot screen), reset screen state')

# ---------------------------------------------------------------------------
# 4. BANK 4 : audio engine + song data from the Map Hack  (see DOCUMENTATION.md)
# ---------------------------------------------------------------------------
#  The Map Hack adds songs $21-$23 (minigame music etc.), new SFX and a new
#  "cp $24" song-count limit in bank 4. Redux's bank 4 differed from vanilla
#  in only 3 song-data bytes, so the Map Hack bank is used whole:
#  4 bytes at $4004 (song table entry) + 15603 bytes from $42B9 (engine).
P(0x10004, '7b47c352', '8947c360', 'bank 4 song table: jump target moved by Map Hack audio engine')

BANK4_ENGINE = ('data/bank4_audio_engine.bin', 0x102b9, 15603, 'dbb62a6b021ad388a9d15d83ebb28b43da873018d47c55646a143336a4122d45')  # (file, offset, length, old-bytes sha256)

# ---------------------------------------------------------------------------
# 5. BANK 19 / 25 : minigame graphics + tables (Map Hack data, adjusted)
# ---------------------------------------------------------------------------
#  Same invader-sprite tile data exists in two banks ($4673 in bank 19,
#  $5733 in bank 25): 7 bytes redrawn.
P(0x4c673, '003c007e3cff18', '243c3c7e7effff', 'minigame invader sprite tile pixels (copy in bank 19)')
P(0x65733, '003c007e3cff18', '243c3c7e7effff', 'minigame invader sprite tile pixels (copy in bank 25)')
#  Three 20-byte rows of tile ids ($55-$5A, $AF = filler): the sequence was
#  re-ordered so the ids start with the $AF filler.
P(0x4dc40, '5959595757575858585a5a5a555555565656afaf', 'afafaf5555555656565757575858585959595a5a', 'minigame row table 1 re-ordered')
P(0x4dc60, '5a5a5a5a59595959585858585757575756565656', 'afafaf5555555656565757575858585959595a5a', 'minigame row table 2 re-ordered')
P(0x4dc80, '5a5a5a5a59595959585858585757575756565656', 'afafaf5555555656565757575858585959595a5a', 'minigame row table 3 re-ordered')
P(0x6414a, 'be0ebe0e', 'e244e244', 'bank 25 minigame data: two 16-bit values $0EBE -> $44E2')

# ---------------------------------------------------------------------------
# 6. BANK 23 : Map Hack screens ported to Redux
# ---------------------------------------------------------------------------
#  Bank 23 holds the Map Hack's slot screen / name screen / minigame code.
#  Because the code is the Map Hack's own, changes are limited to the
#  differences between the two ROMs:
#   (a) ROM0 helper addresses differ        -> call retargets
#   (b) Redux's save slot is 2 bytes larger -> every slot-field read is +2
#   (c) a 16-byte digit table moved         -> "ld hl,$20B3" -> "ld hl,$222C"
#   (d) minigame exit / death behaviour     -> see ROM0 minigame stub

P(0x5d3cb, '66', '90', 'call $0366 -> call $0390 (ROM0 helper moved in Redux)')
P(0x5d3d6, 'da04', '0405', 'call $04DA -> call $0504 (LCD-off + wait helper, Redux address)')
P(0x5d3fa, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5d440, '20a067cd9a53fa1f', '22a067cd9a53fa21', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d459, '21', '23', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d46e, '1fa0fe052810fa1f', '21a0fe052810fa21', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d49a, '25a06fcd9353fa24', '27a06fcd9353fa26', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d4ac, '23a06fcd9353fa22', '25a06fcd9353fa24', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d4be, '29a067fa2da06fbc2004fa29a06fcd9a5313fa1e', '2ba067fa2fa06fbc2004fa2ba06fcd9a5313fa20', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d4e9, '1e', '20', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d4fe, '1e', '20', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d513, '1e', '20', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d526, '1d', '1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d539, '1d', '1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d54c, '1d', '1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d577, '1d', '1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d58a, '1d', '1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d59d, '1d', '1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d5b0, '1d', '1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d5c3, '30', '32', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d5cf, '32', '34', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d5ee, '31', '33', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d601, '1fa0fe052021fa22a0fe50201afa23a0fe022013fa1d', '21a0fe052021fa24a0fe50201afa25a0fe022013fa1f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d629, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5d66f, '60a067cd9a53fa5f', '62a067cd9a53fa61', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d688, '61', '63', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d69d, '5fa0fe052810fa5f', '61a0fe052810fa61', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d6c9, '65a06fcd9353fa64', '67a06fcd9353fa66', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d6db, '23a06fcd9353fa22', '25a06fcd9353fa24', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d6ed, '69a067fa6da06fbc2004fa69a06fcd9a5313fa5e', '6ba067fa6fa06fbc2004fa6ba06fcd9a5313fa60', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d718, '5e', '60', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d72d, '5e', '60', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d742, '5e', '60', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d755, '5d', '5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d768, '5d', '5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d77b, '5d', '5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d7a6, '5d', '5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d7b9, '5d', '5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d7cc, '5d', '5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d7df, '5d', '5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d7f2, '70', '72', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d7fe, '72', '74', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d81d, '71', '73', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d830, '5fa0fe052021fa62a0fe50201afa63a0fe022013fa5d', '61a0fe052021fa64a0fe50201afa65a0fe022013fa5f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d858, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5d89e, 'a0a067cd9a53fa9f', 'a2a067cd9a53faa1', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d8b7, 'a1', 'a3', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d8cc, '9fa0fe052810fa9f', 'a1a0fe052810faa1', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d8f8, 'a5a06fcd9353faa4', 'a7a06fcd9353faa6', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d90a, '23a06fcd9353fa22', '25a06fcd9353fa24', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d91c, 'a9a067faada06fbc2004faa9a06fcd9a5313fa9e', 'aba067faafa06fbc2004faaba06fcd9a5313faa0', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d947, '9e', 'a0', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d95c, '9e', 'a0', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d971, '9e', 'a0', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d984, '9d', '9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d997, '9d', '9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d9aa, '9d', '9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d9d5, '9d', '9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d9e8, '9d', '9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5d9fb, '9d', '9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5da0e, '9d', '9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5da21, 'b0', 'b2', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5da2d, 'b2', 'b4', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5da4c, 'b1', 'b3', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5da5f, '9fa0fe052021faa2a0fe50201afaa3a0fe022013fa9d', 'a1a0fe052021faa4a0fe50201afaa5a0fe022013fa9f', "save-slot field offset +2 (Redux slot layout is 2 bytes bigger than the Map Hack's)")
P(0x5db65, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5dc48, 'da04', '0405', 'call $04DA -> call $0504 (LCD-off + wait helper, Redux address)')
P(0x5dc54, 'ec3e', 'a73a', 'call $3EEC -> call $3AA7 (title palette re-init stub, ROM0, see title_palette_fix)')
P(0x5dd2a, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5dd3d, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5dd50, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5de26, 'b320', '2c22', 'ld hl,$20B3 -> ld hl,$222C (16-byte digit/offset table lives at $222C in Redux ROM: 01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F)')
P(0x5e099, 'da04', '0405', 'call $04DA -> call $0504 (LCD-off + wait helper, Redux address)')
P(0x5e4ab, 'd6cefe0fca', '81c4a700c2', 'minigame exit/death condition (see rom0_stubs.asm: minigame, game_over_text) - was: ld a,[$CED6]; cp $0F; jp z,$65CE   now: ld a,[$C481]; and a; nop; jp nz,$65CE  (test the death countdown instead of "explosion SFX playing")')
P(0x5e5be, 'd6cefe0fc83e0fead5ce', '81c4a700c03e0fcdf13a', 'minigame exit/death condition (see rom0_stubs.asm: minigame, game_over_text) - was: ld a,[$CED6]; cp $0F; ret z; ld a,$0F; ld [$CED5],a   now: ld a,[$C481]; and a; nop; ret nz; ld a,$0F; call $3AF1  (game_over_text: sets the explosion request AND draws GAME OVER)')
P(0x5e6e2, 'd6cefe0fc8', '81c4a700c0', 'minigame exit/death condition (see rom0_stubs.asm: minigame, game_over_text) - was: ld a,[$CED6]; cp $0F; ret z   now: ld a,[$C481]; and a; nop; ret nz  (same countdown test)')

# ---------------------------------------------------------------------------
# 6b. BANK 25 : v0.999 FIX - locked-map wave colours on areas 3+ (see CHANGELOG.md)
# ---------------------------------------------------------------------------
#  BUG: the Map Hack keeps one "map unlocked" bit per area in [$C4D8].  Two
#  routines turn the current map index [$C47B] into a bit number with a small
#  (index, bit) table: bank 25 $448A (used when a save point unlocks a map) and
#  $47A4 (used by the palette routine at $47B2 to decide "locked => give the
#  waves their own colours").  The screen set-up code in bank 19 ($5D49-$5FEF)
#  tests DIFFERENT bits for some indexes: index 4 -> bit 2, 8 and 9 -> bit 3,
#  $E -> bit 6, and $F is always locked.  The tables listed none of those, so
#  they fell back to bit 0 ("area 1 unlocked").  Once area 1's map was unlocked
#  the palette routine believed the screen was unlocked, skipped the locked-map
#  palette and the waves came out in the wrong colours (and a save point in
#  those areas would have set the wrong bit).  Areas 1-2 happened to be listed
#  correctly, so only area 3 onward looked wrong.
#  FIX: one corrected table in the unused space at bank 25 $7A90 (12 pairs, last
#  pair $0D,$06 ends the search), and both routines re-pointed at it.
P(0x67a90, '00' * 24, '0201' '0402' '0502' '0603' '0703' '0803' '0903' '0a04' '0c05' '0e06' '0f07' '0d06', 'fix: corrected (map index, unlock bit) table')
P(0x64448, '8a44', '907a', 'fix: unlock routine "ld hl,$448A" -> corrected table at $7A90')
P(0x6477d, 'a447', '907a', 'fix: palette routine "ld hl,$47A4" -> corrected table at $7A90')

# ---------------------------------------------------------------------------
# 6c. FIX - map/pause flag moved out of the sprite-overflow zone
# ---------------------------------------------------------------------------
#  BUG ("some textures turn white until you pause"): the Map Hack keeps a flag
#  "map/pause screen active" in WRAM $C0A0.  $C000-$C09F is the sprite (OAM)
#  buffer; the game's sprite writers have no limit check, so when more than 40
#  sprites are drawn in one frame (typically ice beam shots + enemies) the
#  surplus bytes land on $C0A0.  The extra byte is non-zero for one frame, the
#  VBlank / LCD-interrupt code believes the map is open and overwrites the
#  background palette with the map palette; nothing restores it until the next
#  pause.  (Sprites past 40 are never shown on the Game Boy, so vanilla did not
#  care; the Map Hack's variable sat in the spill-over area.)
#  FIX: the flag now lives in HRAM $FFDD (verified unused).  Same opcode, only
#  the 16-bit address operand changes: $C0A0 -> $FFDD, in all 5 places that use it.
P(0x176,   'a0c0', 'ddff', 'fix: VBlank handler "ld a,[$C0A0]" -> "ld a,[$FFDD]" (map flag moved out of OAM overflow zone)')
P(0x3f4e,  'a0c0', 'ddff', 'fix: MH_palUpdate (ROM0) "ld a,[$C0A0]" -> "ld a,[$FFDD]"')
P(0x644fb, 'a0c0', 'ddff', 'fix: bank 25 map entry "ld [$C0A0],a" (flag := 1) -> $FFDD')
P(0x6461b, 'a0c0', 'ddff', 'fix: bank 25 map exit "ld [$C0A0],a" (flag := 0) -> $FFDD')
P(0x64819, 'a0c0', 'ddff', 'fix: bank 25 pause handler "ld a,[$C0A0]" -> $FFDD')

# ---------------------------------------------------------------------------
# 7. BANK 21 / 22 / ROM0 / header : generated, not listed here
# ---------------------------------------------------------------------------
#  * ROM0 $3A2E-$3B13           <- asm/rom0_stubs.asm
#  * bank 1 $7AC5-$7ADB         <- asm/bank1_name_stub.asm
#  * bank 22 $6500.. (ssA)      <- asm/ssA.asm (+ ssA_tiles.inc)
#  * bank 21 $6500.. (ssB)      <- asm/ssB.asm (+ ssB_tiles.inc)
#  * header/global checksum     <- recomputed


# ---------------------------------------------------------------------------
# REV 5/6: pause_gate decides the pause kind (Queen's room = plain freeze) (see pause_gate in rom0_stubs.asm)
# ---------------------------------------------------------------------------
#  tryPausing ($2D04) originally did, at $2D09:
#       ld a,[$D020] ; cp $13 ; ret z          (FA 20 D0  FE 13  C8)
#  It now does:
#       call pause_gate ($3A50) ; ret z ; nop ; nop   (CD 50 3A  C8  00 00)
#  pause_gate repeats the pose check and adds the Queen's-room check.
P(0x2D09, 'fa20d0fe13c8', 'cd503ac80000', 'tryPausing: call pause_gate (Queen room + faceScreen pose refuse pause)')

# ---------------------------------------------------------------------------
# REV 7 (v0.999): PLAIN-COLOUR CREDITS FONT  (end credits, "TEAM METROID ... PRODUCER ...")
# ---------------------------------------------------------------------------
#  Redux draws the credits font (bank 5 $4B70, 32 tiles of 16 bytes, 2 bits per pixel)
#  with two greys: colour 1 = light fill, colour 2 = dark shading on the right/lower
#  side of each stroke.  On screen that looks like stripy "garbage" colour.
#  Fix: for every tile of the font that uses palette 7 (the grey text palette,
#  see colorid_creditsFont at bank 5 $6750), every colour-2 pixel becomes colour 1.
#  In bit-plane terms (per row: low byte, high byte):  low' = low | high ,  high' = 0.
#  The four tiles that use palette 3 (the red "- -" marks) are left alone.
#  Result: plain light-grey letters, same shape, no dark shading.
P(0x14B70, '3800442886408442bc428442c6000000', '38006c00c600c600fe00c600c6000000', 'credits font tile 0: dark shading -> light fill')
P(0x14B80, 'ec1086408442bc4082448442bc400000', 'fc00c600c600fc00c600c600fc000000', 'credits font tile 1: dark shading -> light fill')
P(0x14B90, '3408422480408040804002642c100000', '3c006600c000c000c00066003c000000', 'credits font tile 2: dark shading -> light fill')
P(0x14BA0, 'e81084488244844286408c40b8400000', 'f800cc00c600c600c600cc00f8000000', 'credits font tile 3: dark shading -> light fill')
P(0x14BB0, 'fa0480408040986080408040f6080000', 'fe00c000c000f800c000c000fe000000', 'credits font tile 4: dark shading -> light fill')
P(0x14BC0, 'fa0480408040986080408040c0000000', 'fe00c000c000f800c000c000c0000000', 'credits font tile 5: dark shading -> light fill')
P(0x14BD0, '320c402080408e408442046236080000', '3e006000c000ce00c60066003e000000', 'credits font tile 6: dark shading -> light fill')
P(0x14BE0, 'c600844284429c6284428442c6000000', 'c600c600c600fe00c600c600c6000000', 'credits font tile 7: dark shading -> light fill')
P(0x14BF0, '3408100810081008100810083c000000', '3c00180018001800180018003c000000', 'credits font tile 8: dark shading -> light fill')
P(0x14C00, '1c02080408040804c804884430480000', '1e000c000c000c00cc00cc0078000000', 'credits font tile 9: dark shading -> light fill')
P(0x14C10, 'c60088449048a05088708458ca040000', 'c600cc00d800f000f800dc00ce000000', 'credits font tile 10: dark shading -> light fill')
P(0x14C20, 'c00080408040804080408040f20c0000', 'c000c000c000c000c000c000fe000000', 'credits font tile 11: dark shading -> light fill')
P(0x14C30, 'c402a04ec43aac5294428442c6000000', 'c600ee00fe00fe00d600c600c6000000', 'credits font tile 12: dark shading -> light fill')
P(0x14C40, 'c600a442d422a45a944a8846c6000000', 'c600e600f600fe00de00ce00c6000000', 'credits font tile 13: dark shading -> light fill')
P(0x14C50, '7408824484428442844286401c600000', '7c00c600c600c600c600c6007c000000', 'credits font tile 14: dark shading -> light fill')
P(0x14C60, 'ec108640844286409c608040c0000000', 'fc00c600c600c600fc00c000c0000000', 'credits font tile 15: dark shading -> light fill')
P(0x14C70, '78048244844284429a4484483a400000', '7c00c600c600c600de00cc007a000000', 'credits font tile 16: dark shading -> light fill')
P(0x14C80, 'ec10864086408448b8408458ca040000', 'fc00c600c600cc00f800dc00ce000000', 'credits font tile 17: dark shading -> light fill')
P(0x14C90, '6810844880407c000204c6006c100000', '7800cc00c0007c000600c6007c000000', 'credits font tile 18: dark shading -> light fill')
P(0x14CA0, '7a041008100810081008100818000000', '7e001800180018001800180018000000', 'credits font tile 19: dark shading -> light fill')
P(0x14CB0, 'c600844284428442844286405c200000', 'c600c600c600c600c600c6007c000000', 'credits font tile 20: dark shading -> light fill')
P(0x14CC0, 'c6008442844286404824281010000000', 'c600c600c600c6006c00380010000000', 'credits font tile 21: dark shading -> light fill')
P(0x14CD0, 'c60084429442ac52847aa04ec6000000', 'c600c600d600fe00fe00ee00c6000000', 'credits font tile 22: dark shading -> light fill')
P(0x14CE0, 'c600aa44106c28104438826cc6000000', 'c600ee007c0038007c00ee00c6000000', 'credits font tile 23: dark shading -> light fill')
P(0x14CF0, '6204442246202c101008100818000000', '6600660066003c001800180018000000', 'credits font tile 24: dark shading -> light fill')
P(0x14D00, 'ee10020c140820185020a040f6080000', 'fe000e001c0038007000e000fe000000', 'credits font tile 25: dark shading -> light fill')

# ---------------------------------------------------------------------------
# REV 8 (v0.999): THE END screen - the ":" in "TIME 02:54"
# ---------------------------------------------------------------------------
#  Credits numbers font (bank 5 $4F70), tile 20 = the ":" between minutes and seconds.
#  It was drawn in colour 2 (dark brown, hard to see next to the green digits and the
#  grey "TIME").  It now uses colour 1 of the same palette (light grey), like "TIME".
#  Bit planes: low' = low | high, high' = 0.  Palette/attributes are not touched.
P(0x150B0, '00000018001800000000001800180000', '00001800180000000000180018000000', 'credits numbers tile 20 (colon): colour 2 -> 1')
