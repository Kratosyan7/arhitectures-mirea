/*
 * ПР 10, задание №1. Три версии перевода строки в верхний регистр
 * (toupper1/2/3 из листингов 10.1-10.7) вызываются в одном цикле, время
 * измеряется через gettimeofday. Каждая версия запускается runs раз по
 * iters вызовов, в таблицу выводится медиана (программа работает под
 * qemu-riscv64 на общей машине, медиана сглаживает случайные помехи).
 *
 * Запуск: qemu-riscv64 ./bench_upper [iters] [runs]
 */
#include <stdio.h>
#include <string.h>
#include "bench_common.h"

extern unsigned long toupper1(const char *, char *);
extern unsigned long toupper2(const char *, char *);
extern unsigned long toupper3(const char *, char *);

#define MAXRUNS 32

int main(int argc, char **argv)
{
    long iters = argc > 1 ? atol(argv[1]) : 2000000;
    int runs = argc > 2 ? atoi(argv[2]) : 7;
    if (runs > MAXRUNS) runs = MAXRUNS;

    /* только буквы, чтобы toupper3 (маска 0xDF) тоже давала верный ответ */
    const char *in = "ProninRiscVassemblerUppercaseTimingTestString";
    char out[128];
    struct { const char *name; strfn_t fn; } v[] = {
        { "toupper1: bgt+blt",  toupper1 },
        { "toupper2: one bltu", toupper2 },
        { "toupper3: andi 0xDF", toupper3 },
    };
    const int nv = sizeof v / sizeof v[0];
    double t[MAXRUNS], med[3];

    printf("строка (%zu симв.): %s\n", strlen(in), in);
    for (int i = 0; i < nv; i++) {
        memset(out, 0, sizeof out);
        unsigned long n = v[i].fn(in, out);
        printf("  %-20s -> %s (len=%lu)\n", v[i].name, out, n);
    }
    printf("вызовов в замере: %ld, замеров: %d\n\n", iters, runs);
    printf("версия                 мин, с  медиана, с  макс, с  нс/вызов\n");
    for (int i = 0; i < nv; i++) {
        for (int r = 0; r < runs; r++)
            t[r] = time_once(v[i].fn, in, out, iters);
        med[i] = median(t, runs);
        printf("%-20s %8.4f %10.4f %8.4f %9.1f\n", v[i].name,
               t[0], med[i], t[runs - 1], med[i] / iters * 1e9);
    }
    printf("\nотносительно toupper1: toupper2 = %.2f, toupper3 = %.2f\n",
           med[1] / med[0], med[2] / med[0]);
    return 0;
}
