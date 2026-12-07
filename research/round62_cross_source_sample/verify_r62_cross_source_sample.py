#!/usr/bin/env python3
"""Independent replay of the first R21 cross-source collision sample."""
import hashlib,json,sys
from fractions import Fraction as Q
from pathlib import Path
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
R21_SHA="73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02"
CORE={(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER={v:j for j,c in enumerate(SAT) for v in c}
SAT_EDGES={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES={(0,c[0]) for c in SAT}
def freeze(x):return tuple(freeze(y) for y in x) if isinstance(x,list) else x
def atom(x):return (isinstance(x,str),str(x))
def has_F(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER:return tuple(sorted((x,y))) in SAT_EDGES
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (type(y) is int and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=="o":return type(x) is int and 0<=x<12
    return False
def canon_cycle(c):
    c=tuple(freeze(v) for v in c)
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(atom(v) for v in z))
def canon_pair(p):return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom))
def canon_matching(M):return tuple(sorted((canon_pair(p) for p in M),key=repr))
def canon_family(cs):return tuple(sorted((canon_cycle(c) for c in cs),key=repr))
def target_id(t):
    return (freeze(t["root"]),canon_family(t["odd_cycles"]),canon_family(t["even_cycles"]),canon_matching(t["matching"]))
def source_id(odd,M,E):return (canon_family(odd),canon_matching(M),canon_family(E))
def phi(E):return sum((Q(len(c),2*(len(c)-1)) for c in E),Q(0))
def channel_outputs(odd,ci,pos,M,E,pair):
    C=tuple(odd[ci]);rooted=C[pos:]+C[:pos];path=rooted[1:];out=[]
    for endpoint,(u,v) in enumerate((tuple(pair),tuple(pair)[::-1])):
        if has_F(path[-1],u) and has_F(v,path[0]):
            core_cycle=tuple(path)+(u,v)
            for direction,even_cycle in enumerate((core_cycle,tuple(reversed(core_cycle)))):
                t={"root":rooted[0],"odd_cycles":[list(c) for j,c in enumerate(odd) if j!=ci],
                   "even_cycles":[list(c) for c in E]+[list(even_cycle)],
                   "matching":[list(p) for p in M if canon_pair(p)!=canon_pair(pair)]}
                out.append((target_id(t),t,{"cycle_index":ci,"root_position":pos,"root":rooted[0],
                    "matching_index":next(i for i,p in enumerate(M) if canon_pair(p)==canon_pair(pair)),
                    "borrowed_pair":pair,"endpoint_order":endpoint,"directed_output":direction,
                    "directed_even":even_cycle}))
    return out
def metrics(odd,M,E):
    P=phi(E);K=Q(0);W=Q(0);channels=[]
    for ci,C in enumerate(odd):
        L=len(C);r=sum(not has_F(v,z) for v in C for p in M for z in p)
        A=P+Q(L+1,2*L);ki=max(Q(0),Q(len(M))-Q(r,L))/A;degree=0
        for pos in range(L):
            for pair in M:degree+=len(channel_outputs(odd,ci,pos,M,E,pair))
        beta=Q(1,4*L*A);wi=degree*beta;K+=ki;W+=wi;channels.append((degree,beta,wi))
    return K,W,channels
def inverse_candidates(t):
    root=freeze(t["root"]);cycles=tuple(tuple(map(freeze,c)) for c in t["even_cycles"])
    M=tuple(tuple(map(freeze,p)) for p in t["matching"]);odd_tail=tuple(tuple(map(freeze,c)) for c in t["odd_cycles"])
    found=[];slot_count=0
    for ci,R in enumerate(cycles):
        E=tuple(c for j,c in enumerate(cycles) if j!=ci);n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]);path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=has_F(root,path[0]) and has_F(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)))
                MM=M+(block,);odd=(q,)+odd_tail
                sid=source_id(odd,MM,E);K,W,ch=metrics(odd,MM,E)
                selected=legal and K>=1 and W>=1
                slot_count+=1
                if selected:found.append((sid,legal,Q(ch[0][1])/W,block,direction,K,W))
    return slot_count,found
def reject(msg):
    # Stable exact-reason diagnostics for mutation tests. Several strict
    # checks pass (reason, physical index) tuples; format them without
    # raising a secondary TypeError.
    if isinstance(msg,tuple) and msg and isinstance(msg[0],str):
        detail=msg[0]+(": "+repr(msg[1:]) if len(msg)>1 else "")
    else:
        detail=str(msg)
    raise SystemExit("CROSS_SOURCE_REJECT: "+detail)
