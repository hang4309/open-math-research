#!/usr/bin/env python3
"""Independent R62 reconstruction for structurally distinct source 1440."""
import hashlib, json, sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
SOURCE_ID = 1440
SAT = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER = {v:j for j,c in enumerate(SAT) for v in c}
SAT_F = {tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES = {(0,c[0]) for c in SAT}
CORE_F = {tuple(sorted(e)) for e in {
 (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
 (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
C5 = {"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),
      "W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WT = {"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},
      "V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},
      "X1":{v:Q(1,5) for v in C5["X1"]},"X2":{v:Q(1,5) for v in C5["X2"]}}

class Reject(Exception): pass
def need(ok, msg):
    if not ok: raise Reject(msg)
def fr(x): return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x): return (isinstance(x,str), str(x))
def F(x,y):
    if x == y: return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER: return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=="o": return isinstance(x,int) and 0<=x<12
    return False
def pairkey(p): return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def matching_key(m): return tuple(sorted((pairkey(p) for p in m),key=lambda p:tuple(map(atom,p))))
def cycle_key(c):
    c=tuple(map(fr,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def family_key(cs): return tuple(sorted((cycle_key(c) for c in cs),key=repr))
def physical_key(t):
    return (fr(t["root"]),family_key(t["odd_cycles"]),family_key(t["even_cycles"]),matching_key(t["matching"]))
def source_key(q,m,e): return (tuple(map(fr,q)),matching_key(m),family_key(e))
def phi(e): return sum((Q(len(c),2*(len(c)-1)) for c in e),Q(0))
def stats(q,m,e):
    n=len(q); A=phi(e)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in q for p in m for z in p)
    lp=da=0
    for i in range(n):
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(q[i-1],x),F(q[(i+1)%n],y)
                lp += int(a and b); da += int(not a and not b)
    D=2*lp
    need(D==4*(len(m)*n-r)+2*da,"source degree identity")
    beta=Q(1,4*n*A); K=max(Q(0),Q(len(m))-Q(r,n))/A; W=D*beta
    return {"D":D,"beta":beta,"K":K,"W":W,"f":beta/W if W else Q(0)}
def perfect(left, edges):
    if not left: return [()]
    u=min(left); out=[]
    for v in sorted(left-{u}):
        if (u,v) in edges: out.extend([((u,v),)+tail for tail in perfect(left-{u,v},edges)])
    return out
def make_signatures():
    out={}
    for name,C in C5.items():
        for root,w in WT[name].items():
            rem=set(C)-{root}
            edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and F(u,v)}
            ms=perfect(rem,edges)
            need(len(ms)==1,"R25 deletion matching not unique")
            key=(root,matching_key(ms[0]))
            need(key not in out,"R25 signature collision")
            out[key]=(name,w,C)
    need(len(out)==19,"R25 signature count")
    return out
SIG=make_signatures()
def r25_outputs(q,m,odd,e,pair):
    root=q[0]; path=tuple(q[1:]); out=[]
    for endpoint_order,(x,y) in enumerate((tuple(pair),tuple(pair)[::-1])):
        if F(path[-1],x) and F(y,path[0]):
            cycle=path+(x,y)
            for direction,directed in enumerate((cycle,tuple(reversed(cycle)))):
                t={"root":root,"odd_cycles":[list(c) for c in odd],
                   "even_cycles":[list(c) for c in e]+[list(directed)],
                   "matching":[list(p) for p in m if pairkey(p)!=pairkey(pair)]}
                out.append((physical_key(t),endpoint_order,direction,directed))
    return out
def reconstruct_source_pools(q,m,odd,e):
    targets=set(); operations=[]
    for i,root in enumerate(q):
        qr=q[i:]+q[:i]
        for mi,pair in enumerate(m):
            residual=matching_key(p for p in m if pairkey(p)!=pairkey(pair))
            signature=SIG.get((root,residual))
            if signature is None: continue
            name,w,C=signature
            generated=r25_outputs(qr,m,odd,e,pair)
            need(len(generated)==4 and len({x[0] for x in generated})==4,
                 "R25 source operation must generate four distinct full physical keys")
            targets.update(x[0] for x in generated)
            operations.append({"root":root,"support":name,"weight":w,"matching_index":mi,
                               "borrowed_pair":pair,"directions":generated})
    return targets,operations
def inverse_slots(t):
    root=fr(t["root"]); ev=tuple(tuple(map(fr,c)) for c in t["even_cycles"])
    m=tuple(tuple(map(fr,p)) for p in t["matching"]); out=[]
    for ci,R in enumerate(ev):
        other=tuple(c for j,c in enumerate(ev) if j!=ci); n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]); path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=F(root,path[0]) and F(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)))
                mm=m+(block,); z=stats(q,mm,other)
                out.append({"Q":q,"M":mm,"E":other,"block":block,"component_index":ci,"block_index":j,"direction":direction,
                            "legal":legal,"qualified":legal and z["K"]>=1 and z["W"]>=1,**z})
    return out
