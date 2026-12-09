#!/usr/bin/env python3
"""Bounded independent external-competition audit for R62 root-2 targets.

Inputs:
  1. sealed independent fixed-point JSON (SHA pinned below);
  2. structural certificate JSON from the exact-SHA root-2 workflow.

This checker does not import the root-2 certificate producer/checker and does
not infer zero external Delta from a stored Delta field. It canonicalizes full
directed physical keys independently (cycle rotation only; reversal distinct),
compares all recorded pool/receiver/recovery keys, and applies the documented
odd-cycle-spectrum exclusions to the complete candidate target set.
"""
from __future__ import annotations
import hashlib, json, sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
STRUCTURAL_SHA = "9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
EXPECTED_CANDIDATES = 1440

def atom_key(x):
    if isinstance(x, list) and len(x) == 2 and x[0] == "o" and isinstance(x[1], int):
        return (1, "o", x[1])
    if isinstance(x, int) and not isinstance(x, bool):
        return (0, x)
    if isinstance(x, str):
        return (2, x)
    raise ValueError(f"unsupported physical-key atom: {x!r}")

def cycle_key(cycle):
    c = tuple(atom_key(x) for x in cycle)
    if not c:
        raise ValueError("empty directed cycle")
    rotations = [c[i:] + c[:i] for i in range(len(c))]
    # Rotation is identified; reversal is deliberately NOT identified.
    return min(rotations)

def pair_key(pair):
    if len(pair) != 2:
        raise ValueError(f"matching edge is not a pair: {pair!r}")
    return tuple(sorted((atom_key(pair[0]), atom_key(pair[1]))))

def physical_key(target):
    return (
        atom_key(target["root"]),
        tuple(sorted((cycle_key(c) for c in target["odd_cycles"]))),
        tuple(sorted((cycle_key(c) for c in target["even_cycles"]))),
        tuple(sorted(pair_key(p) for p in target["matching"])),
    )

def reverse_one_even(target, index):
    t = {
        "root": target["root"],
        "odd_cycles": target["odd_cycles"],
        "even_cycles": [list(c) for c in target["even_cycles"]],
        "matching": target["matching"],
    }
    t["even_cycles"][index] = list(reversed(t["even_cycles"][index]))
    return physical_key(t)

def require(ok, message):
    if not ok:
        raise ValueError(message)

