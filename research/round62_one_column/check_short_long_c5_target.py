#!/usr/bin/env python3
"""R52 exact physical R25-pool / R52-recovery audit for one 43-vertex source.

Selector support is derived metadata reconstructed from root plus matching endpoints.
It is never inserted as a component of a physical target key.
"""
import json
from fractions import Fraction as Q

ROOT = 10
CORE_F = {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
    (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),
    (5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11),
}
CORE_F = {tuple(sorted(e)) for e in CORE_F}
SATELLITES = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
SAT_OWNER = {v:j for j,C in enumerate(SATELLITES) for v in C}
SAT_F = {tuple(sorted((C[i], C[(i+1)%5]))) for C in SATELLITES for i in range(5)}
SAT_BRIDGES = {(0,C[0]) for C in SATELLITES}
ORDINARY = tuple(("o",i) for i in range(11))
a,b,c,d,*long_o = ORDINARY
C4 = (0,8,a,b)
C14 = (1,2,3,4,5,6,long_o[0],11,*long_o[1:])
RESIDUAL_M4 = ((7,9),(c,d))

def F(x,y):
    if x==y:return False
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

def atom_key(x):return (isinstance(x,str),str(x))
def pair_key(pair):return tuple(sorted(pair,key=atom_key))
def matching_key(matching):
    return tuple(sorted((pair_key(p) for p in matching),key=lambda p:tuple(map(atom_key,p))))
def canon_directed(cycle):
    cycle=tuple(cycle)
    return min((cycle[i:]+cycle[:i] for i in range(len(cycle))),key=lambda z:tuple(map(atom_key,z)))
def cycle_family(cycles):return tuple(sorted((canon_directed(c) for c in cycles),key=repr))
def physical_target_key(root,odd_cycles,even_cycles,matching):
    return (root,cycle_family(odd_cycles),cycle_family(even_cycles),matching_key(matching))
def phi(cycles):return sum((Q(len(c),2*(len(c)-1)) for c in cycles),Q(0))

def source_channel(cycle,matching,retained_even):
    n=len(cycle);m=len(matching);A=phi(retained_even)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in cycle for edge in matching for z in edge)
    legal_patterns=0;double_absent=0
    for i in range(n):
        left,right=cycle[i-1],cycle[(i+1)%n]
        for u,v in matching:
            for x,y in ((u,v),(v,u)):
                yes1,yes2=F(left,x),F(right,y)
                legal_patterns+=int(yes1 and yes2)
                double_absent+=int(not yes1 and not yes2)
    degree=2*legal_patterns
    assert degree==4*(m*n-r)+2*double_absent
    beta=Q(1,4*n*A);K=max(Q(0),Q(m)-Q(r,n))/A;W=degree*beta
    return {"length":n,"r":r,"J":double_absent,"D_I":degree,"A":A,"beta":beta,"K":K,"W":W}

def complete_source_stats(main_cycle,matching,retained_even):
    main=source_channel(main_cycle,matching,retained_even)
    satellite_channels=[source_channel(s,matching,retained_even) for s in SATELLITES]
    assert all(x["K"]==0 and x["W"]==0 and x["D_I"]==0 for x in satellite_channels)
    return {"main":main,"satellite_channels":satellite_channels,"K":main["K"],"W":main["W"],
            "D_I":main["D_I"],"f_s":main["beta"]/main["W"]}

def make_inverse_rows(circle,residual,other_even,component_tag):
    rows=[];n=len(circle)
    for j in range(n):
        block=(circle[j],circle[(j+1)%n]);path=tuple(circle[(j+2+k)%n] for k in range(n-2))
        legal=F(ROOT,path[0]) and F(ROOT,path[-1])
        for direction in (0,1):
            Qcycle=(ROOT,)+(path if direction==0 else tuple(reversed(path)))
            matching=tuple(residual)+(block,)
            stats=complete_source_stats(Qcycle,matching,other_even)
            qualified=legal and stats["K"]>=1 and stats["W"]>=1
            source_vertices=[*Qcycle,*[v for p in matching for v in p],
                *[v for R in other_even for v in R],*[v for C in SATELLITES for v in C]]
            assert len(source_vertices)==43 and len(set(source_vertices))==43
            if qualified:assert stats["D_I"]*stats["f_s"]==1
            rows.append({"component":component_tag,"block_index":j,"block":block,"direction":direction,
                "Q":Qcycle,"matching":matching,"legal":legal,"qualified":qualified,**stats})
    return rows

