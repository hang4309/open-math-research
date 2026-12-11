#!/usr/bin/env python3
"""Isolated R25 signature audit: 30 support vertices vs 19 positive weights."""
from fractions import Fraction as Q
import json

CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}}
C5 = {
    "T": (0,8,7,9,10), "U": (4,5,6,10,9), "V": (5,6,10,9,7),
    "W": (6,8,7,9,10), "X1": (4,5,11,10,9), "X2": (5,7,9,10,11),
}
PER_DIRECTION = {
    "T": {9:Q(1,2),10:Q(1,2)}, "U": {9:Q(1,2),10:Q(1,2)},
    "V": {7:Q(3,8),9:Q(3,8),10:Q(1,4)}, "W": {6:Q(1,2),8:Q(1,2)},
    "X1": {v:Q(1,5) for v in C5["X1"]},
    "X2": {v:Q(1,5) for v in C5["X2"]},
}
def F(x,y):
    return x != y and tuple(sorted((x,y))) in CORE_F
def perfect(left):
    if not left: return [()]
    u=min(left); out=[]
    for v in sorted(left-{u}):
        if F(u,v):
            out.extend([((u,v),)+tail for tail in perfect(left-{u,v})])
    return out
def mkey(m):
    return tuple(sorted(tuple(sorted(p)) for p in m))
rows=[]
for name,support in C5.items():
    for root in support:
        matchings=perfect(set(support)-{root})
        assert len(matchings)==1, (name,root,matchings)
        rows.append({"support":name,"root":root,"matching":mkey(matchings[0]),
                     "weight":PER_DIRECTION[name].get(root,Q(0))})
positive=[r for r in rows if r["weight"]>0]
zero=[r for r in rows if r["weight"]==0]
positive_map={(r["root"],r["matching"]):r for r in positive}
zero_map={(r["root"],r["matching"]):r for r in zero}
assert len(rows)==30
assert len(positive)==19 and len(positive_map)==19
assert len(zero)==11 and len(zero_map)==11
assert not (set(positive_map)&set(zero_map))
# The positive-only selector accepts every weighted source and rejects every
# extra support-vertex signature. These are direct map-membership checks.
for r in positive:
    assert positive_map.get((r["root"],r["matching"])) == r
for r in zero:
    assert (r["root"],r["matching"]) not in positive_map
# Exact extra 11, with the missing positive root weights made explicit.
expected_zero = {
"T": {0,7,8}, "U": {4,5,6}, "V": {5,6}, "W": {7,9,10},
"X1": set(), "X2": set()
}
actual_zero={name:{r["root"] for r in zero if r["support"]==name} for name in C5}
assert actual_zero==expected_zero
# Model the current broken closure construction: iterating every support vertex
# creates 30 entries, whereas the assertion expects the positive-only count 19.
all_root_signature_count=len({(r["root"],r["matching"]) for r in rows})
positive_signature_count=len(positive_map)
assert all_root_signature_count==30 and positive_signature_count==19
report={
 "status":"PASS_POSITIVE_SIGNATURE_DOMAIN_ONLY",
 "source_definitions":{
   "production_module_blob":"8414f6f64cd8aa2edad910a9a8df6fc457db40c4",
   "closure_source_blob":"46fe363dbb82f9f6eeca1fba69e0a64a80b9da00",
   "rule":"root is eligible iff PER_DIRECTION[support][root] exists with positive weight"
 },
 "counts":{"all_support_vertices":30,"positive_weight_roots":19,
           "zero_weight_extra_roots":11,"distinct_positive_signatures":19,
           "distinct_zero_weight_signatures":11},
 "zero_weight_roots_by_support":{k:sorted(v) for k,v in actual_zero.items()},
 "positive_roots_by_support":{k:sorted(PER_DIRECTION[k]) for k in C5},
 "negative_control":"all 11 zero-weight support-vertex signatures rejected by positive-only selector",
 "scope":"Does not regenerate receiver_targets.tsv or scan the 44,640 historical receiver keys."
}
print(json.dumps(report,sort_keys=True,separators=(",",":")))
