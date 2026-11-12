import sys,random,subprocess; sys.path.insert(0,'.')
import run as R
from rv import *
exec(open('t_rand.py').read().split('N=int')[0])
subprocess.run("iverilog -g2012 -o simp.vvp tb_pause.v top.v rtl/*.v",shell=True,check=True)
rng=random.Random(11); good=0; held=0; N=150
for t in range(N):
    while True:
        p=gen(rng)
        try: x,mem,pc,steps=golden(p); break
        except Exception: pass
    open('program.hex','w').write("\n".join(f"{w:08X}" for w in p)+"\n")
    subprocess.run(f"vvp -n simp.vvp +N={steps*4+40} +S={t+1}",shell=True,check=True,capture_output=True)
    st=dict(l.split() for l in open('state.txt'))
    okx=all(int(st[f"x{i}"],16)==x[i] for i in range(32)) and all(int(st[f"m{i}"],16)==mem[i] for i in range(256))
    good+=okx; held+= st['hold']=='1'
print(f"pausas aleatorias: estado final correto {good}/{N}, estado congelado durante a pausa {held}/{N}")
