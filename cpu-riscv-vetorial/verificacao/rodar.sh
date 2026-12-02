#!/bin/bash
# Verificação da extensão vetorial (Python 3 e Icarus Verilog 12; o Digital é rodado à parte).
set -e
cd "$(dirname "$0")"
echo "== codificação (exemplos do relatório)";     python3 vetorial.py
echo "== testes de módulo autoconferidos";          python3 t_modulos.py
cd circuito
python3 prep.py
echo "== programas do grupo (CPU base + v_add)";    python3 t_grupo.py | tail -1
echo "== casos dirigidos de hazard da CPU base";    python3 t_dir.py | tail -1
echo "== aleatórios só escalares (regressão)";      python3 t_rand.py 400 1
echo "== aleatórios com vetoriais";                 python3 t_vrand.py 400 1; python3 t_vrand.py 400 7
