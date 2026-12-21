/*
 * ПР 10, задание №2. Сравнение C-функции my_replpunct с тремя
 * реализациями на ассемблере (punct_branch, punct_nobranch, punct_table):
 *  1) результат на строке варианта "Hello, RISC-V!";
 *  2) проверка на всех однобайтовых строках c = 1..255 против эталона
 *     ispunct(c) ? '.' : c (функция из <ctype.h>, локаль "C");
 *  3) время: runs замеров по iters вызовов, в таблице медиана.
 *
 * Запуск: qemu-riscv64 ./replpunct_bench [iters] [runs]
 */
#include <ctype.h>
#include <stdio.h>
#include <string.h>
#include "bench_common.h"

extern int my_replpunct(const char *, char *);
extern unsigned long punct_branch(const char *, char *);
extern unsigned long punct_nobranch(const char *, char *);
extern unsigned long punct_table(const char *, char *);

static unsigned long c_version(const char *in, char *out)
{
    return (unsigned long)my_replpunct(in, out);
}

#define MAXRUNS 32

int main(int argc, char **argv)
{
    long iters = argc > 1 ? atol(argv[1]) : 3000000;
    int runs = argc > 2 ? atoi(argv[2]) : 7;
    if (runs > MAXRUNS) runs = MAXRUNS;

    const char *in = "Hello, RISC-V!";
    char out[64];
    struct { const char *name; strfn_t fn; } v[] = {
        { "my_replpunct (C -O2)", c_version },
        { "punct_branch (asm)",   punct_branch },
        { "punct_nobranch (asm)", punct_nobranch },
        { "punct_table (asm)",    punct_table },
    };
    const int nv = sizeof v / sizeof v[0];

    printf("in: \"%s\"\n", in);
    for (int i = 0; i < nv; i++) {
        memset(out, 0, sizeof out);
        unsigned long n = v[i].fn(in, out);
        printf("  %-22s -> \"%s\"  len=%lu\n", v[i].name, out, n);
    }

    printf("\nпроверка по ispunct() на байтах 1..255:\n");
    for (int i = 0; i < nv; i++) {
        int ok = 0, npunct = 0;
        for (int c = 1; c < 256; c++) {
            char s[2] = { (char)c, 0 }, r[2] = { 0x55, 0x55 };
            int exp = ispunct(c) ? '.' : c;
            npunct += ispunct(c) != 0;
            v[i].fn(s, r);
            ok += ((unsigned char)r[0] == exp && r[1] == 0);
        }
        printf("  %-22s %d/255 совпадений (знаков препинания: %d)\n",
               v[i].name, ok, npunct);
    }

    printf("\nвызовов в замере: %ld, замеров: %d\n", iters, runs);
    printf("реализация               мин, с  медиана, с  макс, с  нс/вызов\n");
    double t[MAXRUNS];
    for (int i = 0; i < nv; i++) {
        for (int r = 0; r < runs; r++)
            t[r] = time_once(v[i].fn, in, out, iters);
        double m = median(t, runs);
        printf("%-22s %8.4f %10.4f %8.4f %9.1f\n", v[i].name,
               t[0], m, t[runs - 1], m / iters * 1e9);
    }
    return 0;
}
