# gerar_testes.py: gera os testes vetoriais e coloca dentro do CPU_RISCV.dig
import random, re, sys
from xml.sax.saxutils import escape
from vetorial import *

CAB = ("Reset Enable LoadWrite_IM LoadAddress_IM LoadData_IM LoadWrite_DM "
       "LoadAddress_DM LoadData_DM EX_MEM_Flush MEM_WB_Flush Clock "
       "DebugX1 DebugX2 DebugX3 DebugX4 PC")

def hx(v):
    return v if isinstance(v, str) else hex(v)

def linha(reset=0, en=1, lwi=0, lai=0, ldi=0, clk="0", x=("X", "X", "X", "X")):
    campos = [reset, en, lwi, hx(lai), hx(ldi), 0, 0, 0, 0, 0, clk]
    campos += [hx(v) for v in x] + ["X"]
    return " ".join(str(c) for c in campos)

def tabela(titulo, programa, esperado):
    L = ["# " + titulo, CAB, linha(reset=1, en=0), linha(en=0)]
    for i, ins in enumerate(programa):           # carrega o programa na memória
        L += [linha(en=0, lai=4*i, ldi=ins),
              linha(en=0, lwi=1, lai=4*i, ldi=ins),
              linha(en=0, lai=4*i, ldi=ins)]
    L.append(linha())                            # liga o Enable
    L.append("repeat(%d) " % (4 * len(programa) + 30) + linha(clk="C"))
    L.append(linha(x=esperado))                  # confere x1..x4
    return "\n".join(L) + "\n"

PARES = [(4, 8), (16, 32)]
testes = []        # lista de (rótulo, tabela)

def novo(rotulo, titulo, programa, esperado):
    testes.append((rotulo, tabela(titulo, programa, esperado)))

rnd = random.Random(580)

# 1) instruções R: vadd, vsub, vsll, vsrl em dois pares de larguras
for op in ("add", "sub", "sll", "srl"):
    for (w1, w2) in PARES:
        for n in (1, 2):
            if n == 1:   # caso de borda: carry/empréstimo e deslocamentos grandes
                a, b = 0x7F80FF01, 0x01FF0123
            else:
                a, b = rnd.getrandbits(32), rnd.getrandbits(32)
            prog = li(1, a) + li(2, b) + [vR(op, w1, 3, 1, 2), vR(op, w2, 4, 1, 2), HALT]
            esp = (a, b, modelo(op, a, b, w1), modelo(op, a, b, w2))
            novo(f"vec_{op}_{w1}_{w2}_{n}", f"v{op}.{w1} e v{op}.{w2}", prog, esp)

# 2) instruções I: vaddi, vslli, vsrli (imediato replicado nos campos)
for op in ("add", "sll", "srl"):
    for (w1, w2) in PARES:
        a = rnd.getrandbits(32)
        imm = {"add": -3, "sll": 5, "srl": 9}[op]
        prog = (li(1, a) + li(2, 0x12345678)
                + [vI(op, w1, 3, 1, imm), vI(op, w2, 4, 1, imm), HALT])
        esp = (a, 0x12345678,
               modelo(op, a, replica(imm, w1), w1),
               modelo(op, a, replica(imm, w2), w2))
        novo(f"vec_{op}i_{w1}_{w2}", f"v{op}i.{w1} e v{op}i.{w2} (imm={imm})", prog, esp)

# 3) vauipc: PC + (imm << 12), campo a campo
for (w1, w2) in PARES:
    prefixo = li(1, 0x01020304) + li(2, 0x7F7F7F7F)        # ocupa os endereços 0x0 a 0xC
    imm = 0x2ABCD
    pc3, pc4 = 4 * len(prefixo), 4 * len(prefixo) + 4      # PC de cada vauipc
    prog = prefixo + [vauipc(w1, 3, imm), vauipc(w2, 4, imm), HALT]
    esp = (0x01020304, 0x7F7F7F7F,
           modelo("add", pc3, imm << 12, w1), modelo("add", pc4, imm << 12, w2))
    novo(f"vec_auipc_{w1}_{w2}", f"vauipc.{w1} e vauipc.{w2}", prog, esp)
# 4) vetoriais dentro do pipeline: forwarding, mistura com escalares, load-use, x0
a, b = 0x7F80FF01, 0x01FF0123
base = li(1, a) + li(2, b)
x3 = modelo("add", a, b, 8)

novo("vec_hazard_forwarding", "vadd.8 seguida de vsub.8 que usa o resultado",
     base + [vR("add", 8, 3, 1, 2), vR("sub", 8, 4, 3, 2), HALT],
     (a, b, x3, modelo("sub", x3, b, 8)))

