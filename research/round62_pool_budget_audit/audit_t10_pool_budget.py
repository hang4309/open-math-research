#!/usr/bin/env python3
"""R62 audit of R25 T10 pool capacity versus ordinary receiver columns.

Reads only the two sealed artifacts. It does not import the fixed-point
producer, R21 producer, or any audited project module.
"""
import copy, hashlib, json, sys
from collections import defaultdict, Counter, deque
from fractions import Fraction as Q
from pathlib import Path

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
SEED_SHA = "4bf5f6ddfd463889bcf497c59c954aefd2dc8cf710accd77b93b20a1ba684f40"
FIXED_ZIP_SHA = "936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4"
SEED_ZIP_SHA = "53c92db12d0ced377097ab359fb1ee6dc199dbd1cb2e3621f51a848b1a271de2"
PRODUCER_BLOB = "8414f6f64cd8aa2edad910a9a8df6fc457db40c4"
R49_BLOB = "dee1b5068281992563b43b8ccf69fc18f84d2279"
R50_BLOB = "8b0b5c50e635966bdbd9cd9d5358545004218887"

CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER = {v:j for j,c in enumerate(SAT) for v in c}
SAT_F = {tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES = {(0,c[0]) for c in SAT}
C5 = {"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),
      "W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WEIGHTS = {"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},
 "V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},
 "X1":{v:Q(1,5) for v in C5["X1"]},"X2":{v:Q(1,5) for v in C5["X2"]}}

class AuditReject(Exception): pass
def reject(reason): raise AuditReject(reason)
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def fr(x): return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x): return (isinstance(x,str),str(x))
def F(x,y):
    if x==y: return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER: return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=="o": return isinstance(x,int) and 0<=x<12
    return False
def pair_key(p): return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def matching_key(m): return tuple(sorted((pair_key(p) for p in m),key=lambda p:tuple(map(atom,p))))
def cycle_key(c):
    c=tuple(map(fr,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def family(cs): return tuple(sorted((cycle_key(c) for c in cs),key=repr))
def physical_key(t):
    return (fr(t["root"]),family(t["odd_cycles"]),family(t["even_cycles"]),matching_key(t["matching"]))
def key_json(k):
    def ser(x): return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}
def phi(E): return sum((Q(len(c),2*(len(c)-1)) for c in E),Q(0))
def source_stats(q,m,e):
    n=len(q); A=phi(e)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in q for edge in m for z in edge)
    legal_patterns=double_absent=0
    for i in range(n):
        left,right=q[i-1],q[(i+1)%n]
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(left,x),F(right,y)
                legal_patterns+=int(a and b)
                double_absent+=int(not a and not b)
    D=2*legal_patterns
    if D!=4*(len(m)*n-r)+2*double_absent: reject("independent source degree identity")
    beta=Q(1,4*n*A); K=max(Q(0),Q(len(m))-Q(r,n))/A; W=D*beta
    return {"D_I":D,"r":r,"A":A,"beta":beta,"K":K,"W":W}
def inverse_slots(t):
    root=fr(t["root"]); even=tuple(tuple(map(fr,c)) for c in t["even_cycles"])
    matching=tuple(tuple(map(fr,p)) for p in t["matching"]); out=[]
    for ci,R in enumerate(even):
        other=tuple(c for j,c in enumerate(even) if j!=ci); n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]); path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=F(root,path[0]) and F(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)))
                m=matching+(block,); st=source_stats(q,m,other)
                qualified=legal and st["K"]>=1 and st["W"]>=1
                out.append({"component":ci,"length":n,"block_index":j,"direction":direction,
                    "block":block,"Q":q,"M":m,"E":other,"legal":legal,
                    "qualified":qualified,**st})
    return out
def perfect_matchings(left,edges):
    if not left: return [()]
    u=min(left); out=[]
    for v in sorted(left-{u}):
        if (u,v) in edges: out.extend([((u,v),)+tail for tail in perfect_matchings(left-{u,v},edges)])
    return out
def derive_signatures():
    sig={}
    for name,C in C5.items():
        for root,w in WEIGHTS[name].items():
            rem=set(C)-{root}
            edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and F(u,v)}
            found=perfect_matchings(rem,edges)
            if len(found)!=1: reject("R25 deletion matching nonunique")
            key=(root,matching_key(found[0]))
            if key in sig: reject("R25 positive signature collision")
            sig[key]=(name,w)
    if len(sig)!=19: reject("R25 positive signature count")
    return sig
