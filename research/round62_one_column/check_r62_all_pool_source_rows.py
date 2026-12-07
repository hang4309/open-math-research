#!/usr/bin/env python3
"""Full exact source-row and receiver-column audit for the named R52 four-pool profile."""
import json, sys
from collections import defaultdict, Counter
from fractions import Fraction as Q
from pathlib import Path

ROOT = 10
CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}}
SATELLITES = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
SAT_OWNER = {v:j for j,C in enumerate(SATELLITES) for v in C}
SAT_F = {tuple(sorted((C[i],C[(i+1)%5]))) for C in SATELLITES for i in range(5)}
SAT_BRIDGES = {(0,C[0]) for C in SATELLITES}


def F(x,y):
    if x == y: return False
    if isinstance(x,int) and isinstance(y,int):
        if x in SAT_OWNER or y in SAT_OWNER:
            if x in SAT_OWNER and y in SAT_OWNER: return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in SAT_BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0] == "o":
        return (isinstance(y,tuple) and y and y[0] == "o") or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0] == "o":
        return isinstance(x,int) and x in range(12)
    return False


def atom_key(x): return (isinstance(x,str), str(x))
def pair_key(p): return tuple(sorted(tuple(p), key=atom_key))
def matching_key(m): return tuple(sorted((pair_key(p) for p in m), key=lambda p: tuple(map(atom_key,p))))
def canon_directed(c):
    c=tuple(c)
    return min((c[i:]+c[:i] for i in range(len(c))), key=lambda z: tuple(map(atom_key,z)))
def cycle_family(cs): return tuple(sorted((canon_directed(c) for c in cs), key=repr))
def phi(cycles): return sum((Q(len(c),2*(len(c)-1)) for c in cycles), Q(0))


def source_channel(cycle, matching, retained_even):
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
    assert degree == 4*(m*n-r)+2*double_absent
    beta=Q(1,4*n*A)
    K=max(Q(0),Q(m)-Q(r,n))/A
    W=degree*beta
    return {"A":A,"r":r,"J":double_absent,"D_I":degree,"beta":beta,
            "K":K,"W":W,"f_s":beta/W if W else None}


def make_inverse_rows(circle,residual,other_even,root):
    rows=[]; n=len(circle)
    for j in range(n):
        block=(circle[j],circle[(j+1)%n])
        path=tuple(circle[(j+2+k)%n] for k in range(n-2))
        legal=F(root,path[0]) and F(root,path[-1])
        for direction in (0,1):
            Qcycle=(root,)+(path if direction==0 else tuple(reversed(path)))
            matching=tuple(tuple(x) for x in residual)+(block,)
            stats=source_channel(Qcycle,matching,other_even)
            qualified=legal and stats["K"]>=1 and stats["W"]>=1
            rows.append({"circle":tuple(circle),"block":block,"direction":direction,
                         "Q":Qcycle,"matching":matching,"legal":legal,
                         "qualified":qualified,**stats})
    return rows


def target_key(root,odd,even,matching):
    return (root,cycle_family(odd),cycle_family(even),matching_key(matching))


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


def from_json(x):
    if isinstance(x,dict) and {"root","odd_cycles","even_cycles","matching"} <= set(x):
        return (from_json(x["root"]),
                tuple(from_json(c) for c in x["odd_cycles"]),
                tuple(from_json(c) for c in x["even_cycles"]),
                tuple(from_json(p) for p in x["matching"]))
    if isinstance(x,list):
        return tuple(from_json(y) for y in x)
    return x


def vertex_json(x):
    if isinstance(x,tuple): return [vertex_json(y) for y in x]
    return x


def key_json(key):
    root,odd,even,matching=key
    return {"root":vertex_json(root),"odd_cycles":[vertex_json(c) for c in odd],
            "even_cycles":[vertex_json(c) for c in even],
            "matching":[vertex_json(p) for p in matching]}


def ledger_for_target(root,odd,even,matching):
    rows=[]
    for R in even:
        other=tuple(c for c in even if c!=R)
        rows.extend(make_inverse_rows(R,matching,other,root))
    qualified=[r for r in rows if r["qualified"]]
    H=sum((r["beta"]/r["W"] for r in qualified),Q(0))
    S0=sum((r["beta"] for r in rows if not r["legal"]),Q(0))
    SK=sum((r["beta"] for r in rows if r["legal"] and not r["qualified"]),Q(0))
    SW=sum((r["beta"]*(1-1/r["W"]) for r in qualified),Q(0))
    assert sum((r["beta"] for r in rows),Q(0)) == 1
    assert H+S0+SK+SW == 1
    return {"H":H,"S0":S0,"SK":SK,"SW":SW}


