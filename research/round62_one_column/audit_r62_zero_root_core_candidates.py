#!/usr/bin/env python3
"""One zero-ordinary-root long source: R52 candidates and exact inverse columns."""
import hashlib, json, sys
from fractions import Fraction as Q
from pathlib import Path
EXPECTED_PROJECTION_SHA="3f87efce076c172e644eef00e40d7e55fc5cf37d0701ffd486d7224f7e1b5196"
SOURCE_ID=3240
CORE_F={tuple(sorted(e)) for e in {
(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER={v:j for j,c in enumerate(SAT) for v in c}
SAT_F={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES={(0,c[0]) for c in SAT}
C5={"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),
    "W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WEIGHTS={"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},
 "V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},
 "X1":{v:Q(1,5) for v in C5["X1"]},"X2":{v:Q(1,5) for v in C5["X2"]}}
def freeze(x): return tuple(freeze(y) for y in x) if isinstance(x,list) else x
def atom(x): return (isinstance(x,str),str(x))
def F(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER:return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0]=="o":
        return isinstance(x,int) and x in range(12)
    return False
def pair_key(p): return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom))
def matching_key(m): return tuple(sorted((pair_key(p) for p in m),key=lambda p:tuple(map(atom,p))))
def cycle_key(c):
    c=tuple(map(freeze,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def family(cs): return tuple(sorted((cycle_key(c) for c in cs),key=repr))
def pkey(t): return (freeze(t["root"]),family(t["odd_cycles"]),family(t["even_cycles"]),matching_key(t["matching"]))
def key_json(k):
    def ser(x): return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}
def source_key(q,m,e): return (tuple(map(freeze,q)),matching_key(m),family(e))
def source_json(k):
    def ser(x): return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"Q":ser(k[0]),"matching":[ser(p) for p in k[1]],"retained_even":[ser(c) for c in k[2]]}
def phi(cs): return sum((Q(len(c),2*(len(c)-1)) for c in cs),Q(0))
def stats(q,m,e):
    n=len(q); A=phi(e)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in q for edge in m for z in edge)
    good=double=0
    for i in range(n):
        left,right=q[i-1],q[(i+1)%n]
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(left,x),F(right,y)
                good+=int(a and b); double+=int(not a and not b)
    D=2*good; beta=Q(1,4*n*A); K=max(Q(0),Q(len(m))-Q(r,n))/A; W=D*beta
    assert D==4*(len(m)*n-r)+2*double
    return {"D_I":D,"r":r,"J":double,"beta":beta,"K":K,"W":W,"f_s":beta/W if W else None}
def inverse_slots(t):
    root=freeze(t["root"]); even=tuple(tuple(map(freeze,c)) for c in t["even_cycles"])
    m=tuple(tuple(map(freeze,p)) for p in t["matching"]); out=[]
    for ci,R in enumerate(even):
        other=tuple(c for j,c in enumerate(even) if j!=ci); n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]); path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=F(root,path[0]) and F(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)))
                mm=m+(block,); st=stats(q,mm,other)
                qualified=legal and st["K"]>=1 and st["W"]>=1
                out.append({"component_index":ci,"even_length":n,"block_index":j,
                    "block":block,"direction":direction,"Q":q,"matching":mm,
                    "retained_even":other,"endpoint_legal":legal,"K_W_qualified":qualified,**st})
    return out
def forward(q,m,odd,e,pair):
    root=q[0]; path=tuple(q[1:]); out=[]
    for endpoint_order,(x,y) in enumerate((tuple(pair),tuple(pair)[::-1])):
        if F(path[-1],x) and F(y,path[0]):
            cyc=path+(x,y)
            for direction,directed in enumerate((cyc,tuple(reversed(cyc)))):
                t={"root":root,"odd_cycles":[list(c) for c in odd],
                   "even_cycles":[list(c) for c in e]+[list(directed)],
                   "matching":[list(z) for z in m if pair_key(z)!=pair_key(pair)]}
                out.append({"key":pkey(t),"endpoint_order":endpoint_order,
                            "direction":direction,"directed_even":directed})
    return out
