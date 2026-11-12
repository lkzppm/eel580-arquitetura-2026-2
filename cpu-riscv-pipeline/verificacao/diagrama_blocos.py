"""Gera figuras/diagrama-blocos.svg: os 23 modulos agrupados por estagio, com as
ligacoes de controle de hazard. As ligacoes desenhadas foram conferidas no netlist
extraido do CPU_RISCV.dig (netlist.py)."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(7.4, 5.0)); ax.set_xlim(0, 120); ax.set_ylim(0, 64); ax.axis('off')
est = [('IF', 2, 18), ('ID', 26, 20), ('EX', 52, 24), ('MEM', 82, 14), ('WB', 102, 14)]
for n, x, w in est:
    ax.add_patch(FancyBboxPatch((x, 4), w, 50, boxstyle='round,pad=0.3', fc='#f7f7f7', ec='#cccccc', lw=0.8))
    ax.text(x + w / 2, 56, n, ha='center', fontsize=9, weight='bold')
regs = [('IF/ID', 21.5), ('ID/EX', 47.5), ('EX/MEM', 78), ('MEM/WB', 97.5)]
for n, x in regs:
    ax.add_patch(FancyBboxPatch((x, 4), 2.6, 50, boxstyle='square,pad=0', fc='#b7b7b7', ec='#666666'))
    ax.text(x + 1.3, 2, n, ha='center', fontsize=6.5)
def caixa(x, y, w, t, cor='#ffffff', h=3.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.2', fc=cor, ec='#444444', lw=0.8))
    ax.text(x + w / 2, y + h / 2, t.replace('_32', ''), ha='center', va='center', fontsize=6.3, family='monospace')
    return (x, y, w, h)
H = '#fde9d9'; C = '#e7eefa'
b = {}
b['NPC'] = caixa(3, 44, 15, 'NextPCMux_32')
b['PC'] = caixa(3, 36, 15, 'ProgramCounter_32')
b['ADD'] = caixa(3, 28, 15, 'PC_Adder_32')
b['IM'] = caixa(3, 18, 15, 'InstructionMemory_32', h=5)
b['HDU'] = caixa(27, 46, 18, 'HazardDetectionUnit_32', H)
b['DEC'] = caixa(27, 38, 18, 'InstructionDecoder_32')
b['CU'] = caixa(27, 31, 18, 'ControlUnit_32', C)
b['IMM'] = caixa(27, 24, 18, 'ImmediateGenerator_32')
b['RF'] = caixa(27, 14, 18, 'RegisterFile_32', h=6)
b['BJU'] = caixa(53, 46, 22, 'BranchJumpUnit_32', H)
b['FWD'] = caixa(53, 39, 22, 'ForwardingUnit_32', H)
b['FA'] = caixa(53, 32, 10, 'ForwardAMux')
b['FB'] = caixa(65, 32, 10, 'ForwardBMux')
b['AM'] = caixa(53, 25, 10, 'ALUInputAMux')
b['SM'] = caixa(65, 25, 10, 'ALUSrcMux')
b['ALUC'] = caixa(53, 18, 22, 'ALUControl_32', C)
b['ALU'] = caixa(58, 9, 12, 'ALU_32', '#fff2cc', h=5)
b['DM'] = caixa(83, 18, 12, 'DataMemory_32', h=5)
b['WBM'] = caixa(103, 18, 12, 'WriteBackMux_32', h=5)
def seta(p, q, cor='#333333', ls='-', rad=0.0, lw=1.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=9, color=cor, ls=ls, lw=lw, connectionstyle=f'arc3,rad={rad}'))
r = '#990000'; f = '#1f5fbf'; g = '#2e7d32'
seta((64, 49.8), (10.5, 47.8), r, rad=0.1)          # TakeBranch/TargetPC -> NextPCMux
ax.text(41, 51.6, 'TakeBranch: flush IF/ID e ID/EX', color=r, fontsize=6.5, ha='center')
seta((27, 48), (18, 38.5), '#b45f06', rad=0.1)   # PCWrite
ax.text(20.3, 41, 'stall', color='#b45f06', fontsize=6.5, ha='center')
seta((79.3, 30), (75.2, 33.8), f, rad=0.0, lw=1.1)      # EX/MEM -> forward
ax.text(79.5, 27.5, 'EX/MEM → EX', color=f, fontsize=6.5, ha='center')
seta((109, 23.6), (70, 35.8), f, rad=0.3, lw=1.1)     # MEM/WB -> forward
ax.text(100, 37.5, 'MEM/WB → EX', color=f, fontsize=6.5, ha='center')
seta((106, 18), (40, 14), g, rad=-0.18)              # WB -> RF
ax.text(78, 6.5, 'WriteBackData → banco (e bypass WB → ID)', color=g, fontsize=6.5, ha='center')
seta((10.5, 12), (10.5, 18), '#555555'); ax.text(10.5, 11.5, 'LoadWrite_IM\nLoadAddress_IM\nLoadData_IM', fontsize=5.8, ha='center', va='top')
seta((89, 12), (89, 18), '#555555'); ax.text(89, 11.5, 'LoadWrite_DM\nLoadAddress_DM\nLoadData_DM', fontsize=5.8, ha='center', va='top')
ax.text(60, 62, 'Enable e Reset chegam a PC, aos quatro registradores de pipeline, ao banco e às memórias', fontsize=6.8, ha='center', style='italic')
plt.tight_layout(); plt.savefig('../figuras/diagrama-blocos.svg'); plt.savefig('/tmp/blocos.png', dpi=100)
