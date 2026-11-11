#!/usr/bin/env bash
# cachesim.sh : simula a L1 de dados do Xeon (32 KiB, 8 vias, 64 B) e a L2 (1 MiB, 16 vias)
# com o callgrind do Valgrind, contando so o nucleo, e grava ../dados/xeon/cachesim.csv.
# Usa AVX2 porque o Valgrind nao executa AVX-512; o conflito depende so dos enderecos.
set -u
cd "$(dirname "$0")"
OUT=${OUT:-../dados/xeon}
mkdir -p "$OUT" bin
for P in 0 8; do
  gcc -O3 -march=haswell -DISA_AVX2 -ffp-contract=off -DPAD=$P -fopenmp cachesim.c -o bin/cachesim_p$P -lm
done
f=$OUT/cachesim.csv
echo "variant,n,pad,data_reads,data_writes,d1_read_misses,d1_write_misses,l2_read_misses" > "$f"
for v in unrolled blocked; do for n in ${SIZES:-480 512 544}; do for P in 0 8; do
  o=$(mktemp)
  valgrind --tool=callgrind --cache-sim=yes --D1=32768,8,64 --LL=1048576,16,64 \
    --toggle-collect="dgemm_$v" --callgrind-out-file="$o" bin/cachesim_p$P "$v" "$n" > /dev/null 2>&1
  # linha "summary:" do callgrind: Ir Dr Dw I1mr D1mr D1mw ILmr DLmr DLmw
  read -r ir dr dw i1 d1r d1w ilr dlr dlw <<< "$(grep '^summary:' "$o" | cut -d' ' -f2-)"
  echo "$v,$n,$P,${dr:-0},${dw:-0},${d1r:-0},${d1w:-0},${dlr:-0}" >> "$f"
  rm -f "$o"
done; done; done
cat "$f"