def validate_pool_capacity(H,h):
    # The substantive R50 hypotheses are checked here; rho<=1 and post<=1
    # follow algebraically from these intervals and are not independent tests.
    if H<=0 or H>1: reject("R50 pool H out of range")
    if h<0 or h>1: reject("R50 pool h out of range")
    rho=max(Q(0),H+h-1)/H
    post=(1-rho)*H+h
    return rho,post

def root_oriented(cycle,root):
    c=tuple(cycle); i=c.index(root); return c[i:]+c[:i]
def check_pool_row(row,signatures):
    pk=physical_key(row["pool_key"]); root=pk[0]; matching=pk[3]
    sig=signatures.get((root,matching))
    if sig is None: reject("pool root/deletion signature absent")
    support,weight=sig
    slots=inverse_slots(row["pool_key"])
    if len(slots)!=36: reject("pool formal inverse slot count mismatch")
    qualified=[z for z in slots if z["qualified"]]
    H=sum((z["beta"]/z["W"] for z in qualified),Q(0))
    S0=sum((z["beta"] for z in slots if not z["legal"]),Q(0))
    SK=sum((z["beta"] for z in slots if z["legal"] and not z["qualified"]),Q(0))
    SW=sum((z["beta"]*(1-1/z["W"]) for z in qualified),Q(0))
    raw=sum((z["beta"] for z in slots),Q(0))
    if raw!=1 or H+S0+SK+SW!=1: reject("pool inverse ledger conservation")
    for field,value in (("H_t",H),("S0",S0),("SK",SK),("SW",SW)):
        if Q(row[field])!=value: reject("pool inverse ledger mismatch: "+field)
    if row["formal_inverse_slots"]!=36 or row["qualified_inverse_slots"]!=len(qualified):
        reject("pool inverse slot count receipt mismatch")
    if row["endpoint_illegal_slots"]!=sum(not z["legal"] for z in slots):
        reject("pool endpoint-illegal count mismatch")
    if row["legal_but_KW_unqualified_slots"]!=sum(z["legal"] and not z["qualified"] for z in slots):
        reject("pool K/W-unqualified count mismatch")
    directions=row.get("R25_directions")
    if not isinstance(directions,list) or len(directions)!=2: reject("R25 direction count mismatch")
    forward=root_oriented(C5[support],root)
    reverse=root_oriented(tuple(reversed(C5[support])),root)
    if reverse!=(root,)+tuple(reversed(forward[1:])): reject("R25 reverse definition mismatch")
    for i,d in enumerate(directions):
        if d.get("direction_index")!=i: reject("R25 direction index mismatch")
        if d.get("root")!=root or Q(d.get("root_weight"))!=weight:
            reject("R25 root/weight mismatch")
        if tuple(d.get("directed_R25_cycle",[]))!=(forward if i==0 else reverse):
            reject("R25 opposite direction mismatch")
        if physical_key(d.get("generated_physical_target_key",{}))!=pk:
            reject("R25 target physical key mismatch")
    h=sum((Q(d["root_weight"]) for d in directions),Q(0))
    if Q(row["h_t"])!=h: reject("pool aggregate h mismatch")
    rho,post=validate_pool_capacity(H,h)
    if Q(row["rho_t"])!=rho: reject("pool rho mismatch")
    if Q(row["post_withdrawal_load"])!=post: reject("pool post-withdrawal mismatch")
    return {"pool_id":row["pool_id"],"physical_key_sha256":hashlib.sha256(
        json.dumps(key_json(pk),sort_keys=True,separators=(",",":")).encode()).hexdigest(),
        "support":support,"root":root,"formal_slots":36,"qualified_slots":len(qualified),
        "H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),"h":str(h),
        "rho":str(rho),"post_withdrawal_load":str(post),"R50_unit_capacity": "1",
        "R50_pool_margin":str(1-post),
        "receiver_only_SW_headroom_diagnostic":str(1-S0-SK),
        "counterfactual_excess_if_receiver_SW_cap_misapplied":str(post-(1-S0-SK))}
