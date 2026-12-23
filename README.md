# Duke Nukem 3D for the WiFi Pineapple Pager

A prototype: [JFDuke3D](http://www.jonof.id.au/jfduke3d) on the Hak5 WiFi
Pineapple Pager, at the panel's full 480x222. It runs in an emulator of the
Pager's processor and passes its tests there. **It has not been on a real Pager
yet.**

- All of the shareware episode; the full game's DUKE3D.GRP should work and has
  not been tried.
- Sound effects through the buzzer, shaped for it as in the Doom port. No music.
- The motor runs when Duke is hurt. Saved games, demos, a USB keyboard.
- Estimated 25 frames a second, which is as fast as the panel goes
  (see [tests/README.md](tests/README.md) for how far to trust that).

## Buttons

| | |
|---|---|
| D-pad | walk and turn |
| Red | fire |
| Green | open doors, press switches |
| Green + left / right | sidestep |
| Green + up | jump |
| Green + down | crouch, and again to stand up |
| Power | next weapon |
| Power, held | use the chosen item, the medkit first |
| Green + Power | save |
| Red + Power | load |
| Red + Green | menu |

In menus and for questions, Green is yes and Red is no.

## Build and install

    tools/get-shareware     # the game's data, into data/
    tests/setup             # the compiler (and the tests' emulator)
    tools/package           # build/duke3d-pager.zip

Unpack the zip in `/root/payloads/user/games/` on the Pager and put
`DUKE3D.GRP` in the `duke3d` folder it makes.

## What is where

    engine/         JFDuke3D and its libraries (UPSTREAM says which commits)
    engine/pager/   everything that is the Pager's
    payloads/       the payload
    tests/          the tests
    tools/          getting the data, packaging

## Licence

The game's code is under the GNU GPL, version 2 or later. The Build engine is
Ken Silverman's, under a licence of its own ([buildlic.txt](engine/jfbuild/buildlic.txt)):
it may only be passed on over the internet and free of charge. The game's data
belongs to its owners and is not here. See [NOTICE.txt](NOTICE.txt).
