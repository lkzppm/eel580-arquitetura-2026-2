# CPU RISC-V com extensão vetorial (SIMD) · EEL580 2026/2

Extensão da CPU RISC-V RV32I com pipeline de cinco estágios (pasta `cpu-riscv-pipeline/`)
com as versões vetoriais de `add`, `addi`, `auipc`, `sub`, `sll`, `slli`, `srl` e `srli`,
sobre campos de 4, 8, 16 ou 32 bits. O relatório é
`EEL580_2026-2_CPU-RISC-V-Vetorial_Lucas-Pacheco.pdf` (fonte: `relatorio.html`).

## Pastas

| Pasta | Conteúdo |
|---|---|
| `cpu/` | `CPU_RISCV.dig` (circuito com 68 casos de teste embutidos), 27 módulos Verilog, `ALU_Test.dig`, programas `.hex` |
| `verificacao/` | modelo de referência e gerador de casos (`vetorial.py`, `gerar_testes.py`), testes de módulo autoconferidos (`t_modulos.py`), testbenches de inspeção (`testbenches/`), simulação do circuito completo a partir do `.dig` (`circuito/`), injeção de defeitos (`mutantes.py`) e scripts das figuras |
| `figuras/` | figuras do relatório, todas geradas pelos scripts de `verificacao/` |

## Codificação

| Formato | Opcode | Instruções | Campos |
|---|---|---|---|
| R | `0001011` (custom-0) | vadd, vsub, vsll, vsrl | `funct7 = 0, sub, 000, vs`; rs2, rs1, funct3, rd como no RV32I |
| I | `0101011` (custom-1) | vaddi, vslli, vsrli | `vs` em 31:30, imediato de 10 bits com sinal em 29:20 |
| U | `1011011` (custom-2) | vauipc | `vs` em 31:30, imediato de 18 bits em 29:12 |

`vs`: `00` = 4 bits, `01` = 8, `10` = 16, `11` = 32. `funct3`: `000` soma/subtração,
`001` deslocamento à esquerda, `101` à direita.

## Como rodar

Requisitos: Java, Python 3, Icarus Verilog 12 e o `Digital.jar` (versão 0.31).

```sh
cd cpu
java -cp /caminho/Digital.jar CLI test -circ CPU_RISCV.dig     # 68 casos

cd ../verificacao
./rodar.sh                                                    # módulos + circuito completo, cerca de 1 min
DIGITAL=/caminho/Digital.jar python3 mutantes.py > mutantes-resultado.md
```

`t_modulos.py` compara também a decodificação das escalares com a CPU base; para isso
procura `../../cpu-riscv-pipeline/cpu` (estrutura do repositório) ou a variável `CPU_BASE`.

Resultados de 30/11/2026 em `verificacao/resultados-2026-11-30.txt`: 68/68 casos no
Digital, 19.616/19.616 vetores de módulo, 1.234/1.234 programas no circuito completo e
6/6 defeitos injetados detectados.
