"""Gera as figuras de simulacao a partir de execucoes no proprio Digital.

Cada cenario vira um caso de teste temporario num .dig sem os outros testes. Todas as
saidas esperadas ficam "X" (qualquer valor), menos a ultima linha, que pede um valor
impossivel de proposito: com isso o Digital falha o caso e imprime a tabela inteira com
os valores que simulou. Essa tabela e desenhada como diagrama de tempo.

Uso: DIGITAL=/caminho/Digital.jar python3 figuras_simulacao.py
"""
import os, re, subprocess, sys, pathlib, tempfile, shutil
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from casos_digital import HDR, row, load_prog, testcase_xml
from rv import enc as e, HALT
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

aqui = pathlib.Path(__file__).resolve().parent
cpu = aqui.parent / 'cpu'; fig = aqui.parent / 'figuras'
jar = os.environ.get('DIGITAL', str(aqui.parent.parent.parent / 'material/ferramentas/Digital/Digital.jar'))
EXTRA = ['Instruction', 'DebugPCWrite', 'DebugForwardA', 'DebugForwardB']
HDR2 = HDR + ' ' + ' '.join(EXTRA)
XX = ' X' * len(EXTRA)

def roda_no_digital(linhas):
    """linhas: lista de (texto_da_linha, eh_clock). Devolve lista de dicts com os valores do Digital."""
    base = (cpu / 'CPU_RISCV.dig').read_text(encoding='utf-8')
    base = re.sub(r'    <visualElement>\s*<elementName>Testcase</elementName>.*?</visualElement>\n', '', base, flags=re.S)
    dados = [HDR2] + [l for l, _ in linhas] + [row(pc=0xDEAD) + XX]   # sentinela: falha de proposito
    tmp = pathlib.Path(tempfile.mkdtemp())
    for v in cpu.glob('*.v'):
        shutil.copy(v, tmp)
    (tmp / 'T.dig').write_text(base.replace('  </visualElements>', testcase_xml('captura', '\n'.join(dados), 0, -2000) + '  </visualElements>', 1), encoding='utf-8')
    out = subprocess.run(['java', '-cp', jar, 'CLI', 'test', '-verbose', '-circ', str(tmp / 'T.dig')], capture_output=True, text=True).stdout
    shutil.rmtree(tmp)
    ls = [l for l in out.splitlines() if l.strip()]
    i = next(k for k, l in enumerate(ls) if l.startswith('Reset Enable'))
    cab = ls[i].split()
    res = []
    for l in ls[i + 1:i + 1 + len(linhas)]:
        res.append(dict(zip(cab, [int(v, 16) for v in l.split()])))
    assert len(res) == len(linhas)
    return res

def desenha(valores, clocks, sinais, titulo_png, arquivo, rotulos=None, marcas=()):
    n = len(valores)
    fig_, ax = plt.subplots(figsize=(7.4, 0.42 * len(sinais) + 0.9))
    y = 0
    for nome, tipo in reversed(sinais):
        if nome == 'Clock':
            for k in range(n):
                if clocks[k]:
                    ax.plot([k + 0.3, k + 0.3, k + 0.7, k + 0.7], [y, y + 0.6, y + 0.6, y], color='#333333', lw=0.8)
                else:
                    ax.plot([k, k + 1], [y, y], color='#333333', lw=0.8)
        elif tipo == 1:
            for k in range(n):
                v = valores[k][nome]
                ax.plot([k, k + 1], [y + 0.6 * v] * 2, color='#1f5fbf', lw=1.1)
                if k and valores[k - 1][nome] != v:
                    ax.plot([k, k], [y, y + 0.6], color='#1f5fbf', lw=1.1)
        else:
            k = 0
            while k < n:
                j = k
                while j + 1 < n and valores[j + 1][nome] == valores[k][nome]:
                    j += 1
                v = valores[k][nome]
                ax.add_patch(plt.Polygon([(k + 0.08, y + 0.3), (k + 0.2, y + 0.6), (j + 0.8, y + 0.6), (j + 0.92, y + 0.3),
                                          (j + 0.8, y), (k + 0.2, y)], closed=True, fc='#eef3fb', ec='#1f5fbf', lw=0.8))
                txt = (rotulos or {}).get(nome, lambda v: f'{v:X}')(v)
                if len(txt) * 0.2 <= (j - k + 1):
                    ax.text((k + j + 1) / 2, y + 0.3, txt, ha='center', va='center', fontsize=5.6, family='monospace')
                k = j + 1
        ax.text(-0.3, y + 0.3, nome, ha='right', va='center', fontsize=6.5, family='monospace')
        y += 1
    for k0, k1, txt in marcas:
        ax.axvspan(k0, k1, color='#fde9d9', alpha=0.6, zorder=0)
        ax.text((k0 + k1) / 2, y + 0.05, txt, ha='center', va='bottom', fontsize=6.2, color='#990000')
    ax.set_xlim(-0.2, n); ax.set_ylim(-0.3, y + 0.55)
    ax.set_xticks([k + 0.5 for k in range(n)]); ax.set_xticklabels([str(k + 1) for k in range(n)], fontsize=5.5)
    ax.set_yticks([]); ax.tick_params(axis='x', length=0)
    for s in ax.spines.values(): s.set_visible(False)
    plt.tight_layout(); plt.savefig(fig / arquivo); plt.savefig(titulo_png, dpi=110); plt.close()

