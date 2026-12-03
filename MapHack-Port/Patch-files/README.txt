==============================================================================
 Metroid 2 (Redux+Map v0.9 beta)
==============================================================================
 Metroid II: Return of Samus (Game Boy)  -  Game Boy Color only

 Metroid 2 (Redux+Map) aims to be the definitive way to play Metroid II:
 Return of Samus. It brings together years of community romhacks in one
 full-colour Game Boy Color version.

 It starts from Metroid2-Redux, which colourises the game and adds many
 quality-of-life improvements. On top of that it adds the Map Hack's full map
 system, the file select screen that shows all of Samus's data (with up to
 5-character save names), and the Samus Screen for toggling abilities and
 beams. The Map Hack's pausing fixes and space invaders minigame come along
 too.

 It also carries other long-standing community fixes: Queen fight pausing, an
 improved Spider Ball, a clearer number font, no low-health beep, and the
 Canon Samus ending.

 Built on Metroid2-Redux by ShadowOne333, the colourised, quality-of-life
 rebuild of the EJRTQ colorization hack. Redux has many other additions of its
 own and led the disassembly work. This release ports the Metroid 2 Map Hack
 by LOO-E into it.


------------------------------------------------------------------------------
 CHANGES IN THIS BETA (since the first release candidate)
------------------------------------------------------------------------------
  - Fixed background textures turning white/blue after ice-beam fire (they
    stayed that way until you paused and unpaused).
  - Fixed the wave colours on the locked map screen ("FIND SAVE POINT TO
    UNLOCK MAP") from area 3 onward . Areas 1-2 are unchanged.
  - Save points in those areas now unlock the map the screen actually checks.
  - Fixed the Samus portrait on the SAVE SELECT screen for slots that have the
    Varia suit (it was washed out yellow-green; it is now red/orange).


------------------------------------------------------------------------------
 BETA NOTICE
------------------------------------------------------------------------------
  This is a beta: it has been tested in Gambatte (RetroArch) and mGBA but not
  yet through a full playthrough. Please report anything odd.


------------------------------------------------------------------------------
 WHICH PATCH TO USE
------------------------------------------------------------------------------
 1) "Metroid 2 (Redux+Map v0.9 beta) (Use on Clean Vanilla ROM).bps"
    Apply to the original, unmodified Metroid II (World) ROM.
    This patch adds both Redux and the Map Hack to a vanilla ROM.

                                       OR

 2) "Metroid 2 (Redux+Map v0.9 beta) (Use on Redux-Patched ROM).bps"
    Apply to a ROM that already has Metroid2-Redux applied.
    This patch adds the Map Hack to a Redux ROM.

 Both give the identical result. Use any BPS patcher (Floating IPS, Multipatch,
 RetroArch). Patch only once. Do not use patch 1 on a Redux ROM, or patch 2 on
 a vanilla ROM; the patcher will refuse a wrong base ROM.


------------------------------------------------------------------------------
 ROM CHECKSUMS
------------------------------------------------------------------------------
 BASE ROM 1: clean vanilla Metroid II (World)  [Metroid2 Return of Samus (W).gb]
  Size   : 262144 bytes
  MD5    : 9639948ad274fa15281f549e5f9c4d87
  SHA-256: 3080bcc2eb9965de463f5f4e02f0dabbb13b060e1654a18da8b50948c10af4a6
  CRC32  : dee05370

 BASE ROM 2: Metroid2-Redux ROM (Redux BPS applied to the clean ROM)
  Size   : 311296 bytes
  MD5    : f65a32b6cbd9cb92a2f7b18d6d337f2d
  SHA-256: b0f52f542dca7057577a7e3de2c86c1e21670573b78583847081c33d5c2904c8
  CRC32  : 32db8578

 RESULT: Metroid 2 (Redux+Map v0.9 beta)  [identical from either patch]
  Size   : 425984 bytes
  MD5    : 32942e3820071c337cb5c5842e382a2c
  SHA-256: 39e30a4568eb47975d50ebbfe88ad39f3e967df5d3df1f617e2dfa81499b5143
  CRC32  : 8475bac2


------------------------------------------------------------------------------
 INCLUDED FROM MAP HACK (by LOO-E)
