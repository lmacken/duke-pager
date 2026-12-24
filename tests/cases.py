"""cases.py - what is tested. See README.md."""
import math
import os
import re
import shutil
import signal
import struct
import subprocess
import time

from harness import DEVICE_PER_MODEL, ENGINE, PANEL_MS, WORK, model_ms

E1L1 = ["-v1", "-l1", "-s2"]
CASES = []


class Case:
    def __init__(self, name, func, cost, doc):
        self.name, self.func, self.cost, self.doc = name, func, cost, doc


def case(name, cost=1):
    def add(f):
        CASES.append(Case(name, f, cost, (f.__doc__ or "").strip().splitlines()[0]))
        return f
    return add


class Check(list):
    """Problems found; check(True) finds none."""

    def __call__(self, ok, problem):
        if not ok:
            self.append(problem)
        return ok

    def ran(self, r, code=0):
        if r.code == code:
            return True
        last = [x for x in r.out.splitlines() if x.strip()][-3:]
        self.append(f"exit {r.code}, not {code}; the last it said: " + " | ".join(last))
        return False


def clean(r):
    """What the sanitizers had to say."""
    found = re.findall(r"^(\S+:\d+:\d+: runtime error: .*|SUMMARY: .*Sanitizer.*)$", r.out, re.M)
    return sorted(set(found))


# Everything a case plays in the emulator is played once more on this machine,
# in a build that watches every memory access. PLAYS collects them.
PLAYS = []


def play(name, args, cost=1):
    PLAYS.append((name, args, cost))
    return args


# ---- it starts, and shows what it should ------------------------------------------------

TITLE = play("boot-title", ["--frames", "560", "--hash", "20", "--state", "20", "--dump", "340,540"])
LEVEL = play("boot-e1l1", E1L1 + ["--frames", "300", "--hash", "20", "--state", "20",
                                  "--dump", "60,280", "--sndout", "sound.wav"])


@case("boot-title")
def _(lab, golden, notes):
    """Starts without arguments: the logo, the title, and then the menu"""
    c = Check()
    r = lab.run("boot-title", TITLE)
    if c.ran(r):
        c(r.at(300)["gm"] == 0, f"no title: {r.at(300)}")
        c(r.end["menu"] == 0, f"no menu after it: {r.end}")
        c.extend(golden.text("boot-title", r.hashes))
    return c


@case("boot-e1l1")
def _(lab, golden, notes):
    """The first level comes up, with Duke in it, and looks as it did"""
    c = Check()
    r = lab.run("boot-e1l1", LEVEL)
    if c.ran(r):
        e = r.end
        c(e["gm"] == 4 and e["level"] == "E1L1", f"not in E1L1: {e}")
        c(e["health"] == 100 and e["ammo"] == 48, f"not Duke as he starts: {e}")
        c(e["tics"] > 300, f"only {e['tics']} tics in 12 seconds")
        c.extend(golden.text("boot-e1l1", r.hashes))
    return c


@case("boot-again")
def _(lab, golden, notes):
    """Two runs are the same run: what the other cases compare is worth comparing"""
    a = lab.run("boot-again-1", LEVEL)
    b = lab.run("boot-again-2", LEVEL)
    c = Check()
    c(a.hashes and a.hashes == b.hashes, "two runs of the same thing differ")
    c(a.wav() == b.wav(), "two runs sound different")
    return c


@case("boot-host")
def _(lab, golden, notes):
    """The Pager's processor draws and plays the same as this machine's"""
    c = Check()
    a, b = lab.run("boot-host", LEVEL), lab.run("boot-host", LEVEL, "host")
    pix = lambda r: [h.split()[4] for h in r.hashes]
    c(pix(a) and pix(a) == pix(b), "the pictures differ")
    c(a.wav() == b.wav(), "the sound differs")
    return c


# ---- the menus -----------------------------------------------------------------------------

MENU = play("menu-new-game", ["--frames", "1000", "--state", "5", "--hash", "50",
    "--buttons", "500:green,560:green,620:green,680:up,720:green"])
QUIT = play("menu-quit", E1L1 + ["--frames", "1500", "--state", "5", "--buttons",
    "120:red:6,122:green:4,150:up,180:green,220:green,300:green,370:green,440:green,500:green"])
BACK = play("menu-back", E1L1 + ["--frames", "330", "--state", "5", "--buttons",
    "120:red:6,122:green:4,160:down,170:down,180:down,200:green,240:red,280:red"])


