#!/usr/bin/env python3
"""R62 exact pool/row-flow sweep for all four m4/c4 h-sum=4/3 groups."""
from fractions import Fraction as Q
from itertools import permutations,product
from collections import defaultdict,Counter
from pathlib import Path
import json,hashlib

ROOT=Path(__file__).resolve().parents[3]
INPUT=ROOT/"audit/narayanan01/round62/certificates/run34/m4c4_candidate_groups.json"
raw=INPUT.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d"
GROUPS=[g for g in json.loads(raw)["all_groups"] if g["candidate_h_sum"]=="4/3"]
assert len(GROUPS)==4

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
def row_stats(cycle,M,A):
 n=len(cycle);m=len(M)
 r=sum(not F(v,z) for v in cycle for p in M for z in p)
 J=0
 for i in range(n):
  a,b=cycle[i-1],cycle[(i+1)%n]
  for u,v in M:
   J+=int(not F(a,u) and not F(b,v))
   J+=int(not F(a,v) and not F(b,u))
 DI=4*(m*n-r)+2*J
 return r,J,DI,(Q(m)-Q(r,n))/A,Q(DI,4*n)/A
def make_Q(order,gaps):
 q=[]
 for i,v in enumerate(order):
  q.append(v)
  for j in range(gaps[i]):q.append(("o",i,j))
 return tuple(q)
def weak_compositions(total,c):
 return [g for g in product(range(total+1),repeat=c) if sum(g)==total]
def targets_for_direction(source,M,candidates):
 out=defaultdict(set)
 for ci,cand in enumerate(candidates):
  root=cand["root"];B=pair_key(tuple(cand["borrowed_pair"]))
  i=source.index(root);prev=source[i-1];nxt=source[(i+1)%len(source)]
  for left,right in (tuple(B),tuple(reversed(B))):
   if not (F(prev,left) and F(left,right) and F(right,nxt)):continue
   path=source[i+1:]+source[:i]
   residual=tuple(p for p in M if pair_key(p)!=B)
   for direction in (0,1):
    C14=tuple(path)+(left,right)
    if direction:C14=tuple(reversed(C14))
    key=(root,canon_directed(C14),matching_key(residual))
    out[key].add((ci,(B,direction)))
 return out
def pool_column(root,C14,residual,A,w4,w14):
 C4=("c0","c1","c2","c3")
 short=[]
 for i in range(4):
  B=(C4[i],C4[(i+1)%4]);path=(C4[(i+2)%4],C4[(i+3)%4])
  for ori in (0,1):
   cyc=(root,)+(path if ori==0 else tuple(reversed(path)))
   M=tuple(residual)+(B,)
   r,J,DI,K,W=row_stats(cyc,M,A)
   legal=F(root,path[0]) and F(root,path[-1])
   qualified=legal and K>=1 and W>=1
   short.append({"block_index":i,"orientation":ori,"borrowed_block":list(map(str,B)),
    "legal":legal,"r":r,"J":J,"D_I":DI,"K":str(K),"W":str(W),"qualified":qualified,
    "weight":str(w4/W) if qualified else "0"})
 long=[]
 for i in range(14):
  B=(C14[i],C14[(i+1)%14]);path=tuple(C14[(i+2+j)%14] for j in range(12))
  for ori in (0,1):
   cyc=(root,)+(path if ori==0 else tuple(reversed(path)))
   M=tuple(residual)+(B,)
   r,J,DI,K,W=row_stats(cyc,M,A)
   legal=F(root,path[0]) and F(root,path[-1])
   qualified=legal and K>=1 and W>=1
   long.append({"block_index":i,"orientation":ori,"borrowed_block":list(map(str,B)),
    "legal":legal,"r":r,"J":J,"D_I":DI,"K":str(K),"W":str(W),"qualified":qualified,
    "weight":str(w14/W) if qualified else "0"})
 qshort=[x for x in short if x["qualified"]]
 qlong=[x for x in long if x["qualified"]]
 Cp=sum((w4/Q(x["W"]) for x in qshort),Q(0))
 Lt=sum((w14/Q(x["W"]) for x in qlong),Q(0))
 H=Cp+Lt
 b=len({x["block_index"] for x in long if x["legal"]})
 S0=2*(14-b)*w14
 SK=(2*b-len(qlong))*w14
 SW=(Q(26,47)-Cp)+sum((w14*(1-Q(x["W"])**-1) for x in qlong),Q(0))
 assert len(short)==8 and len(long)==28 and len(qshort)==8
 assert S0+SK+SW==1-H
 return {"C_p":Cp,"L_t":Lt,"H_t":H,"S0":S0,"SK":SK,"SW":SW,
  "short_slots":short,"long_slots":long,"qualified_long":len(qlong),"legal_long_blocks":b}
