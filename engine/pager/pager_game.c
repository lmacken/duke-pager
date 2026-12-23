// pager_game.c - the part of the Pager port that looks into the game
//
// Copyright (C) 2026 Luke Macken
// GNU General Public License version 2 or later; see GPL.TXT.

#include "duke3d.h"
#include "pager.h"
#include "pager_game.h"

int pager_tics;

// The C library's rand() is different on the Pager and on the machine the
// tests' other builds run on, and the game uses it for a few things. This
// one is the same everywhere (-Drand=pager_rand, Makefile.pager).
int pager_rand(void)
{
	static uint32_t seed = 1;

	seed = seed * 1103515245u + 12345u;
	return (seed >> 16) & 0x7fff;
}

int pager_in_menu(void)
{
	int gm = ps[myconnectindex].gm;

	// a title, a menu, the end of a level or a question over the game
	return (gm & (MODE_MENU | MODE_DEMO)) || !(gm & MODE_GAME);
}

void pager_game_tic(void)
{
	static int health = -1;
	struct player_struct *p = &ps[myconnectindex];
	int now = p->i >= 0 && p->i < MAXSPRITES ? sprite[p->i].extra : 0;

	pager_tics++;
	// a hit is felt, and a bad one for longer
	if (!(p->gm & MODE_DEMO) && now < health && health - now < 1000)
		backend_vibrate(now <= 0 ? 400 : 40 + 6 * min(health - now, 30));
	health = now;
	backend_tic();
}

void pager_game_frame(void)
{
}

// ---- for the tests -----------------------------------------------------------------

static uint32_t hash;

static void mix(int v)
{
	hash = (hash ^ (uint32_t)v) * 16777619u;
	hash ^= hash >> 15;
}

uint32_t pager_state_hash(void)
{
	struct player_struct *p = &ps[myconnectindex];
	int i;

	hash = 2166136261u;
	mix(randomseed);
	for (i = 0; i < MAXSPRITES; i++) {
		spritetype *s = &sprite[i];
		if (s->statnum == MAXSTATUS) continue;
		mix(i); mix(s->x); mix(s->y); mix(s->z);
		mix(s->picnum); mix(s->cstat); mix(s->sectnum); mix(s->statnum);
		mix(s->ang); mix(s->xvel); mix(s->zvel); mix(s->extra); mix(s->owner);
	}
	for (i = 0; i < numsectors; i++) {
		mix(sector[i].floorz); mix(sector[i].ceilingz);
		mix(sector[i].lotag); mix(sector[i].floorshade);
	}
	for (i = 0; i < numwalls; i++) {
		mix(wall[i].x); mix(wall[i].y); mix(wall[i].picnum); mix(wall[i].cstat);
	}
	mix(p->posx); mix(p->posy); mix(p->posz); mix(p->ang); mix(p->horiz);
	mix(p->curr_weapon); mix(p->cursectnum);
	for (i = 0; i < MAX_WEAPONS; i++) mix(p->ammo_amount[i]);
	return hash;
}

void pager_state_line(char *buf, int size)
{
	struct player_struct *p = &ps[myconnectindex];
	int health = p->i >= 0 && p->i < MAXSPRITES ? sprite[p->i].extra : 0;

	snprintf(buf, size, "tics=%d gm=%d menu=%d level=E%dL%d x=%d y=%d z=%d ang=%d sect=%d "
		"health=%d weapon=%d ammo=%d kills=%d jump=%d eye=%d",
		pager_tics, p->gm, (p->gm & MODE_MENU) ? current_menu : -1,
		ud.volume_number + 1, ud.level_number + 1,
		p->posx, p->posy, p->posz, p->ang, p->cursectnum, health,
		p->curr_weapon, p->ammo_amount[p->curr_weapon], p->actors_killed,
		p->jumping_counter, p->truefz - p->posz);
}
