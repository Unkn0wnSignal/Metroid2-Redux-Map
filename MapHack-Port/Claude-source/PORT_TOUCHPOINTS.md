# Where the Map Hack port touches Redux (survey for a source-level rebuild)

Method: aligned byte-diff (difflib) of the Redux ROM against the stage-1 ROM, per bank, ignoring
one/two-byte pointer fix-ups that are only consequences of insertions. The Redux repository
(github.com/ShadowOne333/Metroid2-Redux, src folder `SRC/`) builds here with RGBDS and gives a ROM
byte-identical to the Redux BPS output (MD5 f65a32b6cbd9cb92a2f7b18d6d337f2d), so it can be the base.

| bank | what changed | size of the job |
|---|---|---|
| 0 (ROM0) | about 25 hook sites (a 5-byte call/jump inserted at an existing spot, e.g. `$05A0`, `$06CD`, `$27C7`, `$2D54`, `$3C41`), dispatch table `$0312-$033E`, small blocks at `$0173`, `$01D0`, `$0EF4`, `$37F7`, big stub block `$3EEC-$3FF8` | hand-written assembly, each hook needs its Redux label found |
| 1 | about 12 changes: new code at `$4F12`, `$58D6`, `$7A7B-$7AC2`; two pointer tables regenerated (`$5B4D-$5D36`, `$74D4-$751D`) | tables become source data with new entries |
| 2, 5, 6 | one/two-byte fix-ups after the shifts, plus two tiny edits in bank 5 (`$4FF4`, `$4FFA`) and bank 6 (`$4355`, `$435D`) | trivial once the above is in |
| 16 (`$10`, door data) | doorPointerTable rebuilt, about 100 door records each gaining 3-6 extra bytes (pattern `F1 xx yy`, `F0 zz`) | scriptable: one table-driven edit of the `doorNNN:` records |
| 19-24 | Map Hack banks copied in (binary), about 770 bytes of address fix-ups | incbin of the Map Hack banks plus a fix-up list |
| 25 | pieces of Map Hack data | to be identified |

Estimate: bank 16 (scripted) and the binary banks are the mechanical part; the ~40 hand hooks in banks 0
and 1 are the real work (find the Redux label for each site, write the assembly, rebuild). Result will not be
byte-identical to v1.0 (layout changes), so it needs full re-testing. Rough effort: several long sessions
plus your test passes.
