import xml.etree.ElementTree as ET, sys, collections
S=20
def load(path):
    r=ET.parse(path).getroot()
    comps=[]
    for ve in r.find('visualElements'):
        n=ve.find('elementName').text
        a={}
        for e in ve.find('elementAttributes'):
            a[e[0].text]= e[1].text if len(e)>1 else None
        p=ve.find('pos').attrib
        comps.append((n,a,int(p['x']),int(p['y'])))
    wires=[]
    for w in r.find('wires'):
        p1=w.find('p1').attrib;p2=w.find('p2').attrib
        wires.append(((int(p1['x']),int(p1['y'])),(int(p2['x']),int(p2['y']))))
    return comps,wires
def parse_ports(s):
    out=[]
    for t in s.split(','):
        t=t.strip()
        if ':' in t: n,b=t.split(':'); out.append((n,int(b)))
        else: out.append((t,1))
    return out
def pins(c, sym_rule):
    n,a,x,y=c
    if n=='ExternalFile':
        ins=parse_ports(a['externalInputs']); outs=parse_ports(a['externalOutputs'])
        w=int(a.get('Width') or 3)
        res=[]
        sym = sym_rule and len(outs)==1
        even = len(ins)%2==0
        for i,(pn,b) in enumerate(ins):
            dy=i*S
            if sym and even and i>=len(ins)//2: dy+=S
            res.append(('in',pn,b,(x,y+dy)))
        off=0
        if sym: off=(len(ins)//2)*S
        for i,(pn,b) in enumerate(outs): res.append(('out',pn,b,(x+w*S,y+i*S+off)))
        return res
    if n in('In','Clock'): return [('out','o',int(a.get('Bits') or 1),(x,y))]
    if n in('Out','Probe'): return [('in','i',int(a.get('Bits') or 1),(x,y))]
    if n=='Testcase': return []
    if n=='Or':
        return [('in','a',1,(x,y)),('in','b',1,(x,y+2*S)),('out','o',1,(x+4*S if a.get('wideShape')=='true' else x+3*S,y+S))]
    raise Exception(n)

def build(path):
    comps,wires=load(path)
    allpins=[]
    for ci,c in enumerate(comps):
        for d,pn,b,p in pins(c,True):
            allpins.append((ci,d,pn,b,p))
    # union-find over points
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    def u(a,b): par[f(a)]=f(b)
    for a,b in wires: u(a,b)
    # T-junctions: wire endpoints or pins lying on segments
    special=set([p for w in wires for p in w]+[p[4] for p in allpins])
    for (a,b) in wires:
        for p in special:
            if a[0]==b[0]==p[0] and min(a[1],b[1])<=p[1]<=max(a[1],b[1]): u(p,a)
            elif a[1]==b[1]==p[1] and min(a[0],b[0])<=p[0]<=max(a[0],b[0]): u(p,a)
    nets=collections.defaultdict(list)
    for ap in allpins: nets[f(ap[4])].append(ap)
    return comps,nets
def name(comps,ap):
    c=comps[ap[0]]; return f"{c[1].get('Label') or c[0]+'#'+str(ap[0])}.{ap[2]}"
