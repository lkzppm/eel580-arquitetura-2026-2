#!/bin/bash
# Verificacao independente no Icarus Verilog (iverilog >= 11, Python 3).
set -e
cd "$(dirname "$0")"
python3 prep.py
echo "== programas do grupo";            python3 t_grupo.py
echo "== casos dirigidos de hazard";     python3 t_dir.py
echo "== programas aleatorios";          python3 t_rand.py 400 1; python3 t_rand.py 400 7
echo "== pausas aleatorias de Enable";   python3 t_pause.py
echo "== carga assincrona e reset";      python3 prog_carga.py && iverilog -g2012 -o carga.vvp tb_load.v top.v rtl/*.v && vvp -n carga.vvp
