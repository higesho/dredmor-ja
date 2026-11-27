/* 訳表だけを試すプログラム（配らない）: trtest.exe <データ> < 英文の行 → 訳を出す */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "ddjp.h"

int main(int argc, char **argv)
{
    FILE *f; long n; char *d, line[4096];
    if (argc < 2 || !(f = fopen(argv[1], "rb"))) return 1;
    fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET);
    d = (char *)malloc(n); fread(d, 1, n, f); fclose(f);
    if (!tr_init(d, (DWORD)n)) return 2;
    SetConsoleOutputCP(65001);
    while (fgets(line, sizeof line, stdin)) {
        size_t L = strlen(line);
        while (L && (line[L - 1] == '\n' || line[L - 1] == '\r')) line[--L] = 0;
        printf("%s\t=> %s\n", line, tr_display(line));
    }
    return 0;
}