def physical_exits(source,M):
 out=[]
 for j,root in enumerate(source):
  if not (isinstance(root,tuple) and root[0]=="o"):continue
  prev,nxt=source[j-1],source[(j+1)%len(source)]
  for pair in M:
   a,b=pair
   for d,e in ((a,b),(b,a)):
    if F(prev,d) and F(nxt,e):
     for direction in (0,1):out.append((root,pair,(prev,d,nxt,e),direction))
 assert len(out)==len(set(out))
 return out
def receiver_target(source,ex,M):
 root,pair,pattern,direction=ex
 d,e=pattern[1],pattern[3]
 i=source.index(root);path=source[i+1:]+source[:i]
 C14=tuple(path)+(d,e)
 if direction:C14=tuple(reversed(C14))
 residual=tuple(p for p in M if pair_key(p)!=pair_key(pair))
 return root,canon_directed(C14),matching_key(residual)
def receiver_column(root,C14,residual,A,w4,w14):
 # Full ordinary-root column: retain its actual ordinary C4 and its actual C14.
 col=pool_column(root,C14,residual,A,w4,w14)
 # At an ordinary root all 28 formal long directions are structurally legal.
 assert all(x["legal"] for x in col["long_slots"])
 final=col["H_t"]
 return col,final

A=Q(47,39);w4=Q(13,188);w14=Q(3,188);beta=Q(3,188)
gaps_all=weak_compositions(9,4)
assert len(gaps_all)==220
arrangement_summaries=[]
pool_records=[]
best_by_group={}
global_cross_support=0
global_reuse=0
total_valid=0
for gi,g in enumerate(GROUPS):
 S=tuple(g["S"]);M=matching_key(tuple(tuple(p) for p in g["M"]))
 candidates=g["physical_root_deletion_keys"]
 orders=[(S[0],)+p for p in permutations(S[1:])]
 group_best=None
 group_pool_count=0
 group_cross=0
 for oi,order in enumerate(orders):
  for gaps in gaps_all:
   q=make_Q(order,gaps)
   r,J,DI,K,W=row_stats(q,M,A)
   if K<1 or W<1:continue
   total_valid+=1
   f=beta/W
   forward=targets_for_direction(q,M,candidates)
   reverse=targets_for_direction(tuple(reversed(q)),M,candidates)
   assert set(forward)==set(reverse)
    # Empty selected pool families are legal; their selected-allocation loss is exactly zero.
   per_pool=[]
   sumrho=Q(0)
   collisions=[]
   for key,owners in forward.items():
    candidate_ids={x[0] for x in owners}
    hs={Q(candidates[cid]["h_t"]) for cid in candidate_ids}
    if len(candidate_ids)>1:
     group_cross+=1;global_cross_support+=1
     collisions.append({"target":str(key),"candidate_ids":sorted(candidate_ids),"h_values":sorted(map(str,hs))})
    # For this candidate set, the target demand is the sum of distinct
    # selected source allocations. Any collision is retained explicitly.
    h=sum((Q(candidates[cid]["h_t"]) for cid in candidate_ids),Q(0))
    root,C14,reskey=key
    residual=tuple(tuple(p) for p in reskey)
    ledger=pool_column(root,C14,residual,A,w4,w14)
    H=ledger["H_t"]
    rho=max(Q(0),H+h-1)/H if H else Q(0)
    assert 0<=rho
    post_pool=(1-rho)*H+h
    sumrho+=rho
    slot_directions={x[1][1] for x in owners}|{x[1][1] for x in reverse[key]}
    assert slot_directions=={0,1}
    per_pool.append((key,owners,reverse[key],h,rho,ledger))
   ell=f*sumrho
   exits_f=physical_exits(q,M)
   exits_r=physical_exits(tuple(reversed(q)),M)
   df=defaultdict(Q);dr=defaultdict(Q)
   for ex in exits_f:df[receiver_target(q,ex,M)]+=ell/len(exits_f)
   for ex in exits_r:dr[receiver_target(tuple(reversed(q)),ex,M)]+=ell/len(exits_r)
   all_receiver_keys=set(df)|set(dr)
   if ell>0:assert all_receiver_keys
   delta_max=max((df.get(k,Q(0))+dr.get(k,Q(0)) for k in all_receiver_keys),default=Q(0))
   aid=(gi,oi,tuple(gaps))
   receiver_loads=[]
   for k in sorted(all_receiver_keys,key=repr):
    _,base_load=receiver_column(k[0],k[1],tuple(tuple(p) for p in k[2]),A,w4,w14)
    receiver_loads.append((k,base_load+df.get(k,Q(0))+dr.get(k,Q(0))))
   max_final_load=max((v for _,v in receiver_loads),default=Q(0))
   overloaded_count=sum(v>1 for _,v in receiver_loads)
   summ={"group_index":gi,"core_order":list(order),"gaps":list(gaps),
    "r":r,"J":J,"D_I":DI,"K":str(K),"W":str(W),"f_s":str(f),
    "pool_targets":len(forward),"no_pool_targets":not bool(forward),
    "empty_pool_interpretation":"no physical pool target exists, so no per-target H_t/h_t/rho_t is instantiated; the sum over the empty target set is 0 and ell_s=0" if not forward else None,
    "cross_support_collisions":len(collisions),
    "sum_rho_t":str(sumrho),"ell_s":str(ell),
    "ordinary_root_exits_forward":len(exits_f),"ordinary_root_exits_reverse":len(exits_r),
    "distinct_receiver_columns":len(all_receiver_keys),
    "maximum_combined_restore_per_receiver":str(delta_max),
    "maximum_final_receiver_load":str(max_final_load),
    "overloaded_receiver_columns":overloaded_count}
   arrangement_summaries.append(summ)
   group_pool_count+=len(forward)
   score=Q(summ["maximum_final_receiver_load"])
   if group_best is None or score>group_best["score"]:
    group_best={"score":score,"aid":aid,"q":q,"M":M,"candidates":candidates,
      "f":f,"ell":ell,"sumrho":sumrho,"exits_forward":len(exits_f),
      "exits_reverse":len(exits_r),"delta_max":delta_max,"max_final_load":score,
      "pools":per_pool,"receiver_keys":all_receiver_keys,"source_r":(r,J,DI,K,W)}
   # Keep every physical pool's exact complete ledger for all arrangements.
   for key,owners,reverse_owners,h,rho,ledger in per_pool:
    pool_records.append({"group_index":gi,"arrangement_id":[gi,oi,list(gaps)],
     "root":str(key[0]),"directed_C14":list(map(str,key[1])),
     "residual_matching":[list(map(str,p)) for p in key[2]],
     "forward_slot_owners":[{"support":candidates[cid]["support"],"D":candidates[cid]["D"],
       "borrowed_pair":candidates[cid]["borrowed_pair"],"slot_direction":slot[1]} for cid,slot in sorted(owners,key=str)],
     "reverse_slot_owners":[{"support":candidates[cid]["support"],"D":candidates[cid]["D"],
       "borrowed_pair":candidates[cid]["borrowed_pair"],"slot_direction":slot[1]} for cid,slot in sorted(reverse_owners,key=str)],
     "h_t":str(h),"C_p":str(ledger["C_p"]),"L_t":str(ledger["L_t"]),
     "H_t":str(ledger["H_t"]),"rho_t":str(rho),"S0":str(ledger["S0"]),
     "SK":str(ledger["SK"]),"SW":str(ledger["SW"]),
     "qualified_long_slots":ledger["qualified_long"],"legal_long_blocks":ledger["legal_long_blocks"],
     "post_withdrawal_load":str((1-rho)*ledger["H_t"]+h),
     "overloaded":(1-rho)*ledger["H_t"]+h>1})
 best_by_group[gi]=group_best

