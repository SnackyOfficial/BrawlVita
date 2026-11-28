<div align="center">

# BrawlVita

### Brawl Stars v29, running natively on the PlayStation Vita

[![Version](https://img.shields.io/badge/version-0.2%20beta-orange)](CHANGELOG.md)
[![Platform](https://img.shields.io/badge/platform-PS%20Vita-003791)](#-requirements)
[![Offline](https://img.shields.io/badge/mode-fully%20offline-2ea44f)](#-what-brawlvita-adds)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Stars](https://img.shields.io/github/stars/SnackyOfficial/BrawlVita?style=flat&logo=github)](https://github.com/SnackyOfficial/BrawlVita/stargazers)
[![Downloads](https://img.shields.io/github/downloads/SnackyOfficial/BrawlVita/total?logo=github)](https://github.com/SnackyOfficial/BrawlVita/releases)

**[Download](https://github.com/SnackyOfficial/BrawlVita/releases) · [Install guide](#-install-in-5-minutes) · [Changelog](CHANGELOG.md) · [Report a bug](https://github.com/SnackyOfficial/BrawlVita/issues)**

</div>

> [!TIP]
> **Enjoying BrawlVita? Give the project a ⭐ star** (top right of this page). It is free, takes one click, and it is the best way to
> support the project and help other Vita owners find it.

BrawlVita is an unofficial, fully offline port of **Brawl Stars v29 (Android)** to the PS Vita. It is a **native port, not an emulator**:
the game's own ARM code runs directly on the Vita's ARM CPU, and BrawlVita supplies everything around it - graphics, sound, controls and
a small server inside the app, so the whole game works without any network.

> [!IMPORTANT]
> This repository contains **only our own code** - no game files, libraries, art, music or text. You need your own copies of two v29 APKs
> ([requirements](#-requirements)). BrawlVita is not affiliated with, endorsed or sponsored by Supercell. Brawl Stars is a trademark of
> Supercell.

---

## 📑 Contents

- [Features](#-what-brawlvita-adds)
- [Performance](#-performance)
- [Requirements](#-requirements)
- [Install in 5 minutes](#-install-in-5-minutes)
- [Profiles and settings](#%EF%B8%8F-profiles-and-settings)
- [Controls](#-controls)
- [How it works](#-how-it-works)
- [Known issues](#-known-issues)
- [Roadmap](#%EF%B8%8F-roadmap)
- [FAQ](#-faq)
- [Build from source](#%EF%B8%8F-build-from-source)
- [Bug reports](#-bug-reports)
- [Legal](#%EF%B8%8F-legal) · [License](#-license) · [Credits](#-credits)

---

## ✨ What BrawlVita adds

The offline v29 APK this port starts from only had a maxed account and bot battles. BrawlVita turns it into a full game:

| | Feature | Details |
|---|---|---|
| 👤 | **3 profiles** | Normal (start from 0), Modded (infinite resources), Max (everything unlocked) - each its own save and world |
| 🏆 | **Real progression** | Trophies per brawler, Trophy Road rewards, trophy league resets with star points, experience and levels |
| 🛒 | **Shop** | Daily rotation: special offers, 6 daily deals, 6 skins, seasonal skins in their season, purchases are kept |
| 📦 | **Boxes** | Brawl, Big and Mega Boxes with 2020 drop rules: brawlers by rarity, power points, gadgets, star powers |
| 🎟️ | **Brawl Pass** | Free and premium track, quests (daily and season), pin packs with real pins |
| 🗺️ | **Events** | Map rotation of the time, Boss Fight on weekends |
| 🌍 | **A living world** | 1200 bot players and 60 bot clubs that keep playing while your Vita is off |
| 📊 | **Leaderboards** | Global and local: players, clubs, every brawler |
| ⚔️ | **Matchmaking** | Bots near your trophies, each with a name, brawlers and power levels; their skill follows their rank |
| 💬 | **Clubs** | Join one, see who is online, chat with the Vita keyboard (club mates answer), members join, leave and get promoted |
| 📺 | **Brawl TV** | Watch bot matches |
| 🎮 | **Vita controls** | Sticks and buttons, plus touch |
| 🚀 | **Performance mode** | Busy maps at 60 fps instead of 5 ([details](#-performance)) |

---

## ⚡ Performance

Some map backgrounds are full of animated neon signs and glowing screens. The game rebuilt every one of them on the CPU every frame,
which the Vita cannot keep up with. In **Performance mode** (the default) the installer draws each of them once into a still picture -
same colours, the signs just stand still.

| Map (background) | v0.1 | v0.2 Performance |
|---|---:|---:|
| Arcade Gem Grab map | 5-6 fps | **56-78 fps** |
| Hot Zone (arcade background) | ~5 fps | **60-70 fps** |
| Canyon Heist map (no animated textures) | 57-72 fps | 57-72 fps |

Backgrounds that benefit: arcade, mortuary (spooky), minicity, the graveyard Showdown map, bazaar and gift shop. 27 of the 42 backgrounds
have no animated textures and look exactly the same in both modes.

> [!NOTE]
> Want the animated signs back? Set `graphics=quality` (see [settings](#%EF%B8%8F-profiles-and-settings)). Busy maps will be slower.

---

## 📋 Requirements

| What | Notes |
|---|---|
| PS Vita / PS TV | Firmware 3.60-3.74 with **HENkaku / h-encore / Enso** and **VitaShell** (tested on a PS Vita 1000, 3.65) |
| **kubridge** plugin | By TheOfficialFloW - the installer can add it over FTP, or [by hand](#kubridge-by-hand) |
| Free space | About 350 MB on `ux0:` |
| Windows PC | For the installer (Linux / macOS: run `installer/brawlvita_installer.py` with Python 3 + Pillow; folder and FTP modes) |
| **Offline v29 APK** | Your own copy. Its libraries must match these SHA-256 hashes (the loader is made for this exact build) |
| **Original v29 APK** (29.270) | Your own copy. Only Colette's 3D model is taken from it (the offline APK's copy is wrong) |

<details>
<summary><b>APK library hashes</b> (click to expand)</summary>

| File | SHA-256 |
|---|---|
| `lib/armeabi-v7a/libg.so` | `a96de7c77ef6fdf850eab24fdcf35c3ab93d0b52135b15dc82c8e23669e0574d` |
| `lib/armeabi-v7a/libfmod.so` | `a7d6bf28b1f89a672197a081a4c80742813c4e3e33014a84859dac7192201c00` |

The installer checks these for you and tells you when the APK is the wrong build.

</details>

---

## 🚀 Install in 5 minutes

1. **Download** `BrawlVitaInstaller.exe` from the [Releases](https://github.com/SnackyOfficial/BrawlVita/releases) page and start it.
2. **Pick your two APKs**: the offline v29 APK and the original v29 APK.
3. **Choose a profile** (Normal, Modded or Max) and the **graphics** (Performance is recommended).
4. *(Optional)* Pick your own **cover art** - icon, LiveArea background, start screen. Any picture works; it is resized and converted for
   the Vita automatically.
5. Keep **"Download the high-resolution pictures"** on (needs internet - skin pictures that were never inside the APK).
6. **Choose how the files get to your Vita** and press **Install**:

<details>
<summary><b>🔌 USB</b> - fastest</summary>

1. In VitaShell press **START** → *USB mode*, connect the cable.
2. In the installer pick **USB** - the Vita's drive is found automatically (or use **Browse**).
3. Press **Install**. When it is done, leave USB mode on the Vita.

</details>

<details>
<summary><b>📶 FTP</b> - no cable</summary>

1. In VitaShell press **SELECT** - it shows an IP address.
2. In the installer pick **FTP** and type that IP address. Tick *install kubridge* if you do not have it yet.
3. Press **Install**.

</details>

<details>
<summary><b>📁 Folder</b> - copy it yourself</summary>

1. Pick **Folder** and a place on your PC, press **Install**.
2. Copy `ux0_data_BrawlVita` to the Vita as `ux0:data/BrawlVita`, and `BrawlVita.vpk` anywhere on `ux0:`.

</details>

7. **On the Vita**: install `ux0:BrawlVita.vpk` with VitaShell and start **BrawlVita** from the LiveArea. The first start takes 1-2 minutes.

> [!TIP]
> **Updating from an older version?** Run the new installer the same way. Files that are already on the Vita are skipped and your saves
> are never touched.

### kubridge by hand

Download `kubridge.skprx` from [github.com/TheOfficialFloW/kubridge/releases](https://github.com/TheOfficialFloW/kubridge/releases), copy it
to `ur0:tai/`, add the line `ur0:tai/kubridge.skprx` under `*KERNEL` in `ur0:tai/config.txt` (or `ux0:tai/config.txt` if you use that one)
and reboot.

---

## ⚙️ Profiles and settings

Everything is set in **`ux0:data/BrawlVita/config.txt`** (edit it with VitaShell, then restart the game):

```ini
profile=normal        # normal | modded | max
graphics=performance  # performance | quality
fps_counter=0         # 1 = show the fps in the top-left corner
```

| Profile | What you get | Save file |
|---|---|---|
| `normal` | A new account from 0 | `profile_normal.txt` |
| `modded` | Normal, with infinite gems, coins, power points and star points | `profile_modded.txt` |
| `max` | Every brawler at rank 35 and power 10, all skins, pins, icons and name colours, Brawl Pass and Trophy Road claimed, max level, infinite resources | `profile_max.txt` |

Each profile also has its own bot world (`world_<profile>.bin`). Delete a profile's files to start it over.

---

## 🎮 Controls

| Vita | In game |
|---|---|
| Left stick / D-pad | Move |
| Right stick | Aim |
| **R** or **Cross** | Attack |
| **L** | Super |
| **Square** | Gadget |
| Touch screen | Everything, like on a phone |

---

## 🔧 How it works

```mermaid
flowchart LR
    subgraph Vita["PS Vita (ARMv7 Cortex-A9)"]
        L["BrawlVita loader<br/>(ELF so-loader + code patches)"]
        G["libg.so<br/>the game's own ARM code"]
        S["Shims<br/>libc · pthread · files"]
        V["Graphics<br/>OpenGL ES 2 on vitaGL"]
        J["Fake Java layer<br/>keyboard · settings"]
        O["Offline server<br/>shop · boxes · pass · bots · clubs"]
        L -->|loads and links| G
        G <--> S
        G <--> V
        G <--> J
        G <-->|game messages| O
    end
    APK["Your APKs"] -->|installer| D["ux0:data/BrawlVita<br/>assets + libraries"]
    D --> L
```

<details>
<summary><b>Technical deep-dive</b> (click to expand)</summary>

**Native, not emulated.** The Android game is an ARMv7 shared library (`libg.so`). The Vita has an ARMv7 CPU too, so the loader maps the
library into memory, applies its relocations and resolves every import against our own implementations - the same approach as the
well-known Vita so-loader ports. No instruction is translated.

**Shims.** The library expects Android: bionic libc, pthreads, an asset manager, EGL / OpenGL ES 2, OpenSL / audio tracks and a Java VM.
BrawlVita implements each of them on top of the Vita SDK: GLES 2 goes through vitaGL (with our patches for render targets and depth /
stencil handling), audio through `sceAudioOut`, files through `sceIo`, and a small fake JNI answers the Java calls the game makes
(keyboard, saved settings, device info).

**Offline server.** The game talks to its server with binary messages. BrawlVita answers them inside the app, written from observed
behaviour: login and home data, shop offers, box contents, Brawl Pass claims, quests, events, battle results, leaderboards and clubs. Your
progress is saved after every change.

**The living world.** 1200 bots and 60 clubs are generated once per profile. Each bot has a name, a region, a daily schedule, a hidden skill
and its own brawlers. While the Vita is off nothing runs; at the next start the matches that "happened" since then are simulated in a few
milliseconds, so leaderboards and clubs move on their own.

**Performance mode.** Scene materials can use an animated 2D clip as their texture. The installer reads the clips from your own game
files, draws frame 0 of each into a PNG and writes a copy of each scene that uses those PNGs. With `graphics=performance` the loader opens
the copies; with `graphics=quality` the originals.

**Fixes inside the game.** A few behaviours are patched in memory at start-up (e.g. the PS Vita's screen orientation for 3D previews,
bot difficulty, screens that expected a live server). Patches check the original instructions first and are logged.

</details>

<details>
<summary><b>Repository layout</b></summary>

| Folder | Contents |
|---|---|
| `loader/` | ELF loader, code patches, the offline server (home data, shop, boxes, Brawl Pass, quests, battles, bot world, clubs), profiles |
| `shims/` | bionic libc, pthread, file and asset access, sockets, GLES 2 on vitaGL, EGL |
| `jni/` | the fake Java VM (keyboard, saved settings) |
| `gfx/`, `audio/` | texture decoding, GL setup, the Vita keyboard dialog, audio output |
| `installer/` | the Windows installer and the Performance mode baker |
| `tests/` | tests for the pure-logic parts that run on a PC |
| `tools/` | build scripts, vitaGL patches, crash dump reader |

</details>

---

## 🐞 Known issues

- **Friendly battles** are not available yet.
- Some maps may still dip below 30 fps in big fights.
- The first start takes 1-2 minutes, and a match can freeze for a few seconds at its start while it loads.
- The battle log shows results but not the other players or replays.
- New worlds start with every bot at 0 trophies and one brawler, so early opponents mostly use the same brawler.
- Not done yet: club invites, "wants to play" requests from bots, kicking or promoting members yourself, bot battle logs, Power Play.
- Saving the bot world after a battle can cause a short hitch.

Found something else? [Open an issue](#-bug-reports).

---

## 🗺️ Roadmap

- [x] Native port, offline server, saved progress (0.1)
- [x] Living world: bots, leaderboards, clubs, chat (0.1)
- [x] Performance mode: busy maps at 60 fps (0.2)
- [x] Real pins, name change, saved Brawl Pass purchases (0.2)
- [ ] Friendly battles (custom map / mode, bots, no trophies)
- [ ] No freeze at the start of a match
- [ ] Battle log with players
- [ ] Club invites, play requests, kick / promote
- [ ] Power Play

---

## ❓ FAQ

<details>
<summary><b>Where do I get the APKs?</b></summary>

We cannot link or share them. You need your own copies of the offline v29 APK and the original v29 (29.270) APK.

</details>

<details>
<summary><b>Can I play online with other people?</b></summary>

No. BrawlVita is fully offline; every opponent and club mate is a bot from your own world.

</details>

<details>
<summary><b>Black screen or the game closes at start</b></summary>

Check that **kubridge** is installed and listed under `*KERNEL`, then reboot. Make sure the files are in `ux0:data/BrawlVita` (with
`lib/` and `assets/` inside). Still stuck? Open an issue with `ux0:data/BrawlVita/log.txt` attached.

</details>

<details>
<summary><b>The installer does not find my Vita over USB</b></summary>

Start VitaShell's USB mode first, then press **Refresh** in the installer - or pick the drive with **Browse**.

</details>

<details>
<summary><b>Does it work on PS TV?</b></summary>

Untested so far - BrawlVita is tested on a PS Vita 1000. Tell us if you try it!

</details>

<details>
<summary><b>Will my save survive updates?</b></summary>

Yes. Saves are separate files that the installer never overwrites.

</details>

---

## 🛠️ Build from source

With **Docker Desktop** running:

```bash
./build.sh        # Linux / macOS
build.bat         # Windows
```

This builds `BrawlVita.vpk`. Then `installer/build_exe.bat` packs the installer. Full details, host tests and crash dumps:
[docs/BUILD.md](docs/BUILD.md).

---

## 📮 Bug reports

Please [open an issue](https://github.com/SnackyOfficial/BrawlVita/issues) with:

1. Your **profile** (normal / modded / max) and **graphics** setting
2. **What you did** and what happened (map / mode / screen)
3. The log file **`ux0:data/BrawlVita/log.txt`** (and a `.psp2dmp` file from `ux0:data/` if the game crashed)

---

## ⚖️ Legal

BrawlVita is a loader and an offline server written from observed behaviour; it contains no code, data or assets of the game. Use it
only with copies of the game you own, on your own console, and do not share the files the installer writes. Running a modified game client
may break the publisher's terms of service; BrawlVita has no online features. See [LEGAL.md](LEGAL.md).

## 📄 License

Our code is released under the [MIT License](LICENSE).

## 🙏 Credits

- [S.B.](https://github.com/PeterHackz) - Original Offline V29
- [vitaSDK](https://vitasdk.org) and [vitaGL](https://github.com/Rinnegatamante/vitaGL) by Rinnegatamante
- [kubridge](https://github.com/TheOfficialFloW/kubridge) by TheOfficialFloW
- [VitaShell](https://github.com/TheOfficialFloW/VitaShell) by TheOfficialFloW
- **Claude** (Anthropic) - code, reverse-engineering notes and tests

---

<div align="center">

### ⭐ If BrawlVita made your Vita a little more fun, please star the repo!

[![Star on GitHub](https://img.shields.io/github/stars/SnackyOfficial/BrawlVita?style=social)](https://github.com/SnackyOfficial/BrawlVita/stargazers)

</div>
