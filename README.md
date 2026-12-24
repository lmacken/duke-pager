<div align="center">

# 🍍 Duke Nukem 3D for the WiFi Pineapple Pager ☢️

**The whole shareware episode, full screen, in your pocket. Come get some.** 😎

![Duke Nukem 3D running on a WiFi Pineapple Pager](img/hero.gif)

**[🚀 Get playing](#-get-playing)** ·
**[🎮 Buttons](#-buttons)** ·
**[💡 Tips](#-tips)** ·
**[🔒 Why no download?](#-why-there-is-no-download)** ·
**[🔧 Hacking on it](#-hacking-on-it)**

</div>

[JFDuke3D](http://www.jonof.id.au/jfduke3d) on the Hak5 WiFi Pineapple Pager. You
build it yourself, with two commands, and copy it over by USB.

## 💥 What you get

- 🖥️ **A sharp, full-screen picture** at the panel's own 480×222
- ⚡ **25 frames a second**, measured on a Pager, which is as fast as the panel goes
- 🌈 **Smooth light**: Duke's own colours, without the stripes and blotches that 256 of
  them make in the dark
- 🔫 **All six levels** of the shareware episode, *L.A. Meltdown*
- 🎮 **Six buttons that do it all**: fire while you sidestep, jump, crouch, items, map
- 🔊 **Sound effects** through the Pager's buzzer (no music)
- 📳 **It shakes** when Duke gets hurt
- 💾 **Saved games**, demos, and a USB keyboard if you plug one in

## 📸 Pictures

| | |
|:---:|:---:|
| ![Duke on the roof with his pistol, a ship crashing behind him](img/rooftop.png)<br>🌃 Hollywood Holocaust | ![A street at night with a neon cinema sign](img/street.png)<br>🎬 Off to the cinema |
| ![A pig cop next to an exploding rocket](img/pig-cop.png)<br>🐷 The LAPD has changed | ![An octabrain attacking, a shotgun pointed at it](img/octabrain.png)<br>🧠 Octabrain, up close |
| ![A rocket exploding across the water](img/waterside.png)<br>🚀 Special delivery | ![An alien trooper in a corridor, Duke holding a pipe bomb](img/trooper.png)<br>💣 He hasn't seen the pipe bomb |

These are the port's own pictures, dot for dot, with the game's Brightness turned up.

## 🚀 Get playing

**You need** Linux (or Windows with WSL), `git`, `curl`, `python3`, and
[Podman](https://podman.io) or Docker.

### 1️⃣ Build it 🔨

```bash
git clone https://github.com/lmacken/duke-pager
cd duke-pager
tools/get-shareware     # the shareware game, into data/
tools/package           # the program, into build/package/duke3d/
```

☕ The first time, this downloads OpenWrt's compiler: 700 MB.

### 2️⃣ Copy it to the Pager 🔌

Connect the Pager by USB, then:

```bash
ssh root@172.16.52.1 mkdir -p /root/payloads/user/games
scp -r build/package/duke3d root@172.16.52.1:/root/payloads/user/games/
scp data/DUKE3D.GRP root@172.16.52.1:/root/payloads/user/games/duke3d/
```

### 3️⃣ Play 🕹️

On the Pager: **Payloads → Games → Duke Nukem 3D**, and press any button.

> 💿 **Do you own the full game?** Copy its `DUKE3D.GRP` instead. It should work, but
> nobody has tried it yet.

## 🎮 Buttons

![What every button does](img/buttons.svg)

| | Press | To |
|:---:|---|---|
| 🚶 | D-pad | walk and turn |
| 🔫 | 🔴 Red | fire, also with Green held |
| 🚪 | 🟢 Green | open doors, press switches |
| ↔️ | 🟢 Green + left / right | sidestep |
| 🦘 | 🟢 Green + up | jump |
| 🦆 | 🟢 Green + down | crouch, and again to stand up |
| 🔁 | ⚡ Power | next weapon |
| ↩️ | ⚡ Power + down | previous weapon |
| 🎒 | ⚡ Power + left / right | choose an item: medkit, jetpack ... |
| 💊 | ⚡ Power, held and let go | use it |
| 🗺️ | ⚡ Power + up | map: over the game, by itself, off |
| 💾 | 🟢 Green + ⚡ Power | save (D-pad let go) |
| 📋 | 🔴 Red + 🟢 Green at once | menu (D-pad let go), also to load and to quit |

In menus and for questions, 🟢 is **yes** and 🔴 is **no**.

| | |
|:---:|:---:|
| ![The row of items at the bottom of the screen](img/items.png)<br>🎒 Power + left / right: your items | ![The map, seen from above](img/map.png)<br>🗺️ Power + up, twice: the map |

## 💡 Tips

- 🔆 **Too dark?** Options, Video Settings, Brightness. The payload also turns the
  screen up while you play (`BRIGHT` in `payload.sh`).
- 💾 **Save often.** Green + Power: a short pause, and no name to type.
- ⏱️ **How fast is it?** Put an empty file called `fpslog` in the game's folder on the
  Pager. After you quit, `fps.log` is next to it.
- 🕹️ **Rather like 1996?** An empty file called `classic` in the same place brings the
  256 colours back.

## 🔒 Why there is no download

A built copy of this game cannot be passed on without breaking a licence:

- **The game's code** is under the [GNU GPL](engine/GPL.TXT), version 2 or
  later. A program with GPL code in it may only be passed on under the GPL as a
  whole, with no further restrictions (sections 2 and 6).
- **The Build engine** it runs on is under Ken Silverman's
  [own licence](engine/jfbuild/buildlic.txt): over the internet only, free of
  charge, nothing commercial. Those are further restrictions.

The built program is both in one file. For that case the GPL is plain: who
cannot meet all the terms at once may not distribute it at all (section 7).
Only the authors could allow it, and this project has no such permission.

The source is another matter. Here every file stays under its own licence, as in
JFDuke3D, and both licences let you change it, build it and run it for yourself.
So that is what is published, and the building is left to you. **Please don't
pass on what you built**, as a file or on a Pager, sold or free.

**The game's data** belongs to its owners and is not here either. The shareware
release may be passed on free of charge, but only complete and unchanged. So
`tools/get-shareware` downloads the complete release from a public archive, and
unpacks it on your computer.

This is a careful reading of the licences, not legal advice. If you hold rights
in any of this and see something wrong, or would allow more, please open an
issue.

## 🔧 Hacking on it

| | |
|---|---|
| 🎯 `engine/` | JFDuke3D and its libraries (`UPSTREAM` says which commits) |
| 📟 `engine/pager/` | everything that is the Pager's: screen, buttons, sound |
| 📦 `payloads/` | the payload |
| 🧪 `tests/` | the tests, in an emulator of the Pager's processor: [how they work](tests/README.md) |
| 🛠️ `tools/` | getting the data, packaging |

## 📜 Licence

- The game, its libraries, and what was written for the Pager: GNU GPL, version
  2 or later.
- `engine/jfbuild/`, and in `engine/pager/` `pager_layer.c` and `direct*`: the Build
  engine's licence.
- The pictures of the game in `img/` show Duke Nukem 3D, © 1996 3D Realms
  Entertainment. They are here to show what this is, and are not under the GPL.

[NOTICE.txt](NOTICE.txt) names everybody whose work is in this.

Made by a fan, for nothing. Duke Nukem and WiFi Pineapple are trademarks of their
owners, who have nothing to do with it. 🍍
