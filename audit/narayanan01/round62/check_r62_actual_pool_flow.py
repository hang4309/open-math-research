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

def canon_directed(cycle):
    cycle=tuple(cycle)
    rotations=[cycle[i:]+cycle[:i] for i in range(len(cycle))]
    return min(rotations,key=lambda z:tuple(map(str,z)))
def canon_matching(M):
    return tuple(sorted((tuple(sorted(p,key=str)) for p in M),key=str))
def build_c14(source, rootv, pair, direction):
    idx=source.index(rootv)
    path=source[idx+1:]+source[:idx]
    cyc=tuple(path)+tuple(pair)
    return tuple(reversed(cyc)) if direction else cyc

# Both directed old Q13 rows generate the same four physical C14 targets.
# Their inverse-slot owners are distinct (opposite directions) within each
# target, so the support allocation h=1 belongs to the physical target once.
pool_target_sources={}
for old_orientation in (0,1):
    source=Qcycle if old_orientation==0 else tuple(reversed(Qcycle))
    idx=source.index(root)
    prev,nxt=source[idx-1],source[(idx+1)%len(source)]
    for left,right in (borrowed,tuple(reversed(borrowed))):
        if F(prev,left) and F(nxt,right):
            for direction in (0,1):
                R=build_c14(source,root,(left,right),direction)
                key=(root,canon_directed(R),canon_matching(D))
                pool_target_sources.setdefault(key,[]).append({
                    "old_orientation":old_orientation,
                    "inverse_slot_direction":direction,
                    "attachment_pattern":[str(prev),str(left),str(nxt),str(right)]
                })
assert len(pool_target_sources)==4
assert all(len(v)==2 for v in pool_target_sources.values())
assert all(sorted(x["old_orientation"] for x in v)==[0,1] for v in pool_target_sources.values())
assert all(sorted(x["inverse_slot_direction"] for x in v)==[0,1] for v in pool_target_sources.values())

pool_records=[]
for key,owners in sorted(pool_target_sources.items(),key=lambda kv:str(kv[0][1])):
    pool_root,R14_target,residual_key=key
    residual=tuple(tuple(p) for p in residual_key)
    target_slots=[]
    for i in range(14):
        B=(R14_target[i],R14_target[(i+1)%14])
        path=tuple(R14_target[(i+2+j)%14] for j in range(12))
        for orientation in (0,1):
            cycle=(pool_root,)+(path if orientation==0 else tuple(reversed(path)))
            matching=residual+(B,)
            r,J,DI,K,W=row_stats(cycle,matching)
            legal=F(pool_root,path[0]) and F(pool_root,path[-1])
            is_qualified=legal and K>=1 and W>=1
            target_slots.append({
              "block_index":i,"borrowed_block":list(B),"orientation":orientation,
              "root_endpoint_legal":legal,"r":r,"J":J,"D_I":DI,
              "K":str(K),"complete_W":str(W),"qualified":is_qualified,
              "inverse_weight":str(w14/W) if is_qualified else "0"
            })
    assert len(target_slots)==28
    qslots=[x for x in target_slots if x["qualified"]]
    legal_blocks={x["block_index"] for x in target_slots if x["root_endpoint_legal"]}
    b_pool=len(legal_blocks)
    L_pool=sum((w14/Q(x["complete_W"]) for x in qslots),Q(0))
    C_pool=Q(2,7)
    H_pool=C_pool+L_pool
    h_pool=Q(1)
    rho_pool=max(Q(0),H_pool+h_pool-1)/H_pool if H_pool else Q(0)
    S0_pool=2*(14-b_pool)*w14
    SK_pool=(2*b_pool-len(qslots))*w14
    SW_pool=(Q(26,47)-C_pool)+sum((w14*(1-Q(x["complete_W"])**-1) for x in qslots),Q(0))
    assert S0_pool+SK_pool+SW_pool==1-H_pool
    assert rho_pool==1 and (1-rho_pool)*H_pool+h_pool==1
    pool_records.append({
      "root":str(pool_root),"directed_C14":list(map(str,R14_target)),
      "residual_matching":[list(map(str,p)) for p in residual],
      "source_slot_owners":owners,"long_inverse_slots":target_slots,
      "endpoint_legal_slots":sum(x["root_endpoint_legal"] for x in target_slots),
      "qualified_long_slots":len(qslots),"L_t":str(L_pool),
      "C_p":str(C_pool),"H_t":str(H_pool),"h_t":str(h_pool),"rho_t":str(rho_pool),
      "S0":str(S0_pool),"SK":str(SK_pool),"SW":str(SW_pool),
      "post_withdrawal_pool_load":"1"
    })
assert len(pool_records)==4
assert sorted(x["qualified_long_slots"] for x in pool_records)==[2,2,6,6]
assert sorted(x["L_t"] for x in pool_records)==["1/39","1/39","4559/59163","4559/59163"]

source_r,source_J,source_DI,source_K,source_W=row_stats(Qcycle,D+(borrowed,))
assert (source_r,source_J,source_DI,source_K,source_W)==(23,7,78,Q(48,47),Q(117,94))
beta=Q(3,188)
f=beta/source_W
assert f==Q(1,78)
P_s={tuple(x["directed_C14"]) for x in pool_records}
ell=f*sum((Q(x["rho_t"]) for x in pool_records),Q(0))
assert len(P_s)==4 and ell==Q(2,39)
per_exit=ell/Q(6)
receiver_delta=2*per_exit
assert per_exit==Q(1,117) and receiver_delta==Q(2,117)

