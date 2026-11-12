import subprocess, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rv import *
subprocess.run("iverilog -g2012 -o sim.vvp tb.v top.v rtl/*.v", shell=True, check=True)
COV = []
def run(prog, label, extra_cycles=40, show=True):
    x, mem, pc, steps = golden(prog)
    open('program.hex', 'w').write("\n".join(f"{w:08X}" for w in prog) + "\n")
    n = steps * 4 + extra_cycles
    subprocess.run(f"vvp -n sim.vvp +N={n} +H={pc:x}", shell=True, check=True, capture_output=True)
    st = {}
    for l in open('state.txt'):
        k, *v = l.split()
        if k == 'cov': st[k] = list(map(int, v)); continue
        v = v[0]
        try: st[k] = int(v, 16)
        except ValueError: st[k] = v
    bad = [f"x{i}: cpu={st[f'x{i}']} esperado={x[i]:#x}" for i in range(32) if st[f"x{i}"] != x[i]]
    bad += [f"mem[{i}]: cpu={st[f'm{i}']} esperado={mem[i]:#x}" for i in range(256) if st[f"m{i}"] != mem[i]]
    COV.append((steps, st['cov'], prog))
    if show: print(("OK  " if not bad else "FAIL"), label, ("" if not bad else bad[:6]))
    return not bad
