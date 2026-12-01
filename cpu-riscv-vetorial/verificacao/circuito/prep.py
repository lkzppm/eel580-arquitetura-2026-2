"""Prepara a simulação no Icarus: copia os módulos de ../../cpu para rtl/,
troca o caminho do $readmemh por "program.hex" (pasta corrente) e gera top.v
a partir do netlist do ../../cpu/CPU_RISCV.dig (mesmo fluxo da CPU base)."""
import pathlib, re, subprocess, sys
aqui = pathlib.Path(__file__).resolve().parent
cpu = aqui.parent.parent / "cpu"
rtl = aqui / "rtl"; rtl.mkdir(exist_ok=True)
for v in cpu.glob("*.v"):
    t = v.read_text(encoding="utf-8")
    if v.name == "InstructionMemory_32.v":
        t = re.sub(r'(\$readmemh\(\s*)"[^"]*"', r'\1"program.hex"', t)
    (rtl / v.name).write_text(t, encoding="utf-8")
subprocess.run([sys.executable, str(aqui / "gentop.py"), str(cpu / "CPU_RISCV.dig")], cwd=aqui, check=True)
print("rtl/ e top.v prontos")
