# BC Unified QoL Patch

[![Windows: supported](https://img.shields.io/badge/Windows-supported-2ea44f?logo=windows&logoColor=white)](#install)
[![Linux: supported](https://img.shields.io/badge/Linux%20(Proton%2FWine)-supported-2ea44f?logo=linux&logoColor=white)](#install)
[![Latest release](https://img.shields.io/github/v/release/aciddesign/STBC-Remastered-Patch?include_prereleases&label=latest%20release)](https://github.com/aciddesign/STBC-Remastered-Patch/releases)
[![Game: Star Trek Bridge Commander](https://img.shields.io/badge/game-Star%20Trek%3A%20Bridge%20Commander%20(2002)-blue)](#)
[![Works on stock 1.1, GOG, Remastered, Orion Delta, Legacy 1.0, Kobayashi Maru and more](https://img.shields.io/badge/works%20on-stock%201.1%20%7C%20GOG%20%7C%20Remastered%20%7C%20Orion%20Delta%20%7C%20Legacy%201.0%20%7C%20Kobayashi%20Maru%20%7C%20and%20more-blue)](#)

An unofficial fan patch for **Star Trek: Bridge Commander**. One patched `stbc.exe`, a graphics layer and a few new scripts. It only changes stock files it recognises, backs them up first, and Undo puts them back. CD, no-CD or GOG, with or without the 4 GB patch.

**Best experience: VonFrank's Bridge Commander: Remastered.** It's the recommended base and the one I build on, out of respect for what VonFrank has done for the community.

I've tinkered with BC since not long after it came out, mostly just for myself, hacking `Effects.py` and lurking. Discord got me involved, the serious work started in 2023, and Claude and Codex have helped along the way. This is the first time I've really shared any of it.

> [!WARNING]
> **THERE WILL BE BUGS.** This is a big refit of a 24-year-old engine, so things will break. When they do, please report them in **[Issues](https://github.com/aciddesign/STBC-Remastered-Patch/issues)** (logs help a lot, see [Problems](#problems)).
>
> <sub>Provided as is, with no warranty. Back up your install before patching.</sub>

## Download

**[Download 2.47.69 Release Candidate](https://github.com/aciddesign/STBC-Remastered-Patch/releases/tag/v2.47.69-beta-preview)** (release page: zip, SHA-256 and what's new)
Direct zip: [BC-Unified-QoL-Patch-2.47.69-BETA-Preview.zip](https://github.com/aciddesign/STBC-Remastered-Patch/releases/download/v2.47.69-beta-preview/BC-Unified-QoL-Patch-2.47.69-BETA-Preview.zip)

- This is a BETA Preview testing build. It still needs polish.
- AI torpedo logging is on in this version (one log line per AI torpedo shot, no gameplay change).
- Already have the patch? Configure > QOL PATCH (Testing channel) can update it in game, or run the new `PATCH.bat` over your install.
- The "Source code" files on the release pages are only this readme. Older versions: **[Releases page](https://github.com/aciddesign/STBC-Remastered-Patch/releases)**.
- No game files here. You need your own copy: **[Star Trek: Bridge Commander on GOG](https://www.gog.com/en/game/star_trek_bridge_commander)** (DRM-free, the patch supports the GOG exe).

## Testing focus

What we most want reports on right now. Run `COLLECT-LOGS.bat` (Linux: `./patch.sh logs`) and open an [issue](https://github.com/aciddesign/STBC-Remastered-Patch/issues).

- Photo mode (F12): freeze, free camera, the bar's settings, Shift+F12 to bring the bar back, and the PNG pictures in Screen Shots. In battle, on the bridge, windowed and fullscreen, with your AA mode.
- Start-up: the splash, the intro videos and the login animation, and Esc at each step, on stock, Remastered and KM.
- Kobayashi Maru: the Mod Settings menus, mission pop-ups (like the Galaxy Charts treaty), campaign episode changes, the War Simulator, Quick Battle and the Themes drawer.
- The Command theme: every page (Main, New Game, Continue, Load, Quick Battle, Configure, Mods, Multiplayer) at your screen shape (4:3 to 21:9). Anything that looks wrong or does not respond.
- The Mods page: switching mods and back to the stock game, downloads, and the restart screen.
- The in-game updater (Configure > QOL PATCH): updating, the download size, and Roll back.
- Windows: starting the game (also on PCs with older graphics drivers), fullscreen, alt-tab, changing resolution and quitting.
- Long sessions and big battles: any crash, freeze or slowdown.
- Second torpedo systems in multiplayer (still not tested in a real game).
- Mods other than stock BC and KM, and 1440p, 4K and ultrawide screens. Send logs with COLLECT-LOGS.bat.

**2.47.69 is a Release Candidate:** if testers report no major problems, it becomes the main release.

**New in 2.47.69:** KM fixes: the Mod Settings menus open on hand-built KM installs, mission pop-ups like the Galaxy Charts treaty show and work again, and the NanoFX warp camera error after an episode change is gone. KM NanoFX's "Fix Bright Glow Bug" is kept Off so ship glows stay on. New: photo mode (F12) that saves PNG pictures. The start-up splash no longer covers the KM or stock intro video. Command theme: Mods page polish, Configure hover glow, and a smoother New Game page. On Windows, the game no longer closes silently at start when Vulkan is missing or too old; it falls back to Windows' own Direct3D 9. Thanks JimmyB76.

**New in 2.47.68:** the Command theme gets a redesigned Mods page, a reversed Shutter intro and one restart screen for mod switches and patch updates.

**New in 2.47.67:** the Command theme's New Game page lists episodes and custom missions in a scrolling list, and its map follows the picked mission. KM's Galaxy Charts War Simulator is listed there too.

<details>
<summary><b>Earlier versions (2.47.50 to 2.47.66)</b></summary>

- **2.47.66:** DLAA (AA Mode 9) no longer smears moving ships, a fresh install on a big desktop no longer opens as a small window in the corner, and HUD Scale and VSync apply at once. The game also starts again on some Windows 11 PCs where it did nothing at launch.
- **2.47.65:** the What's new panel shows its notes and testing focus when you are up to date. The Mods page shows the real update download size.
- **2.47.64:** the Mods page What's new panel shows the installed version's notes and testing focus.
- **2.47.63:** in-game updates download only the files that changed, with the full download as fallback.
- **2.47.62:** the Command theme gets the New Game and Continue redesigns, the patch version on its bottom bar, and a Shutter close-down when you quit.
- **2.47.61:** the game no longer reads back the whole screen every frame, so big battles run noticeably faster. The menu pointer and the Quick Battle light sweep cost less to draw.

  | Battle | Before | After |
  |---|---|---|
  | 23 ships | 243 fps | 409 fps (+68%) |
  | 81 ships | 72 fps | 83 fps (+16%) |

  Screen readback fix alone, measured on Acid's PC with GridMeX off.
- **2.47.60:** Command theme polish: relay list, KM custom missions, Configure, Mods strip and pad bar fixes, and a fresh menu opens on Main.
- **2.47.59:** docking at a starbase in a Kobayashi Maru Quick Battle refills the second torpedo launcher too. Thanks to Morgan for the log.
- **2.47.58:** the first Quick Battle after starting the game under KM with LcarsNX no longer shows the menu clips over a black mission view.
- **2.47.57:** the Command theme's pages are rebuilt, each with its own frame and colours. The menu no longer opens twice and the left menu no longer flickers.
- **2.47.56:** docking at a starbase reloads every torpedo launcher on ships with more than one. Thanks to Morgan for the report.
- **2.47.55:** Kobayashi Maru ships that separate (like the Galaxy saucer) list each part in Quick Battle, and mutators you switch off stay off.
- **2.47.54:** the Quick Battle ship preview no longer flickers, looks grainy or loses its glows with DLAA, FSR or XeSS on.
- **2.47.53:** with the 4 GB exe, scripts, crew loops and warps no longer stop after long sessions, and some quit crashes are gone, once the game uses more than 2 GB (a stock bug in the action list). Thanks to Morgan for finding it.
- **2.47.52:** the Command menu is back to full speed with the menu light on.
- **2.47.51:** Terra Nova class M planets and real cloud layers on the ocean and standard planets, more stock planets use the new maps, Command theme pressed states, a fade when switching themes, and the SunNX row shows ON when it runs.
- **2.47.50:** 2K planet maps in the patch (about 370 MB smaller) with optional 4K / 8K map packs, a remembered window size, and Exit quits after a resolution change.

Older notes: CHANGELOG.txt in the zip.
</details>

## Install

1. Unzip the patch, easiest inside the game folder next to `stbc.exe` (it asks if it can't find it).
2. Windows 10/11: run `PATCH.bat`. If Windows blocks it: right-click the zip, Properties, tick Unblock, unzip again.
3. Linux (Steam/Proton, Lutris, Wine): run `./patch.sh`. Works best with **Proton-CachyOS**. No Steam launch options needed.
4. Remove: `UNDO.bat` (Linux: `./patch.sh undo`).

Every off switch and what's been tested are in the README inside the zip.

## Highlights

- **Themes.** LCARS Command is the default menu look. Switch live from the **Themes tab**: LCARS Command, LcarsNX, Classic (stock) and your mod's own menus. Colour schemes, 17 mouse cursor skins and drop-in theme packs.
- **New LCARS screens.** Main menu, Configure, Quick Battle with 3D ship preview, Save/Load setups and Spectate, New Game, Continue, Load Game, Multiplayer, quit dialog, loading screen, Startup and Shutdown Sequences.
- **Photo mode (PhotoNX).** Press F12 to freeze the action and fly a free camera. Set time, depth of field, lens, light and colour, then save a PNG to Screen Shots. Shift+F12 brings a hidden bar back.
- **Mods page.** Browse, download and switch mods inside the game, powered by GameFront. Mod textures are converted once, then load fast.
- **Kobayashi Maru support.** Under KM our Quick Battle, Configure, Multiplayer and Co-op pages open from every theme, KM's own settings menus open as LCARS pages under Mod Settings, and KM ships that separate list each part in Quick Battle.
- **Updates itself.** Configure > QOL PATCH checks, downloads, verifies and installs updates, with roll back. Updates download only the files that changed.
- **Anti-aliasing.** SGSSAA built into the game (any GPU, no driver tricks), NVIDIA DLAA, AMD FSR 3.1, Intel XeSS, FXAA and Downsampling, in Configure > AA Mode.
- **Graphics.** Bloom, HDR, per-pixel lighting, ship shadows, colour grading. Every effect has its own switch.
- **New planets and sun (PlanetNX, SunNX).** Planets with atmosphere, real cloud layers, city lights, shadows and eclipses, rings and an animated sun with an HD lens flare. 2K maps in the patch, optional 4K / 8K packs.
- **Widescreen done right, in the exe.** Real widescreen resolutions, Hor+ FOV, HUD and menus scaled for 1440p, 4K and ultrawide. 4:3 unchanged.
- **Smooth mouse (MouseNX).** The graphics layer runs the pointer, so it moves smoothly and stays inside the game window.
- **Faster big battles.** Spare CPU cores handle ship proximity and hull damage (worst big-battle freeze went from 6 s to 0.04 s), GridMeX by Mex keeps 200-ship fights moving, and the game no longer reads back the screen every frame.
- **Faster AI in big battles.** Worst late-battle stall went from 1,149 ms to 37 ms in our 81-ship test.
- **64-bit Memory Helper.** `bchost.exe` holds big data outside the 32-bit game's 4 GB, so big mods and HD textures fit better. If it stops, the game carries on.
- **Texture compression.** Video memory 6.6 GB down to 2.8 GB in our tests.
- **Two torpedo systems.** Ships with two torpedo types fire them separately, with a second torpedo panel (Denacity's idea). Starbases reload every launcher.
- **Co-op (beta).** Play one mission together: lobby with seats, shared targets, bridge view for crew.
- **Controller support (early).** Xbox-style pads, bindable in Configure > Controls.
- **3D Sound (OpenAL)** with headphones, speakers, 5.1 / 7.1 and HRTF.
- **Performance Overlay.** FPS, frame times, every CPU core, GPU, memory and address space.

## Everything the patch does

<details>
<summary><b>Display and video</b></summary>

- Widescreen resolutions up to 3840x2160 (sizes your display reports). New installs start at your desktop size, and the window size is remembered.
- Hor+ FOV built into the exe (our own code, hooked in at the camera sites found in AlphaYellow's FOV fix). FOV sliders act at once.
- HUD Scale, Menu Scale and HUD Width in Configure. HUD, LCARS, fonts and weapon markers fit any resolution, even after changing it in game.
- Borderless windowed, VSync in fullscreen and windowed, 24-bit depth buffer (far less surface flicker).
- The window keeps its size when tools like DisplayFusion try to resize it (thanks Denacity).
- Reworked fullscreen video: intro, logo, credits and end movies play cleanly. Movies play through MovieNX (Full profile). Menu movies keep playing when you alt-tab. Skip Intro Video option.
- Smooth motion even after days of uptime.
</details>

<details>
<summary><b>Controls</b></summary>

- 1:1 mouse, no over-rotation, no lost slow movements. Bridge head-look 1:1 (stock was about 7x too fast).
- MouseNX: smooth pointer drawn by the graphics layer, camera and mouse look speed rows, a menu mouse speed slider, and 17 cursor skins. `[MouseNX] Enabled|0` gives the stock mouse back.
- Mouse wheel scrolls every menu list and sets ship speed outside menus.
- Separate mouse speed and FOV for Tactical and Bridge.
- Bridge camera shake away from the hit side, with a switch and strength slider.
- Controller (early): XInput pads and mouse buttons 4 / 5, LB / RB layers, default pad bindings. `[ControllerNX] Enabled|0` turns it off.
</details>

<details>
<summary><b>Gameplay</b></summary>

- Two torpedo systems. The second draws its own power and follows the Weapons slider.
- Second torpedo systems work in multiplayer when every player has the patch (testing).
- Docking at a starbase reloads every torpedo launcher.
- Torpedo lifetime from the torpedo script (no 60 s limit). Torpedo spreads home in sooner.
- Phasers scroll at the hardpoint's speed, tractors use the hardpoint's colours (thanks VonFrank).
- Weapon hits always light the hull, even on the Borg cube.
- Bridge crew keep their seats after quit and reload.
</details>

<details>
<summary><b>Performance</b></summary>

- Multithreading: 0, 1 or 2 helpers, picked for your CPU.
- Exe CPU fixes: about 30% less main-thread work in big battles.
- AI route-planning cache and collision-check skip. GridMeX collision broadphase by Mex.
- Preload Extended: big effect and ship textures load during the loading screen.
- Texture compression to DDS on first launch, with a progress window.
- Stock memory leak between missions fixed (1.1 GB down to 0.47 GB in our test).
- 64-bit Memory Helper, low-fragmentation heap, no screen readback every frame (big battles up to 68% faster).
</details>

<details>
<summary><b>Graphics</b></summary>

- AA modes: SGSSAA, DLAA, FSR 3.1 native AA, XeSS native AA, FXAA, Downsampling 1.5x / 2x. 3D scene only, menus untouched.
- PlanetNX and SunNX: planets with atmosphere, real cloud layers, city lights, shadows, eclipses, planetshine, rings and ocean glint, and an animated sun with an HD lens flare. 2K maps ship in the patch; optional 4K / 8K packs install beside them. One switch each in Configure.
- Switchable effects: Glow halo (Modern, Stock or Off), HDR Scene, Glow Shimmer Fix (on by default), Per-Pixel Lighting, Deband, Rim Light, Ship Shadows, Colour Grade, Planet Glow, Heat Ripple.
- Bridge viewscreen picture sits flat at every head angle.
- DXVK (Vulkan) set up automatically when supported, with lower input lag and 16x anisotropic filtering. On Windows without a new enough Vulkan, it falls back to Direct3D 9.
- Effects never draw over menus or the HUD.
</details>

<details>
<summary><b>Sound</b></summary>

- High Quality: 64 voices, Full HRTF, stock 22050 Hz output (no whine).
- 3D Sound (OpenAL): DSOAL + OpenAL Soft. Off until you pick it.
</details>

<details>
<summary><b>Menus and screens</b></summary>

- LCARS Command is the default theme. Themes tab: themes, colour schemes, mouse cursor skins, backlit LCARS panels (opt-in).
- Photo mode (F12, PhotoNX): freeze, free camera, time, depth of field, lens, light and colour, PNG pictures in Screen Shots. `[PhotoNX] Enabled|0` turns it off.
- Mods page: browse, download and switch mods (GameFront), a What's new panel, and one restart screen for mod switches and updates.
- Configure with sliders, profiles (Save / Load / Defaults), dropdowns and live previews from the Esc menu. Classic, stock and mod menus get the graphics options too.
- Quick Battle that reads your install's ships and regions (no Foundation needed), 3D ship and bridge previews, drag and drop, saved setups per mod, Spectate with a full cinematic camera.
- New Game (episodes and custom missions in one list), Continue, Load Game, Multiplayer (plus the in-game Esc page), quit dialog, loading screen with a learning progress bar.
- Startup Sequence and Shutdown Sequence.
- Kobayashi Maru: our Quick Battle, Configure, Multiplayer and Co-op from every theme, KM settings menus as LCARS pages under Mod Settings, mission pop-ups work.
- Orion Delta RC4.1: Theme Selector, mutators and Wave Defense show up.
</details>

<details>
<summary><b>Multiplayer and co-op</b></summary>

- LCARS Multiplayer screen: Internet, LAN and Direct Connect on one page, with the online server list. Passworded games show a padlock.
- Hosting opens its port on your router by itself (UPnP).
- Weapon fire no longer dropped in multiplayer and co-op.
- Co-op (beta) from any menu theme: lobby with seats (crew, AI or closed), join in progress, shared targeting, bridge view for crew.
</details>

<details>
<summary><b>Stability and logs</b></summary>

- Crash guards for known stock crashes, including quitting, changing missions, changing Sound Quality and loading a campaign save.
- With the 4 GB flag, scripts, crew loops and warps keep running past 2 GB (stock action list bug, found by Morgan).
- Saving fixed. Old saves still load; a broken object is skipped instead of crashing.
- Finds wrappers that crash the game (dgVoodoo, ReShade) and compatibility mode, and offers to move them aside.
- All logs in the Logs folder: the last 10 runs, plus any run that crashed. One Logging switch in Configure. Script errors show a short line in the console.
- Optional 4 GB (Large Address Aware) flag.
</details>

<details>
<summary><b>The patcher</b></summary>

- One patcher for Windows and Linux, DXVK on or off. Full or Essential (close to stock) install.
- On Linux / Proton the game sets its own DLL overrides, so no launch options are needed.
- Backs up what it changes and writes a receipt. Undo restores only its own backups.
- Every exe change checked against the stock bytes first. Nothing applied blind.
- Script fixes only go over stock files. A mod's own version is left alone.
- Names any file your antivirus removed, with the restore steps.
</details>

## For theme makers

The new menus run on RmlUi, an HTML / CSS-style UI kit drawn by our own renderer inside the game (`rmlnx32.dll`).
- **Themes are folders of files:** layouts in markup, looks in stylesheets, in `RmlUi\themes`. LCARS Command and LcarsNX ship that way.
- **Colour schemes** are small `theme.cfg` packs in `Themes`. The Themes tab lists them.
- **Vector (SVG) art and animations**, sharp at any resolution.

## Thanks

**Totally Games.** For making Bridge Commander in the first place. Over twenty years on, people are still flying it, modding it and finding new ways to sit in the captain's chair. None of this exists without the game they built.

**Third-party parts.** Each covers one piece, and everything else is our own exe fixes and code: **AlphaYellow** (the FOV patch sites, from their MIT-licensed FOV fix), **elishacloud** (dxwrapper, zlib, the DX7 to DX9 step), **RmlUi** by The RmlUi Team (MIT, the new menus) with **FreeType**, **mpv** and **FFmpeg** (LGPL, MovieNX video), **Antonio** font by Vernon Adams and **Teko** (SIL Open Font License, for the LCARS text), **DXVK** by Philip Rebohle and contributors (zlib, optional Vulkan), **DSOAL and OpenAL Soft** by Chris Robinson (kcat) (LGPL, 3D Sound), **NVIDIA DLSS** (DLAA), **AMD FidelityFX FSR 3.1** (MIT), **Intel(R) Xe Super Sampling (XeSS) SDK: Copyright (C) 2025 Intel Corporation**, **FXAA 3.11** by Timothy Lottes / NVIDIA.

**VonFrank.** He won't say it, so I will. He spent years on Bridge Commander: Remastered for the community and for new players. Back then BC was a crashing, buggy mess whatever mod you ran, and Remastered finally made it stable. Because of him new players came, YouTubers took an interest, and new modders, ships and ideas followed. People had ideas and talked a lot, but a domino had missed and everything stalled, leaving just talk and dead projects. He flicked the next one, and many of the engine-level projects going on now, this one included, follow from that. Thanks too for all the advice and ideas on this patch, and for pushing the weapons work: torpedoes, phasers and tractors, systems I'd never dug into. It's the least he deserves.

**Whiskers.** For letting me go on and on at him with ideas this last week or so. I stepped away from Discord and the scene for 3 years and came back bottled up with things to talk about, and he and VonFrank took the brunt of it. Sound advice, and Windows and co-op testing too. <sub>(Riker clone to be sent when technology permits.)</sub>

**BC community:** **Denacity** (Orion Delta, Bedrock, the coloured ammo and fire group ideas, and advice), **Michael Wiley** (advice), **Cuddly** (the 64-voice tip), **Morgan** (Windows testing, logs and finding the 4 GB action list bug), **Daimo**, **Alex400ZZ**, **ACR2023** and **JimmyB76** (testing and logs), **Avalon304** (asked for UI scaling), **Tethys** (for getting me started on Ghidra and exe exploration, about 3 years ago), and everyone who tested, sent logs and put up with broken builds.

**Mark.** For his advice on licences. If you love BC, check out his project, **[Dauntless](https://bc-dauntless.netlify.app/)**, an open reimplementation of the BC engine.

**Nocturnal.** Keep an eye on his Unreal Engine project too (link coming soon).

**MadMikeyB (GameFront).** A huge thank you for opening up GameFront's API so mods can be downloaded right inside the game. **[gamefront.com](https://www.gamefront.com)**

**Also:** **Michael Okuda**, whose LCARS design language the screens follow. And the tools that made the exe work possible: **Ghidra** and **pycdc**.

**The Morrowind modding community:** MGE XE, Greatness7's 64-bit helper work and OpenMW showed what an old engine can do, and they shared it openly. OpenMW alone has been built in the open since 2008, nearly 20 years of work, and MGE XE is open source too. Our Memory Helper follows the same idea.

## Problems

Run `COLLECT-LOGS.bat` (Linux: `./patch.sh logs`), then send the zip it makes with a short note on what happened. Open an issue in **[Issues](../../issues)** here.

Controller causing trouble? Close the game and set `[ControllerNX] Enabled|0` in options.cfg.

## GitHub contributions

- Moriarteh (MeX): GridMeX

---

<sub>Star Trek: Bridge Commander was made by Totally Games and published by Activision. Star Trek belongs to CBS Studios / Paramount. This is a fan project and isn't made or endorsed by any of them.</sub>
