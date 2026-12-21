/* ПР 10: общие функции замера времени для заданий №1 и №2. */
#ifndef BENCH_COMMON_H
#define BENCH_COMMON_H
#include <stdlib.h>
#include <sys/time.h>

typedef unsigned long (*strfn_t)(const char *in, char *out);

static double wall_sec(void)
{
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec * 1e-6;
}

static int cmp_dbl(const void *a, const void *b)
{
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

/* Медиана массива из n замеров (массив сортируется на месте). */
static double median(double *t, int n)
{
    qsort(t, n, sizeof(double), cmp_dbl);
    return (n % 2) ? t[n / 2] : 0.5 * (t[n / 2 - 1] + t[n / 2]);
}

/* Одно измерение: iters вызовов fn, результат в секундах. */
static double time_once(strfn_t fn, const char *in, char *out, long iters)
{
    volatile unsigned long sink = 0;
    double t0 = wall_sec();
    for (long k = 0; k < iters; k++)
        sink += fn(in, out);
    return wall_sec() - t0;
}
#endif
