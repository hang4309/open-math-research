#!/usr/bin/env python3
"""Pure graph and inverse-slot primitives vendored for the root-2 certificate."""
from fractions import Fraction as Q

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
SAT = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER = {v:j for j,c in enumerate(SAT) for v in c}
SAT_F = {tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES = {(0,c[0]) for c in SAT}
CORE_F = {tuple(sorted(e)) for e in {
 (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
 (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
C5 = {"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),
      "W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WT = {"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},
      "V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},
      "X1":{v:Q(1,5) for v in C5["X1"]},"X2":{v:Q(1,5) for v in C5["X2"]}}

class Reject(Exception): pass
def need(ok,msg):
    if not ok: raise Reject(msg)
def fr(x):
    return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x):
    return (isinstance(x,str),str(x))
def F(x,y):
    if x==y: return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER: return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=="o":
        return isinstance(x,int) and 0<=x<12
    return False
def pairkey(p):
    return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def matching_key(m):
    return tuple(sorted((pairkey(p) for p in m),key=lambda p:tuple(map(atom,p))))
def cycle_key(c):
    c=tuple(map(fr,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def family_key(cs):
    return tuple(sorted((cycle_key(c) for c in cs),key=repr))
def physical_key(t):
    return (fr(t["root"]),family_key(t["odd_cycles"]),family_key(t["even_cycles"]),matching_key(t["matching"]))
def serialize(x):
    return [serialize(y) for y in x] if isinstance(x,tuple) else x
def physical_json(k):
    return {"root":serialize(k[0]),"odd_cycles":[serialize(c) for c in k[1]],
            "even_cycles":[serialize(c) for c in k[2]],"matching":[serialize(p) for p in k[3]]}
def phi(e):
    return sum((Q(len(c),2*(len(c)-1)) for c in e),Q(0))
def stats(q,m,e):
    n=len(q); A=phi(e)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in q for p in m for z in p)
    lp=da=0
    for i in range(n):
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(q[i-1],x),F(q[(i+1)%n],y)
                lp += int(a and b); da += int(not a and not b)
    D=2*lp
    need(D==4*(len(m)*n-r)+2*da,"R21 degree identity")
    beta=Q(1,4*n*A); K=max(Q(0),Q(len(m))-Q(r,n))/A; W=D*beta
    return {"D":D,"beta":beta,"K":K,"W":W,"f":beta/W if W else Q(0)}
def perfect(left):
    if not left: return [()]
    u=min(left); out=[]
    for v in sorted(left-{u}):
        if F(u,v): out.extend([((u,v),)+tail for tail in perfect(left-{u,v})])
    return out
def make_signatures():
    out={}
    for name,C in C5.items():
        for root,w in WT[name].items():
            rem=set(C)-{root}; ms=perfect(rem)
            need(len(ms)==1,"R25 deletion matching not unique")
            key=(root,matching_key(ms[0]))
            need(key not in out,"R25 signature collision")
            out[key]=(name,w,C)
    need(len(out)==19,"R25 signature count")
    return out
SIG=make_signatures()
def inverse_slots(t):
    root=fr(t["root"]); ev=tuple(tuple(map(fr,c)) for c in t["even_cycles"])
    m=tuple(tuple(map(fr,p)) for p in t["matching"]); out=[]
    for ci,R in enumerate(ev):
        other=tuple(c for j,c in enumerate(ev) if j!=ci); n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]); path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=F(root,path[0]) and F(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)))
                mm=m+(block,); z=stats(q,mm,other)
                out.append({"component_index":ci,"block_index":j,"direction":direction,
                    "block":block,"Q":q,"M":mm,"E":other,"legal":legal,
                    "qualified":legal and z["K"]>=1 and z["W"]>=1,**z})
    return out
