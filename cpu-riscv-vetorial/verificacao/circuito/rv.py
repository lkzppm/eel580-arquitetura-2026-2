# codificador + modelo de referência: subconjunto RV32I da CPU base (21 instruções)
# e as 8 instruções vetoriais, que usam o modelo independente de ../vetorial.py
import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))
from vetorial import modelo as _vmod, replica as _vrep
M=0xffffffff
def R(f7,rs2,rs1,f3,rd,op): return (f7<<25)|(rs2<<20)|(rs1<<15)|(f3<<12)|(rd<<7)|op
def I(imm,rs1,f3,rd,op): return ((imm&0xfff)<<20)|(rs1<<15)|(f3<<12)|(rd<<7)|op
def S_(imm,rs2,rs1,f3,op): imm&=0xfff; return ((imm>>5)<<25)|(rs2<<20)|(rs1<<15)|(f3<<12)|((imm&31)<<7)|op
def B(imm,rs2,rs1,f3):
    imm&=0x1fff
    return (((imm>>12)&1)<<31)|(((imm>>5)&63)<<25)|(rs2<<20)|(rs1<<15)|(f3<<12)|(((imm>>1)&15)<<8)|(((imm>>11)&1)<<7)|0x63
def U(imm,rd,op): return (imm&0xfffff000)|(rd<<7)|op
def J(imm,rd):
    imm&=0x1fffff
    return (((imm>>20)&1)<<31)|(((imm>>1)&0x3ff)<<21)|(((imm>>11)&1)<<20)|(((imm>>12)&0xff)<<12)|(rd<<7)|0x6f
enc={
 'add':lambda d,a,b:R(0,b,a,0,d,0x33),'sub':lambda d,a,b:R(0x20,b,a,0,d,0x33),
 'and':lambda d,a,b:R(0,b,a,7,d,0x33),'or':lambda d,a,b:R(0,b,a,6,d,0x33),'xor':lambda d,a,b:R(0,b,a,4,d,0x33),
 'sll':lambda d,a,b:R(0,b,a,1,d,0x33),'srl':lambda d,a,b:R(0,b,a,5,d,0x33),
 'addi':lambda d,a,i:I(i,a,0,d,0x13),'andi':lambda d,a,i:I(i,a,7,d,0x13),'ori':lambda d,a,i:I(i,a,6,d,0x13),
 'xori':lambda d,a,i:I(i,a,4,d,0x13),'slli':lambda d,a,i:I(i&31,a,1,d,0x13),'srli':lambda d,a,i:I(i&31,a,5,d,0x13),
 'lw':lambda d,a,i:I(i,a,2,d,0x03),'sw':lambda s,a,i:S_(i,s,a,2,0x23),
 'lui':lambda d,i:U(i,d,0x37),'auipc':lambda d,i:U(i,d,0x17),
 'jal':lambda d,i:J(i,d),'jalr':lambda d,a,i:I(i,a,0,d,0x67),
 'beq':lambda a,b,i:B(i,b,a,0),'bne':lambda a,b,i:B(i,b,a,1),
}
def sx(v,b): v&=(1<<b)-1; return v-(1<<b) if v>>(b-1) else v
VEXEC=0   # instruções vetoriais executadas pelo modelo (contador global)
def golden(prog, maxsteps=10000):
    global VEXEC
    x=[0]*32; mem=[0]*256; pc=0; steps=0
    while steps<maxsteps:
        ins=prog[(pc>>2)&255] if (pc>>2)&255 < len(prog) else 0
        op=ins&0x7f; rd=(ins>>7)&31; f3=(ins>>12)&7; rs1=(ins>>15)&31; rs2=(ins>>20)&31; f7=ins>>25
        a=x[rs1]; b=x[rs2]; npc=(pc+4)&M; wv=None
        ii=sx(ins>>20,12)
        if op==0x33:
            if f3==0: wv=(a-b) if f7==0x20 else (a+b)
            elif f3==7: wv=a&b
            elif f3==6: wv=a|b
            elif f3==4: wv=a^b
            elif f3==1: wv=a<<(b&31)
            elif f3==5: wv=a>>(b&31)
        elif op==0x13:
            if f3==0: wv=a+ii
            elif f3==7: wv=a&(ii&M)
            elif f3==6: wv=a|(ii&M)
            elif f3==4: wv=a^(ii&M)
            elif f3==1: wv=a<<(rs2)
            elif f3==5: wv=a>>(rs2)
        elif op==0x03: wv=mem[((a+ii)>>2)&255]
        elif op==0x23:
            si=sx(((ins>>25)<<5)|((ins>>7)&31),12); mem[((a+si)>>2)&255]=b
        elif op==0x37: wv=ins&0xfffff000
        elif op==0x17: wv=pc+(ins&0xfffff000)
        elif op in (0x0b,0x2b,0x5b):                       # vetoriais (custom-0/1/2)
            VEXEC+=1
            w={0:4,1:8,2:16,3:32}[(f7&3) if op==0x0b else (ins>>30)&3]
            vop={0:'add',1:'sll',5:'srl'}.get(f3)
            if op==0x0b:
                if f3==0 and (f7>>5)&1: vop='sub'
                wv=_vmod(vop,a,b,w)
            elif op==0x2b:
                wv=_vmod(vop,a,_vrep(sx((ins>>20)&0x3ff,10)&M,w),w)
            else:
                wv=_vmod('add',pc,(ins&0x3ffff000),w)
        elif op==0x6f:
            ji=sx((((ins>>31)&1)<<20)|(((ins>>12)&0xff)<<12)|(((ins>>20)&1)<<11)|(((ins>>21)&0x3ff)<<1),21)
            wv=pc+4
            if npc==pc+4 and ji==0: return x,mem,pc,steps  # halt: jal x0,0
            npc=(pc+ji)&M
        elif op==0x67: wv=pc+4; npc=(a+ii)&M&~1
        elif op==0x63:
            bi=sx((((ins>>31)&1)<<12)|(((ins>>7)&1)<<11)|(((ins>>25)&63)<<5)|(((ins>>8)&15)<<1),13)
            t=(a==b) if f3==0 else (a!=b)
            if t: npc=(pc+bi)&M
        if wv is not None and rd: x[rd]=wv&M
        pc=npc; steps+=1
    raise Exception('no halt')
HALT=J(0,0)
