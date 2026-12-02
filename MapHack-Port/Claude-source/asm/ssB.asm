; ============================================================================
;  ssB.asm  -  colour/graphics helper for the INPUT NAME screen (Redux+Map v0.9 beta)
; ============================================================================
;  Placed at $6500 in ROM bank 21 ($15) (free space in Redux). The bank is selected by
;  the ROM0 stub in rom0_stubs.asm, which then calls ssB_extra with
;  HL = ssB_tiles.
;
;  WHAT IT DOES (called once, when the screen is first drawn):
;   1. clear the scroll registers [$C205]/[$C206], save LCDC ([$FF40]) and
;      turn the LCD off via the ROM0 helper $0504 (so VRAM can be written
;      freely);
;   2. ssB_tiles table : list of  <dest address .dw> <16 tile bytes>  records,
;      ended by a 0 word. Copies the custom tiles (Map Hack font/portrait
;      tiles, plus Redux-fixes such as the redrawn digit "4") into VRAM;
;   5. writes the 8 BG palettes ($FF68/$FF69, auto-increment) and OBJ
;      palettes ($FF6A/$FF6B), including OBJ palette 7 which Redux's sprite
;      code uses for white text;
;   6. restores LCDC (LCD back on) and returns.
;
;  GBC colour format: RGB macro = 15-bit BGR (5 bits per channel, 0..31).
;  Each palette = 4 colours = 8 bytes.
; ============================================================================

MACRO RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM
SECTION "ssB", ROMX[$6500], BANK[1]   ; placed at $6500 of bank 21 by build.py
ssB_extra:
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
    xor a
    ldh [$4f], a
    ld a, $80
    ldh [$68], a
    ld hl, ssB_bgpal
    ld b, 16
.p: ld a, [hl+]
    ldh [$69], a
    dec b
    jr nz, .p
    ld a, $80
    ldh [$6a], a
    ld hl, ssB_objpal
    ld b, 16
.q: ld a, [hl+]
    ldh [$6b], a
    dec b
    jr nz, .q
    ld a, $b8
    ldh [$6a], a
    ld hl, ssB_obj7
    ld b, 8
.q7: ld a, [hl+]
    ldh [$6b], a
    dec b
    jr nz, .q7
    pop af
    ldh [$40], a
    ret
ssB_obj7:
    RGB 0,0,0
    RGB 31,31,31
    RGB 31,31,31
    RGB 31,31,31
ssB_bgpal:
    RGB 0,0,0
    RGB 31,31,31
    RGB 19,23,29
    RGB 0,11,22
    RGB 0,0,0
    RGB 31,31,31
    RGB 19,23,29
    RGB 0,11,22
ssB_objpal:
    RGB 0,0,0
    RGB 22,6,8
    RGB 30,14,16
    RGB 31,31,31
    RGB 0,0,0
    RGB 22,6,8
    RGB 30,14,16
    RGB 31,31,31
INCLUDE "ssB_tiles.inc"
