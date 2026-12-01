# Metroid 2 (Redux+Map v1.0) - source package for the Redux maintainers

Port of the Metroid II Map Hack v1.2 (LOO-E) into Metroid2-Redux (ShadowOne333). Start with
`DOCUMENTATION.md`; this file is the map of the package.

| item | what it is |
|---|---|
| `DOCUMENTATION.md` | architecture, bank/address map, per-feature implementation notes, what is and is not source |
| `PORT_TOUCHPOINTS.md` | summary of every place the port touches Redux and what a source-level port would involve |
| `DIFF_REPORT.md` | every non-trivial difference between the Redux ROM and v1.0, per bank, with the nearest Redux symbol for each site |
| `redux_base.sym` | symbol file from building the Redux repo source (byte-identical to the Redux BPS output); lets you map addresses in the reports to Redux labels |
| `asm/` | commented RGBDS assembly for all new code: ROM0 stubs, name-copy hook, colour helpers (SAMUS DATA, INPUT NAME) with their tile/palette data |
| `stage2/patches.py` | 86 small commented byte patches (old bytes verified, reason given) and the bank-4 audio block |
| `stage1/redux_to_stage1.bps` | the first half of the port as a binary patch (Map Hack banks 19-24 included and relocated, hooks and shifted code in Redux banks 0, 1, 2, 5, 6, 16); see section 6 of the documentation |
| `build.py` | rebuilds the ROM from a Redux-patched ROM and verifies the SHA-256 of v1.0 |
| `listings/` | linear disassembly of banks 19-25 and of the new stubs |
| `tools/` | BPS encoder/decoder and the small disassembler used |

## Known gap (please read)

The first half of the port ("stage 1": the Map Hack banks and the hook wiring in Redux banks
0, 1, 2, 5, 6 and 16) was done by an AI assistant (Claude) working on the ROM directly. The scripts
and notes for that half were not saved during the project, so the *process* cannot be replayed.
What survives is the exact output, shipped as `stage1/redux_to_stage1.bps` and verified: everything
rebuilds to the released ROM bit for bit. Everything from that point on (all new code, colour work,
minigame audio, save-name handling) is fully commented source. `DIFF_REPORT.md` and
`PORT_TOUCHPOINTS.md` document the stage-1 changes site by site, so they can be redone as proper
source edits to the Redux repository.

Honest limits: the Map Hack was only ever distributed as an IPS patch, so its code is carried as binary
(with listings). The stage-1 integration of that code into Redux's banks 0/1/2/5/6/16 is a byte patch;
`DIFF_REPORT.md` and `PORT_TOUCHPOINTS.md` describe it site by site so it can be redone as source edits
to the Redux repository. The v1.0 ROM itself was verified in RetroArch (Gambatte) and mGBA.
