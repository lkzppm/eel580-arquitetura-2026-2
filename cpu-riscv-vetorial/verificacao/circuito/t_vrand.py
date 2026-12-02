"""Programas aleatórios que misturam as 8 instruções vetoriais (nas 4 larguras) com
as 21 escalares da CPU base. Cada programa roda no circuito montado a partir do
CPU_RISCV.dig (top.v) e o estado final inteiro (32 registradores, 256 palavras de
memória) é comparado com o modelo de referência.

Uso: python3 t_vrand.py N seed      (depois de python3 prep.py)
"""
import sys, random, collections
sys.path.insert(0, '.')
from run import *
import pathlib
sys.path.insert(0, str(pathlib.Path('.').resolve().parent))
from vetorial import vR, vI, vauipc

e = enc
W = [4, 8, 16, 32]


def gen(rng, L=60):
    regs = list(range(0, 9))
    r = lambda: rng.choice(regs)
    rd = lambda: rng.choice(regs[1:] + [0])
    p = []
    while len(p) < L:
        k = rng.random()
        if k < 0.22:
            p.append(vR(rng.choice(['add', 'sub', 'sll', 'srl']), rng.choice(W), rd(), r(), r()))
        elif k < 0.34:
            p.append(vI(rng.choice(['add', 'sll', 'srl']), rng.choice(W), rd(), r(), rng.randint(-512, 511)))
        elif k < 0.38:
            p.append(vauipc(rng.choice(W), rd(), rng.getrandbits(18)))
        elif k < 0.50:
            p.append(e[rng.choice(['add', 'sub', 'and', 'or', 'xor', 'sll', 'srl'])](rd(), r(), r()))
        elif k < 0.60:
            op = rng.choice(['addi', 'andi', 'ori', 'xori', 'slli', 'srli'])
            p.append(e[op](rd(), r(), rng.randint(-2048, 2047)))
        elif k < 0.68:
            p.append(e['lw'](rd(), 0, 4 * rng.randint(0, 15)))
        elif k < 0.76:
            p.append(e['sw'](r(), 0, 4 * rng.randint(0, 15)))
        elif k < 0.81:
            p.append(e[rng.choice(['lui', 'auipc'])](rd(), rng.getrandbits(20) << 12))
        elif k < 0.91:
            p.append(e[rng.choice(['beq', 'bne'])](r(), r(), 4 * rng.randint(1, 4)))
        elif k < 0.95:
            p.append(e['jal'](rd(), 4 * rng.randint(1, 4)))
        else:
            p += [e['auipc'](10, 0), e['jalr'](rd(), 10, 4 * rng.randint(2, 5))]
    return p + [HALT] * 6


N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
import rv
rng = random.Random(seed); fails = 0; nvec = 0
for t in range(N):
    while True:
        p = gen(rng)
        try:
            golden(p); break
        except Exception:
            pass
    antes = rv.VEXEC
    ok = run(p, f"vrand{t}", show=False)
    nvec += rv.VEXEC - antes
    if not ok:
        fails += 1
        if fails <= 3:
            run(p, f"vrand{t}")
import run as R
ins = 0; cov = [0, 0, 0, 0]
for steps, c, prog in R.COV:
    ins += steps; cov = [a + b for a, b in zip(cov, c)]
print(f"aleatorios com vetoriais: {N - fails}/{N} OK (seed {seed}); {ins} instrucoes executadas; "
      f"{nvec} delas vetoriais; ciclos com forwarding EX/MEM={cov[0]}, "
      f"MEM/WB={cov[1]}, stalls load-use={cov[2]}, desvios/saltos tomados={cov[3]}")
