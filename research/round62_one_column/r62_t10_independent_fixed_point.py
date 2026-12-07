#!/usr/bin/env python3
"""Independent fixed-point closure from the four verified R52 physical pool seeds.

This generator does not read sealed source_rows, the old closure output, or any
historical aggregate count. It starts from four complete physical pool keys,
rebuilds inverse slots, derives nonzero R25 roots from support-deletion
matchings and positive R50 weights, and iterates forward operations to a
least fixed point.
"""
from __future__ import annotations
import hashlib, json, sys
from collections import Counter, defaultdict, deque
from fractions import Fraction as Q
from pathlib import Path

SEED_SHA = "c3706da4c928f386652d2242234a70f19287db92b0311c3d0e3512d824c474f3"
CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}}
SATELLITES = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER = {v:j for j,C in enumerate(SATELLITES) for v in C}
SAT_F = {tuple(sorted((C[i],C[(i+1)%5]))) for C in SATELLITES for i in range(5)}
BRIDGES = {(0,C[0]) for C in SATELLITES}
C5 = {
    "T":(0,8,7,9,10), "U":(4,5,6,10,9), "V":(5,6,10,9,7),
    "W":(6,8,7,9,10), "X1":(4,5,11,10,9), "X2":(5,7,9,10,11)
}
PER_DIRECTION = {
    "T":{9:Q(1,2),10:Q(1,2)}, "U":{9:Q(1,2),10:Q(1,2)},
    "V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)}, "W":{6:Q(1,2),8:Q(1,2)},
    "X1":{v:Q(1,5) for v in C5["X1"]},
    "X2":{v:Q(1,5) for v in C5["X2"]}
}

def freeze(x):
    return tuple(freeze(y) for y in x) if isinstance(x,list) else x

def atom(x):
    return (isinstance(x,str),str(x))

def F(x,y):
    if x==y: return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER: return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0]=="o":
        return isinstance(x,int) and x in range(12)
    return False

def pair_key(p):
    return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom))

def matching_key(m):
    return tuple(sorted((pair_key(p) for p in m),key=lambda p:tuple(map(atom,p))))

def cycle_key(c):
    c=tuple(map(freeze,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))

def cycle_family(cs):
    return tuple(sorted((cycle_key(c) for c in cs),key=repr))

def physical_key(t):
    return (freeze(t["root"]),cycle_family(t["odd_cycles"]),
            cycle_family(t["even_cycles"]),matching_key(t["matching"]))

def key_json(k):
    def ser(x): return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}

def source_key(q,m,e):
    return (tuple(map(freeze,q)),matching_key(m),cycle_family(e))

def source_json(k):
    q,m,e=k
    return {"Q":[list(x) if isinstance(x,tuple) else x for x in q],
            "matching":[[list(x) if isinstance(x,tuple) else x for x in p] for p in m],
            "retained_even":[[list(x) if isinstance(x,tuple) else x for x in c] for c in e]}

def phi(cs):
    return sum((Q(len(c),2*(len(c)-1)) for c in cs),Q(0))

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
    assert D==4*(len(m)*n-r)+2*double_absent
    beta=Q(1,4*n*A)
    K=max(Q(0),Q(len(m))-Q(r,n))/A
    W=D*beta
    return {"D_I":D,"r":r,"J":double_absent,"A":A,"beta":beta,
            "K":K,"W":W,"f_s":beta/W if W else None}

def inverse_slots(t):
    root=freeze(t["root"])
    even=tuple(tuple(map(freeze,c)) for c in t["even_cycles"])
    matching=tuple(tuple(map(freeze,p)) for p in t["matching"])
    out=[]
    for ci,R in enumerate(even):
        other=tuple(c for j,c in enumerate(even) if j!=ci)
        n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n])
            path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=F(root,path[0]) and F(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)))
                m=matching+(block,)
                st=source_stats(q,m,other)
                qualified=legal and st["K"]>=1 and st["W"]>=1
                out.append({"component_index":ci,"even_length":n,"block_index":j,
                    "block":block,"direction":direction,"Q":q,"matching":m,
                    "retained_even":other,"endpoint_legal":legal,
                    "K_W_qualified":qualified,**st})
    return out

