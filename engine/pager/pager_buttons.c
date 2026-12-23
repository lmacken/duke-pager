// pager_buttons.c - six buttons for a game that wants a keyboard
//
//   D-pad               move and turn
//   Red                 fire
//   Green, tapped       open doors, press switches; start again when dead
//   Green + left/right  sidestep
//   Green + up          jump (and go on walking forward)
//   Green + down        crouch, and again to stand up
//   Power, tapped       next weapon
//   Power, held         use the chosen inventory item (medkit first)
//   Green + Power       quick save
//   Red + Power         quick load
//   Red + Green         menu
//
// In a menu: the D-pad chooses, Green takes, Red goes back.
//
// Takes the buttons as events with a time and gives the game key presses,
// by the names its default configuration has for them. No hardware in here:
// the tests press the same buttons.
//
// Copyright (C) 2026 Luke Macken
// GNU General Public License version 2 or later; see GPL.TXT.

#include "pager.h"
#include "compat.h"
#include "types.h"
#include "baselayer.h"
#include "keyboard.h"

#define TAP_MS   120    // how long a key made up here stays down: three tics
#define HOLD_MS  500    // Power held this long uses the inventory
#define OPEN_MS  400    // Green let go sooner than this was a tap

static int down[PB_COUNT];
static unsigned since[PB_COUNT];
static int green_used;          // Green went into a combination: no tap
static int power_used;
static int crouching;
static int held[256];           // game keys this file holds down
static unsigned char dir_key[4];    // the key each D-pad direction holds

static struct { int key; unsigned until; } taps[8];

static void key(int code, int on)
{
	if (held[code] == on)
		return;
	held[code] = on;
	pager_key(code, on);
}

static void tap(int code, unsigned now)
{
	int i;

	for (i = 0; i < 8; i++)
		if (!taps[i].key || taps[i].key == code)
			break;
	if (i == 8)
		return;
	taps[i].key = code;
	taps[i].until = now + TAP_MS;
	key(code, 1);
}

// what a direction means with the buttons held as they are
static int dir_meaning(int b)
{
	static const unsigned char plain[4] =
		{ sc_UpArrow, sc_DownArrow, sc_LeftArrow, sc_RightArrow };

	if (down[PB_GREEN] && !pager_in_menu()) {
		if (b == PB_LEFT) return sc_Comma;
		if (b == PB_RIGHT) return sc_Period;
	}
	return plain[b];
}

static void set_dir(int b)
{
	int want = down[b] ? dir_meaning(b) : 0;

	if (dir_key[b] == want)
		return;
	if (dir_key[b])
		key(dir_key[b], 0);
	dir_key[b] = want;
	if (want)
		key(want, 1);
}

static void set_crouch(int on)
{
	crouching = on;
	key(sc_Z, on);
}

void pager_button(int b, int on, unsigned now)
{
	int menu = pager_in_menu(), d;

	on = !!on;
	if (b < 0 || b >= PB_COUNT || down[b] == on)
		return;
	down[b] = on;
	if (on)
		since[b] = now;

	if (menu) {
		switch (b) {
		case PB_GREEN: if (on) { green_used = 1; tap(sc_Enter, now); } break;
		case PB_RED:   if (on) tap(sc_Escape, now); break;
		case PB_POWER: if (on) power_used = 1; break;
		default:       set_dir(b); break;
		}
		if (!on && b == PB_GREEN) key(sc_A, 0);
		return;
	}

	// the menu, and the two that keep a game
	if (on && (b == PB_RED || b == PB_GREEN) && down[PB_RED] && down[PB_GREEN]) {
		green_used = 1;
		key(sc_RightControl, 0);
		key(sc_A, 0);
		tap(sc_Escape, now);
		return;
	}
	if (on && b == PB_POWER && (down[PB_GREEN] || down[PB_RED])) {
		power_used = green_used = 1;
		tap(down[PB_GREEN] ? sc_F6 : sc_F9, now);
		return;
	}

	switch (b) {
	case PB_RED:
		key(sc_RightControl, on);
		break;

	case PB_GREEN:
		if (on) {
			green_used = 0;
			// already walking: Green is the jump
			if (down[PB_UP]) {
				green_used = 1;
				if (crouching) set_crouch(0);
				key(sc_A, 1);
			}
			if (down[PB_LEFT] || down[PB_RIGHT])
				green_used = 1;
		} else {
			key(sc_A, 0);
			if (!green_used && now - since[b] < OPEN_MS)
				tap(sc_Space, now);
		}
		for (d = PB_UP; d <= PB_RIGHT; d++)
			set_dir(d);
		break;

	case PB_POWER:
		if (on)
			power_used = 0;
		else if (!power_used)
			tap(sc_Quote, now);
		break;

	case PB_DOWN:
		if (on && down[PB_GREEN]) {
			green_used = 1;
			set_crouch(!crouching);
			return;
		}
		set_dir(b);
		break;

	default:
		if (on && down[PB_GREEN]) {
			green_used = 1;
			if (b == PB_UP) {
				if (crouching) set_crouch(0);
				key(sc_A, 1);
			}
		}
		if (!on && b == PB_UP)
			key(sc_A, 0);
		set_dir(b);
		break;
	}
}

void pager_buttons_tick(unsigned now)
{
	static int was_menu;
	int i, menu = pager_in_menu();

	for (i = 0; i < 8; i++)
		if (taps[i].key && (int)(now - taps[i].until) >= 0) {
			key(taps[i].key, 0);
			taps[i].key = 0;
		}
	if (down[PB_POWER] && !power_used && !menu && now - since[PB_POWER] >= HOLD_MS) {
		power_used = 1;
		tap(sc_Return, now);
	}
	// into a menu or out of it: nothing that was held means the same
	if (menu != was_menu) {
		was_menu = menu;
		green_used = power_used = 1;
		key(sc_RightControl, 0);
		key(sc_A, 0);
		set_crouch(0);
		for (i = PB_UP; i <= PB_RIGHT; i++)
			set_dir(i);
	}
}
