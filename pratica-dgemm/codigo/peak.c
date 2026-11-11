/*
 * peak.c : mede o desempenho de pico de ponto flutuante e a frequencia efetiva.
 *
 *  freq : cadeia de somas inteiras dependentes (1 ciclo cada) -> GHz efetivo
 *  peak : NACC acumuladores vetoriais independentes, so FMA ou so mul+add
 *         -> GFLOPS maximos por nucleo (e com OpenMP, por chip)
 *
 * Compilar com o mesmo -DISA_* de dgemm.c. Saida CSV.
 */
#define _GNU_SOURCE
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#if defined(ISA_AVX512)
#include <immintrin.h>
#define ISA_NAME "avx512"
typedef __m512d vec;
#define VLEN 8
#define NACC 24
#define VSET(x) _mm512_set1_pd(x)
#define VFMA(c, a, b) _mm512_fmadd_pd((a), (b), (c))
#define VMUL(a, b) _mm512_mul_pd((a), (b))
#define VADD(a, b) _mm512_add_pd((a), (b))
#define VSUM(v) _mm512_reduce_add_pd(v)
#elif defined(ISA_AVX2)
#include <immintrin.h>
#define ISA_NAME "avx2"
typedef __m256d vec;
#define VLEN 4
#define NACC 12
#define VSET(x) _mm256_set1_pd(x)
#define VFMA(c, a, b) _mm256_fmadd_pd((a), (b), (c))
#define VMUL(a, b) _mm256_mul_pd((a), (b))
#define VADD(a, b) _mm256_add_pd((a), (b))
static double VSUM(__m256d v) { double t[4]; _mm256_storeu_pd(t, v); return t[0] + t[1] + t[2] + t[3]; }
#elif defined(ISA_NEON)
#include <arm_neon.h>
#define ISA_NAME "neon"
typedef float64x2_t vec;
#define VLEN 2
#define NACC 24
#define VSET(x) vdupq_n_f64(x)
#define VFMA(c, a, b) vfmaq_f64((c), (a), (b))
#define VMUL(a, b) vmulq_f64((a), (b))
#define VADD(a, b) vaddq_f64((a), (b))
#define VSUM(v) vaddvq_f64(v)
#endif

static double now(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + (double)t.tv_nsec * 1e-9;
}

static double freq_ghz(void)
{
    const long iters = 50000000;
    long x = 0;
    double t0 = now();
    for (long i = 0; i < iters; i++) {
#if defined(ISA_NEON)
        __asm__ volatile(".rept 20\n\tadd %0, %0, #1\n\t.endr" : "+r"(x));
#else
        __asm__ volatile(".rept 20\n\taddq $1, %0\n\t.endr" : "+r"(x));
#endif
    }
    double dt = now() - t0;
    return (double)iters * 20.0 / dt * 1e-9;
}

/* retorna GFLOPS de uma thread; fma=1 usa FMA, fma=0 usa mul seguido de add */
static double peak_thread(int fma, long iters, double *sink)
{
    vec acc[NACC];
    vec a = VSET(0.999999999), b = VSET(1e-9);
    for (int r = 0; r < NACC; r++) acc[r] = VSET(1.0 + r * 1e-3);
    double t0 = now();
    if (fma) {
        for (long i = 0; i < iters; i++)
#pragma GCC unroll 32
            for (int r = 0; r < NACC; r++) acc[r] = VFMA(acc[r], a, b);
    } else {
        for (long i = 0; i < iters; i++)
#pragma GCC unroll 32
            for (int r = 0; r < NACC; r++) acc[r] = VADD(VMUL(acc[r], a), b);
    }
    double dt = now() - t0;
    double s = 0;
    for (int r = 0; r < NACC; r++) s += VSUM(acc[r]);
    *sink += s;
    return 2.0 * VLEN * NACC * (double)iters / dt * 1e-9;
}

int main(int argc, char **argv)
{
    long iters = argc > 1 ? atol(argv[1]) : 20000000;
    double sink = 0;
    printf("isa,medida,threads,valor\n");
    for (int k = 0; k < 3; k++) printf("%s,freq_ghz,1,%.3f\n", ISA_NAME, freq_ghz());
    for (int fma = 1; fma >= 0; fma--)
        for (int k = 0; k < 3; k++)
            printf("%s,%s,1,%.3f\n", ISA_NAME, fma ? "peak_fma" : "peak_muladd",
                   peak_thread(fma, iters, &sink));
    int T = omp_get_max_threads();
    for (int k = 0; k < 3; k++) {
        double tot = 0;
#pragma omp parallel reduction(+ : tot)
        {
            double s = 0;
            tot += peak_thread(1, iters, &s);
            if (s == 12345.0) printf("x");
        }
        printf("%s,peak_fma,%d,%.3f\n", ISA_NAME, T, tot);
    }
    if (sink == 12345.0) printf("x");
    return 0;
}
