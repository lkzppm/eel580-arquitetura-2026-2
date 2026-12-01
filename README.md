# EEL580 Arquitetura de Computadores (UFRJ, 2026/2)

Repositório do grupo para os trabalhos práticos da disciplina EEL580, turma 9679.
Cada trabalho fica em uma pasta própria, com o relatório (fonte HTML e PDF), o código e os dados brutos.

| Pasta | Trabalho | Prazo | Conteúdo |
|---|---|---|---|
| [`somador-vetorial-avx/`](somador-vetorial-avx/) | Somador vetorial (AVX) | 10/09/2026 | circuitos Digital (`.dig`), VHDL + testbench, saídas dos testes, figuras e relatório |
| [`pratica-dgemm/`](pratica-dgemm/) | Prática DGEMM (Going Faster) | 03/12/2026 | `codigo/` (C, Python, scripts), `dados/` (Xeon, M5, i5), `figuras/` e relatório |
| [`cpu-riscv-pipeline/`](cpu-riscv-pipeline/) | CPU RISC-V RV32I com pipeline de 5 estágios | 15/12/2026 | `cpu/` (circuito Digital com 35 testes embutidos, 23 módulos Verilog, programas), `verificacao/` (netlist do `.dig` no Icarus contra modelo de referência), `figuras/` e relatório |
| [`cpu-riscv-vetorial/`](cpu-riscv-vetorial/) | CPU RISC-V com extensão vetorial (SIMD) | 15/12/2026 | `cpu/` (circuito Digital com 68 testes embutidos, 27 módulos Verilog), `verificacao/` (modelo, testes de módulo autoconferidos, circuito completo no Icarus, injeção de defeitos), `figuras/` e relatório |
| [`templates/`](templates/) | Padrão de relatórios | | norma (`PADRAO-RELATORIOS.md`), modelo HTML e script que gera o PDF |

## Como reproduzir

**Somador vetorial:** abrir os `.dig` no [Digital](https://github.com/hneemann/Digital). Para rodar os casos de teste embutidos em todos os circuitos (precisa de Java):

```sh
cd somador-vetorial-avx
DIGITAL=/caminho/para/Digital.jar ./testar-tudo.sh
```

As saídas de referência estão em `teste-*.txt`. O `32bitsum-vector.vhdl` e o testbench `32bitsum-vector_tb.vhdl` simulam no GHDL ou em qualquer simulador VHDL.

**DGEMM:** ver `pratica-dgemm/codigo/LEIA-ME.md`. Em resumo:

```sh
cd pratica-dgemm/codigo
bash rodar_tudo.sh       # 30 a 60 min; grava em dados/<hostname>-<data>/ e gera um .tar.gz
python3 graficos.py      # regenera figuras/ e dados/numeros.json a partir de dados/xeon, m5 e i5
```

**CPU RISC-V:** ver `cpu-riscv-pipeline/cpu/README.md`. Em resumo:

```sh
cd cpu-riscv-pipeline/cpu
python3 configurar.py                                 # caminho absoluto do program.hex
DIGITAL=/caminho/para/Digital.jar ./testar-tudo.sh    # 35 testes da CPU + 1 da ALU
cd ../verificacao && ./rodar.sh                       # verificação independente no Icarus (~30 s)
```

**CPU RISC-V vetorial:** ver `cpu-riscv-vetorial/README.md`. Em resumo:

```sh
cd cpu-riscv-vetorial/cpu
java -cp /caminho/para/Digital.jar CLI test -circ CPU_RISCV.dig   # 68 testes
cd ../verificacao && ./rodar.sh                                     # módulos e circuito completo no Icarus (~1 min)
```

O histórico de desenvolvimento original (repositório da Kelly) foi importado com `git subtree` e continua no log.

**Relatórios:** a fonte de cada um é `relatorio.html`. Para gerar o PDF no padrão:

```sh
pip install weasyprint
cd pratica-dgemm
python3 ../templates/build-relatorio.py relatorio.html
```

## Convenções

- Nome do PDF: `CODIGO_PERIODO_Titulo-Do-Trabalho_Autor.pdf` (detalhes em `templates/PADRAO-RELATORIOS.md`).
- Dados brutos nunca são editados à mão: se um experimento for refeito, a rodada antiga vai para uma subpasta com `LEIA-ME.txt` explicando o motivo (exemplo: `pratica-dgemm/dados/m5-bateria1/`).
- Todo número citado no relatório tem de sair de um CSV deste repositório.
