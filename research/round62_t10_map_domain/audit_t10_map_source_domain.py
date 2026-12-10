#!/usr/bin/env python3
"""Derive the source-domain contract of the actual R62 T10 withdrawal/recovery map.

This is deliberately NOT an inverse-I enumeration. It checks the sealed
receiver-key profile and emits the necessary normal form forced by the
published forward-map definitions.
"""
import hashlib, json, sys
from pathlib import Path

STRUCTURAL_SHA = "9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
EXPECTED_KEYS = 1440
ROOT = 2
CORE_MATCHING = {(0,8),(7,9)}
SATELLITES = {tuple(range(1000+5*j,1005+5*j)) for j in range(4)}

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def norm_pair(p):
    return tuple(sorted((tuple(p[0]) if isinstance(p[0],list) else p[0],
                         tuple(p[1]) if isinstance(p[1],list) else p[1]),
                        key=lambda x:(isinstance(x,str),str(x))))

def norm_cycle(c):
    c=tuple(tuple(x) if isinstance(x,list) else x for x in c)
    return min((c[i:]+c[:i] for i in range(len(c))),
               key=lambda z:tuple((isinstance(x,str),str(x)) for x in z))

def main(input_path, output_path):
    raw=Path(input_path).read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    need(digest==STRUCTURAL_SHA, f"receiver input SHA mismatch: {digest}")
    data=json.loads(raw)
    targets=data["targets"]
    need(len(targets)==EXPECTED_KEYS, "receiver-key count changed")

    target_shapes={}
    source_shapes={}
    target_keys=set()
    for i,row in enumerate(targets):
        t=row["receiver_key"]
        need(t["root"]==ROOT, f"receiver {i}: root changed")
        odd=tuple(sorted((norm_cycle(c) for c in t["odd_cycles"]),key=repr))
        even=tuple(sorted((norm_cycle(c) for c in t["even_cycles"]),key=repr))
        matching=tuple(sorted((norm_pair(p) for p in t["matching"]),key=repr))
        need(len(odd)==4 and sorted(map(len,odd))==[5,5,5,5],
             f"receiver {i}: target odd spectrum changed")
        need(len(even)==2 and sorted(map(len,even))==[4,14],
             f"receiver {i}: target even spectrum changed")
        need(len(matching)==2 and {tuple(sorted(p)) for p in matching}==CORE_MATCHING,
             f"receiver {i}: target matching changed")
        key=(t["root"],odd,even,matching)
        need(key not in target_keys, f"receiver {i}: duplicate complete physical key")
        target_keys.add(key)
        target_shapes[tuple(sorted(map(len,even)))]=target_shapes.get(tuple(sorted(map(len,even))),0)+1

        # R52 recovery uses the I operation: select one actual even cycle R
        # as the newly created cycle; source Q has |R|-1 vertices, while
        # the other even cycle and all four old odd cycles are retained.
        # The borrowed domino is restored to the source matching.
        for R in t["even_cycles"]:
            rlen=len(R)
            qlen=rlen-1
            retained_even=tuple(sorted((norm_cycle(c) for c in t["even_cycles"]
                                        if c is not R),key=repr))
            source_odd_count=len(t["odd_cycles"])+1
            source_matching_size=len(t["matching"])+1
            need(source_odd_count==5 and source_matching_size==3,
                 "R52 I-map source normal form arithmetic changed")
            need(qlen in (3,13), f"receiver {i}: unexpected operated Q length {qlen}")
            need(sorted(map(len,retained_even))==([14] if qlen==3 else [4]),
                 f"receiver {i}: retained even skeleton mismatch")
            shape=(qlen,tuple(sorted(map(len,retained_even))),source_odd_count,
                   source_matching_size,"empty-residual-path")
            source_shapes[shape]=source_shapes.get(shape,0)+1

    need(len(target_keys)==EXPECTED_KEYS, "complete target-key uniqueness failed")
    need(source_shapes.get((3,(14,),5,3,"empty-residual-path"))==EXPECTED_KEYS,
         "short-Q source-shape multiplicity mismatch")
    need(source_shapes.get((13,(4,),5,3,"empty-residual-path"))==EXPECTED_KEYS,
         "long-Q source-shape multiplicity mismatch")

    report={
      "status":"ACTUAL_T10_MAP_SOURCE_DOMAIN_DERIVED",
      "input_sha256":digest,
      "receiver_keys":len(target_keys),
      "receiver_profile":{"root":ROOT,"odd_cycle_lengths":[5,5,5,5],
                          "even_cycle_lengths":[4,14],"matching":[[0,8],[7,9]]},
      "actual_R52_recovery_map":{
        "operation":"I: release one vertex of Q, borrow one matching domino, close Q-v with the domino endpoints; preserve all other cycles and matching pairs",
        "source_residual_path":"empty",
        "source_odd_cycle_count":5,
        "source_matching_size":3,
        "possible_operated_Q_lengths":[3,13],
        "source_shapes":[
          {"operated_Q_length":3,"retained_even_lengths":[14],
           "retained_four_satellite_C5s":True,"source_matching_size":3,
           "source_residual_path":"empty","receiver_count":EXPECTED_KEYS},
          {"operated_Q_length":13,"retained_even_lengths":[4],
           "retained_four_satellite_C5s":True,"source_matching_size":3,
           "source_residual_path":"empty","receiver_count":EXPECTED_KEYS}
        ],
        "necessary_edge_condition":"For the selected root v and borrowed pair {a,b}, one of (F(pred_Q(v),a) and F(b,succ_Q(v))) or (F(pred_Q(v),b) and F(a,succ_Q(v))) must hold; each legal attachment has both directed output orientations.",
        "positive_T10_withdrawal_gate":{
          "selected_R25_root":10,
          "selected_support":"T=(0,8,7,9,10)",
          "selected_per_direction_weight":"1/2",
          "matching_after_R25_borrow":"{(0,8),(7,9)}",
          "borrowed_R25_pair":"an actual third matching pair with ordinary endpoints",
          "pool_outputs_per_source":4,
          "pool_rho":"1 on the closed T10 component",
          "withdrawal":"ell_s=4*f_s"
        },
        "recovery_allocation":{
          "Q_length_3":"the actual map uses its designated core matching pair and four legal outputs",
          "Q_length_13":"the actual map uses every ordinary root with two ordinary cyclic neighbours and every matching pair; four outputs per root/pair",
          "per_exit_mass":"ell_s divided by the actual number of legal recovery edges",
          "Q_length_13_without_ordinary_root":"zero recovery edges; source loss remains open"
        }
      },
      "structural_consequences":{
        "three_odd_cycle_source_in_actual_R52_map":False,
        "nonempty_residual_path_source_in_actual_R52_map":False,
        "reason":"The actual map preserves four old satellite C5s and adds one operated odd cycle to the source; it is defined on full-cover rows with empty residual path. This is a statement about the implemented map domain, not about every conceivable operation.",
        "three_odd_S_split_competitor":"The separate S inverse is already excluded for the pinned receiver profile by HANDOFF §56: root 2 has no F-neighbour in any target C5.",
        "other_undocumented_three_odd_operation":"UNCLASSIFIED; no production rule is defined in the repository from which to derive its edge predicate or weight.",
        "nonempty_path_operation":"UNCLASSIFIED outside the actual R52 map; no rule is defined that consumes or removes an arbitrary residual path while producing this exact singleton target."
      },
      "limits":[
        "This does not enumerate the 36 I inverse slots or redo the I-family audit.",
        "This does not prove all conceivable non-I constructions are absent.",
        "No unknown non-I external mass is set to zero.",
        "Unknown external flow <=2801/20210 remains unproved.",
        "Global 1440/43 restoration remains open.",
        "The arbitrary-n Narayanan inequality remains open.",
        "No Lean formalization or Lean execution."
      ]
    }
    Path(output_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: audit_t10_map_source_domain.py structural.json report.json")
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        print(f"R62_T10_MAP_DOMAIN_REJECT: {exc}",file=sys.stderr)
        raise SystemExit(1)
