/*
 * 訳表を引く（表示するとき）と、XML を訳して書き出す（読み込むとき）。
 *
 * 訳表のデータ（リソース 101, tools/make_data.py が作る）:
 *   "DDJ1" u32 stamp
 *   u32 n, off  表示の訳（完全一致）  {u32 英, u32 日} * n
 *   u32 n, off  型（{0} {1} … が穴）  {u32 英, u32 日} * n
 *   u32 n, off  名前（文の中で置き換える） {u32 英, u32 日} * n
 *   u32 n, off  XML の属性の訳（ファイルの中の書き方のまま） {u32 英, u32 日} * n
 *   u32 n, off  訳す XML の属性 {u32 "タグ 属性"} * n
 *   u32 n, off  単語（自動生成の名前の部品。型の穴の中か、文全体が訳せるときだけ使う） {u32 英, u32 日} * n
 *   文字列は NUL 終わりの UTF-8。オフセットはデータの先頭から。
 */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include "ddjp.h"

static const uint8_t *D;
static uint32_t g_stamp;
static CRITICAL_SECTION g_tcs;

/* ---- ログ（試験版だけ） ---- */
#ifdef DDJP_TEST
static FILE *g_log;
void dbg(const char *fmt, ...)
{
    va_list ap;
    if (!g_log) return;
    va_start(ap, fmt); vfprintf(g_log, fmt, ap); va_end(ap);
    fputc('\n', g_log); fflush(g_log);
}
#endif
char g_tmpdir[MAX_PATH];
void dbg_init(void)
{
    DWORD n = GetTempPathA(MAX_PATH - 32, g_tmpdir);
    if (!n) lstrcpyA(g_tmpdir, ".\\");
    lstrcatA(g_tmpdir, "DredmorJP");
    CreateDirectoryA(g_tmpdir, NULL);
#ifdef DDJP_TEST
    {
        char p[MAX_PATH];
        sprintf(p, "%s\\ddjp.log", g_tmpdir);
        g_log = fopen(p, "w");
    }
#endif
}

/* ---- ハッシュ表 ---- */
static uint32_t fnv(const char *s)
{
    uint32_t h = 2166136261u;
    for (; *s; s++) h = (h ^ (uint8_t)*s) * 16777619u;
    return h;
}
static uint32_t fnvn(const char *s, size_t n)
{
    uint32_t h = 2166136261u;
    for (; n; n--, s++) h = (h ^ (uint8_t)*s) * 16777619u;
    return h;
}

typedef struct { const char *k, *v; } kv_t;
typedef struct { kv_t *t; uint32_t mask; } dict_t;

static void dict_build(dict_t *d, uint32_t n, uint32_t off)
{
    uint32_t cap = 16, i;
    const uint32_t *e = (const uint32_t *)(D + off);
    while (cap < n * 2 + 16) cap <<= 1;
    d->t = (kv_t *)calloc(cap, sizeof(kv_t)); d->mask = cap - 1;
    for (i = 0; i < n; i++) {
        const char *k = (const char *)D + e[i * 2], *v = (const char *)D + e[i * 2 + 1];
        uint32_t h = fnv(k) & d->mask;
        while (d->t[h].k && strcmp(d->t[h].k, k)) h = (h + 1) & d->mask;
        d->t[h].k = k; d->t[h].v = v;
    }
}
static const char *dict_get(const dict_t *d, const char *k)
{
    uint32_t h;
    if (!d->t) return NULL;
    h = fnv(k) & d->mask;
    while (d->t[h].k) {
        if (!strcmp(d->t[h].k, k)) return d->t[h].v;
        h = (h + 1) & d->mask;
    }
    return NULL;
}
static const char *dict_getn(const dict_t *d, const char *k, size_t n)
{
    uint32_t h;
    if (!d->t) return NULL;
    h = fnvn(k, n) & d->mask;
    while (d->t[h].k) {
        if (!strncmp(d->t[h].k, k, n) && d->t[h].k[n] == 0) return d->t[h].v;
        h = (h + 1) & d->mask;
    }
    return NULL;
}

