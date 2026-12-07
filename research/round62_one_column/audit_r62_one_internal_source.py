#!/usr/bin/env python3
"""Independently replay one sealed R49 internal source, its pool inverse slot,
and its original ordinary recovery map. Finite sample only; not global closure."""
import hashlib
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

EXPECTED_INPUT_SHA = "f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3"
CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}}
SATELLITES = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
SAT_OWNER = {v:j for j,C in enumerate(SATELLITES) for v in C}
SAT_F = {tuple(sorted((C[i],C[(i+1)%5]))) for C in SATELLITES for i in range(5)}
SAT_BRIDGES = {(0,C[0]) for C in SATELLITES}
R25_T = (0,8,7,9,10)
R50_ROOT_WEIGHT = {9:Q(1,2),10:Q(1,2)}


def freeze(x):
    if isinstance(x,list):
        return tuple(freeze(y) for y in x)
    return x


def atom_key(x):
    return (isinstance(x,str),str(x))


def F(x,y):
    if x==y:
        return False
    if isinstance(x,int) and isinstance(y,int):
        if x in SAT_OWNER or y in SAT_OWNER:
            if x in SAT_OWNER and y in SAT_OWNER:
                return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in SAT_BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0]=="o":
        return isinstance(x,int) and x in range(12)
    return False


def pair_key(p):
    return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom_key))


def matching_key(m):
    return tuple(sorted((pair_key(p) for p in m),key=lambda p:tuple(map(atom_key,p))))


def cycle_key(c):
    c=tuple(freeze(x) for x in c)
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom_key,z)))


def cycle_family(cs):
    return tuple(sorted((cycle_key(c) for c in cs),key=repr))


def physical_key(t):
    return (freeze(t["root"]),cycle_family(t["odd_cycles"]),
            cycle_family(t["even_cycles"]),matching_key(t["matching"]))


def key_json(k):
    root,odd,even,matching=k
    def ser(x):
        return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(root),"odd_cycles":[ser(c) for c in odd],
            "even_cycles":[ser(c) for c in even],"matching":[ser(p) for p in matching]}


def source_key(q,m,e):
    return (tuple(freeze(x) for x in q),matching_key(m),cycle_family(e))


def source_json(q,m,e):
    def ser(x):
        return [ser(y) for y in x] if isinstance(x,tuple) else x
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
                out.append({"even_component_index":ci,"even_length":n,
                    "block_index":j,"borrowed_block":block,"direction":direction,
                    "Q":q,"matching":m,"retained_even":other,
                    "endpoint_legal":legal,"K_W_qualified":qualified,**st})
    return out


def root_oriented(c,root):
    c=tuple(c)
    i=c.index(root)
    return c[i:]+c[:i]


def recovery_forward(q,m,e,root):
    i=tuple(q).index(root)
    qr=tuple(q)[i:]+tuple(q)[:i]
    path=qr[1:]
    records=[]
    for pi,pair in enumerate(m):
        for endpoint_order,(x,y) in enumerate((pair,pair[::-1])):
            if F(path[-1],x) and F(y,path[0]):
                new=path+(x,y)
                for orientation,directed in enumerate((new,tuple(reversed(new)))):
                    target={"root":root,
                        "odd_cycles":[list(c) for c in SATELLITES],
                        "even_cycles":[list(c) for c in e]+[list(directed)],
                        "matching":[list(p) for p in m if pair_key(p)!=pair_key(pair)]}
                    records.append({"borrowed_matching_index":pi,"borrowed_pair":pair,
                        "endpoint_order_index":endpoint_order,
                        "directed_output_orientation":orientation,
                        "directed_new_even_cycle":directed,
                        "target_key":physical_key(target)})
    return records


