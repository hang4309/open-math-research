#!/usr/bin/env python3
"""Targeted R62 zero-root recovery splice witness for four exact source rows.
Revision checkpoint: paired core-root candidates A/B, with directed inverse receipts.

This is not a sweep of the 720 zero-root rows. It reconstructs two new
core-root receiver keys from four source Q/M signatures and audits only
their 36 inverse slots, source competition, and exact column SW.
"""
import hashlib
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
SAT = tuple(tuple(range(1000 + 5*j, 1005 + 5*j)) for j in range(4))
CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}}
SOURCE_GROUPS = (
    {"target_name":"A","source_ids":[3240,4302],"root":1,"borrowed_pair":[["o",8],["o",9]],
     "routes":{3240:(0,0,0),4302:(0,1,1)}},
    {"target_name":"B","source_ids":[3264,4806],"root":4,"borrowed_pair":[["o",6],["o",9]],
     "routes":{3264:(0,0,0),4806:(0,1,1)}},
)

class Reject(Exception): pass
def need(ok,msg):
    if not ok: raise Reject(msg)
def fr(x):
    return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x): return (isinstance(x,str),str(x))
def F(x,y):
    if x==y: return False
    ordinary=lambda z:isinstance(z,tuple) and bool(z) and z[0]=="o"
    if ordinary(x) or ordinary(y): return True
    if isinstance(x,int) and isinstance(y,int): return tuple(sorted((x,y))) in CORE_F
    return False
def pair_key(p):
    return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def matching_key(m):
    return tuple(sorted((pair_key(p) for p in m),key=lambda p:tuple(map(atom,p))))
def cycle_key(c):
    c=tuple(map(fr,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def family_key(cs):
    return tuple(sorted((cycle_key(c) for c in cs),key=repr))
def physical_key(t):
    return (fr(t["root"]),family_key(t["odd_cycles"]),family_key(t["even_cycles"]),matching_key(t["matching"]))
def source_key(q,m,e):
    return (cycle_key(q),matching_key(m),family_key(e))
def source_key_from_row(row):
    k=row["source_key"]
    return source_key(k["Q"],k["matching"],k["retained_even"])
def jsonable(x):
    if isinstance(x,tuple): return [jsonable(y) for y in x]
    if isinstance(x,list): return [jsonable(y) for y in x]
    return x
def key_json(k):
    return {"root":jsonable(k[0]),"odd_cycles":jsonable(k[1]),
            "even_cycles":jsonable(k[2]),"matching":jsonable(k[3])}
def phi(e):
    return sum((Q(len(c),2*(len(c)-1)) for c in e),Q(0))
def stats(q,m,e):
    n=len(q); A=phi(e)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in q for p in m for z in p)
    lp=da=0
    for i in range(n):
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(q[i-1],x),F(q[(i+1)%n],y)
                lp += int(a and b); da += int(not a and not b)
    D=2*lp
    need(D==4*(len(m)*n-r)+2*da,"inverse degree identity")
    beta=Q(1,4*n*A); K=max(Q(0),Q(len(m))-Q(r,n))/A; W=D*beta
    return {"D":D,"beta":beta,"K":K,"W":W,"f":beta/W if W else Q(0)}
def inverse_slots(t):
    root=fr(t["root"]); ev=tuple(tuple(map(fr,c)) for c in t["even_cycles"])
    m=tuple(tuple(map(fr,p)) for p in t["matching"]); out=[]
    for ci,R in enumerate(ev):
        other=tuple(c for j,c in enumerate(ev) if j!=ci); n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]); path=tuple(R[(j+2+k)%n] for k in range(n-2))
            legal=F(root,path[0]) and F(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)))
                mm=m+(block,); z=stats(q,mm,other)
                out.append({"Q":q,"M":mm,"E":other,"block":block,"component_index":ci,
                            "block_index":j,"direction":direction,"legal":legal,
                            "qualified":legal and z["K"]>=1 and z["W"]>=1,**z})
    return out
def build_target(source,root,mi,endpoint_order,direction,odd):
    k=source["source_key"]; q=tuple(map(fr,k["Q"]))
    m=tuple(tuple(map(fr,p)) for p in k["matching"])
    e=tuple(tuple(map(fr,c)) for c in k["retained_even"])
    need(root in q and isinstance(root,int),"selected recovery root must be a core vertex in Q")
    i=q.index(root); qr=q[i:]+q[:i]
    pair=m[mi]
    x,y=(tuple(pair),tuple(pair)[::-1])[endpoint_order]
    need(F(qr[-1],x) and F(y,qr[1]),"core-root splice endpoint attachment is not F-legal")
    need(all(isinstance(v,tuple) and v[0]=="o" for v in pair),
         "selected borrowed pair is not an all-ordinary matching pair")
    need(x not in q and y not in q and x!=y,
         "borrowed pair is not vertex-disjoint from the source Q")
    cycle=tuple(qr[1:])+(x,y)
    directed=(cycle,tuple(reversed(cycle)))[direction]
    target={"root":root,"odd_cycles":[list(c) for c in odd],
            "even_cycles":[list(c) for c in e]+[list(directed)],
            "matching":[list(p) for j,p in enumerate(m) if j!=mi]}
    return target,{"root":root,"borrowed_pair":pair,"predecessor":qr[-1],
                   "endpoint_order":[x,y],"successor":qr[1],"direction":direction,
                   "directed_even":directed}
