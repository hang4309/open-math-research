#!/usr/bin/env python3
"""Exact literal R62 ordinary {C4,C14} source and conservative loss-cap witness."""
from fractions import Fraction as Q
import json

CORE=tuple(range(12))
F_EDGES={tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
    (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
    (5,8),(7,9),(6,10),(5,7),(6,8),
    (0,11),(5,11),(10,11)
}}
assert len(F_EDGES)==21

def F(a,b):
    if a==b: return False
    if isinstance(a,int) and isinstance(b,int):
        return tuple(sorted((a,b))) in F_EDGES
    return True

QCORE=(0,8,3,11,7,2,10)
GAPS=(0,1,1,1,1,1,1)
M=((4,9),(5,6),(1,"p0"))
D=((4,9),(5,6))
B=(1,"p0")
q=[]
for i,v in enumerate(QCORE):
    q.append(v)
    q.extend(("o",i,j) for j in range(GAPS[i]))
assert len(q)==13
assert set(QCORE).isdisjoint({4,9,5,6,1})
assert set(QCORE)|{4,9,5,6,1}==set(CORE)
assert GAPS[0]==0 and F(0,8)

# Complete the actual vertex partition: four disjoint satellite C5s,
# the mixed C4/C14 residual even cover, and no unused path vertices.
C4=tuple(f"p{i}" for i in range(1,5))
SATELLITES=[tuple(f"s{k}_{i}" for i in range(5)) for k in range(4)]
ordinary_Q=[z for z in q if not isinstance(z,int)]
ordinary_M=["p0"]
assert len(ordinary_Q)==6 and len(ordinary_M)==1
assert len(C4)==4
assert all(F(cycle[i],cycle[(i+1)%len(cycle)])
           for cycle in (C4,*SATELLITES) for i in range(len(cycle)))
all_vertices=set(q)|{z for pair in M for z in pair}|set(C4)
for cycle in SATELLITES:
    assert not (all_vertices & set(cycle))
    all_vertices.update(cycle)
assert len(all_vertices)==43
assert len(all_vertices)==12+20+11
assert len(set(ordinary_Q+ordinary_M+list(C4)))==11
# Three actual decompositions of this same 43-vertex set:
assert 13+6+4+20==43
assert 1+4+4+14+20==43
assert 5+4+14+20==43
assert len(set(q))==13 and len(M)==3 and len(C4)==4

# Recompute the full matching-cross count and J from the actual graph.
r=sum(not F(v,z) for v in q for pair in M for z in pair)
J=0
for i in range(len(q)):
    a,b=q[i-1],q[(i+1)%len(q)]
    for u,v in M:
        J+=int(not F(a,u) and not F(b,v))
        J+=int(not F(a,v) and not F(b,u))
DI=4*(3*len(q)-r)+2*J
A=Q(47,39)
K=(Q(3)-Q(r,len(q)))/A
W=Q(DI,4*len(q))/A
beta=Q(3,188)
f=beta/W
assert (r,J,DI)==(23,7,78)
assert K==Q(48,47) and W==Q(117,94) and f==Q(1,78)

# Unique selected deletion matching and borrowed pair; degrees are
# recomputed against F, not read from stored dD/dB fields.
U=(4,5,6,10,9)
assert all(F(U[i],U[(i+1)%5]) for i in range(5))
assert all(not F(U[i],U[j]) for i in range(5) for j in range(i+1,5)
           if (j-i)%5 not in (1,4))
assert set(U)-{10}=={4,5,6,9}
assert {tuple(sorted(p)) for p in D}=={(4,9),(5,6)}
root=10
dD=sum(F(root,z) for pair in D for z in pair)
dB=sum(F(root,z) for z in B)
assert dD==2 and dB==1
idx=QCORE.index(root)
prev=("o",(idx-1)%len(QCORE),GAPS[(idx-1)%len(QCORE)]-1)
nxt=("o",idx,0)
assert GAPS[(idx-1)%len(QCORE)]==1 and GAPS[idx]==1
patterns=((prev,1,nxt,"p0"),(prev,"p0",nxt,1))
assert all(F(p[0],p[1]) and F(p[2],p[3]) for p in patterns)
pool_outputs=[{"pattern":[str(z) for z in p],"direction":d}
              for p in patterns for d in (0,1)]
assert len(pool_outputs)==4
# Build the actual generated C14 on the same vertex set: remove root 10
# from Q13, then close the remaining 12-vertex path through borrowed B.
q_index=q.index(root)
q_path=q[q_index+1:]+q[:q_index]  # successor of root through predecessor
generated_C14=[]
for left,right in ((1,"p0"),("p0",1)):
    cycle=tuple(q_path)+(left,right)
    assert len(cycle)==14 and len(set(cycle))==14
    assert all(F(cycle[i],cycle[(i+1)%14]) for i in range(14))
    generated_C14.append(cycle)