def derive_signatures():
    sig={}
    for name,support in C5.items():
        for root,weight in WEIGHTS[name].items():
            rem=set(support)-{root}; edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and F(u,v)}
            def rec(left):
                if not left:return [()]
                u=min(left); ans=[]
                for v in sorted(left-{u}):
                    if (u,v) in edges: ans.extend([((u,v),)+tail for tail in rec(left-{u,v})])
                return ans
            sols=rec(rem)
            if len(sols)!=1: raise AssertionError(("support deletion matching not unique",name,root,sols))
            key=(root,matching_key(sols[0]))
            if key in sig and sig[key][0]!=name: raise AssertionError("signature collision")
            sig[key]=(name,weight)
    return sig
def build(fixed):
    signatures=derive_signatures()
    zr=next(x for x in fixed["zero_ordinary_root_long_rows"]["rows"] if x["source_id"]==SOURCE_ID)
    src=next(x for x in fixed["source_rows"] if x["source_id"]==SOURCE_ID)
    sk=source_key(zr["source_key"]["Q"],zr["source_key"]["matching"],zr["source_key"]["retained_even"])
    assert source_key(src["source_key"]["Q"],src["source_key"]["matching"],src["source_key"]["retained_even"])==sk
    q,m,e=sk; st=stats(q,m,e)
    assert len(q)==13 and st["f_s"]==Q(1,86) and st["D_I"]==86 and st["K"]==Q(51,47) and st["W"]==Q(129,94)
    ordinary=[i for i,v in enumerate(q) if isinstance(v,tuple) and v and v[0]=="o"
       and isinstance(q[i-1],tuple) and q[i-1] and q[i-1][0]=="o"
       and isinstance(q[(i+1)%len(q)],tuple) and q[(i+1)%len(q)] and q[(i+1)%len(q)][0]=="o"]
    assert ordinary==[]
    pool_by_id={x["pool_id"]:x for x in fixed["pool_keys"]}
    poolkeys={pkey(pool_by_id[i]["pool_key"]) for i in src["P_s_pool_ids"]}
    assert len(poolkeys)==4 and len(poolkeys)==src["P_s_count"]==4
    delta_map={}; incoming_map={}
    for er in fixed["actual_recovery_edges"]:
        ek=pkey(er["receiver_key"])
        delta_map[ek]=delta_map.get(ek,Q(0))+Q(er["per_exit_restore"])
        incoming_map[ek]=incoming_map.get(ek,0)+1
    selected=src["selected_positive_roots"]
    assert len(selected)==1 and selected[0]["root"]==10 and selected[0]["support"]=="T"
    assert pair_key(selected[0]["borrowed_pair"])==pair_key(m[0])

    # Exhaust every possible original R25 root/deleted-matching choice on
    # this source. This is a row-local authorization scan, not a search over
    # arbitrary core-root candidates.
    signature_scan=[]
    for qi,root in enumerate(q):
        qrot=q[qi:]+q[:qi]
        for mi,pair in enumerate(m):
            residual=matching_key(z for z in m if pair_key(z)!=pair_key(pair))
            signature=signatures.get((root,residual))
            if signature is None:
                signature_scan.append({"Q_index":qi,"root":root,"matching_index":mi,
                    "deleted_pair":[list(x) if isinstance(x,tuple) else x for x in pair],
                    "residual_matching":[[list(x) if isinstance(x,tuple) else x for x in z] for z in residual],
                    "positive_R25_signature":False,"authorized_forward_outputs":0})
                continue
            support_name,per_direction_weight=signature
            outputs=forward(qrot,m,tuple(tuple(c) for c in SAT),e,pair)
            out_keys=[x["key"] for x in outputs]
            if len(out_keys)!=4 or len(set(out_keys))!=4:
                raise AssertionError(("authorized R25 operation output multiplicity",qi,mi,len(out_keys)))
            in_ps=sum(k in poolkeys for k in out_keys)
            signature_scan.append({"Q_index":qi,"root":root,"matching_index":mi,
                "deleted_pair":[list(x) if isinstance(x,tuple) else x for x in pair],
                "residual_matching":[[list(x) if isinstance(x,tuple) else x for x in z] for z in residual],
                "positive_R25_signature":True,"support":support_name,
                "per_direction_weight":str(per_direction_weight),
                "authorized_forward_outputs":len(out_keys),"outputs_in_full_P_s":in_ps,
                "outputs_outside_full_P_s":len(out_keys)-in_ps})
    authorized=[x for x in signature_scan if x["positive_R25_signature"]]
    if len(authorized)!=1 or authorized[0]["root"]!=10 or authorized[0]["matching_index"]!=0:
        raise AssertionError(("unexpected positive R25 row routes",authorized))
    if authorized[0]["outputs_in_full_P_s"]!=4 or authorized[0]["outputs_outside_full_P_s"]!=0:
        raise AssertionError(("positive R25 route leaves P_s",authorized[0]))
    direction_weight=Q(authorized[0]["per_direction_weight"])
    positive_budget=2*direction_weight
    if positive_budget!=1:
        raise AssertionError(("R25 opposite-direction budget not conserved",str(positive_budget)))
    ordinary_exit_count=12*len(ordinary)
    if ordinary_exit_count!=0:
        raise AssertionError(("zero-ordinary-root source unexpectedly has R52 exits",ordinary_exit_count))
    candidates=[]; pool_hits=[]; seen={}
    for mi,pair in enumerate(m):
        for out in forward(q,m,tuple(tuple(c) for c in SAT),e,pair):
            if out["key"] in poolkeys:
                pool_hits.append({"matching_index":mi,"borrowed_pair":pair,
                                  "target":key_json(out["key"]),"reason":"selected_P_s_pool_hit"})
                continue
            k=out["key"]
            if k in seen: raise AssertionError(("duplicate non-pool physical receiver key",key_json(k)))
            seen[k]=True
            slots=inverse_slots(key_json(k))
            matches=[s for s in slots if source_key(s["Q"],s["matching"],s["retained_even"])==sk]
            if len(matches)!=1: raise AssertionError(("candidate has no unique exact inverse",key_json(k),len(matches)))
            sl=matches[0]
            if not sl["endpoint_legal"] or not sl["K_W_qualified"]:
                raise AssertionError(("candidate inverse not legal/qualified",key_json(k)))
            quals=[s for s in slots if s["K_W_qualified"]]
            H=sum((s["beta"]/s["W"] for s in quals),Q(0))
            S0=sum((s["beta"] for s in slots if not s["endpoint_legal"]),Q(0))
            SK=sum((s["beta"] for s in slots if s["endpoint_legal"] and not s["K_W_qualified"]),Q(0))
            SW=sum((s["beta"]*(1-1/s["W"]) for s in quals),Q(0))
            if sum((s["beta"] for s in slots),Q(0))!=1 or H+S0+SK+SW!=1:
                raise AssertionError(("candidate column conservation",key_json(k)))
            delta=delta_map.get(k,Q(0)); incoming=incoming_map.get(k,0)
            available=1-S0-SK; signature=signatures.get((k[0],k[3]))
            candidates.append({"candidate_id":len(candidates),"source_id":SOURCE_ID,
                "source_key":source_json(sk),"source_loss":str(Q(zr["source_loss"])),
                "P_s_pool_keys":[key_json(x) for x in sorted(poolkeys,key=repr)],
                "P_s_pool_hit":False,"duplicate_physical_target":False,
                "operation":{"kind":"R52-core-root-candidate-not-authorized","root":k[0],
                    "Q_rooted":list(q),"matching_index":mi,
                    "borrowed_pair":[list(pair[0]) if isinstance(pair[0],tuple) else pair[0],
                                     list(pair[1]) if isinstance(pair[1],tuple) else pair[1]],
                    "endpoint_order":out["endpoint_order"],"directed_output_direction":out["direction"],
                    "directed_even":[list(x) if isinstance(x,tuple) else x for x in out["directed_even"]]},
                "receiver_key":key_json(k),
                "inverse_slot":{"component_index":sl["component_index"],"even_length":sl["even_length"],
                    "block_index":sl["block_index"],"block":[list(x) if isinstance(x,tuple) else x for x in sl["block"]],
                    "direction":sl["direction"],"endpoint_legal":sl["endpoint_legal"],
                    "K_W_qualified":sl["K_W_qualified"],"D_I":sl["D_I"],"K":str(sl["K"]),
                    "W":str(sl["W"]),"beta":str(sl["beta"]),"f_s":str(sl["f_s"])},
                "column":{"formal_slots":len(slots),"qualified_slots":len(quals),
                    "H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
                    "existing_Delta":str(delta),"existing_incoming_edges":incoming,
                    "available_after_S0_SK":str(available),"final_load":str(H+delta),
                    "remaining_margin":str(available-H-delta)},
                "positive_R25_signature":None if signature is None else
                    {"support":signature[0],"per_direction_weight":str(signature[1])},
                "ordinary_R52_root":False,"authorized_for_allocation":False,
                "allocated_restore_weight":"0",
                "disposition":"REJECTED_AS_UNAUTHORIZED_POSITIVE_LAYER_ROUTE"})
    if len(pool_hits)!=4 or len(candidates)!=8: raise AssertionError((len(pool_hits),len(candidates)))
    if len({json.dumps(x["receiver_key"],sort_keys=True) for x in candidates})!=8: raise AssertionError("candidate key duplicates")
    if any(x["positive_R25_signature"] is not None for x in candidates): raise AssertionError("candidate unexpectedly has positive signature")
    return {"scope":"one exact no-ordinary-root long source; algebraic R52 core-root candidate targets independently inverted; none authorized as positive R25 layer routes",
      "provenance":{"fixed_point_projection_sha256":EXPECTED_PROJECTION_SHA,"source_id":SOURCE_ID},
      "source":{"source_key":source_json(sk),"D_I":st["D_I"],"K":str(st["K"]),"W":str(st["W"]),
        "beta":str(st["beta"]),"f_s":str(st["f_s"]),"source_loss":str(Q(zr["source_loss"])),
        "full_P_s_count":len(poolkeys),"ordinary_roots":[],"selected_positive_root":selected[0]},
      "selected_P_s_pool_hits":pool_hits,"non_pool_candidate_count":len(candidates),"candidate_columns":candidates,
      "exhaustive_R25_row_route_scan":signature_scan,
      "row_transport_obstruction":{"source_loss":str(Q(zr["source_loss"])),
        "positive_R25_direction_weight":str(direction_weight),
        "opposite_direction_total_budget":str(positive_budget),
        "authorized_positive_R25_signatures":len(authorized),
        "authorized_positive_R25_outputs_in_full_P_s":authorized[0]["outputs_in_full_P_s"],
        "authorized_positive_R25_outputs_outside_full_P_s":authorized[0]["outputs_outside_full_P_s"],
        "ordinary_root_count":len(ordinary),"R52_ordinary_exit_count":ordinary_exit_count,
        "R50_row_balance_requires_pi_total":"1",
        "R52_available_exit_distribution_size":ordinary_exit_count,
        "cross_source_exchange_allowed":False,
        "cross_source_exchange_reason":"R50 conservation is source-row local; another row's pi cannot fill this row's missing ell_s without a legal edge in this row's A_s",
        "conclusion":"NO_AUTHORIZED_ROW_ROUTE_WITHIN_R25_POSITIVE_SIGNATURES_AND_R52_ORDINARY_ROOT_EXITS"},
      "allocation":{"authorized_edges":0,"candidate_edge_weights_allocated":"0",
        "reason":"root 10 with either core borrowed pair leaves a residual matching that is not any of the 19 derived positive R25 root/deletion signatures; root 10 is not an ordinary R52 root for this long source"},
      "negative_control_expectations":{"missing_candidate_edge":"reject","wrong_receiver_root":"reject","capacity_available_mutation":"reject"},
      "global_comparison":{"historical_103680":"NOT_USED","historical_92160":"NOT_USED",
        "external_11520_source_rows":"NOT_USED_DIFFERENT_UNIT","aggregate_11520_difference":"NOT_USED"},
      "status":"ALGEBRAIC_CANDIDATES_FOUND_BUT_NO_AUTHORIZED_RESTORATION_EDGE; source remains OPEN"}
def main():
    if len(sys.argv)!=3: raise SystemExit("usage: audit_r62_zero_root_core_candidates.py projection.json output.json")
    raw=Path(sys.argv[1]).read_bytes(); sha=hashlib.sha256(raw).hexdigest()
    if sha!=EXPECTED_PROJECTION_SHA: raise SystemExit(("fixed-point projection SHA mismatch",sha))
    out=build(json.loads(raw)); Path(sys.argv[2]).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"source_id":SOURCE_ID,"non_pool_candidate_count":out["non_pool_candidate_count"],
      "pool_hits":len(out["selected_P_s_pool_hits"]),"authorized_edges":0,
      "all_candidate_inverse_slots_legal_and_qualified":True,
      "all_candidate_columns_have_positive_margin":all(Q(x["column"]["remaining_margin"])>0 for x in out["candidate_columns"]),
      "status":out["status"]},indent=2))
if __name__=="__main__": main()
