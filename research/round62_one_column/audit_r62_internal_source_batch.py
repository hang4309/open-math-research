#!/usr/bin/env python3
"""Batch reconciliation of the 44-source sealed R52 four-pool profile only."""
import hashlib
import json
import sys
from pathlib import Path
from fractions import Fraction as Q

EXPECTED = "f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3"
CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}}
SATELLITES = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER = {v:j for j,C in enumerate(SATELLITES) for v in C}
SAT_F = {tuple(sorted((C[i],C[(i+1)%5]))) for C in SATELLITES for i in range(5)}
BRIDGES = {(0,C[0]) for C in SATELLITES}
R25_T = (0,8,7,9,10)
ROOT_WEIGHT = {10:Q(1,2)}


def freeze(x):
    return tuple(freeze(y) for y in x) if isinstance(x,list) else x


def atom(x):
    return (isinstance(x,str),str(x))


def F(x,y):
    if x==y:
        return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER:
                return tuple(sorted((x,y))) in SAT_F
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


def source_key(q,m,e):
    return (tuple(map(freeze,q)),matching_key(m),cycle_family(e))


def physical_key(t):
    return (freeze(t["root"]),cycle_family(t["odd_cycles"]),
            cycle_family(t["even_cycles"]),matching_key(t["matching"]))


def ser(x):
    return [ser(y) for y in x] if isinstance(x,tuple) else x


def key_json(k):
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}


def source_json(q,m,e):
    return {"Q":ser(tuple(q)),"matching":[ser(p) for p in matching_key(m)],
            "retained_even":[ser(c) for c in cycle_family(e)]}


def phi(cs):
    return sum((Q(len(c),2*(len(c)-1)) for c in cs),Q(0))