static dict_t g_disp, g_names, g_xml, g_attr, g_words;
static uint32_t g_ntmpl; static const uint32_t *g_tmpl;

int tr_init(const void *data, DWORD len)
{
    const uint32_t *h = (const uint32_t *)data;
    D = (const uint8_t *)data;
    if (len < 56 || memcmp(D, "DDJ1", 4)) return 0;
    InitializeCriticalSection(&g_tcs);
    g_stamp = h[1];
    dict_build(&g_disp, h[2], h[3]);
    g_ntmpl = h[4]; g_tmpl = (const uint32_t *)(D + h[5]);
    dict_build(&g_names, h[6], h[7]);
    dict_build(&g_xml, h[8], h[9]);
    dict_build(&g_words, h[12], h[13]);
    {   /* 属性の一覧は値なしの表にする（キー "タグ 属性"） */
        uint32_t n = h[10], i, cap = 16;
        const uint32_t *e = (const uint32_t *)(D + h[11]);
        while (cap < n * 2 + 16) cap <<= 1;
        g_attr.t = (kv_t *)calloc(cap, sizeof(kv_t)); g_attr.mask = cap - 1;
        for (i = 0; i < n; i++) {
            const char *k = (const char *)D + e[i];
            uint32_t x = fnv(k) & g_attr.mask;
            while (g_attr.t[x].k) x = (x + 1) & g_attr.mask;
            g_attr.t[x].k = k; g_attr.t[x].v = k;
        }
    }
    dbg("data: disp=%u tmpl=%u names=%u xml=%u attr=%u", h[2], h[4], h[6], h[8], h[10]);
    return 1;
}

/* ---- 伸びる文字列 ---- */
typedef struct { char *p; size_t n, cap; } sb_t;
static void sb_put(sb_t *b, const char *s, size_t n)
{
    if (b->n + n + 1 > b->cap) {
        b->cap = (b->n + n + 1) * 2 + 64;
        b->p = (char *)realloc(b->p, b->cap);
    }
    memcpy(b->p + b->n, s, n); b->n += n; b->p[b->n] = 0;
}
static void sb_puts(sb_t *b, const char *s) { sb_put(b, s, strlen(s)); }

/* ---- 訳す ---- */
static int is_word(unsigned char c) { return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '\'' || c == '-' || c >= 0x80; }

static char *tr_core(const char *s, size_t n, int depth, int words);

/* 英字が 2 文字以上続く所が残っているか */
static int has_english(const char *s)
{
    int run = 0;
    for (; *s; s++) {
        if ((*s >= 'A' && *s <= 'Z') || (*s >= 'a' && *s <= 'z')) { if (++run >= 2) return 1; }
        else run = 0;
    }
    return 0;
}

