/*
 * 試験用（DDJP_TEST でビルドしたときだけ入る。配布版には入らない）
 * - ウインドウ名を "DDJP TEST" にする（ほかのウインドウと取り違えないため）
 * - 共有メモリ "DDJP_TESTIO" に書かれた入力（キー・マウス）を SDL_PollEvent から渡す。
 *   本物のマウス・キーボードの入力は捨てる（ほかの作業の邪魔をしない・されない）。
 */
#include <windows.h>
#include <stdint.h>
#include <string.h>
#include "ddjp.h"

typedef struct { uint32_t due; uint8_t type, a, b, pad; int32_t x, y, key, mod; } tev_t;
typedef struct {
    uint32_t magic; volatile uint32_t wr, rd; volatile int32_t mx, my, mbtn, mod;
    tev_t ev[256];
} shm_t;
static shm_t *g_shm;

typedef int (__cdecl *PollEvent_t)(void *);
typedef uint8_t (__cdecl *GetMouseState_t)(int *, int *);
typedef int (__cdecl *GetModState_t)(void);
typedef void (__cdecl *SetCaption_t)(const char *, const char *);
static PollEvent_t real_Poll;
static GetMouseState_t real_Mouse;
static GetModState_t real_Mod;
static SetCaption_t real_Caption;

static int __cdecl hook_Poll(void *ev)
{
    uint8_t *e = (uint8_t *)ev;
    for (;;) {
        if (g_shm && g_shm->rd != g_shm->wr) {
            tev_t *t = &g_shm->ev[g_shm->rd & 255];
            if ((int32_t)(GetTickCount() - t->due) >= 0) {
                memset(e, 0, 20);
                e[0] = t->type;
                switch (t->type) {
                case 2: case 3:                                   /* キー */
                    e[2] = t->type == 2;
                    *(int32_t *)(e + 8) = t->key; *(int32_t *)(e + 12) = t->mod;
                    *(uint16_t *)(e + 16) = (uint16_t)t->y;       /* unicode */
                    g_shm->mod = t->type == 2 ? t->mod : 0;
                    break;
                case 4:                                           /* マウスの移動 */
                    *(uint16_t *)(e + 4) = (uint16_t)t->x; *(uint16_t *)(e + 6) = (uint16_t)t->y;
                    *(int16_t *)(e + 8) = (int16_t)(t->x - g_shm->mx); *(int16_t *)(e + 10) = (int16_t)(t->y - g_shm->my);
                    g_shm->mx = t->x; g_shm->my = t->y;
                    break;
                case 5: case 6:                                   /* マウスのボタン */
                    e[2] = t->a; e[3] = t->type == 5;
                    *(uint16_t *)(e + 4) = (uint16_t)t->x; *(uint16_t *)(e + 6) = (uint16_t)t->y;
                    g_shm->mx = t->x; g_shm->my = t->y;
                    if (t->type == 5) g_shm->mbtn |= 1 << (t->a - 1); else g_shm->mbtn &= ~(1 << (t->a - 1));
                    break;
                }
                g_shm->rd++;
                return 1;
            }
        }
        {
            int r = real_Poll(ev);
            if (!r) return 0;
            if (ev && g_shm && e[0] >= 2 && e[0] <= 6) continue;   /* 本物の入力は捨てる */
            return r;
        }
    }
}

static uint8_t __cdecl hook_Mouse(int *x, int *y)
{
    if (!g_shm) return real_Mouse(x, y);
    if (x) *x = g_shm->mx;
    if (y) *y = g_shm->my;
    return (uint8_t)g_shm->mbtn;
}
static int __cdecl hook_Mod(void) { return g_shm ? g_shm->mod : real_Mod(); }
static void __cdecl hook_Caption(const char *t, const char *i) { (void)t; (void)i; real_Caption("DDJP TEST", "DDJP TEST"); }

int patch_iat_ext(HMODULE m, const char *dll, const char *fn, void *hook, void **orig);

void testio_init(void)
{
    HANDLE h = CreateFileMappingA(INVALID_HANDLE_VALUE, NULL, PAGE_READWRITE, 0, sizeof(shm_t), "DDJP_TESTIO");
    HMODULE exe = GetModuleHandleA(NULL);
    if (h) g_shm = (shm_t *)MapViewOfFile(h, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(shm_t));
    if (g_shm) { g_shm->magic = 0x4444; g_shm->rd = g_shm->wr; g_shm->mx = g_shm->my = 0; g_shm->mbtn = 0; g_shm->mod = 0; }
    patch_iat_ext(exe, "SDL.dll", "SDL_PollEvent", (void *)hook_Poll, (void **)&real_Poll);
    patch_iat_ext(exe, "SDL.dll", "SDL_GetMouseState", (void *)hook_Mouse, (void **)&real_Mouse);
    patch_iat_ext(exe, "SDL.dll", "SDL_GetModState", (void *)hook_Mod, (void **)&real_Mod);
    patch_iat_ext(exe, "SDL.dll", "SDL_WM_SetCaption", (void *)hook_Caption, (void **)&real_Caption);
}
