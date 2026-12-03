# Metroid 2 (Redux+Map v0.9 beta) - source package for the Redux maintainers

Port of the Metroid II Map Hack v1.2 (LOO-E) into Metroid2-Redux (ShadowOne333). Start with
`DOCUMENTATION.md`; this file is the map of the package.

| item | what it is |
|---|---|
| `DOCUMENTATION.md` | architecture, bank/address map, per-feature implementation notes, what is and is not source |
| `DIFF_REPORT.md` | every non-trivial difference between the Redux ROM and v0.9 beta, per bank, with the nearest Redux symbol for each site |
| `redux_base.sym` | symbol file from building the Redux repo source (byte-identical to the Redux BPS output); lets you map addresses in the reports to Redux labels |
| `asm/` | commented RGBDS assembly for all new code: ROM0 stubs, name-copy hook, colour helpers (SAMUS DATA, INPUT NAME) with their tile/palette data |
| `stage2/patches.py` | 86 small commented byte patches (old bytes verified, reason given) and the bank-4 audio block |
| `redux-source-edits/` | **stage 1 as source**: patch for the Redux repo + Map Hack banks, verified byte-identical |
| `stage1/redux_to_stage1.bps` | the first half of the port as a binary patch (Map Hack banks 19-24 included and relocated, hooks and shifted code in Redux banks 0, 1, 2, 5, 6, 16); see section 6 of the documentation |
| `build.py` | rebuilds the ROM from a Redux-patched ROM and verifies the SHA-256 of v0.9 beta |
| `listings/` | linear disassembly of banks 19-25 and of the new stubs |
| `tools/` | BPS encoder/decoder and the small disassembler used |

## Known gap (please read)

The first half of the port ("stage 1") was done by an AI assistant (Claude) working on the ROM directly, and its
original scripts were not saved. It has since been rebuilt as real source: `redux-source-edits/` holds a patch
for the Redux repository plus the Map Hack banks (binary) that rebuild the same stage-1 ROM byte for byte
(verified). The Map Hack's own code (banks 19-25) remains binary because it only ever existed as a patch.

Honest limits: the Map Hack was only ever distributed as an IPS patch, so its code (banks 19-25) is carried
as binary, with listings. The v0.9 beta ROM itself was verified in RetroArch (Gambatte) and mGBA.
