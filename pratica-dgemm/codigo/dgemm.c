/*
 * dgemm.c : versões do DGEMM das seções "Going Faster" de
 * Patterson & Hennessy, Computer Organization and Design RISC-V Edition, 2a ed.
 *
 *   naive     : Fig. 2.xx (secao 2.21), tres lacos, column-major
 *   simd      : secao 3.8, paralelismo de subpalavra (um registrador vetorial)
 *   unrolled  : secao 4.13, UNROLL registradores vetoriais independentes (ILP)
 *   blocked   : secao 5.15, blocos de BLOCKSIZE x BLOCKSIZE (cache blocking)
 *   omp       : secao 6.13, blocked + "#pragma omp parallel for" no laco externo
 *
 * Todas calculam C = C + A*B com matrizes n x n em column-major, como no livro.
 * O conjunto de instrucoes e escolhido na compilacao:
 *   -DISA_AVX512  (8 doubles por registrador, como no livro)
 *   -DISA_AVX2    (4 doubles, o que o i5-10210U suporta)
 *   -DISA_NEON    (2 doubles, ARM/Apple Silicon)
 * -DUSE_FMA troca "add(mul)" do livro pela instrucao FMA explicita.
 *
 * -DPAD=p separa o tamanho n da dimensao principal ld = n + p (padrao: 0, como no livro).
 *
 * Uso: ./dgemm <variante> <n> [repeticoes=5] [tempo_min_s=0.4]
 * Saida: uma linha CSV por repeticao (cabecalho com --header).
 */
#define _GNU_SOURCE
#include <math.h>
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifndef UNROLL
#define UNROLL 4
#endif
#ifndef BLOCKSIZE
#define BLOCKSIZE 32
#endif
/* PAD: doubles extras por coluna (dimensao principal ld = n + PAD).
 * PAD = 0 reproduz o livro; PAD = 8 quebra o alinhamento de potencia de 2. */
#ifndef PAD
#define PAD 0
#endif

#if defined(ISA_AVX512)
#include <immintrin.h>
#define ISA_NAME "avx512"
typedef __m512d vec;
#define VLEN 8
#define VLOAD(p) _mm512_load_pd(p)
#define VSTORE(p, v) _mm512_store_pd((p), (v))
#define VBCAST(p) _mm512_set1_pd(*(p))
#define VMULADD(c, a, b) _mm512_add_pd((c), _mm512_mul_pd((a), (b)))
#define VFMA(c, a, b) _mm512_fmadd_pd((a), (b), (c))
#elif defined(ISA_AVX2)
#include <immintrin.h>
#define ISA_NAME "avx2"
typedef __m256d vec;
#define VLEN 4
#define VLOAD(p) _mm256_load_pd(p)
#define VSTORE(p, v) _mm256_store_pd((p), (v))
#define VBCAST(p) _mm256_broadcast_sd(p)
#define VMULADD(c, a, b) _mm256_add_pd((c), _mm256_mul_pd((a), (b)))
#define VFMA(c, a, b) _mm256_fmadd_pd((a), (b), (c))
#elif defined(ISA_NEON)
#include <arm_neon.h>
#define ISA_NAME "neon"
typedef float64x2_t vec;
#define VLEN 2
#define VLOAD(p) vld1q_f64(p)
#define VSTORE(p, v) vst1q_f64((p), (v))
#define VBCAST(p) vld1q_dup_f64(p)
#define VMULADD(c, a, b) vaddq_f64((c), vmulq_f64((a), (b)))
#define VFMA(c, a, b) vfmaq_f64((c), (a), (b))
#else
#error "defina ISA_AVX512, ISA_AVX2 ou ISA_NEON"
#endif

#ifdef USE_FMA
#define MADD VFMA
#define FMA_NAME "fma"
#else
#define MADD VMULADD
#define FMA_NAME "muladd"
#endif

#define STEP (UNROLL * VLEN)

/* 2.21: versao direta em C */
static void dgemm_naive(size_t n, size_t ld, const double *A, const double *B, double *C)
{
    for (size_t i = 0; i < n; ++i)
        for (size_t j = 0; j < n; ++j) {
            double cij = C[i + j * ld];
            for (size_t k = 0; k < n; k++)
                cij += A[i + k * ld] * B[k + j * ld];
            C[i + j * ld] = cij;
        }
}

