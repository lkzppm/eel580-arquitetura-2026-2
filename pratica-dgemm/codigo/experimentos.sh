#!/usr/bin/env bash
# experimentos.sh : roda os experimentos do relatorio e grava CSVs em $OUT.
#   ./experimentos.sh <secao> [<secao> ...]
# Secoes: progressao vetor unroll bloco fma threads padding unroll_pad bloco_pad python numpy peak
# Detecta a arquitetura: x86_64 usa AVX-512 e AVX2; aarch64 usa NEON.
set -u
cd "$(dirname "$0")"
OUT=${OUT:-../dados}
mkdir -p "$OUT"
REPS=${REPS:-5}
TMIN=${TMIN:-0.3}
NPROC=$(nproc)
ARCH=$(uname -m)
if [ "$ARCH" = "x86_64" ]; then
  TGT=x86
  if grep -q avx512f /proc/cpuinfo; then MAIN=avx512; ISAS="avx512 avx2"; else MAIN=avx2; ISAS="avx2"; fi
else MAIN=neon; ISAS="neon"; TGT=arm; fi
SIZES=${SIZES:-"32 64 128 256 384 448 480 512 544 576 768 960 992 1024 1056 1088 1536 2048"}

build() { make -s -f build.mk $TGT UNROLL=$1 BLOCKSIZE=$2 MADD=$3 PAD=${4:-0} >/dev/null; }
bin() { echo "bin/dgemm_${1}_u${2}_b${3}_${4}_p${5:-0}"; }
hdr() { [ -s "$1" ] || bin/dgemm_${MAIN}_u4_b32_muladd_p0 --header > "$1"; }
run() { # arquivo isa variante n unroll bloco madd [threads] [pad]
  local f=$1 isa=$2 v=$3 n=$4 u=$5 b=$6 m=$7 t=${8:-$NPROC} p=${9:-0}
  OMP_NUM_THREADS=$t OMP_PROC_BIND=close "$(bin $isa $u $b $m $p)" "$v" "$n" "$REPS" "$TMIN" >> "$f" 2>> "$OUT/erros.log" || true
}
build 4 32 muladd

for s in "$@"; do case $s in
progressao) # secoes 2.21 a 6.13 do livro, todas as dimensoes
  f=$OUT/progressao.csv; hdr $f
  for n in $SIZES; do
    [ "$n" -le 1088 ] && run $f $MAIN naive $n 4 32 muladd
    for v in simd unrolled blocked omp; do run $f $MAIN $v $n 4 32 muladd; done
  done ;;
vetor) # largura do vetor: AVX2 (4 doubles) contra AVX-512 (8 doubles)
  f=$OUT/vetor.csv; hdr $f
  for isa in $ISAS; do for n in 128 256 512 960 1024 2048; do
    for v in simd unrolled blocked; do run $f $isa $v $n 4 32 muladd; done
  done; done ;;
unroll) # quantos acumuladores independentes
  f=$OUT/unroll.csv; hdr $f
  for isa in $ISAS; do for u in 1 2 4 8 16; do build $u 128 muladd
    for n in 512 1024 2048; do run $f $isa unrolled $n $u 128 muladd; done
  done; done ;;
bloco) # tamanho do bloco de cache
  f=$OUT/bloco.csv; hdr $f
  for b in 32 64 128 256; do build 4 $b muladd
    for n in 512 1024 2048; do run $f $MAIN blocked $n 4 $b muladd; done
  done ;;
fma) # add(mul) do livro contra FMA
  f=$OUT/fma.csv; hdr $f; build 4 32 fma
  for isa in $ISAS; do for m in muladd fma; do for n in 256 1024 2048; do
    for v in simd unrolled blocked omp; do run $f $isa $v $n 4 32 $m; done
  done; done; done ;;
threads) # escalabilidade forte do OpenMP
  f=$OUT/threads.csv; hdr $f
  for t in 1 2 3 4 6 8; do for n in 64 128 256 512 1024 2048; do
    run $f $MAIN omp $n 4 32 muladd $t
  done; done ;;
python) # secao 1.10, tres lacos em Python puro
  f=$OUT/python.csv; hdr $f
  python3 dgemm_python.py 64 3 >> $f; python3 dgemm_python.py 128 3 >> $f
  python3 dgemm_python.py 256 2 >> $f; python3 dgemm_python.py 512 1 >> $f ;;
numpy) # biblioteca BLAS otimizada, como teto de referencia
  f=$OUT/numpy.csv; hdr $f
  for t in 1 $NPROC; do for n in 128 256 512 1024 2048; do
    OPENBLAS_NUM_THREADS=$t OMP_NUM_THREADS=$t python3 dgemm_python.py $n $REPS --numpy >> $f
  done; done ;;
padding) # dimensao principal ld = n + 8: remove o conflito de conjunto das potencias de 2?
  f=$OUT/padding.csv; hdr $f; build 4 32 muladd 8
  for p in 0 8; do for n in 448 480 512 544 576 992 1024 1056 2048; do
    for v in simd unrolled blocked; do run $f $MAIN $v $n 4 32 muladd 1 $p; done
  done; done ;;
unroll_pad) # varredura de UNROLL sem o efeito de conflito (PAD = 8)
  f=$OUT/unroll_pad.csv; hdr $f
  for isa in $ISAS; do for u in 1 2 4 8 16; do build $u 128 muladd 8
    for n in 1024 2048; do run $f $isa unrolled $n $u 128 muladd 1 8; run $f $isa blocked $n $u 128 muladd 1 8; done
  done; done ;;
bloco_pad) # varredura de BLOCKSIZE sem o efeito de conflito (PAD = 8)
  f=$OUT/bloco_pad.csv; hdr $f
  for b in 32 64 128 256; do build 4 $b muladd 8
    for n in 1024 2048; do run $f $MAIN blocked $n 4 $b muladd 1 8; done
  done ;;
peak) # pico de FLOPS e frequencia efetiva
  for isa in $ISAS; do OMP_NUM_THREADS=$NPROC bin/peak_$isa 20000000 > $OUT/peak_$isa.csv; done ;;
*) echo "secao desconhecida: $s" ;;
esac; done
