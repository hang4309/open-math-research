#!/usr/bin/env python3
"""Reconstruct actual ROUND21 I inverse sources for sealed R62 root-2 keys."""
import hashlib, json, sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "round62_zero_root_pairing"))
import r62_pairing_primitives as core

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
STRUCTURAL_SHA = "9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
EXPECTED_KEYS = 1440

def need(ok, message):
    if not ok:
        raise ValueError(message)

def source_key(q, matching, retained_even):
    return (core.cycle_key(q), core.family_key(core.SAT),
            core.family_key(retained_even), core.matching_key(matching))

def source_json(q, matching, retained_even):
    return {"Q":[core.serialize(x) for x in q],
            "odd_cycles":[core.serialize(c) for c in core.SAT],
            "retained_even":[core.serialize(c) for c in retained_even],
            "matching":[core.serialize(p) for p in matching]}

def forward_outputs(q, matching, odd_cycles, retained_even, borrowed):
    root, path = q[0], tuple(q[1:])
    out = []
    for endpoint_order, (x, y) in enumerate((tuple(borrowed), tuple(borrowed)[::-1])):
        if core.F(path[-1], x) and core.F(y, path[0]):
            cycle = path + (x, y)
            for direction, directed in enumerate((cycle, tuple(reversed(cycle)))):
                target = {"root":root, "odd_cycles":[list(c) for c in odd_cycles],
                          "even_cycles":[list(c) for c in retained_even]+[list(directed)],
                          "matching":[list(p) for p in matching
                                      if core.pairkey(p) != core.pairkey(borrowed)]}
                out.append((core.physical_key(target), endpoint_order, direction))
    return out

def selected_positive_roots(q, matching, odd_cycles, retained_even):
    roots, pools = [], set()
    for qi, root in enumerate(q):
        qrot = q[qi:] + q[:qi]
        for mi, pair in enumerate(matching):
            residual = core.matching_key(p for p in matching
                                         if core.pairkey(p) != core.pairkey(pair))
            sig = core.SIG.get((root, residual))
            if sig is None:
                continue
            name, weight, support = sig
            outputs = forward_outputs(qrot, matching, odd_cycles, retained_even, pair)
            need(len(outputs) == 4 and len({x[0] for x in outputs}) == 4,
                 "selected R25 operation did not produce four distinct targets")
            roots.append({"Q_index":qi, "root":core.serialize(root),
                          "matching_index":mi, "borrowed_pair":core.serialize(pair),
                          "support":name, "per_direction_weight":str(weight)})
            pools.update(x[0] for x in outputs)
    return roots, pools

