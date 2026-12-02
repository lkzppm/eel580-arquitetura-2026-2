# Programas .hex do grupo (../cpu/program.hex e ../cpu/programas/*.hex), com HALT no fim.
import sys, pathlib; sys.path.insert(0, '.')
from run import *
cpu = pathlib.Path('..') / '..' / 'cpu'
arqs = [cpu / 'program.hex'] + sorted((cpu / 'programas').glob('*.hex'))
ok = 0
for f in arqs:
    prog = [int(l, 16) for l in open(f) if l.strip()]
    ok += run(prog + [HALT], str(f.relative_to(cpu)))
print(f"{ok}/{len(arqs)}")