def forward_outputs(source_Q,matching,retained_odd,retained_even,borrowed_pair):
    root=source_Q[0];assert root==ROOT;path=tuple(source_Q[1:]);out=[]
    for x,y in (borrowed_pair,borrowed_pair[::-1]):
        if F(path[-1],x) and F(y,path[0]):
            new_cycle=path+(x,y)
            for directed in (new_cycle,tuple(reversed(new_cycle))):
                out.append(physical_target_key(root,retained_odd,tuple(retained_even)+(directed,),
                    tuple(p for p in matching if pair_key(p)!=pair_key(borrowed_pair))))
    return out

def ledger_for_target(root,odd_cycles,even_cycles,matching):
    rows=[]
    for R in even_cycles:
        other=tuple(c for c in even_cycles if c is not R)
        rows.extend(make_inverse_rows(R,matching,other,"C4" if len(R)==4 else "C14"))
    qualified=[x for x in rows if x["qualified"]]
    H=sum((x["main"]["beta"]/x["W"] for x in qualified),Q(0))
    S0=sum((x["main"]["beta"] for x in rows if not x["legal"]),Q(0))
    SK=sum((x["main"]["beta"] for x in rows if x["legal"] and not x["qualified"]),Q(0))
    SW=sum((x["main"]["beta"]*(1-1/x["W"]) for x in qualified),Q(0))
    raw=sum((x["main"]["beta"] for x in rows),Q(0))
    assert raw==1 and H+S0+SK+SW==1
    return {"H":H,"S0":S0,"SK":SK,"SW":SW,"raw_slot_mass":raw,
            "formal_slots":len(rows),"legal_slots":sum(x["legal"] for x in rows),
            "qualified_slots":len(qualified),"rows":rows}

def serial(v):
    if isinstance(v,tuple):return [serial(x) for x in v]
    if isinstance(v,list):return [serial(x) for x in v]
    return v

def physical_target_json(key):
    root,odd,even,matching=key
    return {"root":serial(root),"odd_cycles":[serial(c) for c in odd],
            "even_cycles":[serial(c) for c in even],
            "matching":[serial(p) for p in matching]}


def normalize_physical_target_json(value):
    """Normalize only genuine key equivalences: cycle rotation, matching order,
    and endpoint order inside each undirected matching pair. Reversal is NOT
    identified for any directed odd/even cycle.
    """
    if isinstance(value, dict):
        required={"root","odd_cycles","even_cycles","matching"}
        if set(value) != required:
            raise ValueError(("physical-target fields", sorted(set(value)), sorted(required)))
        root=freeze_json_vertex(value["root"])
        odd=tuple(cycle_rotation_key(c) for c in value["odd_cycles"])
        even=tuple(cycle_rotation_key(c) for c in value["even_cycles"])
        matching=matching_key(value["matching"])
        return (root,tuple(sorted(odd,key=repr)),tuple(sorted(even,key=repr)),matching)
    if isinstance(value, (list,tuple)) and len(value)==4:
        root,odd,even,matching=value
        return (freeze_json_vertex(root),
                tuple(sorted((cycle_rotation_key(c) for c in odd),key=repr)),
                tuple(sorted((cycle_rotation_key(c) for c in even),key=repr)),
                matching_key(matching))
    raise ValueError(("invalid physical-target key", type(value).__name__))


def freeze_json_vertex(value):
    if isinstance(value,list):
        return tuple(freeze_json_vertex(x) for x in value)
    return value


def cycle_rotation_key(cycle):
    c=tuple(freeze_json_vertex(x) for x in cycle)
    return min((c[i:]+c[:i] for i in range(len(c))),
               key=lambda z:tuple(map(atom_key,z)))


def physical_target_field_diff(actual, expected):
    """Return field-level differences after legal physical-key normalization."""
    fields=("root","odd_cycles","even_cycles","matching")
    a=normalize_physical_target_json(actual)
    e=normalize_physical_target_json(expected)
    labels=("root","odd_cycles","even_cycles","matching")
    return {label:{"actual":repr(x),"expected":repr(y)}
            for label,x,y in zip(labels,a,e) if x!=y}


