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


def source_forward_candidate_keys(ident, candidate_keys):
    """Generate every F-legal ROUND21 I output from this source row at root 2."""
    q_cycle, odd_family, retained_even_family, matching_family = ident
    root = 2
    need(root in q_cycle, "candidate source Q does not contain receiver root 2")
    offset = q_cycle.index(root)
    q = q_cycle[offset:] + q_cycle[:offset]
    need(core.family_key(core.SAT) == odd_family,
         "source odd-cycle family differs from the four retained target cycles")
    matching = tuple(tuple(p) for p in matching_family)
    retained_even = tuple(tuple(c) for c in retained_even_family)
    path = q[1:]
    generated = set()
    for borrowed in matching:
        for endpoint_order, (x, y) in enumerate((tuple(borrowed), tuple(borrowed)[::-1])):
            if not (core.F(path[-1], x) and core.F(y, path[0])):
                continue
            cycle = path + (x, y)
            for direction, directed in enumerate((cycle, tuple(reversed(cycle)))):
                if not all(core.F(directed[j], directed[(j + 1) % len(directed)])
                           for j in range(len(directed))):
                    continue
                target = {
                    "root": root,
                    "odd_cycles": [list(c) for c in core.SAT],
                    "even_cycles": [list(c) for c in retained_even] + [list(directed)],
                    "matching": [list(p) for p in matching
                                 if core.pairkey(p) != core.pairkey(borrowed)],
                }
                generated.add(core.physical_key(target))
    return generated & candidate_keys, len(generated)