/* 型を当てはめる。当たれば訳した文字列（malloc）を返す */
static char *try_tmpl(const char *s, size_t n, int depth)
{
    uint32_t i;
    for (i = 0; i < g_ntmpl; i++) {
        const char *k = (const char *)D + g_tmpl[i * 2], *v = (const char *)D + g_tmpl[i * 2 + 1];
        const char *cap_s[10]; size_t cap_n[10]; int ncap = 0;
        const char *kp, *sp = s, *se = s + n;
        int ok = 1, strict = 0;
        if (*k == '?') { strict = 1; k++; }    /* 厳しい型: 穴の中が全部訳せたときだけ使う */
        kp = k;
        while (*kp && ok) {
            if (kp[0] == '{' && kp[1] >= '0' && kp[1] <= '9' && kp[2] == '}') {
                /* 穴: 次の文字どおりの部分が見つかるまで（最後の穴は末尾まで） */
                const char *lit = kp + 3, *q;
                size_t ll = 0;
                int idx = kp[1] - '0';
                while (lit[ll] && !(lit[ll] == '{' && lit[ll + 1] >= '0' && lit[ll + 1] <= '9' && lit[ll + 2] == '}')) ll++;
                if (ll == 0) {
                    if (lit[0]) { ok = 0; break; }   /* 穴が続くのは使わない */
                    q = se;
                } else {
                    /* 最後の文字どおりの部分なら末尾に合わせる */
                    if (!lit[ll]) {
                        if ((size_t)(se - sp) < ll || memcmp(se - ll, lit, ll)) { ok = 0; break; }
                        q = se - ll;
                    } else {
                        q = sp;
                        while (q + ll <= se && memcmp(q, lit, ll)) q++;
                        if (q + ll > se) { ok = 0; break; }
                    }
                }
                if (q == sp) { ok = 0; break; }      /* 空の穴は認めない */
                if (idx < 10) { cap_s[idx] = sp; cap_n[idx] = q - sp; if (idx + 1 > ncap) ncap = idx + 1; }
                sp = q; kp = lit;
            } else {
                if (sp >= se || *sp != *kp) { ok = 0; break; }
                sp++; kp++;
            }
        }
        if (!ok || sp != se) continue;
        {
            sb_t b = {0};
            const char *vp = v;
            int bad = 0;
            while (*vp) {
                if (vp[0] == '{' && vp[1] >= '0' && vp[1] <= '9' && vp[2] == '}' && vp[1] - '0' < ncap) {
                    int idx = vp[1] - '0';
                    char *c = tr_core(cap_s[idx], cap_n[idx], depth + 1, 1);
                    if (strict && (!c || has_english(c))) bad = 1;
                    if (c) { sb_puts(&b, c); free(c); } else sb_put(&b, cap_s[idx], cap_n[idx]);
                    vp += 3;
                } else sb_put(&b, vp++, 1);
            }
            if (bad) { free(b.p); continue; }
            if (!b.p) sb_put(&b, "", 0);
            return b.p;
        }
    }
    return NULL;
}

/* 文の中の名前を置き換える（語の切れ目で、長い名前から） */
static char *subst_names(const char *s, size_t n, int words)
{
    sb_t b = {0};
    size_t i = 0;
    int changed = 0;
    while (i < n) {
        if (is_word((unsigned char)s[i]) && (i == 0 || !is_word((unsigned char)s[i - 1]))) {
            /* ここから 1〜6 語をためす */
            size_t ends[6]; int ne = 0, w;
            size_t j = i;
            while (ne < 6 && j < n) {
                while (j < n && is_word((unsigned char)s[j])) j++;
                ends[ne++] = j;
                if (j >= n || s[j] != ' ') break;
                j++;
                if (j >= n || !is_word((unsigned char)s[j])) break;
            }
            for (w = ne - 1; w >= 0; w--) {
                size_t L = ends[w] - i;
                const char *v = dict_getn(&g_names, s + i, L);
                if (!v && words) v = dict_getn(&g_words, s + i, L);
                if (!v && L > 2 && s[i + L - 1] == 's') {     /* 複数形の s も見る */
                    v = dict_getn(&g_names, s + i, L - 1);
                    if (!v && words) v = dict_getn(&g_words, s + i, L - 1);
                }
                if (v) { sb_puts(&b, v); i = ends[w]; changed = 1; break; }
            }
            if (w >= 0) continue;
            sb_put(&b, s + i, ends[0] - i); i = ends[0];
            continue;
        }
        sb_put(&b, s + i, 1); i++;
    }
    if (!changed) { free(b.p); return NULL; }
    return b.p;
}

