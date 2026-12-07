#!/usr/bin/env python3
"""Independent backward intersection verifier using the R21 verifier's own inverse implementation."""
import hashlib,json,sys,importlib.util
from fractions import Fraction as Q
from pathlib import Path
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
R21_SHA="73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02"
INDEPENDENT_R21="research/round62_one_column/verify_r62_zero_root_r21_repair.py"
def load_r21():
    spec=importlib.util.spec_from_file_location("independent_r21_verifier",INDEPENDENT_R21)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def reject(msg):
    # Keep a stable, specific rejection reason for mutation tests; include
    # tuple diagnostics without raising a secondary TypeError.
    if isinstance(msg,tuple) and msg and isinstance(msg[0],str):
        detail=msg[0]+(": "+repr(msg[1:]) if len(msg)>1 else "")
    else:
        detail=str(msg)
    raise SystemExit("BACKWARD_INTERSECTION_REJECT: "+detail)
def thaw(x):return [thaw(y) for y in x] if isinstance(x,tuple) else x
def main(fixed_path,r21_path,audit_path):
    fb=Path(fixed_path).read_bytes();rb=Path(r21_path).read_bytes()
    if hashlib.sha256(fb).hexdigest()!=FIXED_SHA:reject("fixed point SHA")
    if hashlib.sha256(rb).hexdigest()!=R21_SHA:reject("accepted R21 SHA")
    fixed=json.loads(fb);r21=json.loads(rb);audit=json.loads(Path(audit_path).read_text());m=load_r21()
    sealed=fixed["zero_ordinary_root_long_rows"]["rows"]
    if len(sealed)!=720:reject("sealed zero-root source universe is not 720")
    source_map={};row_by_id={}
    for row in sealed:
        sid=row["source_id"];row_by_id[sid]=row;src=row["source_key"]
        q=tuple(map(m.fr,src["Q"]));M=tuple(tuple(map(m.fr,p)) for p in src["matching"])
        E=tuple(tuple(map(m.fr,c)) for c in src["retained_even"])
        key=m.sk((q,)+m.SAT,M,E)
        if key in source_map:reject("duplicate full source key in sealed zero-root set")
        source_map[key]=sid
    if len(source_map)!=720:reject("full source key map cardinality")
    active={m.pk(p["pool_key"]):p for p in fixed["pool_keys"]}
    cache={};expected_receivers=[]
    for idx in (76,77):
        rrow=r21["receiver_columns"][idx];target=rrow["target_key"]
        slots=m.inverses(target,cache)
        selected=[z for z in slots if z["legal"] and z["selected"]]
        hits=[]
        for z in selected:
            sid=source_map.get(z["source"])
            if sid is None:continue
            srcrow=row_by_id[sid];src=srcrow["source_key"]
            q=tuple(map(m.fr,src["Q"]));M=tuple(tuple(map(m.fr,p)) for p in src["matching"])
            E=tuple(tuple(map(m.fr,c)) for c in src["retained_even"]);odd=(q,)+m.SAT
            forward=[]
            for ci,C in enumerate(odd):
                for pos in range(len(C)):
                    for pair in M:forward.extend(m.emit(odd,ci,pos,M,E,pair))
            target_id=m.pk(target);replay=[w for k,t,w in forward if k==target_id]
            if len(replay)!=1:reject(("source forward replay not unique",sid,idx,len(replay)))
            pool_hits=[k for k,t,w in forward if k in active]
            exit_hits=[k for k,t,w in forward if k not in active]
            if len(forward)!=86 or len(set(k for k,t,w in forward))!=86 or len(pool_hits)!=4 or len(exit_hits)!=82:
                reject(("source forward edge partition",sid))
            pool_ids=sorted(active[k]["pool_id"] for k in pool_hits)
            K,W,channels=m.metrics(odd,M,E);f=channels[0][5]/W
            if (K,W,f)!=(Q(51,47),Q(129,94),Q(1,86)):reject(("source exact R21 metrics",sid))
            if Q(srcrow["source_loss"])!=Q(2,43) or Q(srcrow["f_s"])!=f:reject(("source loss/f_s",sid))
            witness=replay[0]
            hits.append({"source_id":sid,"complete_source_key":m.source_json(odd,M,E),
              "source_loss":srcrow["source_loss"],"external_exit_count":len(exit_hits),
              "per_exit_increment":str(Q(srcrow["source_loss"])/len(exit_hits)),
              "P_s_pool_ids":pool_ids,"K_k":str(K),"W_s":str(W),"f_s":str(f),
              "inverse_slot":{"component_index":z["slot"][0],"even_length":z["slot"][1],
                "block_index":z["slot"][2],"direction":z["slot"][3],
                "block":thaw(z["slot"][4]),"endpoint_legal":z["legal"],
                "selected":z["selected"],"K_k":str(z["K"]),"W_s":str(z["W"]),
                "f_st":str(z["f"])},
              "forward_replay":{"count":1,"operation":witness}})
        if len(slots)!=36 or len(selected)!=14:reject(("formal/selected inverse slots",idx,len(slots),len(selected)))
        if sorted(x["source_id"] for x in hits)!=[3240,3264,4302,4806]:
            reject(("full sealed source intersection",idx,[x["source_id"] for x in hits]))
        expected_receivers.append({"receiver_index":idx,"target_key":m.key_json(m.pk(target)),
          "formal_inverse_slots":len(slots),"selected_legal_inverse_slots":len(selected),
          "sealed_zero_root_source_intersection":hits})
    if audit.get("schema")!="r62-receiver-backward-zero-root-intersection-v1":reject("audit schema")
    if audit.get("sealed_zero_root_source_count")!=720:reject("audit source universe")
    if audit.get("intersection_source_ids")!=[3240,3264,4302,4806]:reject("audit intersection source IDs")
    # Strict semantic comparison of every matched source, slot and forward witness.
    for exp,got in zip(expected_receivers,audit["receiver_columns"]):
        if exp["receiver_index"]!=got["receiver_index"] or exp["target_key"]!=got["target_key"]:
            reject("receiver physical target mismatch")
        if exp["formal_inverse_slots"]!=got["formal_inverse_slots"] or exp["selected_legal_inverse_slots"]!=got["selected_legal_inverse_slots"]:
            reject("receiver inverse slot count mismatch")
        if len(exp["sealed_zero_root_source_intersection"])!=len(got["sealed_zero_root_source_intersection"]):
            reject("intersection source count mismatch")
        for a,b in zip(exp["sealed_zero_root_source_intersection"],got["sealed_zero_root_source_intersection"]):
            for field in ("source_id","complete_source_key","source_loss","external_exit_count","per_exit_increment",
                          "P_s_pool_ids","K_k","W_s","f_s","inverse_slot"):
                if a[field]!=b[field]:reject(("source/slot field mismatch",field,a["source_id"]))
            if a["forward_replay"]["count"]!=b["forward_replay"]["count"]:reject("forward replay count mismatch")
            aw=a["forward_replay"]["operation"];bw=b["forward_replay"]["operation"]
            # Producer's original operation names cycle_index; verifier names odd_cycle_index.
            mapping={"odd_cycle_index":"cycle_index","root_position":"root_position","root":"root",
              "matching_index":"matching_index","borrowed_pair":"borrowed_pair","endpoint_order":"endpoint_order",
              "directed_output":"directed_output","directed_even":"directed_even"}
            for vf,pf in mapping.items():
                # aw is the independently reconstructed verifier witness
                # (odd_cycle_index, directed_even); bw is the producer's
                # stored witness (cycle_index, directed_even). Compare in
                # verifier->producer direction, not with the keys reversed.
                left=thaw(aw[vf])
                right=thaw(bw[pf])
                if vf=="directed_even" and left!=right:
                    # Directed cycles may choose different starting vertices.
                    # Canonicalize cyclic rotations only; m.rot never reverses.
                    left=thaw(m.rot(tuple(map(m.fr,left))))
                    right=thaw(m.rot(tuple(map(m.fr,right))))
                if left!=right:
                    reject(("forward operation witness mismatch",a["source_id"],vf,
                            {"verifier":left,"producer":right}))
    # Every source row has 82 unique external exits and 4 fully occupied P_s pools.
    source_pool_sets={}
    for hit in expected_receivers[0]["sealed_zero_root_source_intersection"]:
        source_pool_sets[hit["source_id"]]=hit["P_s_pool_ids"]
    if source_pool_sets[3240]!=source_pool_sets[4302] or source_pool_sets[3264]!=source_pool_sets[4806]:
        reject("paired P_s pool sets are not identical")
    if set(source_pool_sets[3240]) & set(source_pool_sets[3264]):reject("two P_s pool families overlap")
    # Aggregate every sealed inverse incidence at the eight P_s pools. The
    # sum is checked against H_t, not incorrectly charged a second time to S_W.
    pools=[]
    for pid in sorted(set().union(*(set(v) for v in source_pool_sets.values()))):
        p=next(z for z in fixed["pool_keys"] if z["pool_id"]==pid)
        inc=[z for z in fixed["pool_inverse_incidences"] if z["pool_id"]==pid]
        total=sum((Q(z["inverse_slot"]["f_s"]) for z in inc),Q(0))
        if len(inc)!=16 or len({z["source_id"] for z in inc})!=16 or total!=Q(p["H_t"]):
            reject(("pool incidence/H_t identity",pid,len(inc),str(total),p["H_t"]))
        if not all(z["inverse_slot"]["endpoint_legal"] and z["inverse_slot"]["K_W_qualified"] for z in inc):
            reject(("unqualified pool incidence",pid))
        target_rows=[z for z in inc if z["source_id"] in (3240,3264,4302,4806)]
        if len(target_rows)!=2 or any(Q(z["inverse_slot"]["f_s"])!=Q(1,86) for z in target_rows):
            reject(("two matching source incidences at shared P_s pool",pid))
        if Q(p["H_t"])+Q(p["S0"])+Q(p["SK"])+Q(p["SW"])!=1:
            reject(("pool capacity identity",pid))
        pools.append({"pool_id":pid,"H_t":p["H_t"],"S0":p["S0"],"SK":p["SK"],"SW":p["SW"],
          "incidence_count":len(inc),"sum_f_s":str(total),"source_ids":sorted(z["source_id"] for z in inc)})
    saved_pool_records=audit["pool_aggregation"]["pool_records"]
    if len(saved_pool_records)!=8:reject("pool aggregate record count")
    for computed in pools:
        saved=next((z for z in saved_pool_records if z["pool_id"]==computed["pool_id"]),None)
        if saved is None:reject(("pool aggregate ID missing",computed["pool_id"]))
        field_pairs=(("H_t","H_t"),("S0","S0"),("SK","SK"),("SW","SW"),
                     ("incidence_count","incidence_count"),
                     ("incidence_source_ids","source_ids"))
        for saved_field,computed_field in field_pairs:
            if saved[saved_field]!=computed[computed_field]:
                reject(("pool aggregate field mismatch",computed["pool_id"],saved_field))
        if saved["sum_inverse_f_s"]!=computed["sum_f_s"]:
            reject(("pool inverse mass sum mismatch",computed["pool_id"]))
    expected_sets={str(k):v for k,v in source_pool_sets.items()}
    if audit["pool_aggregation"]["source_P_s_sets"]!=expected_sets:
        reject("source P_s pool-set mapping mismatch")
    if audit["pool_aggregation"]["pool_ids"]!=sorted(set().union(*(set(v) for v in source_pool_sets.values()))):
        reject("pool aggregation key set mismatch")
    # Shared receiver aggregate: four distinct source rows, not just 3264.
    for idx,exp in zip((76,77),expected_receivers):
        col=r21["receiver_columns"][idx]["column"]
        old=Q(col["existing_Delta_component"]);r52=Q(r21["receiver_columns"][idx]["R52_long_operation_audit"]["rigorous_R52_Delta_upper_using_rho_le_1"])
        increments=sum((Q(h["per_exit_increment"]) for h in exp["sealed_zero_root_source_intersection"]),Q(0))
        if increments!=Q(4,1763) or old!=0 or r52!=0:reject(("shared receiver aggregate",idx))
        sw=Q(col["SW"]);sw_remaining=sw-increments-r52
        component_remaining=1-Q(col["H"])-old-increments-r52
        if sw_remaining<=0 or component_remaining<=0:reject(("shared receiver capacity",idx))
        saved=next(z for z in audit["receiver_columns"] if z["receiver_index"]==idx)
        if (Q(saved["aggregate_R50_increment"])!=increments or
            Q(saved["SW"])!=sw or Q(saved["SW_remaining_after_four_sources"])!=sw_remaining or
            Q(saved["component_remaining"])!=component_remaining or
            Q(saved["old_Delta"])!=old or Q(saved["R52_upper"])!=r52):
            reject(("saved same-key capacity ledger mismatch",idx))
    print(json.dumps({"independent_backward_intersection_accept":True,
      "sealed_zero_root_sources_checked":720,"receivers":[76,77],
      "formal_slots_per_receiver":36,"selected_legal_slots_per_receiver":14,
      "matching_source_ids":[3240,3264,4302,4806],
      "pool_ids_checked":8,"pool_inverse_incidence_records_checked":128,
      "pool_incidence_sum_equals_H_t":True,
      "aggregate_per_receiver":"4/1763"},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("usage: verify.py fixedpoint.json r21.json backward-audit.json")
    main(*sys.argv[1:])