def main(fixed_path,r21_path,audit_path):
    fb=Path(fixed_path).read_bytes();rb=Path(r21_path).read_bytes()
    if hashlib.sha256(fb).hexdigest()!=FIXED_SHA:reject("fixed-point member SHA")
    if hashlib.sha256(rb).hexdigest()!=R21_SHA:reject("accepted R21 member SHA")
    fixed=json.loads(fb);r21=json.loads(rb);audit=json.loads(Path(audit_path).read_text())
    if len(r21["receiver_columns"])!=82:reject("accepted receiver count")
    receivers={target_id(x["target_key"]):i for i,x in enumerate(r21["receiver_columns"])}
    if len(receivers)!=82:reject("duplicate receiver target")
    active={target_id(x["pool_key"]):x for x in fixed["pool_keys"]}
    zero={x["source_id"]:x for x in fixed["zero_ordinary_root_long_rows"]["rows"]}
    scan=audit["scan_prefix"]
    if [x["source_id"] for x in scan]!=list(range(3241,3265)):reject("prefix source IDs")
    first=None
    for sid in range(3241,3265):
        row=zero[sid];sk=row["source_key"];q=tuple(map(freeze,sk["Q"]))
        M=tuple(tuple(map(freeze,p)) for p in sk["matching"]);E=tuple(tuple(map(freeze,c)) for c in sk["retained_even"]);odd=(q,)+SAT
        if row["ordinary_roots"] or len(q)!=13 or Q(row["source_loss"])!=Q(2,43) or Q(row["f_s"])!=Q(1,86):reject(("source row profile",sid))
        K,W,ch=metrics(odd,M,E)
        if (K,W,Q(ch[0][1])/W)!=(Q(51,47),Q(129,94),Q(1,86)):reject(("source metrics",sid))
        outs=[]
        for ci,C in enumerate(odd):
            for pos in range(len(C)):
                for pair in M:outs.extend(channel_outputs(odd,ci,pos,M,E,pair))
        ids=[x[0] for x in outs]
        if len(outs)!=86 or len(set(ids))!=86:reject(("forward edge uniqueness",sid))
        pools=[x for x in outs if x[0] in active];exits=[x for x in outs if x[0] not in active]
        if len(pools)!=4 or len(exits)!=82 or len({x[0] for x in exits})!=82:reject(("pool/exits partition",sid))
        hits=[x for x in exits if x[0] in receivers]
        saved=scan[sid-3241]
        if saved["K_k"]!="51/47" or saved["W_s"]!="129/94" or saved["f_s"]!="1/86" or saved["receiver_hits"]!=len(hits):reject(("scan summary mismatch",sid))
        if source_id(saved["source_key"]["odd_cycles"],saved["source_key"]["matching"],saved["source_key"]["retained_even"])!=source_id(odd,M,E):
            reject(("scan full source key mismatch",sid))
        poolids=sorted(next(p["pool_id"] for p in fixed["pool_keys"] if target_id(p["pool_key"])==x[0]) for x in pools)
        if saved["P_s_pool_ids"]!=poolids or saved["forward_edges"]!=86 or saved["external_exits"]!=82:
            reject(("scan P_s/edge counts mismatch",sid))
        if sid<3264 and hits:reject(("earlier source already hits accepted 82",sid))
        if sid==3264:
            if len(hits)!=2:first=("expected 2 receiver collisions",len(hits))
            else:first=(row,odd,M,E,K,W,ch,outs,pools,exits,hits)
    if first is None or not isinstance(first,tuple) or len(first)!=11:reject("source 3264 first collision missing")
    row,odd,M,E,K,W,ch,outs,pools,exits,hits=first
    if audit["first_collision"]["source_id"]!=3264:reject("recorded first collision source ID")
    saved_source=audit["first_collision"]["source_key"]
    if source_id(saved_source["odd_cycles"],saved_source["matching"],saved_source["retained_even"])!=source_id(odd,M,E):
        reject("complete first-collision source key mismatch")
    saved_exit_list=audit["first_collision"]["all_external_exit_keys"]
    saved_exit_ids={target_id(x) for x in saved_exit_list}
    if len(saved_exit_ids)!=len(saved_exit_list):
        reject("duplicate external exit physical key")
    if len(saved_exit_list)!=82:
        reject("external exit key list length mismatch")
    if saved_exit_ids!={x[0] for x in exits}:reject("full external exit physical-key set")
    wanted=source_id(odd,M,E)
    for _,target,_ in exits:
        count,selected=inverse_candidates(target)
        matches=[x for x in selected if x[0]==wanted]
        if count!=36 or len(matches)!=1 or not matches[0][1] or matches[0][2]!=Q(1,86):reject("inverse source not unique/legal/selected")
    # Verify P_s saturation, disjointness and R50 row conservation.
    poolids={x["pool_id"]:x for x in fixed["pool_keys"]}
    pids=sorted(next(k["pool_id"] for k in fixed["pool_keys"] if target_id(k["pool_key"])==x[0]) for x in pools)
    if pids!=audit["first_collision"]["P_s_pool_ids"]:reject("source 3264 P_s pool IDs")
    if set(pids)&set(r21["source"]["P_s_pool_ids"]):reject("P_s overlap with source 3240")
    if any(Q(poolids[i]["h_t"])!=1 or Q(poolids[i]["rho_t"])!=1 for i in pids):reject("P_s saturation")
    loss=Q(4,86);inc=loss/82
    if loss!=Q(2,43) or inc!=Q(1,1763):reject("source 3264 R50 row loss/increment")
    shared=audit["first_collision"]["shared_receivers"]
    if len(shared)!=2 or sorted(x["receiver_index"] for x in shared)!=[76,77]:reject("shared receiver identities")
    hit_by_index={receivers[x[0]]:x for x in hits}
    for entry in shared:
        i=entry["receiver_index"];col=r21["receiver_columns"][i]["column"]
        if i not in hit_by_index or target_id(entry["target_key"])!=hit_by_index[i][0]:
            reject(("shared target physical key mismatch",i))
        edge=hit_by_index[i];op=entry["operation"];actual=edge[2]
        expected={"cycle_index":actual["cycle_index"],"root_position":actual["root_position"],
            "root":actual["root"],"matching_index":actual["matching_index"],
            "borrowed_pair":actual["borrowed_pair"],"endpoint_order":actual["endpoint_order"],
            "directed_output":actual["directed_output"],"directed_even":actual["directed_even"]}
        def thaw(x):return [thaw(y) for y in x] if isinstance(x,tuple) else x
        expected_json={k:thaw(v) for k,v in expected.items()}
        if op!=expected_json:reject(("shared R21 operation witness mismatch",i))
        r52=r21["receiver_columns"][i]["R52_long_operation_audit"]
        old=Q(col["existing_Delta_component"])
        if old!=0 or col["existing_incoming_edges_component"]!=0:
            reject(("shared receiver has pre-existing incoming edge",i))
        expected_sw=Q(col["SW"]);residual=expected_sw-Q(col["R50_new_Delta"])-inc-Q(r52["rigorous_R52_Delta_upper_using_rho_le_1"])
        if Q(entry["SW"])!=expected_sw or Q(entry["source3240_increment"])!=Q(1,1763) or Q(entry["source3264_increment"])!=inc:reject(("shared column ledger fields",i))
        aggregate=old+Q(col["R50_new_Delta"])+inc+Q(r52["rigorous_R52_Delta_upper_using_rho_le_1"])
        component_residual=1-Q(col["H"])-aggregate
        if Q(entry["aggregate_known_incoming"])!=aggregate or aggregate!=Q(2,1763):
            reject(("shared column aggregate incoming mismatch",i))
        if Q(entry["SW_remaining"])!=residual or residual<=0:
            reject(("shared column S_W residual mismatch",i))
        if Q(entry["component_remaining"])!=component_residual or component_residual<=0:
            reject(("shared column component residual mismatch",i))
    print(json.dumps({"independent_cross_source_sample_accept":True,"source_ids_checked":24,
        "first_collision_source":3264,"forward_edges":86,"P_s_pool_hits":4,
        "external_exits":82,"inverse_slots_checked":82*36,
        "source_inverse_unique_for_all_exits":True,"shared_receiver_indices":[76,77],
        "aggregate_increment_per_shared_column":"2/1763"},indent=2))
def _json_target(k):
    def ser(x):return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}
if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("usage: verify.py fixedpoint.json r21-repair.json audit.json")
    main(*sys.argv[1:])
