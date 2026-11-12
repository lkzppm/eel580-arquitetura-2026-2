"""Injeta tres defeitos de proposito e mostra quantos testes cada um derruba.
Serve para medir se a bateria de testes tem poder de detectar erro."""
import re, shutil, subprocess, sys, pathlib
MUT = {
  'forwarding EX/MEM desligado': ('ForwardingUnit_32.v', [(r"ForwardA = 2'b10;", "ForwardA = 2'b00;"), (r"ForwardB = 2'b10;", "ForwardB = 2'b00;")]),
  'stall de load-use desligado': ('HazardDetectionUnit_32.v', [(r"PCWrite    = 1'b0;", "PCWrite = 1'b1;"), (r"IF_ID_Write = 1'b0;", "IF_ID_Write = 1'b1;"), (r"ID_EX_Flush = 1'b1;", "ID_EX_Flush = 1'b0;")]),
  'bypass WB -> ID desligado': ('RegisterFile_32.v', [("(Enable && RegWrite && rd != 0 && rd == rs1) ? WriteData :", "1'b0 ? WriteData :"), ("(Enable && RegWrite && rd != 0 && rd == rs2) ? WriteData :", "1'b0 ? WriteData :")]),
}
orig = pathlib.Path('rtl_orig'); rtl = pathlib.Path('rtl')
if orig.exists(): shutil.rmtree(orig)
shutil.copytree(rtl, orig)
try:
    for nome, (arq, subs) in MUT.items():
        shutil.rmtree(rtl); shutil.copytree(orig, rtl)
        t = (rtl / arq).read_text()
        for a, b in subs:
            assert a in t, (arq, a); t = t.replace(a, b)
        (rtl / arq).write_text(t)
        out = subprocess.run([sys.executable, 't_rand.py', '200', '3'], capture_output=True, text=True).stdout.strip().splitlines()[-1]
        print(f"{nome}: {out.split(';')[0]}")
finally:
    shutil.rmtree(rtl); shutil.copytree(orig, rtl); shutil.rmtree(orig)
