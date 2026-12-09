#!/usr/bin/env python3
"""R62 root-2 structural pairing and exact inverse-column certificate.
Revision checkpoint: self-contained pairing primitives under this dedicated path.

This checker reuses only the previously accepted pure graph/arithmetic primitives.
It does not import a producer, rerun the finite source-pool audit, or scan/rebuild
source-0/source-1440 certificates.
"""
import hashlib, json, sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import r62_pairing_primitives as core

FIXED_SHA = core.FIXED_SHA
SAT = core.SAT
CORE_ORDER = (10,1,2,3,4,5,6,11)
R25_SIGNATURE_ROOTS = {root for root, deletion in core.SIG}

class Reject(Exception): pass
def need(ok, msg):
    if not ok: raise Reject(msg)
def ordinary(v):
    return isinstance(v, tuple) and bool(v) and v[0] == "o"
def directed_q_key(q):
    return (core.cycle_key(q),)
def source_directed_key(q,m,e):
    return (core.cycle_key(q), core.matching_key(m), core.family_key(e))
def source_unoriented_key(q,m,e):
    c=tuple(map(core.fr,q))
    candidates=[]
    for x in (c, tuple(reversed(c))):
        candidates.extend(x[i:]+x[:i] for i in range(len(x)))
    return (min(candidates,key=lambda z:tuple(map(core.atom,z))),
            core.matching_key(m), core.family_key(e))
def pattern(q):
    return tuple(1 if ordinary(v) else 0 for v in q)
def target_from_source(row, endpoint_order, direction):
    k=row["source_key"]
    q=tuple(map(core.fr,k["Q"]))
    m=tuple(tuple(map(core.fr,p)) for p in k["matching"])
    e=tuple(tuple(map(core.fr,c)) for c in k["retained_even"])
    i=q.index(2); qr=q[i:]+q[:i]
    pairs=[tuple(map(core.fr,p)) for p in m if all(ordinary(core.fr(v)) for v in p)]
    need(len(pairs)==1,"source does not have exactly one all-ordinary matching pair")
    pair=pairs[0]
    x,y=(pair,tuple(reversed(pair)))[endpoint_order]
    need(core.F(qr[-1],x) and core.F(y,qr[1]),
         "root-2 splice attachment is not F-legal")
    need(core.F(2,qr[1]) and core.F(2,qr[-1]),
         "root 2 is not F-adjacent to the original Q neighbours")
    cycle=qr[1:]+(x,y)
    directed=cycle if direction==0 else tuple(reversed(cycle))
    need(all(core.F(directed[j],directed[(j+1)%len(directed)])
             for j in range(len(directed))),
         "new directed even cycle is not F-legal")
    residual=[list(p) for p in m if core.pairkey(p)!=core.pairkey(pair)]
    target={"root":2,"odd_cycles":[list(c) for c in SAT],
            "even_cycles":[list(c) for c in e]+[list(directed)],
            "matching":residual}
    return target
def ledger(slots):
    H=sum((x["beta"]/x["W"] for x in slots if x["qualified"]),Q(0))
    S0=sum((x["beta"] for x in slots if not x["legal"]),Q(0))
    SK=sum((x["beta"] for x in slots if x["legal"] and not x["qualified"]),Q(0))
    SW=sum((x["beta"]*(1-1/x["W"]) for x in slots if x["qualified"]),Q(0))
    need(sum((x["beta"] for x in slots),Q(0))==1 and H+S0+SK+SW==1,
         "inverse-column exact partition failed")
    return H,S0,SK,SW
def validate_two_source_members(ids, expected):
    need(len(ids)==len(set(ids)),"duplicate source-to-target association")
    need(len(ids)==2 and set(ids)==set(expected),
         "target must have exactly two reverse-orientation sources")
def validate_target_key(actual, expected):
    need(actual==expected,"wrong complete directed physical target")
def validate_direction(actual, expected):
    need(actual==expected,"wrong inverse direction receipt")
def validate_ledger(actual, expected):
    need(actual==expected,"receiver inverse-column exact ledger mismatch")
