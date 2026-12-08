#!/usr/bin/env python3
"""Independent R62 first-tight-column verifier; deliberately imports no project code."""
import hashlib, json, sys
from fractions import Fraction as Q
from collections import Counter

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
PROJECTION_SHA = "774838b5e4188104cedfb20aa2dd0b99f8b64c35ca086f5db2ac2e4e99f231e6"
REPAIR_SHA = "73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02"
BACK_SHA = "75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d"
TARGET_SHA = "cad980879c2ff05860bfc26b906dfb2593224602ac349ceae0fc2a0c6b96297a"
CORE_F = {tuple(sorted(e)) for e in {(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER = {v:j for j,c in enumerate(SAT) for v in c}
SAT_F = {tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES = {(0,c[0]) for c in SAT}

def reject(reason):
    raise SystemExit("FIRST_TIGHT_REJECT: " + str(reason))

def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def load(path):
    with open(path,encoding="utf-8") as f:return json.load(f)

def fr(x): return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x): return (isinstance(x,str),str(x))
def adjacent(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER:return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=="o":return isinstance(x,int) and 0<=x<12
    return False

def edge_pair(p):return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def matching_key(m):return tuple(sorted((edge_pair(p) for p in m),key=repr))
def rotate_only(c):
    c=tuple(map(fr,c))
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def cycle_family(cs):return tuple(sorted((rotate_only(c) for c in cs),key=repr))
def physical_key(t):return (fr(t["root"]),cycle_family(t["odd_cycles"]),cycle_family(t["even_cycles"]),matching_key(t["matching"]))
def source_key(odd,m,e):return (cycle_family(odd),matching_key(m),cycle_family(e))
def serial(x):return [serial(y) for y in x] if isinstance(x,tuple) else x
def key_object(k):
    return {"root":serial(k[0]),"odd_cycles":[serial(c) for c in k[1]],"even_cycles":[serial(c) for c in k[2]],"matching":[serial(p) for p in k[3]]}
def canonical_key_json(k):return json.dumps(key_object(k),sort_keys=True,separators=(",",":"),ensure_ascii=False)
def json_vertex(v):return serial(fr(v))

def forward(odd,ci,pos,M,E,pair):
    C=tuple(odd[ci]);rooted=C[pos:]+C[:pos];path=rooted[1:];out=[]
    for order,(a,b) in enumerate((tuple(pair),tuple(pair)[::-1])):
        if adjacent(path[-1],a) and adjacent(b,path[0]):
            cycle=tuple(path)+(a,b)
            for direction,directed in enumerate((cycle,tuple(reversed(cycle)))):
                target={"root":rooted[0],"odd_cycles":[list(c) for j,c in enumerate(odd) if j!=ci],
                        "even_cycles":[list(c) for c in E]+[list(directed)],
                        "matching":[list(z) for z in M if edge_pair(z)!=edge_pair(pair)]}
                out.append((physical_key(target),target,{"cycle_index":ci,"root_position":pos,"root":rooted[0],
                    "matching_index":next(j for j,z in enumerate(M) if edge_pair(z)==edge_pair(pair)),
                    "borrowed_pair":pair,"endpoint_order":order,"directed_output":direction,"directed_even":directed}))
    return out

def phi(E):return sum((Q(len(c),2*(len(c)-1)) for c in E),Q(0))
def metrics(odd,M,E):
    K=W=Q(0);channels=[];m=len(M);P=phi(E)
    for C in odd:
        L=len(C);r=sum(not adjacent(v,z) for v in C for p in M for z in p)
        A=P+Q(L+1,2*L);Ki=max(Q(0),Q(m)-Q(r,L))/A;degree=0
        ci=odd.index(C)
        for pos in range(L):
            for pair in M:degree+=len(forward(odd,ci,pos,M,E,pair))
        beta=Q(1,4*L*A);Wi=degree*beta;K+=Ki;W+=Wi
        channels.append({"length":L,"r":r,"A":A,"K":Ki,"degree":degree,"beta":beta,"W":Wi})
    return K,W,channels

def inverse_slots(target):
    root=fr(target["root"]);EV=tuple(tuple(map(fr,c)) for c in target["even_cycles"])
    M=tuple(tuple(map(fr,p)) for p in target["matching"]);O=tuple(tuple(map(fr,c)) for c in target["odd_cycles"])
    out=[]
    for ci,R in enumerate(EV):
        E=tuple(c for j,c in enumerate(EV) if j!=ci);L=len(R)
        for j in range(L):
            block=(R[j],R[(j+1)%L]);path=tuple(R[(j+2+k)%L] for k in range(L-2))
            legal=adjacent(root,path[0]) and adjacent(root,path[-1])
            for direction in (0,1):
                Qcycle=(root,)+(path if direction==0 else tuple(reversed(path)))
                M0=M+(block,);O0=(Qcycle,)+O;sid=source_key(O0,M0,E)
                K,W,channels=metrics(O0,M0,E);beta=channels[0]["beta"]
                selected=legal and K>=1 and W>=1
                out.append({"component":ci,"length":L,"edge_index":j,"direction":direction,"block":block,
                    "even_cycle":R,"Q":Qcycle,"M":M0,"E":E,"odd_cycles":O0,"source":sid,
                    "legal":legal,"K":K,"W":W,"beta":beta,"f":beta/W if selected else Q(0),"selected":selected})
    return out

def compare(actual,expected,reason):
    if actual!=expected:reject(reason)
def qtext(x):return str(x.numerator)+"/"+str(x.denominator)

def source_data(row):
    s=row["source_key"];q=tuple(map(fr,s["Q"]));M=tuple(tuple(map(fr,p)) for p in s["matching"]);E=tuple(tuple(map(fr,c)) for c in s["retained_even"]);odd=(q,)+SAT
    fwd=[]
    for ci,C in enumerate(odd):
        for pos in range(len(C)):
            for pair in M:fwd.extend(forward(odd,ci,pos,M,E,pair))
    return row,s,q,M,E,odd,fwd

def check_source(certrow,computed,active):
    row,ss,q,M,E,odd,fwd,pool_hits,exits,hit=computed
    sid=row["source_id"]
    compare(certrow.get("source_id"),sid,"source row ID mismatch")
    compare(certrow.get("Q"),json_vertex(q),"complete source Q mismatch")
    compare(certrow.get("matching"),json_vertex(M),"complete source matching mismatch")
    compare(certrow.get("retained_even"),json_vertex(E),"retained even source mismatch")
    K,W,ch=metrics(odd,M,E);f=ch[0]["beta"]/W
    compare(certrow.get("K"),str(K),"source K mismatch");compare(certrow.get("W"),str(W),"source W mismatch")
    compare(certrow.get("f_s"),str(f),"source f_s mismatch")
    compare(certrow.get("loss"),str(Q(row["source_loss"])),"source withdrawal mismatch")
    poolids=sorted(active[x[0]]["pool_id"] for x in pool_hits)
    compare(certrow.get("P_s_pool_ids"),poolids,"source P_s pool identity mismatch")
    compare(certrow.get("rho_each"),"1","source pool rho claim mismatch")
    for p in pool_hits:
        if Q(active[p[0]]["h_t"])!=1 or Q(active[p[0]]["rho_t"])!=1:reject("source pool is not fully occupied")
    compare(certrow.get("forward_outputs"),len(fwd),"source forward output count mismatch")
    compare(certrow.get("distinct_outputs"),len({x[0] for x in fwd}),"source physical output uniqueness mismatch")
    compare(certrow.get("pool_hits"),len(pool_hits),"source pool-hit count mismatch")
    compare(certrow.get("external_exits"),len(exits),"source external exit count mismatch")
    compare(certrow.get("target_hits"),1,"source target-hit count mismatch")
    op=hit[2];saved=certrow.get("operation",{})
    for k in ("root_position","cycle_index","matching_index","endpoint_order","directed_output"):
        compare(saved.get(k),op[k],"source forward operation mismatch: "+k)
    compare(saved.get("root"),json_vertex(op["root"]),"source operation root mismatch")
    compare(saved.get("borrowed_pair"),json_vertex(op["borrowed_pair"]),"source borrowed pair mismatch")
    compare(saved.get("directed_even"),json_vertex(op["directed_even"]),"source directed orientation mismatch")
    compare(certrow.get("per_exit_increment"),str(Q(row["source_loss"])/len(exits)),"source per-exit increment mismatch")
    return {"source_id":sid,"Q":json_vertex(q),"matching":json_vertex(M),"retained_even":json_vertex(E),
            "K":str(K),"W":str(W),"f_s":str(f),"loss":str(Q(row["source_loss"])),"P_s_pool_ids":poolids,
            "forward_outputs":len(fwd),"distinct_outputs":len({x[0] for x in fwd}),"pool_hits":len(pool_hits),
            "external_exits":len(exits),"target_hits":1,"operation":{
                "root_position":op["root_position"],"cycle_index":op["cycle_index"],"root":json_vertex(op["root"]),
                "matching_index":op["matching_index"],"borrowed_pair":json_vertex(op["borrowed_pair"]),
                "endpoint_order":op["endpoint_order"],"directed_output":op["directed_output"],
                "directed_even":json_vertex(op["directed_even"])}}

def verify(fixed_path,projection_path,repair_path,back_path,certificate_path,output_path):
    for path,expected,label in ((fixed_path,FIXED_SHA,"fixed point"),(projection_path,PROJECTION_SHA,"R21 projection"),
                                (repair_path,REPAIR_SHA,"R21 repair"),(back_path,BACK_SHA,"sealed 76/77 intersection")):
        if sha(path)!=expected:reject(label+" input SHA mismatch")
    fixed=load(fixed_path);projection=load(projection_path);repair=load(repair_path);backward=load(back_path);cert=load(certificate_path)
    if projection.get("schema")!="r62-zero-root-r21-projection-v1" or projection.get("source",{}).get("source_id")!=3240:
        reject("accepted R21 projection identity")
    if repair.get("provenance",{}).get("fixed_point_sha256")!=FIXED_SHA or repair.get("provenance",{}).get("projection_sha256")!=PROJECTION_SHA or repair.get("provenance",{}).get("source_id")!=3240:
        reject("accepted R21 repair provenance")
    if fixed["zero_ordinary_root_long_rows"]["count"]!=720:reject("sealed source universe count")
    sealed=fixed["zero_ordinary_root_long_rows"]["rows"];source_map={}
    for row in sealed:
        s=row["source_key"];q=tuple(map(fr,s["Q"]));M=tuple(tuple(map(fr,p)) for p in s["matching"]);E=tuple(tuple(map(fr,c)) for c in s["retained_even"])
        k=source_key((q,)+SAT,M,E)
        if k in source_map:reject("duplicate complete sealed source key")
        source_map[k]=row["source_id"]
    if len(source_map)!=720:reject("complete sealed source-key map cardinality")
    active={physical_key(p["pool_key"]):p for p in fixed["pool_keys"]}
    if len(active)!=1440:reject("active pool universe cardinality")
    def full_source(sid):
        row,s,q,M,E,odd,fwd=source_data(next(z for z in sealed if z["source_id"]==sid))
        if len(fwd)!=86 or len({x[0] for x in fwd})!=86:reject("source forward output cardinality/uniqueness")
        pool_hits=[x for x in fwd if x[0] in active];exits=[x for x in fwd if x[0] not in active]
        if len(pool_hits)!=4 or len(exits)!=82:reject("source pool/external exit partition")
        return row,s,q,M,E,odd,fwd,pool_hits,exits
    src={sid:full_source(sid) for sid in (3240,3264,4302,4806)}
    for sid,entry in src.items():
        row,s,q,M,E,odd,fwd,pool_hits,exits=entry;K,W,ch=metrics(odd,M,E)
        if (K,W,ch[0]["beta"]/W)!=(Q(51,47),Q(129,94),Q(1,86)) or Q(row["source_loss"])!=Q(2,43):
            reject("four-source exact row profile")
        for p in pool_hits:
            if Q(active[p[0]]["h_t"])!=1 or Q(active[p[0]]["rho_t"])!=1:reject("four-source pool occupancy")
    if {x[0] for x in src[3264][8]}!={x[0] for x in src[4806][8]}:reject("3264/4806 exit-set identity")
    if {x[0] for x in src[3240][8]}!={x[0] for x in src[4302][8]}:reject("3240/4302 exit-set identity")
    shared={x[0] for x in src[3264][8]} & {x[0] for x in src[3240][8]}
    if len(shared)!=2:reject("cross-pair shared receiver key count")
    shared_receivers={physical_key(r["target_key"]):r["receiver_index"] for r in backward["receiver_columns"]}
    if {shared_receivers[k] for k in shared if k in shared_receivers}!={76,77}:reject("shared receiver key provenance mismatch")
    candidates=[x for x in src[3264][8] if x[0] not in shared]
    if len(candidates)!=80 or len({x[0] for x in candidates})!=80:reject("80-key receiver candidate universe")
    rows=[]
    for target,tjson,op in candidates:
        slots=inverse_slots(tjson)
        if len(slots)!=36:reject("candidate formal inverse slot count")
        B=sum((z["beta"] for z in slots),Q(0))
        if B>1:reject("candidate beta mass bound")
        S0=(1-B)+sum((z["beta"] for z in slots if not z["legal"]),Q(0))
        SK=sum((z["beta"] for z in slots if z["legal"] and not z["selected"]),Q(0))
        SW=sum((z["beta"]*(1-1/z["W"]) for z in slots if z["legal"] and z["selected"]),Q(0))
        H=sum((z["f"] for z in slots if z["legal"] and z["selected"]),Q(0))
        if H+S0+SK+SW!=1:reject("candidate column conservation identity")
        hits=sorted({source_map[z["source"]] for z in slots if z["source"] in source_map})
        legal_hits=sorted({source_map[z["source"]] for z in slots if z["legal"] and z["selected"] and z["source"] in source_map})
        rows.append({"key":target,"target":tjson,"slots":slots,"H":H,"S0":S0,"SK":SK,"SW":SW,
                     "all_720_hits":hits,"selected_legal_hits":legal_hits})
    minSW=min(r["SW"] for r in rows);mins=[r for r in rows if r["SW"]==minSW]
    selected=min(mins,key=lambda r:canonical_key_json(r["key"]))
    keysha=hashlib.sha256(canonical_key_json(selected["key"]).encode()).hexdigest()
    if keysha!=TARGET_SHA:reject("selected minimum physical key SHA mismatch")
    allhits=selected["all_720_hits"];legalhits=selected["selected_legal_hits"]
    if allhits!=[3264,4806] or legalhits!=[3264,4806]:reject("sealed source intersection mismatch")
    rc=cert.get("receiver",{});scan=cert.get("candidate_scan",{})
    compare(scan.get("source_pair"),[3264,4806],"candidate source pair mismatch")
    compare(scan.get("identical_exit_sets"),True,"candidate source exit identity mismatch")
    compare(scan.get("exit_count_each"),82,"candidate source exit count mismatch")
    compare(scan.get("other_pair"),[3240,4302],"shared pair provenance mismatch")
    compare(scan.get("shared_receivers"),[76,77],"shared receiver IDs mismatch")
    compare(scan.get("unique_columns"),80,"candidate unique column count mismatch")
    compare(scan.get("min_SW"),str(minSW),"minimum S_W claim mismatch")
    compare(scan.get("min_count"),len(mins),"minimum tie count mismatch")
    compare(scan.get("tie_break"),"lexicographically first canonical JSON serialization of the normalized physical key","minimum tie-break rule mismatch")
    slot_dist=Counter(str(sum(z["legal"] and z["selected"] for z in r["slots"])) for r in rows)
    intersection_dist=Counter(",".join(map(str,r["selected_legal_hits"])) for r in rows)
    compare(scan.get("selected_slot_count_distribution"),dict(slot_dist),"80-column selected-slot distribution mismatch")
    compare(scan.get("sealed_source_intersection_distribution"),dict(intersection_dist),"80-column source-intersection distribution mismatch")
    compare(rc.get("physical_key_sha256"),keysha,"selected physical key SHA mismatch")
    compare(rc.get("target",{}).get("root"),3,"selected physical key mismatch")
    compare(physical_key(rc.get("target",{})),selected["key"],"selected physical key mismatch")
    compare(rc.get("formal_inverse_slots"),36,"inverse slot count mismatch")
    compare(rc.get("endpoint_legal_slots"),sum(z["legal"] for z in selected["slots"]),"endpoint-legal slot count mismatch")
    compare(rc.get("selected_legal_slots"),sum(z["legal"] and z["selected"] for z in selected["slots"]),"selected slot count mismatch")
    claimed=rc.get("inverse_slots")
    if not isinstance(claimed,list) or len(claimed)!=36:reject("inverse slot count mismatch")
    def expected_slot(z):
        return {"c":z["component"],"l":z["length"],"j":z["edge_index"],"d":z["direction"],
                "b":json_vertex(z["block"]),"legal":z["legal"],"K":str(z["K"]),"W":str(z["W"]),
                "beta":qtext(z["beta"]),"sel":z["selected"],"f":qtext(z["f"]),"sid":source_map.get(z["source"])}
    for i,(got,z) in enumerate(zip(claimed,selected["slots"])):
        exp=expected_slot(z)
        if got.get("c")!=exp["c"] or got.get("l")!=exp["l"] or got.get("j")!=exp["j"] or got.get("b")!=exp["b"] or got.get("d")!=exp["d"]:
            reject("inverse slot identity mismatch at index "+str(i))
        for field in ("legal","K","W","beta","sel","f","sid"):
            if got.get(field)!=exp[field]:reject("inverse slot metric/source mismatch: "+field)
    compare(rc.get("exact_sealed_720_intersection"),allhits,"sealed source intersection mismatch")
    for field,value in (("H",str(selected["H"])),("S0",str(selected["S0"])),("SK",str(selected["SK"])),("SW",str(selected["SW"]))):
        compare(rc.get(field),value,"column component mismatch: "+field)
    old=Q(0);incoming=0
    for edge in fixed["actual_recovery_edges"]:
        if physical_key(edge["receiver_key"])==selected["key"]:
            old+=Q(edge["per_exit_restore"]);incoming+=1
    compare(rc.get("old_Delta"),str(old),"old Delta mismatch")
    compare(rc.get("old_incoming_edges"),incoming,"old incoming edge count mismatch")
    source_reports=[]
    for sid in (3264,4806):
        row,s,q,M,E,odd,fwd,pool_hits,exits=src[sid];hits=[x for x in fwd if x[0]==selected["key"]]
        if len(hits)!=1:reject("source forward target hit multiplicity")
        K,W,ch=metrics(odd,M,E)
        if (K,W,ch[0]["beta"]/W)!=(Q(51,47),Q(129,94),Q(1,86)):reject("source exact K/W/f profile")
        source_reports.append(check_source(next((x for x in cert["sources"] if x["source_id"]==sid),{}),src[sid]+(hits[0],),active))
    total=sum((Q(x["loss"])/82 for x in source_reports),Q(0))
    compare(rc.get("known_R50_increment"),str(total),"known R50 increment mismatch")
    remaining=selected["SW"]-total;component_remaining=1-selected["H"]-old-total
    compare(rc.get("remaining_SW_after_known_increment"),str(remaining),"remaining S_W mismatch")
    compare(rc.get("component_remaining_after_known_increment"),str(component_remaining),"component remainder mismatch")
    if total!=Q(2,1763) or remaining!=Q(3097,19270) or component_remaining!=Q(118,205):reject("exact known source capacity arithmetic")
    c4=next(c for c in selected["key"][2] if len(c)==4);c4_core=sum(isinstance(v,int) and 0<=v<12 for v in c4)
    long_lengths=[len(c) for c in selected["key"][2] if len(c)>4];e=max(long_lengths) if long_lengths else 0
    root=selected["key"][0];root_ordinary=isinstance(root,tuple) and root and root[0]=="o"
    compare(rc.get("R52_short",{}).get("required_core_C4_endpoints"),2,"R52 short theorem threshold mismatch")
    compare(rc.get("R52_short",{}).get("actual_core_C4_endpoints"),c4_core,"R52 short geometry mismatch")
    compare(rc.get("R52_short",{}).get("applicable"),False,"R52 short applicability mismatch")
    compare(rc.get("R52_long",{}).get("requires_ordinary_root"),True,"R52 long root theorem condition mismatch")
    compare(rc.get("R52_long",{}).get("requires_e_at_least"),30,"R52 long theorem length threshold mismatch")
    compare(rc.get("R52_long",{}).get("actual_root_is_ordinary"),bool(root_ordinary),"R52 long root classification mismatch")
    compare(rc.get("R52_long",{}).get("actual_e"),e,"R52 long cycle length mismatch")
    compare(rc.get("R52_long",{}).get("applicable"),False,"R52 long applicability mismatch")
    compare(rc.get("R52_long",{}).get("certified_upper"),"NOT_ESTABLISHED","R52 upper scope mismatch")
    if cert.get("limitations",{}).get("unknown_external_families_remain_open") is not True:reject("unknown external families must remain open")
    compare(cert.get("limitations",{}).get("lean_4_36_0_run"),False,"Lean status mismatch")
    compare(cert.get("limitations",{}).get("arbitrary_n_conjecture"),"OPEN","conjecture status mismatch")
    report={"schema":"r62-first-tight-column-independent-report-v1","input_sha256":{"fixed_point":FIXED_SHA,"r21_projection":PROJECTION_SHA,"r21_repair":REPAIR_SHA,"backward_receipt":BACK_SHA},
      "candidate_scan":{"candidate_columns":80,"source_3264_4806_exit_count":82,"source_3240_4302_exit_count":82,
        "cross_pair_shared_keys":2,"minimum_SW":str(minSW),"minimum_count":len(mins),"selected_tie_break":"canonical JSON of normalized physical key",
        "selected_slot_distribution":dict(slot_dist),"source_intersection_distribution":dict(intersection_dist)},
      "selected_receiver":{"physical_key_sha256":keysha,"physical_key":key_object(selected["key"]),
        "formal_slots":36,"endpoint_legal_slots":sum(z["legal"] for z in selected["slots"]),
        "selected_legal_slots":sum(z["legal"] and z["selected"] for z in selected["slots"]),
        "all_720_source_intersection":allhits,"H":str(selected["H"]),"S0":str(selected["S0"]),"SK":str(selected["SK"]),"SW":str(selected["SW"]),
        "old_Delta":str(old),"old_incoming":incoming,"known_source_increment":str(total),
        "remaining_SW_conditioned_on_two_sources":str(remaining),"component_remaining_conditioned_on_two_sources":str(component_remaining),
        "R52_short_applicable":False,"R52_long_applicable":False,"R52_upper":"NOT_ESTABLISHED"},
      "source_rows":source_reports,
      "selected_inverse_slots":[{"component":z["component"],"length":z["length"],"edge_index":z["edge_index"],"direction":z["direction"],
        "block":json_vertex(z["block"]),"even_cycle":json_vertex(z["even_cycle"]),"complete_source_key":{
          "odd_cycles":[json_vertex(c) for c in z["odd_cycles"]],"matching":json_vertex(z["M"]),"retained_even":[json_vertex(c) for c in z["E"]]},
        "endpoint_legal":z["legal"],"K":str(z["K"]),"W":str(z["W"]),"beta":str(z["beta"]),
        "selected_R21_source":z["selected"],"f_st":str(z["f"]),"sealed_source_id":source_map.get(z["source"])} for z in selected["slots"]],
      "all_80_columns":[{"physical_key_sha256":hashlib.sha256(canonical_key_json(r["key"]).encode()).hexdigest(),
        "physical_key":key_object(r["key"]),"H":str(r["H"]),"S0":str(r["S0"]),"SK":str(r["SK"]),"SW":str(r["SW"]),
        "selected_slot_count":sum(z["legal"] and z["selected"] for z in r["slots"]),
        "all_720_source_intersection":r["all_720_hits"]} for r in rows]}
    with open(output_path,"w",encoding="utf-8") as f:json.dump(report,f,sort_keys=True,separators=(",",":"));f.write("\n")
    print("FIRST_TIGHT_ACCEPT",json.dumps({"candidate_columns":80,"minimum_SW":str(minSW),"minimum_count":len(mins),
      "selected_key_sha256":keysha,"formal_slots":36,"legal_slots":sum(z["legal"] for z in selected["slots"]),
      "selected_slots":sum(z["legal"] and z["selected"] for z in selected["slots"]),"source_intersection":allhits,
      "known_increment":str(total),"remaining_SW":str(remaining),"component_remaining":str(component_remaining)},sort_keys=True))
    return 0

if __name__=="__main__":
    if len(sys.argv)!=7:reject("usage: verifier fixedpoint.json r21-projection.json r21-repair.json backward.json certificate.json output.json")
    try:sys.exit(verify(*sys.argv[1:]))
    except SystemExit:raise
    except Exception as exc:reject(type(exc).__name__+": "+str(exc))