def check_global_partition(data):
    pools=data["pool_keys"]; receivers=data["receiver_columns"]; edges=data["actual_recovery_edges"]
    pkeys={physical_key(p["pool_key"]) for p in pools}
    rkeys={physical_key(r["receiver_key"]) for r in receivers}
    if len(pkeys)!=len(pools): reject("duplicate full physical pool key")
    if len(rkeys)!=len(receivers): reject("duplicate full physical receiver key")
    if pkeys & rkeys: reject("pool/ordinary-receiver physical-key overlap")
    if len(edges)!=46080: reject("actual recovery edge count mismatch")
    edgekeys={physical_key(e["receiver_key"]) for e in edges}
    if edgekeys!=rkeys: reject("recovery-edge/receiver-column key set mismatch")
    if edgekeys & pkeys: reject("actual recovery edge targets active R25 pool")
    if len(pools)!=1440 or len(receivers)!=21600: reject("pool/receiver population count mismatch")
    # Receiver columns have h_t=0 by physical-key disjointness. Check their
    # own original R50 load and the stronger R21 S_W admission gate.
    for r in receivers:
        H=Q(r["H_t"]); S0=Q(r["S0"]); SK=Q(r["SK"]); SW=Q(r["SW"]); delta=Q(r["Delta_t"])
        if H+S0+SK+SW!=1: reject("ordinary receiver inverse ledger conservation")
        if H+delta>1: reject("ordinary receiver unit capacity exceeded")
        if delta>SW: reject("ordinary receiver R21 S_W headroom exceeded")
    return {"pool_count":len(pools),"ordinary_receiver_count":len(receivers),
        "pool_receiver_intersection":0,"actual_recovery_edges":len(edges),
        "ordinary_receiver_delta_le_SW":True,"ordinary_receiver_H_plus_Delta_le_1":True}
def check_zero_root_open(data):
    rows=data["zero_ordinary_root_long_rows"]["rows"]
    if len(rows)!=720: reject("zero-ordinary-root row count mismatch")
    mass=sum((Q(r["source_loss"]) for r in rows),Q(0))
    if mass!=Q(1440,43): reject("zero-ordinary-root open loss mismatch")
    ids={r["source_id"] for r in rows}
    edges=[e for e in data["actual_recovery_edges"] if e["source_id"] in ids]
    if edges: reject("zero-ordinary-root rows unexpectedly have actual R52 edges")
    if Q(data["mass_reconciliation"]["unrestored_mass"])!=mass:
        reject("global unrecovered mass does not match zero-root open rows")
    return {"zero_ordinary_root_long_rows":len(rows),"unrestored_mass_OPEN":str(mass),
            "actual_recovery_edges_for_these_rows":0}
def seed_pool_key(seed):
    rows=seed["pool_inverse_scan"]["per_pool_ledgers"]
    if len(rows)!=4: reject("sealed four-pool seed count mismatch")
    return rows[0]["pool_key"]
