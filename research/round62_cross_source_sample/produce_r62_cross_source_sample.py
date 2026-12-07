#!/usr/bin/env python3
"""Replay the first cross-source collision using the original R21 operation."""
import hashlib,json,sys,importlib.util
from fractions import Fraction as Q
from pathlib import Path

FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
R21_SHA="73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02"
ORIGINAL="research/round62_one_column/audit_r62_zero_root_r21_repair.py"

def load_original():
    spec=importlib.util.spec_from_file_location("original_r21",ORIGINAL)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m

def main(fixed_path,r21_path,out_path):
    fixed_raw=Path(fixed_path).read_bytes();r21_raw=Path(r21_path).read_bytes()
    if hashlib.sha256(fixed_raw).hexdigest()!=FIXED_SHA:raise SystemExit("fixed-point SHA mismatch")
    if hashlib.sha256(r21_raw).hexdigest()!=R21_SHA:raise SystemExit("accepted R21 repair SHA mismatch")
    fixed=json.loads(fixed_raw);r21=json.loads(r21_raw);m=load_original()
    if len(r21["receiver_columns"])!=82:raise AssertionError("accepted receiver set is not 82")
    receiver_index={m.physical_key(x["target_key"]):i for i,x in enumerate(r21["receiver_columns"])}
    if len(receiver_index)!=82:raise AssertionError("duplicate accepted receiver physical key")
    active={m.physical_key(x["pool_key"]):x for x in fixed["pool_keys"]}
    pool_id={k:v["pool_id"] for k,v in active.items()}
    scan=[];chosen=None
    for row in fixed["zero_ordinary_root_long_rows"]["rows"]:
        sid=row["source_id"]
        if sid<=3240:continue
        sk=row["source_key"];q=tuple(map(m.freeze,sk["Q"]))
        M=tuple(tuple(map(m.freeze,p)) for p in sk["matching"])
        E=tuple(tuple(map(m.freeze,c)) for c in sk["retained_even"])
        odd=(q,)+m.SAT
        if row["ordinary_roots"] or len(q)!=13 or row["P_s_count"]!=4 or row["full_P_s_count"]!=4:
            raise AssertionError(("unexpected zero-root source schema",sid))
        if Q(row["source_loss"])!=Q(2,43) or Q(row["f_s"])!=Q(1,86):
            raise AssertionError(("unexpected source loss/edge weight",sid))
        K,W,channels=m.row_metrics(odd,M,E);f=channels[0]["beta_i"]/W
        if (K,W,f)!=(Q(51,47),Q(129,94),Q(1,86)):
            raise AssertionError(("original R21 gate/weight mismatch",sid,str(K),str(W),str(f)))
        edges=[]
        for ci,C in enumerate(odd):
            for pos in range(len(C)):
                for pair in M:edges.extend(m.forward_channel(odd,ci,pos,M,E,pair))
        keys=[e["target"] for e in edges]
        if len(edges)!=86 or len(set(keys))!=86:raise AssertionError(("86 forward outputs not unique",sid))
        pools=[e for e in edges if e["target"] in active]
        exits=[e for e in edges if e["target"] not in active]
        if len(pools)!=4 or len(exits)!=82 or len({e["target"] for e in exits})!=82:
            raise AssertionError(("P_s/external exit partition",sid,len(pools),len(exits)))
        pids=sorted(pool_id[e["target"]] for e in pools)
        for e in pools:
            p=active[e["target"]]
            if Q(p["h_t"])!=1 or Q(p["rho_t"])!=1:
                raise AssertionError(("P_s pool is not saturated",sid,p["pool_id"]))
        hits=[e for e in exits if e["target"] in receiver_index]
        scan.append({"source_id":sid,"source_key":m.source_json(odd,M,E),
            "K_k":str(K),"W_s":str(W),"f_s":str(f),"forward_edges":86,
            "P_s_pool_ids":pids,"external_exits":82,"receiver_hits":len(hits)})
        if hits:
            chosen=(row,odd,M,E,K,W,f,edges,pools,exits,hits,pids)
            break
    if chosen is None:raise AssertionError("no collision found in scanned source prefix")
    row,odd,M,E,K,W,f,edges,pools,exits,hits,pids=chosen
    if row["source_id"]!=3264 or [x["source_id"] for x in scan]!=list(range(3241,3265)):
        raise AssertionError(("first-collision prefix changed",[x["source_id"] for x in scan]))
    metric_cache={};wanted=m.source_key(odd,M,E);inverse=[]
    for e in exits:
        slots=m.inverse_slots(e["target_json"],metric_cache)
        if len(slots)!=36:raise AssertionError(("receiver inverse slot count",len(slots)))
        matches=[s for s in slots if s["source_key"]==wanted]
        if len(matches)!=1:raise AssertionError(("R21 source inverse not unique",len(matches)))
        s=matches[0]
        if not s["endpoint_legal"] or not s["selected"] or s["f_st"]!=f:
            raise AssertionError(("inverse is not original selected R21 slot",str(s["f_st"]),str(f)))
        inverse.append({"target_key":m.key_json(e["target"]),"slot_count":36,
            "source_match_count":1,"endpoint_legal":True,"selected":True,
            "f_st":str(s["f_st"]),"block":[list(v) if isinstance(v,tuple) else v for v in s["block"]],
            "direction":s["direction"]})
    old_pids=set(r21["source"]["P_s_pool_ids"])
    if old_pids.intersection(pids):raise AssertionError("source 3240 and 3264 P_s pool IDs overlap")
    loss=sum((Q(active[e["target"]]["rho_t"])*f for e in pools),Q(0))
    inc=loss/len(exits)
    if (loss,inc,Q(len(exits))*inc)!=(Q(2,43),Q(1,1763),Q(2,43)):
        raise AssertionError(("R50 row conservation",str(loss),str(inc)))
    shared=[]
    for e in hits:
        i=receiver_index[e["target"]];entry=r21["receiver_columns"][i]
        col=entry["column"];r52=entry["R52_long_operation_audit"]
        sw=Q(col["SW"]);old=Q(col["existing_Delta_component"])
        old_new=Q(col["R50_new_Delta"]);r52u=Q(r52["rigorous_R52_Delta_upper_using_rho_le_1"])
        if old!=0 or col["existing_incoming_edges_component"]!=0 or old_new!=Q(1,1763) or r52u!=0:
            raise AssertionError(("shared target has unexpected old/R52 load",i))
        total=old+old_new+inc+r52u;sw_left=sw-old_new-inc-r52u
        component_left=1-Q(col["H"])-old-old_new-inc-r52u
        if sw_left<=0 or component_left<=0:raise AssertionError(("shared column capacity",i))
        shared.append({"receiver_index":i,"target_key":m.key_json(e["target"]),
            "operation":{"cycle_index":e["cycle_index"],"root_position":e["root_position"],
              "root":list(e["root"]) if isinstance(e["root"],tuple) else e["root"],
              "matching_index":e["matching_index"],
              "borrowed_pair":[list(v) if isinstance(v,tuple) else v for v in e["borrowed_pair"]],
              "endpoint_order":e["endpoint_order"],"directed_output":e["directed_output"],
              "directed_even":[list(v) if isinstance(v,tuple) else v for v in e["directed_even"]]},
            "H":str(Q(col["H"])),"S0":str(Q(col["S0"])),"SK":str(Q(col["SK"])),"SW":str(sw),
            "old_Delta":str(old),"source3240_increment":str(old_new),
            "source3264_increment":str(inc),"R52_upper":str(r52u),
            "aggregate_known_incoming":str(total),"SW_remaining":str(sw_left),
            "component_remaining":str(component_left)})
    if len(shared)!=2 or sorted(x["receiver_index"] for x in shared)!=[76,77]:
        raise AssertionError(("first collision not exactly columns 76/77",[x["receiver_index"] for x in shared]))
    result={"schema":"r62-cross-source-capacity-sample-v1",
      "fixed_point_member_sha256":FIXED_SHA,"accepted_R21_member_sha256":R21_SHA,
      "source3240_P_s_pool_ids":sorted(old_pids),"scan_prefix":scan,
      "first_collision":{"source_id":row["source_id"],"source_key":m.source_json(odd,M,E),
        "K_k":str(K),"W_s":str(W),"f_s":str(f),"source_loss":str(loss),
        "P_s_pool_ids":pids,"P_s_disjoint_from_source3240":True,
        "forward_edges":86,"unique_forward_edges":86,"P_s_pool_hits":4,
        "external_exits":82,"unique_external_exits":82,
        "per_exit_increment":str(inc),"row_conservation":{"withdrawn":str(loss),
          "distributed":str(Q(82)*inc),"identity":True},
        "receiver_hits":len(shared),"shared_receivers":shared,
        "inverse_uniqueness":{"checked_exits":len(inverse),"slots_per_exit":36,
          "exactly_one_selected_source_slot_each":True,"receipts":inverse},
        "all_external_exit_keys":[m.key_json(e["target"]) for e in exits]},
      "aggregation_rule":{"source_increment":"loss_s / number_of_distinct_legal_external_exits_s",
        "receiver_sum":"sum distinct source-operation increments by complete physical receiver key",
        "dedup_identity":"(complete directed source key, operation witness incl. direction, complete physical receiver key)",
        "checks":["new selected-slot allocations + R52 upper < S_W(t)",
          "H_t + old_Delta_t + distinct new allocations + other external upper <= 1"]},
      "scope":"Only zero-root source IDs 3241..3264 scanned; no expansion of the other 695 rows."}
    out=json.dumps(result,sort_keys=True,separators=(",",":")).encode()
    Path(out_path).write_bytes(out)
    print(json.dumps({"bytes":len(out),"sha256":hashlib.sha256(out).hexdigest(),
      "scan_ids":[x["source_id"] for x in scan],"first_collision":row["source_id"],
      "shared_receivers":[x["receiver_index"] for x in shared],"inverse_checks":len(inverse)},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("usage: produce.py fixedpoint.json r21-repair.json out.json")
    main(*sys.argv[1:])
