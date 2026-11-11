"""
dgemm_python.py : versao da secao 1.10 do livro (tres lacos em Python puro),
com numeros de ponto flutuante de precisao dupla (float do Python = IEEE 754 double),
e o mesmo produto feito pela biblioteca BLAS do NumPy como referencia de teto.

Uso: python3 dgemm_python.py <n> [repeticoes] [--numpy]
     repeticoes = 0 mede a propria chamada de validacao (util para n grande)
Saida CSV: isa,variant,n,threads,unroll,blocksize,madd,rep,calls,seconds,gflops,relerr
"""
import os
import random
import sys
import time


def dgemm(n, A, B, C):
    for i in range(n):
        for j in range(n):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]


def freivalds(n, A, B, C):
    x = [random.random() - 0.5 for _ in range(n)]
    bx = [sum(B[i][j] * x[j] for j in range(n)) for i in range(n)]
    abx = [sum(A[i][j] * bx[j] for j in range(n)) for i in range(n)]
    cx = [sum(C[i][j] * x[j] for j in range(n)) for i in range(n)]
    ref = max(abs(v) for v in abx)
    return max(abs(a - b) for a, b in zip(cx, abx)) / ref


def main():
    n = int(sys.argv[1])
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    random.seed(12345)
    if "--numpy" in sys.argv:
        import numpy as np
        rng = np.random.default_rng(12345)
        A = np.asfortranarray(rng.random((n, n)))
        B = np.asfortranarray(rng.random((n, n)))
        C = A @ B
        x = rng.random(n) - 0.5
        rel = np.max(np.abs(C @ x - A @ (B @ x))) / np.max(np.abs(A @ (B @ x)))
        calls = 1
        while True:
            t0 = time.perf_counter()
            for _ in range(calls):
                C += A @ B
            dt = time.perf_counter() - t0
            if dt > 0.2:
                break
            calls *= 4
        calls = max(1, int(calls * 0.4 / dt))
        threads = os.environ.get("OPENBLAS_NUM_THREADS", "default")
        for r in range(1, reps + 1):
            t0 = time.perf_counter()
            for _ in range(calls):
                C += A @ B
            dt = time.perf_counter() - t0
            g = 2.0 * n ** 3 * calls / dt * 1e-9
            print(f"blas,numpy,{n},{threads},0,0,blas,{r},{calls},{dt:.6f},{g:.4f},{rel:.2e}")
        return
    A = [[random.random() for _ in range(n)] for _ in range(n)]
    B = [[random.random() for _ in range(n)] for _ in range(n)]
    C = [[0.0] * n for _ in range(n)]
    t0 = time.perf_counter()
    dgemm(n, A, B, C)
    dt = time.perf_counter() - t0
    rel = freivalds(n, A, B, C)
    if reps == 0:
        # n grande: mede a propria chamada de validacao (uma execucao so)
        g = 2.0 * n ** 3 / dt * 1e-9
        print(f"python,python,{n},1,0,0,-,1,1,{dt:.6f},{g:.4f},{rel:.2e}")
        return
    for r in range(1, reps + 1):
        C = [[0.0] * n for _ in range(n)]
        t0 = time.perf_counter()
        dgemm(n, A, B, C)
        dt = time.perf_counter() - t0
        g = 2.0 * n ** 3 / dt * 1e-9
        print(f"python,python,{n},1,0,0,-,{r},1,{dt:.6f},{g:.4f},{rel:.2e}")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