# For each of the four groups, fully audit every receiver column for its
# maximum per-column restoration arrangement.
receiver_audits=[]
for gi,best in best_by_group.items():
 q=best["q"];M=best["M"]
 rf=physical_exits(q,M);rr=physical_exits(tuple(reversed(q)),M)
 df=defaultdict(Q);dr=defaultdict(Q)
 for ex in rf:df[receiver_target(q,ex,M)]+=best["ell"]/len(rf)
 for ex in rr:dr[receiver_target(tuple(reversed(q)),ex,M)]+=best["ell"]/len(rr)
 columns=[]
 for key in sorted(set(df)|set(dr),key=repr):
  delta=df[key]+dr[key]
  root,C14,reskey=key;residual=tuple(tuple(p) for p in reskey)
  ledger,base=receiver_column(root,C14,residual,A,w4,w14)
  final=base+delta
  columns.append({"root":str(root),"directed_C14":list(map(str,C14)),
   "residual_matching":[list(map(str,p)) for p in residual],
   "C_p":str(ledger["C_p"]),"L_t":str(ledger["L_t"]),"H_t":str(ledger["H_t"]),
   "S0":str(ledger["S0"]),"SK":str(ledger["SK"]),"SW":str(ledger["SW"]),
   "qualified_long_slots":ledger["qualified_long"],"Delta_t":str(delta),"final_load":str(final)})
 maxcol=max(columns,key=lambda x:Q(x["final_load"]))
 receiver_audits.append({"group_index":gi,"arrangement_id":list(best["aid"]),
  "source_Q13":list(map(str,q)),"source_matching":[list(map(str,p)) for p in M],
  "source_r_J_DI_K_W":[best["source_r"][0],best["source_r"][1],best["source_r"][2],
   str(best["source_r"][3]),str(best["source_r"][4])],
  "pool_target_count":len(best["pools"]),"sum_rho_t":str(best["sumrho"]),
  "ell_s":str(best["ell"]),"exits_forward":best["exits_forward"],
  "exits_reverse":best["exits_reverse"],"maximum_combined_Delta_per_receiver":str(best["delta_max"]),
  "receiver_columns":columns,"maximum_receiver":maxcol,
  "maximum_final_load":maxcol["final_load"],"overloaded_columns":sum(Q(x["final_load"])>1 for x in columns)})

