#!/usr/bin/env python3
"""Reverse two accepted receiver columns against all 720 sealed zero-root sources."""
import hashlib,json,sys,importlib.util
from fractions import Fraction as Q
from pathlib import Path
ORIGINAL="research/round62_one_column/audit_r62_zero_root_r21_repair.py"
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
R21_SHA="73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02"
def load_original():
    spec=importlib.util.spec_from_file_location("r21_original",ORIGINAL)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def ser(x):
    return [ser(y) for y in x] if isinstance(x,tuple) else x
def main(fixed_path,r21_path,out_path):
    fb=Path(fixed_path).read_bytes();rb=Path(r21_path).read_bytes()
    if hashlib.sha256(fb).hexdigest()!=FIXED_SHA:raise SystemExit("fixed point SHA mismatch")
    if hashlib.sha256(rb).hexdigest()!=R21_SHA:raise SystemExit("accepted R21 SHA mismatch")
    fixed=json.loads(fb);r21=json.loads(rb);m=load_original()
    rows=fixed["zero_ordinary_root_long_rows"]["rows"]
    if len(rows)!=720:raise AssertionError(("sealed zero-root source universe",len(rows)))
    source_map={}
    row_by_id={}
    for row in rows:
        sid=row["source_id"];row_by_id[sid]=row
        q=tuple(map(m.freeze,row["source_key"]["Q"]))
        M=tuple(tuple(map(m.freeze,p)) for p in row["source_key"]["matching"])
        E=tuple(tuple(map(m.freeze,c)) for c in row["source_key"]["retained_even"])
        key=m.source_key((q,)+m.SAT,M,E)
        if key in source_map:raise AssertionError(("duplicate sealed full source key",source_map[key],sid))
        source_map[key]=sid
    active={m.physical_key(p["pool_key"]):p for p in fixed["pool_keys"]}
    receiver_indices=(76,77);cache={};target_records=[]
    for idx in receiver_indices:
        receiver=r21["receiver_columns"][idx];target=receiver["target_key"]
        slots=m.inverse_slots(target,cache)
        selected=[z for z in slots if z["endpoint_legal"] and z["selected"]]
        hits=[]
        for z in selected:
            sid=source_map.get(z["source_key"])
            if sid is None:continue
            row=row_by_id[sid];sk=row["source_key"]
            q=tuple(map(m.freeze,sk["Q"]));M=tuple(tuple(map(m.freeze,p)) for p in sk["matching"])
            E=tuple(tuple(map(m.freeze,c)) for c in sk["retained_even"]);odd=(q,)+m.SAT
            forward=[]
            for ci,C in enumerate(odd):
                for pos in range(len(C)):
                    for pair in M:
                        forward.extend(m.forward_channel(odd,ci,pos,M,E,pair))
            target_key=m.physical_key(target)
            replay=[o for o in forward if o["target"]==target_key]
            if len(replay)!=1:raise AssertionError(("inverse source forward replay multiplicity",sid,idx,len(replay)))
            pools=[o for o in forward if o["target"] in active]
            exits=[o for o in forward if o["target"] not in active]
            if len(forward)!=86 or len({o["target"] for o in forward})!=86 or len(pools)!=4 or len(exits)!=82:
                raise AssertionError(("source forward partition",sid,len(forward),len(pools),len(exits)))
            poolids=sorted(active[o["target"]]["pool_id"] for o in pools)
            if row["P_s_count"]!=4 or row["full_P_s_count"]!=4 or Q(row["source_loss"])!=Q(2,43) or Q(row["f_s"])!=Q(1,86):
                raise AssertionError(("sealed source row scalar profile",sid))
            K,W,channels=m.row_metrics(odd,M,E)
            if (K,W,channels[0]["beta_i"]/W)!=(Q(51,47),Q(129,94),Q(1,86)):
                raise AssertionError(("independent source R21 metrics",sid))
            hit=replay[0]
            hits.append({"source_id":sid,"complete_source_key":m.source_json(odd,M,E),
              "source_loss":row["source_loss"],"external_exit_count":len(exits),
              "per_exit_increment":str(Q(row["source_loss"])/len(exits)),
              "P_s_pool_ids":poolids,"K_k":str(K),"W_s":str(W),"f_s":str(channels[0]["beta_i"]/W),
              "inverse_slot":{"component_index":z["component_index"],"even_length":z["even_length"],
                "block_index":z["block_index"],"block":ser(z["block"]),"direction":z["direction"],
                "endpoint_legal":z["endpoint_legal"],"selected":z["selected"],
                "K_k":str(z["K_k"]),"W_s":str(z["W_s"]),"f_st":str(z["f_st"])},
              "forward_replay":{"count":1,"operation":hit}})
        if len(slots)!=36 or len(selected)!=14:raise AssertionError(("receiver inverse slot counts",idx,len(slots),len(selected)))
        if len(hits)!=4 or sorted(z["source_id"] for z in hits)!=[3240,3264,4302,4806]:
            raise AssertionError(("sealed source intersection",idx,[z["source_id"] for z in hits]))
        col=receiver["column"];r52=receiver["R52_long_operation_audit"]
        total=sum((Q(z["per_exit_increment"]) for z in hits),Q(0))
        sw=Q(col["SW"]);old=Q(col["existing_Delta_component"])
        r52u=Q(r52["rigorous_R52_Delta_upper_using_rho_le_1"])
        if total!=Q(4,1763) or old!=0 or r52u!=0 or Q(col["R50_new_Delta"])!=Q(1,1763):
            raise AssertionError(("receiver aggregate ledger",idx,str(total),str(old),str(r52u)))
        target_records.append({"receiver_index":idx,"target_key":m.key_json(target_key),
          "formal_inverse_slots":len(slots),"selected_legal_inverse_slots":len(selected),
          "sealed_zero_root_source_intersection":hits,"aggregate_R50_increment":str(total),
          "H":col["H"],"S0":col["S0"],"SK":col["SK"],"SW":str(sw),
          "old_Delta":str(old),"source3240_increment":col["R50_new_Delta"],
          "R52_upper":str(r52u),"SW_remaining_after_four_sources":str(sw-total-r52u),
          "component_remaining":str(1-Q(col["H"])-old-total-r52u)})
    # Pool-side aggregation: all 16 inverse incidences at each of the 8
    # P_s pools are read from the sealed incidence table and summed exactly.
    source_pool_sets={sid:None for sid in (3240,3264,4302,4806)}
    for rec in target_records:
        for hit in rec["sealed_zero_root_source_intersection"]:
            source_pool_sets[hit["source_id"]]=hit["P_s_pool_ids"]
    unique_pool_ids=sorted(set().union(*(set(v) for v in source_pool_sets.values())))
    pool_records=[]
    for pid in unique_pool_ids:
        p=next(z for z in fixed["pool_keys"] if z["pool_id"]==pid)
        inc=[z for z in fixed["pool_inverse_incidences"] if z["pool_id"]==pid]
        total=sum((Q(z["inverse_slot"]["f_s"]) for z in inc),Q(0))
        if len(inc)!=16 or len({z["source_id"] for z in inc})!=16 or total!=Q(p["H_t"]):
            raise AssertionError(("pool inverse incidence aggregate mismatch",pid,len(inc),str(total),p["H_t"]))
        if not all(z["inverse_slot"]["endpoint_legal"] and z["inverse_slot"]["K_W_qualified"] for z in inc):
            raise AssertionError(("unqualified incidence in sealed pool aggregate",pid))
        pool_records.append({"pool_id":pid,"H_t":p["H_t"],"S0":p["S0"],"SK":p["SK"],"SW":p["SW"],
          "h_t":p["h_t"],"rho_t":p["rho_t"],"incidence_count":len(inc),
          "distinct_source_count":len({z["source_id"] for z in inc}),
          "sum_inverse_f_s":str(total),
          "incidence_source_ids":sorted(z["source_id"] for z in inc),
          "target_sources":[{"source_id":z["source_id"],"f_s":z["inverse_slot"]["f_s"]}
             for z in inc if z["source_id"] in (3240,3264,4302,4806)]})
    if source_pool_sets[3240]!=source_pool_sets[4302] or source_pool_sets[3264]!=source_pool_sets[4806]:
        raise AssertionError("paired source P_s sets differ from reverse reconstruction")
    if set(source_pool_sets[3240])&set(source_pool_sets[3264]):
        raise AssertionError("two P_s pool families unexpectedly intersect")
    result={"schema":"r62-receiver-backward-zero-root-intersection-v1",
      "fixed_point_sha256":FIXED_SHA,"accepted_R21_sha256":R21_SHA,
      "sealed_zero_root_source_count":len(rows),
      "receiver_columns":target_records,
      "intersection_source_ids":[3240,3264,4302,4806],
      "pool_aggregation":{"pool_ids":unique_pool_ids,"pool_records":pool_records,
        "source_P_s_sets":{str(k):v for k,v in source_pool_sets.items()},
        "pairwise_pool_set_relations":{"3240_equals_4302":True,"3264_equals_4806":True,
          "two_pool_families_disjoint":True}},
      "conclusion":"For each of receiver 76 and 77, exactly four selected legal inverse slots intersect the complete sealed 720-source zero-ordinary-root family; each is forward-replayed exactly once. No fifth source in that sealed family hits either target."}
    out=json.dumps(result,sort_keys=True,separators=(",",":")).encode();Path(out_path).write_bytes(out)
    print(json.dumps({"bytes":len(out),"sha256":hashlib.sha256(out).hexdigest(),
      "sealed_sources_checked":len(rows),"receivers":[76,77],
      "selected_legal_slots_per_receiver":14,"matching_sources_per_receiver":4,
      "source_ids":[3240,3264,4302,4806],"pool_ids":unique_pool_ids,
      "pool_incidences_checked":len(pool_records)*16,
      "aggregate_per_receiver":"4/1763"},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("usage: produce.py fixedpoint.json r21.json output.json")
    main(*sys.argv[1:])
