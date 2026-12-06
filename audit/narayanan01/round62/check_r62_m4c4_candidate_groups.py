#!/usr/bin/env python3
"""R62 targeted reconstruction of all m4/c4 fixed-core candidate groups."""
from collections import defaultdict,Counter
from fractions import Fraction as Q
from itertools import combinations
import json

CORE=tuple(range(12))
F_EDGES={(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),
 (4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),
 (0,11),(5,11),(10,11)}
F_EDGES={tuple(sorted(e)) for e in F_EDGES}
def F(a,b):
 if a==b:return False
 if isinstance(a,int) and isinstance(b,int):return tuple(sorted((a,b))) in F_EDGES
 return True
def atom_key(x):return (isinstance(x,str),str(x))
def pair_key(p):return tuple(sorted(p,key=atom_key))
def matching_key(ps):return tuple(sorted((pair_key(p) for p in ps),key=lambda p:tuple(atom_key(x) for x in p)))
def matchings(vertices):
 vertices=tuple(sorted(vertices))
 if not vertices:yield ();return
 a=vertices[0]
 for j in range(1,len(vertices)):
  b=vertices[j]
  if not F(a,b):continue
  rest=vertices[1:j]+vertices[j+1:]
  for tail in matchings(rest):yield ((a,b),)+tail
def r_value(S,M):
 return sum(not F(u,z) for u in S for p in M for z in p)
C7={
 "C7_56":(0,1,2,3,4,5,6),
 "C7_58":(0,1,2,3,4,5,8),
 "C7_78":(0,1,2,3,4,7,8),
 "C7_9t":(0,1,2,3,4,9,10),
 "C7_5x":(0,1,2,3,4,5,11),
}
ROOT7={
 "C7_56":{1:((0,6),(2,3),(4,5)),2:((0,1),(3,4),(5,6)),3:((0,6),(1,2),(4,5))},
 "C7_58":{1:((0,8),(2,3),(4,5)),2:((0,1),(3,4),(5,8)),3:((0,8),(1,2),(4,5))},
 "C7_78":{1:((0,8),(2,3),(4,7)),2:((0,1),(3,4),(7,8)),3:((0,8),(1,2),(4,7))},
 "C7_9t":{1:((0,10),(2,3),(4,9)),2:((0,1),(3,4),(9,10)),3:((0,10),(1,2),(4,9))},
 "C7_5x":{0:((1,2),(3,4),(5,11)),1:((0,11),(2,3),(4,5)),
          2:((0,1),(3,4),(5,11)),3:((0,11),(1,2),(4,5)),
          4:((0,1),(2,3),(5,11)),5:((0,11),(1,2),(3,4)),11:((0,1),(2,3),(4,5))}
}
# Aggregate physical h per R50: each new direction receives 1/3 on each
# selected C7 root; the two opposite directions aggregate to 2/3.
H7={name:{v:(Q(2,7) if name=="C7_5x" else Q(2,3)) for v in roots} for name,roots in ROOT7.items()}
groups=defaultdict(list)
for S0 in combinations(CORE,4):
 S=set(S0);outside=set(CORE)-S
 for name,U0 in C7.items():
  U=set(U0)
  for root,pairs0 in ROOT7[name].items():
   if root not in S or (U&S)!={root}:continue
   D=U-{root}
   if not D<=outside:continue
   if len(outside-D)!=2:continue
   outside_U=set(CORE)-U
   Dpairs=[pair_key(p) for p in pairs0]
   for B0 in combinations(sorted(outside_U),2):
    B=pair_key(B0)
    if not F(*B) or set(S)!={root}|(outside_U-set(B)):continue
    M=matching_key(Dpairs+[B])
    if r_value(S,M)>36:continue
    groups[(tuple(sorted(S)),M)].append({"support":name,"root":root,"D":tuple(sorted(D)),
       "B":B,"h":H7[name][root]})
assert len(groups)==86
assert sum(len(v) for v in groups.values())==92
all_pool_keys={}
group_records=[]
hsum_hist=Counter()
max_h=Q(0)
for (S,M),cands in sorted(groups.items(),key=lambda kv:str(kv[0])):
 hsum=sum((x["h"] for x in cands),Q(0))
 max_h=max(max_h,hsum);hsum_hist[str(hsum)]+=1
 seen={}
 for x in cands:
  pkey=(x["root"],tuple(x["D"]))
  if pkey in seen:
   assert seen[pkey]["support"]==x["support"]
   assert seen[pkey]["h"]==x["h"]
  else:seen[pkey]=x
 assert len(seen)==len(cands)
 group_records.append({"S":list(S),"M":[list(p) for p in M],"candidate_count":len(cands),
  "candidate_h_sum":str(hsum),"physical_root_deletion_keys":[
   {"support":x["support"],"root":x["root"],"D":list(x["D"]),"borrowed_pair":list(x["B"]),"h_t":str(x["h"])}
   for x in sorted(seen.values(),key=lambda z:(z["root"],z["support"],z["B"]))]})
 all_pool_keys[(S,M)]=seen
assert max_h==Q(4,3)
high=[x for x in group_records if Q(x["candidate_h_sum"])>1]
out={"scope":"all m4/c4 fixed-core candidate groups reconstructed independently; no Q13 gap sweep or six-class rerun",
 "candidate_group_count":len(groups),"candidate_root_entries":92,
 "candidate_h_sum_histogram":dict(sorted(hsum_hist.items(),key=lambda kv:Q(kv[0]))),
 "maximum_candidate_h_sum":"4/3","groups_with_candidate_h_sum_gt_1":len(high),
 "groups_with_candidate_h_sum_eq_4_3":sum(x["candidate_h_sum"]=="4/3" for x in group_records),
 "all_groups":group_records,
 "allocation_semantics":"H7 values are aggregate physical h_t across both opposite new directions, per R50 §2 table; not doubled again",
 "physical_root_deletion_key":"(root, complete deletion matching D); support label is metadata, not a second pool",
 "arbitrary_n_conjecture":"OPEN"}
print(json.dumps(out,indent=2,sort_keys=True))