@case("menu-new-game")
def _(lab, golden, notes):
    """From the title to a level with the Pager's buttons, on the skill that was chosen"""
    c = Check()
    r = lab.run("menu-new-game", MENU)
    if c.ran(r):
        seen = [s["menu"] for s in r.states.values()]
        for m in (0, 100, 110):
            c(m in seen, f"menu {m} never came up")
        c(r.end["gm"] == 4 and r.end["level"] == "E1L1", f"no game started: {r.end}")
        c.extend(golden.text("menu-new-game", r.hashes))
    return c


@case("menu-back")
def _(lab, golden, notes):
    """Red goes back out of the menus, and the game goes on where it stopped"""
    c = Check()
    r = lab.run("menu-back", BACK)
    if c.ran(r):
        c(r.at(150)["menu"] == 50, f"Red with Green is not the menu: {r.at(150)}")
        c(r.at(230)["menu"] == 200, f"Green did not open the options: {r.at(230)}")
        c(r.at(270)["menu"] == 50, f"Red did not go back: {r.at(270)}")
        c(r.end["gm"] == 4, f"still not back in the game: {r.end}")
        c(r.at(150)["tics"] == r.at(270)["tics"], "the game went on behind the menu")
    return c


@case("menu-quit")
def _(lab, golden, notes):
    """The menu's way out ends the program, which is how the payload gets the Pager back"""
    c = Check()
    r = lab.run("menu-quit", QUIT)
    if c.ran(r):
        c(r.end is None, "it was still running at the last frame")
        c((r.dir / "duke3d.cfg").exists(), "the settings were not written")
    return c


# ---- the buttons ------------------------------------------------------------------------------

MOVE = play("play-move", E1L1 + ["--frames", "330", "--state", "1", "--hash", "30", "--buttons",
    "100:up:30,140:down:20,170:left:15,200:right:15,240:green:30,243:left:20,290:green:30,293:right:20"])
JUMP = play("play-jump-crouch", E1L1 + ["--frames", "300", "--state", "1", "--hash", "30",
    "--buttons", "100:green:20,103:up:15,150:green:10,153:down:3,220:green:10,223:down:3"])
FIRE = play("play-weapons", E1L1 + ["--frames", "420", "--state", "1", "--hash", "30",
    "--keys", "100:d:2,103:n:2,106:s:2,109:t:2,112:u:2,115:f:2,118:f:2",
    "--buttons", "80:red:3,150:power,200:power,250:red:12,300:power,340:red,380:power:20"])
DOOR = play("play-door", E1L1 + ["--frames", "240", "--state", "1", "--hash", "30",
    "--place", "213,0", "--buttons", "90:up:60,160:green"])
SAVE = play("play-save-load", E1L1 + ["--frames", "480", "--state", "1", "--hash", "30",
    "--buttons", "80:up:30,120:green:20,125:power,180:green,250:up:60,"
    "330:red:3,331:green:3,345:down,355:down,365:green,380:green,395:green"])
ARMED = "40:d:2,43:n:2,46:s:2,49:t:2,52:u:2,55:f:2,58:f:2"      # every weapon, every item
FIGHT = play("play-fight", E1L1 + ["--frames", "600", "--state", "1", "--hash", "30",
    "--keys", ARMED, "--buttons",
    # sidestepping, then fire; firing, then sidestep; both at once and a direction at once after
    "64:green:36,66:left:26,74:red:15,110:red:40,120:green:25,122:right:20,"
    "170:red:20,171:green:20,172:left:15,"
    # another weapon while firing, while sidestepping, and right after it
    "210:red:55,213:power,270:green:40,272:right:15,280:power,284:power,288:power,"
    "420:power,424:power,428:power,432:power,436:power,"
    # Red and Green, but not at once; then at once
    "340:red:12,350:green:4,560:green:4,562:red:4"])
ITEMS = play("play-items", E1L1 + ["--frames", "560", "--state", "1", "--hash", "30",
    "--keys", ARMED,
    "--buttons", "100:power:30,105:right,115:right,150:power:10,154:left,180:power:20,"
    # the map, twice more to put it away; the weapon before; walking on with Power
    "230:power:6,232:up,250:power:6,252:up,270:power:6,272:up,300:power:6,302:down,"
    "340:up:60,350:power:3,380:power:12,383:left:20,430:power:20"])
HURT = play("play-hurt", ["-v1", "-l2", "-s4", "--frames", "900", "--state", "5", "--hash", "50",
    "--vibrate", "--monkey", "9"])
DIE = play("play-die", ["-v1", "-l6", "-s4", "--frames", "1160", "--state", "10", "--hash", "50",
    "--buttons", "60:up:30,150:red:40,300:up:50,1050:green"])


def turned(a, b):
    return (b - a + 1024) % 2048 - 1024


