#!/usr/bin/env python3
"""R21 I-layer reroute for the zero-ordinary-root R62 source 3240."""
import hashlib,json,sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path

PROJECTION_SHA="6a014a221876041a9b60532c64a8d3ee11af89fa8d0645e5cc8da876675d4634"
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
SOURCE_ID=3240
CORE_F={tuple(sorted(e)) for e in {
(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER={v:j for j,c in enumerate(SAT) for v in c}
SAT_F={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES={(0,c[0]) for c in SAT}
R25_C5={"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),
        "W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
R25_WEIGHTS={"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},
 "V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},
 "X1":{v:Q(1,5) for v in R25_C5["X1"]},
 "X2":{v:Q(1,5) for v in R25_C5["X2"]}}

def freeze(x):
    return tuple(freeze(y) for y in x) if isinstance(x,list) else x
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
    if isinstance(y,tuple) and y and y[0]=="o":return isinstance(x,int) and x in range(12)
    return False
def pair_key(p):return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom))
def matching_key(m):return tuple(sorted((pair_key(p) for p in m),key=repr))
def cycle_key(c):
    c=tuple(map(freeze,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def family(cs):return tuple(sorted((cycle_key(c) for c in cs),key=repr))
def physical_key(t):
    return (freeze(t["root"]),family(t["odd_cycles"]),family(t["even_cycles"]),matching_key(t["matching"]))
def key_json(k):
    def ser(x):return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}
def source_key(odd,m,e):
    return (family(odd),matching_key(m),family(e))
def source_json(odd,m,e):
    def ser(x):return [ser(y) for y in x] if isinstance(x,tuple) else x
    # Serialize the same rotation-only, cycle-family identity used by
    # source_key(); raw starting vertices are not physical source data.
    return {"odd_cycles":[ser(c) for c in family(odd)],
            "matching":[ser(p) for p in matching_key(m)],
            "retained_even":[ser(c) for c in family(e)]}

def derive_r25_signatures():
    signatures={}
    for name,support in R25_C5.items():
        for root,weight in R25_WEIGHTS[name].items():
            remaining=set(support)-{root}
            edges={tuple(sorted((u,v))) for u in remaining for v in remaining
                   if u<v and F(u,v)}
            def matchings(left):
                if not left:return [()]
                u=min(left);out=[]
                for v in sorted(left-{u}):
                    if (u,v) in edges:
                        out.extend([((u,v),)+tail for tail in matchings(left-{u,v})])
                return out
            found=matchings(remaining)
            if len(found)!=1:raise AssertionError(("R25 deletion matching not unique",name,root))
            key=(root,matching_key(found[0]))
            if key in signatures:raise AssertionError(("R25 signature collision",key))
            signatures[key]=(name,weight)
    if len(signatures)!=19:raise AssertionError(("derived positive R25 signature count",len(signatures)))
    return signatures

def F_connected():
    vertices=set(range(12))|{v for c in SAT for v in c}|{("o",i) for i in range(12)}
    start=next(iter(vertices));seen={start};stack=[start]
    while stack:
        u=stack.pop()
        for v in vertices-seen:
            if F(u,v):seen.add(v);stack.append(v)
    return len(seen)==len(vertices)

def phi(E):return sum((Q(len(c),2*(len(c)-1)) for c in E),Q(0))
def forward_channel(odd,ci,root_pos,M,E,pair):
    C=tuple(odd[ci]); rooted=C[root_pos:]+C[:root_pos]; path=rooted[1:]
    retained=[list(c) for j,c in enumerate(odd) if j!=ci]
    out=[]
    for endpoint_order,(x,y) in enumerate((tuple(pair),tuple(pair)[::-1])):
        if F(path[-1],x) and F(y,path[0]):
            cyc=tuple(path)+(x,y)
            for direction,directed in enumerate((cyc,tuple(reversed(cyc)))):
                t={"root":rooted[0],"odd_cycles":retained,
                   "even_cycles":[list(c) for c in E]+[list(directed)],
                   "matching":[list(z) for z in M if pair_key(z)!=pair_key(pair)]}
                out.append({"target":physical_key(t),"target_json":t,
                    "root_position":root_pos,"root":rooted[0],"cycle_index":ci,
                    "matching_index":next(i for i,p in enumerate(M) if pair_key(p)==pair_key(pair)),
                    "borrowed_pair":pair,"endpoint_order":endpoint_order,
                    "directed_output":direction,"directed_even":directed})
    return out

def row_metrics(odd,M,E):
    m=len(M);P=phi(E);Ktot=Q(0);Wtot=Q(0);channels=[]
    for ci,C in enumerate(odd):
        L=len(C);r=sum(not F(v,z) for v in C for p in M for z in p)
        A=P+Q(L+1,2*L)
        Ki=max(Q(0),Q(m)-Q(r,L))/A
        degree=0
        for pos in range(L):
            for pair in M:
                degree+=len(forward_channel(odd,ci,pos,M,E,pair))
        beta=Q(1,4*L*A);W_i=degree*beta
        Ktot+=Ki;Wtot+=W_i
        channels.append({"cycle_index":ci,"length":L,"r_i":r,"A_i":A,
                         "K_i":Ki,"actual_I_degree":degree,
                         "beta_i":beta,"W_i":W_i})
    return Ktot,Wtot,channels

def r52_long_operation_audit(target_key,slots,active,signatures,metric_cache):
    """Reverse all formal inverse sources and replay the original R52 ordinary-root exits."""
    target_json=key_json(target_key)
    target_root=freeze(target_json["root"])
    even=tuple(tuple(map(freeze,c)) for c in target_json["even_cycles"])
    long_lengths=[len(c) for c in even if len(c)>4]
    e=max(long_lengths) if long_lengths else 0
    target_canonical=physical_key(target_json)
    seen_sources=set();rows=[]
    for z in slots:
        q=z["Q"];M=z["M"];E=z["E"];odd=z["odd_cycles"]
        qlen=len(q)
        root=q[0]
        root_ordinary=isinstance(root,tuple) and root and root[0]=="o"
        core_matching={v for pp in M for v in pp if isinstance(v,int) and 0<=v<12}
        ordinary_roots=[]
        for qi,v in enumerate(q):
            prev=q[qi-1];nxt=q[(qi+1)%len(q)]
            if (isinstance(v,tuple) and v and v[0]=="o" and
                isinstance(prev,tuple) and prev and prev[0]=="o" and
                isinstance(nxt,tuple) and nxt and nxt[0]=="o"):
                ordinary_roots.append(qi)
        if qlen!=e-1 or not root_ordinary or len(core_matching)<4 or not ordinary_roots or not z["selected"]:
            continue
        sid=z["source_key"]
        if sid in seen_sources:continue
        seen_sources.add(sid)
        # Reconstruct the complete positive-R25 pool set from the original
        # root/deleted-matching signatures and forward operation, not from a
        # producer-supplied P_s list.
        ps={}
        r25_routes=[]
        for qi,v in enumerate(q):
            for mi,pair in enumerate(M):
                residual=matching_key(pp for pp in M if pair_key(pp)!=pair_key(pair))
                signature=signatures.get((v,residual))
                if signature is None:continue
                support_name,weight=signature
                outputs=forward_channel(odd,0,qi,M,E,pair)
                if len(outputs)!=4 or len({o["target"] for o in outputs})!=4:
                    raise AssertionError(("R52 source R25 pool output multiplicity",qi,mi,len(outputs)))
                route_keys=[]
                for out in outputs:
                    k=out["target"]
                    if k in ps and ps[k]["route"]!=(qi,mi):
                        raise AssertionError(("duplicate R25 pool target from distinct route",key_json(k)))
                    ps[k]={"route":(qi,mi),"support":support_name,"per_direction_weight":weight}
                    route_keys.append(key_json(k))
                r25_routes.append({"root_position":qi,"root":v,"matching_index":mi,
                    "borrowed_pair":[list(v0) if isinstance(v0,tuple) else v0 for v0 in pair],
                    "support":support_name,"per_direction_weight":str(weight),
                    "outputs":route_keys})
        f=z["beta"]/z["W_s"]
        known_pool_mass=Q(0);unknown_pool_keys=[];pool_rows=[]
        for pk0,info in ps.items():
            pdata=active.get(pk0)
            if pdata is None:
                rho=Q(0);unknown_pool_keys.append(key_json(pk0))
            else:
                h_pool=Q(pdata["h_t"]);rho=Q(pdata["rho_t"])
                if h_pool<0 or h_pool>1:raise AssertionError(("R52 active pool h outside R50 interval",str(h_pool)))
                if rho<0 or rho>1:raise AssertionError(("R52 active pool rho outside R50 interval",str(rho)))
                known_pool_mass+=rho*f
            pool_rows.append({"pool_key":key_json(pk0),"active_in_verified_component":pdata is not None,
                "rho_t":str(rho),"source_edge_weight":str(f),
                "known_loss_contribution":str(rho*f),"R25_route":info["route"],
                "support":info["support"],"per_direction_weight":str(info["per_direction_weight"])})
        # R52 §3: every actual ordinary root, every matching pair, both
        # attachment orders and both directed outputs. No inferred 12g count.
        exits=[]
        for qi in ordinary_roots:
            for mi,pair in enumerate(M):
                outs=forward_channel(odd,0,qi,M,E,pair)
                if len(outs)!=4:raise AssertionError(("R52 ordinary-root edge multiplicity",qi,mi,len(outs)))
                for out in outs:
                    if out["target"] in active:
                        raise AssertionError(("R52 ordinary-root exit hits active R25 pool",key_json(out["target"])))
                    exits.append({"target":out["target"],"target_json":out["target_json"],
                        "root_position":qi,"root":q[qi],"matching_index":mi,
                        "borrowed_pair":pair,"endpoint_order":out["endpoint_order"],
                        "directed_output":out["directed_output"],"directed_even":out["directed_even"]})
        exit_keys=[x["target"] for x in exits]
        if len(exits)!=12*len(ordinary_roots) or len(set(exit_keys))!=len(exits):
            raise AssertionError(("R52 ordinary-root exit set not 12g distinct",len(exits),len(ordinary_roots)))
        if any(x["target"][0] not in {q[i] for i in ordinary_roots} for x in exits):
            raise AssertionError("R52 exit root outside G_s")
        target_hits=[x for x in exits if x["target"]==target_canonical]
        if len(target_hits)>1:raise AssertionError("R52 source has duplicate edges to same physical target")
        # Since rho<=h<=1, every positive R25 pool can contribute at most f.
        ell_upper=len(ps)*f
        ell_known=known_pool_mass
        increment_upper=ell_upper/len(exits)
        increment_known=ell_known/len(exits)
        rows.append({"full_source_key":source_json(odd,M,E),
            "inverse_slot":{"even_cycle":[list(v) if isinstance(v,tuple) else v for v in z["even_cycle"]],
                "block":[list(v) if isinstance(v,tuple) else v for v in z["block"]],
                "direction":z["direction"]},
            "Q_length":qlen,"root":root,"core_vertices_in_matching":sorted(core_matching),
            "ordinary_root_positions":ordinary_roots,"g_s":len(ordinary_roots),
            "K_k":str(z["K_k"]),"W_s":str(z["W_s"]),"beta":str(z["beta"]),
            "old_normalized_edge_weight":str(f),"selected_original_R21":z["selected"],
            "R25_routes":r25_routes,"complete_P_s":[key_json(k) for k in ps],
            "P_s_count":len(ps),"P_s_pool_rows":pool_rows,
            "active_component_known_loss":str(ell_known),
            "unknown_pool_keys":unknown_pool_keys,
            "R50_loss_upper_using_rho_le_1":str(ell_upper),
            "R52_exit_count":len(exits),
            "R52_exit_weight_upper":str(increment_upper),
            "R52_exit_weight_known_component":str(increment_known),
            "target_hit_count":len(target_hits),
            "target_hit_operation":None if not target_hits else {
                "root_position":target_hits[0]["root_position"],"root":target_hits[0]["root"],
                "matching_index":target_hits[0]["matching_index"],
                "borrowed_pair":[list(v) if isinstance(v,tuple) else v for v in target_hits[0]["borrowed_pair"]],
                "endpoint_order":target_hits[0]["endpoint_order"],
                "directed_output":target_hits[0]["directed_output"],
                "directed_even":[list(v) if isinstance(v,tuple) else v for v in target_hits[0]["directed_even"]]}})
    total_upper=sum((Q(x["R52_exit_weight_upper"]) for x in rows if x["target_hit_count"]),Q(0))
    total_known=sum((Q(x["R52_exit_weight_known_component"]) for x in rows if x["target_hit_count"]),Q(0))
    c4_core_count=sum(isinstance(v,int) and 0<=v<12 for c in even if len(c)==4 for v in c)
    unknown_pool_count=sum(len(x["unknown_pool_keys"]) for x in rows)
    upper_proved=(c4_core_count!=2 and unknown_pool_count==0)
    return {"receiver_key":key_json(target_key),"receiver_root":target_root,
        "receiver_long_even_length":e,"receiver_C4_core_endpoint_count":c4_core_count,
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

def inverse_slots(target,metric_cache):
    root=freeze(target["root"]);even=tuple(tuple(map(freeze,c)) for c in target["even_cycles"])
    M=tuple(tuple(map(freeze,p)) for p in target["matching"])
    retained=tuple(tuple(map(freeze,c)) for c in target["odd_cycles"])
    out=[]
    for ci,R in enumerate(even):
        E=tuple(c for j,c in enumerate(even) if j!=ci);n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]);path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=F(root,path[0]) and F(root,path[-1])
            for direction in (0,1):
                old=(root,)+(path if direction==0 else tuple(reversed(path)))
                oldM=M+(block,);oldOdd=(old,)+retained
                sk=source_key(oldOdd,oldM,E)
                if sk not in metric_cache:metric_cache[sk]=row_metrics(oldOdd,oldM,E)
                Ktot,Wtot,channels=metric_cache[sk]
                beta=channels[0]["beta_i"]
                selected=legal and Ktot>=1 and Wtot>=1
                out.append({"component_index":ci,"even_length":n,"block_index":j,
                    "block":block,"even_cycle":R,"direction":direction,"Q":old,"M":oldM,"E":E,
                    "odd_cycles":oldOdd,"source_key":sk,"endpoint_legal":legal,
                    "K_k":Ktot,"W_s":Wtot,"beta":beta,
                    "f_st":beta/Wtot if selected else Q(0),"selected":selected})
    return out

SHARED_O7_RECEIVER_HASHES={
    "ccf17759b5127a6a30cf91bd60ae694a84d06c7222ca4a4892606bffe6f09d83":76,
    "2879e7aeeca143a388970493ede0b199086d835f14b647bcacfc3c1a83901670":77}
def shared_o7_candidate_gate_audit(target,slots,signatures):
    target_key=physical_key(target);target_root=target_key[0]
    rows=[]
    for z in slots:
        q=z["Q"];M0=z["M"];E0=z["E"];odd=z["odd_cycles"]
        coreM={v for pp in M0 for v in pp if isinstance(v,int) and 0<=v<12}
        G=[]
        for qi,v in enumerate(q):
            prev=q[qi-1];nxt=q[(qi+1)%len(q)]
            if (isinstance(v,tuple) and v and v[0]=="o" and
                isinstance(prev,tuple) and prev and prev[0]=="o" and
                isinstance(nxt,tuple) and nxt and nxt[0]=="o"):G.append(qi)
        if len(q)!=13 or not G or q[0] not in {q[i] for i in G} or len(coreM)<4 or not z["endpoint_legal"]:
            continue
        ps=set()
        for qi,v in enumerate(q):
            for mi,pair in enumerate(M0):
                residual=matching_key(pp for pp in M0 if pair_key(pp)!=pair_key(pair))
                if (v,residual) not in signatures:continue
                outs=forward_channel(odd,0,qi,M0,E0,pair)
                if len(outs)!=4 or len({o["target"] for o in outs})!=4:
                    raise AssertionError("shared o7 K-gate candidate R25 route multiplicity")
                ps.update(o["target"] for o in outs)
        exits=[]
        for qi in G:
            for pair in M0:
                outs=forward_channel(odd,0,qi,M0,E0,pair)
                if len(outs)!=4:raise AssertionError("shared o7 K-gate candidate exit multiplicity")
                exits.extend(o["target"] for o in outs)
        if len(exits)!=12*len(G) or len(set(exits))!=len(exits):
            raise AssertionError("shared o7 K-gate candidate exit uniqueness")
        f=z["beta"]/z["W_s"]
        cycle_id=cycle_key(z["even_cycle"])
        block_id=pair_key(z["block"])
        slot_identity={"even_cycle_rotation":[list(v) if isinstance(v,tuple) else v for v in cycle_id],
            "physical_block":[list(v) if isinstance(v,tuple) else v for v in block_id],
            "direction":z["direction"]}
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
            # rotation origins; the canonical identity above is invariant.
            "slot":{"even_length":z["even_length"],"direction":z["direction"],
                "block":[list(v) if isinstance(v,tuple) else v for v in z["block"]]},
            "Q":[list(v) if isinstance(v,tuple) else v for v in q],
            "ordinary_root_witnesses":ordinary_witnesses,
            "K_k":str(z["K_k"]),"W_s":str(z["W_s"]),"beta":str(z["beta"]),
            "f_st":str(f),"G_s":G,"P_s_count":len(ps),"exit_count":len(exits),
            "target_hit_count":sum(t==target_key for t in exits),
            "target_exit_keys":[key_json(t) for t in exits],
            "passes_original_K_gate":z["K_k"]>=1 and z["W_s"]>=1,
            "passes_widened_K_gate":z["K_k"]>=Q(42,47) and z["W_s"]>=1})
    rows.sort(key=lambda row:json.dumps(row["slot_identity"],sort_keys=True,separators=(",",":")))
    original_hits=sum(r["target_hit_count"] for r in rows if r["passes_original_K_gate"])
    widened_hits=sum(r["target_hit_count"] for r in rows if r["passes_widened_K_gate"])
    mutated=dict(target);mutated["root"]=("o",999)
    mutated_key=physical_key(mutated)
    mutated_hits=sum(sum(1 for item in r["target_exit_keys"] if physical_key(item)==mutated_key)
        for r in rows if r["passes_widened_K_gate"])
    return {"candidate_rows":rows,"candidate_count":len(rows),
        "original_K_gate_target_hits":original_hits,
        "widened_K_gate_target_hits":widened_hits,
        "mutated_target_root":key_json(mutated_key),
        "mutated_target_root_hits":mutated_hits}

def validate_shared_four_source_mass(rows):
    total=sum((Q(r["per_exit_increment"]) for r in rows),Q(0))
    if len(rows)!=4 or total!=Q(4,1763):
        raise AssertionError("shared o7 four-source mass mismatch")
    return total

def shared_o7_14_slot_audit(target,slots,fixed,signatures,active):
    k=physical_key(target)
    digest=hashlib.sha256(json.dumps(key_json(k),sort_keys=True,separators=(",",":")).encode()).hexdigest()
    receiver_index=SHARED_O7_RECEIVER_HASHES.get(digest)
    if receiver_index is None:return None
    if len(slots)!=36:raise AssertionError("shared o7 receiver formal slot count")
    selected=[z for z in slots if z["selected"]]
    if len(selected)!=14:raise AssertionError("shared o7 receiver selected slot count")
    zero_by_key={}
    for row in fixed["zero_ordinary_root_long_rows"]["rows"]:
        skey=row["source_key"]
        q=tuple(map(freeze,skey["Q"]));M0=tuple(tuple(map(freeze,p)) for p in skey["matching"])
        E0=tuple(tuple(map(freeze,c)) for c in skey["retained_even"])
        ident=source_key((q,)+SAT,M0,E0)
        if ident in zero_by_key:raise AssertionError("duplicate sealed zero-root source key")
        zero_by_key[ident]=row["source_id"]
    source_by_id={r["source_id"]:r for r in fixed["source_rows"]}
    pool_by_id={p["pool_id"]:physical_key(p["pool_key"]) for p in fixed["pool_keys"]}
    class_counts={"C4_Ps_empty":0,"C14_zero_ordinary_root":0,"C14_borrowed_pair":0}
    records=[];zero_sources=[]
    for z in selected:
        q=z["Q"];M0=z["M"];E0=z["E"];odd=z["odd_cycles"]
        ps={};routes=[]
        for qi,v in enumerate(q):
            for mi,pair in enumerate(M0):
                residual=matching_key(pp for pp in M0 if pair_key(pp)!=pair_key(pair))
                sig=signatures.get((v,residual))
                if sig is None:continue
                support,weight=sig
                outs=forward_channel(odd,0,qi,M0,E0,pair)
                if len(outs)!=4 or len({o["target"] for o in outs})!=4:
                    raise AssertionError("shared o7 R25 pool route multiplicity")
                for out in outs:
                    if out["target"] in ps and ps[out["target"]]["route"]!=(qi,mi):
                        raise AssertionError("shared o7 duplicate positive R25 pool target")
                    ps[out["target"]]={"route":(qi,mi),"support":support,"weight":weight}
                routes.append({"root_position":qi,"matching_index":mi,"support":support,
                    "per_direction_weight":str(weight),"outputs":[key_json(o["target"]) for o in outs]})
        G=[]
        for qi,v in enumerate(q):
            prev=q[qi-1];nxt=q[(qi+1)%len(q)]
            if (isinstance(v,tuple) and v and v[0]=="o" and
                isinstance(prev,tuple) and prev and prev[0]=="o" and
                isinstance(nxt,tuple) and nxt and nxt[0]=="o"):G.append(qi)
        exits=[]
        for qi in G:
            for mi,pair in enumerate(M0):
                outs=forward_channel(odd,0,qi,M0,E0,pair)
                if len(outs)!=4:raise AssertionError("shared o7 R52 ordinary-root output multiplicity")
                for out in outs:exits.append(out["target"])
        if len(exits)!=12*len(G) or len(set(exits))!=len(exits):
            raise AssertionError("shared o7 R52 exit count/uniqueness")
        target_hits=sum(t==k for t in exits)
        sid=zero_by_key.get(z["source_key"])
        f=z["beta"]/z["W_s"]
        target_increment=Q(0)
        if len(q)==3:
            category="C4_Ps_empty"
            if ps or G!=[0,1,2] or len(exits)!=36 or target_hits!=1:
                raise AssertionError("shared o7 C4 inverse slot exclusion mismatch")
        elif len(q)==13 and not G:
            category="C14_zero_ordinary_root"
            if sid is None or sid not in source_by_id or len(ps)!=4 or exits or target_hits:
                raise AssertionError("shared o7 zero-root inverse slot mismatch")
            source=source_by_id[sid]
            expected_ps={pool_by_id[i] for i in source["P_s_pool_ids"]}
            if expected_ps!=set(ps):raise AssertionError("shared o7 sealed source P_s mismatch")
            ell=sum((Q(active[pk]["rho_t"])*f for pk in ps),Q(0))
            if f!=Q(1,86) or ell!=Q(2,43) or ell!=Q(source["source_loss"]):
                raise AssertionError("shared o7 sealed source withdrawal mismatch")
            so=source["source_key"];sq=tuple(map(freeze,so["Q"]))
            sM=tuple(tuple(map(freeze,p)) for p in so["matching"])
            sE=tuple(tuple(map(freeze,c)) for c in so["retained_even"]);sodd=(sq,)+SAT
            Ksrc,Wsrc,channels=row_metrics(sodd,sM,sE)
            fs=channels[0]["beta_i"]/Wsrc
            all_edges=[]
            for ci,C in enumerate(sodd):
                for pos in range(len(C)):
                    for pair in sM:all_edges.extend(forward_channel(sodd,ci,pos,sM,sE,pair))
            if len(all_edges)!=86 or len({e["target"] for e in all_edges})!=86:
                raise AssertionError("shared o7 sealed source R21 edge count")
            pool_hits={e["target"] for e in all_edges if e["target"] in active}
            if pool_hits!=expected_ps:raise AssertionError("shared o7 sealed source actual pool-hit set")
            r21_exits=[e["target"] for e in all_edges if e["target"] not in active]
            if len(r21_exits)!=82 or len(set(r21_exits))!=82 or sum(t==k for t in r21_exits)!=1:
                raise AssertionError("shared o7 sealed source actual R21 exit set")
            inc=ell/len(r21_exits)
            if inc!=Q(1,1763):raise AssertionError("shared o7 sealed source per-exit increment")
            target_increment=inc
            zero_sources.append({"source_id":sid,"full_source_key":source_json(sodd,sM,sE),
                "source_loss":str(ell),"actual_R21_edges":len(all_edges),
                "actual_R21_edge_physical_keys":[key_json(e["target"]) for e in all_edges],
                "actual_pool_hits":len(pool_hits),
                "actual_pool_hit_physical_keys":[key_json(t) for t in sorted(pool_hits,key=repr)],
                "actual_external_exits":len(r21_exits),
                "actual_external_exit_physical_keys":[key_json(t) for t in r21_exits],
                "receiver_physical_key":key_json(k),
                "target_hit_count":sum(e["target"]==k for e in all_edges),
                "normalized_old_edge_weight":str(fs),"per_exit_increment":str(inc),
                "full_P_s_pool_ids":source["P_s_pool_ids"]})
        elif len(q)==13 and G:
            category="C14_borrowed_pair"
            if len(G)!=1 or G[0]==0 or len(ps)!=4 or len(exits)!=12 or target_hits:
                raise AssertionError("shared o7 borrowed-pair inverse slot exclusion mismatch")
        else:
            raise AssertionError(("shared o7 selected inverse slot has unclassified shape",len(q),G,len(ps)))
        class_counts[category]+=1
        slot_cycle=cycle_key(z["even_cycle"]);slot_block=pair_key(z["block"])
        ser=lambda x:[ser(y) for y in x] if isinstance(x,tuple) else x
        full_source=source_json(odd,M0,E0)
        slot_identity={"full_source_key":full_source,
            "even_cycle_rotation":ser(slot_cycle),"physical_block":ser(slot_block),
            "direction":z["direction"]}
        records.append({"class":category,"slot_identity":slot_identity,
            "slot":{"even_cycle_rotation":ser(slot_cycle),"physical_block":ser(slot_block),
                "direction":z["direction"]},
            "full_source_key":full_source,"K_k":str(z["K_k"]),
            "W_s":str(z["W_s"]),"beta":str(z["beta"]),"f_st":str(f),
            "positive_R25_pool_count":len(ps),"positive_R25_pool_keys":[key_json(pk) for pk in ps],
            "ordinary_root_positions":G,"R52_ordinary_exit_count":len(exits),
            "R52_ordinary_exit_keys":[key_json(t) for t in exits],
            "R52_target_hit_count":target_hits,"R21_increment_to_target":str(target_increment),
            "sealed_zero_root_source_id":sid})
    records.sort(key=lambda row:json.dumps(row["slot_identity"],sort_keys=True,separators=(",",":")))
    if class_counts!={"C4_Ps_empty":8,"C14_zero_ordinary_root":4,"C14_borrowed_pair":2}:
        raise AssertionError(("shared o7 14-slot class counts",class_counts))
    if len(zero_sources)!=class_counts["C14_zero_ordinary_root"]:
        raise AssertionError("shared o7 sealed zero-root source count mismatch")
    aggregate=validate_shared_four_source_mass(zero_sources)
    removed_source_total=sum((Q(r["per_exit_increment"]) for r in zero_sources[1:]),Q(0))
    try:validate_shared_four_source_mass(zero_sources[1:])
    except AssertionError as err:
        if str(err)!="shared o7 four-source mass mismatch":raise
    else:raise AssertionError("shared o7 missing-source mutation was accepted")
    candidate_gate=shared_o7_candidate_gate_audit(target,slots,signatures)
    if candidate_gate["candidate_count"]!=6 or candidate_gate["original_K_gate_target_hits"]!=0 or candidate_gate["widened_K_gate_target_hits"]!=6:
        raise AssertionError(("shared o7 K-gate sensitivity mismatch",candidate_gate))
    if candidate_gate["mutated_target_root_hits"]==candidate_gate["widened_K_gate_target_hits"]:
        raise AssertionError("shared o7 target-root mutation did not change widened-gate hit count")
    B=sum((z["beta"] for z in slots),Q(0))
    H=sum((z["f_st"] for z in slots if z["endpoint_legal"] and z["selected"]),Q(0))
    S0=(1-B)+sum((z["beta"] for z in slots if not z["endpoint_legal"]),Q(0))
    SK=sum((z["beta"] for z in slots if z["endpoint_legal"] and not z["selected"]),Q(0))
    SW=sum((z["beta"]*(1-1/z["W_s"]) for z in slots if z["endpoint_legal"] and z["selected"]),Q(0))
    remaining=SW-aggregate
    if (H,S0,SK,SW,remaining)!=(Q(4963,17028),Q(0),Q(33,94),Q(286093,800316),Q(271055,763092)):
        raise AssertionError(("shared o7 exact SW ledger mismatch",H,S0,SK,SW,remaining))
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

def main(projection_path,out_path):
    raw=Path(projection_path).read_bytes();sha=hashlib.sha256(raw).hexdigest()
    if sha!=PROJECTION_SHA:raise SystemExit(("projection SHA mismatch",sha))
    x=json.loads(raw)
    if x["schema"]!="r62-zero-root-r21-projection-v2":raise SystemExit("wrong projection schema")
    source=x["source"];zero=x["zero_root_row"]
    if source["source_id"]!=SOURCE_ID or zero["source_id"]!=SOURCE_ID:raise SystemExit("wrong source id")
    q=tuple(map(freeze,source["source_key"]["Q"]))
    M=tuple(tuple(map(freeze,p)) for p in source["source_key"]["matching"])
    E=tuple(tuple(map(freeze,c)) for c in source["source_key"]["retained_even"])
    odd=(q,)+SAT
    Ktot,Wtot,channels=row_metrics(odd,M,E)
    if Ktot!=Q(51,47) or Wtot!=Q(129,94):raise AssertionError(("R21 source row gate/weight",Ktot,Wtot))
    if len(q)!=13 or zero["ordinary_roots"]!=[] or Q(zero["source_loss"])!=Q(2,43):raise AssertionError("wrong zero-root source")
    if len(source["P_s_pool_ids"])!=4:raise AssertionError("source P_s must have four pool keys")
    pool_by_id={p["pool_id"]:p for p in x["pool_keys"]}
    active={physical_key(p["pool_key"]):p for p in x["pool_keys"]}
    P_s={physical_key(pool_by_id[i]["pool_key"]) for i in source["P_s_pool_ids"]}
    if len(active)!=1440 or len(P_s)!=4 or not P_s.issubset(active):raise AssertionError("active pool/P_s provenance mismatch")
    existing_delta=defaultdict(Q);existing_incoming=defaultdict(int)
    for er in x["actual_recovery_edges"]:
        k=physical_key(er["receiver_key"])
        existing_delta[k]+=Q(er["per_exit_restore"]);existing_incoming[k]+=1

    signatures=derive_r25_signatures()
    connected=F_connected()
    if not connected:raise AssertionError("F is not connected; R21 component-exclusion hypothesis unavailable")
    all_edges=[]
    for ci,C in enumerate(odd):
        for pos in range(len(C)):
            for pair in M:
                all_edges.extend(forward_channel(odd,ci,pos,M,E,pair))
    if len(all_edges)!=86 or len({e["target"] for e in all_edges})!=86:
        raise AssertionError(("R21 full source edge count/uniqueness",len(all_edges)))
    pool_hits=[e for e in all_edges if e["target"] in active]
    if {e["target"] for e in pool_hits}!=P_s or len(pool_hits)!=4:
        raise AssertionError(("active pool hits do not equal full P_s",len(pool_hits)))
    exits=[e for e in all_edges if e["target"] not in active]
    if len(exits)!=82 or len({e["target"] for e in exits})!=82:
        raise AssertionError(("R21 disjoint exit set",len(exits)))
    if any((e["target"][0],e["target"][3]) in signatures for e in exits):
        raise AssertionError("an R21 exit is also a positive R25 pool signature")
    # The only nonzero channel is the 13-cycle. Its 86 actual edges all have
    # beta=3/188; W=129/94, hence normalized f=1/86.
    if channels[0]["actual_I_degree"]!=86 or channels[0]["beta_i"]!=Q(3,188):
        raise AssertionError("wrong core-channel I degree/weight")
    if any(c["actual_I_degree"] for c in channels[1:]):raise AssertionError("satellite channel unexpectedly has I edges")
    f=channels[0]["beta_i"]/Wtot
    if f!=Q(1,86):raise AssertionError(("normalized old edge weight",f))
    rho_by_pool={}
    for k in P_s:
        p=active[k]
        rho=Q(p["rho_t"]);h=Q(p["h_t"])
        if h!=1 or rho!=1:raise AssertionError(("selected pool is not fully occupied",str(h),str(rho)))
        rho_by_pool[k]=rho
    ell=sum((rho_by_pool[k]*f for k in P_s),Q(0))
    if ell!=Q(2,43):raise AssertionError(("source loss",ell))
    pi=Q(1,len(exits));increment=ell*pi
    if increment!=Q(1,1763):raise AssertionError(("exit increment",increment))
    final_edge_weight=f+increment
    if final_edge_weight!=Q(1,82):raise AssertionError(("final row edge weight",final_edge_weight))
    metric_cache={};exit_rows=[];column_min=None;sw_min=None;r52_upper_max=Q(0);sw_remaining_rows=[];all_r52_upper_proved=True
    for edge in exits:
        target=edge["target_json"];slots=inverse_slots(target,metric_cache)
        B=sum((s["beta"] for s in slots),Q(0))
        if B>1:raise AssertionError(("R21 inverse beta upper bound",B))
        S0=(1-B)+sum((s["beta"] for s in slots if not s["endpoint_legal"]),Q(0))
        SK=sum((s["beta"] for s in slots if s["endpoint_legal"] and not s["selected"]),Q(0))
        SW=sum((s["beta"]*(1-1/s["W_s"]) for s in slots if s["endpoint_legal"] and s["selected"]),Q(0))
        H=sum((s["f_st"] for s in slots if s["endpoint_legal"] and s["selected"]),Q(0))
        if S0+SK+SW!=1-H:raise AssertionError(("R21 column slack identity",S0,SK,SW,H))
        # The full source identity includes all five odd cycles, matching and
        # old even skeleton; directed-cycle rotations alone are normalized.
        wanted=source_key(odd,M,E)
        matches=[s for s in slots if s["source_key"]==wanted]
        if len(matches)!=1:raise AssertionError(("source 3240 inverse identity not unique",len(matches)))
        sl=matches[0]
        if not sl["endpoint_legal"] or not sl["selected"] or sl["f_st"]!=f:
            raise AssertionError("source 3240 R21 exit not a selected legal inverse")
        k=edge["target"];delta=existing_delta[k];incoming=existing_incoming[k]
        target_physical_key=edge["target"]
        target_root=freeze(target["root"])
        c4=next(tuple(map(freeze,c)) for c in target["even_cycles"] if len(c)==4)
        c4_core_vertices=sum(isinstance(v,int) and 0<=v<12 for v in c4)
        c4_all_ordinary=(c4_core_vertices==0)
        target_root_ordinary=isinstance(target_root,tuple) and target_root and target_root[0]=="o"
        long_even_lengths=[len(c) for c in target["even_cycles"] if len(c)>4]
        target_long_length=max(long_even_lengths) if long_even_lengths else 0
        # R52 short receiver geometry requires exactly two core endpoints
        # in the C4. R52 long theorem is only stated for e>=30.
        r52_short_receiver_geometry=(c4_core_vertices==2 and len(c4)==4)
        r52_long_theorem_domain=(target_root_ordinary and target_long_length>=30)
        r52_long_inverse_candidates=[]
        for z in slots:
            zroot=z["Q"][0]
            zordinary=isinstance(zroot,tuple) and zroot and zroot[0]=="o"
            qlen=len(z["Q"])
            core_matching_vertices={v for pair0 in z["M"] for v in pair0
                if isinstance(v,int) and 0<=v<12}
            ordinary_roots=[]
            for qi,v in enumerate(z["Q"]):
                prev=z["Q"][qi-1];nxt=z["Q"][(qi+1)%len(z["Q"])]
                if (isinstance(v,tuple) and v and v[0]=="o" and
                    isinstance(prev,tuple) and prev and prev[0]=="o" and
                    isinstance(nxt,tuple) and nxt and nxt[0]=="o"):
                    ordinary_roots.append(v)
            if qlen==target_long_length-1 and zordinary and len(core_matching_vertices)>=4 and ordinary_roots:
                receiver_root_in_G=(z["Q"][0] in ordinary_roots)
                receiver_root_replay=[]
                if receiver_root_in_G:
                    raw=forward_channel(z["odd_cycles"],0,0,z["M"],z["E"],z["block"])
                    receiver_root_replay=[{"target":key_json(o["target"]),
                        "endpoint_order":o["endpoint_order"],"directed_output":o["directed_output"],
                        "directed_even":[list(v) if isinstance(v,tuple) else v for v in o["directed_even"]]}
                        for o in raw if o["target"]==target_physical_key]
                r52_long_inverse_candidates.append({
                    "slot":{"even_cycle":[list(v) if isinstance(v,tuple) else v for v in z["even_cycle"]],
                      "even_length":z["even_length"],"direction":z["direction"],
                      "block":[list(v) if isinstance(v,tuple) else v for v in z["block"]]},
                    "full_source_key":source_json(z["odd_cycles"],z["M"],z["E"]),
                    "Q_length":qlen,"root":zroot,
                    "core_vertices_in_matching":sorted(core_matching_vertices),
                    "ordinary_roots":ordinary_roots,"g_s":len(ordinary_roots),
                    "receiver_root_in_G":receiver_root_in_G,
                    "receiver_root_R52_forward_replay_count":len(receiver_root_replay),
                    "receiver_root_R52_forward_replay":receiver_root_replay,
                    "K_k":str(z["K_k"]),"W_s":str(z["W_s"]),
                    "beta":str(z["beta"]),"f_st":str(z["f_st"]),
                    "selected_R21_source":z["selected"],
                    "R52_long_e":target_long_length,
                    "R52_theorem_e_ge_30":target_long_length>=30})
        r25_positive_pool_signature=(target_root,matching_key(target["matching"])) in signatures
        if r25_positive_pool_signature:raise AssertionError("receiver is an original positive R25 pool")
        margin=1-H-delta-increment
        # Both ordinary-root and core-root receiver branches require the
        # complete R52 inverse audit before any R52 upper bound is read.
        r52_audit=r52_long_operation_audit(k,slots,active,signatures,metric_cache)
        shared_14=shared_o7_14_slot_audit(target,slots,x,signatures,active)
        r52_upper_status=r52_audit["R52_long_upper_status"]
        if r52_upper_status=="PROVED_BY_COMPLETE_SELECTED_INVERSE_ENUMERATION":
            r52_upper=Q(r52_audit["R52_long_Delta_upper"])
            remaining_sw=SW-increment-r52_upper
            if remaining_sw<0:raise AssertionError(("SW does not cover known R21 plus R52 upper",str(SW),str(increment),str(r52_upper)))
            if r52_upper>r52_upper_max:r52_upper_max=r52_upper
            sw_remaining_rows.append(remaining_sw)
        else:
            r52_upper=None;remaining_sw="NOT_ESTABLISHED"
            all_r52_upper_proved=False
        if sw_min is None or SW<sw_min:sw_min=SW
        if margin<0:raise AssertionError(("R21 reroute exceeds component column capacity",str(margin)))
        if column_min is None or margin<column_min:column_min=margin
        exit_rows.append({"target_key":key_json(k),"source_id":SOURCE_ID,
          "R52_long_operation_audit":r52_audit,
          "shared_o7_14_slot_audit":shared_14,
          "R21_operation":{"odd_cycle_index":edge["cycle_index"],"root_position":edge["root_position"],
            "root":edge["root"],"matching_index":edge["matching_index"],
            "borrowed_pair":[list(z) if isinstance(z,tuple) else z for z in edge["borrowed_pair"]],
            "endpoint_order":edge["endpoint_order"],"directed_output":edge["directed_output"],
            "directed_even":[list(z) if isinstance(z,tuple) else z for z in edge["directed_even"]]},
          "inverse_slot":{"component_index":sl["component_index"],"even_length":sl["even_length"],
            "block_index":sl["block_index"],"block":[list(z) if isinstance(z,tuple) else z for z in sl["block"]],
            "direction":sl["direction"],"endpoint_legal":sl["endpoint_legal"],
            "K_k":str(sl["K_k"]),"W_s":str(sl["W_s"]),"beta":str(sl["beta"]),"f_st":str(sl["f_st"])},
          "inverse_source_intersections":[{"slot_id":{"even_cycle":[list(v) if isinstance(v,tuple) else v for v in z["even_cycle"]],
              "even_length":z["even_length"],"direction":z["direction"],
              "block":[list(v) if isinstance(v,tuple) else v for v in z["block"]]},
            "full_source_key":source_json(z["odd_cycles"],z["M"],z["E"]),
            "endpoint_legal":z["endpoint_legal"],"K_k":str(z["K_k"]),
            "W_s":str(z["W_s"]),"beta":str(z["beta"]),"f_st":str(z["f_st"]),
            "selected_R21_source":z["selected"]}
            for z in slots],
          "external_source_intersection":{"R21_I_inverse_slots":len(slots),
            "all_36_R21_inverse_sources_explicitly_listed":True,
            "positive_R25_pool_signature":r25_positive_pool_signature,
            "R52_short_receiver_C4_core_endpoint_count":c4_core_vertices,
            "R52_short_requires_two_core_C4_endpoints":True,
            "R52_short_intersection":r52_short_receiver_geometry,
            "R52_long_receiver_root_ordinary":target_root_ordinary,
            "R52_long_receiver_even_length":target_long_length,
            "R52_long_theorem_e_ge_30":target_long_length>=30,
            "R52_long_theorem_domain":r52_long_theorem_domain,
            "R52_long_inverse_candidate_count":len(r52_long_inverse_candidates),
            "old_one_odd_and_modern_output_odd_cycle_count_at_most_two":True,
            "target_retained_odd_cycle_count":len(target["odd_cycles"]),
            "F_connected_component_extension_excluded":connected,
            "R52_long_upper_status":r52_upper_status,
            "R52_long_Delta_upper":str(r52_upper) if r52_upper is not None else "NOT_ESTABLISHED",
            "R52_short_geometry_applicable":r52_short_receiver_geometry,
            "scope":"finite selected R52-long inverse enumeration; short-family upper is established only when the two-core-endpoint geometry is absent"},
          "R52_long_inverse_candidates":r52_long_inverse_candidates,
          "column":{"formal_inverse_slots":len(slots),"inverse_beta_sum":str(B),
            "H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
            "existing_Delta_component":str(delta),"existing_incoming_edges_component":incoming,
            "R50_new_Delta":str(increment),"final_load_component":str(H+delta+increment),
            "remaining_component_margin":str(margin),
            "R52_long_upper_status":r52_upper_status,
            "R52_long_Delta_upper":str(r52_upper) if r52_upper is not None else "NOT_ESTABLISHED",
            "remaining_SW_after_R21_and_R52_upper":str(remaining_sw),
            "external_competition_delta_claim":"NOT_ESTABLISHED",
            "external_capacity_headroom_after_this_source":str(remaining_sw),
            "external_competition_condition":"actual other-family external Delta remains NOT_ESTABLISHED; any future numeric claim must be <= remaining_SW_after_R21_and_R52_upper"}})
    if len(exit_rows)!=82:raise AssertionError("wrong exit ledger length")
    # Row conservation: 4 pool edges are withdrawn; 82 exits are reweighted to 1/82.
    before=86*f
    after=82*final_edge_weight
    if before!=1 or after!=1 or before-ell+82*increment!=1:
        raise AssertionError(("R50 source-row conservation",before,after,ell,increment))
    result={"scope":"one actual source 3240 rerouted using the original R21 k-odd I operation; not a global proof",
      "provenance":{"projection_sha256":sha,"fixed_point_sha256":FIXED_SHA,
        "source_id":SOURCE_ID,"active_pool_count":len(active),"existing_component_recovery_edges":len(x["actual_recovery_edges"])},
      "source":{"source_key":source["source_key"],"odd_cycle_count":len(odd),
        "R21_channels":[{k:str(v) if isinstance(v,Q) else v for k,v in c.items()} for c in channels],
        "K_k":str(Ktot),"W_s":str(Wtot),"old_edge_beta":str(channels[0]["beta_i"]),
        "old_normalized_edge_weight":str(f),"full_P_s_count":len(P_s),
        "P_s_pool_ids":source["P_s_pool_ids"],"pool_hits":len(pool_hits),
        "source_loss":str(ell),"ordinary_roots":[]},
      "R25_positive_signature_universe":{"derived_count":len(signatures),
        "all_82_R21_exits_disjoint_from_every_positive_R25_signature":True},
      "R21_edge_partition":{"all_actual_R21_edges":len(all_edges),
        "active_pool_edges":len(pool_hits),"legal_disjoint_R21_exits":len(exits),
        "unique_physical_targets":len({e["target"] for e in all_edges}),
        "all_exits_disjoint_from_all_1440_active_pools":True},
      "R50_row_update":{"formula":"f'_st=f_st-1_(t in P_s)rho_t f_st+ell_s*pi_st",
        "pi_uniform":str(pi),"withdrawn_pool_mass":str(ell),
        "increment_per_R21_exit":str(increment),"final_weight_per_exit":str(final_edge_weight),
        "row_sum_before":str(before),"row_sum_after":str(after),
        "row_sum_after_withdrawal_plus_reroute":str(before-ell+82*increment)},
      "receiver_columns":exit_rows,
      "column_summary":{"count":len(exit_rows),
        "minimum_SW_before_new_increment":str(sw_min),
        "minimum_SW_after_new_increment":str(sw_min-increment),
        "maximum_R52_long_external_Delta_upper":str(r52_upper_max),
        "all_82_R52_long_upper_proved":all_r52_upper_proved,
        "minimum_SW_after_R21_and_R52_upper":str(min(sw_remaining_rows)) if all_r52_upper_proved and sw_remaining_rows else "NOT_ESTABLISHED",
        "minimum_remaining_margin_after_this_source":str(column_min),
        "maximum_H":str(max(Q(c["column"]["H"]) for c in exit_rows)),
        "minimum_H":str(min(Q(c["column"]["H"]) for c in exit_rows)),
        "all_component_capacity_checks_pass":True,
        "external_competition":"NOT_ESTABLISHED; bounded R52-long upper and remaining SW are recorded per column; other families are not set to zero"},
      "authorization":{"operation":"R21 I-layer, all odd-cycle channels, actual root and matching choices",
        "F_connected_for_R21_component_exclusion":connected,
        "odd_cycle_count":len(odd),
        "R25_positive_signature_not_required_for_R21_I_exit":True,
        "R52_ordinary_root_not_required_for_R21_I_exit":True,
        "all_82_edges_are_original_R21_I_edges":True},
      "status":"CONDITIONALLY_RESTORED_PENDING_EXTERNAL_CAPACITY"}
    Path(out_path).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"source_id":SOURCE_ID,"K_k":str(Ktot),"W_s":str(Wtot),
      "R21_edges":len(all_edges),"pool_hits":len(pool_hits),"disjoint_exits":len(exits),
      "loss":str(ell),"increment_per_exit":str(increment),"row_sum_after":str(after),
      "receiver_columns":len(exit_rows),"minimum_remaining_component_margin":str(column_min),
      "status":result["status"]},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("usage: audit_r62_zero_root_r21_repair.py projection.json output.json")
    main(*sys.argv[1:])
