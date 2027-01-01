# BC Unified QoL Patch

[![Windows: supported](https://img.shields.io/badge/Windows-supported-2ea44f?logo=windows&logoColor=white)](#install)
[![Linux: supported](https://img.shields.io/badge/Linux%20(Proton%2FWine)-supported-2ea44f?logo=linux&logoColor=white)](#install)
[![Latest release](https://img.shields.io/github/v/release/aciddesign/STBC-Remastered-Patch?label=latest%20stable)](https://github.com/aciddesign/STBC-Remastered-Patch/releases)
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

**[Download 2.47.82 Stable](https://github.com/aciddesign/STBC-Remastered-Patch/releases/tag/v2.47.82-stable)** (release page: zip, SHA-256 and what's new)
Direct zip: [BC-Unified-QoL-Patch-2.47.82-Stable.zip](https://github.com/aciddesign/STBC-Remastered-Patch/releases/download/v2.47.82-stable/BC-Unified-QoL-Patch-2.47.82-Stable.zip)

- **Newest Beta: [2.47.85 BETA Preview](https://github.com/aciddesign/STBC-Remastered-Patch/releases/tag/v2.47.85-beta-preview)** with volumetric shields, torpedoes and phasers (on by default, rows in Configure > Effects > Light and Glow). For testers; Stable above is the one to play on.
- This is the **Stable** build. New features go to Beta pre-releases on the [Releases page](https://github.com/aciddesign/STBC-Remastered-Patch/releases) first.
- AI torpedo logging is on in this version (one log line per AI torpedo shot, no gameplay change).
- Already have the patch? Configure > QOL PATCH can update it in game (Stable channel; Testing also offers Beta pre-releases), or run the new `PATCH.bat` over your install.
- The "Source code" files on the release pages are only this readme. Older versions: **[Releases page](https://github.com/aciddesign/STBC-Remastered-Patch/releases)**.
- No game files here. You need your own copy: **[Star Trek: Bridge Commander on GOG](https://www.gog.com/en/game/star_trek_bridge_commander)** (DRM-free, the patch supports the GOG exe).

## What's new since 2.45

2.45 was the last normal release. Everything since went out as Beta Previews, and 2.47.82 rolls it all into the first **Stable** build. The short version:

![Galaxy class in the patched game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/galaxy-hero.png)

### Stable and Beta

- **Stable** (this release): builds that went through the betas first. The one to pick for normal play.
- **Beta Previews:** the newest features first, as pre-releases on the Releases page. Expect rough edges, and please tell us what breaks.

Runs on Windows, and on Linux with Proton or Wine.

### Faster, inside the exe

| | |
|---|---|
| ![Screen readback fix](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/card-readback.png) | ![GridMeX by Mex](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/card-gridmex.png) |

- **No more screen readback.** The stock game read the whole screen back every frame. Without it: 23-ship battles 243 to 409 fps (+68%), 81 ships 72 to 83 fps, menus around 1300 fps.
- **GridMeX by Mex.** A new collision grid, written by Mex, that works out which ships are close to each other. Measured on a copy of 2.47.25 (i7-13700K, RTX 3070 Ti, Linux with Proton):

| Battle | Before | With GridMeX |
|---|---|---|
| 200 ships (100 v 100) | a slideshow: under 10 seconds of battle in 2 real minutes | the whole 4-minute battle plays (219 battle seconds in 270 real ones), about 10x faster, clean exit |
| 50 ships (25 v 25) | real time | real time, no extra cost |

- 200-ship battles used to crash most of the time. Now they play through.
- Checked against a slow brute-force count 524 times over 18 runs: 0 missed ship pairs, 0 extra, 0 bail-outs.
- The grid itself costs about 0.06 ms a frame. What's left in a big fight is the engine's own close-range checks, which the stock game pays too.
- In since 2.47.26 and on by default. The MultithreadingNX helper was rebuilt on top of it.
- **81-ship battles today:** about 85 fps median with a 1% low around 40 on the test machine, measured 23-12 on a 2.47.77 copy. In mid-November the same 81-ship battle sat on a long plateau at about 19 fps.
- **The 1 fps stall is gone.** After the Borg cube died in the 81-ship battle, the stock AI rescanned every ship against every other ship every frame and the game fell to about 1 fps. A route cache plus a safe early-out fix it: the stretch after the cube dies went from 15.6 to 63 fps average, the 1% low from 0.9 to 46.8 fps, and frames over a second from 58 to none. Both were checked against the stock maths (0 mismatches over about 2.4 million steps and 1.6 million ship pairs).
- **Fewer hitches.** MultithreadingNX moves damage work and more onto other cores: hitches over 100 ms in the 81-ship battle fell from 132 to about 45 per 100 seconds (5 runs each), and the hull damage pass from 0.50 to 0.28 ms a frame, matched against the stock result on 5 million vertices.
- **No freeze at the first big explosion.** Big effect textures now go to the graphics card behind the loading screen, so the first draw of a big explosion sheet went from 235 ms to under 1 ms.
- **Memory under control.** Mid-battle the game now sits around 1.1 GB of video memory and 1.5 GB of RAM in the Borg benchmark, where it used to peg 5 GB of video memory and 3.4 GB of RAM. In the 81-ship battle the real memory count is about 2.4 GB, and the Performance Overlay shows it live with green, amber and red.
- **Long sessions past 2 GB:** scripts, crew loops and warps no longer stop, from a stock bug in the action list (found by Morgan).
- **Frame Limit and Menu Frame Limit** rows, plus a frame pacer that evens out FPS swings. The Linux windowed VSync cap near 60 fps is fixed.
- **Delta updates.** In-game updates only download the files that changed, often 13 to 16 MB.

| | |
|---|---|
| ![Multithreading](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/card-mt-freeze.png) | ![Late battle stall](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/card-ai-stall.png) |
| ![Memory leak fix](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/card-leak-ram.png) | ![Video memory](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/card-vram.png) |

### Community contributions

People who wrote code for the patch or helped track bugs down:

- **Mex (Moriarteh):** GridMeX, the new collision grid that makes 200-ship battles playable (above).
- **Morgan (mhb210):**
  - Screenshots save as PNG.
  - SpecularKeep: mod-swapped ships keep their shine maps.
  - Keys that mods add through MLeo's Key Foundation now show on the Controls page.
  - Found the stock bug that stopped scripts and warps in sessions past 2 GB.
  - Found that starbases only reloaded a ship's first torpedo launcher.
  - Long-running tests and logs on Kobayashi Maru, DS9FX and Galaxy Charts installs.
- **MadMikeyB (GameFront):** opened up GameFront's API so the Mods page can download mods inside the game.
- **Testers whose logs led to fixes:** Daimo (KM, 4K windowed), Alex400ZZ (KM, crash guards, Controls reset), JimmyB76 (Windows without Vulkan), ACR2023 (display settings repair), and everyone on the betas.

Want to help? Pull requests are welcome, and contributors are credited in [GitHub contributions](#github-contributions).

### VolumetriX (VolX): volumetric shields and weapons

Shields, phasers and torpedoes drawn as real volumes instead of flat sprites, timed and placed by the engine itself. VolX lands in the Beta channel first, right after this release.

**Shields:** bubbles that ripple where they are hit, with many looks to pick from (made in the Shield editor, see Tools). In game, a Galaxy taking fire from a Sovereign at game speed:

| | |
|---|---|
| ![Default v2 in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-loop-defaultv2.gif)<br>Default v2 | ![Hard-light hex in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-loop-15-hard-light-hex.gif)<br>Hard-light hex |
| ![TNG classic in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-loop-1-tng-classic.gif)<br>TNG classic | ![First Contact bubble in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-loop-2-first-contact-bubble.gif)<br>First Contact bubble |
| ![Sovereign crisp in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-loop-10-sovereign-crisp.gif)<br>Sovereign crisp | ![Voyager in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-loop-8-voyager.gif)<br>Voyager |
| ![Conformal in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-loop-4-conformal.gif)<br>Conformal |  |

| | | |
|---|---|---|
| ![TNG strong mottle in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-still-9-tng-strong-mottle.png)<br>TNG strong mottle | ![Wave breaker in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-still-12-wave-breaker.png)<br>Wave breaker | ![Ripple wave in game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/ingame-shield-still-5-ripple-wave.png)<br>Ripple wave |

**Weapons:** phasers, disruptors, torpedoes, pulses and plasma, all drawn by VolX and hitting the shield in game:

| | | |
|---|---|---|
| ![Sovereign phasers and photons](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/volx-weapons-sovereign.gif)<br>Sovereign: phasers and photon torpedoes | ![Defiant pulse phasers and photons](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/volx-weapons-defiant.gif)<br>Defiant: pulse phaser cannons and photons | ![Warbird disruptors and plasma](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/volx-weapons-warbird.gif)<br>Warbird: disruptors and plasma |

### Being polished now

Not in the patch yet. None of this is new: most of it was parked while stability came first, and much of it already runs in the engine. It's built on the same shaders the game uses, and it comes out a little better once it's in, so what's left is time and polish. Nothing goes out until it's right.

- **EffectsNX:** new ship deaths, hull hits, debris and warp core breaches built into the game, made with the FX editor. Effect art can go up to 8K and 16K shockwaves and still run great.

A few of the ship deaths and warp core breaches from the effects library (each row runs left to right over a few seconds):

![Ship deaths from the effects library](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fx-library-ship-deaths.jpg)

![Warp core breaches from the effects library](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fx-library-core-breaches.jpg)

- **Planet crashes:** a ship can come down from orbit, through the air and crash on the surface, in one seamless flight. The crash scene and its camera angles are inspired, of course, by Star Trek Generations, to show off the seamless move from space to the planet. It makes heavy use of texture streaming (below). Short clips, 1080p:

**Separation**

[![Play video: saucer crash separation](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-separation-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-separation.mp4)

**Entry**

[![Play video: saucer crash entry](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-entry-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-entry.mp4)

**Through the clouds**

[![Play video: saucer crash clouds](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-clouds-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-clouds.mp4)

**Impact**

[![Play video: saucer crash impact](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-impact-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-impact.mp4)

**Landing**

[![Play video: saucer crash landing](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-landing-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/saucer-crash-landing.mp4)

[Watch the full crash in higher quality on YouTube](https://www.youtube.com/watch?v=MY2wFZ67-Hk)

- **Texture streaming:** planets load their textures in the background while you fly, stepping up from 1K to 8K as you get closer, with no pop-in and no stutter. Ships are being tested with it too. It's what lets the planet crash go from orbit to treetops in one flight. From a test flight with the streaming panel on (top right); a video will follow once a few issues are fixed:

| | |
|---|---|
| ![Texture streaming: approaching Terra Nova](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/texstream-approach-terra-nova.png) | ![Texture streaming: a ship passing a planet](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/texstream-ship-pass.png) |

- **Hull damage and break-up:** real holes you can see into, decks inside, and ships that break apart where they were hit.

![Inside the break: torn decks, frames and fires](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/damage-deck-layering.png)

![The saucer splits open](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/breakup-split-r32.png)

[![Play video: breakup clip](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/breakup-clip-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/breakup-clip.mp4)

- **Collisions:** ships scrape, crumple and bounce instead of clipping through each other. The twisted metal and the way hulls bend and tear take their lead from Destruction Derby first and foremost.

[![Play video: collision galaxy starbase 1080p](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/collision-galaxy-starbase-1080p-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/collision-galaxy-starbase-1080p.mp4)

[Collision video in full 1440p](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/collision-galaxy-starbase-1440p60.mp4)

| | |
|---|---|
| ![A held phaser opens the hull down to the decks](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/hull-hole-burning-decks-1440p.png)<br>A held phaser burns through to the decks | ![A small ship scrapes along a Warbird and tears its hull](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/collision-defiant-warbird-1440p.png)<br>A scrape tears a Warbird's hull open |

- **Maybe later, "Damage 3.0":** once the current damage look is finished and fast, and only if it doesn't cost too much performance: better fires, force fields lit by the scene, and small, cheap crew animations inside hull breaches. Crew would scramble, hold on or try repairs, and not everyone makes it. It would only show on your own ship and ships very close to the camera. (Idea talked through with Mex.)

- **A new ship look:** hull plates that catch the light, soft shadows that ships cast on themselves and on each other, lit windows and engine glow that bloom like they do on film, a dark side that stays dark, and a subtle heat shimmer behind the impulse engines. It takes its cues from the Nemesis effects artists, the DS9 fleet shots and Nano's look, and it runs on stock ships with no new textures needed. In game, from a test build:

![In game, hero view](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-game-11-hero-newest-build.png)

| | |
|---|---|
| ![In game, nebula and other ships' shadows](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-game-12-nebula-ship-shadows-newest-build.png) | ![In game, underside](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-game-13-underside-newest-build.png) |

The look it's heading to:

| | |
|---|---|
| ![Dark side](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-look-02-dark-side.png) | ![Engines close](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-look-03-engines-close.png) |

Shadows from what passes between the ship and the sun: another ship, or a planet as the ship flies into its shadow, with the light turning warm through the planet's air on the way in:

| | |
|---|---|
| ![In full sun](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-shadow-1-clear.png)<br>In full sun | ![Another ship passes between it and the sun](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-shadow-2-ship-passing.png)<br>Another ship passes between it and the sun |
| ![Flying into a planet's shadow, sunlight through the air](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-shadow-3-planet-dusk.png)<br>Into a planet's shadow: sunlight through the air | ![Deep in the planet's shadow, lit by its own windows](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-shadow-4-planet-shadow.png)<br>Deep in the shadow, lit by its own windows |

The heat shimmer behind the impulse engines, and plasma moving in the bussard collectors:

![Impulse engine heat shimmer and moving bussard plasma](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-impulse-heat-haze-bussard-loop-1280.gif)

![Close up: bussard plasma and impulse heat shimmer](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-impulse-heat-haze-bussard-loop-closeup.gif)

The moving bussard plasma in game, from a test build:

| | |
|---|---|
| ![In game: moving bussard plasma, test build](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-ingame-bussard-plasma-1280.gif) | ![In game, close up: moving bussard plasma, test build](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-ingame-bussard-plasma-closeup.gif) |

- **Warp:** a new warp jump. The nacelles glow up from their own glow maps, burst, and the ship leaves with the classic flash. In-game test build, work in progress:

![Warp jump](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/warpnx-ingame-jump-b3k.gif)

| | | |
|---|---|---|
| ![Nacelle glow](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/warpnx-ingame-nacelle-glow.png) | ![Nacelle burst](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/warpnx-ingame-nacelle-burst.png) | ![Warp flash](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/warpnx-ingame-flash-b2r-rear.png) |

Warp looks in development:

![Nine warp looks](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/warpnx-presets-9.png)

- **Nebulas** you fly through, like the Badlands.

[![Play video: badlands nebula](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/badlands-nebula-poster.jpg)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/badlands-nebula.mp4)

- **Space dust and skyboxes:** new space dust and new star backdrops, both nearly done.

- **AI captains:** enemy captains driven by a language model, who pick their fights and talk back. Work has started.

- **Photo mode lights and battle replays:** place your own spot and point lights in photo mode, and record a battle, then watch it back from the Replay tab, pause, scrub and take shots from any angle.

| | |
|---|---|
| ![Photo mode spot light](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/pnx_light_spot.png) | ![Replay tab](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/pnx_replay_play.png) |

- **Camera lenses:** Wide (21mm), Nano inspired (40mm, with a nod to Nemesis), Game (64mm, today's view) and Long (76mm), so you can frame a ship the way a film camera would. Lengths are 35mm-film equivalents.

![Four camera lenses](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shiplook-lens-sheet-4-lenses.png)

### Netrek in Bridge Commander (early UI work)

Something I've wanted for about 20 years. [Netrek](https://www.netrek.org/) is "the first Internet team game": a free, open-source Star Trek battle game from 1988 that people still play online today. Up to 16 players, in four empires, fight over a galaxy of 40 planets.

How it plays:
- Each empire starts with 10 planets. Your team wins by taking the enemy's planets, and taking them all wipes that empire out.
- To take a planet, you bomb its armies down, then beam your own troops onto it. You can only carry troops after you've scored kills, so dogfighting and invading go hand in hand.
- Ship classes range from fast scouts to slow battleships and troop-carrying assault ships, with a starbase as the team's anchor. You fight with phasers and photon torpedoes, and watch your fuel, shields, hull and heat while you do.
- It's teamwork first: escorting the troop carrier, holding the front, calling for help.

What we're doing:
- BC becomes a real Netrek client. It connects to real Netrek servers, so the rules stay the classic ones, but you fly BC's ships with BC's handling and weapons.
- The four empires are the Federation, the Klingons, the Romulans and the Cardassians, who stand in for Netrek's Orions.
- It has a TNG-style LCARS screen, with a tactical map, a ship status panel and the classic stats on Tab. There's no sign-up: your captain name is your Netrek name.
- For now it's 2.5D and stays close to the original game: 3D ships and space, played on Netrek's flat map. Later it grows into fully 3D maps and modes.
- A standalone version on our own DirectX 9 renderer is planned, and both versions will play together.

Early UI work from the current build. None of it is final, and a video will follow once it's all live:

| Ship select | In battle (zoomed-out view) |
|---|---|
| ![NetrekNX ship select: Cardassian battleship](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/netreknx-readme-1-ship-select.png) | ![NetrekNX in battle, zoomed out: true Netrek sizes, weapon arcs, team score bar](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/netreknx-readme-2-in-battle.png) |

![NetrekNX game over: Victory page with galaxy map and top pilots](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/netreknx-readme-3-victory.png)

### Looks

| | |
|---|---|
| ![Earth day side](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/planetnx-earth-day.png)<br>Earth: clouds and air | ![Earth night side](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/planetnx-earth-night.png)<br>Earth at night: city lights and aurora |
| ![Saturn's rings](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/planetnx-saturn-rings.png)<br>Saturn's rings | ![The sun and its lens flare](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/sunnx-sun-offcentre.png)<br>SunNX: the sun and its lens flare |

- **Anti-aliasing, polished and faster:** the AA modes (SGSSAA built into the game on any GPU with no driver tricks, NVIDIA DLAA, AMD FSR 3.1, Intel XeSS, FXAA, Downsampling) got fixes and speed-ups through the betas, including a sharper DLAA with no smear. Configure > AA Mode.
- **Sharper 3D previews:** the Quick Battle ship and bridge previews draw cleaner and sharper, with crash fixes.
- **PlanetNX and SunNX:** planets with atmosphere, real cloud layers, night side city lights and a Terra Nova class M. 2K maps in the patch, optional 4K and 8K packs.
- **Photo mode (F12)** with free camera and super-resolution PNGs. Screenshots save as PNG, and mod-swapped ships keep their shine maps (both by Morgan).
- **Optional HD fonts:** sharp menu and HUD letters at high resolutions (off by default).
- HDR lens flare sits in front of the sun again (thanks Morgan). Weapon light on hulls matches the sun.

![SGSSAA on (left) and off (right)](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/sgssaa-left-on-right-off.png)

### Menus and mods

![LCARS Command main menu](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/01-main-command.png)

Coming to Beta and Stable soon: LCARS Command with real 3D in the menu. The planet, the starbase and a Galaxy flying out into orbit are drawn by the game itself, not a video.

![LCARS Command with live 3D](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/command-3d-menu.gif)

| | |
|---|---|
| ![TNG 2375 colour scheme](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/02c-main-command-tng2375.png) | ![Configure, Display with AA Mode](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/03-configure-display-aa-mode.png) |
| ![Mods page](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/04-mods-gamefront-list.png) | ![Quick Battle with 3D preview](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/05-quick-battle-setup-3d-preview.png) |
| ![New Game](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/06-new-game-missions-map.png) | ![Multiplayer](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/07a-multiplayer-games.png) |

The LcarsNX theme, here under Kobayashi Maru, with and without the Themes drawer:

| | |
|---|---|
| ![LcarsNX New Game under KM](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/08a-lcarsnx-newgame-missions.png) | ![LcarsNX with the Themes drawer open](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/08b-lcarsnx-themes-drawer.png) |

VonFrank's Remastered theme, under Remastered, in two colour schemes. It gets polished very soon, and Orion Delta compatibility shortly after:

| | |
|---|---|
| ![Remastered theme, New Game, Picard colours](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/remastered-theme-picard.png) | ![Remastered theme, New Game, TNG 2375 colours](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/remastered-theme-tng2375.png) |

- **LCARS Command** is the new default theme, next to LcarsNX, Classic and your mod's own menus. Switch live from the Themes drawer, with colour schemes, 17 cursor skins and a picture of each theme.
- **The stock menus are still there.** Pick Stock BC (or your mod's own, like Stock KM) in the Themes drawer any time. None of the new menu designs are final.
- **VonFrank's Remastered theme** is next, to be polished very soon. Orion Delta compatibility is being polished shortly too. Optional RmlUi themes for Orion Delta and possibly Kobayashi Maru will follow. They're optional, so your mod's own menus stay as they are.
- New screens: New Game with a scrolling mission list and map, Load Game, Multiplayer, quit dialog, Startup and Shutdown Sequences.
- **Quick Battle:** 3D ship and bridge previews, saved setups per mod, Spectate camera, KM ships that separate list each part.
- **Mods page:** browse, download and switch mods inside the game, powered by GameFront (thanks MadMikeyB). Our Configure, Multiplayer and Quick Battle pages open under every mod, so you can always switch back (thanks Morgan).
- **Kobayashi Maru:** Mod Settings menus on hand-built installs, mission pop-ups like the Galaxy Charts treaty, mutators that stay off, KM's Configure beeps gone (thanks Daimo), plus a separate KM fixes pack on the Releases page.
- **Orion Delta:** our Configure and Mods pages open again (thanks Morgan).

### Configure, camera and display

| | |
|---|---|
| ![Configure, Display with the AA Mode list](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/cfg-display-aa-open.png) | ![Configure, Effects](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/cfg-effects.png) |
| ![Configure, View with the FOV sliders](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/cfg-view.png) | ![Configure, Controls](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/cfg-controls.png) |

- Everything lives in one LCARS Configure screen, and most settings now apply live: VSync, HUD Scale and the FOV sliders (in 5-degree steps), with no restart.
- **Smoother camera follow** when the chase camera swings round a ship.
- Viewscreens work on mod bridges again, also with MSAA on.
- Starbases reload every torpedo launcher, not just the first.
- Texture Converter switch, and a Logs folder for when you need to send us one.

### Controls and sound

- **MouseNX:** smooth 1:1 pointer that grows with the screen above 1080p, with a Pointer Size slider (thanks Daimo).
- Controls page shows keys that mods add through MLeo's Key Foundation (thanks Morgan), and DEFAULT puts every key back (thanks Alex400ZZ).
- Early controller support for Xbox-style pads.
- **3D Sound (OpenAL)** with headphones, speakers, 5.1, 7.1 and HRTF.

### Stability

- Stock crash guards: quitting, escape pods mid-battle (thanks Alex400ZZ), HUD Scale in a mission (thanks Daimo), loading some old saves, the Quick Battle preview.
- Windows PCs without Vulkan or DXVK start again and fall back to Windows' own Direct3D 9 (thanks JimmyB76).
- Faster start with many mod textures (thanks Alex400ZZ), and no start-up hang with Skip Intro in fullscreen.
- **Antivirus:** a few scanners (mostly BitDefender-based ones and Kaspersky) flag bchelp.dll, the MultithreadingNX helper. It's a false positive; we cut the flags down a lot for this release and are reporting the rest to the vendors.

### Co-op (beta)

- Co-op from any menu theme: lobby with seats (crew, AI or closed), join in progress, shared targets and a bridge view for the crew. Weapon fire no longer drops in multiplayer.

### Where it's heading

No roadmap, but a few things I've talked about with a lot of you over the last few months are still very much the aim:

- **Co-op campaign.** The single player campaign is the next thing coming to co-op.
- **Bigger crew roles,** later on: science making countermeasures, electronic warfare, scanning for an enemy's weak spots.
- **The bridge in VR,** crewed together on co-op missions. Further off, but still the dream.
- **Better AI.** Upgrading and expanding the AI, then sharing a better editor for it, so modders can shape how ships fight.
- **A mission editor,** if there's still interest in classic Bridge Commander missions.
- **An engine for any kind of Trek game.** Tools so people can build their own Trek games on top of this, space, ground or whatever they like.

### Tools for modders (coming)

Not in the patch yet. These are being built alongside it, for modders and ship makers.

- **Hardpoint editor:** open any ship, see and move its weapons and systems in 3D, check fire order, power and which system a hit from each side reaches.

![Hardpoint editor](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/b1-hardpointnx-galaxy.png)

| | |
|---|---|
| ![Fire order](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/b2-hardpointnx-systems-fire-order.png) | ![Hit map](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/b3-hardpointnx-systems-hit-map.png) |

- **Ship material editor:** shine, surface and engine glow per ship, with stock and yours side by side. Saves small settings files and never touches the ship's own files.

![Material editor](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/d-materialnx-sovereign-compare.png)

- **FX editor:** volumetric explosions, fire, smoke, plasma, arcs and shockwaves, with a library of over 200 presets.

![FX library fire presets](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fx-library-fire.png)

The editor, with its new look:

| | |
|---|---|
| ![FX editor: big death](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-editor-big-death.png)<br>Big death (chain explosion) | ![FX editor: FX library](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-editor-fx-library.png)<br>FX library: jets, plumes, trails, shockwaves |
| ![FX editor: Borg cube death](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-borg-cube-death.png)<br>Borg cube death (First Contact) | ![FX editor: volume and photo detail](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-editor-volume-photo.png)<br>Volume and photo detail |

Old editor, new editor and the Hardpoint editor, side by side:

![Old FX editor, new FX editor and the Hardpoint editor](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-old-new-hardpoint.png)

Playing in the editor:

| | | |
|---|---|---|
| ![Big death](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-bigdeath.gif)<br>Big death ([mp4](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-bigdeath.mp4)) | ![Breach](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-breach.gif)<br>Breach ([mp4](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-breach.mp4)) | ![Thruster plume](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-thruster.gif)<br>Thruster plume ([mp4](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-thruster.mp4)) |

- **Cutscene editor:** lay out in-engine cutscenes visually, with ships, cameras and weapons on a timeline. Work has started.

- **Theme editor:** live preview of the RmlUi menus. Click any part to see what it is and which script runs it. Here it is with VonFrank's Remastered layout loaded.

![Theme editor with VonFrank's Remastered layout](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/theme-editor-remastered.png)

- **Shield looks:** made and tested in the Hardpoint editor's Shields tab, which can also give each ship its own look. The FX editor and a small standalone Shield editor use the same look files. Nine looks so far, from TNG classic and the First Contact bubble to Voyager violet, shown on the stock Galaxy mid-hit.

![Nine shield looks](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shield-editor-9-looks.png)

| | |
|---|---|
| ![TNG classic](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shield-1-tng-classic.gif) | ![Voyager](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/shield-8-voyager.gif) |

The Shields tab in the Hardpoint editor:

![Shields tab in the Hardpoint editor](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/hardpointnx-shields-tab.png)

And the same looks in the FX editor:

![Shield looks in the FX editor](https://raw.githubusercontent.com/aciddesign/STBC-Remastered-Patch/readme-media/docs/img/fxeditor-editor-shields.png)

### Thanks

Mex (GridMeX), Morgan, Daimo, Alex400ZZ, JimmyB76, MadMikeyB and GameFront, VonFrank for Remastered, thatguybrian, and everyone who tested the betas and sent logs. The full credits list is in the patch.

The Galaxy class in many of these pictures is Michael Wiley's Enterprise-D (the Galaxy in VonFrank's Remastered), used with thanks. The Kobayashi Maru shots show KM's Galaxy (model by P81/Admiral, textures by Scotchy). The ships in the VolX shots come from VonFrank's Remastered: the Sovereign by WileyCyote, the Defiant by Skye Dodds, and the Warbird.

**Want to get involved?** Collabs are very welcome. Just message me and let's talk. The code goes GPLv3 once it's closer to feature complete.

**Found a bug?** Open an [issue on GitHub](https://github.com/aciddesign/STBC-Remastered-Patch/issues) or tell us on Discord.

Every build's own notes are on the [Releases page](https://github.com/aciddesign/STBC-Remastered-Patch/releases).

## Install

1. Unzip the patch, easiest inside the game folder next to `stbc.exe` (it asks if it can't find it).
2. Windows 10/11: run `PATCH.bat`. If Windows blocks it: right-click the zip, Properties, tick Unblock, unzip again.
3. Linux (Steam/Proton, Lutris, Wine): run `./patch.sh`. Works best with **Proton-CachyOS**. No Steam launch options needed.
4. Remove: `UNDO.bat` (Linux: `./patch.sh undo`).

Every off switch and what's been tested are in the README inside the zip.

## Highlights

- **Themes.** Switch the menu look live from the **Themes tab**: LcarsNX, LCARS Command, Classic (stock) and your mod's own menus. Colour schemes, mouse cursor skins and drop-in theme packs.
- **New LCARS screens.** Main menu, Configure, Quick Battle with 3D ship preview, Save/Load setups and Spectate, New Game, Load Game, Multiplayer, quit dialog, loading screen, Startup and Shutdown Sequences.
- **Mods page.** Browse, download and switch mods inside the game, powered by GameFront.
- **Updates itself.** Configure > QOL PATCH checks, downloads, verifies and installs updates, with roll back.
- **Anti-aliasing.** SGSSAA built into the game (any GPU, no driver tricks), NVIDIA DLAA, AMD FSR 3.1, Intel XeSS, FXAA and Downsampling, in Configure > AA Mode.
- **Graphics.** Bloom, HDR, per-pixel lighting, ship shadows, colour grading, new planets and sun (PlanetNX, SunNX). Every effect has its own switch.
- **Widescreen done right, in the exe.** Real widescreen resolutions, Hor+ FOV, HUD and menus scaled for 1440p, 4K and ultrawide. 4:3 unchanged.
- **Smooth mouse (MouseNX).** The pointer moves smoothly and stays inside the game window.
- **Multithreading.** Spare CPU cores handle ship proximity and hull damage. Worst big-battle freeze went from 6 s to 0.04 s.
- **Faster AI in big battles.** Worst late-battle stall went from 1,149 ms to 37 ms in our 81-ship test.
- **64-bit Memory Helper.** `bchost.exe` holds big data outside the 32-bit game's 4 GB, so big mods and HD textures fit better. If it stops, the game carries on.
- **Texture compression.** Video memory 6.6 GB down to 2.8 GB in our tests.
- **Two torpedo systems.** Ships with two torpedo types fire them separately, with a second torpedo panel (Denacity's idea).
- **Co-op (beta).** Play one mission together: lobby with seats, shared targets, bridge view for crew.
- **Controller support (early).** Xbox-style pads, bindable in Configure > Controls.
- **3D Sound (OpenAL)** with headphones, speakers, 5.1 / 7.1 and HRTF.
- **Performance Overlay.** FPS, frame times, every CPU core, GPU, memory and address space.

## Everything the patch does

<details>
<summary><b>Display and video</b></summary>

- Widescreen resolutions up to 3840x2160 (sizes your display reports). New installs start at your desktop size.
- Hor+ FOV built into the exe (our own code, hooked in at the camera sites found in AlphaYellow's FOV fix). FOV sliders act at once.
- HUD Scale, Menu Scale and HUD Width in Configure. HUD, LCARS, fonts and weapon markers fit any resolution, even after changing it in game.
- Borderless windowed, VSync in fullscreen and windowed, 24-bit depth buffer (far less surface flicker).
- Reworked fullscreen video: intro, logo, credits and end movies play cleanly. Menu movies keep playing when you alt-tab. Skip Intro Video option.
- Smooth motion even after days of uptime.
</details>

<details>
<summary><b>Controls</b></summary>

- 1:1 mouse, no over-rotation, no lost slow movements. Bridge head-look 1:1 (stock was about 7x too fast).
- Mouse wheel scrolls every menu list and sets ship speed outside menus.
- Separate mouse speed and FOV for Tactical and Bridge.
- Bridge camera shake away from the hit side, with a switch and strength slider.
- Controller (early): XInput pads and mouse buttons 4 / 5, LB / RB layers, default pad bindings. `[ControllerNX] Enabled|0` turns it off.
</details>

<details>
<summary><b>Gameplay</b></summary>

- Two torpedo systems. The second draws its own power and follows the Weapons slider.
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
- 64-bit Memory Helper, low-fragmentation heap, no needless GPU readback every frame.
</details>

<details>
<summary><b>Graphics</b></summary>

- AA modes: SGSSAA, DLAA, FSR 3.1 native AA, XeSS native AA, FXAA, Downsampling 1.5x / 2x. 3D scene only, menus untouched.
- PlanetNX and SunNX: planets with atmosphere, clouds and city lights, an animated sun with an HD lens flare.
- Switchable effects: Glow Bloom, HDR Scene, Glow Shimmer Fix (on by default), Per-Pixel Lighting, Deband, Rim Light, Ship Shadows, Colour Grade, Planet Glow, Heat Ripple.
- Bridge viewscreen picture sits flat at every head angle.
- DXVK (Vulkan) set up automatically when supported, with lower input lag and 16x anisotropic filtering.
- Effects never draw over menus or the HUD.
</details>

<details>
<summary><b>Sound</b></summary>

- High Quality: 64 voices, Full HRTF, stock 22050 Hz output (no whine).
- 3D Sound (OpenAL): DSOAL + OpenAL Soft. Off until you pick it.
</details>

<details>
<summary><b>Menus and screens</b></summary>

- Themes tab: themes, colour schemes, mouse cursor skins, backlit LCARS panels (opt-in).
- Configure with sliders, profiles (Save / Load / Defaults), dropdowns and live previews from the Esc menu. Classic, stock and mod menus get the graphics options too.
- Quick Battle that reads your install's ships and regions (no Foundation needed), 3D ship and bridge previews, drag and drop, saved setups per mod, Spectate with a full cinematic camera.
- New Game, Load Game, Multiplayer (plus the in-game Esc page), quit dialog, loading screen with a learning progress bar.
- Startup Sequence and Shutdown Sequence.
- Orion Delta RC4.1: Theme Selector, mutators and Wave Defense show up.
</details>

<details>
<summary><b>Multiplayer and co-op</b></summary>

- LCARS Multiplayer screen: Internet, LAN and Direct Connect on one page. Passworded games show a padlock.
- Weapon fire no longer dropped in multiplayer and co-op.
- Co-op (beta) from any menu theme: lobby with seats (crew, AI or closed), join in progress, shared targeting, bridge view for crew.
</details>

<details>
<summary><b>Stability and logs</b></summary>

- Crash guards for known stock crashes, including quitting, changing missions, changing Sound Quality and loading a campaign save.
- Saving fixed. Old saves still load; a broken object is skipped instead of crashing.
- Finds wrappers that crash the game (dgVoodoo, ReShade) and compatibility mode, and offers to move them aside.
- All logs in the Logs folder: the last 10 runs, plus any run that crashed. Script errors show a short line in the console.
- Optional 4 GB (Large Address Aware) flag.
</details>

<details>
<summary><b>The patcher</b></summary>

- One patcher for Windows and Linux, DXVK on or off.
- Backs up what it changes and writes a receipt. Undo restores only its own backups.
- Every exe change checked against the stock bytes first. Nothing applied blind.
- Script fixes only go over stock files. A mod's own version is left alone.
- Names any file your antivirus removed, with the restore steps.
</details>

## Coming next: a new UI system (for theme makers)

The menus are moving to a new UI layer built on RmlUi, an HTML / CSS-style UI kit drawn by our own renderer inside the game.
- **Themes become files you can edit:** layouts in markup, looks in stylesheets. Make a full theme, or just a colour scheme.
- **Lots of options:** your own layouts, fonts and colours; animations and transitions; gradients; blur, glow and drop-shadow filters; vector (SVG) art; After Effects animations as Lottie files.
- **Sharp at any resolution**, with live reload while you edit.
- **Drop-in theme folders** that the Themes tab lists.

## Thanks

**Totally Games.** For making Bridge Commander in the first place. Over twenty years on, people are still flying it, modding it and finding new ways to sit in the captain's chair. None of this exists without the game they built.

**Third-party parts.** Each covers one piece, and everything else is our own exe fixes and code: **AlphaYellow** (the FOV patch sites, from their MIT-licensed FOV fix), **elishacloud** (dxwrapper, zlib, the DX7 to DX9 step), **Antonio** font by Vernon Adams (SIL Open Font License, for the LCARS text), **DXVK** by Philip Rebohle and contributors (zlib, optional Vulkan), **DSOAL and OpenAL Soft** by Chris Robinson (kcat) (LGPL, 3D Sound), **NVIDIA DLSS** (DLAA), **AMD FidelityFX FSR 3.1** (MIT), **Intel(R) Xe Super Sampling (XeSS) SDK: Copyright (C) 2025 Intel Corporation**, **FXAA 3.11** by Timothy Lottes / NVIDIA.

**VonFrank.** He won't say it, so I will. He spent years on Bridge Commander: Remastered for the community and for new players. Back then BC was a crashing, buggy mess whatever mod you ran, and Remastered finally made it stable. Because of him new players came, YouTubers took an interest, and new modders, ships and ideas followed. People had ideas and talked a lot, but a domino had missed and everything stalled, leaving just talk and dead projects. He flicked the next one, and many of the engine-level projects going on now, this one included, follow from that. Thanks too for all the advice and ideas on this patch, and for pushing the weapons work: torpedoes, phasers and tractors, systems I'd never dug into. It's the least he deserves.

**Whiskers.** For letting me go on and on at him with ideas this last week or so. I stepped away from Discord and the scene for 3 years and came back bottled up with things to talk about, and he and VonFrank took the brunt of it. Sound advice, and Windows and co-op testing too. <sub>(Riker clone to be sent when technology permits.)</sub>

**BC community:** **Denacity** (Orion Delta, Bedrock, the coloured ammo and fire group ideas, and advice), **Michael Wiley** (advice), **Cuddly** (the 64-voice tip), **Morgan** (some Windows testing), **Tethys** (for getting me started on Ghidra and exe exploration, about 3 years ago), and everyone who tested, sent logs and put up with broken builds.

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
- [Morgan (mhb210)](https://github.com/mhb210): SpecularKeep (texture swaps no longer wipe specular maps), PNG screenshots, mod keys from MLeo's Key Foundation on the Controls page, crash and bug reports from testing
- Destructor1701: the idea for the LCARS speed brackets (in development)

---

<sub>Star Trek: Bridge Commander was made by Totally Games and published by Activision. Star Trek belongs to CBS Studios / Paramount. This is a fan project and isn't made or endorsed by any of them.</sub>