/* 3.8: um registrador vetorial calcula VLEN elementos de C por vez */
static void dgemm_simd(size_t n, size_t ld, const double *A, const double *B, double *C)
{
    for (size_t i = 0; i < n; i += VLEN)
        for (size_t j = 0; j < n; ++j) {
            vec c0 = VLOAD(C + i + j * ld);
            for (size_t k = 0; k < n; k++)
                c0 = MADD(c0, VLOAD(A + i + k * ld), VBCAST(B + k + j * ld));
            VSTORE(C + i + j * ld, c0);
        }
}

/* 4.13: UNROLL acumuladores independentes expoem paralelismo de instrucao */
static void dgemm_unrolled(size_t n, size_t ld, const double *A, const double *B, double *C)
{
    for (size_t i = 0; i < n; i += STEP)
        for (size_t j = 0; j < n; ++j) {
            vec c[UNROLL];
#pragma GCC unroll 16
            for (int r = 0; r < UNROLL; r++)
                c[r] = VLOAD(C + i + r * VLEN + j * ld);
            for (size_t k = 0; k < n; k++) {
                vec b = VBCAST(B + k + j * ld);
#pragma GCC unroll 16
                for (int r = 0; r < UNROLL; r++)
                    c[r] = MADD(c[r], VLOAD(A + ld * k + r * VLEN + i), b);
            }
#pragma GCC unroll 16
            for (int r = 0; r < UNROLL; r++)
                VSTORE(C + i + r * VLEN + j * ld, c[r]);
        }
}

/* 5.15: o mesmo nucleo aplicado a submatrizes BLOCKSIZE x BLOCKSIZE */
static inline void do_block(size_t ld, size_t si, size_t sj, size_t sk,
                            const double *A, const double *B, double *C)
{
    for (size_t i = si; i < si + BLOCKSIZE; i += STEP)
        for (size_t j = sj; j < sj + BLOCKSIZE; j++) {
            vec c[UNROLL];
#pragma GCC unroll 16
            for (int r = 0; r < UNROLL; r++)
                c[r] = VLOAD(C + i + r * VLEN + j * ld);
            for (size_t k = sk; k < sk + BLOCKSIZE; k++) {
                vec b = VBCAST(B + k + j * ld);
#pragma GCC unroll 16
                for (int r = 0; r < UNROLL; r++)
                    c[r] = MADD(c[r], VLOAD(A + ld * k + r * VLEN + i), b);
            }
#pragma GCC unroll 16
            for (int r = 0; r < UNROLL; r++)
                VSTORE(C + i + r * VLEN + j * ld, c[r]);
        }
}

static void dgemm_blocked(size_t n, size_t ld, const double *A, const double *B, double *C)
{
    for (size_t sj = 0; sj < n; sj += BLOCKSIZE)
        for (size_t si = 0; si < n; si += BLOCKSIZE)
            for (size_t sk = 0; sk < n; sk += BLOCKSIZE)
                do_block(ld, si, sj, sk, A, B, C);
}

/* 6.13: uma unica linha a mais; cada thread recebe faixas de colunas sj de C */
static void dgemm_omp(size_t n, size_t ld, const double *A, const double *B, double *C)
{
#pragma omp parallel for
    for (size_t sj = 0; sj < n; sj += BLOCKSIZE)
        for (size_t si = 0; si < n; si += BLOCKSIZE)
            for (size_t sk = 0; sk < n; sk += BLOCKSIZE)
                do_block(ld, si, sj, sk, A, B, C);
}

typedef void (*kernel)(size_t, size_t, const double *, const double *, double *);

static double now(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + (double)t.tv_nsec * 1e-9;
}

static double *alloc(size_t count)
{
    void *p = NULL;
    if (posix_memalign(&p, 64, count * sizeof(double)) != 0) return NULL;
    return p;
}

/* Verificacao de Freivalds: compara C*x com A*(B*x) em O(n^2).
 * Uma matriz C errada passa com probabilidade desprezivel para x aleatorio. */