@case("play-move")
def _(lab, golden, notes):
    """D-pad: walk and turn; with Green held, sidestep"""
    c = Check()
    r = lab.run("play-move", MOVE)
    if not c.ran(r):
        return c

    def step(a, b):
        """how far it went between two frames: ahead, and to the right"""
        s, e = r.at(a), r.at(b)
        dx, dy, t = e["x"] - s["x"], e["y"] - s["y"], s["ang"] * math.pi / 1024
        return dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)

    c(step(99, 130)[0] > 1000, f"up did not walk: {step(99, 130)}")
    c(step(141, 160)[0] < -300, f"down did not back up: {step(141, 160)}")
    c(turned(r.at(169)["ang"], r.at(190)["ang"]) < -100, "left did not turn left")
    c(turned(r.at(199)["ang"], r.at(220)["ang"]) > 100, "right did not turn right")
    c(step(242, 268)[1] < -300, f"Green and left did not step left: {step(242, 268)}")
    c(step(292, 318)[1] > 300, f"Green and right did not step right: {step(292, 318)}")
    c(r.at(242)["ang"] == r.at(318)["ang"], "it turned while stepping aside")
    c.extend(golden.text("play-move", r.hashes))
    return c


@case("play-jump-crouch")
def _(lab, golden, notes):
    """Green with up jumps, Green with down crouches until pressed again"""
    c = Check()
    r = lab.run("play-jump-crouch", JUMP)
    if c.ran(r):
        eye = lambda f: r.at(f)["eye"]
        c(max(eye(f) for f in range(103, 125)) > eye(99) + 4000, "it did not jump")
        c(r.at(118)["y"] != r.at(100)["y"], "it did not go forward while jumping")
        c(eye(200) < eye(99) * 0.6, f"it did not crouch: eye {eye(200)}, standing {eye(99)}")
        c(eye(290) > eye(99) * 0.9, f"it did not stand up again: eye {eye(290)}")
        c.extend(golden.text("play-jump-crouch", r.hashes))
    return c


@case("play-weapons")
def _(lab, golden, notes):
    """Red fires, Power takes the next weapon; cheats work from a keyboard"""
    c = Check()
    r = lab.run("play-weapons", FIRE)
    if c.ran(r):
        c(r.at(99)["ammo"] < 48, "Red did not fire the pistol")
        c(r.at(148)["ammo"] == 200, "DNSTUFF gave no ammunition")
        c(r.at(190)["weapon"] == 2, f"Power did not change the weapon: {r.at(190)['weapon']}")
        c(r.at(240)["weapon"] == 3, f"nor a second time: {r.at(240)['weapon']}")
        c(r.at(290)["ammo"] < 200, "the chaingun did not fire")
        c.extend(golden.text("play-weapons", r.hashes))
    return c


@case("play-fight")
def _(lab, golden, notes):
    """Firing, sidestepping and changing weapons at the same time is no menu; Red and Green at once is"""
    c = Check()
    r = lab.run("play-fight", FIGHT)
    if c.ran(r):
        opened = [f for f, s in r.states.items() if s["menu"] != -1]
        c(opened and min(opened) >= 562, f"a menu in the middle of a fight, at frame {min(opened or [0])}")
        c(r.end["menu"] == 50, f"Red and Green at once is not the menu: {r.end}")
        for a, b, what in ((73, 90, "sidestepping"), (109, 150, "standing"), (169, 192, "both at once")):
            c(r.at(b)["ammo"] < r.at(a)["ammo"], f"no shot fired, {what}")
        for a, b, what in ((73, 90, "with a shot"), (121, 143, "after the first shot"), (171, 188, "both at once")):
            s, e = r.at(a), r.at(b)
            c(s["ang"] == e["ang"] and math.hypot(e["x"] - s["x"], e["y"] - s["y"]) > 300,
              f"no sidestep, {what}: {s} {e}")
        c([r.at(f)["weapon"] for f in (212, 235, 338)] == [1, 2, 5],
          f"Power four times: {[r.at(f)['weapon'] for f in (212, 235, 338)]}, not 1, 2, 5")
        went = [s["weapon"] for f, s in sorted(r.states.items()) if 419 <= f < 555]
        went = [w for i, w in enumerate(went) if not i or w != went[i - 1]]
        c(len(went) == 6, f"Power five times, quickly, gave {len(went) - 1} changes: {went}")
        c(r.at(262)["ammo"] < r.at(235)["ammo"], "Red did not go on firing with the new weapon")
        c.extend(golden.text("play-fight", r.hashes))
    return c


