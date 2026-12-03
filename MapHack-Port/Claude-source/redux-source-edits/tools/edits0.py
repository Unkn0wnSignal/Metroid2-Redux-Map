import tool
LAB={0x3eec:'MH_copyBC',0x3ef5:'MH_copyBCvram',0x3f04:'MH_doorCopyHook',0x3f2b:'MH_clearC4F1',0x3f30:'MH_callPauseCheck',0x3f3b:'MH_getPalFlag',0x3f48:'MH_pauseEntry',0x3f4d:'MH_palUpdate',0x3f98:'MH_mode14',0x3fa3:'MH_mode15',0x3fb9:'MH_switchBank',0x3fe8:'MH_callBank25'}
def blk(bank,a0,a1): return '\n'.join(tool.emit(bank,a0,a1))
MH_BANKS=[19,20,21,22,23,24,25]
MH_ASM='\n'.join(['; Map Hack banks (binary). Bank N holds Map Hack bank N-3 (banks 19-23) / bank 3 (24) / assorted Map Hack data (25).']+[
 'SECTION "MapHack bank %d", ROMX[$4000], BANK[%d]\nINCBIN "mh/bank%d.bin"\n'%(b,b,b) for b in MH_BANKS])
EDITS=[
 # A: serial interrupt padding area (fixed address section)
 ('append',0,'\nSECTION "MH_serialPad", ROM0[$005B]\nMH_serialPad:\n'+blk(0,0x5b,0x68)+'\n'),
 # B: VBlankHandler hook (after the bank-16 palette routine call)
 ('before',0,0x175,blk(0,0x175,0x18b)),
 # C: VBlankHandler else_B block start
 ('beforeL',0,0x1bc,blk(0,0x1d2,0x1e2)),
 # E: gameMode_LoadA door-transition hook
 ('before',0,0x576,blk(0,0x5a0,0x5a5)),
 # F: main loop hook before handleItemPickup
 ('before',0,0x69e,blk(0,0x6cd,0x6d2)),
 # H: executeDoorScript.nextToken hook
 ('sub','bank_000.asm','.nextToken:\n    ; Wait a frame before reading another token','; Map Hack hook (placed before .nextToken); unknown tokens (e.g. $F0/$F1) are routed here\n.MH_tokenHook:\n'+blk(0,0x27c7,0x27cf)+'\n.nextToken:\n    ; Wait a frame before reading another token'),
 # I: gameMode_Paused redirected into Map Hack pause code
 ('before',0,0x2d18,blk(0,0x2d54,0x2d57)),
 # K: LCDC interrupt handler hook
 ('before',0,0x3c02,blk(0,0x3c41,0x3c44)),
 # L: ROM0 stub block in free space
 ('append',0,'\n; ---- Map Hack ROM0 stub block ----\nSECTION "MH_stubBlock", ROM0[$3EEC]\nMH_stubBlock:\n'+'\n'.join(tool.emit(0,0x3eec,0x3ff8,labels=LAB))+'\n'),
 ('sub','bank_000.asm','dw gameMode_None           ; $0D','dw gameMode_saveGame       ; $0D (Map Hack: also saves)'),
 ('sub','bank_000.asm','dw gameMode_Credits        ; $13','dw gameMode_Credits        ; $13\n        dw MH_mode14               ; $14 Map Hack\n        dw MH_mode15               ; $15 Map Hack'),
 # ---- bank 1 ----
 ('sub','bank_001.asm','include "data/initialSave.asm"','include "data/initialSave.asm"\n; Map Hack: 11 extra bytes of initial save data (new fields)\n    db $20, $28, $00, $00, $00, $00, $00, $00, $00, $00, $00'),
 ('beforeL',1,0x58cb,'    ld b, $01\n    call MH_callBank25'),
 # No Low Health Beep: the health<$50 check is NOPed out (7 bytes) so the low-health beep branch is never entered
 ('sub','bank_001.asm','                ld a, [samusCurHealthLow]\n                cp $50\n                jr nc, .else_I\n','                ; (No Low Health Beep) original: ld a,[samusCurHealthLow] / cp $50 / jr nc,.else_I\n                ds 7, $00 ; 7 NOPs\n'),

 # createNewSave / loadSaveFile copy 11 more bytes (the save slot grew)
 ('sub','bank_001.asm','ld hl, initialSaveFile\n    ld de, saveBuffer\n    ld b, saveBufferLength','ld hl, initialSaveFile\n    ld de, saveBuffer\n    ld b, saveBufferLength + 11 ; Map Hack: 11 extra bytes'),
 ('sub','bank_001.asm','; Copy save file to save buffer\n    ld de, saveBuffer\n    ld b, saveBufferLength','; Copy save file to save buffer\n    ld de, saveBuffer\n    ld b, saveBufferLength + 11 ; Map Hack: 11 extra bytes'),
 # saveGame: write the Map Hack's extra fields after the displayed metroid count
 ('sub','bank_001.asm','    ld a, [metroidCountDisplayed]\n    ld [hl], a\n','    ld a, [metroidCountDisplayed]\n    ld [hl+], a\n'+'\n'.join(tool.emit(1,0x7a7c,0x7aa6))+'\n'),
 # saveGame tail: mode $09 returns to Main ($04), anything else to $08 (Map Hack pause/save flow)
 ('sub','bank_001.asm','    ; Turn game mode back to main\n    ld a, $04\n    ldh [gameMode], a\n','    ; Map Hack: from mode $09 go back to main ($04), otherwise to $08 (pause)\n'+'\n'.join(tool.emit(1,0x7ab8,0x7ac2))+'\n    ldh [gameMode], a\n'),
 # Number Improvement: redrawn digit "4" glyph (credits numbers font in bank 5, HUD font in bank 6)
 ('sub','bank_005.asm','gfx_creditsNumbers:  incbin "gfx/titleCredits/creditsNumbers.2bpp"','gfx_creditsNumbers:  incbin "gfx/titleCredits/creditsNumbers.2bpp", 0, $80\n    db $00,$00,$66,$00,$66,$00,$7E,$00,$06,$00,$06,$00,$06,$00,$00,$00 ; redrawn "4" (was 7C 4C 4C 7E 1C 1C)\n    incbin "gfx/titleCredits/creditsNumbers.2bpp", $90'),
 ('sub','bank_006.asm','gfx_hud:: INCBIN "gfx/samus/hud.2bpp", $b0','gfx_hud:: INCBIN "gfx/samus/hud.2bpp", $b0, $340-$b0\n    db $FF,$FF,$FF,$99,$FF,$99,$FF,$81,$FF,$F9,$FF,$F9,$FF,$F9,$FF,$FF ; redrawn "4" (HUD font, inverted)\n    INCBIN "gfx/samus/hud.2bpp", $350'),
 # LCDC handler now lives in the Map Hack bank 24 ($18) at $7D7D
 ('sub','bank_000.asm','        ld a, BANK(LCDCInterruptHandler)\n        ld [rMBC_BANK_REG], a\n        call LCDCInterruptHandler\n','        ld a, $18 ; Map Hack bank 24 (copy of its bank 3)\n        ld [rMBC_BANK_REG], a\n        call $7C7D ; Map Hack LCDC handler\n'),
 ('sub','bank_000.asm','    cp $E0 ; { You can change this to anything with $EX if needed\n    jp nz, .nextToken\n','    cp $E0 ; { You can change this to anything with $EX if needed\n    jp nz, .MH_tokenHook ; Map Hack: unknown tokens go to the Map Hack handler\n'),
 # ---- Map Hack banks 19-25 (binary includes; Map Hack code relocated to Redux addresses) ----
 ('sub','game.asm','INCLUDE "sgb/main_sgb.asm"','INCLUDE "sgb/main_sgb.asm"\n\n; Map Hack banks 19-25 (binary; see MapHack-banks/README)\nINCLUDE "mapHackBanks.asm"'),
 ('newfile','mapHackBanks.asm',MH_ASM.encode()),
]
for b in MH_BANKS:
    EDITS.append(('newfile','mh/bank%d.bin'%b,tool.T52[b*0x4000:(b+1)*0x4000]))
