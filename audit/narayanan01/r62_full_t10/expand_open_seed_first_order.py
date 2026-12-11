#!/usr/bin/env python3
"""Exactly one inverse/source layer from the eight OPEN seed rows."""
import argparse,json,hashlib,sys,zipfile
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import repaired_open_seed_closure as c

def inv(t):
 root,odd,even,M=t;out=[]
 for R in even:
  E=tuple(x for x in even if x!=R);phi=sum((Q(len(x),2*(len(x)-1)) for x in E),Q(0));n=len(R)
  for j in range(n):
   block=(R[j],R[(j+1)%n]);path=tuple(R[(j+2+k)%n] for k in range(n-2))
   for rev in (False,True):
    q=(root,)+(path[::-1] if rev else path);m=M+(block,)
    nq=len(q);r=sum(not c.F(v,z) for v in q for p in m for z in p);lp=ja=0
    for i in range(nq):
     for u,v in m:
      for x,y in ((u,v),(v,u)):
       a,b=c.F(q[i-1],x),c.F(q[(i+1)%nq],y);lp+=a and b;ja+=(not a) and (not b)
    D=2*lp;assert D==4*(len(m)*nq-r)+2*ja
    A=phi+Q(nq+1,2*nq);beta=Q(1,4*nq*A);K=max(Q(0),Q(len(m))-Q(r,nq))/A;W=D*beta
    if c.F(root,q[1]) and c.F(root,q[-1]) and K>=1 and W>=1:out.append((q,m,E))
 return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--artifact',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
 with zipfile.ZipFile(a.artifact) as z:raw=z.read('all_pool_source_rows.json')
 assert hashlib.sha256(raw).hexdigest()==c.INPUT_SHA
 d=json.loads(raw);rows=[x for x in d['source_rows'] if x.get('status','').startswith('OPEN')];assert len(d['source_rows'])==44 and len(rows)==8
 ix=c.positive_signatures();verified=[c.verify(x,i,ix) for i,x in enumerate(rows)];targets={c.physical(t) for x in verified for t in x['outputs']};assert len(targets)==16
 pools=[inv(t) for t in targets];assert all(len(x)==16 for x in pools)
 src={}
 for t,rs in zip(targets,pools):
  for q,m,e in rs:
   key=(c.ck(q),c.mk(m),c.cf(e));src.setdefault(key,[q,m,e,[]])[3].append(t)
 nxt=set();sel=Counter()
 for q,m,e,_incidences in src.values():
  hits=set();n=0
  for i,root in enumerate(q):
   qr=q[i:]+q[:i]
   for p in m:
    sig=ix.get((root,c.mk(z for z in m if c.pk(z)!=c.pk(p))))
    if sig:n+=1;hits.update(c.forward(qr,m,e,p))
  sel[n]+=1;assert hits;nxt.update(hits)
 out={'status':'PASS_ONE_BOUNDED_FIRST_ORDER_EXPANSION','seed_pool_keys':len(targets),'formal_inverse_slots':36*len(targets),'qualified_inverse_incidences':sum(map(len,pools)),'distinct_qualified_source_keys':len(src),'source_to_seed_pool_incidence_count':sum(len(v[3]) for v in src.values()),'selected_positive_operation_count_distribution':dict(sel),'sources_with_nonempty_next_pool_hits':len(src),'sources_without_next_pool_hits':0,'distinct_next_pool_keys':len(nxt),'next_pool_key_support_root_distribution':dict(Counter(str(k[0]) for k in nxt)),'scope':'One layer only; next-layer keys not recursively expanded; not historical 44,640 or 5,760/1,440/21,600 oracle.'}
 raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode();Path(a.output).write_bytes(raw);print(json.dumps(out,sort_keys=True));print('REPORT_BYTES',len(raw),'REPORT_SHA256',hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
