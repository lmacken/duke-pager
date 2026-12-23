// pager_game.h - what the tests want to know about the game (pager_game.c)
//
// Copyright (C) 2026 Luke Macken
// GNU General Public License version 2 or later; see GPL.TXT.

#ifndef PAGER_GAME_H
#define PAGER_GAME_H

#include <stdint.h>

uint32_t pager_state_hash(void);        // of everything that is played with
void pager_state_line(char *buf, int size);     // the player, in words

#endif
