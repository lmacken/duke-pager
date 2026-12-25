<div align="center">

# 🍍 Duke Nukem 3D for the WiFi Pineapple Pager ☢️

**The whole shareware episode, full screen, in your pocket. Come get some.** 😎

![Duke Nukem 3D running on a WiFi Pineapple Pager](img/hero.gif)

**[🚀 Get playing](#-get-playing)** ·
**[🎮 Buttons](#-buttons)** ·
**[💡 Tips](#-tips)** ·
**[🧠 Engine](#-what-is-new-in-the-engine)** ·
**[🔒 Why no download?](#-why-there-is-no-download)** ·
**[🔧 Hacking on it](#-hacking-on-it)**

[![tests](https://github.com/lmacken/duke-pager/actions/workflows/tests.yml/badge.svg?branch=ci-staging)](https://github.com/lmacken/duke-pager/actions/workflows/tests.yml)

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
- 💾 **Saved games**, demos, and a USB keyboard if one is plugged in before the start

## 📸 Pictures

| | |
|:---:|:---:|
| ![Duke on the roof with his pistol, a ship crashing behind him](img/rooftop.png)<br>🌃 Hollywood Holocaust | ![A street at night with a neon cinema sign](img/street.png)<br>🎬 Off to the cinema |
| ![A pig cop next to an exploding rocket](img/pig-cop.png)<br>🐷 The LAPD has changed | ![An octabrain attacking, a shotgun pointed at it](img/octabrain.png)<br>🧠 Octabrain, up close |
| ![A rocket exploding across the water](img/waterside.png)<br>🚀 Special delivery | ![An alien trooper in a corridor, Duke holding a pipe bomb](img/trooper.png)<br>💣 He hasn't seen the pipe bomb |

These are the port's own pictures, dot for dot, with the game's Brightness turned up.

## 🚀 Get playing

**You need** Linux (or Windows with WSL), `git`, `curl`, `python3`, and
[Podman](https://podman.io) or Docker. On the Pager, firmware 2.1.0 or later: older
ones have no sound and show fewer frames.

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

## 🧠 What is new in the engine

The game is [JFDuke3D](https://github.com/jonof/jfduke3d), Jonathon Fowler's port, with
the same levels and the same rules. What had to change is mostly how it draws. The Pager
is a small machine: a 580 MHz MIPS processor with 32 KB of cache and no floating point,
and a screen that is mounted sideways and takes 39 ms to receive a picture.

### ⚡ Faster

A frame takes **38% fewer instructions** than in the first version that ran here: an
estimated 15 ms of work, where it was 22.

| | |
|---|---|
| 🎯 **Drawn where it is shown** | JFDuke3D draws a picture in 256 colours, which then had to be turned on its side and converted. Now walls, floors and sprites go straight into the panel's own 16-bit image. |
| 🧮 **No floating point** | Sloped floors asked for it at every pixel, and here that is done in software. Counting zeros gives the same answer, checked for all 4 billion inputs. |
| 🔁 **Tighter loops** | The loops that draw are unrolled, keep their tables in registers, and look colours up with the processor's DSP instructions. |
| 🧵 **A thread for the screen** | While one picture is being sent, the game makes the next. It starts as late as it can, so what you see is what you pressed last. |
| 🎞️ **Even motion** | Things move by the real time between two frames, always 40 ms, and not by 33 in one and 42 in the next. |
| 🎥 **Cheaper camera screens** | Each picture from a security camera cost 131,070 divisions that nothing used. |
| 🚀 **A quicker start** | The game's scripts are looked up in a hash table, not word by word: about 1.8 seconds less, by estimate. |

### 🌈 Better looking

- **Smooth light.** The game makes things darker by picking the nearest of its 256
  colours, which gives stripes and blotches. Here the light has 64 steps instead of 32,
  in the panel's 65,536 colours. The steps follow the game's own table, so a red room
  stays red.
- **Real glass.** What is see-through is mixed from the colours themselves.
- **Finer shades.** What falls between two of the panel's colours is drawn as a fine
  chequerboard of both.
- **No bare corners** when the view tips over on a wide screen, as it does when Duke dies.

### 🐛 Bugs fixed

These are in the JFDuke3D this started from too. The first ones came out of tests with
the compiler's memory checkers on, in every corner of all six levels; the others were
known to other ports of the game, and are written anew here.

- It read and wrote outside its arrays in several places.
- It loaded words from odd addresses, which crashes on a MIPS processor.
- Quitting while the demo of the last game played crashed.
- Without a sound device, New Game waited for ever for a sound to end.
- Looking up or down on a wide screen, shots missed the crosshair
  ([NBlood](https://github.com/NBlood/NBlood/commit/83a4cfebc)).
- Pictures on walls were cut off at the edges of a wide view
  ([NBlood](https://github.com/NBlood/NBlood/commit/f46f49dc4)).
- Slopes far away in the dark lit up
  ([NBlood](https://github.com/NBlood/NBlood/commit/ee0453d49)).
- A thawing slime could be drawn with a picture that is not its own
  ([NBlood](https://github.com/NBlood/NBlood/commit/58aa447e5)).
- Steps on some duct panels made no sound
  ([mikrosk](https://github.com/mikrosk/jfduke3d/commit/07eecc76d50dae3d6d79f3716d9dbf316a9ef816)).

### 📟 Made for the Pager

- Six buttons do the work of a keyboard, and a fight never opens the menu by accident.
- Sounds are shaped for a buzzer that cannot play low notes.
- Saved games name themselves, and the hints on the screen name the Pager's buttons.
- The menu for changing the keys is closed: the Pager's buttons press them.

Every file that was changed says so at its top. [`engine/UPSTREAM`](engine/UPSTREAM) has
the exact versions to compare with, and what is only for the Pager is in
[`engine/pager/`](engine/pager) or behind `#ifdef PAGER`.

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
| 🤖 `.github/` | the same tests on GitHub, for pull requests and every branch but `main` |
| 🛠️ `tools/` | getting the data, packaging, and `push-main`: onto `main`, once the tests on GitHub pass |

```bash
tests/setup     # once: the compiler and a container for the tests
tests/run       # does Duke still work? A minute or two, no Pager needed
```

## 📜 Licence

- The game, its libraries, and what was written for the Pager, with the tools and the
  tests: GNU GPL, version 2 or later.
- `engine/jfbuild/`, and in `engine/pager/` `pager_layer.c` and `direct*`: the Build
  engine's licence.
- The pictures of the game in `img/` show Duke Nukem 3D, © 1996 3D Realms
  Entertainment. They are here to show what this is, and are not under the GPL.

[LICENSE.txt](LICENSE.txt) says where each licence is, and [NOTICE.txt](NOTICE.txt) names
everybody whose work is in this.

Made by a fan, for nothing. Duke Nukem and WiFi Pineapple are trademarks of their
owners, who have nothing to do with it. 🍍
