// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
//
// pager_layer.c - the engine's base layer on the WiFi Pineapple Pager
//
// Takes the place of sdlayer2.c, by Jonathon Fowler (jf@jonof.id.au), and
// follows it: same functions, same order of things.
// This file has been modified from Ken Silverman's original release
// and from sdlayer2.c, in 2026 by Luke Macken, for the Pager: there is one video
// mode, no window, no mouse and no joystick, and the hardware is in a
// backend (pager.h).

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "build.h"
#include "baselayer.h"
#include "baselayer_priv.h"
#include "cache1d.h"
#include "osd.h"
#include "a.h"
#include "engine_priv.h"
#include "pager.h"

int displaycnt = 1;

static unsigned char *frame;

int main(int argc, char **argv)
{
	int r;

	argc = backend_args(argc, argv);
	argv[argc] = NULL;
	_buildargc = argc;
	_buildargv = (const char **)argv;

	backend_init();
	atexit(backend_exit);

	baselayer_init();
	r = app_main(_buildargc, (char const * const *)_buildargv);
	exit(r);
}

// ---- windows: there are none ------------------------------------------------------

int startwin_open(void) { return 0; }
int startwin_close(void) { return 0; }
int startwin_puts(const char *s) { (void)s; return 0; }
int startwin_settitle(const char *s) { (void)s; return 0; }
int startwin_idle(void *s) { (void)s; return 0; }
int startwin_run(struct startwin_settings *s) { (void)s; return STARTWIN_RUN; }

int wm_msgbox(const char *name, const char *fmt, ...)
{
	va_list va;

	(void)name;
	va_start(va, fmt);
	vfprintf(stderr, fmt, va);
	va_end(va);
	fputc('\n', stderr);
	return 0;
}

int wm_ynbox(const char *name, const char *fmt, ...) { (void)name; (void)fmt; return 0; }

int wm_filechooser(const char *initialdir, const char *initialfile, const char *type,
	int foropen, char **choice)
{
	(void)initialdir; (void)initialfile; (void)type; (void)foropen; (void)choice;
	return -1;
}

int wm_idle(void *p) { (void)p; return 0; }
void wm_allowbackgroundidle(int onf) { (void)onf; }
void wm_allowtaskswitching(int onf) { (void)onf; }
void wm_setapptitle(const char *name) { (void)name; }
void wm_setwindowtitle(const char *name) { (void)name; }

// ---- start and end -----------------------------------------------------------------

int initsystem(void)
{
	return 0;
}

void uninitsystem(void)
{
	uninitinput();
	uninittimer();
	free(frame);
	frame = NULL;
	frameplace = 0;
	xres = yres = -1;
}

void initputs(const char *str)
{
	(void)str;      // buildputs has already put it on stdout
}

void debugprintf(const char *f, ...)
{
	(void)f;
}

// ---- input -------------------------------------------------------------------------

int initinput(void)
{
	inputdevices = 1;
	return 0;
}

void uninitinput(void) { }
const char *getkeyname(int num) { (void)num; return NULL; }
const char *getjoyname(int what, int num) { (void)what; (void)num; return NULL; }
int initmouse(void) { return -1; }
void uninitmouse(void) { }
void grabmouse(int a) { (void)a; }
void readmousexy(int *x, int *y) { *x = *y = 0; }
void readmousebstatus(int *b) { *b = 0; }
void releaseallbuttons(void) { }

void pager_key(int code, int down)
{
	// what a key types, by scan code; the game wants capitals anyway
	static const char ascii[] =
		"\0\0331234567890-=\010\tqwertyuiop[]\r\0asdfghjkl;'`\0\\zxcvbnm,./\0*\0 ";
	int c = code < (int)sizeof(ascii) - 1 ? ascii[code] : 0;

	if (down && c && OSD_HandleChar(c) &&
	    ((keyasciififoend + 1) & (KEYFIFOSIZ - 1)) != keyasciififoplc) {
		keyasciififo[keyasciififoend] = c;
		keyasciififoend = (keyasciififoend + 1) & (KEYFIFOSIZ - 1);
	}
	if (code == OSD_CaptureKey(-1)) {
		if (down) OSD_ShowDisplay(-1);
		return;
	}
	if (OSD_HandleKey(code, down) == 0)
		return;
	keystatus[code] = down;
	keyfifo[keyfifoend] = code;
	keyfifo[(keyfifoend + 1) & (KEYFIFOSIZ - 1)] = down;
	keyfifoend = (keyfifoend + 2) & (KEYFIFOSIZ - 1);
}