@case("play-items")
def _(lab, golden, notes):
    """Power with the D-pad: choose an item, the map, the weapon before; held, it uses the item"""
    c = Check()
    r = lab.run("play-items", ITEMS)
    if c.ran(r):
        items = [r.at(f)["item"] for f in (99, 112, 125, 165)]
        c(items[1] != items[0] and items[2] != items[1], f"right does not choose: {items}")
        c(items[3] == items[1], f"left does not go back: {items}")
        c(r.at(99)["ang"] == r.at(170)["ang"], "it turned while choosing")
        c([r.at(f)["map"] for f in (229, 245, 265, 285)] == [0, 1, 2, 0], "the map did not come and go")
        c(r.at(299)["weapon"] != r.at(330)["weapon"], "down did not change the weapon")
        c(r.at(349)["weapon"] != r.at(375)["weapon"], "Power did not, walking")
        c(r.at(349)["y"] != r.at(395)["y"] or r.at(349)["x"] != r.at(395)["x"], "it stopped walking")
        c(r.at(379)["ang"] == r.at(391)["ang"], "it turned with Power held")
        c(r.at(393)["ang"] != r.at(402)["ang"], "it did not turn with Power let go")
        c.extend(golden.text("play-items", r.hashes))
    return c


@case("play-door")
def _(lab, golden, notes):
    """Green opens a door"""
    c = Check()
    r = lab.run("play-door", DOOR)
    if c.ran(r):
        c(r.at(158)["doors"] == 0, "a door was open to begin with")
        c(r.at(200)["doors"] > 0, "the door did not open")
        c.extend(golden.text("play-door", r.hashes))
    return c


@case("play-save-load")
def _(lab, golden, notes):
    """Green with Power saves, without a name having to be typed; the menu loads"""
    c = Check()
    r = lab.run("play-save-load", SAVE)
    if c.ran(r):
        saved, away, back = r.at(240), r.at(325), r.at(425)
        place = lambda s: (s["x"], s["y"], s["ang"])
        f = r.dir / "game0.sav"
        if c(f.exists(), "no game0.sav"):
            c(b"E1L1 0" in f.read_bytes()[:64], "the game was saved without a name")
        c(place(away) != place(saved), "it never went away from where it saved")
        c(place(back) == place(saved), f"not back where it saved: {place(saved)}, {place(back)}")
        c.extend(golden.text("play-save-load", r.hashes))
    return c


@case("play-hurt", 2)
def _(lab, golden, notes):
    """Being shot at costs health, and the motor runs for it"""
    c = Check()
    r = lab.run("play-hurt", HURT)
    if c.ran(r):
        c(min(s["health"] for s in r.states.values() if s["gm"] == 4) < 100, "nothing hurt Duke")
        c(re.search(r"^vibrate \d+ \d+$", r.out, re.M), "the motor never ran")
        c.extend(golden.text("play-hurt", r.hashes))
    return c


@case("play-die", 2)
def _(lab, golden, notes):
    """Shot dead, Duke stays dead until Green starts the level again"""
    c = Check()
    r = lab.run("play-die", DIE)
    if c.ran(r):
        c(r.states[850]["health"] <= 0 and r.states[1040]["health"] <= 0, "Duke did not die")
        c(r.end["gm"] == 4 and r.end["health"] == 100 and r.end["ammo"] == 48,
          f"Green did not start the level again: {r.end}")
        c.extend(golden.text("play-die", r.hashes))
    return c


@case("play-demo", 2)
def _(lab, golden, notes):
    """A demo recorded in the emulator plays back the same game"""
    c = Check()
    r = lab.run("play-demo", E1L1 + ["-r", "--frames", "620", "--state", "1", "--buttons",
        "100:up:60,150:red:20,200:left:20,240:up:100,300:green:30,"
        "420:red:3,421:green:3,450:up,480:up,510:green,550:green"])
    if not c.ran(r) or not c((r.dir / "demo1.dmo").exists(), "no demo1.dmo"):
        return c
    made = {s["tics"]: s for s in r.states.values() if s["gm"] == 4}
    p = lab.run("play-demo", ["-ddemo1", "--frames", "760", "--state", "1"], keep=True)
    if c.ran(p):
        seen = {s["tics"]: s for s in p.states.values() if s["gm"] & 2}
        # Not the first tic: what is shown then is still the game before.
        both = [t for t in sorted(set(made) & set(seen)) if t > 5]
        c(len(both) > 200, f"only {len(both)} tics to compare")
        for t in both:
            if any(made[t][k] != seen[t][k] for k in ("x", "y", "z", "ang", "health", "ammo")):
                c(False, f"it goes its own way at tic {t}: {made[t]} was played, {seen[t]} is shown")
                break
        notes.append(f"{len(both)} tics the same")
    return c


# ---- all six levels ------------------------------------------------------------------------

