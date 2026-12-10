#!/usr/bin/env python3
"""Structural exclusion of documented non-I rules on the sealed R62 target keys."""
import hashlib, json, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "round62_zero_root_pairing"))
import r62_pairing_primitives as core

STRUCTURAL_SHA = "9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
EXPECTED_TARGETS = 1440

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def ordinary_atoms(x, out=None):
    if out is None:
        out = set()
    if isinstance(x, dict):
        for v in x.values():
            ordinary_atoms(v, out)
    elif isinstance(x, list):
        if len(x) == 2 and x[0] == "o" and isinstance(x[1], int):
            out.add(("o", x[1]))
        else:
            for v in x:
                ordinary_atoms(v, out)
    return out

def f_graph(vertices):
    ordered = sorted(vertices, key=core.atom)
    adj = {v:set() for v in ordered}
    for i, a in enumerate(ordered):
        for b in ordered[i+1:]:
            if core.F(a,b):
                adj[a].add(b)
                adj[b].add(a)
    unseen = set(ordered)
    components = []
    while unseen:
        start = min(unseen, key=core.atom)
        stack = [start]
        comp = set()
        while stack:
            v = stack.pop()
            if v in comp:
                continue
            comp.add(v)
            unseen.discard(v)
            stack.extend(adj[v] - comp)
        components.append(comp)
    return adj, sorted((len(c) for c in components), reverse=True), sum(map(len,adj.values()))//2

