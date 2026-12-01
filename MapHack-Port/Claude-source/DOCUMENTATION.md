# Metroid 2 (Redux+Map v1.0) — source & implementation notes

Port of the **Metroid II Map Hack v1.2** (LOO-E) into **Metroid2-Redux** (ShadowOne333).
Result: a GBC-only, colourised Metroid II with the Map Hack's map, SAMUS DATA / save-select
screen, name entry, inventory and Space Invaders minigame.

> **Honest scope note.** The Map Hack was distributed as an IPS patch, not source, and the
> port was done on the ROM, not on a disassembly project. So the *Map Hack's own code*
> (banks 19–25) is kept as a binary stage-1 patch (see section 6) plus mechanical
> disassembly listings. Everything *new* written for this port (stubs, colour helpers, name hook,
> game-over text, audio un-mute, retargets) is real commented assembly and is rebuilt from source.
> `build.py` proves the whole thing reproduces the released ROM bit-for-bit.

## 1. Build

    python3 build.py "Metroid 2 (Redux base).gb" -o "Metroid 2 (Redux+Map v1.0).gb"

Requires Python 3 and RGBDS (`rgbasm`, `rgblink`). Input = vanilla Metroid II (W) with the
Metroid2-Redux BPS applied (MD5 `f65a32b6cbd9cb92a2f7b18d6d337f2d`). Output SHA-256
`7198a582d0c26dcf71ca3985ca3a4ef5a260e84398e996aa65d9ae2cad516bb8`.

| step | file | content |
|---|---|---|
| 1 | `stage1/redux_to_stage1.bps` | Map Hack code/data in banks 19–25 and bits of banks 0/1/4/5, already adapted to Redux (binary) |
| 2 | `asm/rom0_stubs.asm` | ROM0 `$3A2E–$3B13`: mode stubs, minigame, GAME OVER text |
| 2 | `asm/bank1_name_stub.asm` | bank 1 `$7AC5`: copies typed name into new save |
| 2 | `asm/ssA.asm` (+`ssA_tiles.inc`) | bank 22 `$6500`: SAMUS DATA colours/tiles |
| 2 | `asm/ssB.asm` (+`ssB_tiles.inc`) | bank 21 `$6500`: INPUT NAME colours/tiles |
| 3 | `stage2/patches.py`, `stage2/data/` | 86 small byte patches, each with old bytes + reason; bank-4 audio block |
| 4 | (in `build.py`) | header + global checksum recomputed |

`listings/bankNN.lst` are linear disassemblies of banks 19–25 of the final ROM (data decodes as
junk), `rom0_stubs_3a2e.lst` and `bank01_name_stub.lst` the final bytes of the new code.
`tools/` has the BPS encoder/decoder (`mkbps.py`) and the tiny disassembler used.

## 2. Architecture

* **Banking.** Writing `$2100` switches the ROM bank; the game keeps a mirror in `$D04E`
  (interrupt handlers restore from it). Code in a switchable bank can't switch itself away,
  so each screen is reached through a **ROM0 stub** that switches bank, calls the real code,
  and switches back.
* **Game modes.** `ldh a,[$FF9B]; rst $28` dispatches through the word table at ROM0 `$0312`.
  The Map Hack re-uses unused modes: `$0A` SAMUS DATA/save select, `$10` INPUT NAME,
  `$0F` Space Invaders, `$11` a scroller (unreachable in this build, kept so the table is valid).
* **Bank map.** Map Hack bank 20 = Redux bank 23 (`$17`). Free-space helpers are in banks 21 and 22
  (`$6500`). Bank 4 (audio) is replaced with the Map Hack's.
* **Save layout.** Redux's save slot is **2 bytes bigger** than the Map Hack's, so every slot-field
  access in bank 23 is shifted +2 (the slot-offset entries in `patches.py` §6).
* **GBC colour.** The Map Hack is monochrome. Palettes are written through `$FF68/$FF69` (BG) and
  `$FF6A/$FF6B` (OBJ); per-tile palette numbers go in VRAM bank 1 (`$FF4F=1`) over the same map
  addresses. The colour helpers run once when a screen is first drawn (`[$D07E] != $93`).

## 3. Features

### 3.1 SAMUS DATA / save select (mode `$0A`)
`slot_screen` (ROM0) → bank 23 `$53CA` (Map Hack screen) → bank 22 `ssA_extra`: loads tiles
(digit "4" redrawn — the original looked like a 9), clears the attribute map, assigns the 3×3 portrait
tiles `$80–$88` palettes `7 1 7 / 2 7 3 / 4 5 6` at `$9822` (+`$A0` per slot row), loads 8 BG + 2 OBJ
palettes (OBJ 7 = white text). Visor rim / cannon greens are in BG palettes 1 and 2.
DELETE SAVE works through the Map Hack code with the +2 slot offsets.

### 3.2 INPUT NAME (mode `$10`)
`name_screen` → bank 23 `$608E` → bank 21 `ssB_extra` (same helper idea). On creating a slot,
Redux's `createNewSave` tail is hooked (bank 1 `$4EB4`→`$7AC5`) to copy the 5-char name from `$C4E2..E6`
to `$D82C..D830`.

