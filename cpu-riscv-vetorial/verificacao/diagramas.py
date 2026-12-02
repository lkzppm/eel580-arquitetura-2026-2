"""Gera os diagramas conceituais do relatório (não dependem de simulação):

  figuras/campos-vs.svg        divisão do registrador em campos para cada código vs
  figuras/formatos.svg         formatos R, I e U vetoriais ao lado dos do RV32I
  figuras/blocos-vetorial.svg  módulos por estágio, com os novos e os alterados destacados
  figuras/alu-cadeia.svg       cadeia de oito somadores de 4 bits e o corte do vai-um (vs = 01)

Uso: python3 diagramas.py
"""
import pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

plt.rcParams["font.family"] = ["Liberation Sans", "DejaVu Sans"]
plt.rcParams["svg.fonttype"] = "path"
fig_dir = pathlib.Path(__file__).resolve().parent.parent / "figuras"
fig_dir.mkdir(exist_ok=True)
VERM = "#c00000"; CINZA = "#444444"
CAMPO = ["#e7eefa", "#cfdcf3"]           # campos alternados (mesmo matiz, dois tons)
VS_COR = "#fde3cf"                       # campo novo vs
DIF = "#fff2cc"                          # campo que muda de tamanho


def salvar(fig, nome):
    fig.savefig(fig_dir / nome, bbox_inches="tight", pad_inches=0.04)
    fig.savefig(f"/tmp/{nome.replace('.svg', '.png')}", dpi=140, bbox_inches="tight")
    plt.close(fig)