def self_test_physical_target_normalizer(sample_key):
    expected=physical_target_json(sample_key)
    legacy_array=serial(sample_key)
    # This is the exact old producer defect: the JSON shapes differ despite
    # denoting the same mathematical physical key.
    assert expected != legacy_array
    assert normalize_physical_target_json(expected)==normalize_physical_target_json(legacy_array)
    root,odd,even,matching=sample_key
    assert normalize_physical_target_json(expected)==sample_key
    # Rotation of each directed cycle, plus matching endpoint/pair order,
    # is a legal serialization change.
    rotated={"root":serial(root),
             "odd_cycles":[serial(c[1:]+c[:1]) for c in odd],
             "even_cycles":[serial(c[1:]+c[:1]) for c in even],
             "matching":[serial(tuple(reversed(p))) for p in reversed(matching)]}
    assert normalize_physical_target_json(rotated)==sample_key
    # Reversal is not a legal equivalence for either directed cycle family.
    reversed_odd={"root":serial(root),
                  "odd_cycles":[serial(tuple(reversed(odd[0])))] + [serial(c) for c in odd[1:]],
                  "even_cycles":[serial(c) for c in even],
                  "matching":[serial(p) for p in matching]}
    assert "odd_cycles" in physical_target_field_diff(reversed_odd,expected)
    reversed_even={"root":serial(root),"odd_cycles":[serial(c) for c in odd],
                   "even_cycles":[serial(tuple(reversed(even[0])))] + [serial(c) for c in even[1:]],
                   "matching":[serial(p) for p in matching]}
    assert "even_cycles" in physical_target_field_diff(reversed_even,expected)
    # Every named physical-key field has an independent mutation rejection.
    wrong_root=dict(expected);wrong_root["root"]=root+1
    assert "root" in physical_target_field_diff(wrong_root,expected)
    wrong_matching=dict(expected)
    changed_matching=[list(p) for p in expected["matching"]]
    changed_matching[0][0]=root+99
    wrong_matching["matching"]=changed_matching
    assert "matching" in physical_target_field_diff(wrong_matching,expected)

vertex_list=[ROOT,*C4,*C14,*[v for p in RESIDUAL_M4 for v in p],*[v for C in SATELLITES for v in C]]
assert len(vertex_list)==43 and len(set(vertex_list))==43
assert all(F(C4[i],C4[(i+1)%4]) for i in range(4))
assert all(F(C14[i],C14[(i+1)%14]) for i in range(14))
assert [F(ROOT,v) for v in C4]==[True,False,True,True]
assert F(7,9) and F(c,d) and set(C4).isdisjoint(C14)
assert canon_directed(C14)!=canon_directed(tuple(reversed(C14)))

short_rows=make_inverse_rows(C4,RESIDUAL_M4,(C14,),"actual-C4")
long_rows=make_inverse_rows(C14,RESIDUAL_M4,(C4,),"actual-C14")
assert len(short_rows)==8 and len(long_rows)==28
assert sum(x["legal"] for x in short_rows)==4 and sum(x["qualified"] for x in short_rows)==4
assert sum(x["legal"] for x in long_rows)==12 and sum(x["qualified"] for x in long_rows)==12

receiver_key=physical_target_key(ROOT,SATELLITES,(C4,C14),RESIDUAL_M4)
slot_keys=set()
for row in short_rows+long_rows:
    key=(receiver_key,row["component"],canon_directed(C4 if row["component"]=="actual-C4" else C14),
         row["block"],row["direction"],row["Q"],matching_key(row["matching"]))
    assert key not in slot_keys;slot_keys.add(key)
    if row["legal"]:
        outs=forward_outputs(row["Q"],row["matching"],SATELLITES,
            (C14,) if row["component"]=="actual-C4" else (C4,),row["block"])
        assert outs.count(receiver_key)==1

changed_short=[x for x in short_rows if x["qualified"] and pair_key(x["block"])==pair_key((0,8))]
assert len(changed_short)==2 and all(x["Q"] in ((ROOT,a,b),(ROOT,b,a)) for x in changed_short)
assert all(all(not isinstance(v,int) for v in x["Q"][1:]) for x in changed_short)
receiver_ledger=ledger_for_target(ROOT,SATELLITES,(C4,C14),RESIDUAL_M4)
assert receiver_ledger["H"]==Q(474889,1771770)
assert receiver_ledger["S0"]==Q(25,47) and receiver_ledger["SK"]==0
assert receiver_ledger["SW"]==Q(16659157,83273190)

