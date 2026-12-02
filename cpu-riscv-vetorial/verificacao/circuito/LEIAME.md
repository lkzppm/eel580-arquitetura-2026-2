# Circuito completo no Icarus Verilog

Mesmo fluxo da CPU base: `prep.py` copia os módulos de `../../cpu` para `rtl/` e gera
`top.v` a partir do netlist do `CPU_RISCV.dig` (`netlist.py` + `gentop.py`, estendidos
para o distribuidor do Digital). `rv.py` tem o codificador e o modelo de referência do
RV32I, estendido com as 8 instruções vetoriais (que usam `../vetorial.py`).

| Script | O que testa |
|---|---|
| `t_grupo.py` | os programas `.hex` do grupo (`../../cpu/program.hex` e `programas/`) |
| `t_dir.py` | 19 casos dirigidos de hazard da CPU base |
| `t_rand.py N seed` | N programas aleatórios só com escalares |
| `t_vrand.py N seed` | N programas aleatórios com escalares e vetoriais |
| `diagrama_pipeline.py` | Figura 8 do relatório, a partir dos sinais simulados |

Rodar `python3 prep.py` antes de qualquer um deles (o `../rodar.sh` faz tudo).
