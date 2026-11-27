#pragma once
#include <windows.h>

/* text.c */
int tr_init(const void *data, DWORD len);
const char *tr_display(const char *s);   /* 表示する文字列を訳す（訳がなければ s をそのまま返す） */
const char *tr_wrap(const char *s);      /* 訳して、日本語の文字の間に改行してよい位置（半角スペース）を入れる */
const char *tr_measure(const char *s);   /* 幅を測るとき（未訳のログを出さない） */
char *xml_translate_mem(const char *src, int n, int *outlen);  /* XML の表示用の属性を訳す（なければ NULL） */
extern char g_tmpdir[];

void dbg_init(void);
#ifdef DDJP_TEST
void dbg(const char *fmt, ...);
#else
#define dbg(...) ((void)0)
#endif
