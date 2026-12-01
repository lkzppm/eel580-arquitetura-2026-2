"""Gera figuras/pipeline-vetorial.svg: ocupação do pipeline com instruções vetoriais,
reconstruída dos sinais reais do circuito (PC, PCWrite da unidade de hazard, TakeBranch e
os seletores de forwarding), simulados no Icarus a partir do top.v gerado do .dig.
Uso: python3 diagrama_pipeline.py   (depois de python3 prep.py)"""
import subprocess, sys, pathlib
sys.path.insert(0, '.')
from rv import *
sys.path.insert(0, str(pathlib.Path('.').resolve().parent))
from vetorial import vR, vI, vauipc
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams['font.family'] = ['Liberation Sans', 'DejaVu Sans']
e = enc
prog = [(vI('add', 8, 1, 0, 5), 'vaddi.8  x1, x0, 5'),
        (vR('add', 8, 2, 1, 1), 'vadd.8   x2, x1, x1'),
        (e['sw'](2, 0, 0), 'sw       x2, 0(x0)'),
        (e['lw'](3, 0, 0), 'lw       x3, 0(x0)'),
        (vR('sub', 8, 4, 1, 3), 'vsub.8   x4, x1, x3'),
        (vauipc(16, 5, 1), 'vauipc.16 x5, 1   '),
        (vR('sll', 4, 6, 4, 2), 'vsll.4   x6, x4, x2'),
        (HALT, 'jal      x0, 0')]
open('program.hex', 'w').write("\n".join(f"{w:08X}" for w, _ in prog) + "\n")
N = 16
V = 13   # ciclos exibidos
subprocess.run("iverilog -g2012 -o trace.vvp tb_trace.v top.v rtl/*.v", shell=True, check=True)
subprocess.run(f"vvp -n trace.vvp +N={N}", shell=True, check=True, capture_output=True)
tr = [l.split() for l in open('trace.txt')]
occ = []
IF = ID = EX = MEM = WB = None
segura = False
for c, pc, stall, flush, ex_pc, ex_op, fa, fb in tr:
    c = int(c); pc = int(pc, 16); stall = stall == '1'; flush = flush == '1'
    if not segura:
        occ.append([pc, [], False]); IF = len(occ) - 1
    for st, k in (('IF', IF), ('ID', ID), ('EX', EX), ('MEM', MEM), ('WB', WB)):
        if k is not None: occ[k][1].append((c, st))
    if EX is not None: assert occ[EX][0] == int(ex_pc, 16), (c, occ[EX][0], ex_pc)
    if flush:
        for k in (IF, ID):
            if k is not None: occ[k][2] = True
    WB, MEM = MEM, EX
    EX = None if (stall or flush) else ID
    ID = None if flush else (ID if stall else IF)
    segura = stall and not flush
names = {4 * i: s for i, (_, s) in enumerate(prog)}
cores = {'IF': '#cfe2f3', 'ID': '#d9ead3', 'EX': '#fff2cc', 'MEM': '#fce5cd', 'WB': '#ead1dc'}
HALT_PC = 4 * (len(prog) - 1)
rows = [o for o in occ if o[1] and o[0] < HALT_PC and o[1][0][0] < V]
fig, ax = plt.subplots(figsize=(7.4, 0.42 * len(rows) + 1.1))
for r, (pc, cells, desc) in enumerate(rows):
    prev = None
    for c, st in cells:
        if c >= V: continue
        repetido = prev == st
        vet = names.get(pc, '').startswith('v')
        ax.add_patch(Rectangle((c, -r - 0.9), 0.96, 0.8, facecolor=cores[st], edgecolor='#c00000' if vet and st == 'EX' else '#999999',
                               lw=1.2 if vet and st == 'EX' else 0.6, hatch='///' if repetido else None))
        ax.text(c + 0.48, -r - 0.5, st, ha='center', va='center', fontsize=7.2)
        prev = st
    ax.text(-0.2, -r - 0.5, f"{pc:#04x}  {names.get(pc, '?')}", ha='right', va='center', fontsize=7.6, family='monospace')
nome_fwd = {'2': 'EX/MEM', '1': 'MEM/WB'}
for c, pc, stall, flush, ex_pc, _, fa, fb in tr:
    c = int(c)
    if c >= V or int(ex_pc, 16) == HALT_PC: continue
    if stall == '1': ax.text(c + 0.48, 0.25, 'stall', ha='center', fontsize=7, color='#b45f06')
    if flush == '1': ax.text(c + 0.48, 0.25, 'flush', ha='center', fontsize=6, color='#990000')
    if fa in nome_fwd and fa == fb:
        marcas = [f"A,B ←\n{nome_fwd[fa]}"]
    else:
        marcas = [m for m in (f"A ←\n{nome_fwd[fa]}" if fa in nome_fwd else '',
                              f"B ←\n{nome_fwd[fb]}" if fb in nome_fwd else '') if m]
    if marcas: ax.text(c + 0.48, 0.25, "\n".join(marcas), ha='center', va='bottom', fontsize=6.0, color='#1f5fbf', linespacing=1.1)
ax.set_xlim(-0.1, V); ax.set_ylim(-len(rows) - 0.2, 1.05)
ax.set_xticks([c + 0.48 for c in range(V)])
ax.set_xticklabels([f'ciclo {c + 1}' if c == 0 else str(c + 1) for c in range(V)], fontsize=6.5)
ax.xaxis.set_ticks_position('top'); ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(axis='x', length=0, pad=1)
plt.tight_layout()
out = pathlib.Path('..').resolve().parent / 'figuras' / 'pipeline-vetorial.svg'
plt.savefig(out); plt.savefig('/tmp/pipe.png', dpi=130); print('gerado', out)
for o in rows: print(f"{o[0]:#04x}", o[1])
for l in tr: print(*l)
