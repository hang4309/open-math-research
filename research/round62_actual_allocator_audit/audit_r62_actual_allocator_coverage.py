#!/usr/bin/env python3
"""Recompute the actual R62 recovery allocator and compare its positive flow to the 1,440 proposed keys."""
import hashlib,json,sys
from collections import Counter,defaultdict
from fractions import Fraction as Q
from pathlib import Path
HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parents[1]/"round62_one_column"))
import r62_t10_independent_fixed_point as gen
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
STRUCT_SHA="9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
def need(x,m):
    if not x: raise ValueError(m)
def skey(k):
    return (tuple(map(gen.freeze,k["Q"])),
            tuple(tuple(map(gen.freeze,p)) for p in k["matching"]),
            tuple(tuple(map(gen.freeze,c)) for c in k["retained_even"]))
def sig(sid,kind,root,pair,ep,direction,target):
    return (sid,kind,gen.freeze(root),gen.pair_key(pair),ep,direction,target)
def build(row):
    q,m,e=skey(row["source_key"]); out=[]
    if len(q)==3:
        cp=[gen.pair_key(p) for p in m if all(isinstance(v,int) and 0<=v<12 for v in p)]
        need(len(cp)==2,f"source {row['source_id']}: short-core pair count")
        bkey=min(cp,key=lambda p:tuple(map(gen.atom,p)))
        borrowed=next(p for p in m if gen.pair_key(p)==bkey)
        xs=gen.forward_outputs(q,m,gen.SATELLITES,e,borrowed)
        need(len(xs)==4 and len({x[0] for x in xs})==4,"short-core output cardinality")
        for target,ep,direction,directed in xs:
            out.append(("short-core",q[0],borrowed,ep,direction,target))
    elif len(q)==13:
        ordinary=lambda v:isinstance(v,tuple) and bool(v) and v[0]=="o"
        roots=[(i,v) for i,v in enumerate(q)
               if ordinary(v) and ordinary(q[i-1]) and ordinary(q[(i+1)%len(q)])]
        for i,root in roots:
            qr=q[i:]+q[:i]
            for pair in m:
                xs=gen.forward_outputs(qr,m,gen.SATELLITES,e,pair)
                need(len(xs)==4 and len({x[0] for x in xs})==4,"long-ordinary output cardinality")
                for target,ep,direction,directed in xs:
                    out.append(("long-ordinary",root,pair,ep,direction,target))
    else: raise ValueError(f"source {row['source_id']}: unsupported Q length {len(q)}")
    return out
def exact_counter(expected,observed,label):
    need(expected==observed,label)