def main(structural_path, output_path):
    raw = Path(structural_path).read_bytes()
    input_sha = hashlib.sha256(raw).hexdigest()
    need(input_sha == STRUCTURAL_SHA, f"structural input SHA mismatch: {input_sha}")
    data = json.loads(raw)
    targets = data["targets"]
    need(len(targets) == EXPECTED_TARGETS, "candidate target count changed")

    vertices = set(range(12))
    for c in core.SAT:
        vertices.update(c)
    vertices.update(ordinary_atoms(data))
    adj, component_sizes, edge_count = f_graph(vertices)
    need(len(vertices) == 43 and component_sizes == [43] and edge_count == 232,
         "reconstructed F graph does not match the sealed 43-vertex connected graph")

    counts = Counter()
    root_neighbor_hist = Counter()
    zero_domino_degree_hist = Counter()
    matching_endpoints_seen = set()
    target_manifest = []

    for index, row in enumerate(targets):
        t = row["receiver_key"]
        root = core.fr(t["root"])
        odd = [tuple(map(core.fr,c)) for c in t["odd_cycles"]]
        even = [tuple(map(core.fr,c)) for c in t["even_cycles"]]
        matching = [tuple(map(core.fr,p)) for p in t["matching"]]
        key = core.physical_key(t)

        need(root == 2, f"receiver {index}: root changed")
        need(len(odd) == 4 and sorted(map(len,odd)) == [5,5,5,5],
             f"receiver {index}: four-C5 odd spectrum changed")
        need(len(even) == 2 and sorted(map(len,even)) == [4,14],
             f"receiver {index}: C4+C14 even spectrum changed")
        need(len(matching) == 2, f"receiver {index}: matching size changed")
        endpoints = [v for p in matching for v in p]
        need(len(set(endpoints)) == 4, f"receiver {index}: matching endpoints overlap")
        need(set(endpoints) == {0,8,7,9},
             f"receiver {index}: complete matching endpoints changed")

        # Exact graph-edge tests for the local inverse requirements of S/C.
        root_odd_neighbors = [(ci,v) for ci,c in enumerate(odd) for v in c
                              if core.F(root,v)]
        root_neighbor_hist[len(root_odd_neighbors)] += 1
        need(not root_odd_neighbors,
             f"receiver {index}: root has F-neighbor in a target odd cycle")

        # S inverse needs the root to attach to an endpoint of each of two
        # target odd cycles; C inverse needs both ends of a target odd edge.
        s_pairs = [(i,j) for i in range(4) for j in range(i+1,4)
                   if any(core.F(root,x) for x in odd[i])
                   and any(core.F(root,y) for y in odd[j])]
        c_edges = [(ci,j) for ci,c in enumerate(odd) for j in range(len(c))
                   if core.F(root,c[j]) and core.F(root,c[(j+1)%len(c)])]
        need(not s_pairs and not c_edges,
             f"receiver {index}: a documented S/C inverse predicate passed")
        counts["S_inverse_candidates"] += len(s_pairs)
        counts["C_inverse_candidates"] += len(c_edges)

        # P and the recorded triangle-split rule need a target triangle or
        # a root-F-adjacent pair among the target transpositions.
        triangle_cycles = [c for c in odd if len(c) == 3]
        root_adjacent_matching_pairs = [
            p for p in matching if core.F(root,p[0]) and core.F(root,p[1])
        ]
        need(not triangle_cycles and not root_adjacent_matching_pairs,
             f"receiver {index}: P/triangle-split inverse predicate passed")
        counts["P_triangle_candidates"] += len(triangle_cycles)
        counts["triangle_split_candidates"] += len(root_adjacent_matching_pairs)

        # R25 zero-domino inverse: root plus all matching endpoints is the
        # deleted odd cycle support and must induce a chordless F-cycle.
        U = [root] + endpoints
        induced_degrees = {v:sum(core.F(v,w) for w in U if w != v) for v in U}
        zero_domino_degree_hist[tuple(sorted(induced_degrees.values()))] += 1
        need(induced_degrees[root] == 0,
             f"receiver {index}: zero-domino root unexpectedly has an F-neighbor in U")
        need(not all(d == 2 for d in induced_degrees.values()),
             f"receiver {index}: U unexpectedly induces the required F-cycle")
        counts["zero_domino_candidates"] += 0

        target_manifest.append({
            "receiver_index": index,
            "receiver_key_sha256": hashlib.sha256(
                json.dumps(t,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
            "root": core.serialize(root),
            "odd_cycle_lengths": sorted(map(len,odd)),
            "even_cycle_lengths": sorted(map(len,even)),
            "matching_endpoints": sorted(endpoints,key=core.atom),
            "root_F_neighbors_in_odd_cycles": len(root_odd_neighbors),
            "S_inverse_slots": len(s_pairs),
            "C_inverse_slots": len(c_edges),
            "P_triangle_slots": len(triangle_cycles),
            "triangle_split_slots": len(root_adjacent_matching_pairs),
            "zero_domino_U_F_degrees": {
                str(core.serialize(v)): induced_degrees[v] for v in U
            },
        })

    need(root_neighbor_hist == {0:EXPECTED_TARGETS},
         "not all receiver roots are F-isolated from all four target odd cycles")
    need(zero_domino_degree_hist == {(0,1,1,2,2):EXPECTED_TARGETS},
         "zero-domino U degree signature changed")

    report = {
        "status":"DOCUMENTED_NON_I_RULES_STRUCTURALLY_EXCLUDED_ON_1440_KEYS",
        "input_structural_sha256":input_sha,
        "candidate_receiver_keys":len(targets),
        "reconstructed_F_graph":{"vertices":len(vertices),"edges":edge_count,
                                 "component_sizes":component_sizes},
        "target_profile":{"root":2,"odd_cycles":[5,5,5,5],
                          "even_cycles":[4,14],"matching_endpoints":[0,7,8,9]},
        "counts":{
            "S_inverse_slots":counts["S_inverse_candidates"],
            "C_inverse_slots":counts["C_inverse_candidates"],
            "P_triangle_slots":counts["P_triangle_candidates"],
            "triangle_split_slots":counts["triangle_split_candidates"],
            "zero_domino_inverse_slots":counts["zero_domino_candidates"],
        },
        "root_F_neighbors_in_odd_cycles_histogram":dict(root_neighbor_hist),
        "zero_domino_U_induced_F_degree_histogram":{
            str(k):v for k,v in zero_domino_degree_hist.items()
        },
        "rule_definition_sources":[
            {"path":"research/NARAYANAN_01_ODD_SPLIT.md","git_blob":"8c2bec5b2f28e9750a59b0be3bc84b03aca13799","sections":"§1–§2","role":"exact forward S split and inverse chord requirements"},
            {"path":"research/NARAYANAN_01_TWO_ODD_JOINT_HALL.md","git_blob":"05d39e2b384a2c223f54f93a5863ff73e37e2924","sections":"§3.1–§3.3","role":"exact S/C/P forward and inverse definitions"},
            {"path":"research/NARAYANAN_01_ROUND21.md","git_blob":"19260901ddc733f77dd0a740e355150d3c842230","sections":"§4–§5","role":"I inverse family and old/modern source spectrum"},
            {"path":"research/NARAYANAN_01_ROUND20.md","git_blob":"1993846031517a0ca656bd88453bee06e1e830e9","sections":"§5.1–§5.2","role":"old S/C/P, modern A/B/P/J, and MAIN output spectra"},
            {"path":"research/NARAYANAN_01_ROUND25.md","git_blob":"0f0c3670d2ac65a765c0121f3f8a4dfe87eb545a","sections":"§2–§3","role":"zero-domino deletion, triangle-split exclusion, and I overlap"},
            {"path":"research/NARAYANAN_01_ROUND36.md","git_blob":"29c2429ae0dff6cbba9ce55417f9c1212d3ed87c","sections":"§2–§3","role":"residual relay is redistribution on existing actual edges, not a new production operation"}
        ],
        "documented_rule_inventory":[
            {"rule":"old S odd-cycle split","source_domain":"one-odd S rule; its local split inverse also applies to any proposed multi-odd extension","inverse_requirement":"root F-adjacent to one endpoint on each of two target odd cycles","result":"EXCLUDED: root 2 has no F-neighbor in any of the four target C5s"},
            {"rule":"old C even-cycle contraction","source_domain":"one-odd C rule; local inverse inserts singleton root into an edge of a target odd cycle","inverse_requirement":"root F-adjacent to both endpoints of a target odd-cycle edge","result":"EXCLUDED: no root-to-target-odd-cycle F edge"},
            {"rule":"old P two-domino-to-triangle","source_domain":"source contains two actual 2-cycles; output creates one directed triangle","inverse_requirement":"one target odd cycle is a triangle","result":"EXCLUDED: all four target odd cycles have length five"},
            {"rule":"R25 zero-domino deletion","source_domain":"source has an odd cycle and no old domino on that operated support; target root plus all new matching endpoints recover its induced F-cycle","inverse_requirement":"U={root} union matching endpoints induces the required chordless odd F-cycle (here C5)","result":"EXCLUDED: induced F degrees are (0,2,2,2,2); root is isolated"},
            {"rule":"triangle-split extension","source_domain":"recorded target has a singleton root and an output 2-cycle","inverse_requirement":"root F-adjacent to both endpoints of an output 2-cycle","result":"EXCLUDED: root 2 has no F-neighbor among the four matching endpoints"},
            {"rule":"modern A/B/P","source_domain":"recorded modern source supports have odd length three (A/B) or five (P)","inverse_requirement":"recorded outputs have at most two odd cycles","result":"EXCLUDED by the documented output-spectrum theorem: candidate has four odd cycles"},
            {"rule":"modern J","source_domain":"recorded modern B-family J output","inverse_requirement":"its even-cycle/2-cycle signature","result":"EXCLUDED by the documented distinct even/2-cycle signature"},
            {"rule":"MAIN","source_domain":"MAIN family","inverse_requirement":"all-even output","result":"EXCLUDED: candidate has four odd cycles"},
            {"rule":"independent-component extension","source_domain":"an eligible independent odd component of F","inverse_requirement":"F has such a component","result":"EXCLUDED: reconstructed F graph is connected"},
            {"rule":"ROUND36 residual relay","source_domain":"residual redistribution on already existing actual legal edges","inverse_requirement":"not a new source-to-target production operation","result":"Not an additional forward operation family"},
        ],
        "unclassified_branch":{
            "status":"OPEN",
            "first_remaining_branch":"Any non-I production rule not defined by the repository's S/C/P, R25 zero-domino, modern A/B/P/J, MAIN, or independent-component-extension definitions, whose source has three odd cycles (or another local support) and whose forward output can have singleton root 2, four retained C5s, C4+C14, and matching {(0,8),(7,9)}.",
            "also_unclassified":"Any nonempty-residual-path operation/extension that can reduce to this same complete physical target key.",
            "reason":"The repository does not provide a closed grammar/exhaustive theorem for every conceivable non-I operation family. No static marker or sealed zero-intersection table is used as proof of absence."
        },
        "not_proved":[
            "No global enumeration of undocumented non-I four-odd-cycle operations.",
            "No bound on their per-column external mass.",
            "No proof that unknown external mass is at most 2801/20210.",
            "The 1440/43 restoration is still a finite candidate allocation, not a global theorem.",
            "No arbitrary-n Narayanan theorem.",
            "No Lean formalization or Lean execution."
        ],
        "targets":target_manifest,
    }
    Path(output_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="targets"},sort_keys=True))

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: audit_documented_non_i_exclusions.py structural.json output.json")
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        print(f"R62_DOCUMENTED_NON_I_REJECT: {exc}",file=sys.stderr)
        raise SystemExit(1)
