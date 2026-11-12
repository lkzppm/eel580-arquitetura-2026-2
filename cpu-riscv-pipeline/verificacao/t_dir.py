import sys; sys.path.insert(0,'.')
from run import *
e=enc
T={
'cadeia EX/MEM e MEM/WB (x1=3)':[e['addi'](1,0,1),e['addi'](1,1,1),e['addi'](1,1,1),e['add'](2,1,1)],
'escrita em x0 ignorada':[e['addi'](0,0,5),e['add'](1,0,0),e['addi'](2,0,0)],
'imediato negativo + srli':[e['addi'](1,0,-1),e['srli'](2,1,28),e['slli'](3,1,31),e['xori'](4,1,-1)],
'sll/srl por registrador (>31 usa 5 bits)':[e['addi'](1,0,0x123),e['addi'](2,0,36),e['sll'](3,1,2),e['srl'](4,3,2)],
'laço com bne para trás':[e['addi'](1,0,3),e['addi'](2,2,1),e['addi'](1,1,-1),e['bne'](1,0,-8)],
'beq não tomado':[e['addi'](1,0,1),e['beq'](1,0,8),e['addi'](2,0,7),e['addi'](3,0,9)],
'load-use para beq':[e['addi'](1,0,5),e['sw'](1,0,8),e['lw'](2,0,8),e['beq'](2,1,8),e['addi'](3,0,99),e['addi'](4,0,1)],
'load-use para sw (dado)':[e['addi'](1,0,77),e['sw'](1,0,0),e['lw'](2,0,0),e['sw'](2,0,4),e['lw'](3,0,4)],
'load-use para base do sw/lw':[e['addi'](1,0,16),e['sw'](1,0,0),e['lw'](2,0,0),e['lw'](3,2,0),e['sw'](2,2,-4)],
'lw -> jalr (alvo do load)':[e['addi'](1,0,20),e['sw'](1,0,0),e['lw'](2,0,0),e['jalr'](3,2,0),e['addi'](4,0,99),e['addi'](4,4,1)],
'call/ret com jal e jalr':[e['jal'](1,12),e['addi'](2,0,5),HALT,e['addi'](3,0,7),e['jalr'](0,1,0)],
'jal -> uso imediato do link':[e['jal'](1,4),e['add'](2,1,1),e['addi'](3,1,0)],
'auipc em PC != 0':[e['addi'](0,0,0),e['addi'](0,0,0),e['auipc'](1,0x1000),e['auipc'](2,0),e['add'](3,1,2)],
'lui + addi (constante 32 bits)':[e['lui'](1,0x12345000),e['addi'](1,1,0x678),e['lui'](2,0xfffff000),e['addi'](2,2,-1)],
'sw com offset negativo':[e['addi'](1,0,40),e['addi'](2,0,9),e['sw'](2,1,-8),e['lw'](3,0,32)],
'sub com resultado negativo':[e['addi'](1,0,3),e['addi'](2,0,5),e['sub'](3,1,2),e['srl'](4,3,1)],
'addi com bit 30 do imediato (não vira sub)':[e['addi'](1,0,10),e['addi'](2,1,0x400)],
'branch logo após branch tomado':[e['beq'](0,0,8),e['addi'](1,0,1),e['bne'](0,0,8),e['addi'](2,0,2),e['addi'](3,0,3)],
'dependência dupla rs1=rs2':[e['addi'](1,0,6),e['add'](2,1,1),e['sub'](3,2,1),e['and'](4,3,2)],
}
ok=0
for k,p in T.items(): ok+=run(p+[HALT],k)
print(ok,'/',len(T))