### 3.3 Title screen → save select
Bank 5 `$7084`: the title menu START now sets mode `$0A` and `[$D07E]=$FF` (force full setup).
Leaving save select with **B** returns to the title: bank 23 `$5C53` calls `title_palette_fix`
(ROM0 `$3AA7`), which re-runs Redux's title palette loader (bank 16 `$5E2A`).

### 3.4 Space Invaders minigame (mode `$0F`)
`minigame` calls bank 23 `$6269` once per frame. Changes vs. a plain port:
* **Audio.** The sound engine ignores requests while `audioPauseSoundEffectTimer` (`$CFC8`) is nonzero.
  `minigame_enter` zeroes it every frame, so music and SFX play. On exit it runs the engine once
  (`call $24D4` starts the area song) and sets `audioPauseControl` (`$CFC7`)=1 so the pause screen is
  silent again. Song `$21`–`$23`, new SFX and the `cp $24` song-count limit come from the swapped
  **bank 4** (`stage2/data/bank4_audio_engine.bin`; Redux bank 4 differed from vanilla in 3 bytes only).
* **Death.** Bank 23 tests the death countdown `[$C481]` instead of the noise-SFX byte `[$CED6]`;
  `game_over_text` (called at `$65C5`) issues the explosion request (`[$CED5]=$0F`) and writes
  "GAME OVER" tiles to the window map `$9D05`.
* Some minigame sprite tile / table bytes in banks 19 and 25 differ from the Map Hack (see `patches.py` §5;
  these were hand-tuned during testing and are annotated by what they are, not by reverse-engineered intent).

### 3.5 Base and community fixes
Inherited from Redux: colourisation (EJRTQ colorization, MarioFan2468 disassembly), sprite recolour,
Canon Samus (triforce141), and Redux's improvement blocks (Queen pause, improved Spider Ball,
intersection transition, vertical enemy loading).
Not part of Redux's original release, added in this build: **Number Improvement** (justaicon) and
**No Low Health Beep** (Quazi), plus the redrawn digit "4".

## 4. Addresses worth knowing
| address | meaning |
|---|---|
| `$FF9B` | game mode |
| `$D04E` / `$2100` | ROM bank mirror / MBC register |
| `$D07E` | screen setup state (`$93` = already coloured, `$FF` = set up now) |
| `$C4AA` | minigame "exit requested" |
| `$C481` | minigame death countdown |
| `$CFC7` / `$CFC8` | audioPauseControl / audioPauseSoundEffectTimer |
| `$CEDC` / `$CEDD` | song request / song playing |
| `$CED5` | noise SFX request (`$0F` = explosion) |
| `$C4E2–$C4E6` | name typed on INPUT NAME |
| `$D82C–$D830` | name field in the slot buffer (Redux layout) |
| ROM `$222C` | 16-byte digit table `01 23 45 67 89 AB CD EF 0F 0F 0F 0F 0F 10 10 0F` |

## 5. What v1.0 contains
* Map Hack v1.2 map system, SAMUS DATA / save select, name entry, inventory and Space Invaders minigame, running on Redux.
* Full GBC colour on all added screens (portrait, cursor, slot numbers, map markers); digit "4" glyph fixed.
* Minigame music, explosion sound and GAME OVER text; pause screen stays silent.
* Save select: new game, load, save and DELETE SAVE all working with Redux's save layout.
* Low-health beep stays disabled (Redux).

## 6. What "stage 1" is (and what is not reproducible)
Stage 1 is the first half of the port: Redux with the Map Hack inserted. It is shipped as a binary
patch (`stage1/redux_to_stage1.bps`) because the scripts and notes that produced it were lost during the project (not saved when the working session was reset), so the process cannot be replayed. The
result is verified exact (it is the base of the released ROM), but it is not source. Contents,
measured by comparing against the Map Hack ROM (clean + LOO-E v1.2 IPS):

| ROM banks | what it is |
|---|---|
| 19–23 (`$13–$17`) | Map Hack banks 16–20 copied over; bank 20 -> 23 differs by about 440 bytes, bank 19 by about 290, bank 21 by 32 (call/jump retargets to Redux's addresses); banks 20 and 22 are byte-identical copies |
| 24 (`$18`) | Map Hack bank 3, copied whole |
| 25 (`$19`) | assembled from smaller Map Hack pieces (bank 1 data and others) |
| 0, 1, 2, 5, 6, 16 | Redux banks with Map Hack hooks and inserted code; jump targets shift, so these differ widely |

The Map Hack itself was never published as source (only as an IPS patch), so no original source
exists for any of this; only the port glue is lost. To get fully source-level, stage 1 would be redone
as patches to the Redux repository's own assembly source and verified in an emulator (a real project,
not a byte patch). Listings of the final bytes are in `listings/`.

## 7. Known leftovers
* Mode `$11` scroller is unreachable by design. `legacy_minigame` (ROM0 `$3A50`) is dead code.

## 8. Credits
Metroid2-Redux: ShadowOne333 and contributors. EJRTQ colorization hack: EJRTQ. Disassembly:
MarioFan2468. Metroid 2 Map Hack: LOO-E (based on the Map Patch by Moehr). Canon Samus: triforce141.
Number Improvement: justaicon. No Low Health Beep: Quazi. Respin hack: Liam Major and PJBoy.
Port of the Map Hack to Redux: Claude.ai.