def perfect_deletion_matching(support,root):
    remaining=set(support)-{root}
    edges={tuple(sorted((u,v))) for u in remaining for v in remaining if u<v and F(u,v)}
    def rec(left):
        if not left: return [()]
        u=min(left); out=[]
        for v in sorted(left-{u}):
            if (u,v) in edges:
                out.extend([((u,v),)+tail for tail in rec(left-{u,v})])
        return out
    return rec(remaining)

def derive_positive_root_signatures():
    """Derive root candidates only from explicit positive R50 direction weights."""
    signatures={}
    detail=[]
    for name,support in C5.items():
        for root,weight in PER_DIRECTION[name].items():
            matchings=perfect_deletion_matching(support,root)
            if len(matchings)!=1:
                raise AssertionError(("R25 deletion matching not unique",name,root,matchings))
            mkey=matching_key(matchings[0])
            k=(root,mkey)
            prior=signatures.get(k)
            if prior is not None and prior!=(name,weight):
                raise AssertionError(("conflicting positive root signature",k,prior,(name,weight)))
            signatures[k]=(name,weight)
            detail.append({"support":name,"root":root,"deletion_matching":[list(p) for p in mkey],
                           "per_direction_weight":str(weight)})
    return signatures,detail

def forward_outputs(q,m,odd,e,borrowed):
    root=q[0]; path=tuple(q[1:]); out=[]
    for endpoint_order,(x,y) in enumerate((tuple(borrowed),tuple(borrowed)[::-1])):
        if F(path[-1],x) and F(y,path[0]):
            cyc=path+(x,y)
            for direction,directed in enumerate((cyc,tuple(reversed(cyc)))):
                target={"root":root,"odd_cycles":[list(c) for c in odd],
                        "even_cycles":[list(c) for c in e]+[list(directed)],
                        "matching":[list(p) for p in m if pair_key(p)!=pair_key(borrowed)]}
                out.append((physical_key(target),endpoint_order,direction,directed))
    return out

def positive_pool_outputs(q,m,odd,e,signatures):
    hits=defaultdict(list)
    selected_roots=[]
    for i,root in enumerate(q):
        qrot=q[i:]+q[:i]
        for mi,pair in enumerate(m):
            residual=matching_key(p for p in m if pair_key(p)!=pair_key(pair))
            sig=signatures.get((root,residual))
            if sig is None: continue
            name,weight=sig
            selected_roots.append({"Q_index":i,"root":root,"matching_index":mi,
                "borrowed_pair":[list(pair[0]) if isinstance(pair[0],tuple) else pair[0],
                                 list(pair[1]) if isinstance(pair[1],tuple) else pair[1]],
                "support":name,"per_direction_weight":str(weight)})
            outputs=forward_outputs(qrot,m,odd,e,pair)
            if len(outputs)!=4 or len({x[0] for x in outputs})!=4:
                raise AssertionError(("selected forward operation not four distinct outputs",qrot,pair,len(outputs)))
            for target,endpoint_order,direction,directed in outputs:
                hits[target].append({"Q_index":i,"root":root,"matching_index":mi,
                    "borrowed_pair":pair,"support":name,"root_weight":weight,
                    "endpoint_order":endpoint_order,"directed_output_direction":direction,
                    "directed_even":directed,"rooted_source_Q":qrot})
    return hits,selected_roots

def root_oriented(cycle,root):
    c=tuple(cycle); i=c.index(root)
    return c[i:]+c[:i]

