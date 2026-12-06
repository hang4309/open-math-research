#!/usr/bin/env python3
"""R62 fixed-core certificate for the ordinary actual {4,14} profile.

This is a finite certificate for the unchanged R50+x 12-core and the
R50/R51 selected support/root allocations. It is not an arbitrary-n proof
and does not regenerate the full R50/R51 global source-union flow.

The checker reconstructs the literal core F graph, selected C5/C7 supports,
actual matching rows, K gates, complete W lower bound, directed physical
ordinary-root exits, root pool modes, and exact rational loss/exit ratios.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, permutations, product
import json

CORE = tuple(range(12))
F_EDGES = {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
    (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
    (5,8),(7,9),(6,10),(5,7),(6,8),
    (0,11),(5,11),(10,11),
}
F_EDGES = {tuple(sorted(e)) for e in F_EDGES}
assert len(F_EDGES) == 21

def F(a,b):
    if a == b:
        return False
    if isinstance(a,int) and isinstance(b,int):
        return tuple(sorted((a,b))) in F_EDGES
    return True

def atom_key(x):
    return (isinstance(x,str), str(x))

def pair_key(p):
    return tuple(sorted(p,key=atom_key))

def matching_key(pairs):
    return tuple(sorted((pair_key(p) for p in pairs),key=lambda p:tuple(atom_key(x) for x in p)))

def matchings(vertices):
    vertices = tuple(sorted(vertices))
    if not vertices:
        yield ()
        return
    a = vertices[0]
    for j in range(1,len(vertices)):
        b=vertices[j]
        if F(a,b):
            rest = vertices[1:j] + vertices[j+1:]
            for tail in matchings(rest):
                yield ((a,b),) + tail

M3 = set()
for six in combinations(CORE,6):
    for M in matchings(six):
        M3.add(matching_key(M))
assert len(M3) == 455

C5 = {
    "T":  ((0,8,7,9,10), (9,10)),
    "U":  ((4,5,6,10,9), (9,10)),
    "V":  ((5,6,10,9,7), (7,9,10)),
    "W":  ((6,8,7,9,10), (6,8)),
    "X1": ((4,5,11,10,9), (4,5,9,10,11)),
    "X2": ((5,7,9,10,11), (5,7,9,10,11)),
}
H5 = {
    "T":  {9:Q(1),10:Q(1)},
    "U":  {9:Q(1),10:Q(1)},
    "V":  {7:Q(3,4),9:Q(3,4),10:Q(1,2)},
    "W":  {6:Q(1),8:Q(1)},
    "X1": {v:Q(2,5) for v in (4,5,9,10,11)},
    "X2": {v:Q(2,5) for v in (5,7,9,10,11)},
}
C7 = {
    "C7_56": (0,1,2,3,4,5,6),
    "C7_58": (0,1,2,3,4,5,8),
    "C7_5x": (0,1,2,3,4,5,11),
    "C7_78": (0,1,2,3,4,7,8),
    "C7_9t": (0,1,2,3,4,9,10),
}
ROOT7 = {
    "C7_56": {1:((0,6),(2,3),(4,5)),2:((0,1),(3,4),(5,6)),3:((0,6),(1,2),(4,5))},
    "C7_58": {1:((0,8),(2,3),(4,5)),2:((0,1),(3,4),(5,8)),3:((0,8),(1,2),(4,5))},
    "C7_78": {1:((0,8),(2,3),(4,7)),2:((0,1),(3,4),(7,8)),3:((0,8),(1,2),(4,7))},
    "C7_9t": {1:((0,10),(2,3),(4,9)),2:((0,1),(3,4),(9,10)),3:((0,10),(1,2),(4,9))},
    "C7_5x": {0:((1,2),(3,4),(5,11)),1:((0,11),(2,3),(4,5)),
              2:((0,1),(3,4),(5,11)),3:((0,11),(1,2),(4,5)),
              4:((0,1),(2,3),(5,11)),5:((0,11),(1,2),(3,4)),11:((0,1),(2,3),(4,5))},
}
H7 = {name:{v:(Q(2,7) if name=="C7_5x" else Q(2,3)) for v in roots} for name,roots in ROOT7.items()}

def add(groups,S,M,candidate):
    groups[(tuple(sorted(S)),matching_key(M))].append(candidate)

def r_value(S,M):
    return sum(not F(u,z) for u in S for p in M for z in p)

def c5_candidates(M,S):
    out=[]
    for name,(U0,roots) in C5.items():
        U=set(U0)
        for v in roots:
            if v not in S or (U & S)!={v}:
                continue
            D=U-{v}
            inside=[p for p in M if set(p)<=D]
            if len(inside)!=2 or set(inside[0])|set(inside[1])!=D:
                continue
            B=next(p for p in M if p not in inside)
            if set(B)&U:
                continue
            dD=sum(F(v,z) for p in inside for z in p)
            dB=sum(F(v,z) for z in B)
            if dD!=2 or dB not in (0,1,2):
                continue
            out.append({"support":name,"root":v,"D":tuple(sorted(D)),
                        "B":pair_key(B),"h":H5[name][v]})
    return out


# Exactly six requested row classes. No c=5,m=3 or c=4,m=3 expansion.
G_M3_C6_ALL=defaultdict(list)
for M in sorted(M3):
    ends={z for p in M for z in p}
    rem=set(CORE)-ends
    for S0 in combinations(sorted(rem),6):
        S=set(S0)
        if r_value(S,M)>23:
            continue
        for cand in c5_candidates(M,S):
            add(G_M3_C6_ALL,S,M,cand)

G_M3_C7_MIX=defaultdict(list)
for S0 in combinations(CORE,7):
    S=set(S0); outside=set(CORE)-S
    for name,(U0,roots) in C5.items():
        U=set(U0)
        for v in roots:
            if v not in S or (U&S)!={v}:
                continue
            D=U-{v}
            if not D<=outside:
                continue
            for pm in matchings(D):
                if sum(F(v,z) for pair in pm for z in pair)!=2:
                    continue
                for d in sorted(outside-D):
                    B=(d,"p0")
                    if 1+int(F(v,d)) not in (1,2):
                        continue
                    M=matching_key(list(pm)+[B])
                    if r_value(S,M)>23:
                        continue
                    add(G_M3_C7_MIX,S,M,{"support":name,"root":v,
                        "D":tuple(sorted(D)),"B":pair_key(B),"h":H5[name][v]})

G_M3_C8_ORD=defaultdict(list)
for S0 in combinations(CORE,8):
    S=set(S0);D=set(CORE)-S
    for name,(U0,roots) in C5.items():
        U=set(U0)
        for v in roots:
            if v not in S or (U&S)!={v} or U-{v}!=D:
                continue
            for pm in matchings(D):
                if sum(F(v,z) for pair in pm for z in pair)!=2:
                    continue
                M=matching_key(list(pm)+[("p0","p1")])
                if r_value(S,M)<=23:
                    add(G_M3_C8_ORD,S,M,{"support":name,"root":v,
                        "D":tuple(sorted(D)),"B":("p0","p1"),"h":H5[name][v]})

# m=4: c=4 all-core, c=5 mixed, c=6 ordinary; selected C7 table only.
G_M4_C4_ALL=defaultdict(list)
G_M4_C5_MIX=defaultdict(list)
G_M4_C6_ORD=defaultdict(list)
for csize,Sgroup in ((4,G_M4_C4_ALL),(5,G_M4_C5_MIX),(6,G_M4_C6_ORD)):
    for S0 in combinations(CORE,csize):
        S=set(S0);outside=set(CORE)-S
        for name,U0 in C7.items():
            U=set(U0)
            for v,pairs0 in ROOT7[name].items():
                if v not in S or (U&S)!={v}:
                    continue
                D=U-{v}
                if not D<=outside:
                    continue
                Dpairs=[pair_key(pair) for pair in pairs0]
                if csize==4:
                    if len(outside-D)!=2:
                        continue
                    outside_U=set(CORE)-U
                    for B0 in combinations(sorted(outside_U),2):
                        B=pair_key(B0)
                        if not F(*B) or set(S)!={v}|(outside_U-set(B)):
                            continue
                        M=matching_key(Dpairs+[B])
                        if r_value(S,M)<=36:
                            add(Sgroup,S,M,{"support":name,"root":v,
                                "D":tuple(sorted(D)),"B":B,"h":H7[name][v]})
                elif csize==5:
                    if len(outside-D)!=1:
                        continue
                    d=next(iter(outside-D))
                    B=(d,"p0")
                    M=matching_key(Dpairs+[B])
                    if r_value(S,M)<=36:
                        add(Sgroup,S,M,{"support":name,"root":v,
                            "D":tuple(sorted(D)),"B":pair_key(B),"h":H7[name][v]})
                else:
                    if D!=outside:
                        continue
                    B=("p0","p1");M=matching_key(Dpairs+[B])
                    if r_value(S,M)<=36:
                        add(Sgroup,S,M,{"support":name,"root":v,
                            "D":tuple(sorted(D)),"B":B,"h":H7[name][v]})

def gap_vectors(c,total):
    # Enumerate every weak composition, including all gaps >=3.
    return [g for g in product(range(total+1),repeat=c) if sum(g)==total]

def cyclic_orders(S):
    s=tuple(sorted(S))
    return [(s[0],)+p for p in permutations(s[1:])]

def exit_count(order,gaps,M):
    c=len(order);count=0
    for i,g in enumerate(gaps):
        u,v=order[i],order[(i+1)%c]
        if g==0:
            if not F(u,v):
                return None
        elif g==1:
            # I-splicing a-z-b to a-u-v-b does not require F(a,b).
            for a,b in M:
                count += 2*int(F(u,a) and F(v,b))
                count += 2*int(F(u,b) and F(v,a))
        elif g>=2:
            # Count each actual ordinary singleton and both orientations
            # of each matching pair. At a gap endpoint the other neighbor
            # can be a core vertex, so its F incidence must be tested.
            for j in range(g):
                prev=u if j==0 else ("o",i,j-1)
                nxt=v if j==g-1 else ("o",i,j+1)
                for pair in M:
                    a,b=pair
                    count += 2*int(F(prev,a) and F(nxt,b))
                    count += 2*int(F(prev,b) and F(nxt,a))
    return count

def pool_modes(order,gaps,cand):
    c=len(order);root=cand["root"];B=cand["B"]
    idx=order.index(root)
    pg=gaps[(idx-1)%c];ng=gaps[idx]
    prev=order[(idx-1)%c];nxt=order[(idx+1)%c]
    if pg>0 and ng>0:
        return 2
    if len(B)==2 and all(isinstance(z,int) for z in B):
        a,b=B
        if pg>0:
            return int(F(nxt,a))+int(F(nxt,b))
        if ng>0:
            return int(F(prev,a))+int(F(prev,b))
        return int(F(prev,a) and F(nxt,b))+int(F(prev,b) and F(nxt,a))
    if len(B)==2 and any(isinstance(z,str) for z in B) and any(isinstance(z,int) for z in B):
        d=next(z for z in B if isinstance(z,int))
        if pg>0:
            return 1+int(F(nxt,d))
        if ng>0:
            return 1+int(F(prev,d))
        return int(F(prev,d))+int(F(nxt,d))
    # Ordinary borrowed endpoints attach to either core neighbor; the
    # old core-core pair is not required by the I-splice.
    return 2

def make_Q_cycle(order,gaps):
    q=[]
    for i,v in enumerate(order):
        q.append(v)
        for j in range(gaps[i]):
            q.append(("o",i,j))
    return tuple(q)

def row_metrics(order,gaps,M):
    q=make_Q_cycle(order,gaps)
    L=len(q);m=len(M)
    r=sum(not F(v,z) for v in q for p in M for z in p)
    J=0
    for i in range(L):
        a,b=q[i-1],q[(i+1)%L]
        for u,v in M:
            J+=int(not F(a,u) and not F(b,v))
            J+=int(not F(a,v) and not F(b,u))
    DI=4*(m*L-r)+2*J
    A=Q(47,39)
    K=(Q(m)-Q(r,L))/A
    W=Q(DI,4*L)/A
    return q,r,J,DI,K,W

def physical_exit_keys(order,gaps,M):
    # Each key is (ordinary singleton root, actual borrowed pair,
    # literal attachment pattern, directed orientation).
    keys=[]
    c=len(order)
    for i,g in enumerate(gaps):
        u,v=order[i],order[(i+1)%c]
        if g==0:
            if not F(u,v):
                return None
        elif g==1:
            # Length-one gap: require endpoint-to-pair edges, not F(u,v).
            root=("o",i,0)
            for pair in M:
                a,b=pair
                for d,e in ((a,b),(b,a)):
                    if F(u,d) and F(v,e):
                        for direction in (0,1):
                            keys.append((root,pair,(u,d,v,e),direction))
        elif g>=2:
            # Enumerate every physical ordinary singleton in the gap,
            # not just the two endpoints of a length-two gap.
            for j in range(g):
                root=("o",i,j)
                prev=u if j==0 else ("o",i,j-1)
                nxt=v if j==g-1 else ("o",i,j+1)
                for pair in M:
                    a,b=pair
                    for d,e in ((a,b),(b,a)):
                        if F(prev,d) and F(nxt,e):
                            for direction in (0,1):
                                keys.append((root,pair,(prev,d,nxt,e),direction))
    if len(keys)!=len(set(keys)):
        raise AssertionError("duplicate physical directed ordinary exit key")
    return keys

def witness_pool_patterns(order,gaps,cand):
    q=make_Q_cycle(order,gaps)
    idx=q.index(cand["root"])
    prev=q[(idx-1)%len(q)]
    nxt=q[(idx+1)%len(q)]
    a,b=cand["B"]
    out=[]
    for left,right in ((a,b),(b,a)):
        if F(prev,left) and F(nxt,right):
            out.extend([[list((prev,left,nxt,right)),d] for d in (0,1)])
    return out

def directed_cycle_key(cycle):
    # Directed cycles are identified up to rotation; reversal remains distinct.
    rotations=[tuple(cycle[i:]+cycle[:i]) for i in range(len(cycle))]
    best=min(rotations,key=lambda z:tuple(atom_key(x) for x in z))
    return tuple(atom_key(x) for x in best)

def selected_pool_target_slot(order,gaps,M,cand,pattern,direction):
    q=make_Q_cycle(order,gaps)
    root=cand["root"]
    idx=q.index(root)
    prev=q[(idx-1)%len(q)]
    nxt=q[(idx+1)%len(q)]
    if pattern[0]!=prev or pattern[2]!=nxt:
        raise AssertionError("pool attachment pattern does not match the actual Q neighbors")
    left,right=pattern[1],pattern[3]
    if pair_key((left,right))!=pair_key(cand["B"]):
        raise AssertionError("pool attachment pattern does not use the selected borrowed pair")
    if not (F(prev,left) and F(left,right) and F(right,nxt)):
        raise AssertionError("selected I output is not an actual F-cycle")
    path=q[idx+1:]+q[:idx]
    cycle=tuple(path)+(left,right)
    if direction==1:
        cycle=tuple(reversed(cycle))
    target=(root,directed_cycle_key(cycle),
            matching_key([p for p in M if pair_key(p)!=pair_key(cand["B"])]))
    # R21 inverse identity: in this target, the borrowed pair is one
    # actual adjacent 2-vertex block of this C14, with its orientation.
    slot=(pair_key(cand["B"]),direction)
    return target,slot

def witness_core_F_edges(cands,M,exit_keys):
    edges=set()
    for a,b in M:
        if isinstance(a,int) and isinstance(b,int) and F(a,b):
            edges.add(tuple(sorted((a,b))))
    for cand in cands:
        U= C5[cand["support"]][0] if cand["support"] in C5 else C7[cand["support"]]
        for i,u in enumerate(U):
            v=U[(i+1)%len(U)]
            if F(u,v):
                edges.add(tuple(sorted((u,v))))
    for key in exit_keys:
        pattern=key[2]
        for i in range(0,len(pattern)-1,2):
            u,v=pattern[i],pattern[i+1]
            if isinstance(u,int) and isinstance(v,int) and F(u,v):
                edges.add(tuple(sorted((u,v))))
    return [list(e) for e in sorted(edges)]

def evaluate(groups,c,total):
    gaps_all=gap_vectors(c,total)
    a_values=sorted({sum(x==2 for x in g) for g in gaps_all})
    enumerated_gap_lengths=sorted({x for g in gaps_all for x in g})
    min_exit={a:10**9 for a in a_values}
    min_witness={}
    max_ratio=Q(0);max_witness=None
    max_hsum=Q(0);active_roots=0
    min_K=None;min_W=None
    valid_arrangements=Counter()
    target_slot_owners={}
    selected_pool_slot_count=0
    for (S,M),cands in groups.items():
        hsum=sum(x["h"] for x in cands)
        max_hsum=max(max_hsum,hsum)
        active_roots+=len(cands)
        orders=cyclic_orders(S)
        for order in orders:
            pos={v:i for i,v in enumerate(order)}
            for gaps in gaps_all:
                keys=physical_exit_keys(order,gaps,M)
                if keys is None:
                    continue
                modes=[pool_modes(order,gaps,x) for x in cands]
                row_pool_slots=[]
                for x,mode in zip(cands,modes):
                    patterns=witness_pool_patterns(order,gaps,x)
                    if len(patterns) != 2*mode:
                        raise AssertionError("pool mode count differs from explicitly legal attachment patterns")
                    for pattern,direction in patterns:
                        target,slot=selected_pool_target_slot(order,gaps,M,x,pattern,direction)
                        row_pool_slots.append((target,slot))
                if len(row_pool_slots)!=len(set(row_pool_slots)):
                    raise AssertionError("two selected support/root channels reuse one physical target slot")
                for target_slot in row_pool_slots:
                    if target_slot in target_slot_owners:
                        raise AssertionError("distinct fixed-core source rows reuse one R21 physical inverse slot")
                    target_slot_owners[target_slot]=(S,M,order,gaps)
                selected_pool_slot_count+=len(row_pool_slots)
                loss=sum(Q(2)*x["h"]*mode for x,mode in zip(cands,modes))
                if len(keys)==0:
                    if loss>0:
                        raise AssertionError("positive selected-pool loss has zero legal physical exits")
                    continue
                exits=len(keys)
                if exits!=exit_count(order,gaps,M):
                    raise AssertionError("count-only exits differ from physical key set")
                qcycle,r,J,DI,K,W=row_metrics(order,gaps,M)
                if K<1 or W<1:
                    raise AssertionError("accepted R62 row fails original K or complete W")
                min_K=K if min_K is None else min(min_K,K)
                min_W=W if min_W is None else min(min_W,W)
                ratio=loss/exits
                a=sum(x==2 for x in gaps)
                valid_arrangements[a]+=1
                if exits<min_exit[a]:
                    min_exit[a]=exits
                    min_witness[a]={"S":list(S),"M":[list(p) for p in M],
                        "supports":[[x["support"],x["root"],str(x["h"])] for x in cands],
                        "Q_core_order":list(order),"gap_vector":list(gaps),
                        "exits":exits,"loss_cap_over_f":str(loss),
                        "ratio":str(ratio),"pool_modes":modes}
                if ratio>max_ratio:
                    max_ratio=ratio
                    max_witness={"S":list(S),"M":[list(p) for p in M],
                        "supports":[{"support":x["support"],"root":x["root"],
                            "D":[list(p) for p in matching_key([p for p in M if set(p)<=set(x["D"])])],
                            "borrowed_pair":list(x["B"]),"h":str(x["h"]),
                            "D_root_degree":sum(F(x["root"],z) for z in x["D"]),
                            "borrowed_pair_root_degree":sum(F(x["root"],z) for z in x["B"]),
                            "total_root_matching_degree":sum(F(x["root"],z) for z in x["D"])+sum(F(x["root"],z) for z in x["B"]),
                            "pool_modes":mode,"potential_directed_pool_outputs":2*mode}
                            for x,mode in zip(cands,modes)],
                        "Q_core_order":list(order),"gap_vector":list(gaps),
                        "Q_cycle":list(qcycle),"r":r,"J":J,"D_I":DI,
                        "K":str(K),"W":str(W),
                        "exits":exits,"physical_exit_keys":keys,
                        "core_F_edges_used":witness_core_F_edges(cands,M,keys),
                        "pool_pattern_details":[
                            {"support":x["support"],"root":x["root"],
                             "borrowed_pair":list(x["B"]),"h":str(x["h"]),
                             "pool_modes":mode,"potential_directed_pool_outputs":2*mode,
                             "patterns":witness_pool_patterns(order,gaps,x)}
                            for x,mode in zip(cands,modes)],
                        "loss_cap_over_f":str(loss),
                        "actual_loss_or_rho_claim":"none; this is only a conservative loss upper bound",
                        "ratio":str(ratio),"pool_modes":modes,
                        "f_beta_over_W":str(Q(3,188)/W),
                        "loss_cap_absolute":str(loss*Q(3,188)/W),
                        "per_exit_cap_absolute":str(loss*Q(3,188)/W/exits),
                        "support_name_aliases":{"X1":"R54 U_x"},
                        "selector_scope":"uses the inherited R54 positive root/allocation table; not an independent reconstruction of the global source selector",
                        "actual_loss_or_rho_claim":"none; loss_cap is an upper bound only"}
    return {"rows":len(groups),"active_root_entries":active_roots,
        "max_h_sum_per_row":str(max_hsum),
        "min_exits_by_long2_gaps":{str(k):v for k,v in min_exit.items()},
        "max_loss_exit_ratio":str(max_ratio),
        "unique_selected_pool_target_slots":selected_pool_slot_count,
        "minimum_original_K":str(min_K),"minimum_complete_W":str(min_W),
        "valid_arrangements_by_long2_gaps":{str(k):v for k,v in valid_arrangements.items()},
        "enumerated_gap_lengths":enumerated_gap_lengths,
        "enumerated_gap_vector_count":len(gaps_all),
        "min_witnesses":{str(k):v for k,v in min_witness.items()},
        "max_ratio_witness":max_witness}


# Enumerate only the six prescribed classes.
RESULTS={
 "m3_c6_all_core":evaluate(G_M3_C6_ALL,6,7),
 "m3_c7_mixed":evaluate(G_M3_C7_MIX,7,6),
 "m3_c8_ordinary":evaluate(G_M3_C8_ORD,8,5),
 "m4_c4_all_core":evaluate(G_M4_C4_ALL,4,9),
 "m4_c5_mixed":evaluate(G_M4_C5_MIX,5,8),
 "m4_c6_ordinary":evaluate(G_M4_C6_ORD,6,7),
}
assert all(v["rows"]>0 and sum(v["valid_arrangements_by_long2_gaps"].values())>0 for v in RESULTS.values())
alpha=max(Q(v["max_loss_exit_ratio"]) for v in RESULTS.values())
out={
 "scope":"exact six fixed-core classes for ordinary actual {C4,C14}; no arbitrary-n theorem",
 "classes":RESULTS,
 "maximum_conservative_loss_cap_per_exit":str(alpha),
 "target_alpha":"2/3",
 "gap_enumeration":"all weak compositions of the prescribed total gap count; no per-gap upper truncation",
 "conditional_scalar":{
   "C":"2/9","L":"21/47","alpha":str(alpha),
   "bound":str(Q(2,9)+(1+alpha)*Q(21,47)),
   "margin":str(1-(Q(2,9)+(1+alpha)*Q(21,47))),
   "claim":"conditional only; physical slot injection and shared complete-column proof remain separate"
 },
 "no_pool_exclusions":{
   "m3_c_ge_9":"fewer than four core deletion endpoints remain",
   "m4_c_ge_7":"fewer than six core deletion endpoints remain",
   "m_ge_5":"fixed 12-core has no induced odd C9 or C11"
 },
 "arbitrary_n_conjecture":"OPEN"
}
print(json.dumps(out,indent=2,sort_keys=True))
