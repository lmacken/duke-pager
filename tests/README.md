# The tests

`tests/run` answers one question without a Pager: does Duke still work? It
builds the game four ways, runs it in an emulator of the Pager's processor and
compares what comes out with what came out before. It takes about a minute and
a half on four cores.

    tools/get-shareware     # once: the shareware game, into data/
    tests/setup             # once: the SDK and a qemu with plugins, into build/
    tests/run               # everything
    tests/run -k perf       # some of it; -l lists the cases
    tests/run --bless       # what comes out now is right from now on

It ends with status 0 when every case passed, 1 when some did not, and 2 when
the tests could not run at all, for want of the game's data, the SDK or the
emulator. That is not a pass.

## How a run works

The game is built with a second backend, `engine/pager/pager_headless.c`, in
place of the Pager's hardware. It has no panel, buttons or buzzer, and a clock
of its own on which every frame takes 40 ms. So a run is the same run every
time and everywhere, however slow the emulator is. Buttons are pressed by frame
number, and go through the same code as the Pager's do. What the panel would
have been sent can be written out as a picture; what the buzzer would have been
sent, as a WAV.

The pictures and sounds of the last run are in `build/tests/run/CASE/`. The
golden files hold hashes only: of the state of the game (every sprite, sector,
wall and the player) and of the panel's image. No artwork of the game is in
this repository.

## What is tested

| Cases | |
|---|---|
| `boot-*` | it starts, shows the title, the menu and E1L1; two runs are the same; the Pager's processor draws and plays exactly what a PC does |
| `menu-*` | new game, back out, quit, with the Pager's buttons |
| `play-*` | walking, sidestepping, jumping, crouching, firing, changing weapons, all of that at once, items and the map, a door, saving and loading, getting hurt, recording a demo and playing it back |
| `level-1` to `6` | each shareware level on the hardest skill: a look into every sector, two ways |
| `draw-*` | a level is drawn straight into the panel's image: the same pictures as through the game's own screen, but for what is see-through and for fades; light in the panel's colours is as bright as in the game's, and near them |
| `aim` | looking up, a shot goes where the crosshair is |
| `monkey-1` to `6` | two minutes of random buttons in each level |
| `sound-shots` | shots are heard, in the band the buzzer can play, and do not clip |
| `perf-*` | what a frame costs over all sectors of four levels, and the frame rate that makes |
| `device` | the program that goes on the Pager, with a file for a panel and a pipe for buttons |
| `payload*` | the payload script, against stand-ins for the Pager's commands: what it stops it starts again, and nothing else; the screen is brighter for the game only |
| `asan-*` | everything above that is played, once more on this machine under the address and undefined behaviour sanitizers |

## The frame rate is an estimate

`perf` counts the instructions of every frame and models the processor's
caches (`emu/insncount.c`). Those counts are exact and repeat to the last digit,
and a change of 1% in them fails the case. The time made from them is not: it is
that model's, times 1.73, which is how much longer a frame of the Doom port took
on a real Pager than the same model said. It is about right for Duke: in E1L1
the version before `draw-*` took 15 to 20 ms a frame on a Pager, and the model
said 17. What the panel can take was measured there too: 25.4 pictures a second.

## What it does not test

The panel, the buttons, the buzzer and the motor themselves: `pager_device.c`
runs here, but against files. How it sounds. How long loading from the Pager's
flash takes. Multiplayer, which the build leaves out, and music, which the port
does not have.

## When the state changes and only a picture should have

The engine reads the clock and the buttons while it draws and while it loads
pictures (`faketimerhandler()` in `engine.c`). Drawing something else can so
move one reading by a part of a tic, and with random buttons that is another
game from there on. It happened to `monkey-1` when the hints on the screen were
given the Pager's button names. Before blessing such a change, take those calls
out of `engine.c` in both versions: they should then play the same game.
