#!/usr/bin/env python3
"""Exact one-source / opposite-R25-direction R62 T10 closure slice.

Consumes the sealed Run-49 all_pool_source_rows.json. It reconstructs one
actual OPEN source row, runs the original selected-root/borrowed-pair forward
operation, materializes both opposite directed R25 support cycles, and checks
all inverse slots of every resulting physical pool key. This is a finite
named-slice audit, not a global source-union or arbitrary-n proof.
"""
from __future__ import annotations
import hashlib
import json
import sys
from collections import Counter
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
C5 = {
    "T": (0,8,7,9,10), "U": (4,5,6,10,9), "V": (5,6,10,9,7),
    "W": (6,8,7,9,10), "X1": (4,5,11,10,9), "X2": (5,7,9,10,11),
}
PER_DIRECTION = {
    "T": {9:Q(1,2),10:Q(1,2)}, "U": {9:Q(1,2),10:Q(1,2)},
    "V": {7:Q(3,8),9:Q(3,8),10:Q(1,4)},
    "W": {6:Q(1,2),8:Q(1,2)},
    "X1": {v:Q(1,5) for v in C5["X1"]},
    "X2": {v:Q(1,5) for v in C5["X2"]},
}


def freeze(x):
    if isinstance(x, list):
        return tuple(freeze(y) for y in x)
    return x


def F(x,y):
    if x == y:
        return False
    if isinstance(x,int) and isinstance(y,int):
        if x in SAT_OWNER or y in SAT_OWNER:
            if x in SAT_OWNER and y in SAT_OWNER:
                return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in SAT_BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0] == "o":
        return (isinstance(y,tuple) and y and y[0] == "o") or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0] == "o":
        return isinstance(x,int) and x in range(12)
    return False


def atom_key(x):
    return (isinstance(x,str),str(x))


def pair_key(p):
    return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom_key))


def matching_key(m):
    return tuple(sorted((pair_key(p) for p in m),key=lambda p:tuple(map(atom_key,p))))


def canon(c):
    c=tuple(c)
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom_key,z)))


def cycle_family(cs):
    return tuple(sorted((canon(c) for c in cs),key=repr))


def target_key(root,odd,even,matching):
    return (freeze(root),cycle_family(odd),cycle_family(even),matching_key(matching))


def key_json(key):
    root,odd,even,matching=key
    def serial(x):
        if isinstance(x,tuple):
            return [serial(y) for y in x]
        return x
    return {"root":serial(root),"odd_cycles":[serial(c) for c in odd],
            "even_cycles":[serial(c) for c in even],
            "matching":[serial(p) for p in matching]}


def phi(cycles):
    return sum((Q(len(c),2*(len(c)-1)) for c in cycles),Q(0))


def source_stats(cycle,matching,retained_even):
    n,m=len(cycle),len(matching)
    A=phi(retained_even)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in cycle for edge in matching for z in edge)
    legal_patterns=double_absent=0
    for i in range(n):
        left,right=cycle[i-1],cycle[(i+1)%n]
        for u,v in matching:
            for x,y in ((u,v),(v,u)):
                yes1,yes2=F(left,x),F(right,y)
                legal_patterns += int(yes1 and yes2)
                double_absent += int(not yes1 and not yes2)
    degree=2*legal_patterns
    assert degree==4*(m*n-r)+2*double_absent
    beta=Q(1,4*n*A)
    K=max(Q(0),Q(m)-Q(r,n))/A
    W=degree*beta
    return {"D_I":degree,"beta":beta,"K":K,"W":W,"f_s":beta/W if W else None}


def deletion_matching(support,root):
    rem=set(support)-{root}
    edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and F(u,v)}
    def rec(left):
        if not left:
            return [()]
        u=min(left);out=[]
        for v in sorted(left-{u}):
            if tuple(sorted((u,v))) in edges:
                for tail in rec(left-{u,v}):
                    out.append(((u,v),)+tail)
        return out
    sols=rec(rem)
    assert len(sols)==1,(support,root,sols)
    return matching_key(sols[0])


def selector_signatures():
    out={}
    for name,support in C5.items():
        for root in PER_DIRECTION[name]:
            key=(root,deletion_matching(support,root))
            assert key not in out or out[key]==name
            out[key]=name
    assert len(out)==19
    return out


def forward_outputs(source_Q,matching,retained_odd,retained_even,borrowed_pair):
    root,path=source_Q[0],tuple(source_Q[1:])
    out=[]
    for x,y in (tuple(borrowed_pair),tuple(borrowed_pair)[::-1]):
        if F(path[-1],x) and F(y,path[0]):
            new_cycle=path+(x,y)
            for directed in (new_cycle,tuple(reversed(new_cycle))):
                out.append(target_key(root,retained_odd,tuple(retained_even)+(directed,),
                    tuple(p for p in matching if pair_key(p)!=pair_key(borrowed_pair))))
    return out


