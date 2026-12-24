// pager_game.c - the part of the Pager port that looks into the game
//
// Copyright (C) 2026 Luke Macken
// GNU General Public License version 2 or later; see GPL.TXT.

#include "duke3d.h"
#include "pager.h"
#include "pager_game.h"
#include "direct.h"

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

int pager_weapon_ready(void)
{
	struct player_struct *p = &ps[myconnectindex];

	// (what cheatkeys() in sector.c asks before it changes the weapon)
	return p->last_pissed_time <= 26 * 218 && !p->show_empty_weapon && !p->kickback_pic &&
		!p->quick_kick && !p->access_incs && !p->knee_incs && sprite[p->i].xrepeat > 32 &&
		(!p->weapon_pos || (p->holster_weapon && p->weapon_pos == -9));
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

// Draw it straight into the panel's image, if it is going to fill it.
void pager_view(void)
{
	if (ud.overhead_on == 2 || windowx1 > 0 || windowy1 > 0 ||
	    windowx2 < xdim - 1 || windowy2 < ydim - 1)
		return;
	// (Outside the map the game draws no view, and what was there stays. The
	// help pages are not as wide as the screen, and it stays beside them.)
	direct_begin(ps[screenpeek].cursectnum < 0 || ud.show_help);
}

// What the game says about keys that the Pager does not have. Only what is
// word for word the original: another game's script may say what it likes.
void pager_quotes(void)
{
	static const struct { const char *was, *is; } say[] = {
		{ "PRESS SPACE TO RESTART LEVEL", "PRESS GREEN TO RESTART LEVEL" },
		{ "PRESS F1 FOR HELP", "RED AND GREEN IS THE MENU" },
	};
	unsigned i, j;

	for (i = 0; i < NUMOFFIRSTTIMEACTIVE; i++)
		for (j = 0; j < sizeof(say) / sizeof(say[0]); j++)
			if (!Bstrcasecmp(fta_quotes[i], say[j].was))
				strcpy(fta_quotes[i], say[j].is);
}

// ---- weapons on a wide screen ------------------------------------------------------

// Two pictures of weapons stop dead at their right side: the arm while the
// pistol is reloaded, and the rocket launcher. A 4:3 screen ended just there,
// and this one goes on. So a longer copy of both is made when the game starts,
// and carries on what the picture has: the arm is moved on along itself, and
// the launcher narrows towards the edge while its rings bend down.

#define NOTHING 255                     // the colour that is not drawn
enum { WIDE_ARM = MAXTILES - 7, WIDE_RPG = MAXTILES - 6 };     // (see TILE_*, duke3d.h)

// Makes tile `to`, which is tile `from` and up to 110 columns more.
static void widen(int from, int to, int w, int h)
{
	unsigned char *a, *col;
	int x, y, k, back, down, edge = 0, top, wide, xoff;

	// (another game may have its own pictures, and they may be whole)
	if (tilesizx[from] != w || tilesizy[from] != h || tilesizx[to])
		return;
	if (!waloff[from])
		loadtile(from);
	if (!waloff[from] || !allocatepermanenttile(to, w + 110, h))
		return;
	a = (unsigned char *)waloff[to];
	memcpy(a, (unsigned char *)waloff[from], w * h);
	while (edge < h && a[(w - 1) * h + edge] == NOTHING)
		edge++;

	for (x = w; x < w + 110; x++) {
		col = a + x * h;
		k = x - w + 1;
		if (from == RPGGUN) {
			top = edge + ((205 * k + k * k) >> 8);
			back = k + (k >> 1 & 1);        // the last two columns, by turns
			down = (51 * k + k * k) >> 8;
		} else {
			top = 0;
			back = 11;
			down = 5;
		}
		for (y = 0; y < h; y++)
			col[y] = y < top || y < down ? NOTHING : col[y - down - back * h];
		if (from == RPGGUN)             // (its outline is steeper than its rings)
			for (y = h - 2; y >= top; y--)
				if (col[y] == NOTHING)
					col[y] = col[y + 1];
		for (y = 0; y < h && col[y] == NOTHING; y++)
			;
		if (y == h)
			break;
	}
	// It is drawn around its middle, and that has moved.
	wide = x;
	xoff = (signed char)(picanm[from] >> 8) + (w >> 1) - (wide >> 1);
	if (xoff < -128) {
		tilesizx[to] = 0;
		return;
	}
	tilesizx[to] = wide;
	picanm[to] = (picanm[from] & ~0xff00) | (xoff & 255) << 8;
}

void pager_widen(void)
{
	widen(FIRSTGUN + 5, WIDE_ARM, 139, 148);
	widen(RPGGUN, WIDE_RPG, 233, 97);
}

int pager_wide(int tile)
{
	int to = tile == FIRSTGUN + 5 ? WIDE_ARM : tile == RPGGUN ? WIDE_RPG : tile;

	return tilesizx[to] ? to : tile;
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

// How many ceilings and floors are not where they were when first asked:
// doors that have been opened, lifts under way.
static int moved_sectors(void)
{
	static int *was, was_n, was_level;
	int i, n = 0, level = ud.volume_number * 100 + ud.level_number + 1;

	if (!(ps[myconnectindex].gm & MODE_GAME)) return 0;
	if (was_n != numsectors || was_level != level) {
		was = realloc(was, numsectors * 2 * sizeof(int));
		was_n = numsectors;
		was_level = level;
		for (i = 0; i < numsectors; i++) {
			was[i * 2] = sector[i].floorz;
			was[i * 2 + 1] = sector[i].ceilingz;
		}
	}
	for (i = 0; i < numsectors; i++)
		n += was[i * 2] != sector[i].floorz || was[i * 2 + 1] != sector[i].ceilingz;
	return n;
}

void pager_state_line(char *buf, int size)
{
	struct player_struct *p = &ps[myconnectindex];
	int health = p->i >= 0 && p->i < MAXSPRITES ? sprite[p->i].extra : 0;

	snprintf(buf, size, "tics=%d gm=%d menu=%d level=E%dL%d x=%d y=%d z=%d ang=%d sect=%d "
		"health=%d weapon=%d ammo=%d kills=%d jump=%d eye=%d moving=%d doors=%d item=%d map=%d",
		pager_tics, p->gm, (p->gm & MODE_MENU) ? current_menu : -1,
		ud.volume_number + 1, ud.level_number + 1,
		p->posx, p->posy, p->posz, p->ang, p->cursectnum, health,
		p->curr_weapon, p->ammo_amount[p->curr_weapon], p->actors_killed,
		p->jumping_counter, p->truefz - p->posz, animatecnt, moved_sectors(),
		p->inven_icon, ud.overhead_on);
}

int pager_visit(int n, int way)
{
	struct player_struct *p = &ps[myconnectindex];
	int i, w, x = 0, y = 0;

	if (n >= numsectors) return -1;
	if (sector[n].floorz - sector[n].ceilingz < PHEIGHT + (8 << 8)) return 0;
	for (i = 0; i < numsectors; i++)
		if (sector[i].lotag == -1) sector[i].lotag = 0; // no way out of the level

	for (i = 0; i < sector[n].wallnum; i++) {
		x += (wall[sector[n].wallptr + i].x - wall[sector[n].wallptr].x) / sector[n].wallnum;
		y += (wall[sector[n].wallptr + i].y - wall[sector[n].wallptr].y) / sector[n].wallnum;
	}
	x += wall[sector[n].wallptr].x;
	y += wall[sector[n].wallptr].y;
	// the middle of a sector with a bend or a hole can be outside it: step
	// in from the middle of a wall then
	for (i = 0; inside(x, y, n) != 1 && i < sector[n].wallnum; i++) {
		int dx, dy;

		w = sector[n].wallptr + i;
		dx = wall[wall[w].point2].x - wall[w].x;
		dy = wall[wall[w].point2].y - wall[w].y;
		x = wall[w].x + dx / 2 - ksgn(dy) * 32;
		y = wall[w].y + dy / 2 + ksgn(dx) * 32;
	}
	if (inside(x, y, n) != 1) return 0;

	ud.god = 1;
	p->timebeforeexit = 0;
	p->posx = p->oposx = p->bobposx = x;
	p->posy = p->oposy = p->bobposy = y;
	p->posz = p->oposz = sector[n].floorz - PHEIGHT;
	p->posxv = p->posyv = p->poszv = 0;
	p->cursectnum = n;
	p->ang = p->oang = way * 512 + 256;
	p->horiz = p->ohoriz = 100;
	setsprite(p->i, x, y, sector[n].floorz);
	return 1;
}
