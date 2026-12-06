#!/usr/bin/env python3
"""Independent R62 audit of the fixed-core selector, R21 inverse slots and exact column ledgers.

This script DOES NOT rerun the six-class enumeration. It consumes the already
sealed Run-34 JSON and checks the finite selector table plus the general
slot/column identities used to interpret that certificate.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
CORE = tuple(range(12))
F_EDGES = {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
    (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
    (5,8),(7,9),(6,10),(5,7),(6,8),
    (0,11),(5,11),(10,11),
}
F_EDGES = {tuple(sorted(e)) for e in F_EDGES}

def Fadj(a,b):
    if a == b:
        return False
    if isinstance(a,int) and isinstance(b,int):
        return tuple(sorted((a,b))) in F_EDGES
    # Every ordinary vertex is F-adjacent to every distinct vertex.
    return True

def connected(vertices):
    todo=[next(iter(vertices))]
    seen=set(todo)
    while todo:
        u=todo.pop()
        for v in vertices-seen:
            if Fadj(u,v):
                seen.add(v);todo.append(v)
    return seen==vertices

def induced_cycle_supports(k):
    out=set()
    for sub0 in combinations(CORE,k):
        sub=set(sub0)
        if all(sum(Fadj(v,w) for w in sub if w!=v)==2 for v in sub) and connected(sub):
            out.add(tuple(sorted(sub)))
    return out

def perfect_matchings(vertices):
    vertices=tuple(sorted(vertices))
    if not vertices:
        yield ()
        return
    a=vertices[0]
    for j in range(1,len(vertices)):
        b=vertices[j]
        if not Fadj(a,b):
            continue
        rest=vertices[1:j]+vertices[j+1:]
        for tail in perfect_matchings(rest):
            yield ((a,b),)+tail

def support_root_deletion_matching(U,root):
    rem=set(U)-{root}
    ms=list(perfect_matchings(rem))
    if len(ms)!=1:
        raise AssertionError((U,root,ms))
    D=tuple(sorted(tuple(sorted(p)) for p in ms[0]))
    return D

# Exact induced core supports from the R50+x graph.
C5={
 "T":(0,8,7,9,10),
 "U":(4,5,6,10,9),
 "V":(5,6,10,9,7),
 "W":(6,8,7,9,10),
 "X1":(4,5,11,10,9),
 "X2":(5,7,9,10,11),
}
C7={
 "C7_56":(0,1,2,3,4,5,6),
 "C7_58":(0,1,2,3,4,5,8),
 "C7_78":(0,1,2,3,4,7,8),
 "C7_9t":(0,1,2,3,4,9,10),
 "C7_5x":(0,1,2,3,4,5,11),
}
assert len(F_EDGES)==21
assert induced_cycle_supports(5)=={tuple(sorted(x)) for x in C5.values()}
assert induced_cycle_supports(7)=={tuple(sorted(x)) for x in C7.values()}
assert induced_cycle_supports(9)==set()
assert induced_cycle_supports(11)==set()

# Aggregate h is the sum of the two opposite new-direction allocations.
# Old R50 supports retain their exact nonuniform allocation.
old5={
 "T":{9:F(1,2),10:F(1,2)},
 "U":{9:F(1,2),10:F(1,2)},
 "V":{7:F(3,8),9:F(3,8),10:F(1,4)},
 "W":{6:F(1,2),8:F(1,2)},
}
old7={
 name:{1:F(1,3),2:F(1,3),3:F(1,3)}
 for name in ("C7_56","C7_58","C7_78","C7_9t")
}
alloc={}
for name,U in C5.items():
    if name in old5:
        per_direction=old5[name]
    else:
        per_direction={v:F(1,5) for v in U}  # R51: uniform 1/|U| on each direction
    assert set(per_direction)<=set(U)
    assert sum(per_direction.values())==1
    alloc[name]={v:2*w for v,w in per_direction.items()}
for name,U in C7.items():
    if name in old7:
        per_direction=old7[name]
    else:
        per_direction={v:F(1,7) for v in U}
    assert set(per_direction)<=set(U)
    assert sum(per_direction.values())==1
    alloc[name]={v:2*w for v,w in per_direction.items()}
assert all(F(0)<=h<=F(1) for group in alloc.values() for h in group.values())

# A physical pool support is reconstructed from its root and its complete
# deletion matching. Thus two support labels cannot create two h accounts.
pool_geometry={}
for name,U in {**C5,**C7}.items():
    for root,h in alloc[name].items():
        D=support_root_deletion_matching(U,root)
        key=(root,D)
        if key in pool_geometry:
            assert pool_geometry[key]==tuple(sorted(U))
        pool_geometry[key]=tuple(sorted(U))

# Directed cycle identity: rotations are identified, reversal is not.
def canon_directed(cycle):
    cycle=tuple(cycle)
    rotations=[cycle[i:]+cycle[:i] for i in range(len(cycle))]
    return min(rotations,key=lambda z:tuple(map(str,z)))

def pairkey(pair):
    return tuple(sorted(pair,key=str))

def canon_matching(M):
    return tuple(sorted((pairkey(p) for p in M),key=lambda p:tuple(map(str,p))))

def inverse_slot_sources(root,even_cycles,residual_matching,retained_odd):
    """Return the formal R21 inverse slots and their uniquely reconstructed sources."""
    slots=[]
    for component_id,R0 in even_cycles:
        R=tuple(R0);n=len(R)
        for i in range(n):
            B=(R[i],R[(i+1)%n])
            path=tuple(R[(i+2+j)%n] for j in range(n-2))
            for orientation in (0,1):
                qpath=path if orientation==0 else tuple(reversed(path))
                Qcycle=canon_directed((root,)+tuple(qpath))
                old_M=canon_matching(tuple(residual_matching)+(B,))
                old_E=tuple(sorted((cid,tuple(cyc)) for cid,cyc in even_cycles if cid!=component_id))
                source=(Qcycle,old_M,old_E,tuple(retained_odd))
                slot=(component_id,pairkey(B),orientation)
                slots.append((slot,source))
    return slots

# Literal 43-vertex {C4,C14} target from the R62 witness.
root=10
qcore=(0,8,3,11,7,2,10)
gaps=(0,1,1,1,1,1,1)
Qcycle=[]
for i,v in enumerate(qcore):
    Qcycle.append(v)
    for j in range(gaps[i]):
        Qcycle.append(("o",i,j))
Qcycle=tuple(Qcycle)
idx=Qcycle.index(root)
qpath=Qcycle[idx+1:]+Qcycle[:idx]
borrowed=(1,"p0")
R14=tuple(qpath)+borrowed
C4=("c0","c1","c2","c3")
D=((4,9),(5,6))
satellites=tuple(tuple(("sat",j,k) for k in range(5)) for j in range(4))
satellite_vertices={z for cyc in satellites for z in cyc}
assert len(set(R14))==14 and len(set(C4))==4
assert set(R14).isdisjoint(C4)
assert len(set(R14)|set(C4)|{root}|{z for p in D for z in p}|satellite_vertices)==43
assert all(Fadj(R14[i],R14[(i+1)%14]) for i in range(14))
assert all(Fadj(C4[i],C4[(i+1)%4]) for i in range(4))

slots=inverse_slot_sources(root,(("C4",C4),("C14",R14)),D,satellites)
slot_keys=[x[0] for x in slots]
source_keys=[x[1] for x in slots]
assert len(slot_keys)==8+28
assert len(set(slot_keys))==len(slot_keys)
assert len(set(source_keys))==len(source_keys)
short_slots=[s for s in slot_keys if s[0]=="C4"]
long_slots=[s for s in slot_keys if s[0]=="C14"]
assert len(short_slots)==8 and len(long_slots)==28
assert set(short_slots).isdisjoint(long_slots)

# The original long witness is exactly one inverse of its C14 slot.
witness_B=pairkey(borrowed)
witness_slot=[(slot,src) for slot,src in slots if slot[0]=="C14" and slot[1]==witness_B and slot[2]==0]
assert len(witness_slot)==1
assert witness_slot[0][1][0]==canon_directed(Qcycle)
assert witness_slot[0][1][1]==canon_matching(D+(borrowed,))
assert witness_slot[0][1][2]==(("C4",C4),)

# The R21 raw inverse weights for the actual two-circle profile.
A=F(47,39)  # Phi({C4,C14}) = 4/(2*3) + 14/(2*13)
w4=1/(12*A)
w14=1/(4*13*A)
B4=8*w4
B14=28*w14
assert B4==F(26,47)
assert B14==F(21,47)
assert B4+B14==1

# Both matching sizes occur in the six sealed classes: m=3 (C5 pool)
# and m=4 (C7 pool). Keep their short baselines separate.
short_profiles={}
for m in (3,4):
    W_pool=F(m+4,3)/A
    f_pool=F(1,4*(m+4))
    C_pool_m=8*f_pool
    SW_pool_m=B4-C_pool_m
    W_ordinary=F(m)/A
    f_ordinary=F(1,12*m)
    C_ordinary_m=8*f_ordinary
    SW_ordinary_m=B4-C_ordinary_m
    column_bound_m=C_ordinary_m+F(5,3)*B14
    short_profiles[str(m)]={
        "W_pool":str(W_pool),"f_pool":str(f_pool),
        "C_pool":str(C_pool_m),"SW_pool":str(SW_pool_m),
        "W_ordinary":str(W_ordinary),"f_ordinary":str(f_ordinary),
        "C_ordinary":str(C_ordinary_m),"SW_ordinary":str(SW_ordinary_m),
        "alpha_2_3_column_bound":str(column_bound_m),
        "margin":str(1-column_bound_m),
    }
    assert W_pool==F(m+4,3)/A and f_pool==F(1,4*(m+4))
    assert W_ordinary==F(m)/A and f_ordinary==F(1,12*m)
assert short_profiles["3"]["C_pool"]=="2/7"
assert short_profiles["4"]["C_pool"]=="1/4"
assert short_profiles["3"]["C_ordinary"]=="2/9"
assert short_profiles["4"]["C_ordinary"]=="1/6"
assert short_profiles["3"]["alpha_2_3_column_bound"]=="409/423"
assert short_profiles["4"]["alpha_2_3_column_bound"]=="257/282"

# Literal 43-vertex target is m=3.
W_pool_short=F(7,3)/A
f_pool_short=F(1,28)
C_pool=F(2,7)
SW_pool_short=B4-C_pool
assert W_pool_short==F(91,47) and SW_pool_short==F(88,329)
W_ordinary_short=F(3)/A
f_ordinary_short=F(1,36)
C_ordinary=F(2,9)
SW_ordinary_short=B4-C_ordinary
assert W_ordinary_short==F(117,47) and SW_ordinary_short==F(140,423)

# Exact symbolic complete-column identities. L is the actual sum of every
# originally qualified long inverse, with each complete W retained.
alpha=F(2,3)
qualified_W=[F(2),F(3),F(5),F(7),F(11),F(13)]  # heterogeneous COMPLETE W probe
for m in (3,4):
    C_ord=F(2,3*m)
    SW_short=B4-C_ord
    L_probe=sum((w14/W for W in qualified_W),F(0))
    SK_ordinary=(28-len(qualified_W))*w14
    SW_ordinary=SW_short+sum((w14*(1-1/W) for W in qualified_W),F(0))
    H_ordinary=C_ord+L_probe
    assert 1-H_ordinary==SK_ordinary+SW_ordinary
    column_bound_m=C_ord+(1+alpha)*B14
    expected_bound=F(409,423) if m==3 else F(257,282)
    assert column_bound_m==expected_bound

# Core-root pool column: S0_long is determined by its actual number b of
# structurally usable adjacent C14 blocks; Q is the set of qualified slots.
# Check the exact S0+SK+SW identity for m=3 and m=4.
for m in (3,4):
    C_pool_m=F(2,m+4)
    SW_short=B4-C_pool_m
    for b in range(15):
        for q in range(2*b+1):
            S0=2*(14-b)*w14
            SK=(2*b-q)*w14
            Ws=[F(2+i) for i in range(q)]
            SW=SW_short+sum((w14*(1-1/W) for W in Ws),F(0))
            H=C_pool_m+sum((w14/W for W in Ws),F(0))
            assert 1-H==S0+SK+SW

# R52 §11 core-root short repair has a DIFFERENT receiver: C4 contains one
# wholly-core adjacent block. Its single shared missing-slot reserve is
# 4*w4; at most two inverse directions enter, each <=w4.
assert F(2)*w4 <= F(4)*w4
assert F(4)*w4-F(2)*w4==F(2)*w4

# Consume the sealed Run-34 finite certificate; do not rerun its six classes.
cert_path=ROOT/"audit/narayanan01/round62/certificates/run31/r62_fixed_core_output.json"
cert_bytes=cert_path.read_bytes()
assert hashlib.sha256(cert_bytes).hexdigest()=="1fab189c68f550000696a315452a544c617b25e57cc949ad326391e7770d612b"
cert=json.loads(cert_bytes)
classes=cert["classes"]
assert set(classes)=={
 "m3_c6_all_core","m3_c7_mixed","m3_c8_ordinary",
 "m4_c4_all_core","m4_c5_mixed","m4_c6_ordinary"}
assert all(v["rows"]>0 for v in classes.values())
assert all(F(v["max_loss_exit_ratio"])<=F(2,3) for v in classes.values())
assert F(cert["maximum_conservative_loss_cap_per_exit"])==F(2,3)
slot_total=sum(v["unique_selected_pool_target_slots"] for v in classes.values())
assert slot_total>0

out={
 "scope":"R62 exact ordinary actual {C4,C14}; selector/slot audit only, no six-class rerun",
 "core_induced_odd_supports":{
   "C5":{k:list(v) for k,v in C5.items()},
   "C7":{k:list(v) for k,v in C7.items()},
   "C9_count":0,"C11_count":0,
 },
 "allocation_rule":{
   "old_R50_supports":"original per-direction root allocations; aggregate h is twice the per-direction weight",
   "new_R51_supports":"uniform 1/|U| per root per direction; aggregate h=2/|U|",
   "max_aggregate_pool_h":"1",
   "unique_pool_support_key_count":len(pool_geometry),
 },
 "R21_inverse_slots":{
   "actual_43_vertex_target_order":43,
   "C4_formal_slots":len(short_slots),
   "C14_formal_slots":len(long_slots),
   "disjoint_component_tags":True,
   "unique_reconstructed_sources":len(set(source_keys)),
   "actual_C14_witness_roundtrip":True,
   "note":"Formal slots include structurally illegal or K-rejected directions; these contribute S0 or SK, not H.",
 },
 "raw_mass":{
   "A":str(A),"w4":str(w4),"w14":str(w14),
   "B_short":str(B4),"B_long":str(B14),
 },
 "core_root_pool_column":{
   "short_qualified_directions":8,
   "by_matching_size_m":short_profiles,
   "short_W":str(W_pool_short),
   "short_H":str(C_pool),
   "short_SW":str(SW_pool_short),
   "long_H":"L_pool = sum_{qualified C14 slots} w14/W_s",
   "S0_long":"2*(14-b_pool)*w14",
   "SK_long":"(2*b_pool-|Q_pool|)*w14",
   "SW_long":"sum_{s in Q_pool} w14*(1-1/W_s)",
   "rho":"max(0,H_pool+h_pool-1)/H_pool (zero when H_pool=0)",
   "row_loss":"ell_s = sum_{t in P_s} rho_t * beta_s/W_s; 0<=rho_t<=h_t",
 },
 "ordinary_root_receiver_column":{
   "short_qualified_directions":8,
   "short_W":str(W_ordinary_short),
   "short_H":str(C_ordinary),
   "short_SW":str(SW_ordinary_short),
   "long_H":"L = sum_{qualified C14 slots} w14/W_s",
   "S0":0,
   "SK":"(28-|Q_long|)*w14",
   "SW_long":"sum_{s in Q_long} w14*(1-1/W_s)",
   "fixed_core_alpha":"2/3 (from the already sealed Run-34 certificate, not rerun)",
   "complete_column_upper_bound_by_matching_size":{str(m):short_profiles[str(m)]["alpha_2_3_column_bound"] for m in (3,4)},
   "strict_margin_by_matching_size":{str(m):str(1-F(short_profiles[str(m)]["alpha_2_3_column_bound"])) for m in (3,4)},
 },
 "separate_core_root_short_repair":{
   "receiver_C4":"two core endpoints plus two ordinary vertices",
   "single_S0_reserve":"4*w4",
   "all_arrivals":"Delta<=2*w4",
   "remaining_margin":"2*w4",
 },
 "finite_certificate":{
   "sha256":hashlib.sha256(cert_bytes).hexdigest(),
   "classes":{k:{"rows":v["rows"],"max_ratio":v["max_loss_exit_ratio"]} for k,v in classes.items()},
   "selected_pool_slot_assignments":slot_total,
 },
 "arbitrary_n_conjecture":"OPEN",
}
print(json.dumps(out,indent=2,sort_keys=True))