def main(fixed_path,struct_path,out_path):
    fb=Path(fixed_path).read_bytes(); sb=Path(struct_path).read_bytes()
    fh=hashlib.sha256(fb).hexdigest(); sh=hashlib.sha256(sb).hexdigest()
    need(fh==FIXED_SHA,"fixed input SHA mismatch: "+fh)
    need(sh==STRUCT_SHA,"structural input SHA mismatch: "+sh)
    d=json.loads(fb); st=json.loads(sb); candidates=st["targets"]
    need(len(candidates)==1440,"candidate count")
    cby={}; csource=defaultdict(set); proposed={}
    for row in candidates:
        t=row["receiver_key"]; k=gen.physical_key(t)
        need(k not in cby,"duplicate complete candidate key")
        need(t["root"]==2 and sorted(map(len,t["odd_cycles"]))==[5,5,5,5]
             and sorted(map(len,t["even_cycles"]))==[4,14],"candidate profile")
        need({gen.pair_key(p) for p in t["matching"]}==
             {gen.pair_key((0,8)),gen.pair_key((7,9))},"candidate matching")
        need(Q(row["H"])+Q(row["S0"])+Q(row["SK"])+Q(row["SW"])==1,"candidate ledger partition")
        need(Q(row["SW"])-Q(row["incoming_candidate"])==Q(row["remaining_SW"]),"candidate budget arithmetic")
        cby[k]=row; proposed[k]=Q(row["incoming_candidate"])
        for sid in row["source_ids"]: csource[sid].add(k)
    pools={x["pool_id"]:x for x in d["pool_keys"]}
    sources=d["source_rows"]; bysid={x["source_id"]:x for x in sources}
    need(len(bysid)==5760,"source row uniqueness/count")
    zero={x["source_id"]:x for x in d["zero_ordinary_root_long_rows"]["rows"]}
    need(len(zero)==720 and set(csource)==set(zero),"candidate source IDs are not exactly zero-exit rows")
    need(all(len(v)==4 for v in csource.values()),"proposed source-to-key degree")
    rho={pid:Q(x["rho_t"]) for pid,x in pools.items()}
    exp=Counter(); expper={}; delta=defaultdict(Q); edgecount=Counter()
    kind=Counter(); roots=Counter(); exit_hist=Counter(); noexit=set()
    source_loss=Q(0); restored=Q(0); records=[]
    for row in sources:
        sid=row["source_id"]; ps=row["P_s_pool_ids"]
        need(len(ps)==row["P_s_count"]==4,"P_s cardinality")
        ell=sum((rho[pid]*Q(row["f_s"]) for pid in ps),Q(0))
        need(ell==Q(row["source_loss"]),"source withdrawal recomputation")
        source_loss+=ell
        outs=build(row); exit_hist[len(outs)]+=1
        if not outs:
            noexit.add(sid)
            need(sid in zero and len(skey(row["source_key"])[0])==13,
                 "zero-exit source outside sealed zero-root family")
            continue
        per=ell/len(outs)
        for k,root,pair,ep,dr,target in outs:
            z=sig(sid,k,root,pair,ep,dr,target)
            exp[z]+=1; expper[z]=per
            delta[target]+=per; edgecount[target]+=1
            kind[k]+=1; roots[(k,gen.freeze(root))]+=1
            restored+=per; records.append((z,per))
    need(noexit==set(zero),"actual no-exit set differs from 720 sealed rows")
    need(len(records)==46080,"actual generated edge count")
    stored=Counter(); storedper={}
    for x in d["actual_recovery_edges"]:
        op=x["operation"]
        z=sig(x["source_id"],op["kind"],op["root"],op["borrowed_pair"],
              op["endpoint_order"],op["directed_output_direction"],
              gen.physical_key(x["receiver_key"]))
        stored[z]+=1; storedper[z]=Q(x["per_exit_restore"])
        src=bysid[x["source_id"]]
        need(x["source_key"]==src["source_key"],"stored complete source-key mismatch")
        need(Q(x["source_f_s"])==Q(src["f_s"]) and Q(x["source_loss"])==Q(src["source_loss"]),
             "stored source mass receipt mismatch")
    exact_counter(exp,stored,"stored recovery edge identities differ from recomputed allocator")
    for z,per in records: need(storedper[z]==per,"stored per-edge weight differs from recomputed allocation")
    # Reconcile every actual receiver column, not just the candidate subset.
    receivers={gen.physical_key(x["receiver_key"]):x for x in d["receiver_columns"]}
    need(len(receivers)==21600 and set(receivers)==set(delta),"actual receiver-key set mismatch")
    for k,row in receivers.items():
        need(Q(row["Delta_t"])==delta[k],"receiver Delta mismatch")
        need(row["incoming_recovery_edges"]==edgecount[k],"receiver edge-count mismatch")
    zero_mass=sum((Q(x["source_loss"]) for x in zero.values()),Q(0))
    need(source_loss==Q(d["mass_reconciliation"]["total_source_loss"]),"total source loss mismatch")
    need(restored==Q(d["mass_reconciliation"]["actual_recovery_mass"]),"actual restored total mismatch")
    need(source_loss-restored==zero_mass,"unrestored mass is not exactly zero-exit loss")
    hits=[(z,p) for z,p in records if z[6] in cby]
    need(not hits,"actual fixed allocator has positive edge into candidate set")
    # Recompute the separately proposed repair demand from the two zero-exit rows.
    for k,row in cby.items():
        amount=Q(0)
        for sid in row["source_ids"]:
            src=zero[sid]
            need(Q(src["source_loss"])==Q(2,43),"proposed source loss changed")
            amount+=Q(src["source_loss"])*Q(row["pi_each"])
        need(amount==Q(1,43)==Q(row["incoming_candidate"]),"proposed edge allocation mismatch")
    ledgers={(x["H"],x["S0"],x["SK"],x["SW"],x["incoming_candidate"],x["remaining_SW"]) for x in candidates}
    need(len(ledgers)==1,"candidate ledger profile not constant")
    H,S0,SK,SW,proposed_mass,remaining=next(iter(ledgers))
    # Same-verifier negative controls.
    missing=Counter(exp); missing.pop(next(iter(missing)))
    duplicate=Counter(exp); duplicate.update([next(iter(exp))])
    wrongdir=Counter(exp); first=next(iter(wrongdir)); wrongdir[(first[0],first[1],first[2],first[3],first[4],1-first[5],first[6])]+=1; wrongdir[first]-=1
    negative={"missing_edge_rejected":missing!=exp,"duplicate_edge_rejected":duplicate!=exp,
              "wrong_direction_rejected":wrongdir!=exp}
    need(all(negative.values()),"same-entry mutation controls")
    report={
      "status":"ACTUAL_ALLOCATOR_RECOMPUTED_CANDIDATE_COVERAGE",
      "inputs":{"fixed_point_json_sha256":fh,"candidate_json_sha256":sh},
      "production_entries":{
        "short_core":{"source_domain":"Q length 3; exactly two all-core matching pairs",
          "write_key":"root Q[0], retained four satellites and old even cycle, new directed even cycle, residual matching",
          "operation":"borrow canonical minimum core pair; two endpoint orders and two directions",
          "edge_weight":"source_loss / 4"},
        "long_ordinary":{"source_domain":"Q length 13; ordinary root with two ordinary cyclic neighbours",
          "write_key":"ordinary root, retained four satellites and old even cycle, new directed even cycle, residual matching",
          "operation":"every eligible ordinary root and every matching pair; two endpoint orders and two directions",
          "edge_weight":"source_loss / total generated edges"},
        "zero_ordinary_root":{"source_domain":"Q length 13 with no eligible ordinary root",
          "write_key":"none","operation":"no recovery edge is emitted; positive withdrawal stays open"}
      },
      "actual_allocator_recomputation":{
        "source_rows":len(sources),"exit_histogram":dict(exit_hist),
        "zero_exit_sources":len(noexit),"positive_edges":len(records),
        "edge_kind_counts":dict(kind),
        "edge_root_counts":{f"{k}:{r!r}":v for (k,r),v in roots.items()},
        "total_source_loss":str(source_loss),"actual_restored":str(restored),
        "zero_exit_open_mass":str(zero_mass),
        "stored_edge_identity_match":True,"stored_edge_weight_match":True,
        "all_21600_receiver_Delta_and_counts_recomputed":True},
      "candidate_coverage":{
        "complete_directed_keys":len(cby),"candidate_source_rows":len(csource),
        "candidate_sources_are_exactly_zero_exit_rows":True,
        "recomputed_actual_positive_edge_hits":len(hits),
        "actual_fixed_allocator_inflow_per_key":"0",
        "actual_fixed_allocator_inflow_total":"0"},
      "separate_proposed_repair":{
        "source_rows":720,"receiver_keys":1440,
        "source_loss_per_row":"2/43","pi_each":"1/4",
        "proposed_contribution_per_source_edge":"1/86",
        "proposed_inflow_per_receiver":"1/43",
        "already_present_in_actual_allocator":False},
      "candidate_ledger":{"H":H,"S0":S0,"SK":SK,"SW":SW,
        "proposed_inflow":proposed_mass,"remaining_SW_after_proposal":remaining,
        "recomputed_actual_inflow":"0"},
      "negative_controls":negative,
      "not_proved":[
        "No bound on unimplemented or undocumented production entries/non-I families.",
        "No proof unknown external flow is zero or <=2801/20210 per candidate key.",
        "The proposed 1/43 edge allocation is not an already-booked actual edge.",
        "Global 1440/43 restoration remains open.",
        "No arbitrary-n theorem; no Lean formalization or Lean execution."]}
    Path(out_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
    if len(sys.argv)!=4: raise SystemExit("usage: audit_r62_actual_allocator_coverage.py fixed.json structural.json report.json")
    try: main(*sys.argv[1:])
    except Exception as e:
        print("R62_ACTUAL_ALLOCATOR_COVERAGE_REJECT: "+str(e),file=sys.stderr)
        raise SystemExit(1)