# Each old directed Q13 row has six actual ordinary-root exits in this
# literal profile. Its retained C4 stays unchanged; the C14 is rebuilt from
# Q13 minus the ordinary singleton plus the actual borrowed pair.
receiver_sources={}
for old_orientation in (0,1):
    source=Qcycle if old_orientation==0 else tuple(reversed(Qcycle))
    row_exits=set()
    for rootv in source:
        if not (isinstance(rootv,tuple) and rootv[0]=="o"): continue
        idx=source.index(rootv)
        prev,nxt=source[idx-1],source[(idx+1)%len(source)]
        for left,right in (borrowed,tuple(reversed(borrowed))):
            if F(prev,left) and F(nxt,right):
                for direction in (0,1):
                    R=build_c14(source,rootv,(left,right),direction)
                    key=(rootv,canon_directed(R),canon_matching(D))
                    row_exits.add(key)
                    receiver_sources.setdefault(key,[]).append(old_orientation)
    assert len(row_exits)==6
assert len(receiver_sources)==6
assert all(sorted(v)==[0,1] for v in receiver_sources.values())

receiver_records=[]
for key,origins in sorted(receiver_sources.items(),key=lambda kv:(str(kv[0][0]),str(kv[0][1]))):
    recv_root,R14_recv,residual_key=key
    residual=tuple(tuple(p) for p in residual_key)
    recv_slots=[]
    for i in range(14):
        B=(R14_recv[i],R14_recv[(i+1)%14])
        path=tuple(R14_recv[(i+2+j)%14] for j in range(12))
        for orientation in (0,1):
            cycle=(recv_root,)+(path if orientation==0 else tuple(reversed(path)))
            matching=residual+(B,)
            r,J,DI,K,W=row_stats(cycle,matching)
            legal=F(recv_root,path[0]) and F(recv_root,path[-1])
            is_qualified=legal and K>=1 and W>=1
            recv_slots.append({
              "block_index":i,"borrowed_block":list(B),"orientation":orientation,
              "root_endpoint_legal":legal,"r":r,"J":J,"D_I":DI,
              "K":str(K),"complete_W":str(W),"qualified":is_qualified,
              "inverse_weight":str(w14/W) if is_qualified else "0"
            })
    assert len(recv_slots)==28 and all(x["root_endpoint_legal"] for x in recv_slots)
    recv_qualified=[x for x in recv_slots if x["qualified"]]
    L_recv=sum((w14/Q(x["complete_W"]) for x in recv_qualified),Q(0))
    C_recv=Q(2,9) # eight unchanged all-ordinary C4 inverses, each 1/36
    H_recv=C_recv+L_recv
    delta_recv=receiver_delta
    S0_recv=Q(0)
    SK_recv=(28-len(recv_qualified))*w14
    SW_recv=Q(140,423)+sum((w14*(1-Q(x["complete_W"])**-1) for x in recv_qualified),Q(0))
    final_recv=H_recv+delta_recv
    assert S0_recv+SK_recv+SW_recv==1-H_recv
    assert final_recv<1
    receiver_records.append({
      "root":str(recv_root),"directed_C14":list(map(str,R14_recv)),
      "retained_C4":"the original four ordinary vertices, unchanged",
      "residual_matching":[list(map(str,p)) for p in residual],
      "source_directions_contributing":len(origins),
      "long_inverse_slots":recv_slots,
      "qualified_long_slots":len(recv_qualified),
      "L_t":str(L_recv),"C_p":str(C_recv),"H_t":str(H_recv),
      "S0":str(S0_recv),"SK":str(SK_recv),"SW":str(SW_recv),
      "restoration_Delta_t":str(delta_recv),"final_load":str(final_recv)
    })
assert len(receiver_records)==6
max_final=max(Q(x["final_load"]) for x in receiver_records)
assert max_final==Q(1708,5031)

out={
 "scope":"literal 43-vertex R62 four-target pool and six ordinary-root receiver flow; not arbitrary-n",
 "source_commit_scope":"R62 checkpoint based on bc801821975f17c90da855b50016849367eb5b0b",
 "Q13_cycle":list(map(str,Qcycle)),
 "residual_matching":[list(map(str,p)) for p in D],
 "pool_targets":pool_records,
 "pool_summary":{
   "physical_targets":len(pool_records),
   "source_directions_per_target":[2],
   "qualified_long_slots_per_target":sorted(x["qualified_long_slots"] for x in pool_records),
   "actual_rho_per_target":["1"],
   "all_post_withdrawal_loads_at_most_one":all(x["post_withdrawal_pool_load"]=="1" for x in pool_records),
   "qualification_rule":"root endpoint legality AND original K>=1 AND complete W>=1"
 },
 "old_row":{
   "beta":"3/188","complete_W":str(source_W),"K":str(source_K),"f_s":str(f),
   "deduplicated_pool_targets":len(P_s),"ell_s":str(ell),
   "restoration_exit_count_per_direction":6,
   "restoration_per_exit_per_direction":str(per_exit)
 },
 "ordinary_root_receiver_columns":receiver_records,
 "ordinary_root_receiver_summary":{
   "physical_columns":len(receiver_records),
   "source_directions_per_column":[2],
   "combined_restoration_per_column":str(receiver_delta),
   "all_six_full_columns_checked":True,
   "maximum_final_load":str(max_final),
   "strict_margin":str(1-max_final)
 },
 "status":"ALL_FOUR_POOL_TARGETS_AND_SIX_RECEIVER_COLUMNS_CLOSED_FOR_LITERAL_43V",
 "arbitrary_n_conjecture":"OPEN"
}
print(json.dumps(out,indent=2,sort_keys=True))