assert total_valid==5280
assert sum(x["no_pool_targets"] for x in arrangement_summaries)==80
assert [sum(x["no_pool_targets"] for x in arrangement_summaries if x["group_index"]==i) for i in range(4)]==[40,0,0,40]
assert global_cross_support==0
assert len(receiver_audits)==4
out={"scope":"all four m4/c4 h-sum=4/3 groups; all 6 cyclic core orders x 220 gap compositions; exact pool flow plus full receiver columns and maximum final load over every arrangement per group",
 "input_certificate_sha256":hashlib.sha256(raw).hexdigest(),
 "counts":{"high_groups":4,"possible_and_valid_arrangements":total_valid,
  "pool_target_records":len(pool_records),"cross_support_target_collisions":global_cross_support,
  "arrangements_with_no_pool_targets":sum(x["no_pool_targets"] for x in arrangement_summaries),
  "no_pool_arrangements_by_group":[sum(x["no_pool_targets"] for x in arrangement_summaries if x["group_index"]==i) for i in range(4)]},
 "arrangement_summaries":arrangement_summaries,
 "pool_targets":pool_records,
 "worst_arrangement_receiver_audits":receiver_audits,
 "group_maxima":[{"group_index":i,"max_combined_restore_per_receiver":str(b["delta_max"]),
  "max_final_receiver_load":str(b["max_final_load"]),
  "arrangement_id":list(b["aid"]),"pool_targets":len(b["pools"]),"ell_s":str(b["ell"]),
  "exits_forward":b["exits_forward"],"exits_reverse":b["exits_reverse"]} for i,b in best_by_group.items()],
 "arbitrary_n_conjecture":"OPEN"}
print(json.dumps(out,indent=2,sort_keys=True))