/* s[0..n) を訳す。訳せなければ NULL。words: 単語の表も使う（型の穴の中） */
static char *tr_core(const char *s, size_t n, int depth, int words)
{
    const char *v;
    char *r;
    v = dict_getn(&g_disp, s, n);
    if (!v) v = dict_getn(&g_names, s, n);
    if (!v) v = dict_getn(&g_words, s, n);
    if (v) return _strdup(v);
    if (depth > 3 || n == 0) return NULL;
    /* 前後の空白・改行は外して訳す */
    {
        size_t a = 0, z = n;
        while (a < z && (s[a] == ' ' || s[a] == '\n')) a++;
        while (z > a && (s[z - 1] == ' ' || s[z - 1] == '\n')) z--;
        if ((a > 0 || z < n) && z > a) {
            char *c = tr_core(s + a, z - a, depth + 1, words);
            if (c) {
                sb_t b = {0};
                sb_put(&b, s, a); sb_puts(&b, c); sb_put(&b, s + z, n - z); free(c);
                return b.p;
            }
            return NULL;
        }
    }
    r = try_tmpl(s, n, depth);
    if (r) return r;
    /* 改行で区切られていれば、行ごとに訳す */
    if (memchr(s, '\n', n)) {
        sb_t b = {0};
        size_t i = 0; int changed = 0;
        while (i <= n) {
            const char *nl = (const char *)memchr(s + i, '\n', n - i);
            size_t e = nl ? (size_t)(nl - s) : n;
            char *c = e > i ? tr_core(s + i, e - i, depth + 1, words) : NULL;
            if (c) { sb_puts(&b, c); free(c); changed = 1; } else sb_put(&b, s + i, e - i);
            if (!nl) break;
            sb_put(&b, "\n", 1); i = e + 1;
        }
        if (changed) return b.p;
        free(b.p);
    }
    /* 文の切れ目で分けて、文ごとに訳す */
    {
        size_t i, st = 0; int pieces = 0, changed = 0;
        sb_t b = {0};
        for (i = 0; i + 2 < n; i++) {
            if ((s[i] == '.' || s[i] == '!' || s[i] == '?') && s[i + 1] == ' ' && s[i + 2] >= 'A' && s[i + 2] <= 'Z') {
                char *c = tr_core(s + st, i + 1 - st, depth + 1, words);
                if (c) { sb_puts(&b, c); free(c); changed = 1; } else sb_put(&b, s + st, i + 1 - st);
                sb_put(&b, " ", 1);
                st = i + 2; pieces++;
            }
        }
        if (pieces) {
            char *c = tr_core(s + st, n - st, depth + 1, words);
            if (c) { sb_puts(&b, c); free(c); changed = 1; } else sb_put(&b, s + st, n - st);
            if (changed) return b.p;
        }
        free(b.p);
    }
    if (words) return subst_names(s, n, 1);
    /* 単語の表まで使って全部訳せるなら、それを使う（自動生成の名前）。そうでなければ名前だけ置き換える */
    r = subst_names(s, n, 1);
    if (r && !has_english(r)) return r;
    free(r);
    return subst_names(s, n, 0);
}

/* ---- 結果の覚え（2 世代: 古い世代はひとつ前の入れ替えまで残す） ---- */
typedef struct { char *k; char *v; } cent_t;   /* v == NULL: 訳なし */
typedef struct { cent_t *t; uint32_t mask, n; } cache_t;
static cache_t g_c[2][2];   /* [種類: 0=表示 1=折り返し][世代] */

static void cache_free(cache_t *c)
{
    uint32_t i;
    if (!c->t) return;
    for (i = 0; i <= c->mask; i++) if (c->t[i].k) { free(c->t[i].k); free(c->t[i].v); }
    free(c->t); c->t = NULL; c->n = 0;
}
static cent_t *cache_slot(int kind, const char *s, int *found)
{
    cache_t *c = &g_c[kind][0];
    uint32_t h;
    if (!c->t || c->n * 2 > c->mask) {
        if (c->t && c->mask >= 65535) {           /* 大きくなったら世代を入れ替える */
            cache_free(&g_c[kind][1]);
            g_c[kind][1] = *c; c->t = NULL;
        }
        if (!c->t) { c->mask = 4095; c->n = 0; c->t = (cent_t *)calloc(c->mask + 1, sizeof(cent_t)); }
        else {                                   /* 広げる */
            cache_t o = *c; uint32_t i;
            c->mask = c->mask * 2 + 1; c->n = 0; c->t = (cent_t *)calloc(c->mask + 1, sizeof(cent_t));
            for (i = 0; i <= o.mask; i++) if (o.t[i].k) {
                uint32_t x = fnv(o.t[i].k) & c->mask;
                while (c->t[x].k) x = (x + 1) & c->mask;
                c->t[x] = o.t[i]; c->n++;
            }
            free(o.t);
        }
    }
    h = fnv(s) & c->mask;
    while (c->t[h].k) {
        if (!strcmp(c->t[h].k, s)) { *found = 1; return &c->t[h]; }
        h = (h + 1) & c->mask;
    }
    *found = 0;
    c->t[h].k = _strdup(s); c->t[h].v = NULL; c->n++;
    return &c->t[h];
}