------------------------------------------------------------------------------
 Map
  - Full map system, with item tracking and instant item-pickup updates.
  - See-through selection highlight and black wipe when leaving the map.
 Samus Screen
  - Press A while paused to open it, for toggling abilities and beams.
 Save system
  - A proper file select screen showing all of Samus's data (3 slots).
  - Name your file with up to 5 characters when starting a new game.
  - Load, save and delete saves from the same screen.
 Pausing
  - The map cannot be brought up during the final boss fight, but basic pausing
    is allowed.
 Minigame
  - The Map Hack's space invaders minigame (pause, then press SELECT
    repeatedly), with its original music and explosion sound, plus a
    GAME OVER message.
 Colour work for this port
  - Coloured Samus Screen and Samus portrait on the file select screen,
    cleaned up font, white slot numbers and arrow, blue map markers.

 Original Map Hack by LOO-E, based on the Map Patch by Moehr.


------------------------------------------------------------------------------
 INCLUDED FROM METROID2-REDUX (by ShadowOne333)
------------------------------------------------------------------------------
  - Complete colorization based on EJRTQ's colorization romhack (original
    disassembly by MarioFan2468), further modified by ShadowOne333.
  - Sprites recolorization to match official artwork.
  - Improvement patches documented by MarioFan2468, merged into the source:
      * Pause during the Queen Metroid fight
      * Improved Spider Ball
      * Intersection transition
      * Vertical Enemy Loading fix
  - EJRTQ Canon Samus Patch (by triforce141): Samus's appearance in the "good"
    ending is closer to her official design, with blond hair, a lighter skin
    tone and an orange-red outfit.
  - Missile door requirement changed from 5 missiles to 1.
  - Small energy pickup changed from 5 to 10.
  - Respin hack by Liam Major and PJBoy, ported into Redux's disassembly by
    ShadowOne333.

 Also included in this release:
  - Number Improvement (by justaicon): a clearer number font for
    Energy and Missiles, so similar digits (such as 4 and 9) are not confused.
  - No Low Health Beep (by Quazi): disables the low health beep.


------------------------------------------------------------------------------
 MAP HACK BUG FIXES  (from original Map Hack; not yet re-verified in this port)
------------------------------------------------------------------------------
  - Area 3 song data bug fixed, so the wave channel plays and loops properly.
  - The Area 6 theme after a Metroid is killed plays at the correct tempo.
  - The second Metroid nest theme in the final area plays if you leave and come
    back, instead of being a one-time thing.
  - Killing a Metroid larva makes the final boss roar and shake the screen
    briefly (the final boss also shakes the screen in the hallway before its
    room).
  - Toggling missiles no longer makes the final boss flicker. The final boss
    and HUD are also drawn properly when exiting the room.

  These haven't been verified and may not work. Please report any bugs you find.


------------------------------------------------------------------------------
 NOT INCLUDED  (on Redux's to-do list)
------------------------------------------------------------------------------
  - Save stations refilling both health and missiles.
  - Health and missile refills in the Omega Nest and Area 7.
  - Heavy physics: faster falling speed.
  - Changed bomb timings (possibly pseudo infinite bomb jumping).
  - All frozen enemies turning blue.


------------------------------------------------------------------------------
 NOTES
------------------------------------------------------------------------------
  - Game Boy Color only. Tested in Gambatte (RetroArch) and mGBA.
  - You must supply your own legally obtained Metroid II ROM.
    No ROMs are included.


------------------------------------------------------------------------------
 CREDITS
------------------------------------------------------------------------------
  Metroid2-Redux ............ ShadowOne333 and contributors
                              https://github.com/ShadowOne333/Metroid2-Redux
  EJRTQ colorization hack ... EJRTQ
                              https://www.romhacking.net/hacks/4388/
  Disassembly ............... MarioFan2468
                              Profile: https://forum.metroidconstruction.com/index.php?action=profile;u=45628
                              Source release: https://forum.metroidconstruction.com/index.php/topic,5789.msg73737.html#msg73737
  Metroid 2 Map Hack ........ LOO-E
                              https://metroidconstruction.com/hack.php?id=844
  Map Patch ................. Moehr
                              https://forum.metroidconstruction.com/index.php/topic,5569.0.html
  EJRTQ Canon Samus ......... triforce141
                              https://www.romhacking.net/hacks/4579/
  Number Improvement ........ justaicon
                              https://www.romhacking.net/hacks/7951/
  No Low Health Beep ........ Quazi
                              https://www.romhacking.net/hacks/6321/
  Respin hack ............... Liam Major and PJBoy
  Port of Map Hack to Redux . Claude.ai