/*
 * Dungeons of Dredmor 日本語化パッチ（winmm.dll）
 *
 * - 文字の表示: exe が使う SDL_ttf の TTF_SizeUTF8 / TTF_RenderUTF8_Blended を差し替える。
 *   英字は元のフォント（Austin）、それ以外は同梱の日本語フォントで描いて 1 枚にまとめる。
 *   日本語の文字の隣にある半角スペースは、改行してよい位置の印なので描かない（幅も 0）。
 * - 訳: 表示する文字列を訳表で引く（完全一致 → 型（{0} などの穴あき）→ 名前の置き換え）。
 *   折り返し関数 4 つは入口で文字列を訳し、日本語の文字の間に改行してよい位置（半角スペース）を入れる。
 * - XML: 読み込んだ XML を構文解析の前に訳す（表示だけに使う属性: 説明文など）。名前（ID を兼ねる）は書き換えない。
 * - 画像: 日本語にした画像の zip（リソース 103）を %TEMP%\DredmorJP に書き出し、PhysicsFS の検索パスの先頭に足す。
 * - Steam 版 1.1.4（exe のタイムスタンプ 0x52980341）だけで動く。違う exe なら何もしない。
 */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "ddjp.h"

void proxy_init(void);
#ifdef DDJP_TEST
void testio_init(void);
#endif

#define EXE_STAMP 0x52980341u

/* ---- SDL / SDL_ttf ---- */
typedef struct { uint8_t r, g, b, unused; } SDL_Color;
typedef struct SDL_PixelFormat {
    void *palette; uint8_t BitsPerPixel, BytesPerPixel, Rloss, Gloss, Bloss, Aloss, Rshift, Gshift, Bshift, Ashift;
    uint32_t Rmask, Gmask, Bmask, Amask; uint32_t colorkey; uint8_t alpha;
} SDL_PixelFormat;
typedef struct SDL_Surface {
    uint32_t flags; SDL_PixelFormat *format; int w, h; uint16_t pitch; void *pixels; int offset;
} SDL_Surface;

typedef void *(__cdecl *OpenFont_t)(const char *, int);
typedef void *(__cdecl *OpenFontRW_t)(void *, int, int);
typedef int (__cdecl *SizeUTF8_t)(void *, const char *, int *, int *);
typedef SDL_Surface *(__cdecl *RenderUTF8_t)(void *, const char *, SDL_Color);
typedef int (__cdecl *FontInt_t)(void *);
typedef void *(__cdecl *RWFromConstMem_t)(const void *, int);
typedef SDL_Surface *(__cdecl *CreateRGBSurface_t)(uint32_t, int, int, int, uint32_t, uint32_t, uint32_t, uint32_t);
typedef void (__cdecl *FreeSurface_t)(SDL_Surface *);

static OpenFont_t real_OpenFont;
static OpenFontRW_t p_OpenFontRW;
static SizeUTF8_t real_Size;
static RenderUTF8_t real_Render;
static FontInt_t p_FontAscent, p_FontHeight;
static RWFromConstMem_t p_RWFromConstMem;
static CreateRGBSurface_t p_CreateRGBSurface;
static FreeSurface_t p_FreeSurface;

static const uint8_t *g_font; static DWORD g_font_len;

/* 元のフォント → 日本語フォントの組 */
#define MAXFONTS 32
static struct { void *orig, *jp; int asc0, h0, ascj; } g_fonts[MAXFONTS];
static int g_nfonts;
static CRITICAL_SECTION g_cs;

static int jp_size(int ptsize)
{
    int s = (ptsize * 100 + 50) / 100;
    if (s < 11) s = 11;         /* 8pt の字は日本語では読めないので 11 まで上げる */
    return s;
}

