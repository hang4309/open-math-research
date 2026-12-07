#!/usr/bin/env python3
"""Exact R62 audit of one ordinary-root C14 receiving column and one cross-group pool collision."""
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "audit/narayanan01/round62/certificates/run34/m4c4_candidate_groups.json"
raw = INPUT.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d"
GROUPS = json.loads(raw)["all_groups"]
assert len(GROUPS) == 86

CORE_F = {
    tuple(sorted(e)) for e in (
        (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
        (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
        (5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
    )
}
def F(a, b):
    if a == b:
        return False
    if not isinstance(a, int) or not isinstance(b, int):
        return True
    return tuple(sorted((a, b))) in CORE_F

def atom(x):
    return (0, x) if isinstance(x, int) else (1, x)

def pair_key(pair):
    return tuple(sorted(tuple(pair), key=atom))

def matching_key(matching):
    return tuple(sorted(pair_key(p) for p in matching))

def canon_directed(cycle):
    cycle = tuple(cycle)
    return min((cycle[i:] + cycle[:i] for i in range(len(cycle))),
               key=lambda c: tuple(atom(x) for x in c))

def make_q(order, gaps):
    q = []
    for i, v in enumerate(order):
        q.append(v)
        q.extend(("o", i, j) for j in range(gaps[i]))
    return tuple(q)

def row_stats(cycle, matching, A=Q(47, 39)):
    n, m = len(cycle), len(matching)
    r = sum(not F(v, z) for v in cycle for p in matching for z in p)
    J = 0
    for i in range(n):
        a, b = cycle[i-1], cycle[(i+1) % n]
        for u, v in matching:
            J += int(not F(a, u) and not F(b, v))
            J += int(not F(a, v) and not F(b, u))
    DI = 4 * (m*n-r) + 2*J
    K = (Q(m) - Q(r, n)) / A
    W = (Q(DI, 4*n)) / A
    return {"r": r, "J": J, "D_I": DI, "K": K, "W": W}

def pool_ledger(root, C14, residual):
    w4, w14, A = Q(13,188), Q(3,188), Q(47,39)
    C4 = ("c0","c1","c2","c3")
    Cp = Q(0)
    for i in range(4):
        block = (C4[i], C4[(i+1) % 4])
        path = (C4[(i+2) % 4], C4[(i+3) % 4])
        for orientation in (0,1):
            cycle = (root,) + (tuple(reversed(path)) if orientation else path)
            st = row_stats(cycle, tuple(residual) + (block,), A)
            if F(root,path[0]) and F(root,path[-1]) and st["K"] >= 1 and st["W"] >= 1:
                Cp += w4 / st["W"]
    L = Q(0)
    legal_long = qualified_long = 0
    for i in range(14):
        block = (C14[i], C14[(i+1) % 14])
        path = tuple(C14[(i+2+j) % 14] for j in range(12))
        legal = F(root,path[0]) and F(root,path[-1])
        if legal:
            legal_long += 1
        for orientation in (0,1):
            cycle = (root,) + (tuple(reversed(path)) if orientation else path)
            st = row_stats(cycle, tuple(residual) + (block,), A)
            if legal and st["K"] >= 1 and st["W"] >= 1:
                L += w14 / st["W"]
                qualified_long += 1
    return {"C_p": Cp, "L": L, "H": Cp+L,
            "legal_long": legal_long, "qualified_long": qualified_long}

def make_pool_targets(source, matching, candidates):
    targets = {}
    for candidate in candidates:
        root = candidate["root"]
        i = source.index(root)
        prev, nxt = source[i-1], source[(i+1) % len(source)]
        a, b = candidate["borrowed_pair"]
        for left, right in ((a,b),(b,a)):
            if not (F(prev,left) and F(left,right) and F(right,nxt)):
                continue
            path = source[i+1:] + source[:i]
            for direction in (0,1):
                C14 = tuple(reversed(path + (left,right))) if direction else path + (left,right)
                residual = tuple(p for p in matching if pair_key(p) != pair_key(candidate["borrowed_pair"]))
                key = (root, canon_directed(C14), matching_key(residual))
                record = targets.setdefault(key, {"root":root, "C14":C14, "residual":residual, "supports":{}})
                support_id = (root, tuple(sorted(candidate["D"])))
                h = Q(candidate["h_t"])
                previous = record["supports"].get(support_id)
                assert previous is None or previous == h
                record["supports"][support_id] = h
    return targets

def physical_exits(source, matching):
    exits = []
    for j, root in enumerate(source):
        if isinstance(root, int):
            continue
        prev, nxt = source[j-1], source[(j+1) % len(source)]
        for pair in matching:
            for d, e in (pair, tuple(reversed(pair))):
                if not (F(prev,d) and F(nxt,e)):
                    continue
                path = source[j+1:] + source[:j]
                residual = tuple(p for p in matching if pair_key(p) != pair_key(pair))
                for direction in (0,1):
                    C14 = tuple(reversed(path + (d,e))) if direction else path + (d,e)
                    exits.append((root, canon_directed(C14), matching_key(residual)))
    assert len(exits) == len(set(exits))
    return exits

def source_withdrawal(source, matching, candidates):
    targets = make_pool_targets(source, matching, candidates)
    sum_rho = Q(0)
    pool_rows = []
    for key, target in sorted(targets.items(), key=lambda item: repr(item[0])):
        led = pool_ledger(target["root"], target["C14"], target["residual"])
        h = sum(target["supports"].values(), Q(0))
        rho = max(Q(0), led["H"] + h - 1) / led["H"] if led["H"] else Q(0)
        sum_rho += rho
        pool_rows.append({
            "target_key": repr(key),
            "support_ids": [repr(x) for x in sorted(target["supports"], key=repr)],
            "h_t": str(h), "C_p": str(led["C_p"]), "L_t": str(led["L"]),
            "H_t": str(led["H"]), "rho_t": str(rho),
            "legal_long_slots": led["legal_long"],
            "qualified_long_slots": led["qualified_long"]
        })
    st = row_stats(source, matching)
    f = Q(3,188) / st["W"]
    ell = f * sum_rho
    return {"targets": targets, "pool_rows": pool_rows, "sum_rho":sum_rho,
            "f":f, "ell":ell, "stats":st}

# Full directed receiving key chosen from one actual m4/c4 source arrangement.
group_index = 29
group = GROUPS[group_index]
assert group["S"] == [2,5,6,11]
source0 = make_q((2,5,6,11), (1,0,0,8))
matching0 = tuple(tuple(p) for p in group["M"])
assert len(source0) == 13
chosen_receiver = physical_exits(source0, matching0)[0]
root, C14, residual_key = chosen_receiver
residual = tuple(tuple(p) for p in matching0 if pair_key(p) != pair_key(next(
    p for p in matching0 if matching_key([p]) != residual_key
))) if False else None
# Decode the residual matching from the canonical receiver key using the known source matching.
residual = tuple(p for p in matching0 if pair_key(p) not in {
    pair_key(p) for p in matching0 if matching_key([x for x in matching0 if x != p]) == residual_key
})
# The expression above is intentionally replaced by a direct unique reconstruction.
residual_candidates = [tuple(p for p in matching0 if pair_key(p) != pair_key(b))
                      for b in matching0]
residual = next(r for r in residual_candidates if matching_key(r) == residual_key)
assert root == ("o",3,0)

# Match each of the 28 formal C14 inverse slots against all 86 source groups.
group_lookup = {}
for gi, g in enumerate(GROUPS):
    key = (tuple(sorted(g["S"])), matching_key(tuple(tuple(p) for p in g["M"])))
    assert key not in group_lookup
    group_lookup[key] = gi
formal = []
for i in range(14):
    block = (C14[i], C14[(i+1) % 14])
    path = tuple(C14[(i+2+j) % 14] for j in range(12))
    for orientation in (0,1):
        q = (root,) + (tuple(reversed(path)) if orientation else path)
        M = residual + (block,)
        S = tuple(sorted(x for x in q if isinstance(x,int)))
        gi = group_lookup.get((S, matching_key(M)))
        if gi is None:
            continue
        st = row_stats(q, M)
        if st["K"] < 1 or st["W"] < 1:
            continue
        actual = chosen_receiver in physical_exits(q, M)
        formal.append({"group":gi, "block_index":i, "block":block,
                       "orientation":orientation, "K":str(st["K"]),
                       "W":str(st["W"]), "actual_exit":actual,
                       "source":q, "matching":M})
assert len(formal) == 6
actual_sources = [x for x in formal if x["actual_exit"]]
assert len(actual_sources) == 2
assert {x["group"] for x in actual_sources} == {29}

# Compute complete withdrawals for both actual directed old rows, deduplicating
# pool targets by (root, directed C14 modulo rotation, residual matching), and
# support allocations by (root,D), never by candidate-array index.
source_rows = []
combined_restore = Q(0)
for src in actual_sources:
    q, M, gi = tuple(src["source"]), tuple(src["matching"]), src["group"]
    audit = source_withdrawal(q, M, GROUPS[gi]["physical_root_deletion_keys"])
    exits = physical_exits(q, M)
    assert chosen_receiver in exits
    contribution = audit["ell"] / len(exits)
    combined_restore += contribution
    source_rows.append({
        "group":gi, "source":q, "matching":M,
        "block_index":src["block_index"], "borrowed_block":src["block"],
        "orientation":src["orientation"], "K":str(audit["stats"]["K"]),
        "W":str(audit["stats"]["W"]), "f_s":str(audit["f"]),
        "pool_target_count":len(audit["targets"]),
        "sum_rho_t":str(audit["sum_rho"]), "actual_row_withdrawal_ell":str(audit["ell"]),
        "ordinary_root_exit_count":len(exits), "restoration_to_this_column":str(contribution),
        "pool_targets":audit["pool_rows"]
    })
    assert len(exits) == 106
    assert len(audit["targets"]) == 8
    assert audit["sum_rho"] == Q(26138516411004824,73592727115871565)
    assert audit["ell"] == Q(13069258205502412,4930712716763394855)

base = pool_ledger(root, C14, residual)
final_load = base["H"] + combined_restore
margin = 1 - final_load
assert base["C_p"] == Q(1,6)
assert base["L"] == Q(154030007,700348320)
assert base["H"] == Q(270754727,700348320)
assert base["legal_long"] == base["qualified_long"] == 28
assert combined_restore == Q(13069258205502412,261327773988459927315)
assert final_load == Q(28176398175903610638131,72873116403639111159840)
assert margin == Q(44696718227735500521709,72873116403639111159840)
assert final_load < 1

# Independent cross-group pool-key collision: group 0 and group 3 reach the
# same complete physical target, despite different borrowed pairs. The support
# allocation is the same (root,D), so h=2/7 is counted once, not 4/7.
q0 = make_q((0,6,7,8), (0,1,0,8))
q3 = make_q((9,0,7,8), (0,1,0,8))
t0 = make_pool_targets(q0, tuple(tuple(p) for p in GROUPS[0]["M"]), GROUPS[0]["physical_root_deletion_keys"])
t3 = make_pool_targets(q3, tuple(tuple(p) for p in GROUPS[3]["M"]), GROUPS[3]["physical_root_deletion_keys"])
common = sorted(set(t0) & set(t3), key=repr)
assert len(common) == 2
collision_key = common[0]
a, b = t0[collision_key], t3[collision_key]
assert collision_key[0] == 0
assert a["supports"].keys() == b["supports"].keys()
assert len(a["supports"]) == 1
support_id, = a["supports"]
assert support_id == (0,(1,2,3,4,5,11))
assert a["supports"][support_id] == b["supports"][support_id] == Q(2,7)
cross_group_witness = {
    "groups":[0,3], "full_target_key":repr(collision_key),
    "group0_borrowed_pair":[10,9], "group3_borrowed_pair":[10,6],
    "shared_support_id":repr(support_id),
    "deduplicated_h_t":str(a["supports"][support_id]),
    "incorrect_double_count_if_keyed_by_group":"4/7"
}

out = {
    "scope":"one complete ordinary-root C14 receiving column; all 28 formal inverse slots searched against all 86 m4/c4 groups; exact source withdrawals and receiver restoration",
    "input":{"group_count":86,"candidate_groups_sha256":"9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d"},
    "cross_group_pool_collision":cross_group_witness,
    "receiver_column":{
        "root":repr(root), "directed_C14_mod_rotation":[repr(x) for x in C14],
        "residual_matching":[[repr(x) for x in p] for p in residual],
        "formal_inverse_slots":28, "K_W_qualified_formal_sources":len(formal),
        "actual_legal_sources":len(actual_sources),
        "formal_sources":[{k:v for k,v in x.items() if k not in ("source","matching")} for x in formal],
        "base_C_p":str(base["C_p"]), "base_L_t":str(base["L"]),
        "base_H_t":str(base["H"]), "qualified_long_slots":base["qualified_long"],
        "actual_source_rows":source_rows,
        "combined_actual_restoration":str(combined_restore),
        "final_receiver_load":str(final_load), "remaining_capacity":str(margin)
    },
    "limits":"This is one exact receiver column plus one cross-group pool collision. It is not yet the 86-group global source-union/receiver-capacity theorem. The arbitrary-n conjecture remains OPEN."
}
print(json.dumps(out, indent=2, sort_keys=True))# Reconstruct the exact residual matching from the full receiver key.
residual_candidates = [tuple(p for p in matching0 if pair_key(p) != pair_key(b))
                      for b in matching0]
residual = next(r for r in residual_candidates if matching_key(r) == residual_key)
assert root == ("o",3,0)

# Match each of the 28 formal C14 inverse slots against all 86 source groups.
group_lookup = {}
for gi, g in enumerate(GROUPS):
    key = (tuple(sorted(g["S"])), matching_key(tuple(tuple(p) for p in g["M"])))
    assert key not in group_lookup
    group_lookup[key] = gi
formal = []
for i in range(14):
    block = (C14[i], C14[(i+1) % 14])
    path = tuple(C14[(i+2+j) % 14] for j in range(12))
    for orientation in (0,1):
        q = (root,) + (tuple(reversed(path)) if orientation else path)
        M = residual + (block,)
        S = tuple(sorted(x for x in q if isinstance(x,int)))
        gi = group_lookup.get((S, matching_key(M)))
        if gi is None:
            continue
        st = row_stats(q, M)
        if st["K"] < 1 or st["W"] < 1:
            continue
        actual = chosen_receiver in physical_exits(q, M)
        formal.append({"group":gi, "block_index":i, "block":block,
                       "orientation":orientation, "K":str(st["K"]),
                       "W":str(st["W"]), "actual_exit":actual,
                       "source":q, "matching":M})
assert len(formal) == 6
actual_sources = [x for x in formal if x["actual_exit"]]
assert len(actual_sources) == 2
assert {x["group"] for x in actual_sources} == {29}

# Compute complete withdrawals for both actual directed old rows, deduplicating
# pool targets by (root, directed C14 modulo rotation, residual matching), and
# support allocations by (root,D), never by candidate-array index.
source_rows = []
combined_restore = Q(0)
for src in actual_sources:
    q, M, gi = tuple(src["source"]), tuple(src["matching"]), src["group"]
    audit = source_withdrawal(q, M, GROUPS[gi]["physical_root_deletion_keys"])
    exits = physical_exits(q, M)
    assert chosen_receiver in exits
    contribution = audit["ell"] / len(exits)
    combined_restore += contribution
    source_rows.append({
        "group":gi, "source":q, "matching":M,
        "block_index":src["block_index"], "borrowed_block":src["block"],
        "orientation":src["orientation"], "K":str(audit["stats"]["K"]),
        "W":str(audit["stats"]["W"]), "f_s":str(audit["f"]),
        "pool_target_count":len(audit["targets"]),
        "sum_rho_t":str(audit["sum_rho"]), "actual_row_withdrawal_ell":str(audit["ell"]),
        "ordinary_root_exit_count":len(exits), "restoration_to_this_column":str(contribution),
        "pool_targets":audit["pool_rows"]
    })
    assert len(exits) == 106
    assert len(audit["targets"]) == 8
    assert audit["sum_rho"] == Q(26138516411004824,73592727115871565)
    assert audit["ell"] == Q(13069258205502412,4930712716763394855)

base = pool_ledger(root, C14, residual)
final_load = base["H"] + combined_restore
margin = 1 - final_load
assert base["C_p"] == Q(1,6)
assert base["L"] == Q(154030007,700348320)
assert base["H"] == Q(270754727,700348320)
assert base["legal_long"] == base["qualified_long"] == 28
assert combined_restore == Q(13069258205502412,261327773988459927315)
assert final_load == Q(28176398175903610638131,72873116403639111159840)
assert margin == Q(44696718227735500521709,72873116403639111159840)
assert final_load < 1

# Independent cross-group pool-key collision: group 0 and group 3 reach the
# same complete physical target, despite different borrowed pairs. The support
# allocation is the same (root,D), so h=2/7 is counted once, not 4/7.
q0 = make_q((0,6,7,8), (0,1,0,8))
q3 = make_q((9,0,7,8), (0,1,0,8))
t0 = make_pool_targets(q0, tuple(tuple(p) for p in GROUPS[0]["M"]), GROUPS[0]["physical_root_deletion_keys"])
t3 = make_pool_targets(q3, tuple(tuple(p) for p in GROUPS[3]["M"]), GROUPS[3]["physical_root_deletion_keys"])
common = sorted(set(t0) & set(t3), key=repr)
assert len(common) == 2
collision_key = common[0]
a, b = t0[collision_key], t3[collision_key]
assert collision_key[0] == 0
assert a["supports"].keys() == b["supports"].keys()
assert len(a["supports"]) == 1
support_id, = a["supports"]
assert support_id == (0,(1,2,3,4,5,11))
assert a["supports"][support_id] == b["supports"][support_id] == Q(2,7)
cross_group_witness = {
    "groups":[0,3], "full_target_key":repr(collision_key),
    "group0_borrowed_pair":[10,9], "group3_borrowed_pair":[10,6],
    "shared_support_id":repr(support_id),
    "deduplicated_h_t":str(a["supports"][support_id]),
    "incorrect_double_count_if_keyed_by_group":"4/7"
}

out = {
    "scope":"one complete ordinary-root C14 receiving column; all 28 formal inverse slots searched against all 86 m4/c4 groups; exact source withdrawals and receiver restoration",
    "input":{"group_count":86,"candidate_groups_sha256":"9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d"},
    "cross_group_pool_collision":cross_group_witness,
    "receiver_column":{
        "root":repr(root), "directed_C14_mod_rotation":[repr(x) for x in C14],
        "residual_matching":[[repr(x) for x in p] for p in residual],
        "formal_inverse_slots":28, "K_W_qualified_formal_sources":len(formal),
        "actual_legal_sources":len(actual_sources),
        "formal_sources":[{k:v for k,v in x.items() if k not in ("source","matching")} for x in formal],
        "base_C_p":str(base["C_p"]), "base_L_t":str(base["L"]),
        "base_H_t":str(base["H"]), "qualified_long_slots":base["qualified_long"],
        "actual_source_rows":source_rows,
        "combined_actual_restoration":str(combined_restore),
        "final_receiver_load":str(final_load), "remaining_capacity":str(margin)
    },
    "limits":"This is one exact receiver column plus one cross-group pool collision. It is not yet the 86-group global source-union/receiver-capacity theorem. The arbitrary-n conjecture remains OPEN."
}
print(json.dumps(out, indent=2, sort_keys=True))
