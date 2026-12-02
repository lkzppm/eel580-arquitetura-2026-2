import sys; sys.path.insert(0,'.')
from netlist import *
comps,nets=build(sys.argv[1])
pin2net={}
for i,(k,v) in enumerate(nets.items()):
    for a in v: pin2net[(a[0],a[2])]=f"n{i}"
netw={}
for k,v in nets.items():
    nm=pin2net[(v[0][0],v[0][2])]; netw[nm]=max(a[3] for a in v)
L=["module top(input clk, input Reset, input Enable, input LoadWrite_IM, input [31:0] LoadAddress_IM, input [31:0] LoadData_IM, input LoadWrite_DM, input [31:0] LoadAddress_DM, input [31:0] LoadData_DM, input EX_MEM_Flush, input MEM_WB_Flush);"]
for n,w in netw.items(): L.append(f"  wire [{w-1}:0] {n};")
for ci,c in enumerate(comps):
    n,a,x,y=c
    if n=='In': L.append(f"  assign {pin2net[(ci,'o')]} = {a['Label']};")
    elif n=='Clock': L.append(f"  assign {pin2net[(ci,'o')]} = clk;")
    elif n=='Out': L.append(f"  wire [{int(a.get('Bits') or 1)-1}:0] out_{a['Label']} = {pin2net[(ci,'i')]};")
    elif n=='Or': L.append(f"  assign {pin2net[(ci,'o')]} = {pin2net[(ci,'a')]} | {pin2net[(ci,'b')]};")
    elif n=='Splitter':
        ps=pins(c,True); ins=[p for p in ps if p[0]=='in']; outs=[p for p in ps if p[0]=='out']
        tot=sum(p[2] for p in ins); bus=f"spl{ci}"
        L.append(f"  wire [{tot-1}:0] {bus} = {{{', '.join(pin2net[(ci,p[1])] for p in reversed(ins))}}};")
        lo=0
        for p in outs:
            if (ci,p[1]) in pin2net: L.append(f"  assign {pin2net[(ci,p[1])]} = {bus}[{lo+p[2]-1}:{lo}];")
            lo+=p[2]
    elif n=='ExternalFile':
        ports=[f".{pn}({pin2net[(ci,pn)]})" for d,pn,b,p in pins(c,True)]
        L.append(f"  {a['Label']} u_{a['Label']} ({', '.join(ports)});")
L.append("endmodule")
open('top.v','w').write("\n".join(L)+"\n")
