#!/usr/bin/env python3
"""Targeted R62 audit of one m4/c4 max-h-sum=4/3 candidate group."""
from fractions import Fraction as Q
from collections import Counter
import json

CORE=tuple(range(12))
F_EDGES={(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}
F_EDGES={tuple(sorted(e)) for e in F_EDGES}
def F(a,b):
    if a==b:return False
    if isinstance(a,int) and isinstance(b,int):return tuple(sorted((a,b))) in F_EDGES
    return True
def atom_key(x):return (isinstance(x,str),str(x))
def pair_key(p):return tuple(sorted(p,key=atom_key))
def matching_key(ps):return tuple(sorted((pair_key(p) for p in ps),key=lambda p:tuple(atom_key(x) for x in p)))
def canon_directed(c):
    c=tuple(c)
    return min([c[i:]+c[:i] for i in range(len(c))],key=lambda z:tuple(map(str,z)))
def row_stats(cycle,matching,A):
    n=len(cycle);m=len(matching)
    r=sum(not F(v,z) for v in cycle for pair in matching for z in pair)
    J=0
    for i in range(n):
        a,b=cycle[i-1],cycle[(i+1)%n]
        for u,v in matching:
            J+=int(not F(a,u) and not F(b,v))
            J+=int(not F(a,v) and not F(b,u))
    DI=4*(m*n-r)+2*J
    return r,J,DI,(Q(m)-Q(r,n))/A,Q(DI,4*n)/A
def build_c14(source,rootv,pair,direction):
    i=source.index(rootv);path=source[i+1:]+source[:i]
    c=tuple(path)+tuple(pair)
    return tuple(reversed(c)) if direction else c
def short_slots(rootv,C4,residual,A,w4):
    out=[]
    for i in range(4):
        B=(C4[i],C4[(i+1)%4]);path=tuple(C4[(i+2+j)%4] for j in range(2))
        for ori in (0,1):
            cycle=(rootv,)+(path if ori==0 else tuple(reversed(path)))
            M=tuple(residual)+(B,)
            r,J,DI,K,W=row_stats(cycle,M,A)
            legal=F(rootv,path[0]) and F(rootv,path[-1]);q=legal and K>=1 and W>=1
            out.append({"block_index":i,"borrowed_block":list(map(str,B)),"orientation":ori,
              "root_endpoint_legal":legal,"r":r,"J":J,"D_I":DI,"K":str(K),
              "complete_W":str(W),"qualified":q,"inverse_weight":str(w4/W) if q else "0"})
    return out
def long_slots(rootv,C14,residual,A,w14):
    out=[]
    for i in range(14):
        B=(C14[i],C14[(i+1)%14]);path=tuple(C14[(i+2+j)%14] for j in range(12))
        for ori in (0,1):
            cycle=(rootv,)+(path if ori==0 else tuple(reversed(path)))
            M=tuple(residual)+(B,)
            r,J,DI,K,W=row_stats(cycle,M,A)
            legal=F(rootv,path[0]) and F(rootv,path[-1]);q=legal and K>=1 and W>=1
            out.append({"block_index":i,"borrowed_block":list(map(str,B)),"orientation":ori,
              "root_endpoint_legal":legal,"r":r,"J":J,"D_I":DI,"K":str(K),
              "complete_W":str(W),"qualified":q,"inverse_weight":str(w14/W) if q else "0"})
    return out
def physical_exits(source,M):
    out=[]
    for j,rootv in enumerate(source):
        if not (isinstance(rootv,tuple) and rootv[0]=="o"):continue
        prev,nxt=source[j-1],source[(j+1)%len(source)]
        for pair in M:
            a,b=pair
            for d,e in ((a,b),(b,a)):
                if F(prev,d) and F(nxt,e):
                    for direction in (0,1):out.append((rootv,pair,(prev,d,nxt,e),direction))
    assert len(out)==len(set(out))
    return out
def receiver_target(source,ex,M):
    rootv,pair,pattern,direction=ex;d,e=pattern[1],pattern[3]
    i=source.index(rootv);path=source[i+1:]+source[:i]
    c=tuple(path)+(d,e)
    if direction:c=tuple(reversed(c))
    residual=tuple(p for p in M if pair_key(p)!=pair_key(pair))
    return rootv,canon_directed(c),matching_key(residual)

A=Q(47,39);w14=Q(3,188);w4=Q(13,188);beta=Q(3,188)
S=(2,5,6,11);M=matching_key(((0,1),(9,10),(3,4),(7,8)))
order=(2,5,6,11);gaps=(1,0,0,8)
q=(2,("o",0,0),5,6,11)+tuple(("o",3,j) for j in range(8))
qrev=tuple(reversed(q));C4=("c0","c1","c2","c3")
cands=[
 {"support":"C7_78","root":2,"B":pair_key((9,10)),"h":Q(2,3)},
 {"support":"C7_9t","root":2,"B":pair_key((7,8)),"h":Q(2,3)}
]
assert len(q)==13 and sum(x["h"] for x in cands)==Q(4,3)
sr,sj,sdi,sk,sw=row_stats(q,M,A)
assert (sr,sj,sdi,sk,sw)==(22,7,134,Q(90,47),Q(201,94))
f=beta/sw
assert f==Q(1,134)

pool_sources={}
for oldori,source in ((0,q),(1,qrev)):
 for ci,cand in enumerate(cands):
    rootv=cand["root"];B=cand["B"];i=source.index(rootv)
    prev,nxt=source[i-1],source[(i+1)%len(source)]
    for left,right in (tuple(B),tuple(reversed(B))):
      if F(prev,left) and F(nxt,right):
       for direction in (0,1):
        C14=build_c14(source,rootv,(left,right),direction)
        residual=tuple(p for p in M if pair_key(p)!=pair_key(B))
        key=(rootv,canon_directed(C14),matching_key(residual))
        pool_sources.setdefault(key,[]).append({"old_orientation":oldori,"candidate_index":ci,
          "support":cand["support"],"h":str(cand["h"]),"inverse_slot_direction":direction,
          "attachment_pattern":list(map(str,(prev,left,nxt,right)))})
assert len(pool_sources)==8
assert all(len(v)==2 for v in pool_sources.values())
assert all(sorted(x["old_orientation"] for x in v)==[0,1] for v in pool_sources.values())
assert all(len({x["candidate_index"] for x in v})==1 for v in pool_sources.values())
assert all(sorted(x["inverse_slot_direction"] for x in v)==[0,1] for v in pool_sources.values())

pool_records=[]
for key,owners in sorted(pool_sources.items(),key=lambda kv:str(kv[0][1])):
 rootv,C14,reskey=key;residual=tuple(tuple(p) for p in reskey)
 ss=short_slots(rootv,C4,residual,A,w4);qss=[x for x in ss if x["qualified"]]
 Cp=sum((w4/Q(x["complete_W"]) for x in qss),Q(0))
 ls=long_slots(rootv,C14,residual,A,w14);qls=[x for x in ls if x["qualified"]]
 Lt=sum((w14/Q(x["complete_W"]) for x in qls),Q(0));Ht=Cp+Lt;ht=Q(2,3)
 rho=max(Q(0),Ht+ht-1)/Ht if Ht else Q(0)
 b=len({x["block_index"] for x in ls if x["root_endpoint_legal"]})
 S0=2*(14-b)*w14;SK=(2*b-len(qls))*w14
 SW=(Q(26,47)-Cp)+sum((w14*(1-Q(x["complete_W"])**-1) for x in qls),Q(0))
 assert len(ss)==8 and len(ls)==28 and len(qss)==8 and len(qls)==12
 assert S0+SK+SW==1-Ht and (1-rho)*Ht+ht==1
 pool_records.append({"root":str(rootv),"directed_C14":list(map(str,C14)),
  "residual_matching":[list(map(str,p)) for p in residual],"source_slot_owners":owners,
  "short_inverse_slots":ss,"long_inverse_slots":ls,"C_p":str(Cp),
  "qualified_long_slots":len(qls),"L_t":str(Lt),"H_t":str(Ht),"h_t":str(ht),"rho_t":str(rho),
  "S0":str(S0),"SK":str(SK),"SW":str(SW),"post_withdrawal_load":"1"})
assert len(pool_records)==8
sumrho=sum((Q(x["rho_t"]) for x in pool_records),Q(0))
ell=f*sumrho
assert sumrho==Q(26138516411004824,73592727115871565)
assert ell==Q(13069258205502412,4930712716763394855)

exit_lists=[physical_exits(src,M) for src in (q,qrev)]
assert [len(x) for x in exit_lists]==[106,106]
recv_counts=[]
for src,exits in zip((q,qrev),exit_lists):
 c=Counter(receiver_target(src,x,M) for x in exits)
 assert len(c)==106 and set(c.values())=={1}
 recv_counts.append(c)
assert set(recv_counts[0])==set(recv_counts[1])
delta=2*ell/Q(106)
receiver_records=[]
for key in sorted(recv_counts[0],key=str):
 rootv,C14,reskey=key;residual=tuple(tuple(p) for p in reskey)
 ss=short_slots(rootv,C4,residual,A,w4);qss=[x for x in ss if x["qualified"]]
 Cp=sum((w4/Q(x["complete_W"]) for x in qss),Q(0))
 ls=long_slots(rootv,C14,residual,A,w14);qls=[x for x in ls if x["qualified"]]
 Lt=sum((w14/Q(x["complete_W"]) for x in qls),Q(0));Ht=Cp+Lt
 S0=Q(0);SK=(28-len(qls))*w14
 SW=(Q(26,47)-Cp)+sum((w14*(1-Q(x["complete_W"])**-1) for x in qls),Q(0))
 final=Ht+delta
 assert len(ss)==8 and len(ls)==28 and all(x["root_endpoint_legal"] for x in ls)
 assert S0+SK+SW==1-Ht and final<1
 receiver_records.append({"root":str(rootv),"directed_C14":list(map(str,C14)),
  "retained_C4":"same four ordinary vertices","residual_matching":[list(map(str,p)) for p in residual],
  "source_directions_contributing":2,"short_inverse_slots":ss,"long_inverse_slots":ls,
  "C_p":str(Cp),"qualified_long_slots":len(qls),"L_t":str(Lt),"H_t":str(Ht),
  "S0":str(S0),"SK":str(SK),"SW":str(SW),"restoration_Delta_t":str(delta),"final_load":str(final)})
maxr=max(receiver_records,key=lambda x:Q(x["final_load"]))
assert len(receiver_records)==106
assert Q(maxr["final_load"])==Q(24773607190864765793310769,59775185856701698138735980)
out={"scope":"one explicit m4_c4_all_core max-h-sum=4/3 candidate group and one actual 13-cycle/gap arrangement; not the full m4/c4 class",
 "core_support_S":list(S),"matching_M":[list(map(str,p)) for p in M],"Q13_cycle":list(map(str,q)),"gap_vector":list(gaps),
 "candidate_group":{"sum_h_over_distinct_candidates":"4/3","candidates":[{"support":x["support"],"root":x["root"],"borrowed_pair":list(map(str,x["B"])),"h":str(x["h"])} for x in cands],"distinct_borrowed_pairs":True},
 "source_row":{"r":sr,"J":sj,"D_I":sdi,"K":str(sk),"complete_W":str(sw),"beta":str(beta),"f_s":str(f)},
 "pool_targets":pool_records,
 "pool_summary":{"physical_targets":len(pool_records),"qualified_long_slots_per_target":sorted(x["qualified_long_slots"] for x in pool_records),
  "h_t_values":sorted(set(x["h_t"] for x in pool_records)),"rho_t_values":sorted(set(x["rho_t"] for x in pool_records)),
  "deduplicated_targets_per_old_direction":len(pool_records),"sum_rho_t":str(sumrho),"ell_s":str(ell)},
 "ordinary_root_receiver_columns":receiver_records,
 "receiver_summary":{"physical_columns":len(receiver_records),"exits_per_old_direction":[len(x) for x in exit_lists],
  "restoration_per_column":str(delta),"maximum_final_load":maxr["final_load"],"maximum_receiver_root":maxr["root"],
  "strict_margin":str(1-Q(maxr["final_load"])),"overloaded_columns":sum(Q(x["final_load"])>1 for x in receiver_records)},
 "status":"TARGETED_MAX_HSUM_GROUP_FLOW_CLOSED_FOR_THIS_ARRANGEMENT","global_m4_c4_and_arbitrary_n":"OPEN"}
print(json.dumps(out,indent=2,sort_keys=True))