assert len(generated_C14)==2

# The I-splice is checked by its new four-edge path. The old endpoints
# need not themselves form an F-edge for a length-one gap.
candidate_paths=(
    (7,"p0",1,2),
    (2,1,"p0",10),
    (10,"p0",1,0),
)
assert all(all(F(path[i],path[i+1]) for i in range(3))
           for path in candidate_paths)
# Independently enumerate every length-one Q gap and every matching
# pair/pattern to ensure these are exactly the three legal attachments.
found=[]
for i,g in enumerate(GAPS):
    if g!=1: continue
    u,v=QCORE[i],QCORE[(i+1)%len(QCORE)]
    for pair in M:
        a,b=pair
        for left,right in ((a,b),(b,a)):
            if F(u,left) and F(right,v):
                found.append((u,left,right,v,pair))
assert len(found)==3
assert {(z[0],z[1],z[2],z[3]) for z in found}=={
    (7,"p0",1,2),(2,1,"p0",10),(10,"p0",1,0)}
# Each attachment has two distinct directed source orientations.
exit_count=2*len(found)
assert exit_count==6

# Regression: the historical c=5,m=3 row previously counted eight exits.
# The two omitted length-one I-splices are legal despite their old endpoints
# not being F-adjacent, and add four directed exits.
extra_paths=((4,5,11,10),(4,7,9,10))
assert all(all(F(path[i],path[i+1]) for i in range(3)) for path in extra_paths)
historical_full_exit_count=8+2*len(extra_paths)
assert historical_full_exit_count==12

# This selected pool has four potential directed outputs, each with old
# occupation at most f. Thus 4f is a cap for THIS pool only. Other active
# pools and the complete old-row withdrawal are not reconstructed here.
loss_cap_in_f=Q(4)
per_exit_cap=loss_cap_in_f*f/exit_count
assert per_exit_cap==Q(1,117)==Q(2,3)*f
assert Q(3,188) and Q(48,47)>1 and Q(117,94)>1

out={
 "scope":"literal exact R50+x witness only; not a six-class bound or arbitrary-n theorem",
 "profile":{"source_retained_even_circles":[4],"I_target_generated_even_circle":14,"satellite_C5_count":4,"n":43,"vertex_partition":"12 core + 20 satellite + 11 ordinary"},
 "Q_core_order":list(QCORE),"gap_vector":list(GAPS),"Q_cycle":[str(z) for z in q],
 "matching":[list(p) for p in M],"core_partition":{"Q":list(QCORE),"matching_core":[4,9,5,6,1]},
 "r":r,"J":J,"D_I":DI,"K":str(K),"W":str(W),"beta":str(beta),"f":str(f),
 "selected_pool":{"root":root,"D":[list(p) for p in D],"B":list(B),
   "selected_C5_support":list(U),"D_root_degree":dD,"B_root_degree":dB,
   "allocation_per_source_direction":None,
   "pool_source_directions":2,"allocation_claim":"inherited; not recomputed by this checker",
   "legal_attachment_patterns":[[str(z) for z in p] for p in patterns],
   "directed_pool_outputs":pool_outputs,"rho_claim":"not independently recomputed"},
 "generated_C14_cycles":[[str(z) for z in cyc] for cyc in generated_C14],
 "actual_ordinary_paths":[[str(z) for z in p] for p in candidate_paths],
 "actual_directed_exits":exit_count,"historical_c5_m3_full_exit_regression":historical_full_exit_count,
 "loss_account":{"two_source_directions":2,
   "selected_pool_loss_cap_in_f":str(loss_cap_in_f),"selected_pool_per_exit_cap":str(per_exit_cap),
   "ratio_to_f":"2/3",
   "classification":"selected-pool conservative cap only; not complete old-row loss; actual positive loss/rho not established"},
 "conditional_column":{"C":"2/9","L":"21/47","alpha":"2/3",
   "upper_bound":"409/423","margin":"14/423",
   "status":"conditional arithmetic only; alpha=2/3 is zero-slack against the current worst checked ratio and remains unverified",
   "requires_all_six_classes_physical_slot_injection_and_R52_short_ledger":True},
 "arbitrary_n_conjecture":"OPEN"
}
print(json.dumps(out,indent=2,sort_keys=True))

# R62 isolated-run checkpoint: workflow output directory is prepared before execution.
