#!/usr/bin/env python3
"""Exact R52 short-C4 / long-C14 slot separation and shared pool ledger.

This is a named 43-vertex R50+x target. It does not rerun the four
high groups, the earlier 43-point flow, or any R61 computation.
"""
import json
from fractions import Fraction as Q
from itertools import combinations

ROOT = 10
# Original R50 core F-edge graph on 0,...,11.
F_EDGES = {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
    (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
    (5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}
F_EDGES = {tuple(sorted(e)) for e in F_EDGES}

def F(a,b):
    if a == b:
        return False
    if isinstance(a,int) and isinstance(b,int):
        return tuple(sorted((a,b))) in F_EDGES
    return True

def row_stats(cycle, matching, A):
    n, m = len(cycle), len(matching)
    r = sum(not F(v,z) for v in cycle for edge in matching for z in edge)
    J = 0
    for i in range(n):
        a,b = cycle[i-1],cycle[(i+1)%n]
        for u,v in matching:
            J += int(not F(a,u) and not F(b,v))
            J += int(not F(a,v) and not F(b,u))
    DI = 4*(m*n-r)+2*J
    K = (Q(m)-Q(r,n))/A
    W = Q(DI,4*n)/A
    return r,J,DI,K,W

def canon(cycle):
    cycle = tuple(cycle)
    return min((cycle[i:]+cycle[:i] for i in range(len(cycle))),
               key=lambda z: tuple((isinstance(x,str),str(x)) for x in z))

# One actual selected core C5 support and its deletion matching. This is
# selector metadata, not a disjoint component of the pool target.
C5_SUPPORT = (0,8,7,9,10)
D = ((0,8),(7,9))
SAT = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
SAT_VERTICES = {v for cyc in SAT for v in cyc}
assert all(F(C5_SUPPORT[i],C5_SUPPORT[(i+1)%5]) for i in range(5))
assert all(not F(a,b) for a,b in combinations(C5_SUPPORT,2)
           if tuple(sorted((a,b))) not in {
               tuple(sorted((C5_SUPPORT[i],C5_SUPPORT[(i+1)%5])))
               for i in range(5)
           })

# The short source-side receiver circle is not retained as a C4 component
# in the C5 pool description. Its four ordinary vertices are recovered
# from the short inverse key and are disjoint from the actual long C14.
C4 = ("o6","o7","o8","o9")
# The pool's displayed C5 is obtained by absorbing the short C4 at root 10.
# Deleting root 10 and closing its two neighbors recovers the source-side C4.
POOL_C5 = (ROOT,)+C4
assert len(POOL_C5)==5
assert all(F(POOL_C5[i],POOL_C5[(i+1)%5]) for i in range(5))
Q13 = (2,3,4,5,6,"o0",11,10,"o1","o2","o3","o4","o5")
B0 = (1,"p0")
assert len(Q13)==13 and ROOT in Q13 and set(Q13).isdisjoint(C4)
assert set(C4).issubset(set(POOL_C5))
assert set(D[0]+D[1]).isdisjoint(set(Q13))
assert set(B0).isdisjoint(set(Q13))
i = Q13.index(ROOT)
path = Q13[i+1:]+Q13[:i]
C14 = path+B0
assert len(C14)==14 and len(set(C14))==14
assert set(C4).isdisjoint(C14)
assert set(POOL_C5).isdisjoint(C14)
assert set(POOL_C5).isdisjoint(set(D[0]+D[1]))
assert set(D[0]+D[1]).isdisjoint(C14)
assert set(C4).isdisjoint(set(D[0]+D[1]))
assert set(C4).isdisjoint(set(B0))

# The full physical pool key is shared by the two source families.
POOL_KEY = (ROOT, C5_SUPPORT, D, canon(POOL_C5), canon(C14), "four-C5-satellites")

# Short keys: four adjacent blocks of the actual short C4, two directions.
short_rows = []
short_keys = set()
A = Q(47,39)  # Phi({C4,C14}) for e=14.
beta4 = Q(13,188)
for i in range(4):
    block = (C4[i],C4[(i+1)%4])
    path2 = (C4[(i+2)%4],C4[(i+3)%4])
    for direction in (0,1):
        Q3 = (ROOT,)+(path2 if direction==0 else tuple(reversed(path2)))
        M6 = D+(block,)
        legal = F(ROOT,path2[0]) and F(ROOT,path2[-1])
        r,J,DI,K,W = row_stats(Q3,M6,A)
        key = (POOL_KEY,"short-C4-recovered-from-C5",canon(C4),block,direction,Q3,tuple(M6))
        assert key not in short_keys
        short_keys.add(key)
        assert legal and K>=1 and W>=1
        short_partition = set(Q3) | set(M6[0]+M6[1]+M6[2]) | set(C14) | SAT_VERTICES
        assert len(short_partition)==43 and short_partition==ALL_VERTICES
        short_rows.append({
            "block_index":i,"direction":direction,"block":list(block),
            "Q3":list(Q3),"matching":list(map(list,M6)),
            "legal":legal,"r":r,"J":J,"D_I":DI,
            "K":str(K),"W":str(W),"normalized_weight":str(beta4/W)
        })
assert len(short_rows)==8
assert {x["K"] for x in short_rows}=={"91/47"}
assert {x["W"] for x in short_rows}=={"91/47"}

# Long keys: all 14 adjacent blocks x two directions of actual C14.
beta14 = Q(3,188)
long_rows = []
long_keys = set()
for i in range(14):
    block = (C14[i],C14[(i+1)%14])
    path12 = tuple(C14[(i+2+j)%14] for j in range(12))
    for direction in (0,1):
        Q13_inv = (ROOT,)+(path12 if direction==0 else tuple(reversed(path12)))
        M6 = D+(block,)
        legal = F(ROOT,path12[0]) and F(ROOT,path12[-1])
        r,J,DI,K,W = row_stats(Q13_inv,M6,A)
        key = (POOL_KEY,"long-C14",canon(C14),block,direction,Q13_inv,tuple(M6))
        assert key not in long_keys
        long_keys.add(key)
        qualified = legal and K>=1 and W>=1
        long_partition = set(Q13_inv) | set(M6[0]+M6[1]+M6[2]) | set(C4) | SAT_VERTICES
        assert len(long_partition)==43 and long_partition==ALL_VERTICES
        long_rows.append({
            "block_index":i,"direction":direction,"block":list(block),
            "Q13":list(Q13_inv),"matching":list(map(list,M6)),
            "legal":legal,"r":r,"J":J,"D_I":DI,
            "K":str(K),"W":str(W),"qualified":qualified,
            "normalized_weight":str(beta14/W) if qualified else "0"
        })
assert len(long_rows)==28
legal_long = [x for x in long_rows if x["legal"]]
qualified_long = [x for x in long_rows if x["qualified"]]
assert sorted({x["block_index"] for x in legal_long}) == [0,1,2,11,12]
assert sorted({x["block_index"] for x in qualified_long}) == [0,1,2]
assert len(legal_long)==10 and len(qualified_long)==6

# The short and long slot identities share the same pool key, but their
# actual source-side consumed components and borrowed endpoint sets differ.
assert short_keys.isdisjoint(long_keys)
short_borrowed = {x for row in short_rows for x in row["block"]}
long_borrowed = {x for row in long_rows for x in row["block"]}
assert short_borrowed.isdisjoint(long_borrowed)
assert {len(x["Q3"]) for x in short_rows}=={3}
assert {len(x["Q13"]) for x in long_rows}=={13}

# Complete single-column inverse load: all qualified short and long slots
# are summed ONCE in the same pool column, not given private capacities.
H_short = sum((Q(x["normalized_weight"]) for x in short_rows),Q(0))
H_long = sum((Q(x["normalized_weight"]) for x in qualified_long),Q(0))
H = H_short+H_long
S0 = (28-len(legal_long))*beta14
SK = (len(legal_long)-len(qualified_long))*beta14
SW = sum((beta4-Q(x["normalized_weight"]) for x in short_rows),Q(0))
SW += sum((beta14-Q(x["normalized_weight"]) for x in qualified_long),Q(0))
assert H_short == Q(2,7)
assert H_long == Q(2521,34440)
assert H == Q(12361,34440)
assert S0 == Q(27,94)
assert SK == Q(3,47)
assert SW == Q(469453,1618680)
assert H+S0+SK+SW == 1

# R50 root allocation for this selected C5 support is 1/2 per new
# direction, hence aggregate physical pool demand h=1.
h = Q(1)
rho = max(Q(0),H+h-1)/H
post_load = (1-rho)*H+h
assert rho==1 and post_load==1

out = {
    "scope":"one exact R50+x C5 pool target; structural R21/R52 short-C4 versus long-C14 slot audit and one shared pool ledger",
    "pool_key":{
        "root":ROOT,"selected_core_C5_support":list(C5_SUPPORT),
        "deletion_matching":list(map(list,D)),
        "pool_C5_cycle":list(map(str,POOL_C5)),
        "directed_C14":list(map(str,C14)),
        "target_component_sizes":{"C5":5,"M4":4,"C14":14,"satellites":20,"total":43},
        "satellites":[list(cyc) for cyc in SAT]
    },
    "short_component":{
        "C4":list(C4),"recovered_from_pool_C5_by_deleting_root_and_closing_its_two_neighbors":True,
        "source_component_not_retained_as_a_separate_pool_target_cycle":True,
        "formal_slots":8,"legal_and_original_KW_qualified":8,
        "K":"91/47","W":"91/47","per_direction_weight":"1/28",
        "source_rows":short_rows
    },
    "long_component":{
        "C14":list(map(str,C14)),"formal_slots":28,
        "legal_slots":10,"original_KW_qualified_slots":6,
        "legal_block_indices":[0,1,2,11,12],
        "qualified_block_indices":[0,1,2],
        "source_rows":long_rows
    },
    "separation":{
        "same_full_pool_key":True,
        "all_short_source_partitions_exact_order_43":True,
        "all_long_source_partitions_exact_order_43":True,
        "short_borrowed_vertices":sorted(short_borrowed),
        "long_borrowed_vertices":sorted(long_borrowed),
        "borrowed_endpoint_sets_disjoint":True,
        "short_Q_length":3,"long_Q_length":13,
        "short_long_slot_keys_disjoint":True,
        "reason":"The pool C5 is the root plus the four vertices of the short C4. Removing the root and closing its two C5 neighbors uniquely recovers the source-side C4. The C14 is a separate disjoint target component. Thus every short borrowed pair lies in V(C5)\\{root}, every long borrowed pair lies in V(C14), and the endpoint sets cannot coincide. The C4 is not assumed to remain as a separate pool-target cycle."
    },
    "shared_capacity":{
        "A":"47/39","beta4":"13/188","beta14":"3/188",
        "H_short":str(H_short),"H_long":str(H_long),"H_total":str(H),
        "S0":str(S0),"SK":str(SK),"SW":str(SW),
        "h_t":str(h),"rho_t":str(rho),"final_pool_load":str(post_load),
        "identity":"H+S0+SK+SW=1; (1-rho_t)H+h_t=1"
    },
    "limits":"Named exact target and inherited source profile. Proves structural slot separation and shared capacity for this target; it is not an arbitrary-n source-union theorem."
}
print(json.dumps(out,indent=2,sort_keys=True))