def validate_pi(pis):
    need(sum(pis,Q(0))==1,"source outgoing pi does not sum to one")
def ordinary_atoms(value, out=None):
    if out is None: out=set()
    if isinstance(value,dict):
        for v in value.values(): ordinary_atoms(v,out)
    elif isinstance(value,list):
        if len(value)==2 and value[0]=="o" and isinstance(value[1],int):
            out.add(("o",value[1]))
        else:
            for v in value: ordinary_atoms(v,out)
    return out

def f_connected(full_input):
    # Build the complete finite vertex universe from the sealed input, then
    # instantiate every F-edge using the same primitive used by the checker.
    vertices=set(range(12))
    for cycle in SAT: vertices.update(cycle)
    vertices.update(ordinary_atoms(full_input))
    ordered=sorted(vertices,key=core.atom)
    adj={v:set() for v in ordered}
    for i,a in enumerate(ordered):
        for b in ordered[i+1:]:
            if core.F(a,b):
                adj[a].add(b); adj[b].add(a)
    components=[]; unseen=set(ordered)
    while unseen:
        start=min(unseen,key=core.atom)
        stack=[start]; component=set()
        while stack:
            v=stack.pop()
            if v in component: continue
            component.add(v); unseen.discard(v)
            stack.extend(adj[v]-component)
        components.append(component)
    return {
        "connected":len(components)==1,
        "vertex_count":len(vertices),
        "edge_count":sum(map(len,adj.values()))//2,
        "component_sizes":sorted((len(x) for x in components),reverse=True),
        "components":[[core.serialize(v) for v in sorted(x,key=core.atom)]
                     for x in components],
    }