def source_identity_from_row(r):
    k=r["source_key"]
    return source_key(k["Q"],k["matching"],k["retained_even"])
def long_ordinary_outputs(q,m,odd,e):
    # R52 §3: G_s consists of ordinary vertices with two ordinary cyclic neighbours.
    roots=[]
    for i,root in enumerate(q):
        pred,succ=q[(i-1)%len(q)],q[(i+1)%len(q)]
        ordinary=lambda v: isinstance(v,tuple) and bool(v) and v[0]=="o"
        if ordinary(root) and ordinary(pred) and ordinary(succ):
            roots.append((i,root,pred,succ))
    need(len(roots)==1,"R52 G_s root is not uniquely determined")
    out=[]
    for i,root,pred,succ in roots:
        path=[v for j,v in enumerate(q) if j!=i]
        pred_index=path.index(pred)
        for pair in m:
            for endpoint_order,(x,y) in enumerate((tuple(pair),tuple(pair)[::-1])):
                need(F(pred,x) and F(y,succ),"R52 ordinary-root endpoint direction not F-legal")
                cycle=path[:pred_index+1]+[x,y]+path[pred_index+1:]
                forward=cycle_key(cycle)
                for direction,directed in enumerate((forward,cycle_key(list(reversed(forward))))):
                    target={"root":root,"odd_cycles":[list(c) for c in odd],
                            "even_cycles":[list(c) for c in e]+[list(directed)],
                            "matching":[list(p) for p in m if pairkey(p)!=pairkey(pair)]}
                    out.append({"key":physical_key(target),"root":root,"borrowed_pair":pairkey(pair),
                                "endpoint_order":endpoint_order,"direction":direction,
                                "directed_even":directed,"target":target})
    need(len(out)==12 and len({x["key"] for x in out})==12,"R52 ordinary-root output cardinality/uniqueness")
    return roots[0][1],out,[x[1] for x in roots]
def edge_identity(root,pair,endpoint_order,direction,target,kind):
    return (fr(root),pairkey(pair),endpoint_order,direction,target,kind)
def exact_assoc(expected, actual, label):
    need(len(actual)==len(set(actual)),label+": duplicate bidirectional association")
    need(set(expected)==set(actual),label+": missing or wrong bidirectional association")