esc = (a + b) & 0xFFFFFFFF
novo("vec_hazard_escalar_para_vetor", "add escalar seguido de vadd.16 que usa o resultado",
     base + [add(3, 1, 2), vR("add", 16, 4, 3, 2), HALT],
     (a, b, esc, modelo("add", esc, b, 16)))

novo("vec_hazard_load_use", "lw seguido de vadd.8 que usa o dado carregado",
     base + [sw(1, 0, 0), lw(3, 0, 0), vR("add", 8, 4, 3, 2), HALT],
     (a, b, a, modelo("add", a, b, 8)))

novo("vec_hazard_load_use_rs2", "lw seguido de vsub.8 que usa o dado carregado como rs2",
     base + [sw(1, 0, 0), lw(3, 0, 0), vR("sub", 8, 4, 2, 3), HALT],
     (a, b, a, modelo("sub", b, a, 8)))

novo("vec_hazard_x0","vetorial escrevendo em x0 e x0 lido depois",
     base + [vR("add", 8, 0, 1, 2), vR("add", 8, 3, 0, 2), vR("sub", 4, 4, 0, 2), HALT],
     (a, b, modelo("add", 0, b, 8), modelo("sub", 0, b, 4)))
# 5) sinais de depuração: DebugCarry / DebugOverflow (8 bits) da ALU vetorial
CAB_DBG = CAB + " DebugCarry DebugOverflow"

def tabela_debug(titulo, programa, carry, overflow):
    L = ["# " + titulo, CAB_DBG, linha(reset=1, en=0) + " X X", linha(en=0) + " X X"]
    for i, ins in enumerate(programa):
        L += [linha(en=0, lai=4*i, ldi=ins) + " X X",
              linha(en=0, lwi=1, lai=4*i, ldi=ins) + " X X",
              linha(en=0, lai=4*i, ldi=ins) + " X X"]
    L.append(linha() + " X X")                       # liga o Enable
    for _ in range(3):                               # 3 ciclos: a vetorial ainda não chegou à ALU
        L.append(linha(clk="C") + " X X")
    L.append(linha(clk="C") + " " + hex(carry) + " " + hex(overflow))   # 4º ciclo: vetorial na ALU
    return "\n".join(L) + "\n"

def novo_debug(rotulo, titulo, op, w, a, b):
    prog = [addi(1, 0, a), addi(2, 0, b), vR(op, w, 3, 1, 2), HALT]
    _, car, ovf = modelo_cf(op, a, b, w)
    testes.append((rotulo, tabela_debug(titulo, prog, car, ovf)))

novo_debug("vec_debug_carry",    "vadd.8: 0xFF + 0x01 gera carry no campo 0",       "add", 8, 255, 1)
novo_debug("vec_debug_overflow", "vadd.8: 0x7F + 0x01 gera overflow com sinal",     "add", 8, 127, 1)
novo_debug("vec_debug_sub",      "vsub.8: 0 - 1, carry (sem empréstimo) nos campos 1 a 3", "sub", 8, 0, 1)
# ---------- coloca os testes no .dig ----------
def caso_xml(rotulo, dados, x, y):
    return (f"    <visualElement>\n      <elementName>Testcase</elementName>\n"
            f"      <elementAttributes>\n"
            f"        <entry><string>Label</string><string>{escape(rotulo)}</string></entry>\n"
            f"        <entry><string>Testdata</string><testData><dataString>{escape(dados)}</dataString></testData></entry>\n"
            f"      </elementAttributes>\n      <pos x=\"{x}\" y=\"{y}\"/>\n    </visualElement>\n")

def injetar(origem, destino):
    s = open(origem, encoding="utf-8").read()
    # remove testes vec_ de uma execução anterior (pode rodar de novo à vontade)
    s = re.sub(r"    <visualElement>\n      <elementName>Testcase</elementName>\n"
               r"      <elementAttributes>\n        <entry><string>Label</string><string>vec_[^<]*</string>.*?</visualElement>\n",
               "", s, flags=re.S)
    xml = "".join(caso_xml(r, d, -1100 + (i % 6) * 200, -1280 + (i // 6) * 120)
                  for i, (r, d) in enumerate(testes))
    assert "  </visualElements>" in s
    s = s.replace("  </visualElements>", xml + "  </visualElements>", 1)
    open(destino, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    entrada = sys.argv[1] if len(sys.argv) > 1 else "CPU_RISCV.dig"
    injetar(entrada, entrada)
    print(f"{len(testes)} testes vetoriais colocados em {entrada}")