static void *__cdecl hook_OpenFont(const char *file, int ptsize)
{
    void *f = real_OpenFont(file, ptsize);
    if (f && g_font && g_nfonts < MAXFONTS) {
        void *rw = p_RWFromConstMem(g_font, (int)g_font_len);
        void *j = rw ? p_OpenFontRW(rw, 1, jp_size(ptsize)) : NULL;
        g_fonts[g_nfonts].orig = f; g_fonts[g_nfonts].jp = j;
        g_fonts[g_nfonts].asc0 = p_FontAscent(f); g_fonts[g_nfonts].h0 = p_FontHeight(f);
        g_fonts[g_nfonts].ascj = j ? p_FontAscent(j) : 0;
        dbg("font %s %d -> jp %p asc0=%d h0=%d ascj=%d hj=%d", file, ptsize, j,
            g_fonts[g_nfonts].asc0, g_fonts[g_nfonts].h0, g_fonts[g_nfonts].ascj, j ? p_FontHeight(j) : 0);
        g_nfonts++;
    }
    return f;
}

static int find_font(void *f)
{
    int i;
    for (i = 0; i < g_nfonts; i++) if (g_fonts[i].orig == f) return i;
    return -1;
}

/* UTF-8 の 1 文字の長さ */
static int u8len(unsigned char c) { return c < 0x80 ? 1 : c < 0xe0 ? 2 : c < 0xf0 ? 3 : 4; }

/* 表示する形に分ける: ASCII のかたまりと、それ以外のかたまり。日本語の隣のスペースは捨てる */
#define MAXRUNS 64
typedef struct { int jp; int len; char *s; } run_t;

static int split_runs(const char *s, char *buf, run_t *runs)
{
    int n = 0, cur = -1;
    const unsigned char *p = (const unsigned char *)s;
    char *o = buf;
    while (*p) {
        int l = u8len(*p), jp = *p >= 0x80;
        if (*p == ' ') {
            /* 前か後ろが日本語の文字なら、改行位置の印なので落とす */
            int prevjp = (p > (const unsigned char *)s) && p[-1] >= 0x80;
            int nextjp = p[1] >= 0x80;
            if (prevjp || nextjp) { p++; continue; }
        }
        if (cur < 0 || runs[cur].jp != jp) {
            if (n >= MAXRUNS) break;
            if (cur >= 0) *o++ = 0;
            cur = n++; runs[cur].jp = jp; runs[cur].s = o; runs[cur].len = 0;
        }
        memcpy(o, p, l); o += l; runs[cur].len += l; p += l;
    }
    *o = 0;
    return n;
}

static int has_high(const char *s)
{
    for (; *s; s++) if ((unsigned char)*s >= 0x80) return 1;
    return 0;
}

static int __cdecl hook_Size(void *font, const char *text, int *w, int *h)
{
    int fi, n, i, tw = 0, rw, rh;
    run_t runs[MAXRUNS];
    char *buf;
    if (!text) return real_Size(font, text, w, h);
    text = tr_measure(text);
    fi = find_font(font);
    if (fi < 0 || !g_fonts[fi].jp || !has_high(text)) return real_Size(font, text, w, h);
    buf = (char *)_alloca(strlen(text) + MAXRUNS + 1);
    n = split_runs(text, buf, runs);
    for (i = 0; i < n; i++) {
        if (real_Size(runs[i].jp ? g_fonts[fi].jp : font, runs[i].s, &rw, &rh) == 0) tw += rw;
    }
    if (w) *w = tw;
    if (h) *h = g_fonts[fi].h0;
    return 0;
}

