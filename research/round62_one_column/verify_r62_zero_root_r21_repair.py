#!/usr/bin/env python3
"""Independent read-only verifier for the R21 source-3240 reroute."""
import hashlib,json,sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
PROJECTION_SHA="6a014a221876041a9b60532c64a8d3ee11af89fa8d0645e5cc8da876675d4634"
SOURCE_ID=3240
CORE_F={tuple(sorted(e)) for e in {(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWN={v:j for j,c in enumerate(SAT) for v in c}
SF={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BR={(0,c[0]) for c in SAT}
SUP={"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),
     "W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WT={"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},
 "V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},
 "X1":{v:Q(1,5) for v in SUP["X1"]},"X2":{v:Q(1,5) for v in SUP["X2"]}}
def fr(x):return tuple(fr(y) for y in x) if isinstance(x,list) else x
def at(x):return (isinstance(x,str),str(x))
def comp(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWN or y in OWN:
            if x in OWN and y in OWN:return tuple(sorted((x,y))) in SF
            return tuple(sorted((x,y))) in BR
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=="o":return isinstance(x,int) and 0<=x<12
    return False
def ep(p):return tuple(sorted((fr(p[0]),fr(p[1])),key=at))
def mm(m):return tuple(sorted((ep(p) for p in m),key=repr))
def rot(c):
    c=tuple(map(fr,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(at,z)))
def fam(cs):return tuple(sorted((rot(c) for c in cs),key=repr))
def pk(t):return (fr(t["root"]),fam(t["odd_cycles"]),fam(t["even_cycles"]),mm(t["matching"]))
def key_json(k):
    def ser(x):return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}
def sk(odd,m,e):return (fam(odd),mm(m),fam(e))
def source_json(odd,m,e):
    def ser(x):return [ser(y) for y in x] if isinstance(x,tuple) else x
    # Serialize the same rotation-only, cycle-family identity used by
    # sk(); arbitrary cycle starting vertices are not physical source data.
    return {"odd_cycles":[ser(c) for c in fam(odd)],
            "matching":[ser(p) for p in mm(m)],
            "retained_even":[ser(c) for c in fam(e)]}
def json_vertex(v):
    return [json_vertex(x) for x in v] if isinstance(v,tuple) else v
def derive_signatures():
    table={}
    for name,C in SUP.items():
        for root,weight in WT[name].items():
            rem=set(C)-{root}
            edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and comp(u,v)}
            def pm(L):
                if not L:return [()]
                u=min(L);out=[]
                for v in sorted(L-{u}):
                    if (u,v) in edges:out.extend([((u,v),)+tail for tail in pm(L-{u,v})])
                return out
            found=pm(rem)
            if len(found)!=1:reject("R25 deletion matching nonunique")
            k=(root,mm(found[0]))
            if k in table:reject("R25 signature collision")
            table[k]=(name,weight)
    if len(table)!=19:reject("R25 positive signature count")
    return table
def f_connected():
    vertices=set(range(12))|{v for c in SAT for v in c}|{("o",i) for i in range(12)}
    seen={next(iter(vertices))};todo=list(seen)
    while todo:
        u=todo.pop()
        for v in vertices-seen:
            if comp(u,v):seen.add(v);todo.append(v)
    return len(seen)==len(vertices)
def ph(E):return sum((Q(len(c),2*(len(c)-1)) for c in E),Q(0))
def emit(odd,i,pos,M,E,p):
    C=tuple(odd[i]);q=C[pos:]+C[:pos];path=q[1:];out=[]
    for oi,(a,b) in enumerate((tuple(p),tuple(p)[::-1])):
        if comp(path[-1],a) and comp(b,path[0]):
            cyc=tuple(path)+(a,b)
            for di,R in enumerate((cyc,tuple(reversed(cyc)))):
                t={"root":q[0],"odd_cycles":[list(c) for j,c in enumerate(odd) if j!=i],
                   "even_cycles":[list(c) for c in E]+[list(R)],
                   "matching":[list(z) for z in M if ep(z)!=ep(p)]}
                out.append((pk(t),t,{"odd_cycle_index":i,"root_position":pos,
                    "root":q[0],"matching_index":next(j for j,z in enumerate(M) if ep(z)==ep(p)),
                    "borrowed_pair":p,"endpoint_order":oi,"directed_output":di,"directed_even":R}))
    return out
def metrics(odd,M,E):
    kval=Q(0);wval=Q(0);chs=[];m=len(M);P=ph(E)
    for i,C in enumerate(odd):
        L=len(C);r=sum(not comp(v,z) for v in C for p in M for z in p)
        A=P+Q(L+1,2*L);ki=max(Q(0),Q(m)-Q(r,L))/A;degree=0
        for pos in range(L):
            for p in M:degree+=len(emit(odd,i,pos,M,E,p))
        beta=Q(1,4*L*A);wi=degree*beta;kval+=ki;wval+=wi
        chs.append((L,r,A,ki,degree,beta,wi))
    return kval,wval,chs
def inverses(t,cache):
    root=fr(t["root"]);EV=tuple(tuple(map(fr,c)) for c in t["even_cycles"])
    M=tuple(tuple(map(fr,p)) for p in t["matching"]);O=tuple(tuple(map(fr,c)) for c in t["odd_cycles"])
    result=[]
    for i,R in enumerate(EV):
        E=tuple(c for j,c in enumerate(EV) if i!=j);L=len(R)
        for j in range(L):
            block=(R[j],R[(j+1)%L]);path=tuple(R[(j+2+k)%L] for k in range(L-2))
            legal=comp(root,path[0]) and comp(root,path[-1])
            for d in (0,1):
                q=(root,)+(path if d==0 else tuple(reversed(path)))
                M0=M+(block,);O0=(q,)+O;sid=sk(O0,M0,E)
                if sid not in cache:cache[sid]=metrics(O0,M0,E)
                K,W,channels=cache[sid];beta=channels[0][5]
                selected=legal and K>=1 and W>=1
                result.append({"slot":(i,L,j,d,block),"even_cycle":R,"Q":q,"M":M0,"E":E,
                    "odd_cycles":O0,"source":sid,"legal":legal,
                    "K":K,"W":W,"beta":beta,"f":beta/W if selected else Q(0),
                    "selected":selected})
    return result
def r52_long_audit(target_key,slot_rows,active,signatures):
    target_root=fr(target_key["root"])
    even=tuple(tuple(map(fr,c)) for c in target_key["even_cycles"])
    long_lengths=[len(c) for c in even if len(c)>4]
    e=max(long_lengths) if long_lengths else 0
    canonical=pk(target_key);seen=set();rows=[]
    for z in slot_rows:
        q=z["Q"];M0=z["M"];E=z["E"];odd=z["odd_cycles"]
        root=q[0];root_ordinary=isinstance(root,tuple) and root and root[0]=="o"
        coreM={v for p0 in M0 for v in p0 if isinstance(v,int) and 0<=v<12}
        G=[]
        for qi,v in enumerate(q):
            prev=q[qi-1];nxt=q[(qi+1)%len(q)]
            if (isinstance(v,tuple) and v and v[0]=="o" and
                isinstance(prev,tuple) and prev and prev[0]=="o" and
                isinstance(nxt,tuple) and nxt and nxt[0]=="o"):G.append(qi)
        if len(q)!=e-1 or not root_ordinary or len(coreM)<4 or not G or not z["selected"]:
            continue
        sid=z["source"]
        if sid in seen:continue
        seen.add(sid)
        ps={};routes=[]
        for qi,v in enumerate(q):
            for mi,p0 in enumerate(M0):
                residual=mm(p for p in M0 if ep(p)!=ep(p0))
                signature=signatures.get((v,residual))
                if signature is None:continue
                name,weight=signature
                outs=emit(odd,0,qi,M0,E,p0)
                if len(outs)!=4 or len({o[0] for o in outs})!=4:
                    reject("R52 reconstructed positive R25 pool multiplicity")
                keys=[]
                for out in outs:
                    kk=out[0]
                    if kk in ps and ps[kk]["route"]!=(qi,mi):
                        reject("R52 duplicate P_s target from distinct route")
                    ps[kk]={"route":(qi,mi),"support":name,"per_direction_weight":weight}
                    keys.append(key_json(kk))
                routes.append({"root_position":qi,"root":json_vertex(v),"matching_index":mi,
                    "borrowed_pair":[list(vv) if isinstance(vv,tuple) else vv for vv in p0],
                    "support":name,"per_direction_weight":str(weight),"outputs":keys})
        f=z["f"];known=Q(0);unknown=[];pool_rows=[]
        for kk,info in ps.items():
            pdata=active.get(kk)
            rho=Q(pdata["rho_t"]) if pdata is not None else Q(0)
            if pdata is None:unknown.append(key_json(kk))
            else:
                h_pool=Q(pdata["h_t"])
                if h_pool<0 or h_pool>1:reject("R52 active pool h outside R50 interval")
                if rho<0 or rho>1:reject("R52 active pool rho outside R50 interval")
                known+=rho*f
            pool_rows.append({"pool_key":key_json(kk),"active_in_verified_component":pdata is not None,
                "rho_t":str(rho),"source_edge_weight":str(f),
                "known_loss_contribution":str(rho*f),
                # JSON boundary only: preserve the exact two integer indices
                # while matching producer's list representation.
                "R25_route":[info["route"][0],info["route"][1]],
                "support":info["support"],"per_direction_weight":str(info["per_direction_weight"])})
        exits=[]
        for qi in G:
            for mi,p0 in enumerate(M0):
                outs=emit(odd,0,qi,M0,E,p0)
                if len(outs)!=4:reject("R52 ordinary-root exits not four per pair")
                for out in outs:
                    if out[0] in active:reject("R52 ordinary-root exit hits active R25 pool")
                    exits.append({"target":out[0],"op":out[2]})
        if len(exits)!=12*len(G) or len({x["target"] for x in exits})!=len(exits):
            reject("R52 ordinary-root exit count/uniqueness")
        hits=[x for x in exits if x["target"]==canonical]
        if len(hits)>1:reject("R52 source has duplicate edges to receiver")
        ell_upper=len(ps)*f;inc_upper=ell_upper/len(exits)
        inc_known=known/len(exits)
        rows.append({"full_source_key":source_json(odd,M0,E),
            "inverse_slot":{"even_cycle":[list(v) if isinstance(v,tuple) else v for v in z["even_cycle"]],
                "block":[list(v) if isinstance(v,tuple) else v for v in z["slot"][4]],
                "direction":z["slot"][3]},
            "Q_length":len(q),"root":json_vertex(root),"core_vertices_in_matching":sorted(coreM),
            "ordinary_root_positions":G,"g_s":len(G),"K_k":str(z["K"]),
            "W_s":str(z["W"]),"beta":str(z["beta"]),"old_normalized_edge_weight":str(f),
            "selected_original_R21":z["selected"],"R25_routes":routes,
            "complete_P_s":[key_json(kk) for kk in ps],"P_s_count":len(ps),
            "P_s_pool_rows":pool_rows,"active_component_known_loss":str(known),
            "unknown_pool_keys":unknown,"R50_loss_upper_using_rho_le_1":str(ell_upper),
            "R52_exit_count":len(exits),"R52_exit_weight_upper":str(inc_upper),
            "R52_exit_weight_known_component":str(inc_known),"target_hit_count":len(hits),
            "target_hit_operation":None if not hits else {
                "root_position":hits[0]["op"]["root_position"],
                "root":json_vertex(hits[0]["op"]["root"]),
                "matching_index":hits[0]["op"]["matching_index"],
                "borrowed_pair":[list(v) if isinstance(v,tuple) else v for v in hits[0]["op"]["borrowed_pair"]],
                "endpoint_order":hits[0]["op"]["endpoint_order"],
                "directed_output":hits[0]["op"]["directed_output"],
                "directed_even":[list(v) if isinstance(v,tuple) else v for v in hits[0]["op"]["directed_even"]]}})
    total_upper=sum((Q(x["R52_exit_weight_upper"]) for x in rows if x["target_hit_count"]),Q(0))
    total_known=sum((Q(x["R52_exit_weight_known_component"]) for x in rows if x["target_hit_count"]),Q(0))
    # target_key is the producer's named JSON object; key_json consumes
    # the verifier's independently normalized physical tuple. Re-normalize
    # from the object without importing any producer output fields.
    c4_core_count=sum(isinstance(v,int) and 0<=v<12
        for c in even if len(c)==4 for v in c)
    unknown_pool_count=sum(len(x["unknown_pool_keys"]) for x in rows)
    upper_proved=(c4_core_count!=2 and unknown_pool_count==0)
    return {"receiver_key":key_json(pk(target_key)),"receiver_root":json_vertex(target_root),
        "receiver_long_even_length":e,
        "receiver_C4_core_endpoint_count":c4_core_count,
        "R52_short_geometry_applicable":c4_core_count==2,
        "R52_long_theorem_e_ge_30":e>=30,
        "formal_R52_long_inverse_source_count":len(rows),
        "sources_actually_reaching_this_receiver":sum(x["target_hit_count"] for x in rows),
        "exact_known_component_R52_Delta":str(total_known),
        "rigorous_R52_Delta_upper_using_rho_le_1":str(total_upper),
        "R52_long_upper_status":"PROVED_BY_COMPLETE_SELECTED_INVERSE_ENUMERATION" if upper_proved else "NOT_ESTABLISHED",
        "R52_long_Delta_upper":str(total_upper) if upper_proved else "NOT_ESTABLISHED",
        "unknown_R25_pool_key_count":unknown_pool_count,
        "all_source_rows":rows}

SHARED_O7_RECEIVER_HASHES={
    "ccf17759b5127a6a30cf91bd60ae694a84d06c7222ca4a4892606bffe6f09d83":76,
    "2879e7aeeca143a388970493ede0b199086d835f14b647bcacfc3c1a83901670":77}
def shared_o7_candidate_gate_audit(target_key,slots,signatures):
    target=pk(target_key);target_root=target[0];rows=[]
    for z in slots:
        q=z["Q"];M0=z["M"];E0=z["E"];odd=z["odd_cycles"]
        coreM={v for pp in M0 for v in pp if isinstance(v,int) and 0<=v<12}
        G=[]
        for qi,v in enumerate(q):
            prev=q[qi-1];nxt=q[(qi+1)%len(q)]
            if (isinstance(v,tuple) and v and v[0]=="o" and
                isinstance(prev,tuple) and prev and prev[0]=="o" and
                isinstance(nxt,tuple) and nxt and nxt[0]=="o"):G.append(qi)
        if len(q)!=13 or not G or q[0] not in {q[i] for i in G} or len(coreM)<4 or not z["legal"]:
            continue
        ps=set()
        for qi,v in enumerate(q):
            for mi,p0 in enumerate(M0):
                residual=mm(pp for pp in M0 if ep(pp)!=ep(p0))
                if (v,residual) not in signatures:continue
                outs=emit(odd,0,qi,M0,E0,p0)
                if len(outs)!=4 or len({o[0] for o in outs})!=4:
                    reject("shared o7 K-gate candidate R25 route multiplicity")
                ps.update(o[0] for o in outs)
        exits=[]
        for qi in G:
            for p0 in M0:
                outs=emit(odd,0,qi,M0,E0,p0)
                if len(outs)!=4:reject("shared o7 K-gate candidate exit multiplicity")
                exits.extend(o[0] for o in outs)
        if len(exits)!=12*len(G) or len(set(exits))!=len(exits):
            reject("shared o7 K-gate candidate exit uniqueness")
        f=z["beta"]/z["W"]
        cycle_id=rot(z["even_cycle"])
        block_id=ep(z["slot"][4])
        slot_identity={"even_cycle_rotation":[list(v) if isinstance(v,tuple) else v for v in cycle_id],
            "physical_block":[list(v) if isinstance(v,tuple) else v for v in block_id],
            "direction":z["slot"][3]}
        ordinary_witnesses=[]
        for qi,v in enumerate(q):
            prev=q[qi-1];nxt=q[(qi+1)%len(q)]
            ordinary_witnesses.append({"position":qi,
                "vertex":list(v) if isinstance(v,tuple) else v,
                "previous":list(prev) if isinstance(prev,tuple) else prev,
                "next":list(nxt) if isinstance(nxt,tuple) else nxt,
                "all_three_ordinary":all(isinstance(w,tuple) and bool(w) and w[0]=="o"
                    for w in (v,prev,nxt))})
        rows.append({"slot_identity":slot_identity,
            # Component/block indices depend on arbitrary cycle-list and
            # rotation origins; compare the invariant physical slot identity.
            "slot":{"even_length":z["slot"][1],"direction":z["slot"][3],
                "block":[list(v) if isinstance(v,tuple) else v for v in z["slot"][4]]},
            "Q":[list(v) if isinstance(v,tuple) else v for v in q],
            "ordinary_root_witnesses":ordinary_witnesses,
            "K_k":str(z["K"]),"W_s":str(z["W"]),"beta":str(z["beta"]),
            "f_st":str(f),"G_s":G,"P_s_count":len(ps),"exit_count":len(exits),
            "target_hit_count":sum(t==target for t in exits),
            "target_exit_keys":[key_json(t) for t in exits],
            "passes_original_K_gate":z["K"]>=1 and z["W"]>=1,
            "passes_widened_K_gate":z["K"]>=Q(42,47) and z["W"]>=1})
    rows.sort(key=lambda row:json.dumps(row["slot_identity"],sort_keys=True,separators=(",",":")))
    original_hits=sum(r["target_hit_count"] for r in rows if r["passes_original_K_gate"])
    widened_hits=sum(r["target_hit_count"] for r in rows if r["passes_widened_K_gate"])
    mutated=dict(target_key);mutated["root"]=["o",999]
    mutated_key=pk(mutated)
    mutated_hits=sum(sum(1 for item in r["target_exit_keys"] if pk(item)==mutated_key)
        for r in rows if r["passes_widened_K_gate"])
    return {"candidate_rows":rows,"candidate_count":len(rows),
        "original_K_gate_target_hits":original_hits,
        "widened_K_gate_target_hits":widened_hits,
        "mutated_target_root":key_json(mutated_key),
        "mutated_target_root_hits":mutated_hits}

def validate_shared_four_source_mass(rows):
    total=sum((Q(r["per_exit_increment"]) for r in rows),Q(0))
    if len(rows)!=4 or total!=Q(4,1763):
        reject("shared o7 four-source mass mismatch")
    return total

def shared_o7_14_slot_audit(target_key,slots,proj,signatures,active):
    key=pk(target_key)
    digest=hashlib.sha256(json.dumps(key_json(key),sort_keys=True,separators=(",",":")).encode()).hexdigest()
    receiver_index=SHARED_O7_RECEIVER_HASHES.get(digest)
    if receiver_index is None:return None
    if len(slots)!=36:reject("shared o7 receiver formal slot count")
    selected=[z for z in slots if z["selected"]]
    if len(selected)!=14:reject("shared o7 receiver selected slot count")
    zero_by_key={}
    for row in proj["zero_ordinary_root_long_rows"]["rows"]:
        skey=row["source_key"];q=tuple(map(fr,skey["Q"]))
        M0=tuple(tuple(map(fr,p)) for p in skey["matching"])
        E0=tuple(tuple(map(fr,c)) for c in skey["retained_even"])
        ident=sk((q,)+SAT,M0,E0)
        if ident in zero_by_key:reject("duplicate sealed zero-root source key")
        zero_by_key[ident]=row["source_id"]
    source_by_id={r["source_id"]:r for r in proj["source_rows"]}
    pool_by_id={p["pool_id"]:pk(p["pool_key"]) for p in proj["pool_keys"]}
    class_counts={"C4_Ps_empty":0,"C14_zero_ordinary_root":0,"C14_borrowed_pair":0}
    records=[];zero_sources=[]
    for z in selected:
        q=z["Q"];M0=z["M"];E0=z["E"];odd=z["odd_cycles"]
        ps={}
        for qi,v in enumerate(q):
            for mi,p0 in enumerate(M0):
                residual=mm(pp for pp in M0 if ep(pp)!=ep(p0))
                sig=signatures.get((v,residual))
                if sig is None:continue
                support,weight=sig
                outs=emit(odd,0,qi,M0,E0,p0)
                if len(outs)!=4 or len({o[0] for o in outs})!=4:
                    reject("shared o7 R25 pool route multiplicity")
                for out in outs:
                    if out[0] in ps and ps[out[0]]["route"]!=(qi,mi):
                        reject("shared o7 duplicate positive R25 pool target")
                    ps[out[0]]={"route":(qi,mi),"support":support,"weight":weight}
        G=[]
        for qi,v in enumerate(q):
            prev=q[qi-1];nxt=q[(qi+1)%len(q)]
            if (isinstance(v,tuple) and v and v[0]=="o" and
                isinstance(prev,tuple) and prev and prev[0]=="o" and
                isinstance(nxt,tuple) and nxt and nxt[0]=="o"):G.append(qi)
        exits=[]
        for qi in G:
            for mi,p0 in enumerate(M0):
                outs=emit(odd,0,qi,M0,E0,p0)
                if len(outs)!=4:reject("shared o7 R52 ordinary-root output multiplicity")
                for out in outs:exits.append(out[0])
        if len(exits)!=12*len(G) or len(set(exits))!=len(exits):
            reject("shared o7 R52 exit count/uniqueness")
        target_hits=sum(t==key for t in exits)
        sid=zero_by_key.get(z["source"])
        f=z["beta"]/z["W"]
        target_increment=Q(0)
        if len(q)==3:
            category="C4_Ps_empty"
            if ps or G!=[0,1,2] or len(exits)!=36 or target_hits!=1:
                reject("shared o7 C4 inverse slot exclusion mismatch")
        elif len(q)==13 and not G:
            category="C14_zero_ordinary_root"
            if sid is None or sid not in source_by_id or len(ps)!=4 or exits or target_hits:
                reject("shared o7 zero-root inverse slot mismatch")
            source=source_by_id[sid]
            expected_ps={pool_by_id[i] for i in source["P_s_pool_ids"]}
            if expected_ps!=set(ps):reject("shared o7 sealed source P_s mismatch")
            ell=sum((Q(active[kk]["rho_t"])*f for kk in ps),Q(0))
            if f!=Q(1,86) or ell!=Q(2,43) or ell!=Q(source["source_loss"]):
                reject("shared o7 sealed source withdrawal mismatch")
            so=source["source_key"];sq=tuple(map(fr,so["Q"]))
            sM=tuple(tuple(map(fr,p)) for p in so["matching"])
            sE=tuple(tuple(map(fr,c)) for c in so["retained_even"]);sodd=(sq,)+SAT
            Ksrc,Wsrc,channels=metrics(sodd,sM,sE);fs=channels[0][5]/Wsrc
            all_edges=[]
            for ci,C in enumerate(sodd):
                for pos in range(len(C)):
                    for pair in sM:all_edges.extend(emit(sodd,ci,pos,sM,sE,pair))
            if len(all_edges)!=86 or len({e[0] for e in all_edges})!=86:
                reject("shared o7 sealed source R21 edge count")
            pool_hits={e[0] for e in all_edges if e[0] in active}
            if pool_hits!=expected_ps:reject("shared o7 sealed source actual pool-hit set")
            r21_exits=[e[0] for e in all_edges if e[0] not in active]
            if len(r21_exits)!=82 or len(set(r21_exits))!=82 or sum(t==key for t in r21_exits)!=1:
                reject("shared o7 sealed source actual R21 exit set")
            inc=ell/len(r21_exits)
            if fs!=Q(1,86) or inc!=Q(1,1763):reject("shared o7 sealed source per-exit increment")
            target_increment=inc
            zero_sources.append({"source_id":sid,"full_source_key":source_json(sodd,sM,sE),
                "source_loss":str(ell),"actual_R21_edges":len(all_edges),
                "actual_R21_edge_physical_keys":[key_json(e[0]) for e in all_edges],
                "actual_pool_hits":len(pool_hits),
                "actual_pool_hit_physical_keys":[key_json(t) for t in sorted(pool_hits,key=repr)],
                "actual_external_exits":len(r21_exits),
                "actual_external_exit_physical_keys":[key_json(t) for t in r21_exits],
                "receiver_physical_key":key_json(key),
                "target_hit_count":sum(e[0]==key for e in all_edges),
                "normalized_old_edge_weight":str(fs),"per_exit_increment":str(inc),
                "full_P_s_pool_ids":source["P_s_pool_ids"]})
        elif len(q)==13 and G:
            category="C14_borrowed_pair"
            if len(G)!=1 or G[0]==0 or len(ps)!=4 or len(exits)!=12 or target_hits:
                reject("shared o7 borrowed-pair inverse slot exclusion mismatch")
        else:
            reject("shared o7 selected inverse slot has unclassified shape")
        class_counts[category]+=1
        slot_cycle=rot(z["even_cycle"]);slot_block=ep(z["slot"][4])
        ser=lambda x:[ser(y) for y in x] if isinstance(x,tuple) else x
        full_source=source_json(odd,M0,E0)
        slot_identity={"full_source_key":full_source,
            "even_cycle_rotation":ser(slot_cycle),"physical_block":ser(slot_block),
            "direction":z["slot"][3]}
        records.append({"class":category,"slot_identity":slot_identity,
            "slot":{"even_cycle_rotation":ser(slot_cycle),"physical_block":ser(slot_block),
                "direction":z["slot"][3]},
            "full_source_key":full_source,"K_k":str(z["K"]),
            "W_s":str(z["W"]),"beta":str(z["beta"]),"f_st":str(f),
            "positive_R25_pool_count":len(ps),"positive_R25_pool_keys":[key_json(kk) for kk in ps],
            "ordinary_root_positions":G,"R52_ordinary_exit_count":len(exits),
            "R52_ordinary_exit_keys":[key_json(t) for t in exits],
            "R52_target_hit_count":target_hits,"R21_increment_to_target":str(target_increment),
            "sealed_zero_root_source_id":sid})
    records.sort(key=lambda row:json.dumps(row["slot_identity"],sort_keys=True,separators=(",",":")))
    if class_counts!={"C4_Ps_empty":8,"C14_zero_ordinary_root":4,"C14_borrowed_pair":2}:
        reject("shared o7 14-slot class counts")
    if len(zero_sources)!=class_counts["C14_zero_ordinary_root"]:
        reject("shared o7 sealed zero-root source count mismatch")
    aggregate=validate_shared_four_source_mass(zero_sources)
    removed_source_total=sum((Q(r["per_exit_increment"]) for r in zero_sources[1:]),Q(0))
    try:validate_shared_four_source_mass(zero_sources[1:])
    except SystemExit as err:
        if "shared o7 four-source mass mismatch" not in str(err):raise
    else:reject("shared o7 missing-source mutation was accepted")
    candidate_gate=shared_o7_candidate_gate_audit(target_key,slots,signatures)
    if candidate_gate["candidate_count"]!=6 or candidate_gate["original_K_gate_target_hits"]!=0 or candidate_gate["widened_K_gate_target_hits"]!=6:
        reject("shared o7 K-gate sensitivity mismatch")
    if candidate_gate["mutated_target_root_hits"]==candidate_gate["widened_K_gate_target_hits"]:
        reject("shared o7 target-root mutation did not change widened-gate hit count")
    B=sum((z["beta"] for z in slots),Q(0))
    H=sum((z["f"] for z in slots if z["legal"] and z["selected"]),Q(0))
    S0=(1-B)+sum((z["beta"] for z in slots if not z["legal"]),Q(0))
    SK=sum((z["beta"] for z in slots if z["legal"] and not z["selected"]),Q(0))
    SW=sum((z["beta"]*(1-1/z["W"]) for z in slots if z["legal"] and z["selected"]),Q(0))
    remaining=SW-aggregate
    if (H,S0,SK,SW,remaining)!=(Q(4963,17028),Q(0),Q(33,94),Q(286093,800316),Q(271055,763092)):
        reject("shared o7 exact SW ledger mismatch")
    r52_short_upper=sum((Q(r["positive_R25_pool_count"])*Q(r["f_st"])/r["R52_ordinary_exit_count"]
        for r in records if r["class"]=="C4_Ps_empty" and r["R52_target_hit_count"]>0
        and r["R52_ordinary_exit_count"]>0),Q(0))
    r52_long_upper=sum((Q(r["positive_R25_pool_count"])*Q(r["f_st"])/r["R52_ordinary_exit_count"]
        for r in records if r["class"]=="C14_borrowed_pair" and r["R52_target_hit_count"]>0
        and r["R52_ordinary_exit_count"]>0),Q(0))
    return {"receiver_index":receiver_index,"physical_key_sha256":digest,
        "formal_inverse_slots":len(slots),"selected_legal_inverse_slots":len(selected),
        "class_counts":class_counts,"selected_slot_rows":records,
        "sealed_zero_root_sources":sorted(zero_sources,key=lambda r:r["source_id"]),
        "four_source_aggregate_R21_increment":str(aggregate),
        "missing_one_source_mutation":{"remaining_increment":str(removed_source_total),"rejected":True},
        "target_root_mutation":{"original_K_gate_hits":candidate_gate["original_K_gate_target_hits"],
            "mutated_K_gate_hits":candidate_gate["mutated_target_root_hits"]},
        "K_gate_sensitivity":candidate_gate,
        "H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
        "R52_short_upper":str(r52_short_upper),"R52_long_upper":str(r52_long_upper),
        "remaining_SW_after_four_sources":str(remaining),
        "all_14_selected_slots_classified":len(records)==len(selected)}

def first_json_difference(a,b,path="$"):
    if type(a)!=type(b):
        return {"path":path,"producer_type":type(a).__name__,"verifier_type":type(b).__name__,
                "producer":repr(a),"verifier":repr(b)}
    if isinstance(a,dict):
        if set(a)!=set(b):
            return {"path":path,"producer_keys":sorted(a),"verifier_keys":sorted(b)}
        for key in sorted(a):
            d=first_json_difference(a[key],b[key],path+"."+str(key))
            if d:return d
    elif isinstance(a,list):
        if len(a)!=len(b):
            return {"path":path,"producer_length":len(a),"verifier_length":len(b),
                    "producer_values":repr(a),"verifier_values":repr(b)}
        for i,(x,y) in enumerate(zip(a,b)):
            d=first_json_difference(x,y,path+f"[{i}]")
            if d:return d
    elif a!=b:
        return {"path":path,"producer":repr(a),"verifier":repr(b)}
    return None
def reject(msg):raise SystemExit("INDEPENDENT_REJECT: "+msg)
def verify(proj,a):
    src=proj["source"];zero=proj["zero_root_row"]
    if src["source_id"]!=SOURCE_ID or zero["source_id"]!=SOURCE_ID:reject("wrong source")
    q=tuple(map(fr,src["source_key"]["Q"]));M=tuple(tuple(map(fr,p)) for p in src["source_key"]["matching"])
    E=tuple(tuple(map(fr,c)) for c in src["source_key"]["retained_even"]);odd=(q,)+SAT
    K,W,ch=metrics(odd,M,E)
    if K!=Q(51,47) or W!=Q(129,94):reject("R21 source K_k/W_s")
    if not f_connected():reject("F disconnected; R21 component exclusion unavailable")
    if zero["ordinary_roots"] or Q(zero["source_loss"])!=Q(2,43):reject("source is not zero-root with 2/43 loss")
    active={pk(p["pool_key"]):p for p in proj["pool_keys"]}
    if len(active)!=1440:reject("active pool set incomplete")
    pids={p["pool_id"]:p for p in proj["pool_keys"]}
    P={pk(pids[i]["pool_key"]) for i in src["P_s_pool_ids"]}
    if len(P)!=4 or not P.issubset(active):reject("wrong full P_s")
    expected=[]
    for i,C in enumerate(odd):
        for pos in range(len(C)):
            for p in M:expected.extend(emit(odd,i,pos,M,E,p))
    if len(expected)!=86 or len({x[0] for x in expected})!=86:reject("R21 full edge set")
    hits=[x for x in expected if x[0] in active]
    if len(hits)!=4 or {x[0] for x in hits}!=P:reject("R21 active pool hit set")
    exits={x[0]:x for x in expected if x[0] not in active}
    if len(exits)!=82:reject("R21 legal exit count")
    signatures=derive_signatures()
    if any((k[0],k[3]) in signatures for k in exits):
        reject("R21 exit intersects a positive R25 pool signature")
    if ch[0][4]!=86 or ch[0][5]!=Q(3,188) or any(c[4] for c in ch[1:]):reject("R21 channel edge weights")
    f=ch[0][5]/W
    if f!=Q(1,86):reject("normalized old source edge weight")
    rho={}
    for k in P:
        if Q(active[k]["h_t"])!=1 or Q(active[k]["rho_t"])!=1:reject("pool not fully saturated")
        rho[k]=Q(active[k]["rho_t"])
    ell=sum((rho[k]*f for k in P),Q(0))
    if ell!=Q(2,43):reject("source loss not 2/43")
    pi=Q(1,82);inc=ell*pi
    if inc!=Q(1,1763) or f+inc!=Q(1,82):reject("R50 row update weights")
    dmap=defaultdict(Q);icount=defaultdict(int)
    for e in proj["actual_recovery_edges"]:
        k=pk(e["receiver_key"]);dmap[k]+=Q(e["per_exit_restore"]);icount[k]+=1
    receiver_rows=a.get("receiver_columns")
    if not isinstance(receiver_rows,list) or len(receiver_rows)!=82:reject("missing R21 exit rows")
    if {pk(r["target_key"]) for r in receiver_rows}!=set(exits):reject("R21 exit target set differs")
    if len({pk(r["target_key"]) for r in receiver_rows})!=82:reject("duplicate physical receiver column")
    cache={};margins=[];sw_remaining_values=[];all_sw_known=True;processed_columns=0;inverse_slot_counts=[]
    for r in receiver_rows:
        k=pk(r["target_key"]);_,_,op=exits[k]
        got=r["R21_operation"]
        witness_fields={
          "odd_cycle_index":(got["odd_cycle_index"],op["odd_cycle_index"]),
          "root_position":(got["root_position"],op["root_position"]),
          "root":(fr(got["root"]),fr(op["root"])),
          "matching_index":(got["matching_index"],op["matching_index"]),
          "borrowed_pair":(ep(got["borrowed_pair"]),ep(op["borrowed_pair"])),
          "endpoint_order":(got["endpoint_order"],op["endpoint_order"]),
          "directed_output":(got["directed_output"],op["directed_output"]),
          "directed_even_rotation_key":(rot(got["directed_even"]),rot(op["directed_even"]))}
        bad={name:{"recorded":repr(actual),"independently_replayed":repr(expected)}
             for name,(actual,expected) in witness_fields.items() if actual!=expected}
        # The complete directed target is checked separately: cycle rotation
        # is legal, but reversal is not. Compare canonical physical keys and
        # also preserve the raw directed cycle for orientation diagnostics.
        recorded_target=pk(r["target_key"])
        replayed_target=k
        if recorded_target!=replayed_target:
            bad["complete_physical_target"]={"recorded":repr(recorded_target),
              "independently_replayed":repr(replayed_target)}
        if bad:
            reject("R21 operation witness mismatch at target="+repr(r["target_key"])+
                   " differences="+json.dumps(bad,default=str,sort_keys=True))
        slots=inverses(r["target_key"],cache)
        if len(slots)!=36:reject("receiver column does not have exactly 36 inverse slots")
        inverse_slot_counts.append(len(slots))
        processed_columns+=1
        claimed_slots=r.get("inverse_source_intersections")
        if not isinstance(claimed_slots,list) or len(claimed_slots)!=36:
            reject("missing complete 36-slot inverse-source intersection ledger")
        def slot_id(z):
            return (rot(z["even_cycle"]),ep(z["block"]),z["direction"])
        expected_slot_map={}
        for z in slots:
            ident=(rot(z["even_cycle"]),ep(z["slot"][4]),z["slot"][3])
            if ident in expected_slot_map:reject("duplicate inverse slot identity")
            expected_slot_map[ident]=z
        if len(expected_slot_map)!=36:reject("independent inverse enumeration is not 36 slots")
        seen_slot_ids=set()
        for cslot in claimed_slots:
            ident=slot_id(cslot["slot_id"])
            if ident not in expected_slot_map or ident in seen_slot_ids:
                reject("claimed inverse slot identity missing or duplicated")
            seen_slot_ids.add(ident)
            z=expected_slot_map[ident]
            skey_claim=sk(cslot["full_source_key"]["odd_cycles"],
                          cslot["full_source_key"]["matching"],
                          cslot["full_source_key"]["retained_even"])
            if skey_claim!=z["source"]:reject("full inverse source key mismatch")
            expected_fields={"endpoint_legal":z["legal"],
              "K_k":z["K"],"W_s":z["W"],"beta":z["beta"],
              "f_st":z["f"],"selected_R21_source":z["selected"]}
            for field,value in expected_fields.items():
                actual=cslot[field]
                if Q(actual)!=value if isinstance(value,Q) else actual!=value:
                    reject("inverse source field mismatch "+field)
        if seen_slot_ids!=set(expected_slot_map):reject("inverse slot ledger incomplete")
        B=sum((s["beta"] for s in slots),Q(0))
        if B>1:reject("R21 inverse beta bound")
        S0=(1-B)+sum((s["beta"] for s in slots if not s["legal"]),Q(0))
        SK=sum((s["beta"] for s in slots if s["legal"] and not s["selected"]),Q(0))
        SW=sum((s["beta"]*(1-1/s["W"]) for s in slots if s["legal"] and s["selected"]),Q(0))
        H=sum((s["f"] for s in slots if s["legal"] and s["selected"]),Q(0))
        wanted=sk(odd,M,E);match=[s for s in slots if s["source"]==wanted]
        if len(match)!=1 or not match[0]["legal"] or not match[0]["selected"] or match[0]["f"]!=f:
            reject("source 3240 is not a unique selected inverse")
        independently_r52=r52_long_audit(r["target_key"],slots,active,signatures)
        shared_14=shared_o7_14_slot_audit(r["target_key"],slots,proj,signatures,active)
        # Match selected-slot rows by full directed physical identity,
        # not their array index. Then compare every mathematical field.
        claimed_shared=r.get("shared_o7_14_slot_audit")
        # The producer attaches this certificate only to the two recognized
        # shared-o7 physical keys; for every other R21 exit both sides must
        # independently classify the field as absent (None).
        if shared_14 is None:
            if claimed_shared is not None:
                reject("unexpected shared o7 certificate on non-shared receiver")
            claimed_rows=None
            independent_rows=None
        else:
            if not isinstance(claimed_shared,dict):
                reject("shared o7 14-slot certificate missing at recognized physical key")
            claimed_rows=claimed_shared.get("selected_slot_rows")
            independent_rows=shared_14.get("selected_slot_rows")
            if not isinstance(claimed_rows,list) or not isinstance(independent_rows,list):
                reject("shared o7 selected-slot rows missing at recognized physical key")
        def shared_slot_identity(row):
            source=row["full_source_key"]
            source_id=sk(source["odd_cycles"],source["matching"],source["retained_even"])
            slot=row["slot"]
            return (source_id,rot(fr(slot["even_cycle_rotation"])),
                    ep(slot["physical_block"]),slot["direction"])
        producer_map={};verifier_map={}
        for label,rows,dest in (("producer",claimed_rows or [],producer_map),("verifier",independent_rows or [],verifier_map)):
            for idx,row in enumerate(rows):
                ident=shared_slot_identity(row)
                if ident in dest:reject("duplicate shared selected-slot physical identity in "+label)
                dest[ident]=row
        if set(producer_map)!=set(verifier_map):
            reject("shared selected-slot physical identity-set mismatch: "+
                json.dumps({"producer_only":[repr(x) for x in sorted(set(producer_map)-set(verifier_map),key=repr)],
                            "verifier_only":[repr(x) for x in sorted(set(verifier_map)-set(producer_map),key=repr)]}))
        for ident in sorted(producer_map,key=repr):
            difference=first_json_difference(producer_map[ident],verifier_map[ident],
                "$.shared_o7_14_slot_audit.selected_slot_rows[physical_identity="+repr(ident)+"]")
            if difference:
                reject("shared selected-slot field mismatch: "+
                       json.dumps(difference,default=str,sort_keys=True))
        if shared_14 is not None:
            claimed_outer=dict(claimed_shared);independent_outer=dict(shared_14)
            claimed_outer.pop("selected_slot_rows");independent_outer.pop("selected_slot_rows")
            shared_diff=first_json_difference(claimed_outer,independent_outer,
                                              "$.shared_o7_14_slot_audit")
            if shared_diff:
                reject("shared o7 14-slot summary mismatch: "+
                       json.dumps(shared_diff,default=str,sort_keys=True))
        claimed_r52=r.get("R52_long_operation_audit")
        if not isinstance(claimed_r52,dict) or not isinstance(independently_r52,dict):
            reject("R52 long audit object missing")
        claimed_rows=claimed_r52.get("all_source_rows")
        independent_rows=independently_r52.get("all_source_rows")
        if not isinstance(claimed_rows,list) or not isinstance(independent_rows,list):
            reject("R52 all_source_rows missing")
        def inverse_row_identity(row):
            source=row["full_source_key"]
            source_id=sk(source["odd_cycles"],source["matching"],source["retained_even"])
            slot=row["inverse_slot"]
            # Rotation only: rot() preserves orientation and never reverses.
            cycle_id=rot(fr(slot["even_cycle"]))
            block_id=ep(slot["block"])
            direction_id=slot["direction"]
            return (source_id,cycle_id,block_id,direction_id)
        claimed_row_map={};independent_row_map={}
        for label,audit_rows,dst in (("producer",claimed_rows,claimed_row_map),
                                     ("verifier",independent_rows,independent_row_map)):
            for index,row in enumerate(audit_rows):
                ident=inverse_row_identity(row)
                if ident in dst:
                    reject("duplicate R52 inverse source/slot identity in "+label+
                           " row "+str(index)+": "+repr(ident))
                dst[ident]=row
        producer_only=set(claimed_row_map)-set(independent_row_map)
        verifier_only=set(independent_row_map)-set(claimed_row_map)
        if producer_only or verifier_only:
            reject("R52 inverse source/slot identity-set mismatch: "+
                json.dumps({"producer_only":[repr(x) for x in sorted(producer_only,key=repr)],
                  "verifier_only":[repr(x) for x in sorted(verifier_only,key=repr)]},default=str))
        rotation_witness_count=0
        first_rotation_witness=None
        for ident in sorted(claimed_row_map,key=repr):
            left=dict(claimed_row_map[ident]);right=dict(independent_row_map[ident])
            left_slot=dict(left["inverse_slot"]);right_slot=dict(right["inverse_slot"])
            producer_raw_cycle=fr(left_slot["even_cycle"])
            verifier_raw_cycle=fr(right_slot["even_cycle"])
            producer_canonical_cycle=rot(producer_raw_cycle)
            verifier_canonical_cycle=rot(verifier_raw_cycle)
            if producer_canonical_cycle!=verifier_canonical_cycle:
                reject("R52 inverse cycle differs beyond cyclic rotation: "+
                       json.dumps({"identity":repr(ident),
                         "producer_raw_cycle":repr(producer_raw_cycle),
                         "verifier_raw_cycle":repr(verifier_raw_cycle),
                         "producer_canonical":repr(producer_canonical_cycle),
                         "verifier_canonical":repr(verifier_canonical_cycle)}))
            if producer_raw_cycle!=verifier_raw_cycle:
                rotation_witness_count+=1
                if first_rotation_witness is None:
                    first_rotation_witness={
                      "complete_source_key":left["full_source_key"],
                      "producer_raw_directed_cycle":[json_vertex(v) for v in producer_raw_cycle],
                      "verifier_raw_directed_cycle":[json_vertex(v) for v in verifier_raw_cycle],
                      "common_rotation_only_canonical_cycle":[json_vertex(v) for v in producer_canonical_cycle],
                      "physical_block":left_slot["block"],
                      "inverse_direction":left_slot["direction"]}
            # Normalize precisely this JSON-boundary field, after identity
            # matching has independently established same oriented cycle,
            # physical block and inverse direction.
            left_slot["even_cycle"]=[json_vertex(v) for v in rot(fr(left_slot["even_cycle"]))]
            right_slot["even_cycle"]=[json_vertex(v) for v in rot(fr(right_slot["even_cycle"]))]
            left["inverse_slot"]=left_slot;right["inverse_slot"]=right_slot
            difference=first_json_difference(left,right,
                "$.R52_long_operation_audit.all_source_rows[identity="+repr(ident)+"]")
            if difference:
                reject("R52 inverse source/operation/weight field mismatch: "+
                       json.dumps(difference,default=str,sort_keys=True))
        claimed_outer=dict(claimed_r52);independent_outer=dict(independently_r52)
        claimed_outer.pop("all_source_rows");independent_outer.pop("all_source_rows")
        difference=first_json_difference(claimed_outer,independent_outer,
                                          "$.R52_long_operation_audit")
        if difference:
            reject("R52 long audit summary mismatch: "+
                   json.dumps(difference,default=str,sort_keys=True))
        r52_upper_status=independently_r52["R52_long_upper_status"]
        if r52_upper_status=="PROVED_BY_COMPLETE_SELECTED_INVERSE_ENUMERATION":
            r52_upper=Q(independently_r52["R52_long_Delta_upper"])
            remaining_sw=SW-inc-r52_upper
            if remaining_sw<0:reject("SW does not cover known R21 plus R52 upper")
            sw_remaining_values.append(remaining_sw)
        else:
            r52_upper=None;remaining_sw="NOT_ESTABLISHED";all_sw_known=False
        c=r["column"];delta=dmap[k];incoming=icount[k];margin=1-H-delta-inc
        target_root=fr(r["target_key"]["root"])
        c4=next(tuple(map(fr,cc)) for cc in r["target_key"]["even_cycles"] if len(cc)==4)
        c4_core=sum(isinstance(v,int) and 0<=v<12 for v in c4)
        c4_all_ordinary=(c4_core==0)
        root_ordinary=isinstance(target_root,tuple) and target_root and target_root[0]=="o"
        long_lengths=[len(cc) for cc in r["target_key"]["even_cycles"] if len(cc)>4]
        target_long=max(long_lengths) if long_lengths else 0
        short_geometry=(c4_core==2 and len(c4)==4)
        long_domain=(root_ordinary and target_long>=30)
        r52_candidates=[]
        for z in slots:
            zroot=z["Q"][0];zordinary=isinstance(zroot,tuple) and zroot and zroot[0]=="o"
            qlen=len(z["Q"])
            core_matching={v for pp in z["M"] for v in pp if isinstance(v,int) and 0<=v<12}
            ordinary_roots=[]
            for qi,v in enumerate(z["Q"]):
                prev=z["Q"][qi-1];nxt=z["Q"][(qi+1)%len(z["Q"])]
                if (isinstance(v,tuple) and v and v[0]=="o" and
                    isinstance(prev,tuple) and prev and prev[0]=="o" and
                    isinstance(nxt,tuple) and nxt and nxt[0]=="o"):
                    ordinary_roots.append(v)
            if qlen==target_long-1 and zordinary and len(core_matching)>=4 and ordinary_roots:
                receiver_root_in_G=(z["Q"][0] in ordinary_roots)
                receiver_root_replay=[]
                if receiver_root_in_G:
                    raw=emit(z["odd_cycles"],0,0,z["M"],z["E"],z["slot"][4])
                    receiver_root_replay=[{"target":key_json(o[0]),
                        "endpoint_order":o[2]["endpoint_order"],"directed_output":o[2]["directed_output"],
                        "directed_even":[list(v) if isinstance(v,tuple) else v for v in o[2]["directed_even"]]}
                        for o in raw if o[0]==k]
                r52_candidates.append({"slot":{"even_cycle":[list(v) if isinstance(v,tuple) else v for v in z["even_cycle"]],
                    "even_length":z["slot"][1],"direction":z["slot"][3],
                    "block":[list(v) if isinstance(v,tuple) else v for v in z["slot"][4]]},
                    "full_source_key":source_json(z["odd_cycles"],z["M"],z["E"]),
                    "Q_length":qlen,"root":json_vertex(zroot),
                    "core_vertices_in_matching":sorted(core_matching),
                    # In this candidate-family loop ordinary_roots stores
                    # vertex values v (unlike r52_long_audit's G, which stores
                    # Q positions). Serialize each vertex directly.
                    "ordinary_roots":[json_vertex(v) for v in ordinary_roots],"g_s":len(ordinary_roots),
                    "receiver_root_in_G":receiver_root_in_G,
                    "receiver_root_R52_forward_replay_count":len(receiver_root_replay),
                    "receiver_root_R52_forward_replay":receiver_root_replay,
                    "K_k":str(z["K"]),"W_s":str(z["W"]),
                    "beta":str(z["beta"]),"f_st":str(z["f"]),
                    "selected_R21_source":z["selected"],"R52_long_e":target_long,
                    "R52_theorem_e_ge_30":target_long>=30})
        positive_pool=(target_root,mm(r["target_key"]["matching"])) in signatures
        if positive_pool:reject("receiver is a positive R25 pool signature")
        ext=r.get("external_source_intersection",{})
        expected_ext={"R21_I_inverse_slots":36,"all_36_R21_inverse_sources_explicitly_listed":True,
          "positive_R25_pool_signature":False,
          "R52_short_receiver_C4_core_endpoint_count":c4_core,
          "R52_short_requires_two_core_C4_endpoints":True,
          "R52_short_intersection":short_geometry,
          "R52_long_receiver_root_ordinary":root_ordinary,
          "R52_long_receiver_even_length":target_long,
          "R52_long_theorem_e_ge_30":target_long>=30,
          "R52_long_theorem_domain":long_domain,
          "R52_long_inverse_candidate_count":len(r52_candidates),
          "old_one_odd_and_modern_output_odd_cycle_count_at_most_two":True,
          "target_retained_odd_cycle_count":len(r["target_key"]["odd_cycles"]),
          "F_connected_component_extension_excluded":True,
          "R52_long_upper_status":r52_upper_status,
          "R52_long_Delta_upper":str(r52_upper) if r52_upper is not None else "NOT_ESTABLISHED",
          "R52_short_geometry_applicable":short_geometry,
          "scope":"finite selected R52-long inverse enumeration; short-family upper is established only when the two-core-endpoint geometry is absent"}
        if ext!=expected_ext:reject("external source intersection classification mismatch")
        claimed_candidates=r.get("R52_long_inverse_candidates")
        if not isinstance(claimed_candidates,list):
            reject("R52 long inverse candidate list missing")
        def candidate_identity(row):
            srcrow=row["full_source_key"]
            source_id=sk(srcrow["odd_cycles"],srcrow["matching"],srcrow["retained_even"])
            slotrow=row["slot"]
            slot_id=(rot(slotrow["even_cycle"]),ep(slotrow["block"]),slotrow["direction"])
            return (source_id,slot_id)
        claimed_map={};independent_map={}
        for label,seq,dst in (("producer",claimed_candidates,claimed_map),
                              ("verifier",r52_candidates,independent_map)):
            for index,row in enumerate(seq):
                ident=candidate_identity(row)
                if ident in dst:
                    reject("duplicate R52 inverse candidate identity in "+label+
                           " at index "+str(index)+": "+repr(ident))
                dst[ident]=row
        producer_only=set(claimed_map)-set(independent_map)
        verifier_only=set(independent_map)-set(claimed_map)
        if producer_only or verifier_only:
            reject("R52 inverse candidate identity-set mismatch: "+
                json.dumps({"producer_only":[repr(x) for x in sorted(producer_only,key=repr)],
                  "verifier_only":[repr(x) for x in sorted(verifier_only,key=repr)]},default=str))
        for ident in sorted(claimed_map,key=repr):
            # The inverse slot stores an oriented cycle with an arbitrary
            # starting vertex. Compare this one field modulo cyclic rotation
            # only. rot() never reverses orientation; block and direction
            # remain exact, as do the full directed source keys.
            claimed_row=dict(claimed_map[ident])
            independent_row=dict(independent_map[ident])
            claimed_slot=dict(claimed_row["slot"])
            independent_slot=dict(independent_row["slot"])
            claimed_slot["even_cycle"]=[list(v) if isinstance(v,tuple) else v
                for v in rot(fr(claimed_slot["even_cycle"]))]
            independent_slot["even_cycle"]=[list(v) if isinstance(v,tuple) else v
                for v in rot(fr(independent_slot["even_cycle"]))]
            claimed_row["slot"]=claimed_slot
            independent_row["slot"]=independent_slot
            difference=first_json_difference(claimed_row,independent_row,
                "$.R52_long_inverse_candidates[identity="+repr(ident)+"]")
            if difference:
                reject("R52 inverse candidate field mismatch: "+
                       json.dumps(difference,default=str,sort_keys=True))
        if S0+SK+SW!=1-H:reject("column slack identity")
        if margin<0:reject("R21 reroute exceeds component column capacity")
        claim=c.get("external_competition_delta_claim")
        if claim!="NOT_ESTABLISHED":
            if r52_upper is None:reject("EXTERNAL_CAPACITY_NOT_ESTABLISHED")
            external=Q(claim)
            if external<0 or external>remaining_sw:reject("EXTERNAL_SW_CAPACITY_OVERLOAD")
        checks={"H":H,"S0":S0,"SK":SK,"SW":SW,"existing_Delta_component":delta,
          "existing_incoming_edges_component":incoming,"R50_new_Delta":inc,
          "final_load_component":H+delta+inc,"remaining_component_margin":margin,
          "R52_long_upper_status":r52_upper_status,
          "R52_long_Delta_upper":str(r52_upper) if r52_upper is not None else "NOT_ESTABLISHED",
          "remaining_SW_after_R21_and_R52_upper":str(remaining_sw),
          "external_competition_delta_claim":"NOT_ESTABLISHED",
          "external_capacity_headroom_after_this_source":str(remaining_sw)}
        for field,value in checks.items():
            if Q(c[field])!=value if isinstance(value,Q) else c[field]!=value:
                reject("column field mismatch "+field)
        margins.append(margin)
    if processed_columns!=82 or len(receiver_rows)!=82:reject("not all 82 physical receiver columns were processed")
    if len(inverse_slot_counts)!=82 or any(n!=36 for n in inverse_slot_counts):
        reject("82-column inverse-slot coverage is incomplete")
    if Q(a["source"]["K_k"])!=K or Q(a["source"]["W_s"])!=W:reject("source K/W claim")
    if a["R25_positive_signature_universe"]!={"derived_count":19,
        "all_82_R21_exits_disjoint_from_every_positive_R25_signature":True}:reject("R25 signature disjointness")
    if a["R21_edge_partition"]!={"all_actual_R21_edges":86,"active_pool_edges":4,
        "legal_disjoint_R21_exits":82,"unique_physical_targets":86,
        "all_exits_disjoint_from_all_1440_active_pools":True}:reject("R21 edge partition")
    auth=a["authorization"]
    if auth.get("F_connected_for_R21_component_exclusion") is not True or auth.get("odd_cycle_count")!=5:
        reject("R21 target-layer structural exclusion hypotheses")
    rr=a["R50_row_update"]
    if Q(rr["pi_uniform"])!=pi or Q(rr["withdrawn_pool_mass"])!=ell or Q(rr["increment_per_R21_exit"])!=inc or Q(rr["final_weight_per_exit"])!=Q(1,82):reject("R50 row update")
    if Q(rr["row_sum_before"])!=1 or Q(rr["row_sum_after"])!=1 or Q(rr["row_sum_after_withdrawal_plus_reroute"])!=1:reject("row conservation")
    if Q(a["column_summary"]["minimum_remaining_margin_after_this_source"])!=min(margins):reject("minimum column margin")
    if a["column_summary"]["all_82_R52_long_upper_proved"] is not all_sw_known:
        reject("82-column R52 upper status summary")
    expected_sw_min=str(min(sw_remaining_values)) if all_sw_known and sw_remaining_values else "NOT_ESTABLISHED"
    if a["column_summary"]["minimum_SW_after_R21_and_R52_upper"]!=expected_sw_min:
        reject("minimum SW remaining summary")
    if a["column_summary"]["external_competition"]!="NOT_ESTABLISHED; bounded R52-long upper and remaining SW are recorded per column; other families are not set to zero":
        reject("external competition status")
    if a["status"]!="CONDITIONALLY_RESTORED_PENDING_EXTERNAL_CAPACITY":reject("status")
    return {"columns":processed_columns,"inverse_slots_per_column":sorted(set(inverse_slot_counts)),
            "total_inverse_slots":sum(inverse_slot_counts),
            "min_margin":min(margins),"source_loss":ell,"increment":inc}
def main(projection,audit):
    raw=Path(projection).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PROJECTION_SHA:reject("projection SHA")
    result=verify(json.loads(raw),json.loads(Path(audit).read_text()))
    print("R21_R50_INDEPENDENT_VERIFICATION_ACCEPT",json.dumps({k:str(v) for k,v in result.items()}))
if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("usage: verifier projection.json audit.json")
    main(*sys.argv[1:])
