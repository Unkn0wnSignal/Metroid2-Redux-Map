; ============================================================================
;  ssA.asm  -  colour/graphics helper for the SAMUS DATA / SAVE SELECT screen (Redux+Map v0.9 beta)
; ============================================================================
;  Placed at $6500 in ROM bank 22 ($16) (free space in Redux). The bank is selected by
;  the ROM0 stub in rom0_stubs.asm, which then calls ssA_extra with
;  HL = ssA_tiles.
;
;  WHAT IT DOES (called once, when the screen is first drawn):
;   1. clear the scroll registers [$C205]/[$C206], save LCDC ([$FF40]) and
;      turn the LCD off via the ROM0 helper $0504 (so VRAM can be written
;      freely);
;   2. ssA_tiles table : list of  <dest address .dw> <16 tile bytes>  records,
;      ended by a 0 word. Copies the custom tiles (Map Hack font/portrait
;      tiles, plus Redux-fixes such as the redrawn digit "4") into VRAM;
;   3. clears the BG map $9800-$9BFF in VRAM bank 1 (= the GBC attribute
;      map) so every tile starts with palette 0;
;   4. ssA_attr table : records  <addr .dw> <count> <attr>  that write the
;      palette number of each portrait tile (see portrait layout below);
;   5. writes the 8 BG palettes ($FF68/$FF69, auto-increment) and OBJ
;      palettes ($FF6A/$FF6B), including OBJ palette 7 which Redux's sprite
;      code uses for white text;
;   6. restores LCDC (LCD back on) and returns.
;
;  GBC colour format: RGB macro = 15-bit BGR (5 bits per channel, 0..31).
;  Each palette = 4 colours = 8 bytes.
;
;  PORTRAIT LAYOUT (SAMUS DATA screen, 3x3 tiles $80-$88 at map $9822..$9864,
;  repeated for each of the 3 slots at +$A0 rows):
;       tile:  80 81 82       palette attr:  7 1 7
;              83 84 85                      2 7 3
;              86 87 88                      4 5 6
;  Visor rim and cannon arm use tuned greens (BG palettes 1 and 2).
; ============================================================================

MACRO RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM
SECTION "ssA", ROMX[$6500], BANK[1]   ; placed at $6500 of bank 22 by build.py
ssA_extra:
    xor a
    ld [$c205], a
    ld [$c206], a
    ldh a, [$40]
    push af
    push hl
    call $0504
    pop hl
.t: ld a, [hl+]
    ld e, a
    ld a, [hl+]
    ld d, a
    or e
    jr z, .done
    ld b, 16
.c: ld a, [hl+]
    ld [de], a
    inc de
    dec b
    jr nz, .c
    jr .t
.done:
    ld a, 1
    ldh [$4f], a
    ld hl, $9800
    ld bc, $0400
.f: xor a
    ld [hl+], a
    dec bc
    ld a, b
    or c
    jr nz, .f
    ld hl, ssA_attr
.at: ld a, [hl+]
    ld e, a
    ld a, [hl+]
    ld d, a
    or e
    jr z, .atdone
    ld a, [hl+]
    ld b, a
    ld a, [hl+]
.ar: ld [de], a
    inc de
    dec b
    jr nz, .ar
    jr .at
.atdone:
    xor a
    ldh [$4f], a
    ld a, $80
    ldh [$68], a
    ld hl, ssA_bgpal
    ld b, 64
.p: ld a, [hl+]
    ldh [$69], a
    dec b
    jr nz, .p
    ld a, $80
    ldh [$6a], a
    ld hl, ssA_objpal
    ld b, 16
.q: ld a, [hl+]
    ldh [$6b], a
    dec b
    jr nz, .q
    ld a, $b8
    ldh [$6a], a
    ld hl, ssA_obj7
    ld b, 8
.q7: ld a, [hl+]
    ldh [$6b], a
    dec b
    jr nz, .q7
    pop af
    ldh [$40], a
    ret
ssA_obj7:
    RGB 0,0,0
    RGB 31,31,31
    RGB 31,31,31
    RGB 31,31,31
ssA_bgpal:
    ; BG pal 0: slot-screen text (black, white, light blue, blue)
    RGB 0,0,0
    RGB 31,31,31
    RGB 19,23,29
    RGB 0,11,22
    ; BG pal 1: portrait tile 81 (visor): black, body red, VISOR RIM GREEN (idx2), visor glass pale lime (idx3)
    RGB 0,0,0
    RGB 27,6,4
    RGB 16,27,4
    RGB 28,31,14
    ; BG pal 2: portrait tile 83 (arm cannon): black, CANNON DARK GREEN (idx1), orange, pale lime
    RGB 0,0,0
    RGB 9,18,2
    RGB 29,13,3
    RGB 25,31,10
    ; BG pal 3: portrait tile 85
    RGB 0,0,0
    RGB 19,5,4
    RGB 28,9,4
    RGB 31,22,5
    ; BG pal 4: portrait tile 86 (idx3 = pale lime for the cannon end)
    RGB 0,0,0
    RGB 22,5,3
    RGB 31,17,4
    RGB 26,31,9
    ; BG pal 5: portrait tile 87
    RGB 0,0,0
    RGB 16,4,3
    RGB 29,10,3
    RGB 31,27,9
    ; BG pal 6: portrait tile 88
    RGB 0,0,0
    RGB 19,5,2
    RGB 29,10,3
    RGB 31,25,8
    ; BG pal 7: portrait tiles 80/82/84 (idx3 = yellow-lime, shared by chest highlight and visor neck)
    RGB 0,0,0
    RGB 27,6,4
    RGB 31,21,4
    RGB 29,31,11
ssA_objpal:
    ; OBJ pal 0: cursor arrow, slot numbers (white)
    RGB 0,0,0
    RGB 31,31,31
    RGB 31,31,31
    RGB 31,31,31
    ; OBJ pal 1: second cursor palette (white)
    RGB 0,0,0
    RGB 31,31,31
    RGB 31,31,31
    RGB 31,31,31
ssA_attr:
    dw $9822
    db 1, 7
    dw $9823
    db 1, 1
    dw $9824
    db 1, 7
    dw $9842
    db 1, 2
    dw $9843
    db 1, 7
    dw $9844
    db 1, 3
    dw $9862
    db 1, 4
    dw $9863
    db 1, 5
    dw $9864
    db 1, 6
    dw $98c2
    db 1, 7
    dw $98c3
    db 1, 1
    dw $98c4
    db 1, 7
    dw $98e2
    db 1, 2
    dw $98e3
    db 1, 7
    dw $98e4
    db 1, 3
    dw $9902
    db 1, 4
    dw $9903
    db 1, 5
    dw $9904
    db 1, 6
    dw $9962
    db 1, 7
    dw $9963
    db 1, 1
    dw $9964
    db 1, 7
    dw $9982
    db 1, 2
    dw $9983
    db 1, 7
    dw $9984
    db 1, 3
    dw $99a2
    db 1, 4
    dw $99a3
    db 1, 5
    dw $99a4
    db 1, 6
    dw 0
INCLUDE "ssA_tiles.inc"
