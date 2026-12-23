# Duke Nukem 3D for the WiFi Pineapple Pager

A prototype: [JFDuke3D](http://www.jonof.id.au/jfduke3d) on the Hak5 WiFi
Pineapple Pager, at the panel's full 480x222. The shareware episode has been
played on a real Pager; the tests run in an emulator of its processor.

There is nothing to download: you [build it yourself](#build-and-run-it), with
two commands. [Why](#why-there-is-no-download).

- All of the shareware episode; the full game's DUKE3D.GRP should work and has
  not been tried.
- Sound effects through the buzzer, shaped for it as in the Doom port. No music.
- The motor runs when Duke is hurt. Saved games, demos, a USB keyboard.
- The screen is brighter while the game runs (`BRIGHT` in `payload.sh`). Still
  too dark: Options, Video Settings, Brightness.
- Estimated 25 frames a second, which is as fast as the panel goes
  (see [tests/README.md](tests/README.md) for how far to trust that).

## Buttons

| | |
|---|---|
| D-pad | walk and turn |
| Red | fire, also with Green held |
| Green | open doors, press switches |
| Green + left / right | sidestep |
| Green + up | jump |
| Green + down | crouch, and again to stand up |
| Power | next weapon |
| Power + down | previous weapon |
| Power + left / right | choose an item: medkit, jetpack ... |
| Power, held and let go | use it |
| Power + up | map: over the game, by itself, off |
| Green + Power | save (D-pad let go) |
| Red + Green at once | menu (D-pad let go), also to load and to quit |

In menus and for questions, Green is yes and Red is no.

## Build and run it

You need Linux (or Windows with WSL), `git`, `curl`, `python3`, and
[Podman](https://podman.io) or Docker.

**1. Build it.** The first time this downloads OpenWrt's compiler, 700 MB.

    git clone https://github.com/lmacken/duke-pager
    cd duke-pager
    tools/get-shareware     # the shareware game, into data/
    tools/package           # the program, into build/package/duke3d/

**2. Copy it to the Pager,** connected by USB.

    ssh root@172.16.52.1 mkdir -p /root/payloads/user/games
    scp -r build/package/duke3d root@172.16.52.1:/root/payloads/user/games/
    scp data/DUKE3D.GRP root@172.16.52.1:/root/payloads/user/games/duke3d/

Do you own the full game? Copy its `DUKE3D.GRP` instead.

**3. Play.** On the Pager: Payloads, Games, Duke Nukem 3D, and any button.

To work on it, see [tests/README.md](tests/README.md).

## What is where

    engine/         JFDuke3D and its libraries (UPSTREAM says which commits)
    engine/pager/   everything that is the Pager's
    payloads/       the payload
    tests/          the tests
    tools/          getting the data, packaging

## Why there is no download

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

## Licence

- The game, its libraries, and what was written for the Pager: GNU GPL, version
  2 or later.
- `engine/jfbuild/` and `engine/pager/pager_layer.c`: the Build engine's licence.

[NOTICE.txt](NOTICE.txt) names everybody whose work is in this.