static SDL_Surface *__cdecl hook_Render(void *font, const char *text, SDL_Color fg)
{
    int fi, n, i, x, y, tw = 0, H;
    run_t runs[MAXRUNS];
    SDL_Surface *parts[MAXRUNS], *dst;
    char *buf;
    uint32_t bg;
    if (!text) return real_Render(font, text, fg);
    text = tr_display(text);
    fi = find_font(font);
    if (fi < 0 || !g_fonts[fi].jp || !has_high(text)) return real_Render(font, text, fg);
    buf = (char *)_alloca(strlen(text) + MAXRUNS + 1);
    n = split_runs(text, buf, runs);
    for (i = 0; i < n; i++) {
        parts[i] = runs[i].len ? real_Render(runs[i].jp ? g_fonts[fi].jp : font, runs[i].s, fg) : NULL;
        if (parts[i]) tw += parts[i]->w;
    }
    H = g_fonts[fi].h0;
    if (tw <= 0) tw = 1;
    dst = p_CreateRGBSurface(0, tw, H, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000);
    if (!dst) { for (i = 0; i < n; i++) if (parts[i]) p_FreeSurface(parts[i]); return real_Render(font, text, fg); }
    bg = ((uint32_t)fg.r << 16) | ((uint32_t)fg.g << 8) | fg.b;
    for (y = 0; y < H; y++) {
        uint32_t *row = (uint32_t *)((uint8_t *)dst->pixels + y * dst->pitch);
        for (x = 0; x < tw; x++) row[x] = bg;
    }
    x = 0;
    for (i = 0; i < n; i++) {
        SDL_Surface *s = parts[i];
        int yoff, sy;
        if (!s) continue;
        yoff = runs[i].jp ? g_fonts[fi].asc0 - g_fonts[fi].ascj : 0;
        for (sy = 0; sy < s->h; sy++) {
            int dy = sy + yoff;
            if (dy < 0 || dy >= H) continue;
            memcpy((uint8_t *)dst->pixels + dy * dst->pitch + x * 4,
                   (uint8_t *)s->pixels + sy * s->pitch, s->w * 4);
        }
        x += s->w;
        p_FreeSurface(s);
    }
    return dst;
}

/* ---- 折り返し関数の入口（第 1 引数の文字列を訳して、改行してよい位置を入れる） ---- */
static const uint32_t g_wrap_addr[4] = { 0x54b360, 0x54b8a0, 0x54bd40, 0x54c2c0 };
static void *g_wrap_tramp[4];

static const char *__cdecl wrap_tr(const char *s) { return s ? tr_wrap(s) : s; }

#define WRAPSTUB(i) \
__declspec(naked) static void wrap_stub##i(void) { __asm { \
    __asm pushad \
    __asm push dword ptr [esp + 36] \
    __asm call wrap_tr \
    __asm add esp, 4 \
    __asm mov dword ptr [esp + 36], eax \
    __asm popad \
    __asm jmp dword ptr [g_wrap_tramp + i * 4] } }
WRAPSTUB(0) WRAPSTUB(1) WRAPSTUB(2) WRAPSTUB(3)
static void *g_wrap_stub[4] = { (void *)wrap_stub0, (void *)wrap_stub1, (void *)wrap_stub2, (void *)wrap_stub3 };

