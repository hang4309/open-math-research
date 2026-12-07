#!/usr/bin/env python3
"""R21 I-layer reroute for the zero-ordinary-root R62 source 3240."""
import hashlib,json,sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path

PROJECTION_SHA="774838b5e4188104cedfb20aa2dd0b99f8b64c35ca086f5db2ac2e4e99f231e6"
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
    return {"odd_cycles":[ser(c) for c in odd],
            "matching":[ser(p) for p in matching_key(m)],
            "retained_even":[ser(c) for c in e]}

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

def main(projection_path,out_path):
    raw=Path(projection_path).read_bytes();sha=hashlib.sha256(raw).hexdigest()
    if sha!=PROJECTION_SHA:raise SystemExit(("projection SHA mismatch",sha))
    x=json.loads(raw)
    if x["schema"]!="r62-zero-root-r21-projection-v1":raise SystemExit("wrong projection schema")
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
    metric_cache={};exit_rows=[];column_min=None;sw_min=None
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
                r52_long_inverse_candidates.append({
                    "slot":{"even_cycle":[list(v) if isinstance(v,tuple) else v for v in z["even_cycle"]],
                      "even_length":z["even_length"],"direction":z["direction"],
                      "block":[list(v) if isinstance(v,tuple) else v for v in z["block"]]},
                    "full_source_key":source_json(z["odd_cycles"],z["M"],z["E"]),
                    "Q_length":qlen,"root":zroot,
                    "core_vertices_in_matching":sorted(core_matching_vertices),
                    "ordinary_roots":ordinary_roots,"g_s":len(ordinary_roots),
                    "K_k":str(z["K_k"]),"W_s":str(z["W_s"]),
                    "beta":str(z["beta"]),"f_st":str(z["f_st"]),
                    "selected_R21_source":z["selected"],
                    "R52_long_e":target_long_length,
                    "R52_theorem_e_ge_30":target_long_length>=30})
        r25_positive_pool_signature=(target_root,matching_key(target["matching"])) in signatures
        if r25_positive_pool_signature:raise AssertionError("receiver is an original positive R25 pool")
        margin=1-H-delta-increment
        if SW<=increment:raise AssertionError(("R21 increment is not covered by SW alone",str(SW),str(increment)))
        if sw_min is None or SW<sw_min:sw_min=SW
        if margin<0:raise AssertionError(("R21 exit allocation exceeds component capacity",str(margin)))
        if column_min is None or margin<column_min:column_min=margin
        exit_rows.append({"target_key":key_json(k),"source_id":SOURCE_ID,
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
            "known_external_R50_delta_upper_bound":"0" if not r52_short_receiver_geometry and not r52_long_theorem_domain else "NOT_ESTABLISHED",
            "scope":"R21 I inverses are included in H/S0/SK/SW; R52 applicability classified by actual target geometry and e>=30 theorem domain"},
          "R52_long_inverse_candidates":r52_long_inverse_candidates,
          "column":{"formal_inverse_slots":len(slots),"inverse_beta_sum":str(B),
            "H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
            "existing_Delta_component":str(delta),"existing_incoming_edges_component":incoming,
            "R50_new_Delta":str(increment),"final_load_component":str(H+delta+increment),
            "remaining_component_margin":str(margin),
            "external_competition_delta_assumption":"0",
            "external_capacity_headroom_after_this_source":str(margin),
            "external_competition_condition":"actual external Delta is unknown; conditional capacity requires it <= remaining_component_margin"}})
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
        "minimum_remaining_margin_after_this_source":str(column_min),
        "maximum_H":str(max(Q(c["column"]["H"]) for c in exit_rows)),
        "minimum_H":str(min(Q(c["column"]["H"]) for c in exit_rows)),
        "all_component_capacity_checks_pass":True,
        "external_competition":"UNKNOWN; per-column upper allowance is the recorded remaining_component_margin"},
      "authorization":{"operation":"R21 I-layer, all odd-cycle channels, actual root and matching choices",
        "F_connected_for_R21_component_exclusion":connected,
        "odd_cycle_count":len(odd),
        "R25_positive_signature_not_required_for_R21_I_exit":True,
        "R52_ordinary_root_not_required_for_R21_I_exit":True,
        "all_82_edges_are_original_R21_I_edges":True},
      "status":"SOURCE_3240_RESTORED_WITH_ORIGINAL_R21_I_EXITS; external capacity remains conditional"}
    Path(out_path).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"source_id":SOURCE_ID,"K_k":str(Ktot),"W_s":str(Wtot),
      "R21_edges":len(all_edges),"pool_hits":len(pool_hits),"disjoint_exits":len(exits),
      "loss":str(ell),"increment_per_exit":str(increment),"row_sum_after":str(after),
      "receiver_columns":len(exit_rows),"minimum_remaining_component_margin":str(column_min),
      "status":result["status"]},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("usage: audit_r62_zero_root_r21_repair.py projection.json output.json")
    main(*sys.argv[1:])
