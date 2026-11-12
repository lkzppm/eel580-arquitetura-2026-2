# CPU RISC-V RV32I com pipeline de cinco estágios

EEL580 · Arquitetura de Computadores · UFRJ · 2026/2 · turma 9679.
Ezequiel de Jesus Santos, Kelly Pinheiro Soares, Lucas Pereira Pacheco de Medeiros e
Luiza Teixeira Barcellos Rosauro de Almeida.

CPU de 32 bits com pipeline IF, ID, EX, MEM e WB, montada no simulador
[Digital](https://github.com/hneemann/Digital) (v0.31) a partir de 23 módulos Verilog
simulados pelo Icarus Verilog. Implementa as 21 instruções pedidas no enunciado:

| Grupo | Instruções |
|---|---|
| Aritméticas | `add`, `addi`, `auipc`, `sub` |
| Lógicas | `and`, `andi`, `or`, `ori`, `xor`, `xori` |
| Deslocamentos | `sll`, `slli`, `srl`, `srli` |
| Memória e constantes | `lw`, `lui`, `sw` |
| Fluxo de controle | `jal`, `jalr`, `beq`, `bne` |

Hazards tratados em hardware: encaminhamento EX/MEM → EX e MEM/WB → EX, bypass WB → ID no
banco de registradores, stall de um ciclo para load-use e flush de IF/ID e ID/EX quando um
desvio ou salto é tomado (decidido no estágio EX). Os programas não precisam de NOPs.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `CPU_RISCV.dig` | circuito principal, com painel de depuração e 35 casos de teste embutidos |
| `*.v` | os 23 módulos Verilog usados como componentes externos |
| `program.hex` | programa inicial da memória de instruções (regressão `addi`, `sw`, `lw`, `add`) |
| `programas/*.hex` | programas de teste por família de instruções |
| `ALU_Test.dig` | circuito de teste da ALU, com 73 vetores embutidos (inclui Carry e Overflow) |
| `testbenches/` | testbenches Icarus da ALU e do banco de registradores |
| `configurar.py` | aponta o `$readmemh` da memória de instruções para um `.hex` desta pasta |
| `testar-tudo.sh` | roda todos os testes embutidos pela linha de comando do Digital |

## Como abrir

1. Instale o Java e o [Icarus Verilog](https://steveicarus.github.io/iverilog/). Nas
   configurações do Digital, indique o executável do `iverilog` se ele não estiver no PATH.
2. Nesta pasta, rode `python3 configurar.py`. O Digital compila os módulos numa pasta
   temporária, então o `$readmemh` precisa de caminho absoluto; o script grava o caminho do
   `program.hex` desta pasta em `InstructionMemory_32.v`. Para outro programa:
   `python3 configurar.py programas/beq.hex`.
3. Abra `CPU_RISCV.dig`. Os componentes externos usam caminho relativo, então os `.v`
   precisam estar na mesma pasta do `.dig`.

## Como executar um programa

1. Inicie a simulação, ligue e desligue `Reset`.
2. Mantenha `Enable = 1`, `LoadWrite_IM = LoadWrite_DM = 0` e `EX_MEMFlush = MEM_WBFlush = 0`.
3. Pulse o `Clock` e acompanhe `PC`, `DebugX1` a `DebugX4` e as demais saídas.

Para trocar de programa: pare a simulação, rode `configurar.py` com o novo arquivo e
reinicie.

## Saídas de depuração

Além de `PC`, `DebugX1` a `DebugX4` e das saídas de cada estágio, o circuito tem um painel
de depuração à esquerda, ligado por túneis aos sinais internos:

| Saída | Origem | Significado |
|---|---|---|
| `DebugCarry` | `ALU_32.Carry` | ADD: carry-out do bit 31; SUB: 1 = sem empréstimo |
| `DebugOverflow` | `ALU_32.Overflow` | estouro com sinal em ADD e SUB |
| `DebugForwardA`, `DebugForwardB` | `ForwardingUnit_32` | 0 = registrador, 1 = MEM/WB, 2 = EX/MEM |
| `DebugPCWrite` | `HazardDetectionUnit_32` | 0 durante o stall de load-use |
| `DebugHazardFlush` | `HazardDetectionUnit_32` | 1 quando a bolha entra em ID/EX |
| `DebugTakeBranch`, `DebugTargetPC` | `BranchJumpUnit_32` | desvio tomado e destino |

## Pausa e carga assíncrona das memórias

Com `Enable = 0`, PC, registradores de pipeline, banco de registradores e escritas na
memória de dados ficam congelados mesmo com pulsos de clock. Nessa condição, cada memória
aceita escrita externa sem clock:

| Sinal | Largura | Função |
|---|---:|---|
| `LoadWrite_IM` / `LoadWrite_DM` | 1 | a borda de subida grava a palavra |
| `LoadAddress_IM` / `LoadAddress_DM` | 32 | endereço em bytes; usa os bits `[9:2]` (256 palavras) |
| `LoadData_IM` / `LoadData_DM` | 32 | palavra a gravar |

Procedimento: `Reset = 0`, `Enable = 0`, ajustar endereço e dado, pulsar `LoadWrite`
(0 → 1 → 0), conferir pela sonda `DebugLoadData` da memória e voltar `Enable = 1`.
Uma escrita externa com `Enable = 1` é ignorada. O `Reset` zera PC, registradores e memória
de dados, mas preserva a memória de instruções.

## Testes

```sh
./testar-tudo.sh                                   # na pasta UFRJ do Lucas
DIGITAL=/caminho/para/Digital.jar ./testar-tudo.sh # em outro computador
```

Os 35 casos do `CPU_RISCV.dig` carregam o próprio programa pela interface de carga
assíncrona (não dependem do `program.hex`), executam e conferem `DebugX1` a `DebugX4`:
13 programas do grupo, 19 casos de hazard e borda, um de pausa com carga no meio da
execução, um de reset e um que confere as saídas de depuração ciclo a ciclo. No Digital, os mesmos testes rodam pelo botão de testes.

Testbenches dos módulos:

```sh
cd testbenches
iverilog -o alu_tb ../ALU_32.v ALU_32_tb.v && vvp alu_tb
iverilog -o rf_tb ../RegisterFile_32.v RegisterFile_32_tb.v && vvp rf_tb
```

A verificação independente (netlist extraído do `.dig`, modelo de referência e programas
aleatórios) está na pasta `verificacao/` ao lado desta, com instruções no relatório.

## Limitações

- A carga assíncrona é um mecanismo de simulação; o módulo não foi pensado para síntese.
- Endereços de memória usam só os bits `[9:2]`: acessos fora de 0 a 1023 dão a volta.