def ledger(slots):
    H=sum((x["beta"]/x["W"] for x in slots if x["qualified"]),Q(0))
    S0=sum((x["beta"] for x in slots if not x["legal"]),Q(0))
    SK=sum((x["beta"] for x in slots if x["legal"] and not x["qualified"]),Q(0))
    SW=sum((x["beta"]*(1-1/x["W"]) for x in slots if x["qualified"]),Q(0))
    need(sum((x["beta"] for x in slots),Q(0))==1 and H+S0+SK+SW==1,
         "candidate receiver inverse-column partition")
    return H,S0,SK,SW
def reject_controls(expected_ids,expected_key,expected_directions):
    def validate_ids(ids,key):
        need(len(ids)==len(set(ids)),"duplicate candidate source-to-column assignment")
        need(set(ids)==set(expected_ids),"missing or wrong candidate source-to-column assignment")
        need(key==expected_key,"wrong complete directed receiver physical key")
    missing=False
    try: validate_ids(expected_ids[:-1],expected_key)
    except Reject as ex: need("missing or wrong" in str(ex),"missing-source negative control reason"); missing=True
    duplicate=False
    try: validate_ids(expected_ids+[expected_ids[0]],expected_key)
    except Reject as ex: need("duplicate" in str(ex),"duplicate-source negative control reason"); duplicate=True
    reversed_even=list(expected_key[2])
    reversed_even[-1]=cycle_key(tuple(reversed(reversed_even[-1])))
    mutated_key=(expected_key[0],expected_key[1],tuple(reversed_even),expected_key[3])
    wrong_key=False
    try: validate_ids(expected_ids,mutated_key)
    except Reject as ex: need("wrong complete" in str(ex),"wrong-target negative control reason"); wrong_key=True
    def validate_directions(receipts):
        for sid,slot_direction in receipts.items():
            need(slot_direction==expected_directions[sid],"candidate inverse direction mismatch")
    original={sid:expected_directions[sid] for sid in expected_ids}
    changed=dict(original); changed[expected_ids[0]]=1-changed[expected_ids[0]]
    wrong_direction=False
    try: validate_directions(changed)
    except Reject as ex: need(str(ex)=="candidate inverse direction mismatch","wrong-direction negative control reason"); wrong_direction=True
    validate_directions(original)
    need(missing and duplicate and wrong_key and wrong_direction,"candidate negative controls did not reject")
    return {"missing_source_rejected":missing,"duplicate_source_rejected":duplicate,
            "wrong_complete_directed_target_rejected":wrong_key,
            "wrong_inverse_direction_rejected":wrong_direction}
