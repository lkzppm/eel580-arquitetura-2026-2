"""Utilitarios para escrever casos de teste do Digital (linhas da tabela de teste)."""
import sys,re; sys.path.insert(0, __import__('os').path.dirname(__file__))
from rv import *
from xml.sax.saxutils import escape
HDR="Reset Enable LoadWrite_IM LoadAddress_IM LoadData_IM LoadWrite_DM LoadAddress_DM LoadData_DM EX_MEM_Flush MEM_WB_Flush Clock DebugX1 DebugX2 DebugX3 DebugX4 PC"
def row(reset=0,en=1,lwi=0,lai=0,ldi=0,lwd=0,lad=0,ldd=0,clk='0',x=('X','X','X','X'),pc='X'):
    h=lambda v: v if isinstance(v,str) else (f"0x{v:X}" if v>9 else str(v))
    return " ".join([str(reset),str(en),str(lwi),h(lai),h(ldi),str(lwd),h(lad),h(ldd),"0","0",clk]+[h(v) for v in x]+[h(pc)])
def load_prog(p):
    L=[row(reset=1,en=0),row(reset=0,en=0)]
    for i,w in enumerate(p):
        L+= [row(en=0,lai=4*i,ldi=w),row(en=0,lwi=1,lai=4*i,ldi=w),row(en=0,lai=4*i,ldi=w)]
    return L
def program_test(p,comment):
    x,mem,pc,steps=golden(p)
    n=steps*4+30
    L=[f"# {comment}",HDR]+load_prog(p)+[row(en=1),f"repeat({n}) "+row(clk='C'),row(x=tuple(x[1:5]))]
    return "\n".join(L)
def testcase_xml(label,data,x,y):
    return f'''    <visualElement>
      <elementName>Testcase</elementName>
      <elementAttributes>
        <entry><string>Label</string><string>{escape(label)}</string></entry>
        <entry><string>Testdata</string><testData><dataString>{escape(data)}</dataString></testData></entry>
      </elementAttributes>
      <pos x="{x}" y="{y}"/>
    </visualElement>
'''
def inject(src,dst,tests,x0=-1100,y0=-2000):
    s=open(src).read()
    xml="".join(testcase_xml(l,d,x0+(i%6)*200,y0+(i//6)*120) for i,(l,d) in enumerate(tests))
    s=s.replace('  </visualElements>',xml+'  </visualElements>',1)
    open(dst,'w').write(s)
