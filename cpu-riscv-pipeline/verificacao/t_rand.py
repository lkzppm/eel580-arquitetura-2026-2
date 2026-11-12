import sys,random; sys.path.insert(0,'.')
from run import *
e=enc
def gen(rng,L=60):
    regs=list(range(0,9))
    r=lambda: rng.choice(regs)
    rd=lambda: rng.choice(regs[1:]+[0])
    p=[]
    while len(p)<L:
        k=rng.random(); n=len(p)
        if k<0.30: p.append(e[rng.choice(['add','sub','and','or','xor','sll','srl'])](rd(),r(),r()))
        elif k<0.50: op=rng.choice(['addi','andi','ori','xori','slli','srli']); p.append(e[op](rd(),r(),rng.randint(-2048,2047)))
        elif k<0.58: p.append(e['lw'](rd(),0,4*rng.randint(0,15)))
        elif k<0.66: p.append(e['sw'](r(),0,4*rng.randint(0,15)))
        elif k<0.70: p+= [e['andi'](9,r(),0x3c), e['lw'](rd(),9,0)]
        elif k<0.73: p+= [e['andi'](9,r(),0x3c), e['sw'](r(),9,4)]
        elif k<0.78: p.append(e[rng.choice(['lui','auipc'])](rd(),rng.getrandbits(20)<<12))
        elif k<0.88: p.append(e[rng.choice(['beq','bne'])](r(),r(),4*rng.randint(1,4)))
        elif k<0.93: p.append(e['jal'](rd(),4*rng.randint(1,4)))
        else: p+= [e['auipc'](10,0), e['jalr'](rd(),10,4*rng.randint(2,5))]
    return p+[HALT]*6
N=int(sys.argv[1]) if len(sys.argv)>1 else 300
seed=int(sys.argv[2]) if len(sys.argv)>2 else 1
rng=random.Random(seed); fails=0
for t in range(N):
    while True:
        p=gen(rng)
        try: golden(p); break
        except Exception: pass
    if not run(p,f"rand{t}",show=False):
        fails+=1
        if fails<=3: run(p,f"rand{t}")
import collections
import run as R
tot=collections.Counter(); ins=0; cov=[0,0,0,0]
for steps,c,prog in R.COV:
    ins+=steps; cov=[a+b for a,b in zip(cov,c)]
print(f"aleatorios: {N-fails}/{N} OK (seed {seed}); {ins} instrucoes executadas; ciclos com forwarding EX/MEM={cov[0]}, MEM/WB={cov[1]}, stalls load-use={cov[2]}, desvios/saltos tomados={cov[3]}")