static int has_jp(const char *s)
{
    for (; *s; s++) if ((uint8_t)*s >= 0xe3) return 1;
    return 0;
}

static const char *tr_display_ex(const char *s, int log)
{
    cent_t *e; int found; const char *r;
    if (!D || !*s) return s;
    EnterCriticalSection(&g_tcs);
    e = cache_slot(0, s, &found);
    if (!found) {
        if (has_jp(s)) e->v = subst_names(s, strlen(s), 0);   /* 日本語の文に混ざった英語の名前だけ訳す */
        else {
            e->v = tr_core(s, strlen(s), 0, 0);
#ifdef DDJP_TEST
            if (!e->v && log) dbg("MISS	%s", s);
#endif
        }
    }
    r = e->v ? e->v : s;
    LeaveCriticalSection(&g_tcs);
    (void)log;
    return r;
}
const char *tr_display(const char *s) { return tr_display_ex(s, 1); }
const char *tr_measure(const char *s) { return tr_display_ex(s, 0); }

/* 行頭に来てはいけない文字・行末に来てはいけない文字 */
static int no_start(uint32_t c)
{
    static const uint32_t L[] = { 0x3001, 0x3002, 0xff0c, 0xff0e, 0x30fb, 0xff1a, 0xff1b, 0xff1f, 0xff01, 0x30fc, 0x300d, 0x300f,
        0xff09, 0x3011, 0x3015, 0x3009, 0x300b, 0x309d, 0x309e, 0x3005, 0x3041, 0x3043, 0x3045, 0x3047, 0x3049, 0x3063, 0x3083,
        0x3085, 0x3087, 0x308e, 0x30a1, 0x30a3, 0x30a5, 0x30a7, 0x30a9, 0x30c3, 0x30e3, 0x30e5, 0x30e7, 0x30ee, 0x30f5, 0x30f6,
        0x2026, 0x2025, 0x201d, 0x2019, 0xff5e, 0x301c, 0xff60, 0x2015, 0x30a0, 0 };
    int i;
    if (c == '.' || c == ',' || c == '!' || c == '?' || c == ')' || c == ']' || c == ':' || c == ';' || c == '%') return 1;
    for (i = 0; L[i]; i++) if (L[i] == c) return 1;
    return 0;
}
static int no_end(uint32_t c)
{
    static const uint32_t L[] = { 0x300c, 0x300e, 0xff08, 0x3010, 0x3014, 0x3008, 0x300a, 0x201c, 0x2018, 0xff5f, 0 };
    int i;
    if (c == '(' || c == '[') return 1;
    for (i = 0; L[i]; i++) if (L[i] == c) return 1;
    return 0;
}
static uint32_t u8dec(const unsigned char *p, int *len)
{
    if (p[0] < 0x80) { *len = 1; return p[0]; }
    if (p[0] < 0xe0) { *len = 2; return ((p[0] & 0x1f) << 6) | (p[1] & 0x3f); }
    if (p[0] < 0xf0) { *len = 3; return ((p[0] & 0x0f) << 12) | ((p[1] & 0x3f) << 6) | (p[2] & 0x3f); }
    *len = 4; return ((p[0] & 0x07) << 18) | ((p[1] & 0x3f) << 12) | ((p[2] & 0x3f) << 6) | (p[3] & 0x3f);
}
static int is_alnum(uint32_t c) { return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z'); }

static char *add_breaks(const char *s)
{
    sb_t b = {0};
    const unsigned char *p = (const unsigned char *)s;
    uint32_t prev = 0;
    while (*p) {
        int l; uint32_t c = u8dec(p, &l);
        if (prev) {
            int pj = prev >= 0x80, cj = c >= 0x80;
            if ((pj && (cj || is_alnum(c))) || (cj && is_alnum(prev))) {
                if (!no_start(c) && !no_end(prev)) sb_put(&b, " ", 1);
            }
        }
        sb_put(&b, (const char *)p, l);
        prev = (c == ' ' || c == '\n') ? 0 : c;
        p += l;
    }
    if (!b.p) sb_put(&b, "", 0);
    return b.p;
}

const char *tr_wrap(const char *s)
{
    cent_t *e; int found; const char *t, *r;
    if (!D || !*s) return s;
    t = tr_display(s);
    if (!has_jp(t)) return t;
    EnterCriticalSection(&g_tcs);
    e = cache_slot(1, t, &found);
    if (!found) e->v = add_breaks(t);
    r = e->v;
    LeaveCriticalSection(&g_tcs);
    return r;
}

/* ---- XML ---- */

static int attr_ok(const char *tag, size_t tl, const char *at, size_t al)
{
    char k[128];
    if (tl + al + 2 > sizeof k) return 0;
    memcpy(k, tag, tl); k[tl] = ' '; memcpy(k + tl + 1, at, al); k[tl + 1 + al] = 0;
    return dict_get(&g_attr, k) != NULL;
}

/* 原文の XML の、訳す属性の値を差し替えたものを返す（差し替えがなければ NULL）。free で解放する */
char *xml_translate_mem(const char *src, int n_, int *outlen)
{
    size_t n = (size_t)n_, i = 0, last = 0;
    int cnt = 0;
    sb_t out = {0};
    if (!D || !src || n_ <= 0) return NULL;
    while (i < n) {
        const char *tag; size_t tl;
        if (src[i] != '<') { i++; continue; }
        if (i + 4 <= n && !memcmp(src + i, "<!--", 4)) {
            const char *e = NULL; size_t j;
            for (j = i + 4; j + 3 <= n; j++) if (!memcmp(src + j, "-->", 3)) { e = src + j; break; }
            i = e ? (size_t)(e - src) + 3 : n;
            continue;
        }
        i++;
        if (i < n && (src[i] == '/' || src[i] == '?' || src[i] == '!')) continue;
        tag = src + i;
        while (i < n && !strchr(" \t\r\n/>", src[i])) i++;
        tl = (src + i) - tag;
        for (;;) {
            const char *an, *vs; size_t al, vl; char q;
            while (i < n && strchr(" \t\r\n", src[i])) i++;
            if (i >= n || src[i] == '>' || src[i] == '/') break;
            an = src + i;
            while (i < n && !strchr(" \t\r\n=/>", src[i])) i++;
            al = (src + i) - an;
            while (i < n && strchr(" \t\r\n", src[i])) i++;
            if (i >= n || src[i] != '=') { if (al == 0) i++; continue; }
            i++;
            while (i < n && strchr(" \t\r\n", src[i])) i++;
            if (i >= n || (src[i] != '"' && src[i] != '\'')) continue;
            q = src[i++]; vs = src + i;
            while (i < n && src[i] != q) i++;
            vl = (src + i) - vs;
            if (i < n) i++;
            if (vl && attr_ok(tag, tl, an, al)) {
                const char *v = dict_getn(&g_xml, vs, vl);
                if (v) {
                    sb_put(&out, src + last, vs - (src + last));
                    sb_puts(&out, v);
                    last = vs + vl - src;
                    cnt++;
                }
            }
        }
    }
    if (!cnt) { free(out.p); return NULL; }
    sb_put(&out, src + last, n - last);
    dbg("xml %d bytes: %d", n_, cnt);
    *outlen = (int)out.n;
    return out.p;
}