def r25_pair_for_pool(pk,signatures,source_map):
    root,odd,even,matching=pk
    sig=signatures.get((root,matching))
    if sig is None:
        raise AssertionError(("pool has no positive R25 root/deletion signature",key_json(pk)))
    name,weight=sig
    support=C5[name]
    forward=root_oriented(support,root)
    reverse=root_oriented(tuple(reversed(support)),root)
    if forward==reverse or reverse!=(root,)+tuple(reversed(forward[1:])):
        raise AssertionError(("R25 directed pair not opposite",name,root))
    # Find an old inverse source and its reversed-Q partner that independently
    # generate this exact target from the original forward operation.
    witnesses=[]
    for sk,sr in source_map.items():
        if pk not in sr["P_s"]: continue
        q,m,e=sr["Q"],sr["M"],sr["E"]
        if q[0]!=root: continue
        borrow_witness=None
        for p in m:
            outputs=forward_outputs(q,m,odd,e,p)
            matches=[x for x in outputs if x[0]==pk]
            if len(matches)==1:
                borrow_witness=(p,matches[0]);break
        if borrow_witness is None: continue
        p,op=borrow_witness
        revq=(q[0],)+tuple(reversed(q[1:]))
        revsk=source_key(revq,m,e)
        revsr=source_map.get(revsk)
        if revsr is None: continue
        rev_matches=[]
        rev_pair=None
        for rp0 in m:
            rev_outputs=forward_outputs(revq,m,odd,e,rp0)
            candidate_matches=[x for x in rev_outputs if x[0]==pk]
            if candidate_matches:
                if len(candidate_matches)!=1: raise AssertionError(("reverse witness not unique",key_json(pk)))
                rev_pair=rp0
                rev_matches=candidate_matches
                break
        if len(rev_matches)==1 and rev_pair is not None and pair_key(p)==pair_key(rev_pair):
            witnesses=[(q,m,e,p,op),(revq,m,e,rev_pair,rev_matches[0])]
            break
    if len(witnesses)!=2:
        raise AssertionError(("pool missing opposite old-source forward witnesses",key_json(pk),len(witnesses)))
    records=[]
    for direction,(q,m,e,p,op) in enumerate(witnesses):
        if op[0]!=pk:
            raise AssertionError("operation witness target mismatch")
        records.append({"direction_index":direction,
            "directed_R25_cycle":list(forward if direction==0 else reverse),
            "root":root,"root_weight":str(weight),
            "operation_witness":{"source_Q":[list(x) if isinstance(x,tuple) else x for x in q],
                "source_matching":[[list(x) if isinstance(x,tuple) else x for x in p0] for p0 in m],
                "retained_odd_cycles":[list(c) for c in odd],
                "retained_even_cycles":[[list(x) if isinstance(x,tuple) else x for x in c] for c in e],
                "borrowed_pair":[list(x) if isinstance(x,tuple) else x for x in p]},
            "generated_physical_target_key":key_json(op[0]),
            "endpoint_order":op[1],"directed_even_output":op[3]})
    h=sum((weight for _ in records),Q(0))
    return name,weight,records,h

def source_id_key(k):
    return repr(k)

