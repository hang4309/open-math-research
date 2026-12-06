#!/usr/bin/env python3
"""Exact 43-vertex R62 pool-flow microcertificate; does not rerun Run-34."""
from fractions import Fraction as Q
from itertools import *
import json

CORE_EDGES = {
 (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
 (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
 (5,8),(7,9),(6,10),(5,7),(6,8),
 (0,11),(5,11),(10,11),
}
def F(a,b):
    if a == b: return False
    if isinstance(a,int) and isinstance(b,int): return tuple(sorted((a,b))) in CORE_EDGES
    return True

A=Q(47,39)
w14=Q(3,188)
qcore=(0,8,3,11,7,2,10)
gaps=(0,1,1,1,1,1,1)
Qcycle=[]
for i,v in enumerate(qcore):
    Qcycle.append(v)
    for j in range(gaps[i]): Qcycle.append(("o",i,j))
Qcycle=tuple(Qcycle)
root=10
idx=Qcycle.index(root)
qpath=Qcycle[idx+1:]+Qcycle[:idx]
borrowed=(1,"p0")
R14=tuple(qpath)+borrowed
D=((4,9),(5,6))
assert len(Qcycle)==13 and len(R14)==14 and len(set(R14))==14
assert set(R14).isdisjoint({root})

def row_stats(cycle, matching):
    n=len(cycle); m=len(matching)
    r=sum(not F(v,z) for v in cycle for pair in matching for z in pair)
    J=0
    for i in range(n):
        a,b=cycle[i-1],cycle[(i+1)%n]
        for u,v in matching:
            J += int(not F(a,u) and not F(b,v))
            J += int(not F(a,v) and not F(b,u))
    DI=4*(m*n-r)+2*J
    K=(Q(m)-Q(r,n))/A
    W=Q(DI,4*n)/A
    return r,J,DI,K,W

slots=[]
for i in range(14):
    B=(R14[i],R14[(i+1)%14])
    path=tuple(R14[(i+2+j)%14] for j in range(12))
    for orientation in (0,1):
        cycle=(root,)+(path if orientation==0 else tuple(reversed(path)))
        matching=D+(B,)
        r,J,DI,K,W=row_stats(cycle,matching)
        legal=F(root,path[0]) and F(root,path[-1])
        qualified=legal and K>=1 and W>=1
        slots.append({
          "block_index":i,"borrowed_block":list(B),"orientation":orientation,
          "root_endpoint_legal":legal,"r":r,"J":J,"D_I":DI,
          "K":str(K),"complete_W":str(W),"qualified":qualified,
          "inverse_weight":str(w14/W) if qualified else "0"
        })
assert len(slots)==28
qualified=[x for x in slots if x["qualified"]]
assert len(qualified)==2
assert {(x["block_index"],x["orientation"]) for x in qualified}=={(12,0),(12,1)}
L=sum((w14/Q(x["complete_W"]) for x in qualified),Q(0))
C_pool=Q(2,7)
H=C_pool+L
h=Q(1) # inherited R50 support U, root 10: 1/2 per direction, two directions
rho=max(Q(0),H+h-1)/H if H else Q(0)
b_pool=len({x["block_index"] for x in slots if x["root_endpoint_legal"]})
S0=2*(14-b_pool)*w14
SK=(2*b_pool-len(qualified))*w14
SW=Q(88,329)+sum((w14*(1-Q(x["complete_W"]).__rtruediv__(1)) for x in []),Q(0))
SW=Q(88,329)+sum((w14*(1-Q(94,117)) for x in qualified),Q(0))
assert b_pool==4 and S0==Q(15,47) and SK==Q(9,94)
assert SW==Q(7025,25662) and S0+SK+SW==1-H
assert L==Q(1,39) and H==Q(85,273) and rho==1

# The same old directed row has one physical pool target, counted once.
beta=Q(3,188)
f=beta/Q("117/94")
assert f==Q(1,78)
P_s={"pool_target_43v_R10_C14_M49_56"}
ell=f*sum((rho for _ in P_s),Q(0))
assert ell==Q(1,78)

def canon_directed(cycle):
    cycle=tuple(cycle)
    rotations=[cycle[i:]+cycle[:i] for i in range(len(cycle))]
    return min(rotations,key=lambda z:tuple(map(str,z)))
def pair_key(p):
    return tuple(sorted(p,key=str))
def canon_matching(M):
    return tuple(sorted((pair_key(p) for p in M),key=str))

M=D+(borrowed,)
receiver_contributions={}
for orientation in (0,1):
    source=Qcycle if orientation==0 else tuple(reversed(Qcycle))
    exits=[]
    for j,v in enumerate(source):
        if not (isinstance(v,tuple) and v[0]=="o"): continue
        prev,nxt=source[j-1],source[(j+1)%len(source)]
        for pair in M:
            a,b=pair
            for left,right in ((a,b),(b,a)):
                if F(prev,left) and F(nxt,right):
                    for direction in (0,1):
                        c4=(prev,left,nxt,right)
                        if direction: c4=tuple(reversed(c4))
                        residual=tuple(p for p in M if set(p)!=set(pair))
                        key=(v,canon_directed(c4),canon_matching(residual))
                        exits.append(key)
    assert len(exits)==6
    assert len(set(exits))==6
    for key in exits:
        receiver_contributions[key]=receiver_contributions.get(key,0)+1

assert len(receiver_contributions)==6
assert set(receiver_contributions.values())=={2}
per_exit=ell/Q(6)
receiver_delta=per_exit*2
assert per_exit==Q(1,468) and receiver_delta==Q(1,234)

out={
 "scope":"literal 43-vertex R62 core-root C14 pool only; not arbitrary-n",
 "source_commit_scope":"R62 checkpoint based on bc801821975f17c90da855b50016849367eb5b0b",
 "Q13_cycle":list(map(str,Qcycle)),
 "C14_cycle":list(map(str,R14)),
 "residual_matching":[list(map(str,p)) for p in D],
 "long_inverse_slots":slots,
 "pool":{
   "short_baseline_C4":"2/7","qualified_long_slots":len(qualified),
   "L_t":str(L),"H_t":str(H),"h_t":str(h),"rho_t":str(rho),
   "final_pool_load":str((1-rho)*H+h),"load_decomposition":"1-H_t=S0+SK+SW",
   "b_pool":b_pool,"S0":str(S0),"SK":str(SK),"SW":str(SW),
   "qualification_rule":"root endpoint legality AND original K>=1 AND complete W>=1"
 },
 "old_row":{
   "beta":"3/188","complete_W":"117/94","f_s":str(f),
   "deduplicated_pool_targets":len(P_s),"ell_s":str(ell),
   "restoration_exit_count_per_direction":6,
   "restoration_per_exit_per_direction":str(per_exit)
 },
 "ordinary_root_receiver_incidence":{
   "distinct_directed_physical_C4_receiver_keys":len(receiver_contributions),
   "source_directions_per_receiver":sorted(set(receiver_contributions.values())),
   "combined_restoration_per_receiver":str(receiver_delta),
   "status":"incidence keys and restored mass computed; original receiver column loads not yet reconciled"
 },
 "status":"POOL_ACTUAL_FLOW_CLOSED; RECEIVER_COLUMN_BASELINES_PENDING",
 "arbitrary_n_conjecture":"OPEN"
}
print(json.dumps(out,indent=2,sort_keys=True))