static void install_jmp(uint32_t at, void *to, int nbytes, void **tramp)
{
    DWORD old;
    uint8_t *t = (uint8_t *)VirtualAlloc(NULL, 32, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    memcpy(t, (void *)at, nbytes);
    t[nbytes] = 0xe9; *(int32_t *)(t + nbytes + 1) = (int32_t)(at + nbytes - ((uint32_t)(uintptr_t)t + nbytes + 5));
    *tramp = t;
    VirtualProtect((void *)at, nbytes, PAGE_EXECUTE_READWRITE, &old);
    *(uint8_t *)at = 0xe9; *(int32_t *)(at + 1) = (int32_t)((uint32_t)(uintptr_t)to - (at + 5));
    if (nbytes > 5) memset((void *)(at + 5), 0x90, nbytes - 5);
    VirtualProtect((void *)at, nbytes, old, &old);
    FlushInstructionCache(GetCurrentProcess(), (void *)at, nbytes);
}

/* ---- IAT ---- */
int patch_iat_ext(HMODULE m, const char *dll, const char *fn, void *hook, void **orig)
{
    uint8_t *b = (uint8_t *)m;
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(b + ((IMAGE_DOS_HEADER *)b)->e_lfanew);
    IMAGE_DATA_DIRECTORY dd = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    IMAGE_IMPORT_DESCRIPTOR *d = (IMAGE_IMPORT_DESCRIPTOR *)(b + dd.VirtualAddress);
    int done = 0;
    for (; d->Name; d++) {
        IMAGE_THUNK_DATA *ot, *ft;
        if (lstrcmpiA((const char *)(b + d->Name), dll)) continue;
        ot = (IMAGE_THUNK_DATA *)(b + d->OriginalFirstThunk); ft = (IMAGE_THUNK_DATA *)(b + d->FirstThunk);
        for (; ot->u1.AddressOfData; ot++, ft++) {
            IMAGE_IMPORT_BY_NAME *ibn; DWORD old;
            if (ot->u1.Ordinal & IMAGE_ORDINAL_FLAG) continue;
            ibn = (IMAGE_IMPORT_BY_NAME *)(b + ot->u1.AddressOfData);
            if (strcmp((const char *)ibn->Name, fn)) continue;
            if (orig) *orig = (void *)ft->u1.Function;
            VirtualProtect(&ft->u1.Function, 4, PAGE_READWRITE, &old);
            ft->u1.Function = (DWORD)(uintptr_t)hook;
            VirtualProtect(&ft->u1.Function, 4, old, &old);
            done = 1;
        }
    }
    return done;
}

/* IAT の中で old を指している所をすべて hook にする */
static int patch_iat_ptr(HMODULE m, void *old, void *hook)
{
    uint8_t *b = (uint8_t *)m;
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(b + ((IMAGE_DOS_HEADER *)b)->e_lfanew);
    IMAGE_DATA_DIRECTORY dd = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    IMAGE_IMPORT_DESCRIPTOR *d = (IMAGE_IMPORT_DESCRIPTOR *)(b + dd.VirtualAddress);
    int done = 0;
    for (; d->Name; d++) {
        IMAGE_THUNK_DATA *ft = (IMAGE_THUNK_DATA *)(b + d->FirstThunk);
        for (; ft->u1.Function; ft++) {
            DWORD old_;
            if ((void *)ft->u1.Function != old) continue;
            VirtualProtect(&ft->u1.Function, 4, PAGE_READWRITE, &old_);
            ft->u1.Function = (DWORD)(uintptr_t)hook;
            VirtualProtect(&ft->u1.Function, 4, old_, &old_);
            done++;
        }
    }
    return done;
}

/* ---- XML: 読み込んだ中身を、構文解析の前に訳す ----
 * ゲームは exe の中の PhysicsFS でファイルを読むので、ファイルを開く API では捕まえられない。
 * 読んだ XML は全部まとめて XML_Parse（isFinal=1）に渡されるので、そこで差し替える。 */
typedef int (__cdecl *XML_Parse_t)(void *, const char *, int, int);
static XML_Parse_t real_XML_Parse;

static int __cdecl hook_XML_Parse(void *parser, const char *s, int len, int isFinal)
{
    if (isFinal && s && len > 0) {
        int nl = 0, r;
        char *t = xml_translate_mem(s, len, &nl);
        if (t) {
            r = real_XML_Parse(parser, t, nl, isFinal);
            free(t);
            return r;
        }
    }
    return real_XML_Parse(parser, s, len, isFinal);
}

/* ---- 画像: 日本語にした画像の zip を、PhysicsFS の検索パスの先頭に足す ----
 * PHYSFS_mount(newDir, mountPoint, appendToPath) の最初の呼び出しのあとで足す。
 * あとから先頭に足されるもの（MOD）はこちらより優先される。 */
#define PHYSFS_MOUNT 0x560870
typedef int (__cdecl *mount_t)(const char *, const char *, int);
static mount_t real_mount;
/* [0] 本編、[1..3] expansion, expansion2, expansion3（ゲームのフォルダにその拡張があるときだけ） */
static char g_zip_u8[4][MAX_PATH * 3];
static WCHAR g_zip_w[4][MAX_PATH];
static int g_zip_done;

static int __cdecl hook_mount(const char *dir, const char *mp, int append)
{
    int r = real_mount(dir, mp, append), i;
    if (!g_zip_done) {
        g_zip_done = 1;
        for (i = 0; i < 4; i++) {
            if (!g_zip_u8[i][0]) continue;
            int m = real_mount(g_zip_u8[i], NULL, 0);   /* dbg() は配布版では引数ごと消えるので、呼び出しは外に出す */
            dbg("mount jp zip %d: %d", i, m); (void)m;
        }
    }
    return r;
}

/* リソースの zip を %TEMP%\DredmorJP に書き出す（同じ大きさのものがあれば書かない） */
static void prepare_zip(int slot, const WCHAR *dirw, const void *z, DWORD zl)
{
    static const WCHAR *const pre[4] = { L"images", L"exp1", L"exp2", L"exp3" };
    WCHAR *pw = g_zip_w[slot];
    HANDLE h; DWORD wr;
    WIN32_FILE_ATTRIBUTE_DATA fa;
    wsprintfW(pw, L"%s\\%s_%08x.zip", dirw, pre[slot], (unsigned)zl);
    if (!(GetFileAttributesExW(pw, GetFileExInfoStandard, &fa) && fa.nFileSizeLow == zl)) {
        h = CreateFileW(pw, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, 0, NULL);
        if (h == INVALID_HANDLE_VALUE) { pw[0] = 0; return; }
        if (!WriteFile(h, z, zl, &wr, NULL) || wr != zl) { CloseHandle(h); DeleteFileW(pw); pw[0] = 0; return; }
        CloseHandle(h);
    }
    WideCharToMultiByte(CP_UTF8, 0, pw, -1, g_zip_u8[slot], sizeof g_zip_u8[slot], NULL, NULL);
}

static const void *get_res(int id, DWORD *len);

/* 本編の zip と、ゲームのフォルダにある拡張の zip を用意する。
 * 拡張の画像（expansionN/ の下）を DLC のない環境で mount すると、ゲームが拡張ありと思って
 * 拡張のデータを読みに行くので、拡張のフォルダがあるときだけ使う */
static void prepare_zips(void)
{
    static const WCHAR *const exp[4] = { NULL, L"expansion", L"expansion2", L"expansion3" };
    WCHAR dirw[MAX_PATH], game[MAX_PATH], path[MAX_PATH], *p;
    DWORD n = GetTempPathW(MAX_PATH - 64, dirw), a;
    int i;
    if (!n) return;
    lstrcatW(dirw, L"DredmorJP");
    CreateDirectoryW(dirw, NULL);
    n = GetModuleFileNameW(NULL, game, MAX_PATH - 16);
    if (!n || n >= MAX_PATH - 16) return;
    p = game + n;
    while (p > game && p[-1] != L'\\' && p[-1] != L'/') p--;
    *p = 0;
    for (i = 0; i < 4; i++) {
        DWORD zl; const void *z = get_res(103 + i, &zl);
        if (!z || zl <= 22) continue;   /* 22 バイトは中身のない zip */
        if (exp[i]) {
            wsprintfW(path, L"%s%s", game, exp[i]);
            a = GetFileAttributesW(path);
            dbg("dlc %d: %s", i, a != INVALID_FILE_ATTRIBUTES && (a & FILE_ATTRIBUTE_DIRECTORY) ? "yes" : "no");
            if (a == INVALID_FILE_ATTRIBUTES || !(a & FILE_ATTRIBUTE_DIRECTORY)) continue;
        }
        prepare_zip(i, dirw, z, zl);
    }
    {   /* 前の版の zip と、使わない拡張の zip は消す（使っていれば消えないだけ） */
        WCHAR pat[MAX_PATH], old[MAX_PATH]; WIN32_FIND_DATAW fd; HANDLE fh;
        wsprintfW(pat, L"%s\\*.zip", dirw);
        fh = FindFirstFileW(pat, &fd);
        if (fh != INVALID_HANDLE_VALUE) {
            do {
                wsprintfW(old, L"%s\\%s", dirw, fd.cFileName);
                for (i = 0; i < 4; i++) if (!lstrcmpiW(old, g_zip_w[i])) break;
                if (i == 4) DeleteFileW(old);
            } while (FindNextFileW(fh, &fd));
            FindClose(fh);
        }
    }
}

/* ---- 初期化 ---- */
static HMODULE g_self;

static const void *get_res(int id, DWORD *len)
{
    HRSRC r = FindResourceA(g_self, MAKEINTRESOURCEA(id), (LPCSTR)RT_RCDATA);
    HGLOBAL g;
    if (!r) return NULL;
    g = LoadResource(g_self, r);
    *len = SizeofResource(g_self, r);
    return g ? LockResource(g) : NULL;
}

static void ddjp_init(void)
{
    HMODULE exe = GetModuleHandleA(NULL), ttf, sdl;
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)((uint8_t *)exe + ((IMAGE_DOS_HEADER *)exe)->e_lfanew);
    const void *data; DWORD dlen;
    int i;
    if (nt->FileHeader.TimeDateStamp != EXE_STAMP) return;
    InitializeCriticalSection(&g_cs);
    dbg_init();
    data = get_res(101, &dlen);
    g_font = (const uint8_t *)get_res(102, &g_font_len);
    if (!data || !g_font || !tr_init(data, dlen)) { dbg("no data"); return; }
    ttf = GetModuleHandleA("SDL_ttf.dll"); sdl = GetModuleHandleA("SDL.dll");
    if (!ttf || !sdl) { dbg("no sdl"); return; }
    p_OpenFontRW = (OpenFontRW_t)GetProcAddress(ttf, "TTF_OpenFontRW");
    p_FontAscent = (FontInt_t)GetProcAddress(ttf, "TTF_FontAscent");
    p_FontHeight = (FontInt_t)GetProcAddress(ttf, "TTF_FontHeight");
    p_RWFromConstMem = (RWFromConstMem_t)GetProcAddress(sdl, "SDL_RWFromConstMem");
    p_CreateRGBSurface = (CreateRGBSurface_t)GetProcAddress(sdl, "SDL_CreateRGBSurface");
    p_FreeSurface = (FreeSurface_t)GetProcAddress(sdl, "SDL_FreeSurface");
    patch_iat_ext(exe, "SDL_ttf.dll", "TTF_OpenFont", (void *)hook_OpenFont, (void **)&real_OpenFont);
    patch_iat_ext(exe, "SDL_ttf.dll", "TTF_SizeUTF8", (void *)hook_Size, (void **)&real_Size);
    patch_iat_ext(exe, "SDL_ttf.dll", "TTF_RenderUTF8_Blended", (void *)hook_Render, (void **)&real_Render);
    {
        HMODULE ex = GetModuleHandleA("libexpat.dll");
        real_XML_Parse = ex ? (XML_Parse_t)GetProcAddress(ex, "XML_Parse") : NULL;
        if (real_XML_Parse) {
            int k = patch_iat_ptr(exe, (void *)real_XML_Parse, (void *)hook_XML_Parse);
            dbg("xml hook %d", k); (void)k;
        }
    }
    {
        prepare_zips();
        if (*(const uint8_t *)PHYSFS_MOUNT == 0x53) install_jmp(PHYSFS_MOUNT, (void *)hook_mount, 6, (void **)&real_mount);
    }
    for (i = 0; i < 4; i++) install_jmp(g_wrap_addr[i], g_wrap_stub[i], 7, &g_wrap_tramp[i]);
#ifdef DDJP_TEST
    testio_init();
#endif
    dbg("init ok");
}

BOOL WINAPI DllMain(HINSTANCE h, DWORD reason, LPVOID r)
{
    (void)r;
    if (reason == DLL_PROCESS_ATTACH) {
        g_self = h;
        DisableThreadLibraryCalls(h);
        proxy_init();
        ddjp_init();
    }
    return TRUE;
}