def main(fixed_path, structural_path, output_path):
    fixed_raw = Path(fixed_path).read_bytes()
    structural_raw = Path(structural_path).read_bytes()
    fixed_sha = hashlib.sha256(fixed_raw).hexdigest()
    structural_sha = hashlib.sha256(structural_raw).hexdigest()
    need(fixed_sha == FIXED_SHA, f"fixed-point SHA mismatch: {fixed_sha}")
    need(structural_sha == STRUCTURAL_SHA, f"structural SHA mismatch: {structural_sha}")
    fixed, structural = json.loads(fixed_raw), json.loads(structural_raw)
    targets = structural["targets"]
    need(len(targets) == EXPECTED_KEYS, "wrong candidate receiver-key count")

    active_pools = {core.physical_key(x["pool_key"]):x for x in fixed["pool_keys"]}
    existing_sources = {}
    for row in fixed["source_rows"]:
        k = row["source_key"]
        ident = source_key(tuple(map(core.fr,k["Q"])),
                           tuple(tuple(map(core.fr,p)) for p in k["matching"]),
                           tuple(tuple(map(core.fr,e)) for e in k["retained_even"]))
        need(ident not in existing_sources, "duplicate sealed full directed source key")
        existing_sources[ident] = row

    counts = Counter()
    per_component = defaultdict(Counter)
    source_occurrences = defaultdict(set)
    source_records = {}
    target_reports = []
    total_t10_incoming = Q(0)

    for target_index, target_row in enumerate(targets):
        target = target_row["receiver_key"]
        target_key = core.physical_key(target)
        slots = core.inverse_slots(target)
        need(len(slots) == 36, "formal inverse-slot count changed")
        phi_target = core.phi(target["even_cycles"])
        column_legal_weight = Q(0)
        column_candidates = []
        for slot in slots:
            q, matching, retained_even = slot["Q"], slot["M"], slot["E"]
            q_edges = [(q[i],q[(i+1)%len(q)]) for i in range(len(q))]
            q_f = all(core.F(a,b) for a,b in q_edges)
            odd_f = all(len(c)>=3 and len(c)%2==1 and
                        all(core.F(c[i],c[(i+1)%len(c)]) for i in range(len(c)))
                        for c in core.SAT)
            even_f = all(all(core.F(c[i],c[(i+1)%len(c)]) for i in range(len(c)))
                         for c in retained_even)
            matching_f = all(core.F(a,b) for a,b in matching)
            endpoints = [v for p in matching for v in p]
            disjoint = len(set(endpoints))==2*len(matching) and not (set(q)&set(endpoints))
            legal = bool(slot["legal"] and q_f and odd_f and even_f and matching_f and disjoint)
            counts["formal"] += 1
            counts["directed_Q_F_edge_checks"] += len(q_edges)
            if not legal:
                counts["rejected_F_or_matching"] += 1
                continue
            counts["F_legal"] += 1
            per_component[slot["component_index"]]["F_legal"] += 1

            outputs = forward_outputs(q, matching, core.SAT, retained_even, slot["block"])
            need(sum(x[0] == target_key for x in outputs) == 1,
                 "F-legal inverse candidate lacks exactly one full-key forward replay")
            counts["forward_roundtrips"] += 1

            st = core.stats(q, matching, retained_even)
            cycle_length = len(target["even_cycles"][slot["component_index"]])
            inv_weight = Q(1,4*(cycle_length-1)*phi_target)
            column_legal_weight += inv_weight
            ident = source_key(q, matching, retained_even)
            source_occurrences[ident].add(target_index)

            qualified = st["K"] >= 1 and st["W"] >= 1
            if not qualified:
                counts["KW_unqualified"] += 1
                per_component[slot["component_index"]]["KW_unqualified"] += 1
                continue
            counts["KW_qualified_occurrences"] += 1
            per_component[slot["component_index"]]["KW_qualified"] += 1

            if ident not in source_records:
                roots, p_s = selected_positive_roots(q, matching, core.SAT, retained_even)
                fs = st["f"]
                active = p_s & set(active_pools)
                unknown = p_s - set(active_pools)
                known_loss = fs * sum((Q(active_pools[k]["rho_t"]) for k in active),Q(0))
                existing = existing_sources.get(ident)
                if existing is not None:
                    need(Q(existing["f_s"]) == fs, "sealed source f_s mismatch")
                    need(not unknown and Q(existing["source_loss"]) == known_loss,
                         "sealed source loss/P_s rho reconstruction mismatch")
                    need(existing["P_s_count"] == len(p_s) and
                         existing["selected_positive_root_count"] == len(roots),
                         "sealed source selector/P_s count mismatch")
                status = ("EXACT_ZERO_NO_POSITIVE_R25_POOL" if not p_s else
                          "EXACT_FROM_ACTIVE_POOL_RHOS" if not unknown else
                          "UNKNOWN_EXTERNAL_POOL_RHO")
                source_records[ident] = {
                    "source_key":source_json(q,matching,retained_even),
                    "component_index":slot["component_index"],
                    "D_I":st["D"],"K":str(st["K"]),"W":str(st["W"]),
                    "beta":str(st["beta"]),"f_s":str(fs),
                    "selected_positive_root_count":len(roots),
                    "selected_positive_roots":roots,"P_s_count":len(p_s),
                    "P_s_active_pool_count":len(active),
                    "P_s_unclassified_pool_count":len(unknown),
                    "known_T10_source_loss":str(known_loss),
                    "T10_loss_status":status,
                    "existing_fixed_point_source":existing is not None,
                    "existing_source_id":existing["source_id"] if existing else None,
                    "existing_source_loss":existing["source_loss"] if existing else None,
                }
            rec = source_records[ident]
            need(rec["T10_loss_status"] != "UNKNOWN_EXTERNAL_POOL_RHO",
                 "qualified source has an unclassified positive R25 pool")
            source_occurrences[ident].add(target_index)
            column_candidates.append({
                "component_index":slot["component_index"],
                "block_index":slot["block_index"],"direction":slot["direction"],
                "D_I":st["D"],"K":str(st["K"]),"W":str(st["W"]),
                "beta":str(st["beta"]),"f_s":str(st["f"]),
                "T10_source_loss":rec["known_T10_source_loss"],
                "T10_loss_status":rec["T10_loss_status"],
                "existing_fixed_point_source":rec["existing_fixed_point_source"],
                "existing_source_id":rec["existing_source_id"],
            })

        need(len(column_candidates)==10, f"receiver {target_index}: expected 10 qualified sources")
        c4=[x for x in column_candidates if x["component_index"]==0]
        c14=[x for x in column_candidates if x["component_index"]==1]
        need(len(c4)==8 and len(c14)==2, "qualified C4/C14 split is not 8+2")
        need(all(x["T10_loss_status"]=="EXACT_ZERO_NO_POSITIVE_R25_POOL" for x in c4),
             "C4 inverse sources unexpectedly have positive T10 loss")
        need(all(x["existing_fixed_point_source"] and x["T10_source_loss"]=="2/43"
                 for x in c14), "qualified C14 sources are not the two sealed zero-root sources")
        incoming=sum((Q(x["T10_source_loss"])/4 for x in column_candidates),Q(0))
        need(incoming==Q(1,43), "T10 candidate incoming mass is not 1/43")
        need(Q(target_row["SW"])==Q(3271,20210) and
             Q(target_row["remaining_SW"])==Q(2801,20210) and
             Q(target_row["SW"])-incoming==Q(2801,20210),
             "T10 SW remainder does not reconcile")
        need(column_legal_weight==Q(35,47),
             f"ROUND21 all-I inverse load mismatch: {column_legal_weight}")
        total_t10_incoming += incoming
        target_reports.append({
            "receiver_index":target_index,
            "receiver_key_sha256":hashlib.sha256(json.dumps(
                target,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
            "formal_inverse_identities":36,"F_legal_inverse_identities":20,
            "KW_qualified":10,"qualified_C4":8,"qualified_C14":2,
            "ROUND21_all_I_inverse_weight":str(column_legal_weight),
            "T10_actual_candidate_incoming":str(incoming),
            "T10_SW":target_row["SW"],"remaining_SW":target_row["remaining_SW"],
            "candidate_sources":column_candidates,
        })

    need(len(source_records)==3600,"full directed source-key dedup count mismatch")
    need(all(len(v)==4 for v in source_occurrences.values()),
         "deduplicated directed source does not occur at exactly four receiver keys")
    existing_count=sum(x["existing_fixed_point_source"] for x in source_records.values())
    zero_pool_count=sum(x["T10_loss_status"]=="EXACT_ZERO_NO_POSITIVE_R25_POOL"
                        for x in source_records.values())
    need(existing_count==720 and zero_pool_count==2880,
         "source classes do not split into 720 existing + 2,880 zero-loss C4 sources")
    need(total_t10_incoming==Q(1440,43),"total T10 candidate incoming mass mismatch")

    reverse_pairs=set()
    for ident in source_records:
        qkey=ident[0]
        reverse=core.cycle_key((qkey[0],)+tuple(reversed(qkey[1:])))
        reverse_ident=(reverse,ident[1],ident[2],ident[3])
        need(reverse_ident in source_records,"directed source lacks opposite-orientation partner")
        reverse_pairs.add(tuple(sorted((repr(ident),repr(reverse_ident)))))
    need(len(reverse_pairs)==1800,"directed source reverse-pair count mismatch")

    report={
        "status":"ROUND21_I_CANDIDATES_RECONSTRUCTED_AND_T10_WEIGHTED",
        "inputs":{"fixed_point_sha256":fixed_sha,"structural_pairing_sha256":structural_sha},
        "receiver_keys":len(targets),
        "formal_inverse_identities":counts["formal"],
        "directed_Q_F_edge_checks":counts["directed_Q_F_edge_checks"],
        "F_legal_inverse_identities":counts["F_legal"],
        "exact_forward_roundtrips":counts["forward_roundtrips"],
        "F_legal_but_KW_unqualified":counts["KW_unqualified"],
        "KW_qualified_occurrences":counts["KW_qualified_occurrences"],
        "per_receiver_qualified_split":{"C4":8,"C14":2},
        "deduplicated_full_directed_source_keys":len(source_records),
        "deduplicated_source_occurrence_histogram":dict(Counter(map(len,source_occurrences.values()))),
        "deduplicated_source_classes":{"existing_zero_root_long_sources":existing_count,
                                        "new_C4_sources_with_no_positive_R25_roots":zero_pool_count},
        "reverse_direction_pairs":len(reverse_pairs),
        "per_receiver_round21_all_I_inverse_weight":"35/47",
        "per_receiver_T10_actual_candidate_incoming":"1/43",
        "per_receiver_T10_SW":"3271/20210",
        "per_receiver_remaining_SW":"2801/20210",
        "total_T10_candidate_incoming":str(total_t10_incoming),
        "source_key_manifest_sha256":hashlib.sha256(json.dumps(
            [repr(k) for k in sorted(source_records,key=repr)],
            separators=(",",":")).encode()).hexdigest(),
        "component_counts":{str(k):dict(v) for k,v in per_component.items()},
        "receiver_reports":target_reports,
        "source_records":[source_records[k] for k in sorted(source_records,key=repr)],
        "not_proved":[
            "Undocumented non-I four-odd-cycle operations are not enumerated or excluded.",
            "No bound is proved for external families whose complete operation definitions are absent.",
            "The 1,440/43 global restoration result and arbitrary-n theorem remain open.",
            "No Lean formalization or Lean execution.",
        ],
    }
    Path(output_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in report.items()
                      if k not in ("receiver_reports","source_records")},sort_keys=True))

if __name__=="__main__":
    if len(sys.argv)!=4:
        raise SystemExit("usage: audit_round21_i_candidates.py fixed-point.json structural.json output.json")
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        print(f"R62_ROUND21_I_CANDIDATE_REJECT: {exc}",file=sys.stderr)
        raise SystemExit(1)