def main(fixed_path,report_path):
    raw=Path(fixed_path).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==FIXED_SHA,"fixed-point input SHA mismatch")
    d=json.loads(raw)
    src=next(x for x in d["source_rows"] if x["source_id"]==SOURCE_ID)
    k=src["source_key"]; q=tuple(map(fr,k["Q"]))
    m=tuple(tuple(map(fr,p)) for p in k["matching"])
    e=tuple(tuple(map(fr,c)) for c in k["retained_even"])
    z=stats(q,m,e); f=z["f"]
    need(z["D"]==88 and z["K"]==Q(51,47) and z["W"]==Q(66,47)
         and z["beta"]==Q(3,188) and f==Q(1,88)
         and Q(src["f_s"])==f and Q(src["source_loss"])==Q(1,22),
         "source 1440 exact R21 signature mismatch")
    P,ops=reconstruct_source_pools(q,m,SAT,e)
    pools={physical_key(x["pool_key"]):x for x in d["pool_keys"]}
    need(len(P)==4 and P.issubset(pools),"source -> pool full physical-key reconstruction mismatch")
    pids=sorted(pools[x]["pool_id"] for x in P)
    need(pids==sorted(src["P_s_pool_ids"])==[95,119,120,121],"source -> pool ID cross-check mismatch")
    need(len(ops)==1 and ops[0]["root"]==10 and ops[0]["support"]=="T"
         and ops[0]["weight"]==Q(1,2),"selected positive R25 source signature mismatch")
    by_source_key={}
    for row in d["source_rows"]:
        ident=source_identity_from_row(row)
        need(ident not in by_source_key,"duplicate complete source physical key")
        by_source_key[ident]=row
    incidences=defaultdict(list)
    for row in d["pool_inverse_incidences"]: incidences[row["pool_id"]].append(row)
    reverse_receipts=[]; withdrawal=Q(0)
    for pkey in sorted(P,key=repr):
        prow=pools[pkey]; pid=prow["pool_id"]; slots=inverse_slots(prow["pool_key"])
        need(len(slots)==36,"pool inverse slot count mismatch")
        qualified=[x for x in slots if x["qualified"]]
        rebuilt=[]
        for slot in qualified:
            ident=source_key(slot["Q"],slot["M"],slot["E"])
            need(ident in by_source_key,"qualified inverse slot has no complete source row")
            rebuilt.append(by_source_key[ident])
        rebuilt_ids=[x["source_id"] for x in rebuilt]
        exact_assoc(rebuilt_ids,list(prow["inverse_source_ids"]),f"pool {pid} inverse_source_ids")
        rows=incidences[pid]; incidence_ids=[x["source_id"] for x in rows]
        exact_assoc(rebuilt_ids,incidence_ids,f"pool {pid} pool_inverse_incidences")
        need(len(qualified)==16 and len(rows)==16,"pool qualified incidence count mismatch")
        slot_by_id={by_source_key[source_key(x["Q"],x["M"],x["E"])]["source_id"]:x for x in qualified}
        for ir in rows:
            sr=by_source_key[source_identity_from_row(ir)]
            need(sr["source_id"]==ir["source_id"] and ir["pool_key"]==prow["pool_key"],
                 f"pool {pid} association full-key mismatch")
            slot=slot_by_id[ir["source_id"]]
            need(Q(ir["inverse_slot"]["f_s"])==slot["f"] and
                 ir["inverse_slot"]["direction"]==slot["direction"] and
                 ir["inverse_slot"]["component_index"]==slot["component_index"] and
                 ir["inverse_slot"]["block_index"]==slot["block_index"] and
                 pairkey(ir["inverse_slot"]["borrowed_block"])==pairkey(slot["block"]),
                 f"pool {pid} inverse-slot receipt mismatch")
        source_hits=[x for x in qualified if source_key(x["Q"],x["M"],x["E"])==source_identity_from_row(src)]
        need(len(source_hits)==1 and source_hits[0]["f"]==f,"source 1440 pool -> source unique inverse mismatch")
        H=sum((x["beta"]/x["W"] for x in qualified),Q(0))
        S0=sum((x["beta"] for x in slots if not x["legal"]),Q(0))
        SK=sum((x["beta"] for x in slots if x["legal"] and not x["qualified"]),Q(0))
        SW=sum((x["beta"]*(1-1/x["W"]) for x in qualified),Q(0))
        need(H+S0+SK+SW==1 and sum((x["beta"] for x in slots),Q(0))==1,
             f"pool {pid} inverse ledger conservation")
        dirs=prow["R25_directions"]
        need(len(dirs)==2,"pool must have two actual directed R25 records")
        expected_cycles=[]
        C=C5["T"]
        for seq in (C,tuple(reversed(C))):
            j=seq.index(10); expected_cycles.append(seq[j:]+seq[:j])
        got_cycles=[tuple(x["directed_R25_cycle"]) for x in dirs]
        need(got_cycles==expected_cycles,f"pool {pid} directed R25 cycles mismatch")
        for dr in dirs:
            need(physical_key(dr["generated_physical_target_key"])==pkey and
                 Q(dr["root_weight"])==Q(1,2),"pool R25 direction full target/weight mismatch")
        h=sum((Q(x["root_weight"]) for x in dirs),Q(0))
        rho=max(Q(0),H+h-1)/H
        need(H==Q(2501,6622) and h==1 and Q(prow["h_t"])==h and
             rho==1 and Q(prow["rho_t"])==rho,"pool H/h/rho mismatch")
        withdrawal+=rho*f
        reverse_receipts.append({"pool_id":pid,"formal_slots":36,"qualified_sources":len(qualified),
             "source_1440_unique_inverse":True,"H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
             "h":str(h),"rho":str(rho),"source_f_st":str(f),"source_withdrawal":str(rho*f),
             "qualified_source_ids_sha256":hashlib.sha256(",".join(map(str,sorted(rebuilt_ids))).encode()).hexdigest()})
    need(withdrawal==Q(1,22),"source 1440 exact withdrawal mismatch")
    root,rebuilt_edges,ordinary_roots=long_ordinary_outputs(q,m,SAT,e)
    need(root==("o",6) and ordinary_roots==[("o",6)],"R52 G_s root mismatch")
    expected={edge_identity(x["root"],x["borrowed_pair"],x["endpoint_order"],x["direction"],x["key"],"long-ordinary") for x in rebuilt_edges}
    stored=[x for x in d["actual_recovery_edges"] if x["source_id"]==SOURCE_ID]
    need(len(stored)==12,"stored source 1440 edge count mismatch")
    actual=set()
    for x in stored:
        op=x["operation"]; target=physical_key(x["receiver_key"])
        actual.add(edge_identity(op["root"],op["borrowed_pair"],op["endpoint_order"],
                                 op["directed_output_direction"],target,op["kind"]))
        need(source_identity_from_row({"source_key":x["source_key"]})==source_identity_from_row(src),
             "stored recovery edge complete source key mismatch")
        need(Q(x["source_f_s"])==f and Q(x["source_loss"])==withdrawal,
             "stored recovery edge source mass mismatch")
        need(Q(x["per_exit_restore"])==withdrawal/Q(12),
             "stored recovery edge per-exit mass mismatch")
        all_receiver_slots=inverse_slots(x["receiver_key"]); rs=x["receiver_inverse_slot"]
        match=[v for v in all_receiver_slots if v["qualified"] and
               v["component_index"]==rs["component_index"] and
               v["block_index"]==rs["block_index"] and v["direction"]==rs["direction"]]
        need(len(match)==1,"recovery receiver inverse-slot physical identity not unique")
        v=match[0]
        need(pairkey(v["block"])==pairkey(rs["block"]) and v["D"]==rs["D_I"] and
             v["K"]==Q(rs["K"]) and v["W"]==Q(rs["W"]) and v["beta"]==Q(rs["beta"]) and
             v["f"]==Q(rs["f_s"]) and v["legal"]==rs["endpoint_legal"],
             "recovery receiver inverse-slot recomputation mismatch")
        directed=cycle_key(op["directed_even"])
        need(directed==cycle_key(x["receiver_key"]["even_cycles"][-1]),
             "stored directed recovery target orientation mismatch")
    exact_assoc(expected,actual,"source 1440 actual directed recovery edge set")
    pi=Q(1,len(rebuilt_edges)); per=withdrawal*pi
    restored=sum((Q(x["per_exit_restore"]) for x in stored),Q(0)); residual=withdrawal-restored
    need(pi==Q(1,12) and per==Q(1,264) and restored==withdrawal and residual==0,
         "source 1440 withdrawal/restoration conservation mismatch")
    expected_ids=pids
    forward_ids=expected_ids.copy(); forward_ids.pop(); forward_reject=False
    try: exact_assoc(expected_ids,forward_ids,"source forward P_s")
    except Reject as ex: need("missing or wrong" in str(ex),"wrong forward-association rejection"); forward_reject=True
    forward_dup=expected_ids.copy(); forward_dup.append(forward_dup[0]); duplicate_forward_reject=False
    try: exact_assoc(expected_ids,forward_dup,"source forward P_s")
    except Reject as ex: need("duplicate" in str(ex),"wrong duplicate forward-association rejection"); duplicate_forward_reject=True
    reverse_missing_ids=expected_ids.copy(); reverse_missing_ids.pop(); reverse_reject=False
    try: exact_assoc(expected_ids,reverse_missing_ids,"source reverse P_s")
    except Reject as ex: need("missing or wrong" in str(ex),"wrong reverse-association rejection"); reverse_reject=True
    reverse_ids=expected_ids.copy(); reverse_ids.append(reverse_ids[0]); duplicate_reject=False
    try: exact_assoc(expected_ids,reverse_ids,"source reverse P_s")
    except Reject as ex: need("duplicate" in str(ex),"wrong duplicate-association rejection"); duplicate_reject=True
    bad_target=set(actual); one=next(iter(bad_target)); bad_target.remove(one)
    wrong_key=list(one); wrong_key[4]=("wrong-physical-target",); bad_target.add(tuple(wrong_key)); target_reject=False
    try: exact_assoc(expected,bad_target,"mutated recovery target")
    except Reject as ex: need("missing or wrong" in str(ex),"wrong target rejection"); target_reject=True
    flipped=set(actual); one=next(iter(flipped)); flipped.remove(one)
    vals=list(one); vals[3]=1-vals[3]; flipped.add(tuple(vals)); direction_reject=False
    try: exact_assoc(expected,flipped,"mutated recovery direction")
    except Reject as ex: need("missing or wrong" in str(ex),"wrong direction rejection"); direction_reject=True
    need(all((forward_reject,duplicate_forward_reject,reverse_reject,duplicate_reject,target_reject,direction_reject)),
         "one or more negative controls did not reject")
    report={"source_id":SOURCE_ID,"source_key":k,"D_I":z["D"],"K":str(z["K"]),"W":str(z["W"]),
      "beta":str(z["beta"]),"f_s":str(f),"source_support":"T","selected_R25_root":10,
      "selected_R25_per_direction_weight":"1/2","source_to_pool_ids":pids,
      "source_to_pool_count":len(P),"pool_to_source_receipts":reverse_receipts,
      "withdrawal":str(withdrawal),"long_ordinary_roots":[list(v) for v in ordinary_roots],
      "actual_recovery_edges_rebuilt":len(rebuilt_edges),"actual_recovery_edges_matched":len(stored),
      "pi":str(pi),"restore_per_edge":str(per),"restored":str(restored),"residual":str(residual),
      "negative_controls":{"missing_forward_association_rejected":forward_reject,
        "duplicate_forward_association_rejected":duplicate_forward_reject,
        "duplicate_reverse_association_rejected":duplicate_reject,
        "missing_reverse_association_rejected":reverse_reject,
        "wrong_recovery_target_rejected":target_reject,"wrong_recovery_direction_rejected":direction_reject},
      "scope_note":"One structurally distinct nonzero-root source reconstructed from raw source key, R25 signatures and full directed physical keys; not a global 21,600-column or all-source proof."}
    Path(report_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("usage: audit_r62_source1440.py fixed-point.json report.json")
    try: main(*sys.argv[1:])
    except Reject as ex:
        print("R62_SOURCE1440_REJECT: "+str(ex),file=sys.stderr);sys.exit(1)
