#!/usr/bin/env python3
"""
build.py - rebuild "Metroid 2 (Redux+Map v0.9 beta)" from source.

USAGE
    python3 build.py  <Redux-patched ROM>  [-o output.gb]  [--rgbasm PATH --rgblink PATH]

    <Redux-patched ROM> = Metroid 2 Return of Samus (W) with the Metroid2-Redux
                          BPS applied (MD5 f65a32b6cbd9cb92a2f7b18d6d337f2d).
    Needs RGBDS (rgbasm/rgblink) on PATH (or pass --rgbasm/--rgblink).

PIPELINE
    1. stage1/redux_to_stage1.bps   Redux ROM -> "stage-1" ROM.
         Stage 1 is the Map Hack v1.2 code/data (banks 19-25 plus bits of 0/1/4/5)
         already ported to Redux's addresses. It is kept as a binary patch because
         it is LOO-E's original code; see DOCUMENTATION.md and listings/ for what it
         contains. (The original port scripts were not kept - sorry.)
    2. asm/*.asm                    assembled with RGBDS and injected:
         rom0_stubs.asm      ROM0  $3A2E-$3B13
         bank1_name_stub.asm bank1 $7AC5
         ssA.asm             bank22 $6500  (SAMUS DATA colour helper)
         ssB.asm             bank21 $6500  (INPUT NAME colour helper)
    3. stage2/patches.py            small commented byte patches (+ bank-4 audio block)
    4. header checksum ($014D) and global checksum ($014E/F) recomputed.
    5. the result's SHA-256 is compared with the released v0.9 beta ROM.
"""
import sys, os, subprocess, hashlib, tempfile, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools')); sys.path.insert(0, os.path.join(HERE, 'stage2'))
import mkbps
from patches import PATCHES, BANK4_ENGINE

EXPECT_REDUX_MD5 = 'f65a32b6cbd9cb92a2f7b18d6d337f2d'
EXPECT_V10_SHA256 = '39e30a4568eb47975d50ebbfe88ad39f3e967df5d3df1f617e2dfa81499b5143'

def assemble(asm, a):
    with tempfile.TemporaryDirectory() as td:
        o = os.path.join(td, 'x.o'); g = os.path.join(td, 'x.gb')
        subprocess.run([a.rgbasm, '-Wno-obsolete', '-I', os.path.join(HERE, 'asm'), '-o', o,
                        os.path.join(HERE, 'asm', asm)], check=True)
        subprocess.run([a.rgblink, '-o', g, o], check=True)
        return open(g, 'rb').read()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('redux'); ap.add_argument('-o', default='Metroid 2 (Redux+Map v0.9 beta).gb')
    ap.add_argument('--stage1-rom', help='use a stage-1 ROM built from Redux source + redux-source-edits instead of the stage-1 BPS')
    ap.add_argument('--rgbasm', default='rgbasm'); ap.add_argument('--rgblink', default='rgblink')
    a = ap.parse_args()

    redux = open(a.redux, 'rb').read()
    if hashlib.md5(redux).hexdigest() != EXPECT_REDUX_MD5:
        sys.exit('input is not the Redux-patched ROM (MD5 mismatch)')

    # ---- stage 1 ---------------------------------------------------------
    if a.stage1_rom:
        rom = bytearray(open(a.stage1_rom, 'rb').read())
    else:
        rom = bytearray(mkbps.apply(redux, open(os.path.join(HERE, 'stage1', 'redux_to_stage1.bps'), 'rb').read()))
    assert len(rom) == 0x68000

    # ---- stage 2a: assembled code ---------------------------------------
    def inject(img, off, n=None):
        # copy bytes [off, off+n) of an assembled image (or up to last non-zero byte)
        return img[off:off + n] if n else img[off:max(i for i, x in enumerate(img) if x) + 1]
    img = assemble('rom0_stubs.asm', a);       rom[0x3A2E:0x3B14] = img[0x3A2E:0x3B14]
    img = assemble('bank1_name_stub.asm', a);  rom[0x7AC5:0x7ADC] = img[0x7AC5:0x7ADC]
    for name, bank in (('ssA', 22), ('ssB', 21)):
        img = assemble(name + '.asm', a)
        blob = inject(img, 0x4000 + 0x2500)[:]           # ROMX bank 1 image: file offset 0x4000 + (addr-0x4000)
        dst = bank * 0x4000 + 0x2500
        rom[dst:dst + len(blob)] = blob

    # ---- stage 2b: commented byte patches --------------------------------
    for off, old, new, why in PATCHES:
        assert bytes(rom[off:off + len(old)]) == old, 'unexpected bytes at %#x (%s)' % (off, why)
        rom[off:off + len(new)] = new
    f, off, n, old_sha = BANK4_ENGINE
    assert hashlib.sha256(rom[off:off + n]).hexdigest() == old_sha
    rom[off:off + n] = open(os.path.join(HERE, 'stage2', f), 'rb').read()

    # ---- checksums -------------------------------------------------------
    rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
    rom[0x14E] = rom[0x14F] = 0
    s = sum(rom) & 0xFFFF
    rom[0x14E], rom[0x14F] = s >> 8, s & 0xFF

    open(a.o, 'wb').write(rom)
    h = hashlib.sha256(rom).hexdigest()
    print('wrote', a.o, len(rom), 'bytes\nSHA-256', h)
    print('MATCHES released v0.9 beta (rev 4)' if h == EXPECT_V10_SHA256 else '*** DIFFERS from released v0.9 beta (rev 4) ***')
    return 0 if h == EXPECT_V10_SHA256 else 1
if __name__ == '__main__':
    sys.exit(main())