def selected_pool_hits(source_Q,matching,retained_even,signatures):
    hits={}
    for i,root in enumerate(source_Q):
        qrot=source_Q[i:]+source_Q[:i]
        for borrowed in matching:
            residual=matching_key(p for p in matching if pair_key(p)!=pair_key(borrowed))
            support_name=signatures.get((root,residual))
            if support_name is None:
                continue
            for key in forward_outputs(qrot,matching,SATELLITES,retained_even,borrowed):
                prior=hits.setdefault(key,support_name)
                assert prior==support_name
    return hits


def inverse_rows(circle,residual,other_even,root):
    rows=[];n=len(circle)
    for j in range(n):
        block=(circle[j],circle[(j+1)%n])
        path=tuple(circle[(j+2+k)%n] for k in range(n-2))
        legal=F(root,path[0]) and F(root,path[-1])
        for orientation in (0,1):
            qcycle=(root,)+(path if orientation==0 else tuple(reversed(path)))
            matching=tuple(residual)+(block,)
            stats=source_stats(qcycle,matching,other_even)
            qualified=legal and stats["K"]>=1 and stats["W"]>=1
            rows.append({"circle":tuple(circle),"block":block,"orientation":orientation,
                         "Q":qcycle,"matching":matching,"legal":legal,
                         "qualified":qualified,**stats})
    return rows


def ledger_for_target(key):
    root,odd,even,matching=key
    rows=[]
    for R in even:
        other=tuple(c for c in even if c!=R)
        rows.extend(inverse_rows(R,matching,other,root))
    qualified=[r for r in rows if r["qualified"]]
    H=sum((r["beta"]/r["W"] for r in qualified),Q(0))
    S0=sum((r["beta"] for r in rows if not r["legal"]),Q(0))
    SK=sum((r["beta"] for r in rows if r["legal"] and not r["qualified"]),Q(0))
    SW=sum((r["beta"]*(1-1/r["W"]) for r in qualified),Q(0))
    assert sum((r["beta"] for r in rows),Q(0))==1
    assert H+S0+SK+SW==1
    return rows,{"H":H,"S0":S0,"SK":SK,"SW":SW}


def root_oriented_cycle(cycle,root):
    cycle=tuple(cycle);i=cycle.index(root)
    return cycle[i:]+cycle[:i]


def r25_direction_sources(key,support_name,source_Q,matching,retained_even,borrowed_pair):
    root=key[0]
    support=C5[support_name]
    assert root in PER_DIRECTION[support_name]
    forward=root_oriented_cycle(support,root)
    reverse=root_oriented_cycle(tuple(reversed(support)),root)
    assert forward!=reverse and reverse==(root,)+tuple(reversed(forward[1:]))
    i=tuple(source_Q).index(root)
    old_forward=tuple(source_Q)[i:]+tuple(source_Q)[:i]
    old_reverse=(root,)+tuple(reversed(old_forward[1:]))
    records=[]
    for direction_index,(directed_cycle,old_source_Q) in enumerate(
            ((forward,old_forward),(reverse,old_reverse))):
        generated=forward_outputs(old_source_Q,matching,SATELLITES,retained_even,borrowed_pair)
        matches=[candidate for candidate in generated if candidate==key]
        assert len(matches)==1,(direction_index,len(matches))
        derived_key=matches[0]
        records.append({
            "direction_index":direction_index,
            "directed_cycle":list(directed_cycle),
            "root":root,
            "root_weight":str(PER_DIRECTION[support_name][root]),
            "operation_witness":{
                "source_Q":[list(v) if isinstance(v,tuple) else v for v in old_source_Q],
                "source_matching":[[list(v) if isinstance(v,tuple) else v
                                    for v in pair] for pair in matching],
                "retained_odd_cycles":[[list(v) if isinstance(v,tuple) else v
                                         for v in cycle] for cycle in SATELLITES],
                "retained_even_cycles":[[list(v) if isinstance(v,tuple) else v
                                          for v in cycle] for cycle in retained_even],
                "borrowed_pair":[list(v) if isinstance(v,tuple) else v
                                 for v in borrowed_pair]
            },
            "physical_target_key":key_json(derived_key)
        })
    return records


def validate_r25_pair(key,records):
    if len(records)!=2:
        return False
    d0=tuple(records[0]["directed_cycle"])
    d1=tuple(records[1]["directed_cycle"])
    root=key[0]
    support={root}|{v for p in key[3] for v in p if isinstance(v,int) and 0<=v<12}
    return (
        d0!=d1
        and d0[0]==root and d1[0]==root
        and d1==(root,)+tuple(reversed(d0[1:]))
        and set(d0)==set(d1)==support
        and all(x["root"]==root and x["physical_target_key"]==key_json(key) for x in records)
    )


