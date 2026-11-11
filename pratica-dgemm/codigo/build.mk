# Compila as variantes usadas nos experimentos.
#   make -f build.mk x86   -> binarios AVX-512 e AVX2 (Intel)
#   make -f build.mk arm   -> binarios NEON (Apple Silicon / ARM64)
# Parametros: UNROLL, BLOCKSIZE, MADD (muladd = como no livro, fma = FMA explicita),
#             PAD (doubles extras por coluna; 0 = como no livro)
CC      ?= gcc
CFLAGS  ?= -O3 -fopenmp -Wall
UNROLL  ?= 4
BLOCKSIZE ?= 32
MADD    ?= muladd
PAD     ?= 0
# -ffp-contract=off impede o GCC de fundir mul+add em FMA, mantendo o codigo do livro
CONTRACT = $(if $(filter fma,$(MADD)),-DUSE_FMA,-ffp-contract=off)
SUF      = u$(UNROLL)_b$(BLOCKSIZE)_$(MADD)_p$(PAD)

x86: bin/dgemm_avx512_$(SUF) bin/dgemm_avx2_$(SUF) bin/peak_avx512 bin/peak_avx2
arm: bin/dgemm_neon_$(SUF) bin/peak_neon

bin/dgemm_avx512_$(SUF): dgemm.c | bin
	$(CC) $(CFLAGS) -march=skylake-avx512 -mprefer-vector-width=512 -DISA_AVX512 \
	  -DUNROLL=$(UNROLL) -DBLOCKSIZE=$(BLOCKSIZE) -DPAD=$(PAD) $(CONTRACT) -o $@ $< -lm
bin/dgemm_avx2_$(SUF): dgemm.c | bin
	$(CC) $(CFLAGS) -march=haswell -DISA_AVX2 \
	  -DUNROLL=$(UNROLL) -DBLOCKSIZE=$(BLOCKSIZE) -DPAD=$(PAD) $(CONTRACT) -o $@ $< -lm
bin/dgemm_neon_$(SUF): dgemm.c | bin
	$(CC) $(CFLAGS) -mcpu=native -DISA_NEON \
	  -DUNROLL=$(UNROLL) -DBLOCKSIZE=$(BLOCKSIZE) -DPAD=$(PAD) $(CONTRACT) -o $@ $< -lm

bin/peak_avx512: peak.c | bin
	$(CC) $(CFLAGS) -march=skylake-avx512 -ffp-contract=off -DISA_AVX512 -o $@ $<
bin/peak_avx2: peak.c | bin
	$(CC) $(CFLAGS) -march=haswell -ffp-contract=off -DISA_AVX2 -o $@ $<
bin/peak_neon: peak.c | bin
	$(CC) $(CFLAGS) -mcpu=native -ffp-contract=off -DISA_NEON -o $@ $<

bin:
	mkdir -p bin

clean:
	rm -rf bin
.PHONY: x86 arm clean
