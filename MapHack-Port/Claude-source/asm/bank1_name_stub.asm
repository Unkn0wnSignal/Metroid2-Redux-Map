; ============================================================================
;  bank1_name_stub.asm  -  copy the typed name into the new save slot (bank 1)
; ============================================================================
;  Redux's createNewSave (bank 1) builds a fresh slot but has no notion of the
;  Map Hack's player name. The Map Hack's INPUT NAME screen leaves the 5-char
;  name at $C4E2..$C4E6. We hook the tail of createNewSave: the original ended
;      ld a,$02 / ldh [$9b],a / ret        ($4EB4: 3E 02 E0 9B C9)
;  and we replace that with  jp nameStub; nop; nop   (C3 C5 7A 00 00).
;  The stub lives in free space at $7AC5 of bank 1 and then performs the
;  original tail (set game mode 2) itself.
;     $C4E2-$C4E6  name entered on the name screen
;     $D82C-$D830  name field inside the save-slot buffer (Redux layout, which is
;                  +2 bytes vs the Map Hack's - see DOCUMENTATION.md)
;     $C4E1        "name entry in progress" flag, cleared here
; ============================================================================
SECTION "name_stub", ROMX[$7AC5], BANK[1]
nameStub:
    ld hl, $C4E2
    ld de, $D82C
    ld b, 5
.copy:
    ld a, [hl+]
    ld [de], a
    inc de
    dec b
    jr nz, .copy
    xor a
    ld [$C4E1], a
    ld a, $02                  ; original tail of createNewSave
    ldh [$9B], a
    ret