# Cenario 1: pausa no meio do programa, carga assincrona das duas memorias, retomada
p1 = [e['addi'](1,0,1), e['addi'](1,1,1), e['addi'](1,1,1), e['addi'](1,1,1), e['addi'](0,0,0), e['addi'](0,0,0),
      e['addi'](0,0,0), e['addi'](0,0,0), e['lw'](3,0,8), e['addi'](4,0,1), e['addi'](2,0,2), HALT]
nova = e['addi'](4,0,0x55)
L = [(r + XX, False) for r in load_prog(p1)]
ini = len(L)
L += [(row(en=1) + XX, False)] + [(row(clk='C') + XX, True)] * 4
L += [(row(en=0) + XX, False)] + [(row(en=0, clk='C') + XX, True)] * 3
L += [(row(en=0, lai=0x24, ldi=nova) + XX, False), (row(en=0, lwi=1, lai=0x24, ldi=nova) + XX, False), (row(en=0, lai=0x24, ldi=nova) + XX, False)]
L += [(row(en=0, lad=8, ldd=0x2A) + XX, False), (row(en=0, lwd=1, lad=8, ldd=0x2A) + XX, False), (row(en=0, lad=8, ldd=0x2A) + XX, False)]
L += [(row(en=1) + XX, False)] + [(row(clk='C') + XX, True)] * 12
v = roda_no_digital(L)[ini:]
clk = [c for _, c in L[ini:]]
pausa0 = 5; pausa1 = pausa0 + 1 + 3 + 6
desenha(v, clk, [('Clock', 0), ('Enable', 1), ('LoadWrite_IM', 1), ('LoadWrite_DM', 1), ('PC', 32),
                 ('DebugX1', 32), ('DebugX3', 32), ('DebugX4', 32)],
        '/tmp/sim-pausa.png', 'sim-pausa-carga.svg', marcas=[(pausa0, pausa1, 'Enable = 0: PC e registradores parados; carga de IM e DM')])
resumo1 = {'PC_pausa': sorted(set(r['PC'] for r in v[pausa0:pausa1])), 'final': v[-1]}

# Cenario 2: programa de regressao (addi, sw, lw, add) com os sinais de depuracao
p2 = [int(l, 16) for l in (cpu / 'program.hex').read_text().split()] + [HALT]
L = [(r + XX, False) for r in load_prog(p2)]
ini = len(L)
L += [(row(en=1) + XX, False)] + [(row(clk='C') + XX, True)] * 10
v2 = roda_no_digital(L)[ini:]
clk2 = [c for _, c in L[ini:]]
mn = {0x02A00093: 'addi', 0x00102023: 'sw', 0x00002103: 'lw', 0x002101B3: 'add', HALT: 'jal'}
desenha(v2, clk2, [('Clock', 0), ('PC', 32), ('Instruction', 32), ('DebugPCWrite', 1), ('DebugForwardA', 2),
                   ('DebugForwardB', 2), ('DebugX1', 32), ('DebugX2', 32), ('DebugX3', 32)],
        '/tmp/sim-regressao.png', 'sim-regressao.svg', rotulos={'Instruction': lambda w: mn.get(w, f'{w:X}')}, marcas=[(4, 5, 'stall')])
print('pausa: PC durante a pausa =', [hex(x) for x in resumo1['PC_pausa']])
print('pausa: final x1..x4 =', [hex(resumo1['final'][f'DebugX{i}']) for i in range(1, 5)])
print('regressao:', [(k + 1, hex(r['PC']), r['DebugPCWrite'], r['DebugForwardA'], r['DebugForwardB'], hex(r['DebugX1']), hex(r['DebugX2']), hex(r['DebugX3'])) for k, r in enumerate(v2)])
