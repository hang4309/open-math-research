#!/usr/bin/env python3
"""R62 all-arrangement target-key sweep for the four m4/c4 h-sum=4/3 groups."""
from fractions import Fraction as Q
from itertools import permutations,product
from collections import defaultdict,Counter
from pathlib import Path
import json,hashlib

ROOT=Path(__file__).resolve().parents[3]
INPUT=ROOT/"audit/narayanan01/round62/certificates/run34/m4c4_candidate_groups.json"
raw=INPUT.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d"
data=json.loads(raw)
GROUPS=[g for g in data["all_groups"] if g["candidate_h_sum"]=="4/3"]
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
def make_Q(order,gaps):
 q=[]
 for i,v in enumerate(order):
  q.append(v)
  for j in range(gaps[i]):q.append(("o",i,j))
 return tuple(q)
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
    slot=(B,direction)
    out[key].add((ci,slot))
 return out

A=Q(47,39)
gaps_all=weak_compositions(9,4)
assert len(gaps_all)==220
summary=[]
global_target_arrangements=defaultdict(set)
global_cross_support=Counter()
for gi,g in enumerate(GROUPS):
 S=tuple(g["S"])
 M=matching_key(tuple(tuple(p) for p in g["M"]))
 candidates=g["physical_root_deletion_keys"]
 orders=[(S[0],)+p for p in permutations(S[1:])]
 assert len(orders)==6
 valid=0; no_target=0; target_occurrences=0
 per_arrangement_collisions=Counter()
 per_arrangement_targets=Counter()
 max_h_collision=Q(0)
 max_target=None
 collision_examples=[]
 source_rows=[]
 for oi,order in enumerate(orders):
  for gap in gaps_all:
   q=make_Q(order,gap)
   r,J,DI,K,W=row_stats(q,M,A)
   if K<1 or W<1:continue
   valid+=1
   forward=targets_for_direction(q,M,candidates)
   reverse=targets_for_direction(tuple(reversed(q)),M,candidates)
   if set(forward)!=set(reverse):
    raise AssertionError(("reverse old direction does not hit same physical target set",gi,order,gap,len(forward),len(reverse)))
   if not forward:no_target+=1
   arrangement_id=(gi,oi,tuple(gap))
   for key,owners in forward.items():
    target_occurrences+=1
    global_target_arrangements[key].add(arrangement_id)
    cand_ids={x[0] for x in owners}
    per_arrangement_targets[arrangement_id]+=1
    if len(cand_ids)>1:
     per_arrangement_collisions[arrangement_id]+=1
     global_cross_support[key]+=1
     hs=sum((Q(candidates[cid]["h_t"]) for cid in cand_ids),Q(0))
     if hs>max_h_collision:
      max_h_collision=hs;max_target=key
     if len(collision_examples)<5:
      collision_examples.append({"target":{"root":str(key[0]),"directed_C14":list(map(str,key[1])),"residual_matching":[list(map(str,p)) for p in key[2]]},
       "candidate_owners":[{"support":candidates[cid]["support"],"D":candidates[cid]["D"],"borrowed_pair":candidates[cid]["borrowed_pair"],"h_t":candidates[cid]["h_t"]} for cid in sorted(cand_ids)],
       "candidate_h_sum":str(hs),"slot_owners":[[cid,[list(map(str,slot[0])),slot[1]]] for cid,slot in sorted(owners,key=str)]})
    for cid,slot in owners:
     global_target_arrangements[key].add(arrangement_id)
 source_rows.append({"order":list(order),"valid_arrangements":valid})
 summary.append({"group_index":gi,"S":S,"M":[list(p) for p in M],"candidate_count":len(candidates),
  "valid_Q13_arrangements":valid,"possible_Q13_arrangements":1320,"arrangements_with_no_pool_targets":no_target,
  "target_occurrences":target_occurrences,"max_cross_support_h_sum_on_one_target":str(max_h_collision),
  "cross_support_collision_count":sum(per_arrangement_collisions.values()),
  "cross_support_collision_examples":collision_examples,
  "valid_by_core_order":source_rows})
assert all(x["valid_Q13_arrangements"]>0 for x in summary)
unique_global_targets=len(global_target_arrangements)
multi_arrangement_targets=[(k,v) for k,v in global_target_arrangements.items() if len(v)>1]
out={"scope":"all four m4/c4 candidate_h_sum=4/3 groups; every one of 6 cyclic core orders x 220 weak gap compositions; no six-class rerun",
 "input_certificate_sha256":hashlib.sha256(raw).hexdigest(),
 "groups":summary,
 "totals":{
  "high_groups":len(GROUPS),"possible_arrangements":len(GROUPS)*1320,
  "valid_arrangements":sum(x["valid_Q13_arrangements"] for x in summary),
  "target_occurrences":sum(x["target_occurrences"] for x in summary),
  "unique_physical_pool_targets":unique_global_targets,
  "cross_support_target_collisions":sum(x["cross_support_collision_count"] for x in summary),
  "targets_reused_by_multiple_Q13_arrangements":len(multi_arrangement_targets),
  "max_reuse_count":max((len(v) for _,v in multi_arrangement_targets),default=1)
 },
 "interpretation":"A physical pool target is keyed by (root, directed C14 up to rotation but not reversal, residual matching). Opposite old Q directions were separately generated and asserted to hit the same target set; they are slot owners, not duplicate physical targets. Candidate support collisions are reported, not silently merged.",
 "arbitrary_n_conjecture":"OPEN"}
print(json.dumps(out,indent=2,sort_keys=True))