Qshort=(ROOT,a,b);M6=((0,8),(7,9),(c,d))
short_source=complete_source_stats(Qshort,M6,(C14,))
reverse_short_source=complete_source_stats((ROOT,b,a),M6,(C14,))
assert short_source["D_I"]==28 and short_source["f_s"]==Q(1,28)
assert reverse_short_source["D_I"]==28 and reverse_short_source["f_s"]==Q(1,28)
assert short_source["D_I"]*short_source["f_s"]==1
assert reverse_short_source["D_I"]*reverse_short_source["f_s"]==1

# The R25 pool key is the singleton root plus its actual even circles and residual matching.
# U=(0,7,8,9,10) is selector metadata reconstructed from root + matching endpoints.
pool_plus=set(forward_outputs(Qshort,M6,SATELLITES,(C14,),(c,d)))
pool_minus=set(forward_outputs((ROOT,b,a),M6,SATELLITES,(C14,),(c,d)))
assert len(pool_plus)==4 and pool_plus==pool_minus
R50_T_ROOT_WEIGHTS={9:Q(1,2),10:Q(1,2)}
# R49 §6 / R50 §2: these are the TWO NEW R25 directed source rows,
# not the two old I source directions whose output sets happen to agree.
# Each new R25 direction allocates 1/2 to root 10; both directions map to
# the same complete physical pool key (root + all cycles + matching).
R25_SUPPORT_CYCLE=(0,8,7,9,10)
def root_oriented_cycle(cycle,root):
    cycle=tuple(cycle);i=cycle.index(root)
    return cycle[i:]+cycle[:i]
def new_r25_direction_sources(root,support_name,expected_key,operation_sources):
    """Generate each direction's complete target from an actual old-source
    forward operation. expected_key is comparison-only and never serialized
    into a direction record.
    """
    assert support_name=="T" and root in R50_T_ROOT_WEIGHTS
    support=R25_SUPPORT_CYCLE
    forward=root_oriented_cycle(support,root)
    reverse=root_oriented_cycle(tuple(reversed(support)),root)
    assert forward!=reverse and reverse==(root,)+tuple(reversed(forward[1:]))
    assert len(operation_sources)==2
    records=[]
    for index,(directed_cycle,operation) in enumerate(zip((forward,reverse),operation_sources)):
        source_Q,source_matching,retained_odd,retained_even,borrowed_pair=operation
        # The target is independently reconstructed by applying the original
        # R49/R50 forward operation to this direction's paired old source row.
        generated=forward_outputs(source_Q,source_matching,retained_odd,retained_even,borrowed_pair)
        matching_outputs=[candidate for candidate in generated
            if not physical_target_field_diff(physical_target_json(candidate),
                                              physical_target_json(expected_key))]
        assert len(matching_outputs)==1, (index,len(matching_outputs))
        derived_key=matching_outputs[0]
        differences=physical_target_field_diff(physical_target_json(derived_key),
                                               physical_target_json(expected_key))
        assert not differences, ("R25 direction physical-target mismatch",index,differences)
        records.append({
            "direction_index":index,
            "directed_cycle":serial(directed_cycle),
            "root":root,
            "root_weight":str(R50_T_ROOT_WEIGHTS[root]),
            "operation_witness":{
                "source_Q":serial(source_Q),
                "source_matching":serial(source_matching),
                "retained_odd_cycles":serial(retained_odd),
                "retained_even_cycles":serial(retained_even),
                "borrowed_pair":serial(borrowed_pair)
            },
            "physical_target_key":physical_target_json(derived_key)
        })
    return records