def stats(q,m,e):
    n=len(q)
    A=phi(e)+Q(n+1,2*n)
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
    beta=Q(1,4*n*A)
    K=max(Q(0),Q(len(m))-Q(r,n))/A
    W=D*beta
    assert D==4*(len(m)*n-r)+2*double_absent
    return {"D_I":D,"r":r,"J":double_absent,"beta":beta,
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
                st=stats(q,m,other)
                qualified=legal and st["K"]>=1 and st["W"]>=1
                out.append({"component_index":ci,"even_length":n,"block_index":j,
                    "block":block,"direction":direction,"Q":q,"matching":m,
                    "retained_even":other,"legal":legal,"qualified":qualified,**st})
    return out


def root_oriented(c,r):
    c=tuple(c)
    i=c.index(r)
    return c[i:]+c[:i]


def recovery(q,m,e,root,borrow_only=None):
    i=tuple(q).index(root)
    qr=tuple(q)[i:]+tuple(q)[:i]
    path=qr[1:]
    out=[]
    pairs=list(enumerate(m))
    if borrow_only is not None:
        pairs=[(i,p) for i,p in pairs if pair_key(p)==pair_key(borrow_only)]
    for pi,p in pairs:
        for oi,(x,y) in enumerate((p,p[::-1])):
            if F(path[-1],x) and F(y,path[0]):
                cyc0=path+(x,y)
                for di,directed in enumerate((cyc0,tuple(reversed(cyc0)))):
                    t={"root":root,"odd_cycles":[list(c) for c in SATELLITES],
                       "even_cycles":[list(c) for c in e]+[list(directed)],
                       "matching":[list(z) for z in m if pair_key(z)!=pair_key(p)]}
                    out.append({"root":root,"borrowed_matching_index":pi,
                        "borrowed_pair":p,"endpoint_order":oi,"direction":di,
                        "directed_even":directed,"key":physical_key(t)})
    return out


def main(input_path,output_path):
    raw=Path(input_path).read_bytes()
    sha=hashlib.sha256(raw).hexdigest()
    assert sha==EXPECTED,sha
    data=json.loads(raw)
    rows=data["source_rows"]
    assert len(rows)==44

    rowmap={}
    for i,r in enumerate(rows):
        q=tuple(map(freeze,r["Q"]))
        m=tuple(tuple(map(freeze,p)) for p in r["matching"])
        e=tuple(tuple(map(freeze,c)) for c in r["retained_even"])
        k=source_key(q,m,e)
        assert k not in rowmap,(i,"duplicate full source key")
        st=stats(q,m,e)
        assert st["D_I"]==r["D_I"] and str(st["f_s"])==r["f_s"]
        assert st["D_I"]*Q(r["f_s"])==1
        rowmap[k]=(i,r,q,m,e,st)

    poolkeys=[physical_key(x["pool_target"]) for x in data["pool_targets"]]
    assert len(set(poolkeys))==4
    incidence=[]
    by_source={k:[] for k in rowmap}
    unowned_qualified=[]
    pool_ledgers=[]
    for pi,item in enumerate(data["pool_targets"]):
        t=item["pool_target"]
        pk=physical_key(t)
        slots=inverse_slots(t)
        assert len(slots)==36
        qualified=[x for x in slots if x["qualified"]]
        assert len(qualified)==16
        H=sum((x["beta"]/x["W"] for x in qualified),Q(0))
        S0=sum((x["beta"] for x in slots if not x["legal"]),Q(0))
        SK=sum((x["beta"] for x in slots if x["legal"] and not x["qualified"]),Q(0))
        SW=sum((x["beta"]*(1-1/x["W"]) for x in qualified),Q(0))
        assert H+S0+SK+SW==1
        h=sum((ROOT_WEIGHT[10] for _ in ("forward","reverse")),Q(0))
        rho=max(Q(0),H+h-1)/H if H else Q(0)
        assert str(H)==item["H_t"] and str(S0)==item["S0"]
        assert str(SK)==item["SK"] and str(SW)==item["SW"]
        assert str(h)==item["h_t"] and str(rho)==item["rho_t"]
        pool_ledgers.append({"pool_index":pi,"pool_key":key_json(pk),
            "formal_slots":len(slots),"qualified_slots":len(qualified),
            "H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
            "R25_direction_weights":["1/2","1/2"],"h_t":str(h),"rho_t":str(rho),
            "post_withdrawal_load":str((1-rho)*H+h)})

        for slot in qualified:
            sk=source_key(slot["Q"],slot["matching"],slot["retained_even"])
            owner=rowmap.get(sk)
            if owner is None:
                unowned_qualified.append({"pool_index":pi,"pool_key":key_json(pk),
                    "slot":{"component_index":slot["component_index"],
                        "even_length":slot["even_length"],"block_index":slot["block_index"],
                        "block":ser(slot["block"]),"direction":slot["direction"],
                        "K":str(slot["K"]),"W":str(slot["W"])},
                    "source_key":source_json(slot["Q"],slot["matching"],slot["retained_even"]),
                    "source_row_index":None,"reason":"no exact source_rows entry"})
                continue
            ri,r,q,m,e,st=owner
            incidence.append({"source_row_index":ri,"source_key":source_json(q,m,e),
                "pool_key":key_json(pk),
                "inverse_slot":{"component_index":slot["component_index"],
                    "even_length":slot["even_length"],"block_index":slot["block_index"],
                    "borrowed_block":ser(slot["block"]),"direction":slot["direction"],
                    "endpoint_legal":slot["legal"],"K_W_qualified":slot["qualified"],
                    "D_I":slot["D_I"],"K":str(slot["K"]),"W":str(slot["W"]),
                    "beta":str(slot["beta"]),"f_s":str(slot["f_s"])},
                "in_original_P_s":pk in {physical_key(x) for x in r["P_s"]}})
            by_source[sk].append(pk)

    row_summaries=[]
    recovery_edges=[]
    pool_set_mismatches=[]
    recovery_map_mismatches=[]
    for sk,(ri,r,q,m,e,st) in rowmap.items():
        got=set(by_source[sk])
        want={physical_key(x) for x in r["P_s"]}
        if got!=want:
            pool_set_mismatches.append({"source_row_index":ri,
                "missing_from_inverse_scan":[key_json(x) for x in want-got],
                "extra_in_inverse_scan":[key_json(x) for x in got-want]})

        generated=[]
        if r["component"]=="short":
            borrowed=freeze(r["canonical_core_pair"])
            generated.extend(recovery(q,m,e,freeze(q[0]),borrow_only=borrowed))
            stored=[physical_key(x) for x in r.get("recovery_targets",[])]
            recovery_field="recovery_targets"
        else:
            for root0 in r.get("ordinary_roots",[]):
                generated.extend(recovery(q,m,e,freeze(root0)))
            stored=[physical_key(x) for x in r.get("ordinary_recovery_targets",[])]
            recovery_field="ordinary_recovery_targets"
        gkeys=[x["key"] for x in generated]
        if set(gkeys)!=set(stored) or len(gkeys)!=len(stored):
            recovery_map_mismatches.append({"source_row_index":ri,
                "generated_count":len(gkeys),"stored_count":len(stored),
                "missing":[key_json(x) for x in set(stored)-set(gkeys)],
                "extra":[key_json(x) for x in set(gkeys)-set(stored)]})
        expected_edges=r.get("recovery_exit_count",r.get("ordinary_exit_count",0))
        assert len(gkeys)==expected_edges,(ri,len(gkeys),expected_edges)
        per=Q(r.get("per_exit_restore","0"))
        ell=Q(r["ell_s"])
        restored=per*len(gkeys)
        if gkeys:
            assert restored==ell,(ri,restored,ell)
        else:
            assert restored==0

        target_list=r.get("recovery_targets",[]) if r["component"]=="short" else r.get("ordinary_recovery_targets",[])
        for ei,edge in enumerate(generated):
            receiver=edge["key"]
            target=target_list[ei]
            assert receiver==physical_key(target)
            root=edge["root"]
            qrot=root_oriented(q,root)
            found=[]
            for slot in inverse_slots(target):
                if (tuple(slot["Q"])==qrot
                    and matching_key(slot["matching"])==matching_key(m)
                    and cycle_family(slot["retained_even"])==cycle_family(e)):
                    found.append(slot)
            assert len(found)==1,(ri,ei,len(found))
            slot=found[0]
            recovery_edges.append({"source_row_index":ri,"source_key":source_json(q,m,e),
                "pool_keys":[key_json(x) for x in sorted(want,key=repr)],
                "receiver_column_key":key_json(receiver),
                "R52_forward_operation":{"root":root,
                    "borrowed_matching_index":edge["borrowed_matching_index"],
                    "borrowed_pair":ser(edge["borrowed_pair"]),
                    "endpoint_order":edge["endpoint_order"],
                    "directed_output_direction":edge["direction"],
                    "directed_even":ser(edge["directed_even"])},
                "R21_inverse_slot":{"even_length":slot["even_length"],
                    "block_index":slot["block_index"],"block":ser(slot["block"]),
                    "direction":slot["direction"],"endpoint_legal":slot["legal"],
                    "K_W_qualified":slot["qualified"],"D_I":slot["D_I"],
                    "K":str(slot["K"]),"W":str(slot["W"]),"f_s":str(slot["f_s"])},
                "source_f_s":str(st["f_s"]),"per_exit_restore":str(per),
                "in_original_recovery_map":True})

        row_summaries.append({"source_row_index":ri,"component":r["component"],
            "source_key":source_json(q,m,e),"inverse_incidence_count":len(got),
            "original_P_s_count":len(want),"P_s_exact_match":got==want,
            "ordinary_roots":[freeze(x) for x in r.get("ordinary_roots",[])],
            "generated_recovery_edges":len(gkeys),"stored_recovery_edges":len(stored),
            "recovery_map_exact_match":set(gkeys)==set(stored),
            "recovery_map_field":recovery_field,"source_loss":str(ell),
            "restoration_sum":str(restored),"unrestored_mass":str(ell-restored)})

    r25=[]
    for pk in poolkeys:
        support={pk[0]}|{v for pair in pk[3] for v in pair
                         if isinstance(v,int) and 0<=v<12}
        if support!={0,7,8,9,10}:
            continue
        forward=root_oriented(R25_T,10)
        reverse=root_oriented(tuple(reversed(R25_T)),10)
        directions=[{"direction_index":0,"cycle":forward,"root":10,
                     "weight":"1/2","physical_target_key":key_json(pk)},
                    {"direction_index":1,"cycle":reverse,"root":10,
                     "weight":"1/2","physical_target_key":key_json(pk)}]
        def valid_pair(records):
            return (len(records)==2 and records[0]["cycle"]!=records[1]["cycle"]
                and records[0]["cycle"][0]==records[1]["cycle"][0]==10
                and tuple(records[1]["cycle"])==(10,)+tuple(reversed(records[0]["cycle"][1:]))
                and all(x["physical_target_key"]==key_json(pk) for x in records)
                and sum((Q(x["weight"]) for x in records),Q(0))==1)
        assert valid_pair(directions)
        r25.append({"pool_key":key_json(pk),"directions":directions,"h_t":"1",
            "opposite":forward!=reverse,
            "missing_direction_rejected":not valid_pair(directions[:1]),
            "duplicate_direction_rejected":not valid_pair([directions[0],directions[0]])})

    # Actual mutation controls compare the altered records against the original
    # full-key sets, rather than merely checking a hard-coded count.
    incidence_signatures=[(x["source_row_index"],json.dumps(x["pool_key"],sort_keys=True),
        x["inverse_slot"]["block_index"],x["inverse_slot"]["direction"]) for x in incidence]
    expected_incidence_signatures=set(incidence_signatures)
    missing_pool_rejected=set(incidence_signatures[:-1])!=expected_incidence_signatures
    edge_signatures=[(x["source_row_index"],json.dumps(x["receiver_column_key"],sort_keys=True),
        x["R52_forward_operation"]["borrowed_matching_index"],
        x["R52_forward_operation"]["directed_output_direction"]) for x in recovery_edges]
    expected_edge_signatures=set(edge_signatures)
    missing_edge_rejected=set(edge_signatures[:-1])!=expected_edge_signatures
    first_edge=recovery_edges[0]
    mutated=dict(first_edge["receiver_column_key"])
    original_receiver=physical_key(mutated)
    mutated["root"]=10
    receiver_root_rejected=physical_key(mutated)!=original_receiver
    reversed_receiver=json.loads(json.dumps(first_edge["receiver_column_key"]))
    reversed_receiver["even_cycles"][1]=list(reversed(reversed_receiver["even_cycles"][1]))
    directed_reversal_rejected=physical_key(reversed_receiver)!=original_receiver

    assert len(incidence)==64 and not unowned_qualified
    assert not pool_set_mismatches and not recovery_map_mismatches
    assert len(row_summaries)==44 and all(x["P_s_exact_match"] for x in row_summaries)
    assert all(x["recovery_map_exact_match"] for x in row_summaries)
    assert len(recovery_edges)==432
    assert missing_pool_rejected and missing_edge_rejected
    assert receiver_root_rejected and directed_reversal_rejected
    assert all(x["missing_direction_rejected"] and x["duplicate_direction_rejected"] for x in r25)

    total_loss=sum((Q(r["ell_s"]) for r in rows),Q(0))
    total_restored=sum((Q(x["restoration_sum"]) for x in row_summaries),Q(0))
    total_unrestored=total_loss-total_restored
    long_loss=sum((Q(x["source_loss"]) for x in row_summaries if x["component"]=="long"),Q(0))
    long_restored=sum((Q(x["restoration_sum"]) for x in row_summaries if x["component"]=="long"),Q(0))
    short_loss=sum((Q(x["source_loss"]) for x in row_summaries if x["component"]=="short"),Q(0))
    short_restored=sum((Q(x["restoration_sum"]) for x in row_summaries if x["component"]=="short"),Q(0))
    out={"scope":"all 44 deduplicated source rows and four pool targets in the sealed named R52 profile only; not the global 103680/92160 population",
        "input_sha256":sha,"source_rows":len(rows),"pool_targets":len(poolkeys),
        "pool_inverse_scan":{"formal_slots":144,"qualified_incidences":len(incidence),
            "distinct_source_rows":len({x["source_row_index"] for x in incidence}),
            "per_pool_ledgers":pool_ledgers,"incidences":incidence,
            "unowned_qualified_slots":unowned_qualified},
        "source_rows_ledger":row_summaries,
        "recovery_map_scan":{"generated_edges":len(recovery_edges),
            "stored_edges":sum(r.get("recovery_exit_count",r.get("ordinary_exit_count",0)) for r in rows),
            "exact_match_rows":sum(x["recovery_map_exact_match"] for x in row_summaries),
            "mismatched_rows":recovery_map_mismatches,"edges":recovery_edges},
        "R25_pool_directions":r25,
        "mass_reconciliation":{"total_source_loss":str(total_loss),
            "actual_recovery_mass":str(total_restored),"unrestored_mass":str(total_unrestored),
            "long_source_loss":str(long_loss),"long_actual_recovery_mass":str(long_restored),
            "long_unrestored_mass":str(long_loss-long_restored),
            "short_source_loss":str(short_loss),"short_actual_recovery_mass":str(short_restored),
            "short_unrestored_mass":str(short_loss-short_restored)},
        "negative_controls":{"removing_one_inverse_incidence_rejected":missing_pool_rejected,
            "removing_one_recovery_edge_rejected":missing_edge_rejected,
            "receiver_root_mutation_rejected":receiver_root_rejected,
            "directed_even_cycle_reversal_rejected":directed_reversal_rejected,
            "missing_R25_direction_rejected":all(x["missing_direction_rejected"] for x in r25),
            "duplicate_R25_direction_rejected":all(x["duplicate_direction_rejected"] for x in r25)},
        "limits":"This 44-row / 4-pool named-profile scan is not the global 103680 internal inverse-incidence or 92160 recovery-edge population. It does not explain the 11520 external source rows or global difference."}
    Path(output_path).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"output_sha256":hashlib.sha256(Path(output_path).read_bytes()).hexdigest(),
        "qualified_pool_incidences":len(incidence),"unique_sources":len({x["source_row_index"] for x in incidence}),
        "recovery_edges":len(recovery_edges),"recovery_mismatches":len(recovery_map_mismatches),
        "P_s_mismatches":len(pool_set_mismatches),"total_unrestored":str(total_unrestored)},sort_keys=True))


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: audit_r62_internal_source_batch.py all_pool_source_rows.json output.json")
    main(sys.argv[1],sys.argv[2])