def main(fixed_path, structural_path, output_path):
    fixed_raw = Path(fixed_path).read_bytes()
    fixed_sha = hashlib.sha256(fixed_raw).hexdigest()
    require(fixed_sha == FIXED_SHA, f"fixed-point SHA mismatch: {fixed_sha}")
    fixed = json.loads(fixed_raw)

    structural_raw = Path(structural_path).read_bytes()
    structural_sha = hashlib.sha256(structural_raw).hexdigest()
    require(structural_sha == STRUCTURAL_SHA,
            f"structural JSON SHA mismatch: {structural_sha}")
    structural = json.loads(structural_raw)

    candidates = structural["targets"]
    require(len(candidates) == EXPECTED_CANDIDATES,
            f"candidate row count {len(candidates)} != {EXPECTED_CANDIDATES}")

    candidate_by_key = {}
    source_targets = defaultdict(set)
    odd_hist, even_profile_hist, root_hist = Counter(), Counter(), Counter()
    for row in candidates:
        target = row["receiver_key"]
        key = physical_key(target)
        require(key not in candidate_by_key, "duplicate complete candidate physical key")
        candidate_by_key[key] = row
        require(len(row["source_ids"]) == 2, "each candidate key must have two paired source IDs")
        odd_hist[len(target["odd_cycles"])] += 1
        root_hist[repr(target["root"])] += 1
        even_profile_hist[tuple(sorted(len(c) for c in target["even_cycles"]))] += 1
        for sid in row["source_ids"]:
            source_targets[sid].add(key)

    candidate_keys = set(candidate_by_key)
    require(odd_hist == Counter({4: EXPECTED_CANDIDATES}),
            f"candidate odd-cycle spectrum changed: {odd_hist}")
    require(root_hist == Counter({"2": EXPECTED_CANDIDATES}),
            f"candidate root spectrum changed: {root_hist}")
    require(even_profile_hist == Counter({(4, 14): EXPECTED_CANDIDATES}),
            f"candidate even-cycle profile changed: {even_profile_hist}")
    require(len(source_targets) == 720, f"candidate source count changed: {len(source_targets)}")
    require(Counter(map(len, source_targets.values())) == Counter({4: 720}),
            "each of 720 source rows must have four distinct outputs")

    pool_keys = {physical_key(x["pool_key"]) for x in fixed["pool_keys"]}
    receiver_keys = {physical_key(x["receiver_key"]) for x in fixed["receiver_columns"]}
    actual_edge_keys = {physical_key(x["receiver_key"]) for x in fixed["actual_recovery_edges"]}
    require(len(fixed["pool_keys"]) == 1440 and len(pool_keys) == 1440,
            "fixed-point pool key cardinality/uniqueness mismatch")
    require(len(fixed["receiver_columns"]) == 21600 and len(receiver_keys) == 21600,
            "fixed-point receiver key cardinality/uniqueness mismatch")
    require(len(fixed["actual_recovery_edges"]) == 46080,
            "fixed-point actual recovery edge count mismatch")

    pool_intersection = candidate_keys & pool_keys
    receiver_intersection = candidate_keys & receiver_keys
    actual_intersection = candidate_keys & actual_edge_keys
    actual_candidate_edges = [
        x for x in fixed["actual_recovery_edges"]
        if physical_key(x["receiver_key"]) in candidate_keys
    ]
    actual_candidate_delta = sum(
        (Fraction(x["per_exit_restore"]) for x in actual_candidate_edges), Fraction(0)
    )

    edge_kind_counts = Counter(x["operation"]["kind"] for x in fixed["actual_recovery_edges"])
    edge_kind_hits = {}
    for kind in sorted(edge_kind_counts):
        keys = {
            physical_key(x["receiver_key"])
            for x in fixed["actual_recovery_edges"]
            if x["operation"]["kind"] == kind
        }
        edge_kind_hits[kind] = {
            "edge_records": edge_kind_counts[kind],
            "distinct_receiver_keys": len(keys),
            "exact_candidate_key_hits": len(candidate_keys & keys),
        }

    # Directional sensitivity: reverse one even component at a time. These are
    # distinct directed keys and are reported separately from exact collisions.
    reverse_hits = {}
    for even_index in range(2):
        reversed_keys = {
            reverse_one_even(row["receiver_key"], even_index) for row in candidates
        }
        reverse_hits[f"reverse_even_cycle_index_{even_index}"] = {
            "distinct_reversed_keys": len(reversed_keys),
            "pool_reverse_only_hits": len((reversed_keys & pool_keys) - candidate_keys),
            "receiver_reverse_only_hits": len((reversed_keys & receiver_keys) - candidate_keys),
            "actual_edge_reverse_only_hits": len((reversed_keys & actual_edge_keys) - candidate_keys),
        }

    # Structural operation-spectrum proof transcribed from the frozen
    # ROUND21/ROUND36 definitions, not inferred from a Delta field.
    operation_bounds = {
        "old_S": {
            "definition": "one-odd S splits its odd cycle into at most two odd cycles",
            "max_output_odd_cycles": 2,
        },
        "old_C": {
            "definition": "one-odd C retains at most one odd cycle while changing an even cycle",
            "max_output_odd_cycles": 1,
        },
        "old_P": {
            "definition": "one-odd P retains the old odd cycle and creates a triangle",
            "max_output_odd_cycles": 2,
        },
        "modern_A": {
            "definition": "modern A source starts from a triangle; recorded operation output has at most two odd cycles",
            "max_output_odd_cycles": 2,
        },
        "modern_B": {
            "definition": "modern B source starts from a triangle; recorded operation output has at most two odd cycles",
            "max_output_odd_cycles": 2,
        },
        "modern_P": {
            "definition": "modern P source starts from a 5-cycle; recorded operation output has at most two odd cycles",
            "max_output_odd_cycles": 2,
        },
    }
    spectrum_exclusion = {}
    for name, spec in operation_bounds.items():
        bound = spec["max_output_odd_cycles"]
        spectrum_exclusion[name] = {
            **spec,
            "candidate_odd_cycles": 4,
            "excluded_for_every_candidate_key": bound < 4,
        }
    require(all(x["excluded_for_every_candidate_key"] for x in spectrum_exclusion.values()),
            "documented S/C/P or A/B/P spectrum does not exclude every candidate")

    connectivity = structural["actual_target_structure"]["full_F_graph_connectivity"]
    require(connectivity["connected"] is True
            and connectivity["vertex_count"] == 43
            and connectivity["component_sizes"] == [43],
            "sealed full-F connectivity receipt does not show one 43-vertex component")
    auxiliary_exclusions = {
        "MAIN": {"max_output_odd_cycles": 0, "excluded": True,
                 "reason": "MAIN is entirely even"},
        "independent_component_extension": {
            "excluded": True,
            "reason": "the previously verified full F graph has 43 vertices, 232 edges and one component of size 43",
            "vertex_count": connectivity["vertex_count"],
            "edge_count": connectivity["edge_count"],
            "component_sizes": connectivity["component_sizes"],
        },
        "modern_J": {"excluded": True,
                     "reason": "documented even/2-cycle signature differs from candidate C4+C14 with two remaining dominoes"},
        "ROUND22_triangle_split": {"excluded": True,
                                   "reason": "documented output has no long even cycle; every candidate has a C14"},
        "nonempty_path_extension": {"excluded": True,
                                    "reason": "documented path length is at least two; every candidate has singleton root"},
    }

    column_ledgers = Counter(
        (row["H"], row["S0"], row["SK"], row["SW"],
         row["incoming_candidate"], row["remaining_SW"])
        for row in candidates
    )
    require(len(column_ledgers) == 1, "candidate columns do not share one exact ledger")
    h, s0, sk, sw, incoming, remaining = next(iter(column_ledgers))
    require(Fraction(sw) - Fraction(incoming) == Fraction(remaining),
            "remaining SW is not SW minus candidate incoming")
    require(Fraction(remaining) > 0, "candidate allocation exhausts or exceeds recorded SW")

    key_records = []
    for key, row in sorted(candidate_by_key.items(), key=lambda item: repr(item[0])):
        key_records.append({
            "receiver_key": row["receiver_key"],
            "source_ids": row["source_ids"],
            "key_sha256": hashlib.sha256(repr(key).encode("utf-8")).hexdigest(),
        })
    key_manifest_sha = hashlib.sha256(
        json.dumps(key_records, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    report = {
        "status": "FINITE_EXTERNAL_COMPETITION_AUDIT",
        "fixed_point_input": {
            "sha256": fixed_sha,
            "source_rows": len(fixed["source_rows"]),
            "pool_keys": len(pool_keys),
            "receiver_columns": len(receiver_keys),
            "actual_recovery_edge_records": len(fixed["actual_recovery_edges"]),
            "actual_recovery_edge_kinds": dict(edge_kind_counts),
        },
        "structural_candidate_input": {
            "sha256": structural_sha,
            "candidate_keys": len(candidate_keys),
            "canonical_full_key_manifest_sha256": key_manifest_sha,
            "odd_cycle_count_histogram": dict(odd_hist),
            "root_histogram": dict(root_hist),
            "even_cycle_length_histogram": {str(k): v for k, v in even_profile_hist.items()},
            "source_rows": len(source_targets),
            "outputs_per_source_histogram": dict(Counter(map(len, source_targets.values()))),
        },
        "full_directed_physical_key_intersections": {
            "candidate_vs_existing_pool_keys": len(pool_intersection),
            "candidate_vs_all_existing_receiver_columns": len(receiver_intersection),
            "candidate_vs_existing_actual_recovery_edges": len(actual_intersection),
            "matched_actual_recovery_edge_records": len(actual_candidate_edges),
            "recomputed_component_Delta_at_candidates": str(actual_candidate_delta),
            "actual_recovery_edge_kind_detail": edge_kind_hits,
            "normalization": "cycle rotation only; reversal distinct; matching endpoint order normalized; full root/odd/even/matching fields retained",
        },
        "reverse_direction_diagnostics": reverse_hits,
        "documented_operation_spectrum_exclusion": {
            "source_files": [
                {"path": "research/NARAYANAN_01_ROUND21.md",
                 "git_blob_sha": "19260901ddc733f77dd0a740e355150d3c842230",
                 "sections": "§5"},
                {"path": "research/NARAYANAN_01_ROUND36.md",
                 "git_blob_sha": "29c2429ae0dff6cbba9ce55417f9c1212d3ed87c",
                 "sections": "§4, target-spectrum paragraph"},
            ],
            "candidate_odd_cycle_count": 4,
            "families": spectrum_exclusion,
            "auxiliary_families": auxiliary_exclusions,
            "conclusion": "The documented S/C/P and modern A/B/P families cannot generate any exact candidate key because every candidate has four odd cycles while each such family outputs at most two. This is a structural spectrum exclusion, not an enumeration of arbitrary new operation families.",
        },
        "receiver_capacity": {
            "H": h, "S0": s0, "SK": sk, "SW": sw,
            "candidate_incoming": incoming,
            "remaining_SW_for_unclassified_external_mass_per_column": remaining,
            "conditional_inequality": f"unknown_external_Delta <= {remaining} per candidate key",
            "interpretation": "Conditional per-column allowance only; not evidence that unknown external mass is zero.",
        },
        "candidate_key_manifest": key_records,
        "not_proved": [
            "No exhaustive source/output enumeration was performed for any new or undocumented operation family with four odd cycles and matching C4+C14 geometry.",
            "The fixed-point actual_recovery_edges table is a finite generated component, not a complete external-source universe.",
            "No arbitrary-n bound on the total unclassified external Delta has been established.",
            "No arbitrary-n Narayanan theorem or Lean proof follows from this finite audit.",
        ],
    }
    report["checks"] = {
        "candidate_full_keys_unique": len(candidate_keys) == EXPECTED_CANDIDATES,
        "no_existing_pool_key_collision": len(pool_intersection) == 0,
        "no_existing_receiver_key_collision": len(receiver_intersection) == 0,
        "no_existing_actual_recovery_edge_collision": len(actual_intersection) == 0,
        "no_reversed_even_direction_only_collision": all(
            v["pool_reverse_only_hits"] == 0
            and v["receiver_reverse_only_hits"] == 0
            and v["actual_edge_reverse_only_hits"] == 0
            for v in reverse_hits.values()
        ),
        "all_documented_SCP_APB_families_spectrum_excluded": all(
            x["excluded_for_every_candidate_key"] for x in spectrum_exclusion.values()),
        "remaining_SW_positive": Fraction(remaining) > 0,
    }
    require(all(report["checks"].values()), "one or more independent audit checks failed")
    Path(output_path).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "status": report["status"],
        "checks": report["checks"],
        "fixed_point_input": report["fixed_point_input"],
        "structural_candidate_input": report["structural_candidate_input"],
        "full_directed_physical_key_intersections": report["full_directed_physical_key_intersections"],
        "documented_operation_spectrum_exclusion": report["documented_operation_spectrum_exclusion"],
        "receiver_capacity": report["receiver_capacity"],
        "not_proved": report["not_proved"],
    }, sort_keys=True))

if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: audit_r62_external_competition.py fixed-point.json structural-pairing.json report.json")
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        print(f"R62_EXTERNAL_COMPETITION_REJECT: {exc}", file=sys.stderr)
        raise SystemExit(1)