static double freivalds(size_t n, size_t ld, const double *A, const double *B, const double *C)
{
    double *x = alloc(n), *bx = alloc(n), *abx = alloc(n), *cx = alloc(n);
    for (size_t i = 0; i < n; i++) x[i] = (double)rand() / RAND_MAX - 0.5;
    memset(bx, 0, n * sizeof(double));
    memset(abx, 0, n * sizeof(double));
    memset(cx, 0, n * sizeof(double));
    for (size_t j = 0; j < n; j++)
        for (size_t i = 0; i < n; i++) bx[i] += B[i + j * ld] * x[j];
    for (size_t j = 0; j < n; j++)
        for (size_t i = 0; i < n; i++) {
            abx[i] += A[i + j * ld] * bx[j];
            cx[i] += C[i + j * ld] * x[j];
        }
    double err = 0.0, ref = 0.0;
    for (size_t i = 0; i < n; i++) {
        err = fmax(err, fabs(cx[i] - abx[i]));
        ref = fmax(ref, fabs(abx[i]));
    }
    free(x); free(bx); free(abx); free(cx);
    return err / (ref > 0 ? ref : 1.0);
}

int main(int argc, char **argv)
{
    if (argc > 1 && strcmp(argv[1], "--header") == 0) {
        puts("isa,variant,n,threads,unroll,blocksize,madd,rep,calls,seconds,gflops,relerr,pad");
        return 0;
    }
    if (argc < 3) {
        fprintf(stderr, "uso: %s <naive|simd|unrolled|blocked|omp> <n> [reps] [tmin]\n", argv[0]);
        return 2;
    }
    const char *name = argv[1];
    size_t n = strtoull(argv[2], NULL, 10);
    int reps = argc > 3 ? atoi(argv[3]) : 5;
    double tmin = argc > 4 ? atof(argv[4]) : 0.4;
    int selftest = getenv("DGEMM_SELFTEST") != NULL;

    kernel f = NULL;
    if (!strcmp(name, "naive")) f = dgemm_naive;
    else if (!strcmp(name, "simd")) f = dgemm_simd;
    else if (!strcmp(name, "unrolled")) f = dgemm_unrolled;
    else if (!strcmp(name, "blocked")) f = dgemm_blocked;
    else if (!strcmp(name, "omp")) f = dgemm_omp;
    if (!f) { fprintf(stderr, "variante desconhecida: %s\n", name); return 2; }

    size_t mult = BLOCKSIZE > STEP ? BLOCKSIZE : STEP;
    if (n == 0 || n % mult != 0 || (BLOCKSIZE % STEP) != 0) {
        fprintf(stderr, "n deve ser multiplo de %zu e BLOCKSIZE multiplo de %d\n", mult, STEP);
        return 2;
    }

    size_t ld = n + PAD;
    double *A = alloc(ld * n), *B = alloc(ld * n), *C = alloc(ld * n);
    if (!A || !B || !C) { fprintf(stderr, "sem memoria\n"); return 1; }
    srand(12345);
    for (size_t i = 0; i < ld * n; i++) {
        A[i] = (double)rand() / RAND_MAX;
        B[i] = (double)rand() / RAND_MAX;
    }

    /* validacao com C zerado */
    memset(C, 0, ld * n * sizeof(double));
    f(n, ld, A, B, C);
    if (selftest) C[(n / 2) * ld + n / 3] += 1e-3; /* erro proposital: deve ser detectado */
    double relerr = freivalds(n, ld, A, B, C);
    if (!(relerr < 1e-10)) {
        fprintf(stderr, "FALHA na validacao de %s n=%zu: erro relativo %.3e\n", name, n, relerr);
        return 1;
    }

    /* calibracao: quantas chamadas cabem em tmin segundos */
    long calls = 1;
    for (;;) {
        double t0 = now();
        for (long c = 0; c < calls; c++) f(n, ld, A, B, C);
        double dt = now() - t0;
        if (dt >= tmin * 0.5 || calls > (1L << 30)) {
            if (dt < tmin) calls = (long)ceil(calls * tmin / (dt > 1e-9 ? dt : 1e-9));
            break;
        }
        calls *= 4;
    }

    int threads = (f == dgemm_omp) ? omp_get_max_threads() : 1;
    for (int r = 1; r <= reps; r++) {
        double t0 = now();
        for (long c = 0; c < calls; c++) f(n, ld, A, B, C);
        double dt = now() - t0;
        double gflops = 2.0 * (double)n * n * n * calls / dt * 1e-9;
        printf("%s,%s,%zu,%d,%d,%d,%s,%d,%ld,%.6f,%.4f,%.2e,%d\n", ISA_NAME, name, n, threads,
               UNROLL, BLOCKSIZE, FMA_NAME, r, calls, dt, gflops, relerr, PAD);
        fflush(stdout);
    }
    volatile double sink = C[0];
    (void)sink;
    free(A); free(B); free(C);
    return 0;
}
