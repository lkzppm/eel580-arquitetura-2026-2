# vetorial.py: codificação e modelo de referência das instruções vetoriais

# ---------- codificação (tabela do relatório) ----------
VS = {4: 0b00, 8: 0b01, 16: 0b10, 32: 0b11}      # largura do campo -> bits vs
F3 = {"add": 0b000, "sub": 0b000, "sll": 0b001, "srl": 0b101}

def lui(rd, imm20):
    return ((imm20 & 0xFFFFF) << 12) | (rd << 7) | 0b0110111

def addi(rd, rs1, imm):
    return ((imm & 0xFFF) << 20) | (rs1 << 15) | (0b000 << 12) | (rd << 7) | 0b0010011

def li(rd, valor):
    """carrega uma constante de 32 bits em rd: lui + addi"""
    valor &= 0xFFFFFFFF
    alto = (valor + 0x800) >> 12            # +0x800 compensa o sinal do addi
    baixo = valor - (alto << 12)
    return [lui(rd, alto), addi(rd, rd, baixo)]

def vR(op, w, rd, rs1, rs2):
    """vadd/vsub/vsll/vsrl.w rd, rs1, rs2   (opcode 0x0B)"""
    sub = 1 if op == "sub" else 0
    funct7 = (0 << 6) | (sub << 5) | (0b000 << 2) | VS[w]
    return (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (F3[op] << 12) | (rd << 7) | 0b0001011

def vI(op, w, rd, rs1, imm):
    """vaddi/vslli/vsrli.w rd, rs1, imm   (opcode 0x2B, imediato de 10 bits)"""
    campo = (VS[w] << 10) | (imm & 0x3FF)    # vs nos bits 31:30, imediato nos 29:20
    return (campo << 20) | (rs1 << 15) | (F3[op] << 12) | (rd << 7) | 0b0101011

def vauipc(w, rd, imm18):
    """vauipc.w rd, imm18   (opcode 0x5B)"""
    return (VS[w] << 30) | ((imm18 & 0x3FFFF) << 12) | (rd << 7) | 0b1011011

HALT = 0x6F    # jal x0, 0

# ---------- modelo de referência: o resultado certo, em Python ----------
def modelo(op, a, b, w):
    """aplica op em cada campo de w bits de a e b (sem vai-um entre campos)"""
    mascara = (1 << w) - 1
    r = 0
    for k in range(32 // w):
        fa = (a >> (w * k)) & mascara
        fb = (b >> (w * k)) & mascara
        if op == "add":
            c = (fa + fb) & mascara
        elif op == "sub":
            c = (fa - fb) & mascara
        elif op == "sll":
            c = (fa << (fb % w)) & mascara       # desloca fb módulo w
        else:  # srl
            c = fa >> (fb % w)
        r |= c << (w * k)
    return r
def modelo_cf(op, a, b, w):
    """como modelo(), mas devolve também carry e overflow (8 bits cada).
    O bit i vale para o campo cujo ÚLTIMO nibble é o nibble i."""
    mascara = (1 << w) - 1
    res = car = ovf = 0
    for k in range(32 // w):
        fa = (a >> (w * k)) & mascara
        fb = (b >> (w * k)) & mascara
        if op == "add":
            t = fa + fb
            sa, sb = fa >> (w - 1), fb >> (w - 1)
        else:  # sub: fa + ~fb + 1
            t = fa + ((~fb) & mascara) + 1
            sa, sb = fa >> (w - 1), (fb >> (w - 1)) ^ 1
        r = t & mascara
        c = (t >> w) & 1
        o = int(sa == sb and (r >> (w - 1)) != sa)
        pos = (w // 4) * (k + 1) - 1             # nibble final do campo
        car |= c << pos
        ovf |= o << pos
        res |= r << (w * k)
    return res, car, ovf
def replica(imm, w):
    """o imediato (só os w bits baixos) repetido em todos os campos"""
    campo = imm & ((1 << w) - 1)
    return sum(campo << (w * k) for k in range(32 // w))
# ---------- instruções escalares usadas nos testes de pipeline ----------
def add(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (0b000 << 12) | (rd << 7) | 0b0110011

def lw(rd, rs1, imm):
    return ((imm & 0xFFF) << 20) | (rs1 << 15) | (0b010 << 12) | (rd << 7) | 0b0000011

def sw(rs2, rs1, imm):
    return (((imm >> 5) & 0x7F) << 25) | (rs2 << 20) | (rs1 << 15) | (0b010 << 12) \
           | ((imm & 0x1F) << 7) | 0b0100011
# ---------- conferência com os exemplos da tabela do relatório ----------
if __name__ == "__main__":
    print(f"vadd.8  x3,x1,x2 = {vR('add', 8, 3, 1, 2):08X}   (esperado 0220818B)")
    print(f"vsub.16 x3,x1,x2 = {vR('sub', 16, 3, 1, 2):08X}   (esperado 4420818B)")
    print(f"vaddi.8 x1,x0,5  = {vI('add', 8, 1, 0, 5):08X}   (esperado 405000AB)")
    print(f"vauipc.8 x5,1    = {vauipc(8, 5, 1):08X}   (esperado 400012DB)")