def validate_source_forward_coverage(ident, observed_keys, candidate_keys):
    """Same verifier for positive data and mutation controls."""
    need(len(observed_keys) == len(set(observed_keys)),
         "duplicate inverse-slot occurrence for one source/receiver key")
    expected_hits, generated_count = source_forward_candidate_keys(ident, candidate_keys)
    observed = set(observed_keys)
    need(observed == expected_hits,
         "inverse-source forward replay coverage mismatch: "
         f"observed={len(observed)}, replayed_candidate_hits={len(expected_hits)}, "
         f"missing={len(expected_hits - observed)}, extra={len(observed - expected_hits)}")
    return expected_hits, generated_count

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
    candidate_keys_by_index = [core.physical_key(x["receiver_key"]) for x in targets]
    candidate_keys = set(candidate_keys_by_index)
    need(len(candidate_keys) == EXPECTED_KEYS, "candidate receiver keys are not unique")
    need({k[0] for k in candidate_keys} == {2}, "candidate receiver root spectrum changed")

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
    source_occurrences = defaultdict(list)
    source_qualification = {}
    source_stats_by_ident = {}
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
            qualified = st["K"] >= 1 and st["W"] >= 1
            prior_gate = source_qualification.setdefault(ident, qualified)
            need(prior_gate == qualified,
                 "one full directed source key has inconsistent K/W qualification")
            source_stats_by_ident.setdefault(ident, st)
            source_occurrences[ident].append(
                (target_index, target_key, slot["component_index"],
                 slot["block_index"], slot["direction"]))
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

    need(len(source_occurrences)==10800,
         "full F-legal directed source-key dedup count mismatch")
    coverage_hist = Counter()
    qualified_occurrence_hist = Counter()
    unqualified_occurrence_hist = Counter()
    for ident, entries in source_occurrences.items():
        observed_keys = [entry[1] for entry in entries]
        expected_hits, generated_count = validate_source_forward_coverage(
            ident, observed_keys, candidate_keys)
        is_qualified = source_qualification[ident]
        coverage_hist[(is_qualified, len(entries), len(expected_hits), generated_count)] += 1
        if is_qualified:
            qualified_occurrence_hist[len(entries)] += 1
            need(len(entries) == 4,
                 "K/W-qualified source does not hit its four reconstructed candidate outputs")
        else:
            unqualified_occurrence_hist[len(entries)] += 1

    # Same-entry mutation controls: each corrupted observation is sent through
    # validate_source_forward_coverage, exactly the positive verifier above.
    first_unqualified = next(ident for ident in source_occurrences
                             if not source_qualification[ident])
    first_entries = source_occurrences[first_unqualified]
    first_observed = [entry[1] for entry in first_entries]
    first_expected, first_generated_count = validate_source_forward_coverage(
        first_unqualified, first_observed, candidate_keys)
    negative_controls = {}
    try:
        validate_source_forward_coverage(first_unqualified, first_observed[:-1], candidate_keys)
        raise ValueError("missing-candidate-output mutation unexpectedly accepted")
    except ValueError as exc:
        need("inverse-source forward replay coverage mismatch" in str(exc),
             f"missing-output mutation failed for wrong reason: {exc}")
        negative_controls["missing_candidate_output_rejected"] = True
    try:
        validate_source_forward_coverage(first_unqualified,
                                         first_observed + [first_observed[0]], candidate_keys)
        raise ValueError("duplicate-slot mutation unexpectedly accepted")
    except ValueError as exc:
        need("duplicate inverse-slot occurrence" in str(exc),
             f"duplicate-slot mutation failed for wrong reason: {exc}")
        negative_controls["duplicate_same_receiver_slot_rejected"] = True
    first_target_index = first_entries[0][0]
    reversed_target = json.loads(json.dumps(targets[first_target_index]["receiver_key"]))
    reversed_target["even_cycles"][1] = list(reversed(reversed_target["even_cycles"][1]))
    reversed_key = core.physical_key(reversed_target)
    need(reversed_key != first_observed[0] and reversed_key in first_observed,
         "directed reversal did not map to the opposite distinct receiver key")
    reversed_observed = list(first_observed)
    reversed_observed[0] = reversed_key
    try:
        validate_source_forward_coverage(first_unqualified, reversed_observed, candidate_keys)
        raise ValueError("directed-reversal mutation unexpectedly accepted")
    except ValueError as exc:
        need("duplicate inverse-slot occurrence" in str(exc),
             f"directed-reversal mutation failed for wrong reason: {exc}")
        negative_controls["directed_reversal_merges_distinct_outputs_rejected"] = True

    first_q = first_unqualified[0]
    first_offset = first_q.index(2)
    first_rooted_q = first_q[first_offset:] + first_q[:first_offset]
    first_roots, first_p_s = selected_positive_roots(
        first_rooted_q, first_unqualified[3], core.SAT, first_unqualified[2])
    first_st = source_stats_by_ident[first_unqualified]
    first_example = {
        "source_key": source_json(first_unqualified[0], first_unqualified[3],
                                  first_unqualified[2]),
        "K": str(first_st["K"]), "W": str(first_st["W"]),
        "D_I": first_st["D"], "beta": str(first_st["beta"]),
        "f_s": str(first_st["f"]),
        "selected_source_gate": False,
        "selected_positive_roots": first_roots,
        "P_s_count": len(first_p_s),
        "candidate_receiver_indices": [entry[0] for entry in first_entries],
        "inverse_slot_ids": [
            {"component_index":entry[2], "block_index":entry[3], "direction":entry[4]}
            for entry in first_entries],
        "observed_candidate_key_count": len(first_observed),
        "forward_replayed_candidate_hit_count": len(first_expected),
        "all_distinct_F_legal_forward_output_count": first_generated_count,
        "candidate_receiver_keys": [core.physical_json(k) for k in first_observed],
    }

    need(len(source_records)==3600,"K/W-qualified selected source-key count mismatch")
    existing_count=sum(x["existing_fixed_point_source"] for x in source_records.values())
    zero_pool_count=sum(x["T10_loss_status"]=="EXACT_ZERO_NO_POSITIVE_R25_POOL"
                        for x in source_records.values())
    need(existing_count==720 and zero_pool_count==2880,
         "source classes do not split into 720 existing + 2,880 zero-loss C4 sources")
    need(total_t10_incoming==Q(1440,43),"total T10 candidate incoming mass mismatch")

    reverse_pairs=set()
    for ident in source_records:
        qkey=ident[0]
        reverse=core.cycle_key(tuple(reversed(qkey)))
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
        "deduplicated_full_directed_source_keys":len(source_occurrences),
        "K_W_qualified_selected_source_keys":len(source_records),
        "all_F_legal_source_candidate_occurrence_histogram":dict(Counter(
            len(v) for v in source_occurrences.values())),
        "qualified_source_candidate_occurrence_histogram":dict(qualified_occurrence_hist),
        "unqualified_source_candidate_occurrence_histogram":dict(unqualified_occurrence_hist),
        "source_forward_candidate_coverage": {
            "exact_forward_replay_matches_inverse_observations": True,
            "coverage_histogram": [
                {"K_W_qualified":k[0], "observed_candidate_receiver_keys":k[1],
                 "forward_replayed_candidate_hits":k[2],
                 "all_distinct_F_legal_forward_outputs":k[3], "source_keys":v}
                for k,v in sorted(coverage_hist.items(), key=repr)
            ],
            "first_unqualified_counterexample": first_example,
            "same_entry_negative_controls": negative_controls,
            "same_receiver_duplicate_slot_count": 0,
        },
        "deduplicated_source_classes":{"existing_zero_root_long_sources":existing_count,
                                        "new_C4_sources_with_no_positive_R25_roots":zero_pool_count},
        "reverse_direction_pairs":len(reverse_pairs),
        "per_receiver_round21_all_I_inverse_weight":"35/47",
        "per_receiver_T10_actual_candidate_incoming":"1/43",
        "per_receiver_T10_SW":"3271/20210",
        "per_receiver_remaining_SW":"2801/20210",
        "total_T10_candidate_incoming":str(total_t10_incoming),
        "all_F_legal_source_key_manifest_sha256":hashlib.sha256(json.dumps(
            [repr(k) for k in sorted(source_occurrences,key=repr)],
            separators=(",",":")).encode()).hexdigest(),
        "K_W_qualified_source_key_manifest_sha256":hashlib.sha256(json.dumps(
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