pool_ledgers=[];pool_h={}
for key in sorted(pool_plus,key=repr):
    root,odds,evens,matching=key
    assert root==ROOT and odds==cycle_family(SATELLITES)
    core_support=tuple(sorted(set([root]+[v for p in matching for v in p if isinstance(v,int)])))
    assert core_support==(0,7,8,9,10)
    assert all(v not in {x for C in odds for x in C} for v in core_support)
    ev4=next(C for C in evens if len(C)==4);ev14=next(C for C in evens if len(C)==14)
    led=ledger_for_target(root,odds,(ev4,ev14),matching)
    assert led["H"]==Q(2501,6622)
    assert led["S0"]==Q(12,47) and led["SK"]==Q(3,47) and led["SW"]==Q(94357,311234)
    direction_sources=new_r25_direction_sources(root,"T",key,(
        (Qshort,M6,SATELLITES,(C14,),(c,d)),
        ((ROOT,b,a),M6,SATELLITES,(C14,),(c,d))
    ))
    assert len(direction_sources)==2
    self_test_physical_target_normalizer(key)
    for direction_record in direction_sources:
        differences=physical_target_field_diff(direction_record["physical_target_key"],
                                               physical_target_json(key))
        assert not differences, ("R25 direction physical-target mismatch", differences)
    h=sum((Q(x["root_weight"]) for x in direction_sources),Q(0))
    assert [Q(x["root_weight"]) for x in direction_sources]==[Q(1,2),Q(1,2)] and h==Q(1)
    H=led["H"];rho=max(Q(0),H+h-1)/H if H else Q(0);assert rho==1
    pool_h[key]=h
    pool_ledgers.append({"physical_target_key":physical_target_json(key),"selector_support_metadata":list(core_support),
        "H_t":str(H),"S0":str(led["S0"]),"SK":str(led["SK"]),"SW":str(led["SW"]),
        "new_R25_directed_source_rows":direction_sources,
        "new_demand_from_two_directions":str(h),"new_demand_h_t":str(h),"rho_t":str(rho),
        "post_withdrawal_load":str((1-rho)*H+h)})
assert len(pool_h)==4 and set(pool_h.values())=={Q(1)}

f_s=short_source["f_s"];P_s=pool_plus
ell_plus=sum((f_s for _ in P_s),Q(0));ell_minus=ell_plus
assert ell_plus==ell_minus==Q(1,7)
recovery_plus=set(forward_outputs(Qshort,M6,SATELLITES,(C14,),(0,8)))
recovery_minus=set(forward_outputs((ROOT,b,a),M6,SATELLITES,(C14,),(0,8)))
assert len(recovery_plus)==4 and recovery_plus==recovery_minus and pool_plus.isdisjoint(recovery_plus)
per_exit_plus=ell_plus/len(recovery_plus);per_exit_minus=ell_minus/len(recovery_minus)
assert per_exit_plus==per_exit_minus==Q(1,28)

recovery_ledgers=[]
for key in sorted(recovery_plus,key=repr):
    root,odds,evens,matching=key
    ev4=next(C for C in evens if len(C)==4);ev14=next(C for C in evens if len(C)==14)
    led=ledger_for_target(root,odds,(ev4,ev14),matching)
    Delta=per_exit_plus+per_exit_minus
    assert Delta==Q(1,14) and led["H"]+Delta<=1-led["S0"]-led["SK"]
    recovery_ledgers.append({"physical_target_key":serial(key),"H_t":str(led["H"]),
        "S0":str(led["S0"]),"SK":str(led["SK"]),"SW":str(led["SW"]),
        "forward_old_direction_increment":str(per_exit_plus),"reverse_old_direction_increment":str(per_exit_minus),
        "Delta_t":str(Delta),"final_load":str(led["H"]+Delta),
        "available_after_S0_SK":str(1-led["S0"]-led["SK"]),
        "remaining_total_slack":str(1-led["H"]-Delta)})
assert len({(x["H_t"],x["S0"],x["SK"],x["SW"],x["Delta_t"],x["final_load"]) for x in recovery_ledgers})==1