for n in range(1, 7):
    sweep = play(f"level-{n}", ["-v1", f"-l{n}", "-s4", "--sweep", "2", "--frames", "4000",
                                "--hash", "100"], 3)

    def level(lab, golden, notes, n=n, sweep=sweep):
        c = Check()
        r = lab.run(f"level-{n}", sweep)
        if c.ran(r):
            m = re.search(r"^sweep: (\d+) views$", r.out, re.M)
            if c(m, "it did not get to the end of the level"):
                notes.append(f"{m[1]} views")
            c(r.end["level"] == f"E1L{n}", f"not in E1L{n}: {r.end}")
            c.extend(golden.text(f"level-{n}", r.hashes))
        return c
    level.__doc__ = f"E1L{n} on the hardest skill: a look into every one of its sectors, two ways"
    case(f"level-{n}", 5)(level)

    monkey = play(f"monkey-{n}", ["-v1", f"-l{n}", "-s3", "--monkey", str(n * 11),
                                  "--frames", "3000", "--hash", "200", "--state", "200"], 3)

    def bash(lab, golden, notes, n=n, monkey=monkey):
        c = Check()
        r = lab.run(f"monkey-{n}", monkey)
        if c.ran(r):
            c.extend(golden.text(f"monkey-{n}", r.hashes))
        return c
    bash.__doc__ = f"Two minutes of random buttons in E1L{n}, menus and saved games included"
    case(f"monkey-{n}", 4)(bash)


# ---- sound ------------------------------------------------------------------------------------

SHOTS = play("sound-shots", E1L1 + ["--frames", "400", "--state", "20", "--sndout", "sound.wav",
    "--buttons", "150:red:3,200:red:3,250:red:3,300:red:3"])


def loudness(w, a, b):
    part = w[int(a * 16000):int(b * 16000)]
    return math.sqrt(sum(x * x for x in part) / max(1, len(part)))


def tone(w, hz):
    """how much of one frequency there is"""
    t = 2 * math.pi * hz / 16000
    k, a, b = 2 * math.cos(t), 0.0, 0.0
    for x in w:
        a, b = x + k * a - b, a
    return math.sqrt(max(0, a * a + b * b - k * a * b)) / len(w)


@case("sound-shots", 2)
def _(lab, golden, notes):
    """A shot is heard, in the band that the buzzer can play, without a click at full scale"""
    c = Check()
    r = lab.run("sound-shots", SHOTS)
    if not c.ran(r):
        return c
    w = r.wav()
    c(abs(len(w) / 16000 - 16) < 0.3, f"{len(w) / 16000:.2f} s of sound for 16 s of game")
    for f in (150, 200, 250, 300):
        c(loudness(w, f * .04, f * .04 + .4) > 2000, f"the shot at frame {f} is not heard")
    part = w[6 * 16000:6 * 16000 + 8000]
    low = sum(tone(part, f) for f in range(100, 500, 40)) / 10
    band = sum(tone(part, f) for f in range(1500, 4000, 250)) / 10
    c(band > 3 * low, f"most of it is too low for the buzzer: {low:.0f} below 500 Hz, {band:.0f} above 1500")
    top = sum(abs(x) >= 32767 for x in w) / len(w)
    c(top < .02, f"{top * 100:.1f}% of it is flat at full scale")
    c.extend(golden.metric("sound-shots.rms", round(loudness(w, 0, 16)), .02))
    notes.append(f"shot {loudness(w, 6, 6.4):.0f}, whole {loudness(w, 0, 16):.0f}, flat {top * 100:.2f}%")
    return c


# ---- a level drawn straight into the panel's image ------------------------------------------

# A place with a wall in front, looked up at and shot at.
LOOKUP = "[KeyDefinitions]\nAim_Up = \"R\", \"\"\nFire = \"LCtrl\", \"\"\n[Misc]\nCrosshairs = 1\n"
DRAWN = {
    # menus, the help pages, the full map and the lines over the view, there and back
    "screens": E1L1 + ["--frames", "420", "--hash", "1", "--keys",
        "50:f1,65:f1,80:f1,100:tab,130:tab,160:tab,190:esc,215:down,240:esc,280:f11,300:f11,340:f1"],
    # a mirror, cameras' pictures, see-through things, water
    "level-2": ["-v1", "-l2", "-s4", "--sweep", "2", "--frames", "4000", "--hash", "1"],
    # to death, with the view on its side, and into the level again
    "death": ["-v1", "-l5", "-s3", "--monkey", "5", "--frames", "1000", "--hash", "1"],
    # a smaller view with the status bar takes the old way
    "small": ["-v1", "-l3", "-s3", "--monkey", "2", "--frames", "300", "--hash", "1",
        "--keys", "100:-,120:-,200:=,220:="],
}
for name, args in DRAWN.items():
    play(f"draw-{name}", args)

    def drawn(lab, golden, notes, name=name, args=args):
        c = Check()
        a, b = (lab.run(f"draw-{name}-{how}", ["--draw", how] + args, "host")
                for how in ("screen", "direct"))
        if not (c.ran(a) and c.ran(b) and c(len(a.hashes) == len(b.hashes), "not as many frames")):
            return c
        a, b = ([h.split() for h in r.hashes] for r in (a, b))
        c(all(x[:4] == y[:4] for x, y in zip(a, b)), "the game went differently")
        # Not the same: what is seen through (mixed from real colours, not from
        # a table of the palette's), a fade (of the picture, not of its palette),
        # and the tint of what stays while the player is outside the map.
        n = sum(x[4] != y[4] for x, y in zip(a, b))
        c.extend(golden.metric(f"draw-{name}.other", n, 0))
        notes.append(f"{len(a) - n} of {len(a)} pictures the same")
        return c
    drawn.__doc__ = f"The old way and the direct one draw the same pictures: {name}"
    case(f"draw-{name}")(drawn)


