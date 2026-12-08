#!/usr/bin/env python3
"""Finite all-source/all-pool R62 source<->pool reconstruction."""
import hashlib,json,sys
from collections import Counter,defaultdict
from fractions import Fraction as Q
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit_r62_source1440 as core

FIXED_SHA=core.FIXED_SHA
def need(ok,msg):
    if not ok: raise core.Reject(msg)
def exact_ids(expected,actual,label):
    need(len(actual)==len(set(actual)),label+": duplicate association")
    need(set(expected)==set(actual),label+": missing or wrong association")
def exact_keys(expected,actual,label):
    need(len(actual)==len(set(actual)),label+": duplicate full physical key")
    need(set(expected)==set(actual),label+": missing or wrong full physical key")
def ordinary(v):
    return isinstance(v,tuple) and bool(v) and v[0]=="o"
def ordinary_roots(q):
    return [v for i,v in enumerate(q) if ordinary(v) and ordinary(q[i-1]) and ordinary(q[(i+1)%len(q)])]
def run(path):
    raw=Path(path).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==FIXED_SHA,"fixed-point input SHA mismatch")
    d=json.loads(raw); sources=d["source_rows"]; pools=d["pool_keys"]; incidences=d["pool_inverse_incidences"]
    need((len(sources),len(pools),len(incidences))==(5760,1440,23040),"finite input cardinality mismatch")

    # Rebuild all 19 R25 root/deletion-matching signatures from C5 supports and F-perfect matchings.
    sig_rows=[]; sig_hits=Counter(); sig_edges=Counter(); sig_dirs=Counter()
    for (root,dm),(name,w,C) in sorted(core.SIG.items(),key=lambda x:(x[0][0],x[1][0],repr(x[0][1]))):
        sig_rows.append({"root":root,"support":name,"deletion_matching":[list(p) for p in dm],
                         "weight":str(w),"actual_sources":0,"actual_source_pool_edges":0,"actual_pool_directions":0})

    source_by_key={}; source_by_id={}
    for s in sources:
        sid=s["source_id"]; k=s["source_key"]
        ident=core.source_key(k["Q"],k["matching"],k["retained_even"])
        need(sid not in source_by_id and ident not in source_by_key,"duplicate source ID/full key")
        source_by_id[sid]=s; source_by_key[ident]=s
    pool_by_key={}; pool_by_id={}
    for p in pools:
        pid=p["pool_id"]; ident=core.physical_key(p["pool_key"])
        need(pid not in pool_by_id and ident not in pool_by_key,"duplicate pool ID/full key")
        pool_by_id[pid]=p; pool_by_key[ident]=p
    by_pool=defaultdict(list); by_source=defaultdict(list); reverse_pairs=[]
    for r in incidences:
        by_pool[r["pool_id"]].append(r); by_source[r["source_id"]].append(r)
        reverse_pairs.append((r["source_id"],r["pool_id"]))
    need(len(reverse_pairs)==len(set(reverse_pairs)),"duplicate stored source-pool pair")

    # Forward reconstruction from every raw source key, not from stored P_s or incidence rows.
    forward_pairs=[]; P_by_source={}; source_shapes=Counter(); g_shapes=Counter()
    for s in sources:
        sid=s["source_id"]; k=s["source_key"]
        q=tuple(map(core.fr,k["Q"])); m=tuple(tuple(map(core.fr,p)) for p in k["matching"])
        e=tuple(tuple(map(core.fr,c)) for c in k["retained_even"])
        z=core.stats(q,m,e)
        need(z["D"]==s["D_I"] and z["K"]==Q(s["K"]) and z["W"]==Q(s["W"])
             and z["beta"]==Q(s["beta"]) and z["f"]==Q(s["f_s"]),f"source {sid} R21 metric mismatch")
        source_shapes[(len(q),z["D"])]+=1
        gs=ordinary_roots(q); g_shapes[(len(q),len(gs))]+=1
        targets,ops=core.reconstruct_source_pools(q,m,core.SAT,e)
        need(len(ops)==1,f"source {sid} positive R25 operation multiplicity")
        op=ops[0]; residual=core.matching_key(p for p in m if core.pairkey(p)!=core.pairkey(op["borrowed_pair"]))
        sig=(op["root"],residual); need(sig in core.SIG,f"source {sid} absent from original R25 signature table")
        name,w,C=core.SIG[sig]
        need((op["support"],op["weight"],op["root"])==(name,w,10) and name=="T" and w==Q(1,2),
             f"source {sid} unexpected positive R25 signature family")
        sig_hits[sig]+=1
        need(len(targets)==4,f"source {sid} rebuilt P_s cardinality")
        ids=sorted(pool_by_key[t]["pool_id"] for t in targets if t in pool_by_key)
        need(len(ids)==4 and len(targets)==4,f"source {sid} generated target absent from physical pool set")
        exact_ids(ids,list(s["P_s_pool_ids"]),f"source {sid} stored P_s")
        need(s["P_s_count"]==4 and s["selected_positive_root_count"]==1,f"source {sid} stored P_s/root count")
        summary=s["selected_positive_roots"]
        need(len(summary)==1 and summary[0]["root"]==op["root"] and summary[0]["support"]==name
             and Q(summary[0]["per_direction_weight"])==w
             and core.pairkey(summary[0]["borrowed_pair"])==core.pairkey(op["borrowed_pair"]),
             f"source {sid} selected signature summary mismatch")
        P_by_source[sid]=ids
        for pid in ids:
            forward_pairs.append((sid,pid)); sig_edges[sig]+=1
    need(len(forward_pairs)==23040 and len(set(forward_pairs))==23040,"forward pair cardinality/uniqueness")
    exact_ids(list(range(5760)),list(source_by_id),"source ID coverage")
    exact_ids(list(range(1440)),list(pool_by_id),"pool ID coverage")

    # Reverse reconstruction from every pool's 36 physical inverse slots.
    pool_classes=Counter(); rho_by_pool={}; H_by_pool={}; pool_receipts=[]
    reverse_qualified=0
    for pid,p in pool_by_id.items():
        pk=core.physical_key(p["pool_key"]); sig=(pk[0],pk[3])
        need(sig in core.SIG,f"pool {pid} has no original R25 root/deletion signature")
        name,w,C=core.SIG[sig]
        need(p["R25_support"]==name,f"pool {pid} support label mismatch")
        fwd=tuple(C); i=fwd.index(pk[0]); fwd=fwd[i:]+fwd[:i]
        rev=tuple(reversed(C)); i=rev.index(pk[0]); rev=rev[i:]+rev[:i]
        dirs=p["R25_directions"]
        need(len(dirs)==2 and [tuple(x["directed_R25_cycle"]) for x in dirs]==[fwd,rev],
             f"pool {pid} directed R25 cycle mismatch")
        for dr in dirs:
            need(Q(dr["root_weight"])==w and dr["root"]==pk[0]
                 and core.physical_key(dr["generated_physical_target_key"])==pk,
                 f"pool {pid} directed R25 target/weight mismatch")
        sig_dirs[sig]+=2
        slots=core.inverse_slots(p["pool_key"])
        need(len(slots)==36 and p["formal_inverse_slots"]==36,f"pool {pid} formal slot count")
        qualified=[x for x in slots if x["qualified"]]; reverse_qualified+=len(qualified)
        rebuilt=[]
        for slot in qualified:
            ident=core.source_key(slot["Q"],slot["M"],slot["E"])
            need(ident in source_by_key,f"pool {pid} qualified inverse lacks complete source key")
            rebuilt.append((source_by_key[ident],slot))
        ids=[s["source_id"] for s,_ in rebuilt]
        exact_ids(ids,list(p["inverse_source_ids"]),f"pool {pid} stored inverse source IDs")
        rows=by_pool[pid]
        exact_ids(ids,[x["source_id"] for x in rows],f"pool {pid} incidence source IDs")
        need(len(qualified)==16 and len(rows)==16 and p["qualified_inverse_slots"]==16,
             f"pool {pid} qualified incidence multiplicity")
        slot_by_id={s["source_id"]:slot for s,slot in rebuilt}
        for r in rows:
            need(r["pool_key"]==p["pool_key"],f"pool {pid} incidence full pool key mismatch")
            ident=core.source_key(r["source_key"]["Q"],r["source_key"]["matching"],r["source_key"]["retained_even"])
            need(ident in source_by_key and source_by_key[ident]["source_id"]==r["source_id"],
                 f"pool {pid} incidence full source key mismatch")
            x=slot_by_id[r["source_id"]]; rec=r["inverse_slot"]
            need(Q(rec["f_s"])==x["f"] and Q(rec["beta"])==x["beta"] and Q(rec["K"])==x["K"]
                 and Q(rec["W"])==x["W"] and rec["D_I"]==x["D"]
                 and rec["endpoint_legal"]==x["legal"] and rec["K_W_qualified"]==x["qualified"]
                 and rec["component_index"]==x["component_index"] and rec["block_index"]==x["block_index"]
                 and rec["direction"]==x["direction"]
                 and core.pairkey(rec["borrowed_block"])==core.pairkey(x["block"]),
                 f"pool {pid} inverse-slot receipt mismatch")
            need(r["P_s_contains_pool"] is True,f"pool {pid} incidence P_s flag")
        H=sum((x["beta"]/x["W"] for x in qualified),Q(0))
        S0=sum((x["beta"] for x in slots if not x["legal"]),Q(0))
        SK=sum((x["beta"] for x in slots if x["legal"] and not x["qualified"]),Q(0))
        SW=sum((x["beta"]*(1-1/x["W"]) for x in qualified),Q(0))
        need(sum((x["beta"] for x in slots),Q(0))==1 and H+S0+SK+SW==1,
             f"pool {pid} exact inverse ledger identity")
        h=sum((Q(x["root_weight"]) for x in dirs),Q(0)); rho=max(Q(0),H+h-1)/H
        need(Q(p["H_t"])==H and Q(p["S0"])==S0 and Q(p["SK"])==SK and Q(p["SW"])==SW,
             f"pool {pid} stored inverse ledger mismatch")
        need(Q(p["h_t"])==h and Q(p["rho_t"])==rho and 0<=h<=1 and 0<=rho<=1,
             f"pool {pid} signature-derived h/rho mismatch")
        H_by_pool[pid]=H; rho_by_pool[pid]=rho
        pool_classes[(name,pk[0],str(w),len(qualified),len(rows))]+=1
        pool_receipts.append({"pool_id":pid,"support":name,"root":pk[0],"weight":str(w),
                              "qualified":len(qualified),"H":str(H),"h":str(h),"rho":str(rho),
                              "S0":str(S0),"SK":str(SK),"SW":str(SW)})
    need(reverse_qualified==23040,"reverse qualified-slot total")
    exact_ids(forward_pairs,reverse_pairs,"global forward/reverse pair relation")

    # Every source's pool withdrawal is recomputed from the four independently rebuilt P_s keys.
    losses={}; loss_rows=[]
    for sid,s in source_by_id.items():
        ids=P_by_source[sid]
        exact_ids(ids,[x["pool_id"] for x in by_source[sid]],f"source {sid} reverse P_s association")
        loss=sum((rho_by_pool[pid]*Q(s["f_s"]) for pid in ids),Q(0))
        need(loss==Q(s["source_loss"]),f"source {sid} recomputed withdrawal mismatch")
        losses[sid]=loss
        sk=core.source_key(s["source_key"]["Q"],s["source_key"]["matching"],s["source_key"]["retained_even"])
        loss_rows.append({"source_id":sid,"source_key_sha256":hashlib.sha256(repr(sk).encode()).hexdigest(),
                          "P_s_pool_ids":ids,"withdrawal":str(loss)})

    for x in sig_rows:
        sk=(x["root"],core.matching_key(x["deletion_matching"]))
        x["actual_sources"]=sig_hits[sk]
        x["actual_source_pool_edges"]=sig_edges[sk]
        x["actual_pool_directions"]=sig_dirs[sk]
    active=Counter()
    for x in sig_rows:
        if x["actual_sources"]:
            active[(x["support"],x["root"],x["weight"])]+=x["actual_sources"]
    need(active==Counter({("T",10,"1/2"):5760}),"unexpected nonzero R25 signature family in finite source set")
    need(sum(x["actual_sources"] for x in sig_rows)==5760
         and sum(x["actual_source_pool_edges"] for x in sig_rows)==23040
         and sum(x["actual_pool_directions"] for x in sig_rows)==2880,"signature multiplicity totals")

    zero={sid for sid,s in source_by_id.items() if len(s["source_key"]["Q"])==13
          and not ordinary_roots(tuple(map(core.fr,s["source_key"]["Q"])))}
    sealed_zero={x["source_id"] for x in d["zero_ordinary_root_long_rows"]["rows"]}
    need(len(zero)==720 and zero==sealed_zero,"independent zero-root long source classification mismatch")
    open_mass=sum((losses[sid] for sid in zero),Q(0)); total=sum(losses.values(),Q(0))
    need(open_mass==Q(1440,43),"zero-root open withdrawal mass mismatch")
    need(total==Q(d["mass_reconciliation"]["total_source_loss"])==Q(1800720,3311),
         "all-source withdrawal total mismatch")

    # Mutations use the same acceptance predicates as the positive relation checks.
    sid=0; ids=P_by_source[sid]; pid=ids[0]; rev_ids=[x["source_id"] for x in by_pool[pid]]
    neg={}
    for name,fn in [
      ("missing_forward",lambda:exact_ids(ids,ids[:-1],"negative missing forward")),
      ("duplicate_forward",lambda:exact_ids(ids,ids+[ids[0]],"negative duplicate forward")),
      ("missing_reverse",lambda:exact_ids(rev_ids,rev_ids[:-1],"negative missing reverse")),
      ("duplicate_reverse",lambda:exact_ids(rev_ids,rev_ids+[rev_ids[0]],"negative duplicate reverse"))]:
        try: fn()
        except core.Reject as e:
            need(("duplicate" in str(e)) if "duplicate" in name else ("missing or wrong" in str(e)),
                 "negative control rejected for wrong reason")
            neg[name+"_rejected"]=True
    k=source_by_id[sid]["source_key"]
    q=tuple(map(core.fr,k["Q"])); m=tuple(tuple(map(core.fr,p)) for p in k["matching"])
    e=tuple(tuple(map(core.fr,c)) for c in k["retained_even"])
    P,_=core.reconstruct_source_pools(q,m,core.SAT,e); t=next(iter(P))
    wrong=(t[0],t[1],tuple(list(t[2][:-1])+[core.cycle_key(tuple(reversed(t[2][-1])))]),t[3])
    try: exact_keys(P-{t}|{wrong},P,"negative wrong directed target")
    except core.Reject as ex:
        need("missing or wrong" in str(ex),"wrong directed target rejection")
        neg["wrong_directed_target_rejected"]=True
    need(len(neg)==5,"not all five full-path negative controls fired")

    source_shapes={f"Q{a}_D{b}":n for (a,b),n in source_shapes.items()}
    g_shapes={f"Q{a}_G{b}":n for (a,b),n in g_shapes.items()}
    pool_shape={f"support={a};root={b};weight={c};qualified={d};incidences={e}":n
                for (a,b,c,d,e),n in pool_classes.items()}
    fhash=hashlib.sha256(json.dumps(sorted(forward_pairs),separators=(",",":")).encode()).hexdigest()
    rhash=hashlib.sha256(json.dumps(sorted(reverse_pairs),separators=(",",":")).encode()).hexdigest()
    phash=hashlib.sha256(json.dumps(pool_receipts,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    lhash=hashlib.sha256(json.dumps(loss_rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    need(fhash==rhash,"forward/reverse incidence canonical hashes differ")
    return {
      "fixed_point_input_sha256":FIXED_SHA,
      "signature_derivation":{"count":len(core.SIG),"support_counts":dict(Counter(v[0] for v in core.SIG.values())),"rows":sig_rows},
      "finite_classification":{"source_rows":5760,"source_shape_counts":source_shapes,
        "ordinary_root_shape_counts":g_shapes,"actual_positive_signature_hits":{"T/root10/weight1/2":5760},
        "source_P_s_degree":{"4":5760},"pool_rows":1440,"pool_shape_counts":pool_shape,
        "pool_direction_rows":2880,"qualified_inverse_slots":reverse_qualified},
      "global_relation":{"forward_pairs":len(forward_pairs),"reverse_pairs":len(reverse_pairs),
        "exact_pair_set_equal":True,"forward_pair_sha256":fhash,"reverse_pair_sha256":rhash,
        "pool_receipts":len(pool_receipts),"pool_receipts_sha256":phash,
        "source_withdrawal_receipts":len(loss_rows),"source_withdrawal_sha256":lhash},
      "withdrawal":{"all_source_losses_recomputed":True,"total":str(total),
        "zero_ordinary_root_long_sources":len(zero),"zero_root_open_mass":str(open_mass)},
      "negative_controls":neg,
      "scope":"Complete finite source-pool relation only. Not a proof of all 21,600 receiver SW columns, all R52 recovery operations, the 720 zero-root restoration gap, or the arbitrary-n theorem."
    }

def main(inp,out):
    r=run(inp); Path(out).write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,sort_keys=True))
if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("usage: audit_r62_full_source_pool.py fixed-point.json report.json")
    try: main(sys.argv[1],sys.argv[2])
    except core.Reject as ex:
        print("R62_FULL_SOURCE_POOL_REJECT: "+str(ex),file=sys.stderr); sys.exit(1)