def run(path):
    raw=Path(path).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==FIXED_SHA,"fixed-point input SHA mismatch")
    d=json.loads(raw)
    source_rows={x["source_id"]:x for x in d["source_rows"]}
    by_key={}
    for row in d["source_rows"]:
        ident=source_key_from_row(row)
        need(ident not in by_key,"duplicate cyclic source key in fixed-point ledger")
        by_key[ident]=row
    pool_keys={physical_key(x["pool_key"]) for x in d["pool_keys"]}
    edge_keys={physical_key(x["receiver_key"]) for x in d["actual_recovery_edges"]}
    receiver_keys={physical_key(x["receiver_key"]) for x in d["receiver_columns"]}
    zero_ids={x["source_id"] for x in d["zero_ordinary_root_long_rows"]["rows"]}
    reports=[]; all_source_ids=[]
    for group in SOURCE_GROUPS:
        name=group["target_name"]; ids=group["source_ids"]
        targets=[]; edge_rows=[]
        for sid in ids:
            sr=source_rows[sid]
            need(sid in zero_ids,f"{sid} is not a sealed zero-ordinary-root long source")
            qcheck=tuple(map(fr,sr["source_key"]["Q"]))
            ordinary=lambda v:isinstance(v,tuple) and bool(v) and v[0]=="o"
            need(len(qcheck)==13 and not any(
                ordinary(qcheck[i]) and ordinary(qcheck[(i-1)%13]) and ordinary(qcheck[(i+1)%13])
                for i in range(13)),f"{sid} does not independently satisfy G_s=empty")
            need(sr["D_I"]==86 and Q(sr["f_s"])==Q(1,86) and
                 Q(sr["source_loss"])==Q(2,43) and sr["P_s_count"]==4,
                 f"{sid} source loss/profile mismatch")
            mi,endpoint_order,direction=group["routes"][sid]
            target,op=build_target(sr,group["root"],mi,endpoint_order,direction,SAT)
            key=physical_key(target)
            need(key not in pool_keys,"new candidate receiver is an active R25 pool")
            need(key not in edge_keys and key not in receiver_keys,
                 "candidate receiver already has stored actual incoming recovery traffic")
            targets.append((key,target)); edge_rows.append({"source_id":sid,"operation":op})
        need(targets[0][0]==targets[1][0],"paired sources do not share one full physical receiver key")
        key,target=targets[0]
        slots=inverse_slots(target)
        need(len(slots)==36,"candidate receiver must have 36 formal inverse slots")
        H,S0,SK,SW=ledger(slots)
        matching=[]
        for slot in slots:
            if not slot["qualified"]: continue
            row=by_key.get(source_key(slot["Q"],slot["M"],slot["E"]))
            if row is not None: matching.append((slot,row))
        matched_ids=sorted(row["source_id"] for _,row in matching)
        need(matched_ids==sorted(ids),"target inverse slots do not identify exactly the intended source pair")
        expected_directions={sid:group["routes"][sid][2] for sid in ids}
        for slot,row in matching:
            need(slot["direction"]==expected_directions[row["source_id"]],
                 "candidate inverse direction does not match the chosen directed output")
            need(pair_key(slot["block"])==pair_key(group["borrowed_pair"]),
                 "candidate inverse block does not restore the selected borrowed pair")
            need(slot["D"]==row["D_I"] and slot["K"]==Q(row["K"]) and
                 slot["W"]==Q(row["W"]) and slot["beta"]==Q(row["beta"]) and
                 slot["f"]==Q(row["f_s"]),
                 "candidate inverse slot exact source metrics mismatch")
        demand=sum((Q(source_rows[sid]["source_loss"]) for sid in ids),Q(0))
        need(demand==Q(4,43) and demand<SW,"paired source demand exceeds candidate receiver SW")
        margin=SW-demand
        neg=reject_controls(sorted(ids),key,expected_directions)
        reports.append({"target_name":name,"source_ids":ids,"receiver_key":key_json(key),
            "source_operations":[{"source_id":x["source_id"],"root":x["operation"]["root"],
              "predecessor":jsonable(x["operation"]["predecessor"]),
              "borrowed_pair":jsonable(x["operation"]["borrowed_pair"]),
              "endpoint_order":jsonable(x["operation"]["endpoint_order"]),
              "successor":jsonable(x["operation"]["successor"]),
              "direction":x["operation"]["direction"]} for x in edge_rows],
            "source_losses":[{"source_id":sid,"ell":str(Q(source_rows[sid]["source_loss"])),
                              "pi_to_this_target":"1","restore_weight":str(Q(source_rows[sid]["source_loss"])),
                              "source_residual_after_single_edge":"0"} for sid in ids],
            "inverse_slot_matches":[{"source_id":row["source_id"],"component_index":slot["component_index"],
              "block_index":slot["block_index"],"direction":slot["direction"],
              "borrowed_block":jsonable(slot["block"]),"D_I":slot["D"],"K":str(slot["K"]),
              "W":str(slot["W"]),"beta":str(slot["beta"]),"f_st":str(slot["f"])}
              for slot,row in matching],
            "formal_inverse_slots":len(slots),"qualified_inverse_slots":sum(x["qualified"] for x in slots),
            "column":{"H":str(H),"S0":str(S0),"SK":str(SK),"SW":str(SW),
                      "existing_actual_Delta":"0","candidate_incoming_demand":str(demand),
                      "remaining_SW_after_pair":str(margin)},
            "not_in_any_pool":True,"no_existing_actual_incoming_edge":True,
            "negative_controls":neg})
        all_source_ids.extend(ids)
    need(len(all_source_ids)==4 and len(set(all_source_ids))==4,"candidate source groups overlap")
    need(reports[0]["receiver_key"]!=reports[1]["receiver_key"],"the two candidate receiver keys collide")
    return {"fixed_point_sha256":FIXED_SHA,
            "scope":"two explicit paired core-root receiver columns for four zero-root sources; not a 720-row closure",
            "structural_lemma":"If a source matching contains an all-ordinary pair, then in this F graph both endpoint attachment patterns are F-legal at every Q root, including core roots. This removes the G_s=empty obstruction for that pair, but column competition must still be checked per full receiver key.",
            "candidate_groups":reports,
            "global_open":"The remaining 716 zero-root sources, all their candidate-column competition, 21,600 receiver SW values, total 1440/43 recovery, and arbitrary-n theorem remain OPEN."}
def main(inp,out):
    result=run(inp)
    Path(out).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("usage: audit_r62_zero_root_core_splice.py fixed-point.json report.json")
    try: main(*sys.argv[1:])
    except Reject as ex:
        print("R62_ZERO_ROOT_CORE_SPLICE_REJECT: "+str(ex),file=sys.stderr)
        sys.exit(1)