int handleevents(void)
{
	backend_poll();
	pager_buttons_tick(backend_usec() / 1000);
	sampletimer();
	return quitevent ? -1 : 0;
}

// ---- the clock ---------------------------------------------------------------------

static int timerfreq;
static int timerticspersec;
static int timerlastsample;
static void (*usertimercallback)(void);

int inittimer(int tickspersecond, void (*callback)(void))
{
	if (timerfreq) return 0;

	buildputs("Initialising timer\n");
	timerfreq = 1000000;
	timerticspersec = tickspersecond;
	timerlastsample = backend_usec() * timerticspersec / timerfreq;
	usertimercallback = callback;
	return 0;
}

void uninittimer(void)
{
	timerfreq = 0;
}

void sampletimer(void)
{
	int n;

	if (!timerfreq) return;

	n = (int)(backend_usec() * timerticspersec / timerfreq) - timerlastsample;
	if (n > 0) {
		totalclock += n;
		timerlastsample += n;
	}
	if (usertimercallback) for (; n > 0; n--) usertimercallback();
}

// How far it is from the last tic of the game to the next, of 65536. ticks:
// what totalclock says has passed of the per that a tic takes. That is four,
// and the panel shows a frame every 4.8: by whole ticks, things would move by
// four of them in one frame and by five in the next. So this adds the time
// since totalclock last moved.
int pager_smoothratio(int ticks, int per)
{
	int64_t part;

	if (ticks < 0) return 0;
	if (ticks >= per || !timerfreq) return 65536;
	part = (int64_t)((backend_usec() * timerticspersec << 16) / timerfreq)
		- ((int64_t)timerlastsample << 16);
	part = (((int64_t)ticks << 16) + part) / per;
	return part < 0 ? 0 : part > 65536 ? 65536 : (int)part;
}

unsigned int getticks(void) { return backend_usec() / 1000; }
unsigned int getusecticks(void) { return backend_usec(); }
int gettimerfreq(void) { return timerticspersec; }

// ---- video -------------------------------------------------------------------------

void getvalidmodes(void)
{
	if (validmodecnt) return;
	addvalidmode(PAGER_XDIM, PAGER_YDIM, 8, 1, 0, 0, 0);
	sortvalidmodes();
}

int setvideomode(int xdim, int ydim, int bitspp, int fullsc)
{
	int i, j, pitch;

	if (xres == PAGER_XDIM && !videomodereset) {
		OSD_ResizeDisplay(xres, yres);
		return 0;
	}
	if (checkvideomode(&xdim, &ydim, bitspp, 1, 0) < 0) return -1;

	if (baselayer_videomodewillchange) baselayer_videomodewillchange();
	buildprintf("Setting video mode %dx%d\n", xdim, ydim);

	// Not a multiple of the cache's 8 KB ways: a wall is drawn down the
	// columns, and rows that fall on the same cache lines push each other out.
	pitch = xdim + 4;
	free(frame);
	frame = (unsigned char *)calloc(pitch, ydim + 1);
	if (!frame) {
		buildputs("Unable to allocate framebuffer\n");
		return -1;
	}

	frameplace = (intptr_t)frame;
	bytesperline = pitch;
	imageSize = bytesperline * ydim;
	numpages = 1;
	setvlinebpl(bytesperline);
	for (i = j = 0; i <= ydim; i++) {
		ylookup[i] = j;
		j += bytesperline;
	}

	xres = xdim;
	yres = ydim;
	bpp = 8;
	fullscreen = fullsc;
	videomodereset = 0;
	if (baselayer_videomodedidchange) baselayer_videomodedidchange();
	OSD_ResizeDisplay(xres, yres);
	setpalettefade(palfadergb.r, palfadergb.g, palfadergb.b, palfadedelta);
	return 0;
}

const char *getdisplayname(int display) { (void)display; return "Pager"; }

void showframe(void)
{
	pager_blit(frame, bytesperline, backend_frame());
	backend_present();
}

int setpalette(int start, int num, unsigned char *dapal)
{
	(void)start; (void)num; (void)dapal;
	pager_setpalette((const unsigned char *)curpalettefaded, sizeof(curpalettefaded[0]));
	return 0;
}

int setsysgamma(float shadergamma, float sysgamma)
{
	(void)shadergamma; (void)sysgamma;
	return -1;
}
