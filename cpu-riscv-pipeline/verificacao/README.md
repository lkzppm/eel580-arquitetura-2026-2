# Verificação independente no Icarus Verilog

Complementa os testes embutidos no Digital. Em vez de olhar só `x1` a `x4`, compara o
estado arquitetural inteiro (32 registradores e 256 palavras da memória de dados) com um
modelo de referência em Python, e permite rodar centenas de programas aleatórios.

Como funciona:

1. `prep.py` copia os módulos de `../cpu` para `rtl/` (trocando o caminho do `$readmemh`
   por `program.hex`) e chama `gentop.py`.
2. `gentop.py` + `netlist.py` leem o `../cpu/CPU_RISCV.dig`, reconstroem as ligações pela
   geometria dos fios e geram `top.v`, que instancia os mesmos 23 módulos com as mesmas
   conexões do circuito. Assim o teste exercita o circuito montado, não uma reescrita dele.
3. `rv.py` tem o codificador das 21 instruções e o modelo de referência (`golden`).
4. Os testbenches (`tb*.v`) rodam a CPU e gravam o estado final; os scripts `t_*.py`
   comparam com o modelo.

Requisitos: Python 3, Icarus Verilog 11 ou 12; para as figuras, matplotlib, Pillow,
`rsvg-convert` e o Digital (Java).

```sh
./rodar.sh                 # tudo, cerca de 30 s
python3 mutantes.py        # injeta 3 defeitos e mede quantos testes cada um derruba
python3 diagrama_blocos.py     # Figura 1 (../figuras/diagrama-blocos.svg)
export DIGITAL=/caminho/para/Digital.jar
python3 figuras_circuito.py    # Figuras 2 a 8: exporta o .dig em SVG, pinta os estágios e recorta
python3 diagrama_pipeline.py   # Figura 9 (../figuras/pipeline-hazards.svg)
python3 figuras_simulacao.py   # Figuras 10 e 11: valores simulados pelo próprio Digital
```

`figuras_simulacao.py` monta cada cenário como um caso de teste temporário em que todas as
saídas esperadas são "X", menos a última linha, que pede um valor impossível; ao falhar, o
Digital imprime a tabela inteira com os valores simulados, e é essa tabela que vira o
diagrama de tempo. `casos_digital.py` tem as funções que escrevem as linhas dos casos.

| Script | O que testa |
|---|---|
| `t_grupo.py` | os 14 programas `.hex` do grupo |
| `t_dir.py` | 19 casos dirigidos de hazard e de borda |
| `t_rand.py N seed` | N programas aleatórios com as 21 instruções; conta forwarding, stalls e desvios |
| `t_pause.py` | 150 programas com pausas aleatórias de `Enable`; confere estado congelado e final |
| `tb_load.v` | carga assíncrona com a CPU pausada, escrita ignorada com `Enable = 1` e reset |

Resultado em 12/11/2026 (Icarus Verilog 12.0): 14/14, 19/19, 800/800 aleatórios
(seeds 1 e 7), 150/150 com pausas, carga e reset conforme o esperado.