out={
 "scope":"one exact 43-vertex R52 source; exact R25 original pools and separate R52 recovery columns; no arbitrary-n selector theorem",
 "graph":{"core_vertices":list(range(12)),"ordinary_vertices":[list(x) for x in ORDINARY],
          "satellites":[list(x) for x in SATELLITES],"order":43},
 "physical_R52_recovery_target":{"key":serial(receiver_key),"root":ROOT,"C4":list(C4),
     "directed_C14":list(C14),"residual_matching":[list(x) for x in RESIDUAL_M4],
     "satellites":[list(x) for x in SATELLITES]},
 "R21_inverse_slots":{
   "short":{"formal":8,"legal":4,"K_W_qualified":4,"changed_wholly_core_block_directions":2,
     "all_qualified_source_rows_have_D_I_times_f_s_one":all(x["D_I"]*x["f_s"]==1 for x in short_rows if x["qualified"]),
     "rows":[{"block_index":x["block_index"],"block":serial(x["block"]),"direction":x["direction"],
       "Q":serial(x["Q"]),"matching":serial(x["matching"]),"legal":x["legal"],
       "r":x["main"]["r"],"J":x["main"]["J"],"D_I":x["D_I"],"K":str(x["K"]),"W":str(x["W"]),
       "beta":str(x["main"]["beta"]),"f_s":str(x["f_s"]),
       "forward_reconstructs_exact_target":receiver_key in forward_outputs(x["Q"],x["matching"],SATELLITES,(C14,),x["block"])}
       for x in short_rows]},
   "long":{"formal":28,"legal":12,"K_W_qualified":12,
     "all_qualified_source_rows_have_D_I_times_f_s_one":all(x["D_I"]*x["f_s"]==1 for x in long_rows if x["qualified"]),
     "rows":[{"block_index":x["block_index"],"block":serial(x["block"]),"direction":x["direction"],
       "Q":serial(x["Q"]),"matching":serial(x["matching"]),"legal":x["legal"],
       "r":x["main"]["r"],"J":x["main"]["J"],"D_I":x["D_I"],"K":str(x["K"]),"W":str(x["W"]),
       "beta":str(x["main"]["beta"]),"f_s":str(x["f_s"]),
       "forward_reconstructs_exact_target":receiver_key in forward_outputs(x["Q"],x["matching"],SATELLITES,(C4,),x["block"])}
       for x in long_rows]}},
 "physical_key_schema_regression":{
     "legacy_shape":"four-element array",
     "canonical_shape":"root/odd_cycles/even_cycles/matching object",
     "legal_equivalences":["cycle rotation only","matching pair order","matching endpoint order"],
     "directed_reversal_identified":False,
     "fieldwise_root_mutation_rejected":True,
     "fieldwise_odd_cycle_reversal_rejected":True,
     "fieldwise_even_cycle_reversal_rejected":True,
     "fieldwise_matching_mutation_rejected":True,
     "cycle_rotation_and_matching_order_accepted":True,
     "fieldwise_roundtrip_test":"PASS"
 },
 "R25_original_pool_ledger":{"selector_support_metadata_not_a_target_component":[0,7,8,9,10],
     "physical_pool_target_count":4,"two_new_R25_directed_source_rows":2,
     "R50_T_root_weights":{"9":"1/2","10":"1/2"},"root10_allocation_per_new_R25_direction":"1/2",
     "h_t_per_physical_pool":"1","H_t":"2501/6622","S0":"12/47","SK":"3/47","SW":"94357/311234",
     "rho_t":"1","post_withdrawal_load":"1","targets":pool_ledgers},
 "short_source_row_budget":{"Q_forward":serial(Qshort),"Q_reverse":serial((ROOT,b,a)),"M6":serial(M6),
     "D_I":28,"beta":"13/188","W":"91/47","f_s":"1/28","D_I_times_f_s":"1",
     "pool_edges_per_direction":4,"ell_s_per_direction":"1/7","recovery_exits_per_direction":4,
     "mass_per_exit_per_direction":"1/28","row_mass_after_withdrawal_and_recovery":"1"},
 "R52_recovery_column_ledger":{"physical_target_count":4,"old_short_directions_per_target":2,
     "H_t":"474889/1771770","S0":"25/47","SK":"0","SW":"16659157/83273190",
     "Delta_t":"1/14","final_load":"300722/885885","available_after_S0_SK":"22/47",
     "remaining_total_slack":"585163/885885","targets":recovery_ledgers},
 "identities":{"pool":"H_t=sum of all originally K-qualified R21 inverse weights beta_R/W_s; 1-H_t=S0+SK+SW; rho=max(0,H_t+h_t-1)/H_t; (1-rho)H_t+h_t=1",
     "recovery":"H_t=sum of all originally K-qualified C4 and C14 inverse weights beta_R/W_s; 1-H_t=S0+SK+SW; H_t+Delta_t<=1-S0-SK"},
 "limits":"Named exact source and physical target. The R25 selector support is derived metadata, not a target component. This validates the stated R52 short-source family and exact target column; it does not establish arbitrary-n selector completeness or all other short profiles."
}
print(json.dumps(out,indent=2,sort_keys=True))
