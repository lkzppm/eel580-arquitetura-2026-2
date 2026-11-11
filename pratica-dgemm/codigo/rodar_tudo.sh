#!/usr/bin/env bash
# rodar_tudo.sh : roda todos os experimentos do relatorio DGEMM e empacota os dados.
#
# Uso (Linux ou WSL 2):   bash rodar_tudo.sh
# Precisa de gcc, make e python3; numpy e opcional (sudo apt install python3-numpy).
# Duracao: 30 a 60 minutos. Deixe o notebook na tomada e feche outros programas,
# porque qualquer carga concorrente aparece nas medidas.
# No fim, envie o arquivo .tar.gz indicado.
set -u
cd "$(dirname "$0")"
export OUT=${OUT:-../dados/$(hostname)-$(date +%Y%m%d)}
mkdir -p "$OUT"
lscpu > "$OUT/lscpu.txt"
{ gcc --version | head -1; uname -a; nproc; } > "$OUT/sistema.txt"
grep MemTotal /proc/meminfo >> "$OUT/sistema.txt"
python3 -c "import numpy" 2>/dev/null && NP=numpy || NP=
bash experimentos.sh peak progressao vetor fma unroll bloco threads padding unroll_pad bloco_pad $NP python
tar czf "$OUT.tar.gz" -C "$(dirname "$OUT")" "$(basename "$OUT")"
echo "Pronto. Envie o arquivo: $OUT.tar.gz"
