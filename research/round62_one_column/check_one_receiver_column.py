#!/usr/bin/env python3
"""R62: exhaustive inverse-source audit of one fixed physical C14 receiver column.

The receiver key is fixed from CHECKPOINT.md, never selected by list position.
All 28 inverse slots are classified across m4/c4, m4/c5 and m4/c6.
For every affected core pool, its h_t is rebuilt from all 28 inverse slots
and all three relevant source classes, with support allocations deduplicated
by (root,D) only after the full target key is fixed.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE_FILE = ROOT / "audit/narayanan01/round62/certificates/run34/m4c4_candidate_groups.json"
FIXED_FILE = ROOT / "audit/narayanan01/round62/certificates/run31/r62_fixed_core_output.json"
candidate_raw = CANDIDATE_FILE.read_bytes()
fixed_raw = FIXED_FILE.read_bytes()
assert hashlib.sha256(candidate_raw).hexdigest() == "9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d"
assert hashlib.sha256(fixed_raw).hexdigest() == "1fab189c68f550000696a315452a544c617b25e57cc949ad326391e7770d612b"
GROUPS = json.loads(candidate_raw)["all_groups"]
FIXED = json.loads(fixed_raw)
assert len(GROUPS) == 86
assert FIXED["scope"] == "exact six fixed-core classes for ordinary actual {C4,C14}; no arbitrary-n theorem"
assert FIXED["no_pool_exclusions"]["m4_c_ge_7"] == "fewer than six core deletion endpoints remain"

CORE = tuple(range(12))
CORE_F = {tuple(sorted(e)) for e in (
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
    (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
    (5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
)}
assert len(CORE_F) == 21

def F(a,b):
    if a == b:
        return False
    if isinstance(a,int) and isinstance(b,int):
        return tuple(sorted((a,b))) in CORE_F
    return True

def atom_key(x):
    return (isinstance(x,str), str(x))

def pair_key(p):
    return tuple(sorted(tuple(p), key=atom_key))

def matching_key(m):
    return tuple(sorted((pair_key(p) for p in m),
                        key=lambda p: tuple(atom_key(x) for x in p)))

def pair_profile_key(pair):
    """Forget labels of ordinary vertices, but preserve core/ordinary endpoint type."""
    core = tuple(sorted(x for x in pair if isinstance(x,int)))
    ordinary_count = sum(not isinstance(x,int) for x in pair)
    if len(core)==2 and ordinary_count==0:
        return ("cc",core)
    if len(core)==1 and ordinary_count==1:
        return ("co",core[0])
    if len(core)==0 and ordinary_count==2:
        return ("oo",)
    raise AssertionError(("not a two-endpoint matching edge",pair))

def matching_profile_key(matching):
    return tuple(sorted(pair_profile_key(p) for p in matching))

def resolve_borrowed_pair(candidate_pair, matching):
    matches = [tuple(p) for p in matching
               if pair_profile_key(p)==pair_profile_key(candidate_pair)]
    assert len(matches)==1, (candidate_pair,matching,matches)
    return matches[0]

def canon_directed(cycle):
    cycle = tuple(cycle)
    return min((cycle[i:]+cycle[:i] for i in range(len(cycle))),
               key=lambda c: tuple(atom_key(x) for x in c))

def canon_undirected(cycle):
    cycle = tuple(cycle)
    return min(canon_directed(cycle), canon_directed(tuple(reversed(cycle))),
               key=lambda c: tuple(atom_key(x) for x in c))

def target_key(root, C14, residual):
    return (root, canon_directed(C14), matching_key(residual))

def key_json(key):
    root, C14, residual = key
    return {"root":repr(root), "directed_C14_mod_rotation":[repr(x) for x in C14],
            "undirected_C14_equivalence_class":[repr(x) for x in canon_undirected(C14)],
            "residual_matching":[[repr(x) for x in p] for p in residual]}

def row_stats(cycle, matching, A=Q(47,39)):
    n,m = len(cycle),len(matching)
    r = sum(not F(v,z) for v in cycle for p in matching for z in p)
    J = 0
    for i in range(n):
        a,b = cycle[i-1],cycle[(i+1)%n]
        for u,v in matching:
            J += int(not F(a,u) and not F(b,v))
            J += int(not F(a,v) and not F(b,u))
    DI = 4*(m*n-r)+2*J
    K = (Q(m)-Q(r,n))/A
    W = Q(DI,4*n)/A
    return {"r":r,"J":J,"D_I":DI,"K":K,"W":W}

# Complete R50/R51 C7 support/root table for the m=4, c=5 and c=6
# source classes. The m=4,c=4 class is supplied by the independently
# reconstructed 86-group JSON above.
C7 = {
    "C7_56": (0,1,2,3,4,5,6),
    "C7_58": (0,1,2,3,4,5,8),
    "C7_78": (0,1,2,3,4,7,8),
    "C7_9t": (0,1,2,3,4,9,10),
    "C7_5x": (0,1,2,3,4,5,11),
}
ROOT7 = {
    "C7_56": {1:((0,6),(2,3),(4,5)), 2:((0,1),(3,4),(5,6)), 3:((0,6),(1,2),(4,5))},
    "C7_58": {1:((0,8),(2,3),(4,5)), 2:((0,1),(3,4),(5,8)), 3:((0,8),(1,2),(4,5))},
    "C7_78": {1:((0,8),(2,3),(4,7)), 2:((0,1),(3,4),(7,8)), 3:((0,8),(1,2),(4,7))},
    "C7_9t": {1:((0,10),(2,3),(4,9)), 2:((0,1),(3,4),(9,10)), 3:((0,10),(1,2),(4,9))},
    "C7_5x": {0:((1,2),(3,4),(5,11)), 1:((0,11),(2,3),(4,5)),
              2:((0,1),(3,4),(5,11)), 3:((0,11),(1,2),(4,5)),
              4:((0,1),(2,3),(5,11)), 5:((0,11),(1,2),(3,4)),
              11:((0,1),(2,3),(4,5))},
}
H7 = {name:{v:(Q(2,7) if name=="C7_5x" else Q(2,3)) for v in roots}
      for name,roots in ROOT7.items()}

GROUP_LOOKUP = {}
for gi,g in enumerate(GROUPS):
    k = (tuple(sorted(g["S"])), matching_key(tuple(tuple(p) for p in g["M"])))
    assert k not in GROUP_LOOKUP
    GROUP_LOOKUP[k] = gi

def r_value(S, matching):
    return sum(not F(u,z) for u in S for p in matching for z in p)

def selector_candidates(source, matching):
    """Return every inherited selected C7 support candidate for this exact source class."""
    S = tuple(sorted(x for x in source if isinstance(x,int)))
    m = len(matching)
    if m != 4:
        return []
    if len(S) == 4:
        gi = GROUP_LOOKUP.get((S, matching_key(matching)))
        if gi is None:
            return []
        return [{"support":c["support"],"root":c["root"],"D":tuple(c["D"]),
                 "borrowed_pair":tuple(c["borrowed_pair"]),"h":Q(c["h_t"]),
                 "source_class":"m4_c4","group_index":gi}
                for c in GROUPS[gi]["physical_root_deletion_keys"]]
    if len(S) not in (5,6):
        # The sealed fixed-core classification excludes m4,c>=7.
        return []
    Sset = set(S)
    outside = set(CORE)-Sset
    out = []
    for name,U0 in C7.items():
        U = set(U0)
        for v,pairs0 in ROOT7[name].items():
            if v not in Sset or (U & Sset) != {v}:
                continue
            D = U-{v}
            if not D <= outside:
                continue
            if len(S)==5:
                remaining = outside-D
                if len(remaining)!=1:
                    continue
                d = next(iter(remaining))
                B = (d,"p0")
                M = matching_key(list(pairs0)+[B])
                if matching_profile_key(list(pairs0)+[B]) != matching_profile_key(matching) or r_value(S,matching)>36:
                    continue
                out.append({"support":name,"root":v,"D":tuple(sorted(D)),
                            "borrowed_pair":B,"h":H7[name][v],
                            "source_class":"m4_c5","group_index":None})
            else:
                if D != outside:
                    continue
                B = ("p0","p1")
                M = matching_key(list(pairs0)+[B])
                if matching_profile_key(list(pairs0)+[B]) != matching_profile_key(matching) or r_value(S,matching)>36:
                    continue
                out.append({"support":name,"root":v,"D":tuple(sorted(D)),
                            "borrowed_pair":B,"h":H7[name][v],
                            "source_class":"m4_c6","group_index":None})
    return out

def physical_exits(source, matching):
    out = []
    for j,root in enumerate(source):
        if isinstance(root,int):
            continue
        prev,nxt = source[j-1],source[(j+1)%len(source)]
        for pair in matching:
            for d,e in (pair,tuple(reversed(pair))):
                if not (F(prev,d) and F(nxt,e)):
                    continue
                path = source[j+1:]+source[:j]
                residual = tuple(p for p in matching if pair_key(p)!=pair_key(pair))
                for direction in (0,1):
                    C14 = tuple(reversed(path+(d,e))) if direction else path+(d,e)
                    out.append(target_key(root,C14,residual))
    assert len(out)==len(set(out))
    return out

def make_pool_targets(source, matching, candidates):
    targets = {}
    for c in candidates:
        root = c["root"]
        i = source.index(root)
        prev,nxt = source[i-1],source[(i+1)%len(source)]
        borrowed_pair = resolve_borrowed_pair(c["borrowed_pair"],matching)
        a,b = borrowed_pair
        for left,right in ((a,b),(b,a)):
            if not (F(prev,left) and F(left,right) and F(right,nxt)):
                continue
            path = source[i+1:]+source[:i]
            residual = tuple(p for p in matching if pair_key(p)!=pair_key(borrowed_pair))
            for direction in (0,1):
                C14 = tuple(reversed(path+(left,right))) if direction else path+(left,right)
                k = target_key(root,C14,residual)
                rec = targets.setdefault(k,{"root":root,"C14":C14,"residual":residual,"supports":{}})
                sid = (root,tuple(sorted(c["D"])))
                old = rec["supports"].get(sid)
                assert old is None or old["h"]==c["h"]
                if old is None:
                    rec["supports"][sid] = {"h":c["h"],"support":c["support"],
                        "source_class":c["source_class"],"group_index":c["group_index"]}
    return targets

def pool_ledger(root,C14,residual):
    w4,w14,A = Q(13,188),Q(3,188),Q(47,39)
    C4 = ("c0","c1","c2","c3")
    Cp = Q(0)
    for i in range(4):
        B = (C4[i],C4[(i+1)%4])
        path = (C4[(i+2)%4],C4[(i+3)%4])
        for orientation in (0,1):
            cycle = (root,)+(tuple(reversed(path)) if orientation else path)
            st = row_stats(cycle,tuple(residual)+(B,),A)
            if F(root,path[0]) and F(root,path[-1]) and st["K"]>=1 and st["W"]>=1:
                Cp += w4/st["W"]
    L = Q(0)
    legal = qualified = 0
    for i in range(14):
        B = (C14[i],C14[(i+1)%14])
        path = tuple(C14[(i+2+j)%14] for j in range(12))
        is_legal = F(root,path[0]) and F(root,path[-1])
        if is_legal:
            legal += 1
        for orientation in (0,1):
            cycle = (root,)+(tuple(reversed(path)) if orientation else path)
            st = row_stats(cycle,tuple(residual)+(B,),A)
            if is_legal and st["K"]>=1 and st["W"]>=1:
                L += w14/st["W"]
                qualified += 1
    return {"C_p":Cp,"L":L,"H":Cp+L,"legal_long":legal,"qualified_long":qualified}

def global_target_supports(root,C14,residual):
    """Reconstruct h_t from all 28 inverse slots and all relevant m4 source classes."""
    support_ids = {}
    slot_audit = []
    class_counts = Counter()
    for i in range(14):
        B = (C14[i],C14[(i+1)%14])
        path = tuple(C14[(i+2+j)%14] for j in range(12))
        for orientation in (0,1):
            source = (root,)+(tuple(reversed(path)) if orientation else path)
            matching = tuple(residual)+(B,)
            candidates = selector_candidates(source,matching)
            st = row_stats(source,matching)
            qualified = st["K"]>=1 and st["W"]>=1
            S = tuple(sorted(x for x in source if isinstance(x,int)))
            source_class = f"m4_c{len(S)}"
            class_counts[source_class] += 1
            selected_here = []
            if qualified:
                prev,nxt = source[-1],source[1]
                for c in candidates:
                    if c["root"] != root or pair_profile_key(c["borrowed_pair"]) != pair_profile_key(B):
                        continue
                    a,b = B
                    for left,right in ((a,b),(b,a)):
                        if not (F(prev,left) and F(left,right) and F(right,nxt)):
                            continue
                        rebuilt = target_key(root,source[1:]+(left,right),
                            tuple(p for p in matching if pair_key(p)!=pair_key(B)))
                        if rebuilt != target_key(root,C14,residual):
                            continue
                        sid = (root,tuple(sorted(c["D"])))
                        previous = support_ids.get(sid)
                        assert previous is None or previous["h"]==c["h"]
                        if previous is None:
                            support_ids[sid] = {"h":c["h"],"support":c["support"],
                                "source_classes":set(),"group_indices":set()}
                        support_ids[sid]["source_classes"].add(c["source_class"])
                        if c["group_index"] is not None:
                            support_ids[sid]["group_indices"].add(c["group_index"])
                        selected_here.append(repr(sid))
            slot_audit.append({"block_index":i,"block":[repr(x) for x in B],
                "orientation":orientation,"source_core_count":len(S),
                "source_class":source_class,"candidate_count":len(candidates),
                "K":str(st["K"]),"W":str(st["W"]),"qualified":qualified,
                "selected_support_ids":sorted(set(selected_here))})
    total_h = sum((x["h"] for x in support_ids.values()),Q(0))
    serialized = [{"root":repr(sid[0]),"D":list(sid[1]),"support_id_repr":repr(sid),"h":str(x["h"]),
        "support":x["support"],"source_classes":sorted(x["source_classes"]),
        "group_indices":sorted(x["group_indices"])} for sid,x in sorted(support_ids.items(),key=lambda z:repr(z[0]))]
    return {"h_t":total_h,"support_ids":serialized,"slot_audit":slot_audit,
            "class_slot_counts":dict(sorted(class_counts.items()))}

def source_withdrawal(source,matching,candidates):
    targets = make_pool_targets(source,matching,candidates)
    sum_rho = Q(0)
    target_rows = []
    for key,t in sorted(targets.items(),key=lambda item:repr(item[0])):
        global_audit = global_target_supports(t["root"],t["C14"],t["residual"])
        own_ids = set(repr(x) for x in t["supports"])
        global_ids = set(x["support_id_repr"] for x in global_audit["support_ids"])
        assert own_ids <= global_ids
        led = pool_ledger(t["root"],t["C14"],t["residual"])
        h = global_audit["h_t"]
        rho = max(Q(0),led["H"]+h-1)/led["H"] if led["H"] else Q(0)
        sum_rho += rho
        target_rows.append({"target_key":key_json(key),
            "own_support_ids":[repr(x) for x in sorted(t["supports"],key=repr)],
            "global_selector_supports":global_audit["support_ids"],
            "global_inverse_slot_class_counts":global_audit["class_slot_counts"],
            "global_h_t":str(h),"C_p":str(led["C_p"]),"L_t":str(led["L"]),
            "H_t":str(led["H"]),"rho_t":str(rho),
            "legal_long_slots":led["legal_long"],"qualified_long_slots":led["qualified_long"]})
    st = row_stats(source,matching)
    f = Q(3,188)/st["W"]
    ell = f*sum_rho
    return {"targets":targets,"target_rows":target_rows,"sum_rho":sum_rho,
            "f":f,"ell":ell,"stats":st}

# Exact receiver key specified in CHECKPOINT.md. Never choose an arbitrary
# first physical exit.
RECEIVER_ROOT = ("o",3,0)
RECEIVER_C14 = (2,("o",0,0),5,6,11,10,9,
                ("o",3,1),("o",3,2),("o",3,3),("o",3,4),
                ("o",3,5),("o",3,6),("o",3,7))
RECEIVER_RESIDUAL = ((0,1),(3,4),(7,8))
RECEIVER_KEY = target_key(RECEIVER_ROOT,RECEIVER_C14,RECEIVER_RESIDUAL)
assert canon_directed(RECEIVER_C14) != canon_directed(tuple(reversed(RECEIVER_C14)))
assert canon_undirected(RECEIVER_C14) == canon_undirected(tuple(reversed(RECEIVER_C14)))

# Exhaustively reverse all 28 C14 slots. This discovers c4, c5 and c6
# source classes; c>=7 is excluded by the pinned fixed-core certificate.
inverse_rows = []
slot_class_counts = Counter()
for i in range(14):
    B = (RECEIVER_C14[i],RECEIVER_C14[(i+1)%14])
    path = tuple(RECEIVER_C14[(i+2+j)%14] for j in range(12))
    for orientation in (0,1):
        source = (RECEIVER_ROOT,)+(tuple(reversed(path)) if orientation else path)
        matching = tuple(RECEIVER_RESIDUAL)+(B,)
        candidates = selector_candidates(source,matching)
        st = row_stats(source,matching)
        S = tuple(sorted(x for x in source if isinstance(x,int)))
        source_class = f"m4_c{len(S)}"
        slot_class_counts[source_class] += 1
        exits = physical_exits(source,matching)
        actual_exit = RECEIVER_KEY in exits
        inverse_rows.append({"block_index":i,"block":B,"orientation":orientation,
            "source":source,"matching":matching,"source_class":source_class,
            "candidates":candidates,"stats":st,"exits":exits,"actual_exit":actual_exit})
assert len(inverse_rows)==28
assert slot_class_counts == Counter({"m4_c4":8,"m4_c5":8,"m4_c6":12})
assert all(len(x["source"])==13 and len(x["matching"])==4 for x in inverse_rows)
assert all(not selector_candidates(x["source"],x["matching"])
           for x in inverse_rows if x["source_class"]=="m4_c7")
assert any(x["source_class"]=="m4_c5" and x["candidates"] for x in inverse_rows)
assert any(x["source_class"]=="m4_c6" and x["candidates"] for x in inverse_rows)

# Keep only rows passing the original K/W gate, having at least one selected
# pool source, and an actual legal exit into this exact physical receiver.
qualified_rows = [x for x in inverse_rows if x["stats"]["K"]>=1 and x["stats"]["W"]>=1]
actual_rows = [x for x in qualified_rows if x["actual_exit"] and x["candidates"]]
assert len(actual_rows)==18
assert Counter(x["source_class"] for x in actual_rows)==Counter({"m4_c4":2,"m4_c5":4,"m4_c6":12})
assert sum(x["actual_exit"] for x in inverse_rows)==24
source_audits = []
combined_restore = Q(0)
for src in actual_rows:
    audit = source_withdrawal(src["source"],src["matching"],src["candidates"])
    exits = src["exits"]
    assert RECEIVER_KEY in exits and len(exits)==len(set(exits)) and len(exits)>0
    contribution = audit["ell"]/len(exits)
    combined_restore += contribution
    source_audits.append({"source_class":src["source_class"],
        "block_index":src["block_index"],"borrowed_block":[repr(x) for x in src["block"]],
        "orientation":src["orientation"],"source":[repr(x) for x in src["source"]],
        "matching":[[repr(x) for x in p] for p in src["matching"]],
        "r":audit["stats"]["r"],"J":audit["stats"]["J"],"D_I":audit["stats"]["D_I"],
        "K":str(audit["stats"]["K"]),"W":str(audit["stats"]["W"]),
        "f_s":str(audit["f"]),"pool_target_count":len(audit["targets"]),
        "sum_rho_t":str(audit["sum_rho"]),"actual_row_withdrawal_ell":str(audit["ell"]),
        "all_actual_ordinary_root_exits":len(exits),
        "restoration_to_receiver":str(contribution),"pool_targets":audit["target_rows"]})

base = pool_ledger(RECEIVER_ROOT,RECEIVER_C14,RECEIVER_RESIDUAL)
final_load = base["H"]+combined_restore
remaining = 1-final_load
all_row_pool_keys = {key for src in actual_rows
                     for key in make_pool_targets(src["source"],src["matching"],src["candidates"])}
assert len(all_row_pool_keys)==40

out = {
 "scope":"one exact ordinary-root C14 receiver; all 28 inverse slots across m4/c4, m4/c5, m4/c6; all selected pool h_t values reconstructed from every inverse slot in those source classes",
 "pinned_inputs":{"m4c4_group_count":86,
   "m4c4_groups_sha256":"9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d",
   "fixed_core_json_sha256":"1fab189c68f550000696a315452a544c617b25e57cc949ad326391e7770d612b"},
 "receiver_key":key_json(RECEIVER_KEY),
 "orientation_semantics":{
   "physical_target_key":"directed C14 modulo cyclic rotation; reversal remains a separate permanent term",
   "undirected_equivalence_class":"recorded diagnostically and is not used to merge capacity columns",
   "reason":"A directed Hamilton cycle is a vertex permutation in the permanent expansion. Reversing a 14-cycle changes the successor map and gives a distinct permutation term, so the two orientations have separate directed capacity."
 },
 "inverse_search":{"formal_slots":len(inverse_rows),"source_class_slot_counts":dict(sorted(slot_class_counts.items())),
   "K_W_qualified_slots":len(qualified_rows),"actual_receiver_exit_slots":sum(x["actual_exit"] for x in inverse_rows),
   "actual_selected_source_rows":len(actual_rows),
   "actual_selected_source_rows_by_class":dict(sorted(Counter(x["source_class"] for x in actual_rows).items())),
   "distinct_full_pool_target_keys_across_actual_source_rows":len(all_row_pool_keys),
   "all_slots":[{"block_index":x["block_index"],"block":[repr(v) for v in x["block"]],
     "orientation":x["orientation"],"source_class":x["source_class"],
     "candidate_count":len(x["candidates"]),"K":str(x["stats"]["K"]),"W":str(x["stats"]["W"]),
     "K_W_qualified":x["stats"]["K"]>=1 and x["stats"]["W"]>=1,
     "actual_receiver_exit":x["actual_exit"]} for x in inverse_rows]},
 "actual_source_rows":source_audits,
 "receiver_base":{"C_p":str(base["C_p"]),"L_t":str(base["L"]),"H_t":str(base["H"]),
   "legal_long_slots":base["legal_long"],"qualified_long_slots":base["qualified_long"]},
 "combined_actual_restoration":str(combined_restore),
 "final_receiver_load":str(final_load),
 "remaining_capacity":str(remaining),
 "strictly_within_capacity":final_load<1,
 "limits":"Finite exact result for this one physical receiver and the pinned 12-core selector classes only. It does not prove arbitrary n or the global receiver-column family. R52 §11 core-root short receiver remains a separate column type."
}
print(json.dumps(out,indent=2,sort_keys=True))
