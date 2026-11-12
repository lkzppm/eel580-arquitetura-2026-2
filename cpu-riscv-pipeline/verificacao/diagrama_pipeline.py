"""Gera figuras/pipeline-hazards.svg: ocupacao do pipeline reconstruida dos sinais
reais do circuito (PC, PCWrite da unidade de hazard e TakeBranch), simulados no Icarus."""
import subprocess, sys, pathlib
sys.path.insert(0, '.')
from rv import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
e = enc
prog = [(e['addi'](1,0,5), 'addi x1, x0, 5'), (e['sw'](1,0,8), 'sw   x1, 8(x0)'), (e['lw'](2,0,8), 'lw   x2, 8(x0)'),
        (e['add'](3,2,1), 'add  x3, x2, x1'), (e['beq'](3,3,12), 'beq  x3, x3, +12'), (e['addi'](4,0,1), 'addi x4, x0, 1'),
        (e['addi'](4,0,2), 'addi x4, x0, 2'), (e['addi'](4,3,0), 'addi x4, x3, 0'), (HALT, 'jal  x0, 0')]
open('program.hex','w').write("\n".join(f"{w:08X}" for w,_ in prog)+"\n")
N = 16
V = 13   # ciclos exibidos
subprocess.run("iverilog -g2012 -o trace.vvp tb_trace.v top.v rtl/*.v", shell=True, check=True)
subprocess.run(f"vvp -n trace.vvp +N={N}", shell=True, check=True, capture_output=True)
tr = [l.split() for l in open('trace.txt')]
# reconstrucao: cada busca vira uma "ocorrencia" (linha do diagrama)
occ = []           # (pc, [(ciclo, estagio)], descartada)
IF = ID = EX = MEM = WB = None
segura = False
for c, pc, stall, flush, ex_pc, ex_op in tr:
    c = int(c); pc = int(pc, 16); stall = stall == '1'; flush = flush == '1'
    if not segura:
        occ.append([pc, [], False]); IF = len(occ) - 1
    for st, k in (('IF', IF), ('ID', ID), ('EX', EX), ('MEM', MEM), ('WB', WB)):
        if k is not None: occ[k][1].append((c, st))
    # confere a reconstrucao com o registrador ID/EX real
    if EX is not None: assert occ[EX][0] == int(ex_pc, 16), (c, occ[EX][0], ex_pc)
    else: assert int(ex_op) == 0, (c, ex_op)
    if flush:
        for k in (IF, ID):
            if k is not None: occ[k][2] = True
    WB, MEM = MEM, EX
    EX = None if (stall or flush) else ID
    ID = None if flush else (ID if stall else IF)
    segura = stall and not flush
names = {4*i: s for i, (_, s) in enumerate(prog)}
cores = {'IF': '#cfe2f3', 'ID': '#d9ead3', 'EX': '#fff2cc', 'MEM': '#fce5cd', 'WB': '#ead1dc'}
HALT_PC = 4 * (len(prog) - 1)
rows = [o for o in occ if o[1] and o[0] < HALT_PC and o[1][0][0] < V]
fig, ax = plt.subplots(figsize=(7.4, 0.36 * len(rows) + 0.9))
for r, (pc, cells, desc) in enumerate(rows):
    prev = None
    for c, st in cells:
        if c >= V: continue
        repetido = prev == (st)
        fc = '#eeeeee' if desc else cores[st]
        ax.add_patch(Rectangle((c, -r - 0.9), 0.96, 0.8, facecolor=fc, edgecolor='#999999', lw=0.6, hatch='///' if repetido else None))
        ax.text(c + 0.48, -r - 0.5, st, ha='center', va='center', fontsize=6.3, color='#888888' if desc else 'black')
        prev = st
    rot = f"{pc:#04x}  {names.get(pc, '?')}" + ("   (descartada)" if desc else "")
    ax.text(-0.2, -r - 0.5, rot, ha='right', va='center', fontsize=6.5, family='monospace', color='#888888' if desc else 'black')
for c, pc, stall, flush, ex_pc, _ in tr:
    c = int(c)
    if c >= V or int(ex_pc, 16) == HALT_PC: continue
    if stall == '1': ax.text(c + 0.48, 0.25, 'stall', ha='center', fontsize=6, color='#b45f06')
    if flush == '1': ax.text(c + 0.48, 0.25, 'flush', ha='center', fontsize=6, color='#990000')
ax.set_xlim(-0.1, V); ax.set_ylim(-len(rows) - 0.2, 0.7)
ax.set_xticks([c + 0.48 for c in range(V)]); ax.set_xticklabels([f'ciclo {c + 1}' if c == 0 else str(c + 1) for c in range(V)], fontsize=6.5)
ax.xaxis.set_ticks_position('top'); ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(axis='x', length=0)
plt.tight_layout()
out = pathlib.Path('..') / 'figuras' / 'pipeline-hazards.svg'
plt.savefig(out); plt.savefig('/tmp/pipe.png', dpi=110); print('gerado', out)
for o in rows: print(f"{o[0]:#04x}", o[1], 'DESC' if o[2] else '')