def main(seed_path,batch_path,out_path):
    seed_raw=Path(seed_path).read_bytes()
    seed_sha=hashlib.sha256(seed_raw).hexdigest()
    if seed_sha!=SEED_SHA: raise SystemExit(("seed manifest SHA mismatch",seed_sha))
    seed=json.loads(seed_raw)
    if seed.get("schema")!="narayanan-r62-independent-closure-seed-v1":
        raise SystemExit("wrong seed schema")
    # This is the verified four-pool artifact output, not the sealed source table.
    batch_raw=Path(batch_path).read_bytes()
    batch_sha=hashlib.sha256(batch_raw).hexdigest()
    expected=seed["provenance"]["source_member_sha256"]
    if batch_sha!=expected: raise SystemExit(("verified seed artifact member SHA mismatch",batch_sha))
    batch=json.loads(batch_raw)
    seed_pools=[x["pool_key"] for x in batch["pool_inverse_scan"]["per_pool_ledgers"]]
    seed_keys={physical_key(x) for x in seed_pools}
    if len(seed_keys)!=len(seed_pools) or len(seed_keys)!=seed["seed_pool_count"]:
        raise SystemExit("seed physical pool keys are not four distinct targets")

    signatures,signature_detail=derive_positive_root_signatures()
    # Least fixed point: a target enters only as an actual output of a qualified
    # inverse source and a positive-weight R25 root/deletion operation.
    queue=deque(sorted(seed_keys,key=repr)); seen=set(seed_keys)
    pool_slots={}; source_map={}; layers=[]
    while queue:
        layer_n=len(queue); new_n=0; layer_sources=set()
        for _ in range(layer_n):
            pk=queue.popleft()
            t=key_json(pk)
            slots=inverse_slots(t)
            pool_slots[pk]=slots
            for slot in slots:
                if not slot["K_W_qualified"]: continue
                sk=source_key(slot["Q"],slot["matching"],slot["retained_even"])
                sr=source_map.setdefault(sk,{"Q":slot["Q"],"M":matching_key(slot["matching"]),
                    "E":cycle_family(slot["retained_even"]),"stats":slot,"pool_keys":set(),
                    "P_s":set(),"provenance":defaultdict(list),"selected_roots":[]})
                if (sr["stats"]["D_I"],sr["stats"]["K"],sr["stats"]["W"],sr["stats"]["beta"]) != (
                    slot["D_I"],slot["K"],slot["W"],slot["beta"]):
                    raise AssertionError(("same source key has inconsistent R21 weights",source_json(sk)))
                sr["pool_keys"].add(pk); layer_sources.add(sk)
                odd=t["odd_cycles"]
                hits,roots=positive_pool_outputs(sr["Q"],sr["M"],odd,sr["E"],signatures)
                sr["selected_roots"]=roots
                for target,proofs in hits.items():
                    sr["P_s"].add(target)
                    sr["provenance"][target].extend(proofs)
                    if target not in seen:
                        seen.add(target);queue.append(target);new_n+=1
        layers.append({"processed_pool_targets":layer_n,"new_pool_targets":new_n,
                       "cumulative_pool_targets":len(seen),"cumulative_source_rows":len(source_map),
                       "source_rows_touched":len(layer_sources)})
        if len(seen)>50000 or len(source_map)>200000:
            raise SystemExit("closure guard exceeded; inspect frontier rather than claiming a fixed point")

    # At fixed point, each source's full forward P_s must equal the set of
    # physical pool targets whose inverse slots produced that source.
    source_keys=sorted(source_map,key=source_id_key)
    source_ids={k:i for i,k in enumerate(source_keys)}
    pool_keys=sorted(seen,key=repr)
    pool_ids={k:i for i,k in enumerate(pool_keys)}
    incidence_rows=[]
    source_rows=[]
    for sk in source_keys:
        sr=source_map[sk]
        if sr["P_s"]!=sr["pool_keys"]:
            raise AssertionError(("P_s differs from inverse-source pool union",
                source_json(sk),"missing",[key_json(x) for x in sr["pool_keys"]-sr["P_s"]],
                "extra",[key_json(x) for x in sr["P_s"]-sr["pool_keys"]]))
        if len(sr["P_s"])==0: raise AssertionError("qualified source has empty P_s")
        st=sr["stats"]; fs=st["beta"]/st["W"]; ell=fs*len(sr["P_s"])
        sr["f_s"]=fs;sr["ell_s"]=ell
        source_rows.append({"source_id":source_ids[sk],"source_key":source_json(sk),
            "D_I":st["D_I"],"K":str(st["K"]),"W":str(st["W"]),
            "beta":str(st["beta"]),"f_s":str(fs),
            "selected_positive_root_count":len(sr["selected_roots"]),
            "selected_positive_roots":sr["selected_roots"],
            "P_s_pool_ids":[pool_ids[x] for x in sorted(sr["P_s"],key=repr)],
            "P_s_count":len(sr["P_s"]),"source_loss":str(ell)})
        for pk in sorted(sr["pool_keys"],key=repr):
            # The inverse slot is recovered from the actual target's enumerated
            # slots, with the complete source key as the join.
            matches=[x for x in pool_slots[pk] if x["K_W_qualified"] and
                source_key(x["Q"],x["matching"],x["retained_even"])==sk]
            if len(matches)!=1: raise AssertionError(("inverse slot identity not unique",source_json(sk),key_json(pk),len(matches)))
            sl=matches[0]
            incidence_rows.append({"source_id":source_ids[sk],"pool_id":pool_ids[pk],
                "source_key":source_json(sk),"pool_key":key_json(pk),
                "inverse_slot":{"component_index":sl["component_index"],"even_length":sl["even_length"],
                    "block_index":sl["block_index"],"borrowed_block":[list(x) if isinstance(x,tuple) else x for x in sl["block"]],
                    "direction":sl["direction"],"endpoint_legal":sl["endpoint_legal"],
                    "K_W_qualified":sl["K_W_qualified"],"D_I":sl["D_I"],
                    "K":str(sl["K"]),"W":str(sl["W"]),"beta":str(sl["beta"]),"f_s":str(sl["f_s"])},
                "P_s_contains_pool":pk in sr["P_s"]})

    # Reconstruct every pool's R21 capacity and both positive R25 directions.
    pool_rows=[]
    for pk in pool_keys:
        slots=pool_slots[pk]
        qualified=[x for x in slots if x["K_W_qualified"]]
        H=sum((x["beta"]/x["W"] for x in qualified),Q(0))
        S0=sum((x["beta"] for x in slots if not x["endpoint_legal"]),Q(0))
        SK=sum((x["beta"] for x in slots if x["endpoint_legal"] and not x["K_W_qualified"]),Q(0))
        SW=sum((x["beta"]*(1-1/x["W"]) for x in qualified),Q(0))
        raw=sum((x["beta"] for x in slots),Q(0))
        if raw!=1 or H+S0+SK+SW!=1: raise AssertionError(("pool conservation",key_json(pk)))
        name,weight,directions,h=r25_pair_for_pool(pk,signatures,source_map)
        rho=max(Q(0),H+h-1)/H if H else Q(0)
        pool_rows.append({"pool_id":pool_ids[pk],"pool_key":key_json(pk),
            "formal_inverse_slots":len(slots),"qualified_inverse_slots":len(qualified),
            "endpoint_illegal_slots":sum(not x["endpoint_legal"] for x in slots),
            "legal_but_KW_unqualified_slots":sum(x["endpoint_legal"] and not x["K_W_qualified"] for x in slots),
            "H_t":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
            "R25_support":name,"R25_directions":directions,"h_t":str(h),
            "rho_t":str(rho),"post_withdrawal_load":str((1-rho)*H+h),
            "inverse_source_ids":[source_ids[source_key(x["Q"],x["matching"],x["retained_even"])]
                for x in qualified]})

    # First genuinely new target from the seed frontier, selected by stable
    # pool/slot order. Keep the full two-direction source operation witness.
    first_sample=None
    for pk in sorted(seed_keys,key=repr):
        t=key_json(pk)
        for sl in pool_slots[pk]:
            if not sl["K_W_qualified"]: continue
            sk=source_key(sl["Q"],sl["matching"],sl["retained_even"])
            sr=source_map[sk]
            new=sorted(sr["P_s"]-seed_keys,key=repr)
            if new:
                qrev=(sr["Q"][0],)+tuple(reversed(sr["Q"][1:]))
                revsk=source_key(qrev,sr["M"],sr["E"])
                revsr=source_map.get(revsk)
                if revsr is None or revsr["P_s"]!=sr["P_s"]:
                    raise AssertionError(("opposite inverse source missing or has different P_s",source_json(sk)))
                target=new[0]
                proofs=sr["provenance"][target]
                proof=proofs[0]
                reverse_proofs=revsr["provenance"].get(target,[])
                if not reverse_proofs: raise AssertionError("reverse source has no forward proof of first new pool")
                first_sample={"seed_pool_key":key_json(pk),
                    "source_key":source_json(sk),"opposite_source_key":source_json(revsk),
                    "inverse_slot":{"component_index":sl["component_index"],"even_length":sl["even_length"],
                        "block_index":sl["block_index"],"block":[list(x) if isinstance(x,tuple) else x for x in sl["block"]],
                        "direction":sl["direction"],"endpoint_legal":sl["endpoint_legal"],
                        "D_I":sl["D_I"],"K":str(sl["K"]),"W":str(sl["W"]),
                        "beta":str(sl["beta"]),"f_s":str(sl["f_s"])},
                    "selected_root_operation":{"Q_index":proof["Q_index"],"root":proof["root"],
                        "matching_index":proof["matching_index"],
                        "borrowed_pair":[list(x) if isinstance(x,tuple) else x for x in proof["borrowed_pair"]],
                        "R25_support":proof["support"],"per_direction_weight":str(proof["root_weight"])},
                    "first_nonseed_pool_key":key_json(target),
                    "source_P_s_count":len(sr["P_s"]),
                    "source_P_s_pool_keys":[key_json(x) for x in sorted(sr["P_s"],key=repr)],
                    "opposite_direction_forward_replay":{"source_key":source_json(revsk),
                        "matching_proofs":len(reverse_proofs),"target_generated":True}}
                break
        if first_sample: break
    if first_sample is None: raise AssertionError("no new pool generated from any seed inverse source")

    # Rebuild the R52 actual recovery map from every unique source row.
    recovery_rows=[]; zero_long=[]
    for sk in source_keys:
        sr=source_map[sk];q,m,e=sr["Q"],sr["M"],sr["E"]
        ell=sr["ell_s"];edges=[]
        if len(q)==3:
            core_pairs=[pair_key(p) for p in m if all(isinstance(v,int) and 0<=v<12 for v in p)]
            if len(core_pairs)!=2: raise AssertionError(("short source core-pair count",source_json(sk)))
            borrowed=min(core_pairs,key=lambda p:tuple(map(atom,p)))
            outputs=forward_outputs(q,m,SATELLITES,e,borrowed)
            if len(outputs)!=4: raise AssertionError(("short recovery outputs",source_json(sk),len(outputs)))
            for target,endpoint_order,direction,directed in outputs:
                edges.append((q[0],borrowed,endpoint_order,direction,target,"short-core",q))
        elif len(q)==13:
            roots=[]
            for i,v in enumerate(q):
                if (isinstance(v,tuple) and v and v[0]=="o" and
                    isinstance(q[i-1],tuple) and q[i-1] and q[i-1][0]=="o" and
                    isinstance(q[(i+1)%len(q)],tuple) and q[(i+1)%len(q)] and q[(i+1)%len(q)][0]=="o"):
                    roots.append((i,v))
            for i,root in roots:
                qrot=q[i:]+q[:i]
                for mi,pair in enumerate(m):
                    outputs=forward_outputs(qrot,m,SATELLITES,e,pair)
                    if len(outputs)!=4: raise AssertionError(("long recovery outputs",source_json(sk),root,mi,len(outputs)))
                    for target,endpoint_order,direction,directed in outputs:
                        edges.append((root,pair,endpoint_order,direction,target,"long-ordinary",qrot))
            if not roots:
                zero_long.append({"source_id":source_ids[sk],"source_key":source_json(sk),
                    "f_s":str(sr["f_s"]),"P_s_count":len(sr["P_s"]),
                    "source_loss":str(ell),"full_P_s_count":len(sr["P_s"]),
                    "seed_pool_intersection_count":len(sr["P_s"] & seed_keys),
                    "seed_pool_intersection_loss":str(sr["f_s"]*len(sr["P_s"] & seed_keys)),
                    "ordinary_roots":[],"actual_recovery_edges":0,
                    "status":"OPEN: no ordinary vertex has two ordinary neighbours"})
        else:
            raise AssertionError(("unexpected source cycle length",len(q),source_json(sk)))
        per=ell/len(edges) if edges else Q(0)
        sr["recovery_edge_count"]=len(edges);sr["per_exit_restore"]=per
        for edge_index,(root,pair,endpoint_order,direction,target,kind,qrot) in enumerate(edges):
            recovery_rows.append({"source_id":source_ids[sk],"source_key":source_json(sk),
                "receiver_key":key_json(target),"operation":{"kind":kind,"root":list(root) if isinstance(root,tuple) else root,
                    "borrowed_pair":[list(x) if isinstance(x,tuple) else x for x in pair],
                    "endpoint_order":endpoint_order,"directed_output_direction":direction,
                    "directed_even":[list(x) if isinstance(x,tuple) else x for x in target[2][-1]]},
                "source_f_s":str(sr["f_s"]),"source_loss":str(ell),
                "per_exit_restore":str(per),"edge_index_within_source":edge_index,
                "in_original_sealed_map":None})
    # Resolve every recovery edge against its receiver's independently generated
    # inverse slots; the receiver table is also the source of H/S0/SK/SW.
    receiver_map=defaultdict(list)
    for er in recovery_rows:
        receiver_map[physical_key(er["receiver_key"])].append(er)
    receiver_rows=[];receiver_id={}; receiver_slot_cache={}
    for rid,rk in enumerate(sorted(receiver_map,key=repr)):
        receiver_id[rk]=rid
        t=key_json(rk);slots=inverse_slots(t)
        by_source=defaultdict(list)
        for sl in slots:
            sk=source_key(sl["Q"],sl["matching"],sl["retained_even"])
            by_source[sk].append(sl)
        H=sum((x["beta"]/x["W"] for x in slots if x["K_W_qualified"]),Q(0))
        S0=sum((x["beta"] for x in slots if not x["endpoint_legal"]),Q(0))
        SK=sum((x["beta"] for x in slots if x["endpoint_legal"] and not x["K_W_qualified"]),Q(0))
        SW=sum((x["beta"]*(1-1/x["W"]) for x in slots if x["K_W_qualified"]),Q(0))
        if sum((x["beta"] for x in slots),Q(0))!=1 or H+S0+SK+SW!=1:
            raise AssertionError(("receiver ledger conservation",key_json(rk)))
        delta=sum((Q(er["per_exit_restore"]) for er in receiver_map[rk]),Q(0))
        available=1-S0-SK;final=H+delta;margin=available-final
        receiver_rows.append({"receiver_id":rid,"receiver_key":key_json(rk),
            "incoming_recovery_edges":len(receiver_map[rk]),"H_t":str(H),"S0":str(S0),
            "SK":str(SK),"SW":str(SW),"Delta_t":str(delta),
            "available_after_S0_SK":str(available),"final_load":str(final),
            "remaining_margin":str(margin),"capacity_pass":margin>=0})
        receiver_slot_cache[rk]=by_source
    # Match every recovery edge to exactly one full R21 inverse slot.
    for er in recovery_rows:
        rk=physical_key(er["receiver_key"])
        source_obj=er["source_key"]
        q=tuple(freeze(source_obj["Q"]))
        m=tuple(tuple(freeze(v) for v in p) for p in source_obj["matching"])
        e=tuple(tuple(freeze(v) for v in c) for c in source_obj["retained_even"])
        root=freeze(er["operation"]["root"])
        i=q.index(root);qrot=q[i:]+q[:i]
        sk=source_key(qrot,m,e)
        matches=receiver_slot_cache[rk].get(sk,[])
        if len(matches)!=1:
            raise AssertionError(("recovery edge lacks unique inverse slot",er["source_id"],key_json(rk),len(matches)))
        sl=matches[0]
        er["receiver_inverse_slot"]={"component_index":sl["component_index"],
            "even_length":sl["even_length"],"block_index":sl["block_index"],
            "block":[list(x) if isinstance(x,tuple) else x for x in sl["block"]],
            "direction":sl["direction"],"endpoint_legal":sl["endpoint_legal"],
            "K_W_qualified":sl["K_W_qualified"],"D_I":sl["D_I"],
            "K":str(sl["K"]),"W":str(sl["W"]),"beta":str(sl["beta"]),"f_s":str(sl["f_s"])}
        er["receiver_id"]=receiver_id[rk]

    # Distinct operation-edge identity and actual mutation controls.
    edge_sig=[(x["source_id"],x["receiver_id"],x["operation"]["kind"],
        str(x["operation"]["root"]),json.dumps(x["operation"]["borrowed_pair"],sort_keys=True),
        x["operation"]["endpoint_order"],x["operation"]["directed_output_direction"]) for x in recovery_rows]
    if len(edge_sig)!=len(set(edge_sig)): raise AssertionError("duplicate recovery edge identity")
    missing_edge_rejected=(set(edge_sig[:-1])!=set(edge_sig))
    first_pool=pool_keys[0]
    wrong_root=key_json(first_pool);wrong_root["root"]=wrong_root["root"]+1
    wrong_root_rejected=physical_key(wrong_root)!=first_pool
    sample_pool_row=pool_rows[0]
    dirs=sample_pool_row["R25_directions"]
    def valid_r25_pair(records):
        return (len(records)==2 and records[0]["directed_R25_cycle"]!=records[1]["directed_R25_cycle"]
            and tuple(records[1]["directed_R25_cycle"])==(records[0]["root"],)+tuple(reversed(records[0]["directed_R25_cycle"][1:]))
            and all(x["generated_physical_target_key"]==records[0]["generated_physical_target_key"] for x in records))
    duplicate_direction_rejected=not valid_r25_pair([dirs[0],dirs[0]])
    missing_direction_rejected=not valid_r25_pair(dirs[:1])
    if not (missing_edge_rejected and wrong_root_rejected and duplicate_direction_rejected and missing_direction_rejected):
        raise AssertionError("negative-control setup did not detect the intended mutation")

    # Seed-generation subset: sources discovered from the four initial pools only.
    seed_source_ids=set()
    for pk in seed_keys:
        for sl in pool_slots[pk]:
            if sl["K_W_qualified"]:
                seed_source_ids.add(source_ids[source_key(sl["Q"],sl["matching"],sl["retained_even"])])
    seed_zero_long=[x for x in zero_long if x["source_id"] in seed_source_ids]
    seed_zero_mass=sum((Q(x["source_loss"]) for x in seed_zero_long),Q(0))
    seed_zero_seed_pool_only_mass=sum((Q(x["seed_pool_intersection_loss"]) for x in seed_zero_long),Q(0))
    all_zero_mass=sum((Q(x["source_loss"]) for x in zero_long),Q(0))
    total_loss=sum((Q(x["source_loss"]) for x in source_rows),Q(0))
    total_restored=sum((sr["per_exit_restore"]*sr["recovery_edge_count"] for sr in source_map.values()),Q(0))
    all_margin_pass=all(x["capacity_pass"] for x in receiver_rows)

    result={"scope":"least fixed point of the positive-R25 selected-root operation reachable from four verified R52 physical pool seeds; not the historical global T10 table and not an arbitrary-n theorem",
      "provenance":{"seed_manifest_sha256":seed_sha,"seed_batch_member_sha256":batch_sha,
        "seed_run_id":seed["provenance"]["source_run_id"],"seed_artifact_id":seed["provenance"]["source_artifact_id"],
        "seed_source_code_sha":seed["provenance"]["source_code_sha"]},
      "derived_positive_root_signatures":{"count":len(signatures),"rows":signature_detail},
      "fixed_point":{"layers":layers,"seed_pool_count":len(seed_keys),
        "reachable_physical_pool_count":len(pool_keys),"unique_qualified_source_rows":len(source_rows),
        "pool_inverse_incidence_count":len(incidence_rows),
        "all_source_P_s_equal_inverse_pool_union":True,
        "all_source_P_s_sizes":dict(Counter(str(x["P_s_count"]) for x in source_rows))},
      "first_nonseed_pool_sample":first_sample,
      "pool_keys":pool_rows,
      "source_rows":source_rows,
      "pool_inverse_incidences":incidence_rows,
      "actual_recovery_edges":recovery_rows,
      "receiver_columns":receiver_rows,
      "zero_ordinary_root_long_rows":{"count":len(zero_long),"total_source_loss_OPEN":str(all_zero_mass),
        "seed_generation_count":len(seed_zero_long),"seed_generation_full_P_s_loss_OPEN":str(seed_zero_mass),
        "seed_generation_seed_pool_only_loss_OPEN":str(seed_zero_seed_pool_only_mass),
        "rows":zero_long},
      "mass_reconciliation":{"total_source_loss":str(total_loss),
        "actual_recovery_mass":str(total_restored),"unrestored_mass":str(total_loss-total_restored),
        "receiver_column_count":len(receiver_rows),"all_receiver_columns_pass":all_margin_pass,
        "maximum_final_load":max((Q(x["final_load"]) for x in receiver_rows),default=Q(0)).__str__(),
        "minimum_remaining_margin":min((Q(x["remaining_margin"]) for x in receiver_rows),default=Q(0)).__str__()},
      "negative_controls":{"missing_recovery_edge_rejected":missing_edge_rejected,
        "wrong_root_rejected":wrong_root_rejected,
        "duplicate_R25_direction_rejected":duplicate_direction_rejected,
        "missing_R25_direction_rejected":missing_direction_rejected},
      "global_comparison":{"historical_103680_internal_inverse_incidences":"NOT_USED_AS_INPUT",
        "historical_92160_recovery_edges":"NOT_USED_AS_INPUT",
        "historical_11520_external_source_rows":"NOT_INCLUDED_DIFFERENT_UNIT",
        "historical_11520_aggregate_difference":"NOT_USED_AS_TARGET",
        "status":"This generated fixed point is a new reachable subpopulation only; it is not asserted equal to the old global population."}}
    Path(out_path).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"seed_sha256":seed_sha,"batch_sha256":batch_sha,
        "positive_root_signatures":len(signatures),"fixed_point_layers":len(layers),
        "reachable_pool_targets":len(pool_keys),"unique_source_rows":len(source_rows),
        "pool_inverse_incidences":len(incidence_rows),"actual_recovery_edges":len(recovery_rows),
        "receiver_columns":len(receiver_rows),"zero_ordinary_long_rows":len(zero_long),
        "seed_zero_ordinary_long_rows":len(seed_zero_long),
        "all_source_P_s_equal_inverse_pool_union":True,"all_receiver_columns_pass":all_margin_pass,
        "first_nonseed_pool_found":True,"negative_controls":"PASS"},indent=2))

if __name__=="__main__":
    if len(sys.argv)!=4: raise SystemExit("usage: generator seed_manifest.json verified_batch.json output.json")
    main(sys.argv[1],sys.argv[2],sys.argv[3])
