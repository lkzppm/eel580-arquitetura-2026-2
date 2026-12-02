"""Testes de módulo autoconferidos: compara a saída de cada módulo novo ou alterado
com o modelo de referência (vetorial.py), sem conferência visual.

Para cada módulo, gera um testbench com milhares de vetores, roda no Icarus Verilog
e compara linha a linha com o valor esperado calculado em Python.

Uso:  python3 t_modulos.py            (a partir desta pasta; precisa do iverilog)
"""
import pathlib, random, subprocess, sys, tempfile
aqui = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(aqui))
from vetorial import VS, F3, vR, vI, vauipc, modelo, modelo_cf, replica

CPU = aqui.parent / "cpu"
import os
BASE = pathlib.Path(os.environ.get("CPU_BASE", aqui.parent.parent / "cpu-riscv-pipeline" / "cpu"))  # CPU base (P1)
OP = {"add": 0b0010, "sub": 0b0110, "sll": 0b0100, "srl": 0b0101}
rnd = random.Random(580)
tmp = pathlib.Path(tempfile.mkdtemp())
resumo = []


def roda(nome, corpo, fontes, declaracoes):
    tb = tmp / f"{nome}.v"
    tb.write_text(f"module t;\n{declaracoes}\ninitial begin\n{corpo}\n$finish;\nend\nendmodule\n")
    exe = tmp / nome
    subprocess.run(["iverilog", "-g2005", "-o", str(exe), str(tb)] + [str(f) for f in fontes], check=True)
    out = subprocess.run(["vvp", "-n", str(exe)], capture_output=True, text=True, check=True).stdout
    return [l.split() for l in out.splitlines() if l.startswith("R ")]


def confere(nome, casos, obtidos, fmt):
    erros = [(c, o) for c, o in zip(casos, obtidos) if list(c[-1]) != [int(x, 16) for x in o[1:]]]
    ok = len(casos) - len(erros) if len(obtidos) == len(casos) else 0
    resumo.append((nome, ok, len(casos)))
    print(f"{'OK  ' if ok == len(casos) else 'FAIL'} {nome}: {ok}/{len(casos)}")
    for c, o in erros[:3]:
        print("     ", fmt(c), "obtido", o[1:])


# ── 1. ALU_Vetorial: resultado, carry e overflow por campo ───────────────
BORDA = [0, 1, 0xFFFFFFFF, 0x7FFFFFFF, 0x80000000, 0x7F80FF01, 0x01FF0123,
         0x88888888, 0x77777777, 0x0F0F0F0F, 0xF0F0F0F0, 0x00010001, 0x80008000]
casos = []
for op in OP:
    for w in VS:
        pares = [(a, b) for a in BORDA for b in BORDA] + \
                [(rnd.getrandbits(32), rnd.getrandbits(32)) for _ in range(500)]
        for a, b in pares:
            if op in ("add", "sub"):
                esp = modelo_cf(op, a, b, w)
            else:
                esp = (modelo(op, a, b, w), 0, 0)
            casos.append((op, w, a, b, esp))
corpo = "\n".join(f"A=32'h{a:08x}; B=32'h{b:08x}; Op=4'b{OP[op]:04b}; vs=2'b{VS[w]:02b}; #1 "
                  f'$display("R %h %h %h", Result, Carry, Overflow);' for op, w, a, b, _ in casos)
dec = "reg [31:0] A,B; reg [3:0] Op; reg [1:0] vs; wire [31:0] Result; wire [7:0] Carry, Overflow;\n" \
      "ALU_Vetorial u(.A(A),.B(B),.Op(Op),.vs(vs),.Result(Result),.Carry(Carry),.Overflow(Overflow));"
confere("ALU_Vetorial (resultado, carry e overflow)", casos,
        roda("alu", corpo, [CPU / "ALU_Vetorial.v"], dec),
        lambda c: f"v{c[0]}.{c[1]} a={c[2]:08x} b={c[3]:08x} esperado={[hex(x) for x in c[4]]}")

# ── 2. ImmediateGenerator_Vetorial + ImmediateMux_32 ─────────────────────
def sx10(v):
    return v - 1024 if v & 512 else v

casos = []
for w in VS:
    for imm in range(1024):                               # todos os imediatos de 10 bits
        ins = vI(rnd.choice(["add", "sll", "srl"]), w, rnd.randrange(32), rnd.randrange(32), imm)
        casos.append((ins, (replica(sx10(imm) & 0xFFFFFFFF, w), 1)))
    for _ in range(256):                                  # vauipc: 18 bits sem sinal, << 12
        imm = rnd.getrandbits(18)
        casos.append((vauipc(w, rnd.randrange(32), imm), ((imm << 12) & 0xFFFFFFFF, 1)))
for _ in range(512):                                      # escalares e vetoriais R: IsVec = 0
    op = rnd.choice([0x13, 0x03, 0x23, 0x33, 0x37, 0x17, 0x67, 0x6F, 0x63, 0x0B])
    casos.append(((rnd.getrandbits(25) << 7) | op, (0xA5A5A5A5, 0)))
corpo = "\n".join(f"I=32'h{ins:08x}; #1 $display(\"R %h %h\", Imm, IsVec);" for ins, _ in casos)
dec = "reg [31:0] I; wire [31:0] ImmV, Imm; wire IsVec;\n" \
      "ImmediateGenerator_Vetorial g(.Instruction(I),.Immediate(ImmV),.IsVec(IsVec));\n" \
      "ImmediateMux_32 m(.IsVec(IsVec),.ImmVector(ImmV),.ImmScalar(32'hA5A5A5A5),.Immediate(Imm));"