def main():
    if len(sys.argv)!=2:
        raise SystemExit("usage: replay_r62_t10_minimal_pair.py all_pool_source_rows.json")
    raw=Path(sys.argv[1]).read_bytes()
    input_sha=hashlib.sha256(raw).hexdigest()
    assert input_sha==EXPECTED_INPUT_SHA,input_sha
    data=json.loads(raw)
    assert len(data["open_source_rows"])==8
    source=data["open_source_rows"][0]
    Qcycle=tuple(freeze(v) for v in source["Q"])
    matching=tuple(tuple(freeze(v) for v in p) for p in source["matching"])
    retained_even=tuple(tuple(freeze(v) for v in c) for c in source["retained_even"])
    source_stats_row=source_stats(Qcycle,matching,retained_even)
    assert source_stats_row["K"]>=1 and source_stats_row["W"]>=1
    assert source_stats_row["f_s"]==Q(source["f_s"])==Q(1,86)
    assert source_stats_row["D_I"]*source_stats_row["f_s"]==1
    assert source["ordinary_root_count"]==0

    signatures=selector_signatures()
    hits=selected_pool_hits(Qcycle,matching,retained_even,signatures)
    assert len(hits)==4 and Counter(hits.values())==Counter({"T":4})
    pool_ledgers=[]
    total_formal=total_legal=total_qualified=0
    for key,support_name in sorted(hits.items(),key=lambda kv:repr(kv[0])):
        root_index=Qcycle.index(key[0])
        rooted_Q=Qcycle[root_index:]+Qcycle[:root_index]
        matching_borrows=[pair for pair in matching
            if key in forward_outputs(rooted_Q,matching,SATELLITES,retained_even,pair)]
        assert len(matching_borrows)==1
        records=r25_direction_sources(key,support_name,rooted_Q,matching,
                                      retained_even,matching_borrows[0])
        assert validate_r25_pair(key,records)
        h=sum((Q(x["root_weight"]) for x in records),Q(0))
        assert h==1
        inverse,ld=ledger_for_target(key)
        formal=len(inverse)
        legal=sum(x["legal"] for x in inverse)
        qualified=sum(x["qualified"] for x in inverse)
        assert (formal,legal,qualified)==(36,20,16)
        roundtrips=0
        root,odd,even,residual=key
        for R in even:
            other=tuple(c for c in even if c!=R)
            for slot in inverse_rows(R,residual,other,root):
                if slot["legal"]:
                    outs=forward_outputs(slot["Q"],slot["matching"],odd,other,slot["block"])
                    assert outs.count(key)==1
                    roundtrips+=1
        assert roundtrips==legal==20
        rho=max(Q(0),ld["H"]+h-1)/ld["H"] if ld["H"] else Q(0)
        assert rho==1
        half_h=Q(records[0]["root_weight"])
        half_rho=max(Q(0),ld["H"]+half_h-1)/ld["H"] if ld["H"] else Q(0)
        assert half_h==Q(1,2) and half_rho==0
        missing_second_rejected=not validate_r25_pair(key,records[:1])
        bad_target=[dict(records[0]),dict(records[1])]
        bad_target[1]["physical_target_key"]=dict(records[1]["physical_target_key"])
        bad_target[1]["physical_target_key"]["root"]=9
        mismatched_target_rejected=not validate_r25_pair(key,bad_target)
        bad_orientation=[dict(records[0]),dict(records[1])]
        bad_orientation[1]["directed_cycle"]=list(records[0]["directed_cycle"])
        duplicate_orientation_rejected=not validate_r25_pair(key,bad_orientation)
        assert missing_second_rejected and mismatched_target_rejected and duplicate_orientation_rejected
        pool_ledgers.append({
            "physical_target_key":key_json(key),
            "selector_support":support_name,
            "R25_directed_sources":records,
            "h_t":str(h),"rho_t":str(rho),
            "inverse_slots":{"formal":formal,"endpoint_legal":legal,"K_W_qualified":qualified,
                             "forward_roundtrips":roundtrips},
            "H":str(ld["H"]),"S0":str(ld["S0"]),"SK":str(ld["SK"]),"SW":str(ld["SW"]),
            "missing_direction_negative_control":{"h_t":str(half_h),"rho_t":str(half_rho),
                                                    "rejected":missing_second_rejected},
            "mismatched_target_negative_control_rejected":mismatched_target_rejected,
            "duplicate_orientation_negative_control_rejected":duplicate_orientation_rejected,
        })
        total_formal+=formal;total_legal+=legal;total_qualified+=qualified

    ell=source_stats_row["f_s"]*sum((Q(x["rho_t"]) for x in pool_ledgers),Q(0))
    assert ell==Q(2,43)
    output={
        "scope":"one actual OPEN Run-49 source row; four selected physical T10 pool targets; opposite R25 directed sources and all candidate inverse slots; no global receiver closure",
        "input":{"sha256":input_sha,"open_source_row_index":0},
        "source":{"Q":source["Q"],"matching":source["matching"],"retained_even":source["retained_even"],
                  "D_I":source_stats_row["D_I"],"K":str(source_stats_row["K"]),
                  "W":str(source_stats_row["W"]),"f_s":str(source_stats_row["f_s"])},
        "selected_pool_targets":len(pool_ledgers),
        "pool_ledgers":pool_ledgers,
        "inverse_slot_totals":{"formal":total_formal,"endpoint_legal":total_legal,
                               "K_W_qualified":total_qualified},
        "source_loss_over_these_four_pools":str(ell),
        "ordinary_recovery_exit_count":0,
        "boundary":"The selected source has no ordinary recovery root. This slice proves its four actual pool withdrawals and pool ledgers only; it does not assert that the source row is restored or that external source competition is closed."
    }
    print(json.dumps(output,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
