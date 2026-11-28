# Changelog

All notable changes to BrawlVita. Dates are release dates; the format follows [Keep a Changelog](https://keepachangelog.com/).

## [0.2 beta] - 2026-11-28

The performance and polish update.

### Added
- **Performance mode** (default): busy maps now run smoothly. Some map backgrounds use animated 2D textures (neon signs, glowing
  screens) that the game rebuilt every frame; the installer now draws each one once into a still picture. The arcade Gem Grab map went
  from **5-6 fps to 56-78 fps**, Hot Zone on the same background runs at **60-70 fps**, with the same colours. Switch back any time with
  `graphics=quality`.
- **On-screen fps counter** (`fps_counter=1`, or the checkbox in the installer).
- **Real pins**: pins you own come from your save (plus the default battle pins). A Brawl Pass pin pack gives 3 pins you do not own yet
  (common, the third one sometimes rare).
- **Name change** works and is saved.
- **Inbox** (menu -> Inbox): players coming from v0.1 get a free **Mega Box** as update compensation (it opens when you close the inbox).
- **New version notice**: when Wi-Fi is on, BrawlVita asks GitHub once per start for the newest release and lists it in the inbox.
  Nothing about you is sent. Turn it off with `update_check=0`.
- Installer: **Graphics** choice (Performance / Quality), **fps counter** option, **update mode** (files that are already on the Vita
  are skipped, saves are never touched), **update check** (tells you when a newer release is on GitHub).

### Changed
- **Boxes follow the 2020 rules**: every roll gives coins and power points; a Mega Box gives about 210 coins and 200 power points spread
  over 5 brawlers in a random split (was: fewer, split evenly).
- **Offers with several boxes** open every box one after another (was: one box with everything inside).
- **Brawl Pass / Trophy Road rewards with a fallback box** (pin pack, brawler, skin + Big Box): you only get the box when you already own
  the main reward.
- The game's own saved settings (what you have seen, club chat read state, ...) are kept per profile.

### Fixed
- **Gadgets and star powers** now show up and work in battle: every one on the Max profile, and the ones you get from boxes on the
  other profiles.
- **Equipped skins** are now used in matches (they only showed on the home screen).
- Crash when claiming a Brawl Pass or Trophy Road tier that has a box as its second reward (brawlers, pin packs).
- Bought Brawl Pass tiers and the Brawl Pass itself were lost after a restart.
- Trophy Road rewards could be skipped (marked claimed) without being collected.
- Unread club messages came back after every restart or match.
- Brawlers behind an open popup were drawn upside down.
- Installer: "unsafe entry" error when the output folder was picked with the Browse button.
- Installer: the update check never found a release (GitHub's 'latest' link skips pre-releases).
- Installer: the Vita's USB drive did not show up in the drive list (it is now found by its folders; a Browse button was added).
- A save that was cut off while being written is recovered at the next start.

### Known issues
- Friendly battles are not available yet (planned for a later update).
- See the [known issues](README.md#-known-issues) in the README.

## [0.1 beta] - 2026-11-21

First public release.

### Added
- Native port of Brawl Stars v29 (Android) to the PS Vita: the game's own ARMv7 code runs on the Vita through a so-loader with shims
  for libc, threads, OpenGL ES (vitaGL), audio, input and a small fake Java layer.
- Built-in offline server: home, shop with a daily rotation, Brawl / Big / Mega Boxes, Brawl Pass, quests, events with map rotation,
  trophies, Trophy Road, levels, battle log, Brawl TV.
- A living world of 1200 bot players and 60 bot clubs that keep playing while the Vita is off: leaderboards, matchmaking against bots near
  your trophies, clubs with chat (Vita keyboard), bot profiles.
- Three profiles, each its own save and world: Normal, Modded (infinite resources), Max (everything unlocked).
- Vita controls (sticks and buttons) and touch.
- Windows installer: builds the game data from your two v29 APKs, downloads the high-resolution pictures, custom cover art, folder /
  USB / FTP delivery, optional kubridge install.

[0.2 beta]: https://github.com/SnackyOfficial/BrawlVita/releases/tag/v0.2-beta
[0.1 beta]: https://github.com/SnackyOfficial/BrawlVita/releases/tag/v0.1-beta