confere("ImmediateGenerator_Vetorial + ImmediateMux_32", casos,
        roda("imm", corpo, [CPU / "ImmediateGenerator_Vetorial.v", CPU / "ImmediateMux_32.v"], dec),
        lambda c: f"ins={c[0]:08x} esperado={[hex(x) for x in c[1]]}")

# ── 3. Decodificador e controle: as 8 instruções vetoriais nas 4 larguras ─
SAIDAS = "RegWrite ALUSrc MemRead MemWrite MemToReg Branch Jump"
dec = ("reg [31:0] I; wire [6:0] opcode, funct7; wire [4:0] rs1, rs2, rd; wire [2:0] funct3;\n"
       "wire U1, U2, RegWrite, ALUSrc, MemRead, MemWrite, MemToReg, Branch, Jump; wire [1:0] ALUOp;\n"
       "wire [7:0] ALUControl;\n"
       "InstructionDecoder_32 d(.Instruction(I),.opcode(opcode),.rs1(rs1),.rs2(rs2),.rd(rd),"
       ".funct3(funct3),.funct7(funct7),.UsesRs1(U1),.UsesRs2(U2));\n"
       "ControlUnit_32 c(.opcode(opcode),.RegWrite(RegWrite),.ALUSrc(ALUSrc),.MemRead(MemRead),"
       ".MemWrite(MemWrite),.MemToReg(MemToReg),.Branch(Branch),.Jump(Jump),.ALUOp(ALUOp));\n"
       "ALUControl_32 a(.ALUOp(ALUOp),.opcode(opcode),.funct3(funct3),.funct7(funct7),.ALUControl(ALUControl));")
fmt_ctl = '$display("R %h %h %h %h %h %h %h %h %h %h %h", ALUControl, RegWrite, ALUSrc, MemRead, ' \
          'MemWrite, MemToReg, Branch, Jump, U1, U2, rd);'
casos = []
for w in VS:
    for _ in range(40):
        rd, r1, r2 = (rnd.randrange(32) for _ in range(3))
        for op in OP:                                     # formato R
            casos.append((vR(op, w, rd, r1, r2), (VS[w] << 6 | 1 << 4 | OP[op], 1, 0, 0, 0, 0, 0, 0, 1, 1, rd)))
        for op in ("add", "sll", "srl"):                  # formato I
            casos.append((vI(op, w, rd, r1, rnd.getrandbits(10)),
                          (VS[w] << 6 | 1 << 4 | OP[op], 1, 1, 0, 0, 0, 0, 0, 1, 0, rd)))
        casos.append((vauipc(w, rd, rnd.getrandbits(18)),   # formato U
                      (VS[w] << 6 | 1 << 4 | OP["add"], 1, 1, 0, 0, 0, 0, 0, 0, 0, rd)))
corpo = "\n".join(f"I=32'h{ins:08x}; #1 {fmt_ctl}" for ins, _ in casos)
confere("InstructionDecoder_32 + ControlUnit_32 + ALUControl_32 (vetoriais)", casos,
        roda("ctl", corpo, [CPU / f for f in ("InstructionDecoder_32.v", "ControlUnit_32.v", "ALUControl_32.v")], dec),
        lambda c: f"ins={c[0]:08x} esperado={[hex(x) for x in c[1]]}")

# ── 4. Regressão: as escalares decodificam igual à CPU base ──────────────
if BASE.is_dir():
    F3OK = {0x33: [0, 1, 4, 5, 6, 7], 0x13: [0, 1, 4, 5, 6, 7], 0x03: [2], 0x23: [2],
            0x67: [0], 0x63: [0, 1], 0x37: None, 0x17: None, 0x6F: None}
    def escalar():
        """instrução escalar válida do subconjunto, com campos aleatórios"""
        op = rnd.choice(list(F3OK))
        ins = rnd.getrandbits(32) & ~0x7F | op
        if F3OK[op] is not None:
            f3 = rnd.choice(F3OK[op])
            ins = ins & ~(7 << 12) | f3 << 12
            if op == 0x33:
                ins = ins & 0x01FFFFFF | ((rnd.choice([0, 0x20]) if f3 in (0,) else 0) << 25)
            if op == 0x13 and f3 in (1, 5):
                ins = ins & 0x01FFFFFF                    # slli/srli: funct7 = 0
        return ins
    instr = [escalar() for _ in range(2000)]
    corpo = "\n".join(f"I=32'h{i:08x}; #1 {fmt_ctl}" for i in instr)
    dec_base = dec.replace("wire [7:0] ALUControl", "wire [3:0] ALUControl")
    tmpb = tmp / "base"; tmpb.mkdir()
    for f in ("InstructionDecoder_32.v", "ControlUnit_32.v", "ALUControl_32.v"):
        (tmpb / f).write_text((BASE / f).read_text())
    base = roda("ctl_base", corpo, [tmpb / f for f in ("InstructionDecoder_32.v", "ControlUnit_32.v", "ALUControl_32.v")], dec_base)
    novo = roda("ctl_novo", corpo, [CPU / f for f in ("InstructionDecoder_32.v", "ControlUnit_32.v", "ALUControl_32.v")], dec)
    # na CPU vetorial o ALUControl tem 8 bits; nas escalares os 4 de cima devem ser 0
    casos = [(i, tuple(int(x, 16) for x in b[1:])) for i, b in zip(instr, base)]
    confere("Decodificação das escalares igual à CPU base", casos, novo,
            lambda c: f"ins={c[0]:08x} base={[hex(x) for x in c[1]]}")
else:
    print("(CPU base não encontrada ao lado: regressão de decodificação pulada)")

total = sum(n for _, _, n in resumo); ok = sum(o for _, o, _ in resumo)
print(f"\nmódulos: {ok}/{total} vetores conferem com o modelo")
sys.exit(0 if ok == total else 1)
