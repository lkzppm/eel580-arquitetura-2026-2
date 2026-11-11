/*
 * cachesim.c : chama um nucleo de dgemm.c uma unica vez, para simulacao de cache
 * com o cachegrind do Valgrind (as VMs usadas nao expoem contadores de hardware).
 *
 *   gcc -O3 -fopenmp -march=skylake-avx512 -DISA_AVX512 -ffp-contract=off -DPAD=0 \
 *       cachesim.c -o cachesim -lm
 *   valgrind --tool=cachegrind --cache-sim=yes --D1=32768,8,64 --LL=1048576,16,64 \
 *       --toggle-collect=dgemm_unrolled ./cachesim unrolled 512
 *
 * --D1 reproduz a L1 de dados do Xeon (32 KiB, 8 vias, linhas de 64 B) e --LL a L2
 * (1 MiB, 16 vias). Com --toggle-collect, so o nucleo e contado, sem a inicializacao.
 */
#define main dgemm_main
#include "dgemm.c"
#undef main

int main(int argc, char **argv)
{
    if (argc < 3) { fprintf(stderr, "uso: %s <variante> <n>\n", argv[0]); return 2; }
    size_t n = strtoull(argv[2], NULL, 10), ld = n + PAD;
    kernel f = !strcmp(argv[1], "simd") ? dgemm_simd
             : !strcmp(argv[1], "unrolled") ? dgemm_unrolled
             : !strcmp(argv[1], "blocked") ? dgemm_blocked : dgemm_naive;
    double *A = alloc(ld * n), *B = alloc(ld * n), *C = alloc(ld * n);
    for (size_t i = 0; i < ld * n; i++) { A[i] = 1.0 / (i % 7 + 1); B[i] = 0.5; C[i] = 0.0; }
    f(n, ld, A, B, C);
    printf("%s n=%zu pad=%d C[0]=%g\n", argv[1], n, PAD, C[0]);
    free(A); free(B); free(C);
    return 0;
}