def receiver_table(restore,source_map,kind):
    out=[]
    for key,delta in sorted(restore.items(),key=lambda kv:repr(kv[0])):
        root,odd,even,matching=key
        led=ledger_for_target(root,odd,even,matching)
        available=1-led["S0"]-led["SK"]
        final=led["H"]+delta
        margin=available-final
        assert margin >= 0, (kind,key,led,delta,available,final)
        out.append({"target":key_json(key),"incoming_source_rows":len(source_map[key]),
                    "H":str(led["H"]),"S0":str(led["S0"]),"SK":str(led["SK"]),
                    "SW":str(led["SW"]),"Delta":str(delta),
                    "available":str(available),"final_load":str(final),"margin":str(margin)})
    return out


def main():
    if len(sys.argv) not in (2,3):
        raise SystemExit("usage: check_r62_all_pool_source_rows.py sealed_c5.json [reproduced_c5_provenance.json]")
    data=json.loads(Path(sys.argv[1]).read_text())
    # The sealed artifact intentionally remains immutable. If its schema does
    # not carry operation witnesses, reconstruct them by rerunning the exact
    # original deterministic R25 producer and pass that separate output here.
    provenance=(json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv)==3 else data)
    pool_items=data["R25_original_pool_ledger"]["targets"]
    provenance_items=provenance["R25_original_pool_ledger"]["targets"]
    if len(provenance_items)!=len(pool_items):
        raise AssertionError(("sealed/reproduced pool count mismatch",len(pool_items),len(provenance_items)))
    pools=[from_json(x["physical_target_key"]) for x in pool_items]
    pool_set=set(pools)
    assert len(pools)==4 and len(pool_set)==4
    assert all(x["rho_t"]=="1" and x["post_withdrawal_load"]=="1" for x in pool_items)
    assert all(x["H_t"]=="2501/6622" and x["S0"]=="12/47" and
               x["SK"]=="3/47" and x["SW"]=="94357/311234" for x in pool_items)
    assert all(Q(x["H_t"])+Q(x["S0"])+Q(x["SK"])+Q(x["SW"])==1 for x in pool_items)

    inverse_incidences=[]
    source_map={}
    per_pool=[]
    for index,pk in enumerate(pools):
        root,odd,even,matching=pk
        formal=qualified=0
        by_type={}
        for R in even:
            other=tuple(c for c in even if c!=R)
            component="short" if len(R)==4 else "long"
            for row in make_inverse_rows(R,matching,other,root):
                formal+=1
                if row["qualified"]:
                    qualified+=1
                    sk=(component,row["Q"],matching_key(row["matching"]),cycle_family(other))
                    if sk not in source_map:
                        source_map[sk]={**row,"component":component,"retained_even":other,"pool_keys":set()}
                    else:
                        assert source_map[sk]["f_s"]==row["f_s"]
                        assert source_map[sk]["D_I"]==row["D_I"]
                    source_map[sk]["pool_keys"].add(pk)
                    inverse_incidences.append((sk,pk))
                    by_type[component]=by_type.get(component,Q(0))+row["f_s"]
        assert formal==36 and qualified==16
        H=sum(by_type.values(),Q(0))
        assert H==Q(2501,6622)
        assert by_type["short"]==Q(2,7) and by_type["long"]==Q(87,946)
        item=pool_items[index]
        # The sealed C5 producer stores physical_target_key as a positional
        # JSON array [root, odd, even, matching], while key_json(pk) is the
        # consumer's named-object serialization. Compare normalized typed
        # physical keys, not unlike JSON container shapes.
        item_key=from_json(item["physical_target_key"])
        if item_key!=pk:
            raise AssertionError({"pool_index":index,
                "actual_serialized_key":item["physical_target_key"],
                "consumer_serialized_key":key_json(pk),
                "actual_normalized_key":repr(item_key),
                "expected_normalized_key":repr(pk)})
        provenance_item=provenance_items[index]
        provenance_key=from_json(provenance_item["physical_target_key"])
        if provenance_key!=pk:
            raise AssertionError({"pool_index":index,"sealed_key":repr(pk),
                "reproduced_provenance_key":repr(provenance_key)})
        for field in ("H_t","S0","SK","SW","rho_t","post_withdrawal_load"):
            if Q(str(provenance_item[field]))!=Q(str(item[field])):
                raise AssertionError(("sealed/reproduced pool ledger field mismatch",index,field,
                    item[field],provenance_item[field]))
        r25_rows=provenance_item.get("new_R25_directed_source_rows")
        if not isinstance(r25_rows,list) or len(r25_rows)!=2:
            raise AssertionError(("original producer did not reconstruct two R25 direction witnesses",index))
        directed=[tuple(x["directed_cycle"]) for x in r25_rows]
        assert directed[0]!=directed[1]
        assert directed[1]==(pk[0],)+tuple(reversed(directed[0][1:]))
        assert all(x["root"]==pk[0] and from_json(x["physical_target_key"])==pk for x in r25_rows)
        # Independently replay each attached old-source forward operation.
        # The serialized target is accepted only if the operation itself
        # regenerates exactly one matching full physical key.
        for direction_index,record in enumerate(r25_rows):
            assert record["direction_index"]==direction_index
            witness=record["operation_witness"]
            source_Q=from_json(witness["source_Q"])
            source_matching=from_json(witness["source_matching"])
            retained_odd=from_json(witness["retained_odd_cycles"])
            retained_even=from_json(witness["retained_even_cycles"])
            borrowed_pair=from_json(witness["borrowed_pair"])
            generated=forward_outputs(source_Q,source_matching,retained_odd,
                                      retained_even,borrowed_pair)
            regenerated=[candidate for candidate in generated if candidate==pk]
            assert len(regenerated)==1, (direction_index,len(regenerated))
            assert key_json(regenerated[0])==record["physical_target_key"]
            assert source_Q[0]==record["root"]==pk[0]
        support={pk[0]}|{v for pair in pk[3] for v in pair if isinstance(v,int) and 0<=v<12}
        assert set(directed[0])==set(directed[1])==support
        h=sum((Q(x["root_weight"]) for x in r25_rows),Q(0))
        # The sealed schema names this scalar new_demand_from_two_directions;
        # the rebuilt provenance schema additionally aliases it as new_demand_h_t.
        # Compare the same semantic demand, without requiring absent sealed fields.
        assert h==Q(item["new_demand_from_two_directions"])
        assert h==Q(provenance_item["new_demand_h_t"])
        per_pool.append({"pool_target":key_json(pk),"formal_slots":formal,"qualified_slots":qualified,
                         "short_H":str(by_type["short"]),"long_H":str(by_type["long"]),
                         "H_t":str(H),"S0":item["S0"],"SK":item["SK"],"SW":item["SW"],
                         "rho_t":item["rho_t"],"h_t":str(h),
                         "post_withdrawal_load":item["post_withdrawal_load"],"pool_ledger_sum":"1"})

    for sr in source_map.values():
        forward=set()
        for pair in sr["matching"]:
            forward.update(forward_outputs(sr["Q"],sr["matching"],SATELLITES,sr["retained_even"],pair))
        forward &= pool_set
        assert forward==sr["pool_keys"]
        sr["P_s"]=forward
        sr["ell_s"]=sr["f_s"]*len(forward)
        assert sr["D_I"]*sr["f_s"]==1

    short_restore=defaultdict(Q); short_incoming=defaultdict(list)
    long_restore=defaultdict(Q); long_incoming=defaultdict(list)
    candidate_restore=defaultdict(Q); candidate_incoming=defaultdict(list)
    row_records=[]
    zero_exit_long=[]
    for sk,sr in sorted(source_map.items(),key=lambda kv:repr(kv[0])):
        component=sr["component"]
        row={"component":component,"Q":vertex_json(sr["Q"]),
             "matching":vertex_json(sr["matching"]),
             "retained_even":[vertex_json(c) for c in sr["retained_even"]],
             "D_I":sr["D_I"],"f_s":str(sr["f_s"]),
             "P_s":[key_json(k) for k in sorted(sr["P_s"],key=repr)],
             "ell_s":str(sr["ell_s"])}
        if component=="short":
            core_pairs=[pair_key(p) for p in sr["matching"]
                        if all(isinstance(v,int) and 0<=v<12 for v in p)]
            assert len(core_pairs)==2
            d=min(core_pairs,key=lambda p:tuple(map(atom_key,p)))
            outs=forward_outputs(sr["Q"],sr["matching"],SATELLITES,sr["retained_even"],d)
            assert len(outs)==4 and len(set(outs))==4
            assert not (set(outs)&pool_set)
            each=sr["ell_s"]/4
            for t in outs:
                short_restore[t]+=each
                short_incoming[t].append(sk)
            row.update({"canonical_core_pair":vertex_json(d),
                        "recovery_exit_count":4,"per_exit_restore":str(each),
                        "recovery_targets":[key_json(t) for t in outs]})
        else:
            q=tuple(sr["Q"]); n=len(q); roots=[]
            for i,v in enumerate(q):
                left,right=q[i-1],q[(i+1)%n]
                if (isinstance(v,tuple) and v and v[0]=="o" and
                    isinstance(left,tuple) and left and left[0]=="o" and
                    isinstance(right,tuple) and right and right[0]=="o"):
                    roots.append((i,v))
            exits=[]
            for i,v in roots:
                qrot=q[i:]+q[:i]
                for pair in sr["matching"]:
                    outputs=forward_outputs(qrot,sr["matching"],SATELLITES,sr["retained_even"],pair)
                    assert len(outputs)==4
                    exits.extend(outputs)
            assert len(exits)==12*len(roots)
            assert len(set(exits))==len(exits)
            assert not (set(exits)&pool_set)
            row.update({"ordinary_root_count":len(roots),"ordinary_roots":[vertex_json(v) for _,v in roots],
                        "ordinary_exit_count":len(exits),
                        "ordinary_recovery_targets":[key_json(t) for t in exits]})
            if exits:
                each=sr["ell_s"]/len(exits)
                for t in exits:
                    long_restore[t]+=each
                    long_incoming[t].append(sk)
                row["per_exit_restore"]=str(each)
            else:
                zero_exit_long.append(sr)
                candidate=[]
                for pair in sr["matching"]:
                    candidate.extend(forward_outputs(q,sr["matching"],SATELLITES,sr["retained_even"],pair))
                candidate=[t for t in candidate if t not in pool_set]
                assert len(candidate)==len(set(candidate))==11
                each_candidate=sr["ell_s"]/len(candidate)
                for t in candidate:
                    candidate_restore[t]+=each_candidate
                    candidate_incoming[t].append(sk)
                row["unproved_core_root_candidate_count"]=len(candidate)
                row["unproved_core_root_candidate_per_exit"]=str(each_candidate)
                row["unproved_core_root_candidate_targets"]=[key_json(t) for t in candidate]
                row["status"]="OPEN: no ordinary-root exits; core-root candidate not certified as an allowed positive-layer route"
        row_records.append(row)

    assert not (set(candidate_restore)&set(short_restore))
    assert not (set(candidate_restore)&set(long_restore))
    short_columns=receiver_table(short_restore,short_incoming,"short")
    long_columns=receiver_table(long_restore,long_incoming,"long")
    candidate_columns=receiver_table(candidate_restore,candidate_incoming,"candidate")
    assert len(short_columns)==24 and len(long_columns)==192 and len(candidate_columns)==44
    assert all(x["incoming_source_rows"]==2 for x in short_columns+long_columns+candidate_columns)
    assert sum((sr["ell_s"] for sr in source_map.values() if sr["component"]=="short"),Q(0))==Q(8,7)
    assert sum((sr["ell_s"] for sr in source_map.values() if sr["component"]=="long"),Q(0))==Q(174,473)
    short_sample=[sr for sr in source_map.values() if sr["component"]=="short" and
                  sr["Q"] in ((ROOT,("o",0),("o",1)),(ROOT,("o",1),("o",0)))]
    assert len(short_sample)==2 and sum((sr["ell_s"] for sr in short_sample),Q(0))==Q(2,7)
    other_short=Q(8,7)-Q(2,7)
    long_open=sum((sr["ell_s"] for sr in zero_exit_long),Q(0))
    long_ordinary=sum((sr["ell_s"] for sr in source_map.values()
                       if sr["component"]=="long" and any(
                           isinstance(sr["Q"][i],tuple) and sr["Q"][i][0]=="o" and
                           isinstance(sr["Q"][i-1],tuple) and sr["Q"][i-1][0]=="o" and
                           isinstance(sr["Q"][(i+1)%len(sr["Q"])],tuple) and sr["Q"][(i+1)%len(sr["Q"])][0]=="o"
                           for i in range(len(sr["Q"])))),Q(0))
    assert long_open==Q(4,43) and long_ordinary==Q(130,473)
    assert other_short==Q(6,7)
    pool_total=Q(4)*Q(2501,6622)
    assert pool_total==Q(5002,3311)
    assert Q(2,7)+other_short+long_ordinary+long_open==pool_total

    short_finals=[Q(x["final_load"]) for x in short_columns]
    short_margins=[Q(x["margin"]) for x in short_columns]
    long_finals=[Q(x["final_load"]) for x in long_columns]
    long_margins=[Q(x["margin"]) for x in long_columns]
    candidate_finals=[Q(x["final_load"]) for x in candidate_columns]
    candidate_margins=[Q(x["margin"]) for x in candidate_columns]

    result={
      "profile":"named 43-vertex R52 C5/C14 four-pool profile; this is not the arbitrary-n theorem",
      "pool_targets":per_pool,
      "formal_inverse_incidences":144,
      "qualified_inverse_incidences":len(inverse_incidences),
      "deduplicated_actual_source_rows":len(source_map),
      "deduplicated_short_source_rows":sum(sr["component"]=="short" for sr in source_map.values()),
      "deduplicated_long_source_rows":sum(sr["component"]=="long" for sr in source_map.values()),
      "source_row_P_s_size_counts":{str(k):v for k,v in sorted(Counter(len(sr["P_s"]) for sr in source_map.values()).items())},
      "all_source_rows_satisfy_D_I_times_f_s_equals_one":True,
      "short_source_loss_total":str(Q(8,7)),
      "long_source_loss_total":str(Q(174,473)),
      "all_four_pool_old_mass":str(pool_total),
      "sampled_two_short_rows_loss":str(Q(2,7)),
      "other_short_rows_loss":str(other_short),
      "long_rows_with_ordinary_exits_loss":str(long_ordinary),
      "long_rows_without_ordinary_exits_loss_OPEN":str(long_open),
      "mass_identity":str(Q(2,7)+other_short+long_ordinary+long_open),
      "short_recovery_columns":{
        "count":len(short_columns),"incoming_source_rows_per_column":2,
        "total_restored":str(sum(short_restore.values(),Q(0))),
        "maximum_final_load":str(max(short_finals)),
        "minimum_remaining_margin":str(min(short_margins)),
        "all_columns_pass":all(x>=0 for x in short_margins)
      },
      "long_ordinary_recovery_columns":{
        "count":len(long_columns),"incoming_source_rows_per_column":2,
        "long_source_g_distribution":{str(k):v for k,v in sorted(Counter(
            sum(1 for i,v in enumerate(sr["Q"]) if isinstance(v,tuple) and v[0]=="o" and
                isinstance(sr["Q"][i-1],tuple) and sr["Q"][i-1][0]=="o" and
                isinstance(sr["Q"][(i+1)%len(sr["Q"])],tuple) and sr["Q"][(i+1)%len(sr["Q"])][0]=="o")
            for sr in source_map.values() if sr["component"]=="long").items())},
        "total_restored":str(sum(long_restore.values(),Q(0))),
        "maximum_final_load":str(max(long_finals)),
        "minimum_remaining_margin":str(min(long_margins)),
        "all_columns_pass":all(x>=0 for x in long_margins)
      },
      "unproved_core_root_candidate_for_zero_exit_long_rows":{
        "rows":len(zero_exit_long),"candidate_columns":len(candidate_columns),
        "candidate_total_mass":str(sum(candidate_restore.values(),Q(0))),
        "maximum_candidate_final_load":str(max(candidate_finals)),
        "minimum_candidate_remaining_margin":str(min(candidate_margins)),
        "all_candidate_columns_have_two_arrivals":all(x["incoming_source_rows"]==2 for x in candidate_columns),
        "status":"NOT COUNTED: root-10 outputs are algebraically legal and fit the local ledger, but their membership in the permitted positive target layer and exclusion from all other R25 pools have not been proved"
      },
      "open_source_rows":[
        {"Q":vertex_json(sr["Q"]),"matching":vertex_json(sr["matching"]),
         "retained_even":[vertex_json(c) for c in sr["retained_even"]],
         "f_s":str(sr["f_s"]),"ell_s":str(sr["ell_s"]),"ordinary_root_count":0}
        for sr in zero_exit_long
      ],
      "source_rows":row_records,
      "short_receiver_columns":short_columns,
      "long_receiver_columns":long_columns,
      "unproved_candidate_columns":candidate_columns
    }
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
