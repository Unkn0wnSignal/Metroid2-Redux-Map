; ============================================================================
;  rom0_stubs.asm  -  ROM0 trampolines for the Map Hack screens (Redux+Map v0.999)
; ============================================================================
;  Lives in ROM0 at $3A2E-$3B10 (free space in the Redux ROM).
;
;  WHY THIS EXISTS
;  The Map Hack's extra screens live in ROM bank 23 ($17), the colour/graphics
;  helpers in banks 21/22 ($15/$16). Bank-switching code must run from ROM0
;  (the bank you are executing from disappears when you write $2100), so every
;  screen is reached through a small ROM0 stub that:
;     1. switches bank (writing both the MBC register $2100 and the game's
;        mirror $D04E, which the interrupt handlers use to restore the bank),
;     2. calls the real routine in the other bank,
;     3. optionally runs a colour-setup helper in another bank.
;  The game-mode dispatch table (rst $28 on [$FF9B], table at $0312) points at
;  these stubs:   mode $0A -> slot_screen   mode $0F -> minigame
;                 mode $10 -> name_screen   mode $11 -> scroller (unreachable)
;
;  NOTE ON $FF9B VALUES: the original game left modes $0A/$0F/$10/$11 unused
;  (Game Saved / Game Cleared leftovers); the Map Hack re-uses them.
;
;  Called helpers (all addresses are inside the ROM as built):
;     $03B2/$3DB2  ROM0  - bank 1 restore helper ("CLR": re-selects bank 1)
;     $0504        ROM0  - LCD off + wait helper (Redux address of MH's $04DA)
;     $53CA,$608E,$6269,$681C  bank 23 - screen routines ported from the Map Hack
;     $6500        bank 22/21 - ssA_extra / ssB_extra (see ss_*.asm)
;     $24D4        ROM0  - handleAudio_longJump (switches to bank 4, runs audio)
;     $7F9B        bank 23 - VRAM copy routine (waits for HBlank per byte)
; ============================================================================

DEF hBank EQU $D04E            ; game's mirror of the current ROM bank
DEF rROMB0 EQU $2100           ; MBC5 ROM bank register

SECTION "map_hack_stubs", ROM0[$3A2E]

; ----------------------------------------------------------------------------
; Mode $0A : SAMUS DATA (save slot) screen
; ----------------------------------------------------------------------------
;  1. remember the current screen-state byte [$D07E] ($93 = "already set up")
;  2. bank 23: run the Map Hack's slot screen setup ($53CA)
;  3. bank 22: if the screen was NOT already coloured, run ssA_extra with
;     HL = ssA tile table ($663F): loads tiles, clears the attribute map,
;     writes BG/OBJ palettes and the per-tile palette attributes.
slot_screen:
    ld a, [$D07E]
    push af
    ld a, $17                  ; bank 23
    ld [hBank], a
    ld [rROMB0], a
    call $53CA
    ld a, $16                  ; bank 22 (ssA)
    ld [hBank], a
    ld [rROMB0], a
    pop af
    cp $93
    ret z                      ; already coloured - nothing more to do
    ld hl, $663F               ; ssA_tiles
    call $6500                 ; ssA_extra
    ret

; ----------------------------------------------------------------------------
; pause_gate  (rev 5/6)  -  Start pressed: what kind of pause is this?
;                          (replaces the old dead legacy_minigame stub; same
;                          29-byte slot, padded)
; ----------------------------------------------------------------------------
;  WHY: Redux lets you pause in the Queen's room (queen_roomFlag [$D08B]==$11).
;  The Map Hack's pause screen is a different screen: it loads the map tiles
;  over VRAM and rebuilds the window, and the Queen's room cannot take that
;  (her graphics live in the same VRAM and the room has its own screen setup).
;  Rev 1-4: Start in the final fight gave a blank screen and a frozen-looking game.
;  Rev 5 simply ignored Start there; rev 6 (this) gives a plain freeze-pause there.
;
;  HOW: called from tryPausing (ROM0 $2D09) in place of its own
;       "ld a,[$D020] / cp $13 / ret z" check (pose faceScreen).
;       Returns Z SET = tryPausing must stop (do not open the map pause screen),
;       NZ = carry on with the normal (map) pause.  Only A and flags change.
;         * pose faceScreen ($13)            -> Z, no pause (Redux's own rule)
;         * not in the Queen's room          -> NZ, normal map pause
;         * Queen's room: freeze the game right here until Start is pressed again
;           (halt = wait for the next frame, then read the joypad ourselves
;           with main_readInput ($2452), since the main loop is not running),
;           then return Z so the fight resumes with nothing redrawn or reloaded.
pause_gate:
    ld a, [$D020]              ; samusPose
    cp $13                     ; faceScreen -> Z -> refuse pause
    ret z
    ld a, [$D08B]              ; queen_roomFlag
    cp $11
    ret nz                     ; normal room -> NZ -> map pause as usual
.freeze:
    halt                       ; wait one frame (VBlank still updates sprites)
    nop
    call $2452                 ; read joypad -> [$FF81] = newly pressed buttons
    ldh a, [$81]
    cp $08                     ; Start pressed again?
    jr nz, .freeze
    ret                        ; Z set -> tryPausing returns, fight continues
.end:
    ds $3A6D - @, $00          ; pad to the next stub (name_screen at $3A6D)

; ----------------------------------------------------------------------------
; Mode $10 : INPUT NAME screen
; ----------------------------------------------------------------------------
;  Same idea as slot_screen but with the name-entry code ($608E in bank 23)
;  and the ssB colour helper (bank 21, palette block at $658D).
name_screen:
    xor a
    ldh [$FF8D], a
    call $3DB2
    ld a, [$D07E]
    push af
    ld a, $17
    ld [hBank], a
    ld [rROMB0], a
    call $608E
    ld a, $15                  ; bank 21 (ssB)
    ld [hBank], a
    ld [rROMB0], a
    pop af
    cp $93
    ret z
    ld hl, $658D               ; ssB_tiles
    call $6500                 ; ssB_extra
    ret

; ----------------------------------------------------------------------------
; Mode $11 : scrolling picture screen  (bank 23 $681C)
; ----------------------------------------------------------------------------
;  Nothing in this build ever switches to mode $11; it is an unreachable
;  leftover of the Map Hack.  Kept so the dispatch table stays valid.
scroller:
    xor a
    ldh [$FF8D], a
    call $3DB2
    ld a, $17
    ld [hBank], a
    ld [rROMB0], a
    call $681C
    ret

; ----------------------------------------------------------------------------
; Title-screen palette re-init after leaving SAVE SELECT with B
; ----------------------------------------------------------------------------
;  Bank 23's B-exit path ($5C53) used to "call $3EEC" (Redux's title palette
;  routine). That routine is in bank 16 ($10), so it must run with bank 16
;  selected.  This stub: call $3EEC, then select bank 16 and call $5E2A (the
;  title palette loader), then restore the previous bank.
title_palette_fix:
    call $3EEC
    ld a, [hBank]
    push af
    ld a, $10
    ld [hBank], a
    ld [rROMB0], a
    call $5E2A
    pop af
    ld [hBank], a
    ld [rROMB0], a
    ret

; ----------------------------------------------------------------------------
; Mode $0F : space invaders minigame (one call per frame)
; ----------------------------------------------------------------------------
;  [$C4AA] is the Map Hack's "exit requested" flag; [$D07F]==$C6 means the game
;  is already running (so [$C481], the death countdown, must be preserved).
;  audioPauseSoundEffectTimer ([$CFC8]) is zeroed every frame by
;  minigame_enter below, so the sound engine runs normally during the game.
;  On exit we run the audio engine once (so the area song request issued by
;  the game code is processed), then request an audio pause ([$CFC7]=1) so
;  the pause screen is silent again.
minigame:
    xor a
    ldh [$FF8D], a
    call $3DB2
    ld a, $17
    ld [hBank], a
    ld [rROMB0], a
    ld a, [$D07F]
    cp $C6
    jr z, .running
    xor a
    ld [$C481], a              ; first frame: clear the death countdown
.running:
    call minigame_enter        ; un-mute the audio engine, run the game frame
    ld a, [$C4AA]
    and a
    ret nz                     ; still playing
    ; --- exit path -------------------------------------------------------
    call $24D4                 ; audio engine once: starts the area song
    ld a, $01
    ld [$CFC7], a              ; audioPauseControl = pause (mutes channels)
    xor a
    ldh [$FF8D], a
    call $3DB2
    ret

; ----------------------------------------------------------------------------
; Called from bank 23 at $65C5 (replaces "ld [$CED5],a" in the death code):
; the original sound request, then draw "GAME OVER" on the window map.
; ----------------------------------------------------------------------------
;  tiles: G=$16 A=$10 M=$1C E=$14 blank=$3E O=$1E V=$23 E=$14 R=$20
;  destination: window map $9D05 (row 9, column 5)  -  BC = 9 bytes.
game_over_text:
    ld [$CED5], a              ; noise sfx request ($0F = explosion)
    ld bc, 9
    ld hl, .text
    ld de, $9D05
    call $7F9B                 ; VRAM copy (bank 23), waits for HBlank
    ret
.text:
    db $16, $10, $1C, $14, $3E, $1E, $23, $14, $20

; ----------------------------------------------------------------------------
; minigame_enter: zero audioPauseSoundEffectTimer ([$CFC8]) so handleAudio
; takes its normal (un-paused) path, then run the minigame frame ($6269).
; ----------------------------------------------------------------------------
minigame_enter:
    xor a
    ld [$CFC8], a
    jp $6269

; padding: the three bytes after the last routine are $FF in the shipped ROM
    ds 3, $FF