def run_positive(fixed,seed):
    sig=derive_signatures()
    pools=fixed["pool_keys"]
    if len(pools)!=1440: reject("fixed-point pool count mismatch")
    rows=[check_pool_row(p,sig) for p in pools]
    first_seed=seed_pool_key(seed); seedkey=physical_key(first_seed)
    hits=[p for p in pools if physical_key(p["pool_key"])==seedkey]
    if len(hits)!=1: reject("first sealed seed pool not found uniquely")
    seedrow=hits[0]
    if seedrow["S0"]!="12/47" or seedrow["SK"]!="3/47" or seedrow["SW"]!="94357/311234":
        reject("sealed first seed pool S0/SK/SW mismatch")
    if seedrow["h_t"]!="1" or seedrow["rho_t"]!="1" or seedrow["post_withdrawal_load"]!="1":
        reject("sealed first seed pool post-withdrawal mismatch")
    # Rebuild the least fixed-point reachability relation from the sealed
    # pool/source incidence table, starting from this one seed pool only.
    source_by_id={z["source_id"]:z for z in fixed["source_rows"]}
    pool_to_sources=defaultdict(set)
    for inc in fixed["pool_inverse_incidences"]:
        pool_to_sources[inc["pool_id"]].add(inc["source_id"])
    reached_pools={seedrow["pool_id"]}; reached_sources=set(); queue=deque([seedrow["pool_id"]])
    while queue:
        pid=queue.popleft()
        for sid in pool_to_sources[pid]:
            if sid in reached_sources: continue
            reached_sources.add(sid)
            if sid not in source_by_id: reject("pool incidence references absent source row")
            for nxt in source_by_id[sid]["P_s_pool_ids"]:
                if nxt not in reached_pools:
                    reached_pools.add(nxt); queue.append(nxt)
    if len(reached_pools)!=1440 or len(reached_sources)!=5760:
        reject("single seed pool does not reach the full sealed fixed point")
    partition=check_global_partition(fixed)
    openmass=check_zero_root_open(fixed)
    profiles=Counter((r["H"],r["S0"],r["SK"],r["SW"],r["h"],r["rho"],r["post_withdrawal_load"]) for r in rows)
    if len(profiles)!=1: reject("T10 pool ledger profile is not uniform")
    # The R25 pool capacity is the R50 unit target capacity. The 1-S0-SK
    # quantity is recorded only as a receiver-specific diagnostic; it is not
    # imposed on pool keys, which are disjoint from every ordinary receiver.
    return {"schema":"r62-t10-pool-budget-audit-v1",
      "input_sha256":{"fixed_point_member":FIXED_SHA,"seed_batch_member":SEED_SHA},
      "source_blobs":{"fixed_point_generator":PRODUCER_BLOB,"R49_definition":R49_BLOB,"R50_definition":R50_BLOB},
      "seed_pool":{"pool_id":seedrow["pool_id"],"physical_key":seedrow["pool_key"],
        "H_t":seedrow["H_t"],"S0":seedrow["S0"],"SK":seedrow["SK"],"SW":seedrow["SW"],
        "two_R25_directions":[{"direction_index":d["direction_index"],"root_weight":d["root_weight"],
          "directed_R25_cycle":d["directed_R25_cycle"],
          "generated_target_equals_pool_key":d["generated_physical_target_key"]==seedrow["pool_key"]}
          for d in seedrow["R25_directions"]],
        "h_t":seedrow["h_t"],"rho_t":seedrow["rho_t"],"post_withdrawal_load":seedrow["post_withdrawal_load"],
        "R50_pool_capacity":"1","R50_pool_margin":"0",
        "receiver_only_SW_headroom":"32/47",
        "counterfactual_excess_if_misapplied":"15/47"},
      "all_pools":{"count":len(rows),"unique_profiles":len(profiles),
        "profile_counts":{str(k):v for k,v in profiles.items()},
        "pool_ledgers":rows},
      "physical_resource_partition":partition,
      "single_seed_reachability":{"seed_pool_id":seedrow["pool_id"],
        "reachable_pool_count":len(reached_pools),"reachable_source_row_count":len(reached_sources),
        "reaches_entire_sealed_fixed_point":True},
      "zero_root_open_mass":openmass,
      "interpretation":{"R49_R50_root_weight_semantics":"Each directed C5 source assigns its stated root weight to each matching active group pool; the two opposite directed sources each map to the same full physical pool key. For T10 the per-pool contributions are 1/2+1/2=1, not a single 1/2 split over four different pool targets.",
        "pool_budget":"For h_t>0 the R50 pool formula is H_t*(1-rho_t)+h_t<=1. The pool and ordinary receiver physical-key sets are disjoint, as R50 requires for A_s.",
        "receiver_budget":"Ordinary receiver columns have h_t=0. Their own H/S0/SK/SW ledger and R21 S_W headroom apply to their distinct physical keys.",
        "not_a_counterexample":"The value 15/47 is the arithmetic gap obtained by applying the ordinary-receiver S_W-only headroom 1-S0-SK to an active pool. That cross-role comparison is not a common-capacity violation because no physical key is both an active pool and an ordinary receiver."}}
def expect_reject(name,fn,reason):
    try: fn()
    except AuditReject as e:
        if str(e)!=reason: reject(name+" wrong rejection reason: "+str(e))
        return {"name":name,"exit_code":1,"reason":str(e),"no_traceback":True}
    reject(name+" mutation was accepted")
