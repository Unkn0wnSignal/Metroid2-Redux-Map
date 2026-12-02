# Stage 1 as real source edits to Metroid2-Redux

This folder redoes the first half of the port ("stage 1") as edits to the Redux repository's own
assembly source, so it no longer depends on the binary `stage1/redux_to_stage1.bps`.

**Verified:** applying `MapHack-port-redux-source.patch` to a pristine Metroid2-Redux checkout, copying
`new-files/SRC/*` into its `SRC/` folder and running Redux's normal build produces a ROM that is
**byte-identical** to the stage-1 ROM (SHA-256
`70d2e416e798d0e754aa43501b508e118f308335a826ec5dc8626f2eb9c21aa9`, 425984 bytes, 26 banks). Feeding that ROM to
`build.py --stage1-rom` gives the released v0.9 beta (SHA-256 `60e875b7...4a73`).

## How to use
    git clone https://github.com/ShadowOne333/Metroid2-Redux && cd Metroid2-Redux
    patch -p1 < MapHack-port-redux-source.patch       # edits SRC/bank_000,001,005,006, game.asm, maps/doors.asm, maps/door macros.asm
    cp -r new-files/SRC/* SRC/                         # mapHackBanks.asm + mh/bank19..25.bin
    make                                               # Redux's normal build, then rgbfix as the Makefile does

## What the patch changes (all verified by rebuild + byte comparison)
| file | change |
|---|---|
| `SRC/bank_000.asm` | game-mode table: mode $0D saves (`gameMode_saveGame`), new modes $14/$15; new routines in free ROM0 space (`MH_serialPad` at $005B, `MH_stubBlock` at $3EEC: copy helpers, door-copy hook, palette updater, bank-call stub `MH_callBank25`); hooks in VBlank, `gameMode_LoadA`, the main loop (before `handleItemPickup`), the door script interpreter (`.MH_tokenHook`, reached for tokens other than `$E0`), `gameMode_Paused` (jumps into the Map Hack pause code), and the LCDC interrupt (now calls the handler in Map Hack bank 24) |
| `SRC/bank_001.asm` | `initialSaveFile`, `createNewSave` and `loadSaveFile` handle 11 extra bytes; `saveGame` writes the Map Hack's extra fields and, from mode $09, returns to main else to $08; the low-health check is NOPed (No Low Health Beep) |
| `SRC/bank_005.asm`, `bank_006.asm` | redrawn digit "4" in the credits numbers font and the HUD font |
| `SRC/maps/doors.asm`, `door macros.asm` | 83 `MH_TOKEN_F0` / `MH_TOKEN_F1` tokens in 62 door scripts |
| `new-files/SRC/mapHackBanks.asm`, `mh/bankNN.bin` | Map Hack banks 19-25 included as binary (banks 19-23 = Map Hack banks 16-20 relocated, 24 = Map Hack bank 3, 25 = assorted Map Hack data) |

## Notes for the maintainer
* Bank numbering: the Map Hack's banks $10-$14 are Redux banks $13-$17. `MH_doorCopyHook` adds 3 to those bank ids when the door script copies data.
* The inserted routines (`MH_stubBlock`, `MH_serialPad`, the hook blocks and the extra save-field stores) are written as `db` lines with the
  disassembly in a comment, because they are the Map Hack's own code carried across as bytes. They are exact
  but not yet named routine by routine (that needs the Map Hack disassembled, which only exists as these banks).
* `MH_TOKEN_F0 zz` / `MH_TOKEN_F1 xx, yy` are Map Hack door-script extension tokens (2 and 3 bytes); their meaning
  is carried by the Map Hack code and has not been decoded.
* Banks 19-25 stay binary. Everything else in stage 1 is now ordinary source.
* `tools/` has the scripts used to derive and verify the edits (instrumented-source address mapper, door parser,
  edit applier). They are working tools, not needed to use the patch.