def main(input_path,output_path):
    raw=Path(input_path).read_bytes()
    input_sha=hashlib.sha256(raw).hexdigest()
    assert input_sha==EXPECTED_INPUT_SHA,input_sha
    data=json.loads(raw)
    row=data["source_rows"][0]
    q=tuple(map(freeze,row["Q"]))
    m=tuple(tuple(map(freeze,p)) for p in row["matching"])
    e=tuple(tuple(map(freeze,c)) for c in row["retained_even"])
    st=stats(q,m,e)
    assert st["D_I"]==row["D_I"] and str(st["f_s"])==row["f_s"]
    assert st["K"]>=1 and st["W"]>=1 and st["D_I"]*st["f_s"]==1
    sk=source_key(q,m,e)

    pool_hits=[]
    pool_candidates=pool_qualified_candidates=0
    for item_i,item in enumerate(data["pool_targets"]):
        t=item["pool_target"]
        pk=physical_key(t)
        slots=inverse_slots(t)
        pool_candidates+=len(slots)
        pool_qualified_candidates+=sum(x["K_W_qualified"] for x in slots)
        matches=[slot for slot in slots
                 if source_key(slot["Q"],slot["matching"],slot["retained_even"])==sk]
        for slot in matches:
            assert slot["endpoint_legal"] and slot["K_W_qualified"]
            pool_hits.append({"pool_index":item_i,"pool_key":key_json(pk),
                "slot":{"even_component_index":slot["even_component_index"],
                    "even_length":slot["even_length"],"block_index":slot["block_index"],
                    "borrowed_block":slot["borrowed_block"],"direction":slot["direction"],
                    "endpoint_legal":slot["endpoint_legal"],
                    "K_W_qualified":slot["K_W_qualified"],"D_I":slot["D_I"],
                    "K":str(slot["K"]),"W":str(slot["W"]),
                    "beta":str(slot["beta"]),"f_s":str(slot["f_s"])},
                "source_key":source_json(q,m,e),
                "in_original_P_s":pk in {physical_key(x) for x in row["P_s"]},
                "in_original_recovery_map":False})
    stored_p={physical_key(x) for x in row["P_s"]}
    assert len(pool_hits)==1 and {physical_key(h["pool_key"]) for h in pool_hits}==stored_p
    assert len(stored_p)==1

    pool_key=next(iter(stored_p))
    r25_f=root_oriented(R25_T,10)
    r25_r=root_oriented(tuple(reversed(R25_T)),10)
    assert r25_f!=r25_r and r25_r==(10,)+tuple(reversed(r25_f[1:]))
    r25=[{"direction_index":0,"directed_cycle":r25_f,"root":10,
          "root_weight":str(R50_ROOT_WEIGHT[10]),"physical_target_key":key_json(pool_key)},
         {"direction_index":1,"directed_cycle":r25_r,"root":10,
          "root_weight":str(R50_ROOT_WEIGHT[10]),"physical_target_key":key_json(pool_key)}]

    def valid_r25_pair(records):
        return (len(records)==2 and records[0]["directed_cycle"]!=records[1]["directed_cycle"]
            and records[0]["directed_cycle"][0]==records[1]["directed_cycle"][0]==10
            and tuple(records[1]["directed_cycle"])==(10,)+tuple(reversed(records[0]["directed_cycle"][1:]))
            and all(x["physical_target_key"]==key_json(pool_key) for x in records)
            and sum((Q(x["root_weight"]) for x in records),Q(0))==1)
    assert valid_r25_pair(r25)

    roots=[freeze(x) for x in row["ordinary_roots"]]
    generated=[]
    for root in roots:
        generated.extend(recovery_forward(q,m,e,root))
    stored=[physical_key(t) for t in row["ordinary_recovery_targets"]]
    generated_keys=[x["target_key"] for x in generated]
    assert len(generated_keys)==row["ordinary_exit_count"]==12
    assert len(set(generated_keys))==12 and set(generated_keys)==set(stored)
    per_exit=Q(row["per_exit_restore"])
    ell=Q(row["ell_s"])
    assert per_exit*len(generated)==ell

    recovery_records=[]
    for edge_i,edge in enumerate(generated):
        receiver_key=edge["target_key"]
        target=row["ordinary_recovery_targets"][edge_i]
        assert receiver_key==physical_key(target)
        root=roots[0]
        idx=q.index(root)
        qrot=q[idx:]+q[:idx]
        matches=[]
        for slot in inverse_slots(target):
            if (tuple(slot["Q"])==qrot
                and matching_key(slot["matching"])==matching_key(m)
                and cycle_family(slot["retained_even"])==cycle_family(e)):
                matches.append(slot)
        assert len(matches)==1
        slot=matches[0]
        recovery_records.append({"edge_index":edge_i,
            "original_source_key":source_json(q,m,e),
            "pool_key":key_json(pool_key),
            "receiver_column_key":key_json(receiver_key),
            "R52_forward_operation":{"ordinary_root":root,
                "borrowed_matching_index":edge["borrowed_matching_index"],
                "borrowed_pair":edge["borrowed_pair"],
                "endpoint_order_index":edge["endpoint_order_index"],
                "directed_output_orientation":edge["directed_output_orientation"],
                "directed_new_even_cycle":edge["directed_new_even_cycle"]},
            "R21_inverse_slot_identity":{"even_length":slot["even_length"],
                "block_index":slot["block_index"],"borrowed_block":slot["borrowed_block"],
                "direction":slot["direction"],"endpoint_legal":slot["endpoint_legal"],
                "K_W_qualified":slot["K_W_qualified"],"D_I":slot["D_I"],
                "K":str(slot["K"]),"W":str(slot["W"]),"f_s":str(slot["f_s"])},
            "source_weight_f_s":str(st["f_s"]),
            "per_exit_restore":str(per_exit),"in_original_recovery_map":True})

    bad_receiver=dict(row["ordinary_recovery_targets"][0])
    bad_receiver["root"]=10
    bad_receiver_rejected=physical_key(bad_receiver)!=stored[0]
    missing_edge_rejected=set(generated_keys)!=set(stored[1:])
    duplicate_r25=[dict(r25[0]),dict(r25[0])]
    duplicate_r25_rejected=not valid_r25_pair(duplicate_r25)
    missing_r25_rejected=not valid_r25_pair(r25[:1])
    pool_obj=next(x["pool_target"] for x in data["pool_targets"]
                  if physical_key(x["pool_target"]) in stored_p)
    reversed_pool=json.loads(json.dumps(pool_obj))
    reversed_pool["even_cycles"][1]=list(reversed(reversed_pool["even_cycles"][1]))
    directed_reversal_rejected=physical_key(reversed_pool)!=pool_key
    assert (bad_receiver_rejected and missing_edge_rejected and duplicate_r25_rejected
            and missing_r25_rejected and directed_reversal_rejected)

    output={"scope":"one actual sealed internal source row, its selected pool inverse incidence, and its original 12-edge ordinary recovery map; not a global closure",
      "input":{"sha256":input_sha,"source_rows_count":len(data["source_rows"]),
               "pool_targets_count":len(data["pool_targets"])},
      "source":{"source_row_index":0,"component":row["component"],
        "source_key":source_json(q,m,e),"D_I":st["D_I"],"r":st["r"],"J":st["J"],
        "beta":str(st["beta"]),"K":str(st["K"]),"W":str(st["W"]),
        "f_s":str(st["f_s"]),"stored_ell_s":str(ell),"ordinary_roots":roots,
        "ordinary_exit_count":len(generated),"per_exit_restore":str(per_exit)},
      "pool_inverse_reconstruction":{"candidate_pool_targets":len(data["pool_targets"]),
        "candidate_inverse_slots_enumerated":pool_candidates,
        "candidate_K_W_qualified_slots":pool_qualified_candidates,
        "matching_source_incidences":len(pool_hits),"incidences":pool_hits,
        "stored_P_s_count":len(stored_p)},
      "R25_directions":r25,"R25_h_t":str(sum((Q(x["root_weight"]) for x in r25),Q(0))),
      "pool_key_for_R25_directions":key_json(pool_key),
      "recovery_reconstruction":{"generated_edges":len(generated),
        "stored_original_map_edges":len(stored),
        "generated_equals_stored_full_physical_key_set":set(generated_keys)==set(stored),
        "total_restoration":str(per_exit*len(generated)),
        "stored_ell_s":str(ell),"edges":recovery_records},
      "negative_controls":{"receiver_root_mutation_rejected":bad_receiver_rejected,
        "removing_one_original_recovery_edge_rejected":missing_edge_rejected,
        "duplicate_R25_direction_rejected":duplicate_r25_rejected,
        "missing_R25_direction_rejected":missing_r25_rejected,
        "directed_even_cycle_reversal_rejected":directed_reversal_rejected},
      "limits":"Only source_rows[0] in this sealed 44-source R52 profile was reconstructed. This does not establish the global 103680 inverse-incidence or 92160 recovery-edge totals, nor explain their difference or the separate 11520 external source rows."}
    Path(output_path).write_text(json.dumps(output,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"output_sha256":hashlib.sha256(Path(output_path).read_bytes()).hexdigest(),
        "source_row":0,"inverse_matches":len(pool_hits),"recovery_edges":len(generated),
        "recovery_map_exact_match":set(generated_keys)==set(stored),"ell_s":str(ell)},sort_keys=True))


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: audit_r62_one_internal_source.py all_pool_source_rows.json output.json")
    main(sys.argv[1],sys.argv[2])
