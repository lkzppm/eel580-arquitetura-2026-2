#!/usr/bin/env python3
"""Aponta o $readmemh da InstructionMemory_32.v para um arquivo .hex desta pasta.

O Digital compila e executa os modulos Verilog numa pasta temporaria, por isso
o caminho do programa inicial precisa ser absoluto. Uso:

    python3 configurar.py                      # usa program.hex (regressao)
    python3 configurar.py outro.hex            # usa outro programa .hex desta pasta

Depois disso, pare e reinicie a simulacao no Digital.
Os testes embutidos no CPU_RISCV.dig nao dependem deste arquivo: eles gravam o
programa na memoria pela interface de carga assincrona.
"""
import pathlib, re, sys

aqui = pathlib.Path(__file__).resolve().parent
alvo = (aqui / (sys.argv[1] if len(sys.argv) > 1 else "program.hex")).resolve()
if not alvo.is_file():
    sys.exit(f"arquivo nao encontrado: {alvo}")
modulo = aqui / "InstructionMemory_32.v"
texto = modulo.read_text(encoding="utf-8")
novo, n = re.subn(r'(\$readmemh\(\s*)"[^"]*"', lambda m: m.group(1) + '"' + alvo.as_posix() + '"', texto)
if n != 1:
    sys.exit("nao encontrei a chamada $readmemh em InstructionMemory_32.v")
modulo.write_text(novo, encoding="utf-8")
print(f"InstructionMemory_32.v agora carrega {alvo.as_posix()}")
