"""Gera as figuras do circuito a partir do próprio CPU_RISCV.dig (mesmo método da CPU base).

1. Exporta o circuito em SVG pela linha de comando do Digital.
2. Pinta, atrás de cada módulo, um retângulo com a cor do estágio; os módulos novos da
   extensão vetorial ganham contorno vermelho cheio e os alterados, contorno tracejado.
3. Grava o circuito inteiro (girado, em PNG, para ocupar a página) e recortes das regiões alteradas.

Uso: DIGITAL=/caminho/Digital.jar python3 figuras_circuito.py   (precisa de rsvg-convert e Pillow)
"""
import os, re, subprocess, sys, pathlib
aqui = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(aqui / "circuito"))
from netlist import load, pins

cpu = aqui.parent / "cpu"
fig = aqui.parent / "figuras"; fig.mkdir(exist_ok=True)
jar = os.environ.get("DIGITAL", str(cpu / "Digital.jar"))
svg_cru = fig / "cpu-completa.svg"
subprocess.run(["java", "-cp", jar, "CLI", "svg", "-dig", str(cpu / "CPU_RISCV.dig"), "-svg", str(svg_cru), "-hideTest"],
               check=True, capture_output=True)

ESTAGIO = {
    "ProgramCounter_32": "IF", "PC_Adder_32": "IF", "NextPCMux_32": "IF", "InstructionMemory_32": "IF",
    "InstructionDecoder_32": "ID", "ImmediateGenerator_32": "ID", "ControlUnit_32": "ID", "RegisterFile_32": "ID",
    "HazardDetectionUnit_32": "ID", "ImmediateGenerator_Vetorial": "ID", "ImmediateMux_32": "ID",
    "ForwardingUnit_32": "EX", "ForwardAMux_32": "EX", "ForwardBMux_32": "EX", "ALUInputAMux_32": "EX",
    "ALUSrcMux_32": "EX", "ALUControl_32": "EX", "ALU_32": "EX", "BranchJumpUnit_32": "EX",
    "ALU_Vetorial": "EX", "ALUOutputMux_32": "EX",
    "DataMemory_32": "MEM", "WriteBackMux_32": "WB",
    "IF_ID_Register": "REG", "ID_EX_Register": "REG", "EX_MEM_Register": "REG", "MEM_WB_Register": "REG",
}
NOVO = {"ALU_Vetorial", "ALUOutputMux_32", "ImmediateGenerator_Vetorial", "ImmediateMux_32"}
ALTERADO = {"ControlUnit_32", "ALUControl_32", "InstructionDecoder_32", "ALUInputAMux_32"}
COR = {"IF": "#9fc5e8", "ID": "#b6d7a8", "EX": "#ffe599", "MEM": "#f9cb9c", "WB": "#d5a6bd", "REG": "#cccccc"}

comps, _ = load(str(cpu / "CPU_RISCV.dig"))
rects = []
for c in comps:
    if c[0] != "ExternalFile":
        continue
    nome = c[1]["Label"]; x, y = c[2], c[3]
    ys = [p[3][1] for p in pins(c, True)]
    w = int(c[1].get("Width") or 3) * 20
    borda = ""
    if nome in NOVO:
        borda = 'stroke="#c00000" stroke-width="10"'
    elif nome in ALTERADO:
        borda = 'stroke="#c00000" stroke-width="8" stroke-dasharray="26,14"'
    rects.append(f'<rect x="{x - 14}" y="{min(ys) - 52}" width="{w + 28}" height="{max(ys) - min(ys) + 104}" '
                 f'rx="10" fill="{COR[ESTAGIO[nome]]}" fill-opacity="0.75" {borda or "stroke=\"none\""}/>')
s = svg_cru.read_text(encoding="utf-8")
i = s.index('<g stroke-linecap="square">')
s = s[:i] + "<g>" + "".join(rects) + "</g>\n" + s[i:]
colorido = fig / "cpu-estagios.svg"
colorido.write_text(s, encoding="utf-8")


def recorte(x0, y0, w, h, nome):
    t = re.sub(r'width="[^"]*"\s+height="[^"]*"', f'width="{w / 10:.1f}mm" height="{h / 10:.1f}mm"', s, count=1)
    t = re.sub(r'viewBox="[^"]*"', f'viewBox="{x0} {y0} {w} {h}"', t, count=1)
    (fig / nome).write_text(t, encoding="utf-8")


recorte(1000, -270, 780, 360, "recorte-id-vetorial.svg")   # ImmediateGenerator_32/_Vetorial e ImmediateMux_32
recorte(110, 30, 1550, 1110, "recorte-ex-vetorial.svg")    # distribuidor, ALU_32, ALU_Vetorial, ALUOutputMux_32

png = fig / "cpu-estagios.png"
subprocess.run(["rsvg-convert", "-b", "white", "-w", "3600", str(colorido), "-o", "/tmp/cpu-estagios-h.png"], check=True)
from PIL import Image
Image.open("/tmp/cpu-estagios-h.png").rotate(90, expand=True).save(png, optimize=True)
print("figuras geradas em", fig)
