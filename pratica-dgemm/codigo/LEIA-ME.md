# Código dos experimentos DGEMM

| Arquivo | O que é |
|---|---|
| `dgemm.c` | As cinco versões do livro (naive, simd, unrolled, blocked, omp), com validação de Freivalds |
| `peak.c` | Microbenchmark de pico de FLOPS e de frequência efetiva |
| `dgemm_python.py` | Versão em Python puro (seção 1.10) e NumPy/BLAS como referência |
| `build.mk` | Compilação: `make -f build.mk x86` ou `make -f build.mk arm`, com `UNROLL=`, `BLOCKSIZE=`, `MADD=muladd\|fma` |
| `experimentos.sh` | Roda uma seção de experimentos e grava CSV em `../dados` |
| `rodar_tudo.sh` | Roda todas as seções e empacota os resultados |
| `cachesim.c`, `cachesim.sh` | Simulação de cache com o Valgrind (geometria do Xeon); grava `dados/xeon/cachesim.csv` |
| `graficos.py`, `figuras_didaticas.py` | Refazem as figuras do relatório a partir dos CSVs |

## Para rodar no i5-10210U (WSL 2)

```bash
sudo apt install build-essential python3-numpy   # se ainda não tiver
cd codigo
bash rodar_tudo.sh
```

O script detecta que o i5 não tem AVX-512 e usa só AVX2. Ao final, ele mostra o
caminho de um arquivo `.tar.gz`: é esse arquivo que deve ser enviado.

Para testar uma versão isolada:

```bash
make -f build.mk x86
./bin/dgemm_avx2_u4_b32_muladd blocked 1024      # n = 1024, 5 repetições
```