# ── 1. campos por código vs ──────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7.2, 2.9))
ax.set_xlim(-6.5, 33.5); ax.set_ylim(-0.6, 4.9); ax.axis("off")
linhas = [("00", 4), ("01", 8), ("10", 16), ("11", 32)]
for r, (vs, w) in enumerate(linhas):
    y = 3.6 - r * 1.15
    ax.text(-6.3, y + 0.35, f"vs = {vs}", fontsize=8.5, weight="bold", va="center")
    ax.text(-6.3, y - 0.05, f"{32 // w} × {w} bits", fontsize=7.5, va="center", color=CINZA)
    for k in range(32 // w):
        x0 = 32 - (k + 1) * w
        ax.add_patch(Rectangle((x0, y), w, 0.7, fc=CAMPO[k % 2], ec=CINZA, lw=0.8))
        ax.text(x0 + w / 2, y + 0.35, f"campo {k}" if w >= 8 else f"{k}", ha="center", va="center", fontsize=7)
    for n in range(1, 8):                # divisões de nibble, finas
        ax.plot([32 - 4 * n] * 2, [y, y + 0.7], color="#999999", lw=0.3, zorder=0)
    for k in range(1, 32 // w):          # fronteiras de campo: vai-um cortado
        x = 32 - k * w
        ax.plot([x, x], [y - 0.08, y + 0.78], color=VERM, lw=1.8)
for b in (31, 24, 16, 8, 0):
    ax.text(31.5 - b, 4.45, str(b), ha="center", fontsize=7, color=CINZA)
ax.text(16, 4.75, "bit", ha="center", fontsize=7, color=CINZA)
ax.plot([0.5, 2.0], [-0.35, -0.35], color=VERM, lw=1.8)
ax.text(2.3, -0.35, "fronteira de campo: o vai-um não passa (entra 0 na soma e 1 na subtração)", fontsize=7.2, va="center")
salvar(fig, "campos-vs.svg")

# ── 2. formatos de instrução ────────────────────────────────────────────
FORM = [
    ("R  RV32I (add, sub, sll, srl)", [(31, 25, "funct7", None), (24, 20, "rs2", None), (19, 15, "rs1", None),
                                        (14, 12, "funct3", None), (11, 7, "rd", None), (6, 0, "0110011", None)]),
    ("R  vetorial (custom-0)", [(31, 31, "0", None), (30, 30, "sub", None), (29, 27, "000", None), (26, 25, "vs", VS_COR),
                                (24, 20, "rs2", None), (19, 15, "rs1", None), (14, 12, "funct3", None), (11, 7, "rd", None),
                                (6, 0, "0001011", VS_COR)]),
    ("I  RV32I (addi, slli, srli)", [(31, 20, "imm[11:0]", None), (19, 15, "rs1", None), (14, 12, "funct3", None),
                                     (11, 7, "rd", None), (6, 0, "0010011", None)]),
    ("I  vetorial (custom-1)", [(31, 30, "vs", VS_COR), (29, 20, "imm[9:0]", DIF), (19, 15, "rs1", None),
                                (14, 12, "funct3", None), (11, 7, "rd", None), (6, 0, "0101011", VS_COR)]),
    ("U  RV32I (auipc)", [(31, 12, "imm[31:12]", None), (11, 7, "rd", None), (6, 0, "0010111", None)]),
    ("U  vetorial (custom-2)", [(31, 30, "vs", VS_COR), (29, 12, "imm[17:0]", DIF), (11, 7, "rd", None),
                                (6, 0, "1011011", VS_COR)]),
]
fig, ax = plt.subplots(figsize=(7.4, 3.9))
ax.set_xlim(-12.5, 32.3); ax.set_ylim(-1.2, 6 * 0.95 + 0.6); ax.axis("off")
for r, (rot, campos) in enumerate(FORM):
    y = (5 - r) * 0.95 - (0.18 if r % 2 == 0 else 0) + (0.0)
    y = (5 - r) * 0.95 + (0.12 if r % 2 == 0 else 0)
    ax.text(-12.3, y + 0.3, rot, fontsize=7.4, va="center", weight="bold" if "vetorial" in rot else "normal")
    for hi, lo, nome, cor in campos:
        x0 = 31 - hi; w = hi - lo + 1
        ax.add_patch(Rectangle((x0, y), w, 0.6, fc=cor or "#ffffff", ec=CINZA, lw=0.7))
        ax.text(x0 + w / 2, y + 0.3, nome, ha="center", va="center", fontsize=6.4 if w > 2 else 5.6,
                family="monospace" if nome.isdigit() else None)
for b in (31, 25, 20, 15, 12, 7, 0):
    ax.text(31.5 - b, 5 * 0.95 + 0.85, str(b), ha="center", fontsize=6.5, color=CINZA)
for xi, (cor, txt) in enumerate([(VS_COR, "campo novo da extensão (vs, opcode custom)"),
                                  (DIF, "imediato reduzido para ceder 2 bits a vs")]):
    ax.add_patch(Rectangle((-12.3 + xi * 22, -1.05), 1.2, 0.45, fc=cor, ec=CINZA, lw=0.6))
    ax.text(-10.8 + xi * 22, -0.83, txt, fontsize=7, va="center")
salvar(fig, "formatos.svg")

# ── 3. diagrama de blocos com a extensão destacada ──────────────────────
fig, ax = plt.subplots(figsize=(7.4, 5.0)); ax.set_xlim(0, 120); ax.set_ylim(0, 64); ax.axis("off")
est = [("IF", 2, 18), ("ID", 26, 20), ("EX", 52, 24), ("MEM", 82, 14), ("WB", 102, 14)]
for n, x, w in est:
    ax.add_patch(FancyBboxPatch((x, 4), w, 50, boxstyle="round,pad=0.3", fc="#f7f7f7", ec="#cccccc", lw=0.8))
    ax.text(x + w / 2, 56, n, ha="center", fontsize=9, weight="bold")
for n, x in [("IF/ID", 21.5), ("ID/EX", 47.5), ("EX/MEM", 78), ("MEM/WB", 97.5)]:
    ax.add_patch(FancyBboxPatch((x, 4), 2.6, 50, boxstyle="square,pad=0", fc="#b7b7b7", ec="#666666"))
    ax.text(x + 1.3, 2, n, ha="center", fontsize=6.5)
NOVO = "#fbe0e0"


def caixa(x, y, w, t, tipo=None, h=3.6):
    ec, lw, ls, fc = "#444444", 0.8, "-", "#ffffff"
    if tipo == "novo":
        ec, lw, fc = VERM, 1.6, NOVO
    elif tipo == "alt":
        ec, lw, ls = VERM, 1.3, (0, (3, 2))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2", fc=fc, ec=ec, lw=lw, ls=ls))
    fs = min(6.0, 1.55 * w / max(max(len(l) for l in t.split("\n")), 1) * 4.2)
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, family="monospace")
    return (x, y, w, h)


caixa(3, 44, 15, "NextPCMux_32"); caixa(3, 36, 15, "ProgramCounter_32"); caixa(3, 28, 15, "PC_Adder_32")
caixa(3, 18, 15, "InstructionMemory_32", h=5)
caixa(27, 47, 18, "HazardDetectionUnit_32"); caixa(27, 41, 18, "InstructionDecoder_32", "alt")
caixa(27, 35, 18, "ControlUnit_32", "alt")
caixa(27, 28.0, 18, "ImmediateGenerator_\nVetorial", "novo", h=4.4); caixa(27, 23.5, 18, "ImmediateGenerator_32")
caixa(27, 17.5, 18, "ImmediateMux_32", "novo"); caixa(27, 8, 18, "RegisterFile_32", h=6)
caixa(53, 47, 22, "BranchJumpUnit_32"); caixa(53, 41, 22, "ForwardingUnit_32")
caixa(53, 35, 10, "ForwardAMux"); caixa(65, 35, 10, "ForwardBMux")
caixa(53, 29, 10, "ALUInputAMux", "alt"); caixa(65, 29, 10, "ALUSrcMux")
caixa(53, 23, 22, "ALUControl_32 (8 bits)", "alt")
caixa(53, 16, 10, "ALU_32"); caixa(65, 16, 10, "ALU_Vetorial", "novo")
caixa(57, 8.5, 14, "ALUOutputMux_32", "novo")
caixa(83, 18, 12, "DataMemory_32", h=5); caixa(103, 18, 12, "WriteBackMux_32", h=5)


def seta(p, q, cor=CINZA, rad=0.0, lw=0.9, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=8, color=cor, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}"))


seta((40, 23.3), (40, 21.4))
ax.text(45.9, 25.2, "IsVec", fontsize=6, color=VERM, ha="left")
seta((45.3, 29.5), (45.3, 19.6), VERM, rad=-0.5)
seta((58, 15.8), (61, 12.4)); seta((70, 15.8), (67, 12.4))
seta((75.4, 23.6), (71.4, 10.6), VERM, rad=-0.35); ax.text(76.2, 14.5, "isvec", fontsize=6, color=VERM)
seta((72, 23), (71, 19.8), VERM, rad=0.0); ax.text(72.6, 21.2, "vs", fontsize=6, color=VERM)
seta((60, 23), (58, 19.8), CINZA); seta((66, 23), (68, 19.8), CINZA)
ax.text(63, 21.0, "op", fontsize=6, ha="center")
seta((71.2, 10.3), (78, 10.3), CINZA)
ax.text(74.6, 7.6, "resultado", fontsize=6, ha="center")
ax.text(61, 59.5, "Contorno cheio: módulo novo.   Contorno tracejado: módulo alterado.   Demais: CPU base sem alteração.",
        fontsize=6.6, ha="center", style="italic")
plt.tight_layout(); salvar(fig, "blocos-vetorial.svg")

# ── 4. cadeia de somadores de 4 bits na ALU_Vetorial (vs = 01) ──────────
fig, ax = plt.subplots(figsize=(7.4, 2.9)); ax.set_xlim(-2, 94); ax.set_ylim(-3.4, 14); ax.axis("off")
startf = 0b01010101; endf = 0b10101010
BW, PASSO = 8.4, 11.2
for i in range(8):                          # bloco 7 à esquerda, bloco 0 à direita
    x = (7 - i) * PASSO
    ax.add_patch(FancyBboxPatch((x, 4), BW, 4, boxstyle="round,pad=0.2", fc=CAMPO[(i // 2) % 2], ec=CINZA, lw=0.8))
    ax.text(x + BW / 2, 7.0, f"bloco {i}", ha="center", fontsize=7, weight="bold")
    ax.text(x + BW / 2, 5.0, f"bits {4*i+3}:{4*i}", ha="center", fontsize=6.2)
    ax.text(x + BW / 2, 2.6, f"início {(startf >> i) & 1} · fim {(endf >> i) & 1}", ha="center", fontsize=5.8, color=CINZA)
    if i < 7:                               # vai-um do bloco i para o bloco i+1 (à esquerda)
        xs, xd = x - 0.25, x - (PASSO - BW) + 0.25
        if (startf >> (i + 1)) & 1:
            ax.plot([xs, xd], [6, 6], color=VERM, lw=1.2, ls=(0, (1.5, 1.2)))
            ax.text((xs + xd) / 2, 6.0, "×", ha="center", va="center", fontsize=11, color=VERM, weight="bold")
        else:
            seta((xs, 6), (xd, 6), CINZA, lw=1.1)
    if (endf >> i) & 1:
        seta((x + BW / 2, 8.4), (x + BW / 2, 10.6), VERM, lw=0.9)
        ax.text(x + BW / 2, 11.2, f"Carry[{i}]\nOverflow[{i}]", ha="center", va="bottom", fontsize=5.8, color=VERM)
for k in range(4):
    x = (6 - 2 * k) * PASSO
    ax.plot([x, x + PASSO + BW], [0.9, 0.9], color=CINZA, lw=0.8)
    ax.text(x + (PASSO + BW) / 2, -0.4, f"campo {k} (8 bits)", ha="center", fontsize=6.8)
ax.text(91, 9.2, "c_in = 0 na soma\n1 na subtração", fontsize=5.8, ha="center", color=VERM)
seta((93.5, 6), (87.1, 6), VERM, lw=1.0)
ax.text(46, -2.7, "×  vai-um interrompido na fronteira: o bloco seguinte começa um campo novo e recebe c_in",
        fontsize=6.4, ha="center", color=VERM)
salvar(fig, "alu-cadeia.svg")
print("diagramas gerados em", fig_dir)
