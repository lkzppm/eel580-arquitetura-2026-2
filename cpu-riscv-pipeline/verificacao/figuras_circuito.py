"""Gera as figuras do circuito a partir do proprio CPU_RISCV.dig.

1. Exporta o circuito em SVG pela linha de comando do Digital.
2. Pinta, atras de cada modulo, um retangulo com a cor do estagio.
3. Grava o circuito inteiro (girado, em PNG, para ocupar a pagina) e recortes por regiao.

Uso: DIGITAL=/caminho/Digital.jar python3 figuras_circuito.py
"""
import os, re, subprocess, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from netlist import load, pins

aqui = pathlib.Path(__file__).resolve().parent
cpu = aqui.parent / 'cpu'
fig = aqui.parent / 'figuras'
jar = os.environ.get('DIGITAL', str(aqui.parent.parent.parent / 'material/ferramentas/Digital/Digital.jar'))
svg_cru = fig / 'cpu-completa.svg'
subprocess.run(['java', '-cp', jar, 'CLI', 'svg', '-dig', str(cpu / 'CPU_RISCV.dig'), '-svg', str(svg_cru), '-hideTest'],
               check=True, capture_output=True)

ESTAGIO = {
    'ProgramCounter_32': 'IF', 'PC_Adder_32': 'IF', 'NextPCMux_32': 'IF', 'InstructionMemory_32': 'IF',
    'InstructionDecoder_32': 'ID', 'ImmediateGenerator_32': 'ID', 'ControlUnit_32': 'ID', 'RegisterFile_32': 'ID',
    'HazardDetectionUnit_32': 'ID',
    'ForwardingUnit_32': 'EX', 'ForwardAMux_32': 'EX', 'ForwardBMux_32': 'EX', 'ALUInputAMux_32': 'EX',
    'ALUSrcMux_32': 'EX', 'ALUControl_32': 'EX', 'ALU_32': 'EX', 'BranchJumpUnit_32': 'EX',
    'DataMemory_32': 'MEM', 'WriteBackMux_32': 'WB',
    'IF_ID_Register': 'REG', 'ID_EX_Register': 'REG', 'EX_MEM_Register': 'REG', 'MEM_WB_Register': 'REG',
}
COR = {'IF': '#9fc5e8', 'ID': '#b6d7a8', 'EX': '#ffe599', 'MEM': '#f9cb9c', 'WB': '#d5a6bd', 'REG': '#cccccc'}

comps, _ = load(str(cpu / 'CPU_RISCV.dig'))
rects = []
for c in comps:
    if c[0] != 'ExternalFile':
        continue
    nome = c[1]['Label']; x, y = c[2], c[3]
    ys = [p[3][1] for p in pins(c, True)]
    w = int(c[1].get('Width') or 3) * 20
    rects.append(f'<rect x="{x - 14}" y="{min(ys) - 52}" width="{w + 28}" height="{max(ys) - min(ys) + 104}" '
                 f'rx="10" fill="{COR[ESTAGIO[nome]]}" fill-opacity="0.75" stroke="none"/>')
s = svg_cru.read_text(encoding='utf-8')
i = s.index('<g stroke-linecap="square">')
s = s[:i] + '<g>' + ''.join(rects) + '</g>\n' + s[i:]
colorido = fig / 'cpu-estagios.svg'
colorido.write_text(s, encoding='utf-8')

def recorte(x0, y0, w, h, nome):
    t = re.sub(r'width="[^"]*"\s+height="[^"]*"', f'width="{w / 10:.1f}mm" height="{h / 10:.1f}mm"', s, count=1)
    t = re.sub(r'viewBox="[^"]*"', f'viewBox="{x0} {y0} {w} {h}"', t, count=1)
    (fig / nome).write_text(t, encoding='utf-8')

recorte(-200, -560, 1080, 600, 'recorte-if.svg')          # PC, NextPCMux, PC + 4, memoria de instrucoes, IF/ID
recorte(360, -1260, 1600, 1300, 'recorte-id.svg')         # unidade de hazard, ID/EX, decodificador, imediato, controle
recorte(-460, 120, 1400, 740, 'recorte-ex.svg')           # forwarding, multiplexadores, ALU (e o banco, de ID)
recorte(1000, 0, 1360, 860, 'recorte-mem-wb.svg')         # EX/MEM, memoria de dados, MEM/WB, escrita (e ALUControl)
recorte(300, 110, 480, 230, 'alu-depuracao.svg')
recorte(-1680, -1450, 540, 400, 'painel-depuracao.svg')

# circuito inteiro girado 90 graus, em PNG, para ocupar uma pagina em pe
png = fig / 'cpu-estagios.png'
subprocess.run(['rsvg-convert', '-b', 'white', '-w', '3600', str(colorido), '-o', '/tmp/cpu-estagios-h.png'], check=True)
from PIL import Image
Image.open('/tmp/cpu-estagios-h.png').rotate(90, expand=True).save(png, optimize=True)
print('figuras geradas em', fig)