def main(input_path, output_path):
    raw=Path(input_path).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==FIXED_SHA,"sealed fixed-point SHA mismatch")
    d=json.loads(raw)
    zrows=d["zero_ordinary_root_long_rows"]["rows"]
    need(len(zrows)==720 and d["zero_ordinary_root_long_rows"]["count"]==720,
         "zero-root source cardinality mismatch")
    sources={x["source_id"]:x for x in d["source_rows"]}
    source_by_directed={}
    for row in d["source_rows"]:
        k=row["source_key"]
        ident=source_directed_key(tuple(map(core.fr,k["Q"])),
            tuple(tuple(map(core.fr,p)) for p in k["matching"]),
            tuple(tuple(map(core.fr,c)) for c in k["retained_even"]))
        need(ident not in source_by_directed,"duplicate directed source key")
        source_by_directed[ident]=row["source_id"]
    pool_keys={core.physical_key(x["pool_key"]) for x in d["pool_keys"]}
    receiver_keys={core.physical_key(x["receiver_key"]) for x in d["receiver_columns"]}
    actual_edge_receivers={core.physical_key(x["receiver_key"]) for x in d["actual_recovery_edges"]}
    need(len(pool_keys)==1440 and len(receiver_keys)==21600,
         "sealed pool/receiver cardinality mismatch")

    undirected=defaultdict(list); pattern_counts=Counter()
    pattern_examples={}; q_edge_checks=0
    forward_core=(10,1,2,3,4,5,6,11)
    reverse_core=(10,11,6,5,4,3,2,1)
    for zr in zrows:
        sid=zr["source_id"]; row=sources[sid]; k=row["source_key"]
        q=tuple(map(core.fr,k["Q"]))
        m=tuple(tuple(map(core.fr,p)) for p in k["matching"])
        e=tuple(tuple(map(core.fr,c)) for c in k["retained_even"])
        need(len(q)==13 and 2 in q,"zero-root Q length/root-2 mismatch")
        core_subsequence=tuple(v for v in q if isinstance(v,int))
        need(core_subsequence in (forward_core,reverse_core),
             f"core subsequence mismatch source_id={sid} subsequence={core_subsequence!r}")
        q_edges=[(q[i],q[(i+1)%len(q)]) for i in range(len(q))]
        need(all(core.F(a,b) for a,b in q_edges),
             "source Q is not an F-cycle")
        q_edge_checks+=len(q_edges)
        need(sum(ordinary(v) for v in q)==5,"Q must contain five ordinary vertices")
        need(not any(ordinary(q[i]) and ordinary(q[i-1]) and
                     ordinary(q[(i+1)%13]) for i in range(13)),
             "source unexpectedly has an ordinary root")
        p=pattern(q); pattern_counts[p]+=1
        pattern_examples.setdefault(p,tuple(q))
        oo=[p0 for p0 in m if all(ordinary(core.fr(v)) for v in p0)]
        cc=[core.pairkey(p0) for p0 in m
            if all(isinstance(core.fr(v),int) for v in p0)]
        need(len(oo)==1 and len(cc)==2,"matching type is not OO + CC + CC")
        need(set(cc)=={(0,8),(7,9)},"fixed core matching pairs changed")
        need(not (set(oo[0]) & set(q)),"borrowed ordinary pair intersects Q")
        need(len(e)==1 and len(e[0])==4,"retained even skeleton is not the actual C4")
        st=core.stats(q,m,e)
        need(st["D"]==86 and st["K"]==Q(51,47) and st["W"]==Q(129,94)
             and st["beta"]==Q(3,188) and st["f"]==Q(1,86),
             "zero-root R21 arithmetic signature mismatch")
        # Reuse the already independently verified §47 source-pool/source-loss certificate;
        # do not rerun the finite #55.4 association audit here.
        need(Q(row["source_loss"])==Q(2,43) and row["P_s_count"]==4
             and zr["actual_recovery_edges"]==0,
             "inherited §47 source-loss receipt mismatch")
        i=q.index(2)
        need(core.F(2,q[(i-1)%13]) and core.F(2,q[(i+1)%13]),
             "root 2 is not F-adjacent to this source's Q neighbours")
        undirected[source_unoriented_key(q,m,e)].append(row)
    template_patterns=sorted(pattern_counts,key=repr)
    need(len(template_patterns)==2 and
         all(pattern_counts[p]==360 for p in template_patterns),
         "raw Q rows do not yield exactly two 360-row directed word classes")
    need(len(undirected)==360 and all(len(v)==2 for v in undirected.values()),
         "720 directed rows do not form 360 reverse pairs")

    pair_outputs={}
    for _,members in undirected.items():
        a,b=members
        qa=tuple(map(core.fr,a["source_key"]["Q"]))
        qb=tuple(map(core.fr,b["source_key"]["Q"]))
        ma=tuple(tuple(map(core.fr,p)) for p in a["source_key"]["matching"])
        mb=tuple(tuple(map(core.fr,p)) for p in b["source_key"]["matching"])
        ea=tuple(tuple(map(core.fr,c)) for c in a["source_key"]["retained_even"])
        eb=tuple(tuple(map(core.fr,c)) for c in b["source_key"]["retained_even"])
        need(core.cycle_key(qa)==core.cycle_key(tuple(reversed(qb))),
             "paired Q orientations are not exact reversals modulo rotation")
        need(core.matching_key(ma)==core.matching_key(mb) and
             core.family_key(ea)==core.family_key(eb),
             "reverse pair changes matching or retained even skeleton")
        need({pattern(qa),pattern(qb)}==set(template_patterns),
             "each reverse pair must contain one of each data-derived directed word class")
        pair=tuple(sorted((a["source_id"],b["source_id"])))
        out_sets=[]
        for row in (a,b):
            outs=[core.physical_key(target_from_source(row,eo,di))
                  for eo in (0,1) for di in (0,1)]
            need(len(set(outs))==4,"a source's four directed outputs are not distinct")
            out_sets.append(set(outs))
        need(out_sets[0]==out_sets[1],
             "opposite Q orientations do not generate the same four physical targets")
        pair_outputs[pair]=out_sets[0]

    target_groups=defaultdict(list); target_payload={}
    for pair,keys in pair_outputs.items():
        for key in keys:
            target_groups[key].append(pair)
            if key not in target_payload:
                row=sources[pair[0]]
                target_payload[key]=next(
                    target_from_source(row,eo,di)
                    for eo in (0,1) for di in (0,1)
                    if core.physical_key(target_from_source(row,eo,di))==key)
    need(len(target_groups)==1440 and all(len(v)==1 for v in target_groups.values()),
         "different undirected source classes collide at one full physical target")

    ledger_hist=Counter(); target_rows=[]; total_restore=Q(0)
    for key,classes in target_groups.items():
        pair=classes[0]; t=target_payload[key]
        need(key not in pool_keys and key not in receiver_keys and
             key not in actual_edge_receivers,
             "candidate target collides with active pool, existing receiver, or actual edge")
        endpoints={v for p0 in t["matching"] for v in p0}
        need(endpoints=={0,8,7,9} and all(not core.F(2,v) for v in endpoints),
             "zero-domino inverse is not excluded at root 2")
        slots=core.inverse_slots(t)
        need(len(slots)==36,"candidate receiver must have 36 formal inverse slots")
        qualified=[x for x in slots if x["qualified"]]
        short=[x for x in qualified if x["component_index"]==0]
        long=[x for x in qualified if x["component_index"]==1]
        need(len(qualified)==10 and len(short)==8 and len(long)==2,
             "inverse spectrum is not 8 qualified C4 slots plus 2 qualified long slots")
        need(all(len(x["Q"])==3 and x["Q"][0]==2 for x in short),
             "short qualified inverses are not root-2 triangles")
        need(2 not in R25_SIGNATURE_ROOTS,
             "short inverse unexpectedly lies on an original R25 support")
        long_ids=[]
        for x in long:
            ident=source_directed_key(x["Q"],x["M"],x["E"])
            sid=source_by_directed.get(ident)
            need(sid in pair,"qualified long inverse is not one of the exact reverse-pair source keys")
            long_ids.append(sid)
            need(x["D"]==86 and x["K"]==Q(51,47) and x["W"]==Q(129,94)
                 and x["beta"]==Q(3,188) and x["f"]==Q(1,86),
                 "qualified long inverse arithmetic mismatch")
        need(set(long_ids)==set(pair) and len(long_ids)==2,
             "target's only qualified long inverses are not its two paired sources")
        long_slots=[x for x in slots if x["component_index"]==1]
        need(len(long_slots)==28 and sum(x["qualified"] for x in long_slots)==2,
             "an additional long-cycle inverse passed the original legality/K/W gate")
        H=sum((x["beta"]/x["W"] for x in slots if x["qualified"]),Q(0))
        S0=sum((x["beta"] for x in slots if not x["legal"]),Q(0))
        SK=sum((x["beta"] for x in slots if x["legal"] and not x["qualified"]),Q(0))
        SW=sum((x["beta"]*(1-1/x["W"]) for x in slots if x["qualified"]),Q(0))
        need(sum((x["beta"] for x in slots),Q(0))==1 and H+S0+SK+SW==1,
             "receiver inverse-column exact partition failed")
        expected=(Q(91,215),Q(12,47),Q(15,94),Q(3271,20210))
        need((H,S0,SK,SW)==expected,
             "receiver inverse-column ledger differs from exact root-2 template")
        demand=sum((Q(sources[sid]["source_loss"])/4 for sid in pair),Q(0))
        need(demand==Q(1,43) and demand<SW,
             "paired incoming flow exceeds receiver SW")
        need(SW-demand==Q(2801,20210),
             "remaining receiver SW margin mismatch")
        total_restore+=demand
        target_rows.append({"receiver_key":core.physical_json(key),
          "receiver_sha256":hashlib.sha256(json.dumps(core.physical_json(key),
             sort_keys=True,separators=(",",":")).encode()).hexdigest(),
          "source_ids":list(pair),"pi_each":"1/4","incoming_candidate":"1/43",
          "existing_actual_Delta":"0","H":str(H),"S0":str(S0),"SK":str(SK),
          "SW":str(SW),"remaining_SW":"2801/20210","formal_inverse_slots":36,
          "qualified_inverse_slots":10,"qualified_short_slots":8,"qualified_long_slots":2})
        ledger_hist[(H,S0,SK,SW)]+=1
    need(ledger_hist=={(Q(91,215),Q(12,47),Q(15,94),Q(3271,20210)):1440},
         "not all 1,440 columns have the same exact capacity ledger")

    # Count and validate odd cycles from every complete generated physical target.
    odd_cycle_hist=Counter()
    odd_cycle_edge_checks=0
    for target in target_payload.values():
        odd_cycles=target["odd_cycles"]
        for cycle in odd_cycles:
            need(len(cycle)>=3 and len(cycle)%2==1,
                 "generated target contains a non-odd cycle in odd_cycles")
            for j in range(len(cycle)):
                need(core.F(core.fr(cycle[j]),core.fr(cycle[(j+1)%len(cycle)])),
                     "generated target contains an odd-cycle edge outside F")
                odd_cycle_edge_checks+=1
        odd_cycle_hist[len(odd_cycles)]+=1

    # Each source splits its complete withdrawal equally over its four distinct outputs.
    def source_outgoing_pi(source_row):
        roots=source_row["selected_positive_roots"]
        pool_ids=source_row["P_s_pool_ids"]
        need(len(pool_ids)==4, "source must have four recorded outgoing pool ids")
        # Each stored per_direction_weight is one orientation's mass.
        # The paired reverse orientation contributes the same mass; distribute
        # that source-derived total over the four actual P_s pool destinations.
        total_mass=2*sum((Q(x["per_direction_weight"]) for x in roots),Q(0))
        need(total_mass==1,
             "paired selected-root direction weights do not sum to one")
        edge_weight=total_mass/len(pool_ids)
        return [edge_weight for _ in pool_ids]

    for sid in source_rows_ids if False else []: pass
    for sid in [r["source_id"] for r in zrows]:
        need(Q(sources[sid]["source_loss"])==Q(2,43),"source loss changed")
        validate_pi(source_outgoing_pi(sources[sid]))
    total_withdrawal=sum((Q(sources[r["source_id"]]["source_loss"]) for r in zrows),Q(0))
    need(total_withdrawal==Q(1440,43) and total_restore==Q(1440,43)
         and total_withdrawal-total_restore==0,
         "720-row withdrawal/restoration conservation mismatch")

    # Two representative inverse profiles, one for each directed Q word template.
    profiles={}
    for wanted,name in ((template_patterns[0],"A"),(template_patterns[1],"B")):
        zr=next(x for x in zrows if pattern(tuple(map(core.fr,
              sources[x["source_id"]]["source_key"]["Q"])))==wanted)
        row=sources[zr["source_id"]]
        t=target_from_source(row,0,0)
        slots=core.inverse_slots(t)
        long_profile=[]
        for j in range(14):
            a=next(x for x in slots if x["component_index"]==1 and
                   x["block_index"]==j and x["direction"]==0)
            b=next(x for x in slots if x["component_index"]==1 and
                   x["block_index"]==j and x["direction"]==1)
            need((a["legal"],a["D"],a["K"],a["W"],a["qualified"])==
                 (b["legal"],b["D"],b["K"],b["W"],b["qualified"]),
                 "inverse directions disagree on template block gate")
            long_profile.append({"block_index":j,"block":core.serialize(a["block"]),
              "root_legal":a["legal"],"D":a["D"],"K":str(a["K"]),
              "W":str(a["W"]),"qualified_both_directions":a["qualified"]})
        short_profile=[]
        for j in range(4):
            a=next(x for x in slots if x["component_index"]==0 and
                   x["block_index"]==j and x["direction"]==0)
            b=next(x for x in slots if x["component_index"]==0 and
                   x["block_index"]==j and x["direction"]==1)
            need(a["qualified"] and b["qualified"] and len(a["Q"])==3,
                 "C4 short inverse profile mismatch")
            short_profile.append({"block_index":j,"D":a["D"],"K":str(a["K"]),
                                  "W":str(a["W"]),"qualified_both_directions":True})
        need(sum(x["qualified_both_directions"] for x in long_profile)==1 and
             long_profile[12]["qualified_both_directions"],
             "inserted pair is not the unique qualified long inverse block")
        profiles[name]={"representative_source_id":row["source_id"],
                        "short_C4_inverse_slots":short_profile,
                        "long_cycle_inverse_blocks":long_profile}

    # One data-driven validation entry is used for the positive certificate and
    # every mutation. The fixture is assembled from the sealed source rows and
    # generated target, never from hand-written expected values.
    import copy

    def validate_case(case):
        # All positive and mutated records enter through this exact function.
        validate_two_source_members(case["source_ids"], case["expected_source_ids"])
        actual_key=core.physical_key(case["target"])
        validate_target_key(actual_key, case["expected_target_key"])
        validate_direction(case["direction"], case["expected_direction"])
        validate_ledger(tuple(case["ledger"]), tuple(case["expected_ledger"]))
        validate_pi(list(case["outgoing_pi"]))
        need(len(case["outgoing_pi"])==4,
             "source outgoing pi must have four pool-aligned weights")
        return True

    first_pair=next(iter(pair_outputs))
    first_key=next(iter(pair_outputs[first_pair]))
    representative_source=sources[first_pair[0]]
    representative_target=target_payload[first_key]
    representative_slots=core.inverse_slots(representative_target)
    positive_ledger=(
        sum((x["beta"]/x["W"] for x in representative_slots if x["qualified"]),Q(0)),
        sum((x["beta"] for x in representative_slots if not x["legal"]),Q(0)),
        sum((x["beta"] for x in representative_slots if x["legal"] and not x["qualified"]),Q(0)),
        sum((x["beta"]*(1-1/x["W"]) for x in representative_slots if x["qualified"]),Q(0)),
    )
    positive_pi=source_outgoing_pi(representative_source)
    positive_case={
        "source_ids":list(first_pair),
        "expected_source_ids":list(first_pair),
        "target":copy.deepcopy(representative_target),
        "expected_target_key":first_key,
        "direction":representative_slots[0]["direction"],
        "expected_direction":representative_slots[0]["direction"],
        "ledger":list(positive_ledger),
        "expected_ledger":positive_ledger,
        "outgoing_pi":list(positive_pi),
    }
    validate_case(positive_case)

    mutations={
        "missing_source":lambda c:c["source_ids"].pop(),
        "duplicate_source":lambda c:c["source_ids"].append(c["source_ids"][0]),
        "wrong_root":lambda c:c["target"].__setitem__("root",3),
        "wrong_orientation":lambda c:c["target"]["even_cycles"][-1].reverse(),
        "wrong_inverse_direction":lambda c:c.__setitem__("direction",1),
        "wrong_SW":lambda c:c["ledger"].__setitem__(3,c["ledger"][3]+Q(1,1763)),
        "wrong_source_pi":lambda c:c["outgoing_pi"].__setitem__(0,c["outgoing_pi"][0]+Q(1,100)),
    }
    mutation_reasons={
        "missing_source":"exactly two reverse-orientation sources",
        "duplicate_source":"duplicate source-to-target association",
        "wrong_root":"wrong complete directed physical target",
        "wrong_orientation":"wrong complete directed physical target",
        "wrong_inverse_direction":"wrong inverse direction receipt",
        "wrong_SW":"receiver inverse-column exact ledger mismatch",
        "wrong_source_pi":"source outgoing pi does not sum to one",
    }
    mutation_results={}
    for name,mutate in mutations.items():
        candidate=copy.deepcopy(positive_case)
        mutate(candidate)
        try:
            validate_case(candidate)
        except Reject as ex:
            reason=str(ex)
            need(mutation_reasons[name] in reason,
                 f"{name} rejected for wrong reason: {reason!r}")
            mutation_results[name]={"rejected":True,"reason":reason}
        else:
            raise Reject(f"{name} mutation unexpectedly accepted")
    need(len(mutation_results)==7 and all(x["rejected"] for x in mutation_results.values()),
         "not all seven real-input mutations were rejected")

    report={"fixed_point_sha256":FIXED_SHA,
      "scope":"all 720 sealed zero-ordinary-root long sources; 360 undirected source classes; root-2 core splice; all 1,440 candidate receiver columns",
      "structural_classification":{
        "Q_templates_derived_from_raw_rows":{
          "A":{"pattern":[list(x) if isinstance(x,tuple) else x for x in wanted]
               if False else list(template_patterns[0]),
               "representative_directed_Q":[core.serialize(v) for v in pattern_examples[template_patterns[0]]],
               "source_rows":pattern_counts[template_patterns[0]]},
          "B":{"pattern":list(template_patterns[1]),
               "representative_directed_Q":[core.serialize(v) for v in pattern_examples[template_patterns[1]]],
               "source_rows":pattern_counts[template_patterns[1]]}},
        "raw_Q_directed_edge_checks":{"rows":len(zrows),"cyclic_F_edges_checked":q_edge_checks},
        "common_core_cycle":list(CORE_ORDER),"matching_type":"one disjoint ordinary pair plus core pairs {0,8},{7,9}",
        "undirected_source_classes":360,"orientations_per_class":2,"selected_root":2,
        "reverse_pair_check":"all 360 pairs have identical matching/E and Q reversed modulo rotation",
        "inverse_uniqueness":"for both templates, only the inserted ordinary block passes the long-cycle root-closure and original K/W gates; the eight C4 inverse slots are qualified but have Q length 3 and root 2, outside every R25 support",
        "template_inverse_profiles":profiles},
      "flow":{"source_rows":720,"undirected_pairs":360,"receiver_columns":1440,
        "directed_source_to_receiver_edges":2880,"outputs_per_source":4,"pi_per_edge":"1/4",
        "source_loss_each":"2/43","incoming_per_receiver":"1/43",
        "total_source_withdrawal":str(total_withdrawal),"total_candidate_restoration":str(total_restore),
        "residual":str(total_withdrawal-total_restore)},
      "receiver_column":{"formal_inverse_slots":36,"qualified_slots":10,
        "qualified_short_slots":8,"qualified_long_slots":2,"H":"91/215","S0":"12/47",
        "SK":"15/94","SW":"3271/20210","candidate_incoming":"1/43",
        "remaining_SW":"2801/20210","existing_actual_Delta":"0",
        "all_1440_columns_same_ledger":True},
      "zero_domino_exclusion":{"matching_endpoints":[0,8,7,9],
        "F_root2_to_each_matching_endpoint":[core.F(2,v) for v in (0,8,7,9)],
        "conclusion":"root 2 has no F-neighbour among the four matching endpoints, so they cannot form the zero-domino induced odd cycle"},
      "actual_target_structure":{
        "odd_cycle_count_histogram":{str(k):v for k,v in sorted(odd_cycle_hist.items())},
        "odd_cycle_edge_checks":odd_cycle_edge_checks,
        "full_F_graph_connectivity":f_connected(d)},
      "other_operation_spectrum_exclusion":{
        "status":"UNVERIFIED",
        "reason":"No executable enumeration of the old S/C/P and modern A/P/B operation families and their complete outputs is included in this checker."},
      "negative_controls":mutation_results,
      "targets":target_rows,
      "open_scope":"This finite certificate restores the sealed 720-row class on 1,440 new columns. The full 21,600 receiver SW/actual-edge ledger outside these columns and the arbitrary-n theorem remain OPEN."}
    Path(output_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="targets"},sort_keys=True))

if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("usage: audit_r62_zero_root_pairing.py fixed-point.json report.json")
    try: main(sys.argv[1],sys.argv[2])
    except Reject as ex:
        print("R62_ZERO_ROOT_PAIRING_REJECT: "+str(ex),file=sys.stderr); sys.exit(1)
