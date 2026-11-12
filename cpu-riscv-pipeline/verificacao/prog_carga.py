import sys; sys.path.insert(0, '.')
from rv import *
e = enc
p = [e['addi'](1,0,1), e['addi'](0,0,0), e['addi'](0,0,0), e['addi'](0,0,0), e['lw'](3,0,8), e['addi'](4,0,1), e['addi'](2,0,2)] + [HALT]*4
open('program.hex', 'w').write("\n".join(f"{w:08X}" for w in p) + "\n")
