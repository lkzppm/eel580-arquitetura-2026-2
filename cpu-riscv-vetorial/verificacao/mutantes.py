"""Injeta defeitos de propósito nos módulos da extensão vetorial e mede quantos
testes cada bateria derruba. Serve para mostrar que os testes têm poder de
detectar erro, e não apenas que passam.

Baterias medidas para cada defeito:
  - casos vec_ embutidos no CPU_RISCV.dig (Digital, linha de comando);
  - 200 programas aleatórios com vetoriais (circuito/t_vrand.py, seed 3).

Uso:  DIGITAL=/caminho/Digital.jar python3 mutantes.py
      (rodar antes:  cd circuito && python3 prep.py)
"""
import os, re, shutil, subprocess, sys, pathlib, tempfile
aqui = pathlib.Path(__file__).resolve().parent
cpu = aqui.parent / "cpu"
circ = aqui / "circuito"
jar = os.environ.get("DIGITAL", str(cpu / "Digital.jar"))

MUT = {
    "carry atravessa a fronteira dos campos de 8 bits":
        ("ALU_Vetorial.v", [("2'b01:   begin startf = 8'b01010101;", "2'b01:   begin startf = 8'b00000001;")]),
    "deslocamento de 8 bits sem o módulo w (usa 4 bits de B)":
        ("ALU_Vetorial.v", [("B[8*j +: 3]", "B[8*j +: 4]")]),
    "imediato de 16 bits sem extensão de sinal":
        ("ImmediateGenerator_Vetorial.v", [("{2{imm10[15:0]}}", "{2{6'b0, imm10[9:0]}}")]),
    "vauipc sem o PC no operando A":
        ("ALUInputAMux_32.v", [("opcode == 7'b0010111 || opcode == 7'b1011011", "opcode == 7'b0010111")]),
    "vetorial R não informa que lê rs2 (load-use perdido)":
        ("InstructionDecoder_32.v", [("(opcode == 7'b1100011) ||\n        (opcode == 7'b0001011);",
                                      "(opcode == 7'b1100011);")]),
    "vsub decodificado como vadd":
        ("ALUControl_32.v", [("(funct7[5] ? 4'b0110 : 4'b0010)", "4'b0010")]),
}


def aplica(texto, subs, arq):
    for a, b in subs:
        assert a in texto, (arq, a)
        texto = texto.replace(a, b)
    return texto


def digital(pasta):
    out = subprocess.run(["java", "-cp", jar, "CLI", "test", "-circ", "CPU_RISCV.dig"], cwd=pasta,
                         capture_output=True, text=True).stdout
    linhas = [l for l in out.splitlines() if re.match(r"^\w+: (passed|failed)", l)]
    vec = [l for l in linhas if l.startswith("vec_")]
    outros = [l for l in linhas if not l.startswith("vec_")]
    falha = lambda ls: sum("failed" in l for l in ls)
    return falha(vec), len(vec), falha(outros), len(outros)


rtl = circ / "rtl"; orig = circ / "rtl_orig"
if orig.exists():
    shutil.rmtree(orig)
shutil.copytree(rtl, orig)
print("| defeito injetado | casos vec_ do Digital que falham | outros casos do Digital que falham | aleatórios que falham |")
try:
    for nome, (arq, subs) in MUT.items():
        # 1) Digital: cópia da pasta cpu com o módulo alterado
        tmp = pathlib.Path(tempfile.mkdtemp()) / "cpu"
        shutil.copytree(cpu, tmp)
        (tmp / arq).write_text(aplica((tmp / arq).read_text(), subs, arq))
        fv, nv, fo, no = digital(tmp)
        shutil.rmtree(tmp.parent)
        # 2) Icarus: rtl/ com o mesmo módulo alterado
        shutil.rmtree(rtl); shutil.copytree(orig, rtl)
        (rtl / arq).write_text(aplica((rtl / arq).read_text(), subs, arq))
        out = subprocess.run([sys.executable, "t_vrand.py", "200", "3"], cwd=circ,
                             capture_output=True, text=True).stdout.strip().splitlines()[-1]
        ok, n = re.search(r"(\d+)/(\d+) OK", out).groups()
        print(f"| {nome} | {fv}/{nv} | {fo}/{no} | {int(n) - int(ok)}/{n} |")
finally:
    shutil.rmtree(rtl); shutil.copytree(orig, rtl); shutil.rmtree(orig)