@case("draw-light")
def _(lab, golden, notes):
    """Smoothed light is as bright as the game's, and near its colours"""
    c = Check()
    for level, place in ((1, "12,1"), (2, "60,2"), (4, "30,1"), (5, "25,0"), (6, "33,2")):
        p = []
        for how in ("direct", "light"):
            r = lab.run(f"draw-light-{level}-{how}", ["--draw", how, "-v1", f"-l{level}", "-s2",
                "--place", place, "--dump", "70", "--frames", "72"], "host")
            if not c.ran(r):
                return c
            p.append((r.dir / "frame-70.ppm").read_bytes()[-480 * 222 * 3:])
        a, b = (sum(x) / len(x) for x in p)
        far = sum(abs(x - y) for x, y in zip(*p)) / len(p[0])
        c(abs(a - b) < 2.5, f"E1L{level} at {place}: brightness {a:.1f} became {b:.1f}")
        c(far < 6, f"E1L{level} at {place}: a colour is {far:.1f} off on average")
        notes.append(f"{a:.0f}/{b:.0f}")
    return c


@case("aim")
def _(lab, golden, notes):
    """Looking up, a shot goes where the crosshair is"""
    c = Check()

    def setup(d):
        (d / "duke3d.cfg").write_text(LOOKUP)
    r = lab.run("aim", ["-v1", "-l1", "-s0", "--place", "12,1", "--keys", "60:r:12,100:ctrl:8",
        "--dump", "98,125", "--frames", "128"], "host", setup=setup)
    if not c.ran(r):
        return c
    a, b = ((r.dir / f"frame-{f}.ppm").read_bytes()[-480 * 222 * 3:] for f in (98, 125))
    # what is new on the wall around the middle of the screen, where it is dark
    hole = [(i // 3 % 480, i // 3 // 480) for i in range(0, len(a), 3)
            if sum(a[i:i + 3]) - sum(b[i:i + 3]) > 60 and 180 < i // 3 % 480 < 245
            and 40 < i // 3 // 480 < 200]
    if c(hole, "no hole in the wall"):
        x, y = (sum(p[i] for p in hole) / len(hole) for i in (0, 1))
        c(abs(x - 240) < 20 and abs(y - 111) < 20, f"the hole is at {x:.0f},{y:.0f}, not near 240,111")
        notes.append(f"hole at {x:.0f},{y:.0f}, crosshair at 240,111")
    return c


# ---- how fast -----------------------------------------------------------------------------------

for n in (1, 3, 4, 5):
    def perf(lab, golden, notes, n=n):
        c = Check()
        r = lab.run(f"perf-{n}", ["-v1", f"-l{n}", "-s4", "--sweep", "1", "--frames", "4000"],
                    count="cache")
        if not c.ran(r):
            return c
        rows = [v for f, v in r.frames() if f >= 40]    # after the level is loaded
        ms = sorted(model_ms(*v) for v in rows)
        mean, p95 = sum(ms) / len(ms), ms[int(len(ms) * .95)]
        insns = sum(v[0] for v in rows) / len(rows)
        c.extend(golden.metric(f"perf-{n}.insns", round(insns), .01))
        c.extend(golden.metric(f"perf-{n}.model_ms", round(mean, 3), .02))
        dev, dev95 = mean * DEVICE_PER_MODEL, p95 * DEVICE_PER_MODEL
        fps = 1000 / max(dev, PANEL_MS)
        c(dev < PANEL_MS, f"an average frame would take {dev:.0f} ms, more than the panel does")
        c(dev95 < PANEL_MS * 1.1, f"one frame in twenty would take {dev95:.0f} ms or more")
        notes.append(f"{insns / 1e6:.2f}M instructions a frame; estimate for a Pager: {dev:.0f} ms, "
                     f"one in twenty over {dev95:.0f} ms; shown at {fps:.0f} fps (the panel's "
                     f"limit is {1000 / PANEL_MS:.0f})")
        return c
    perf.__doc__ = f"What a frame of E1L{n} costs, over all its sectors, and the frame rate that makes"
    case(f"perf-{n}", 9)(perf)


# ---- the program that goes on the Pager -----------------------------------------------------------

@case("device", 6)
def _(lab, golden, notes):
    """The Pager's own build, with a file for its panel and a pipe for its buttons"""
    c = Check()
    d = WORK / "run/device/pager"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("panel", "vib", "fps", "buttons"):
        (d / f).unlink(missing_ok=True)
    (d / "panel").touch()
    (d / "vib").touch()
    os.mkfifo(d / "buttons")
    if not (d / "DUKE3D.GRP").exists():
        (d / "DUKE3D.GRP").symlink_to(lab.grp)
    args = E1L1 + ["--fb", "panel", "--input", "buttons", "--vibrator", "vib",
                   "--pcm", "/nonexistent", "--fpslog", "fps"]
    with open(d / "log", "w") as log:
        p = subprocess.Popen([lab.qemu, "-cpu", "24KEc", str(ENGINE / "build/pager/duke3d")] + args,
                             cwd=d, stdout=log, stderr=subprocess.STDOUT)
    try:
        # (opened for both, so that this does not wait for the game to open it)
        with open(d / "buttons", "r+b", buffering=0) as pipe:
            press = lambda code, v: pipe.write(struct.pack("<iiHHi", 0, 0, 1, code, v))
            time.sleep(5)
            before = (d / "panel").read_bytes()
            press(105, 1)               # left
            time.sleep(.5)
            press(105, 0)
            time.sleep(1)
            after = (d / "panel").read_bytes()
        c(p.poll() is None, f"it stopped by itself: exit {p.poll()}")
        p.send_signal(signal.SIGTERM)
        code = p.wait(10)
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
    c(len(after) == 222 * 480 * 2, f"{len(after)} bytes on the panel")
    c(len(set(struct.unpack(f"<{len(after) // 2}H", after))) > 40, "next to nothing on the panel")
    changed = sum(before[i] != after[i] for i in range(0, min(len(before), len(after)), 2))
    c(changed > 20000, f"turning changed {changed} pixels: do the buttons get through?")
    c(code == 128 + signal.SIGTERM, f"exit {code} when told to stop")
    c((d / "vib").read_bytes()[:1] == b"0", "the motor is not switched off at the end")
    tics = [float(x) for x in re.findall(r"tics ([\d.]+)/s", (d / "fps").read_text())][1:]
    c(tics and all(28 < t < 32 for t in tics), f"not 30 tics a second: {tics}")
    return c


# ---- the payload script ----------------------------------------------------------------------------------

def pager_stage(d, game="exit 0", grp="DUKE3D.GRP", idle=(), light=6, also=()):
    """A folder that is the Pager as the payload sees it: every command and
    service only adds a line to calls.txt. The services in idle do not run.
    The screen's light is a file, and the game notes what it says."""
    def tool(path, body=""):
        path.write_text(f'#!/bin/bash\necho "$(basename "$0")${{*:+ $*}}" >> "{d}/calls.txt"\n{body}\n')
        path.chmod(0o755)
    for sub in ("bin", "initd", "home"):
        (d / sub).mkdir(parents=True)
    for t in ("LOG", "WAIT_FOR_INPUT", "ERROR_DIALOG", "PINEAPPLE_PINEAPD_STOP",
              "PINEAPPLE_PINEAPD_RESPAWN", "UI_TAKEOVER", "UI_RELEASE"):
        tool(d / "bin" / t)
    for s in ("php8-fpm", "nginx", "bluetoothd", "pineapplepager", "pineapd"):
        tool(d / "initd" / s, '[ "$1" != running ]' if s in idle else "")
    tool(d / "home/duke3d", f'[ -f DUKE3D.GRP ] || exit 9\necho "the last line"\n'
         f'echo "light $(cat "{d}/light")" >> "{d}/calls.txt"\n{game}')
    (d / "light").write_text(f"{light}\n")
    for f in also:
        (d / "home" / f).touch()
    if grp:
        (d / "home" / grp).write_bytes(b"KenSilverman")


def payload(name, **stage):
    d = WORK / "run" / name
    if d.exists():
        shutil.rmtree(d)
    pager_stage(d, **stage)
    env = dict(os.environ, _PAYLOAD_HOME=str(d / "home"), INITD=str(d / "initd"),
               BACKLIGHT=str(d / "light"), TMPDIR=str(d), PATH=f"{d}/bin:{os.environ['PATH']}")
    env.pop("TAKEOVER", None)
    env.pop("BRIGHT", None)
    script = ENGINE.parent / "payloads/user/games/duke3d/payload.sh"
    p = subprocess.run(["bash", str(script)], env=env, timeout=30, capture_output=True, text=True)
    time.sleep(.3)                      # what it starts in the background
    f = d / "calls.txt"
    return p, f.read_text().splitlines() if f.exists() else []


def gave_back(c, calls):
    game = calls.index("duke3d")
    for s in ("bluetoothd", "pineapplepager", "pineapd"):
        c(f"{s} stop" in calls[:game], f"{s} was not stopped for the game")
        c(f"{s} start" in calls[game:], f"{s} was not started again after it")


@case("payload")
def _(lab, golden, notes):
    """The payload stops the Pager's program for the game and starts it again"""
    c = Check()
    p, calls = payload("payload", grp="duke3d.grp")
    if c("duke3d" in calls, f"the game was not started: {calls}"):
        gave_back(c, calls)
    c(p.returncode == 0, f"exit {p.returncode}")
    return c


@case("payload-services")
def _(lab, golden, notes):
    """A service that did not run before the game does not run after it"""
    c = Check()
    p, calls = payload("payload-services", idle=("bluetoothd", "nginx"))
    if c("duke3d" in calls, f"the game was not started: {calls}"):
        after = calls[calls.index("duke3d"):]
        for s, was in (("bluetoothd", 0), ("nginx", 0), ("php8-fpm", 1), ("pineapd", 1), ("pineapplepager", 1)):
            c((f"{s} start" in after) == bool(was), f"{s} {'ran' if was else 'did not run'} before: {after}")
    return c


@case("payload-light")
def _(lab, golden, notes):
    """The screen is brighter for the game, never darker, and afterwards as it was, also after a crash"""
    c = Check()
    for light, want, game in ((6, 12, "exit 0"), (6, 12, "kill -SEGV $$"), (14, 14, "exit 0")):
        p, calls = payload("payload-light", light=light, game=game)
        c(f"light {want}" in calls, f"set to {light}, in the game it is not {want}: {calls}")
        now = (WORK / "run/payload-light/light").read_text().strip()
        c(now == str(light), f"set to {light}, afterwards it is {now} ({game})")
    return c


@case("payload-fpslog")
def _(lab, golden, notes):
    """With a file called fpslog the game is told to log its speed, and the log is kept beside it"""
    c = Check()
    p, calls = payload("payload-fpslog", also=("fpslog",), game='[ "$1" = --fpslog ] && echo fast > "$2"')
    log = WORK / "run/payload-fpslog/home/fps.log"
    c(log.exists() and log.read_text() == "fast\n", f"no log: {calls}")
    c(p.returncode == 0 and not any("red" in x.split() for x in calls), f"exit {p.returncode}: {calls}")
    return c


@case("payload-classic")
def _(lab, golden, notes):
    """With a file called classic the game is told to keep to its 256 colours"""
    c = Check()
    for also, want in ((("classic",), "--draw direct"), ((), "")):
        p, calls = payload("payload-classic", also=also, game='echo "$*" > told')
        told = (WORK / "run/payload-classic/home/told").read_text().strip()
        c(told == want, f"with {also}: told {told!r}")
    return c


@case("payload-crash")
def _(lab, golden, notes):
    """... also when the game crashes, and says how it ended"""
    c = Check()
    p, calls = payload("payload-crash", game="kill -SEGV $$")
    if c("duke3d" in calls, f"the game was not started: {calls}"):
        gave_back(c, calls)
    c(any(x.startswith("LOG red Duke stopped (exit 139): the last line") for x in calls), f"it says nothing: {calls}")
    return c


@case("payload-no-data")
def _(lab, golden, notes):
    """Without DUKE3D.GRP: an error that says what to copy where, and nothing is stopped"""
    c = Check()
    p, calls = payload("payload-no-data", grp=None)
    c(p.returncode == 1, f"exit {p.returncode}")
    c(any("copy DUKE3D.GRP to" in x for x in calls), f"no error: {calls}")
    c(not any("stop" in x.split() for x in calls), f"it stopped something: {calls}")
    return c


# ---- and all of it under the sanitizers --------------------------------------------------------------

for name, args, cost in PLAYS:
    def asan(lab, golden, notes, name=name, args=args):
        c = Check()
        r = lab.run(name, args, "asan")
        c.ran(r)
        c.extend(clean(r)[:5])
        return c
    asan.__doc__ = f"{name}, watched by the address and undefined behaviour sanitizers"
    case(f"asan-{name}", cost)(asan)