def mutation_tests(fixed,sig):
    pool=next(p for p in fixed["pool_keys"] if p["pool_id"]==120)
    tests=[]
    m=copy.deepcopy(pool);m["R25_directions"].pop()
    tests.append(expect_reject("missing_R25_direction",lambda:check_pool_row(m,sig),"R25 direction count mismatch"))
    m=copy.deepcopy(pool);m["pool_key"]["root"]=9
    tests.append(expect_reject("wrong_pool_root",lambda:check_pool_row(m,sig),"pool root/deletion signature absent"))
    m=copy.deepcopy(pool);m["R25_directions"][0]["directed_R25_cycle"]=list(reversed(m["R25_directions"][0]["directed_R25_cycle"]))
    tests.append(expect_reject("reversed_R25_cycle",lambda:check_pool_row(m,sig),"R25 opposite direction mismatch"))
    m=copy.deepcopy(fixed);m["actual_recovery_edges"].pop()
    tests.append(expect_reject("missing_recovery_edge",lambda:check_global_partition(m),"actual recovery edge count mismatch"))
    m=copy.deepcopy(fixed);m["receiver_columns"][0]["receiver_key"]=copy.deepcopy(pool["pool_key"])
    tests.append(expect_reject("pool_receiver_overlap",lambda:check_global_partition(m),"pool/ordinary-receiver physical-key overlap"))
    H=Q(pool["H_t"])
    tests.append(expect_reject("pool_h_out_of_range_function_only",lambda:validate_pool_capacity(H,Q(2)),"R50 pool h out of range"))
    # Exercise the real row-acceptance path: change the derived signature's
    # per-direction root weight and both direction records consistently.
    m=copy.deepcopy(pool)
    pk=physical_key(m["pool_key"]);sig_key=(pk[0],pk[3])
    mutated=copy.deepcopy(sig)
    if sig_key not in mutated:reject("signature mutation target absent")
    support,_=mutated[sig_key];mutated[sig_key]=(support,Q(1))
    for d in m["R25_directions"]:d["root_weight"]="1"
    m["h_t"]="2"
    tests.append(expect_reject("signature_weight_h2_data_path",lambda:check_pool_row(m,mutated),"R50 pool h out of range"))
    return {"positive_input_mutations":tests,"all_seven_rejected":len(tests)==7}
def main(fixed_path,seed_path,out_path):
    if sha(fixed_path)!=FIXED_SHA: reject("fixed-point member SHA mismatch")
    if sha(seed_path)!=SEED_SHA: reject("seed-batch member SHA mismatch")
    fixed=json.load(open(fixed_path,encoding="utf-8"));seed=json.load(open(seed_path,encoding="utf-8"))
    report=run_positive(fixed,seed)
    report["negative_controls"]=mutation_tests(fixed,derive_signatures())
    Path(out_path).write_text(json.dumps(report,sort_keys=True,separators=(",",":"))+"\n",encoding="utf-8")
    print("R62_T10_POOL_BUDGET_ACCEPT",json.dumps({
      "seed_pool_id":report["seed_pool"]["pool_id"],"seed_S0":report["seed_pool"]["S0"],
      "seed_SK":report["seed_pool"]["SK"],"seed_h":report["seed_pool"]["h_t"],
      "seed_rho":report["seed_pool"]["rho_t"],"seed_post":report["seed_pool"]["post_withdrawal_load"],
      "pool_count":report["all_pools"]["count"],"receiver_count":report["physical_resource_partition"]["ordinary_receiver_count"],
      "pool_receiver_intersection":report["physical_resource_partition"]["pool_receiver_intersection"],
      "counterfactual_15_over_47_not_applicable":True,"unrestored_mass_OPEN":report["zero_root_open_mass"]["unrestored_mass_OPEN"],
      "seven_mutations_rejected":report["negative_controls"]["all_seven_rejected"]},sort_keys=True))
if __name__=="__main__":
    if len(sys.argv)!=4: reject("usage fixed-point.json seed-batch.json output.json")
    try: main(*sys.argv[1:])
    except AuditReject as e:
        print("R62_T10_POOL_BUDGET_REJECT: "+str(e),file=sys.stderr);sys.exit(1)
    except Exception as e:
        print("R62_T10_POOL_BUDGET_CRASH: "+type(e).__name__+": "+str(e),file=sys.stderr);sys.exit(2)
