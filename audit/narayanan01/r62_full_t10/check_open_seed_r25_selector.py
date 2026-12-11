#!/usr/bin/env python3
"""Replay the eight OPEN source rows with the pinned positive R25 selector."""
import argparse, hashlib, json, zipfile
from fractions import Fraction as Q
from pathlib import Path

INPUT_SHA='f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3'
CORE={(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4)); OWN={v:j for j,c in enumerate(SAT) for v in c}
SAT_F={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}; BR={(0,c[0]) for c in SAT}
C5={'T':(0,8,7,9,10),'U':(4,5,6,10,9),'V':(5,6,10,9,7),'W':(6,8,7,9,10),'X1':(4,5,11,10,9),'X2':(5,7,9,10,11)}
PD={'T':{9:Q(1,2),10:Q(1,2)},'U':{9:Q(1,2),10:Q(1,2)},'V':{7:Q(3,8),9:Q(3,8),10:Q(1,4)},'W':{6:Q(1,2),8:Q(1,2)},'X1':{v:Q(1,5) for v in C5['X1']},'X2':{v:Q(1,5) for v in C5['X2']}}
def need(x,s):
 if not x: raise ValueError(s)
def fr(x): return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x): return isinstance(x,str),str(x)
def F(x,y):
 if x==y:return False
 if isinstance(x,int) and isinstance(y,int):
  if x in OWN or y in OWN:return tuple(sorted((x,y))) in (SAT_F if x in OWN and y in OWN else BR)
  return tuple(sorted((x,y))) in CORE
 if isinstance(x,tuple) and x and x[0]=='o':return (isinstance(y,tuple) and y and y[0]=='o') or (isinstance(y,int) and y in range(12))
 if isinstance(y,tuple) and y and y[0]=='o':return isinstance(x,int) and x in range(12)
 return False
def pk(p):return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def mk(m):return tuple(sorted((pk(p) for p in m),key=lambda p:tuple(map(atom,p))))
def ck(c):
 c=tuple(map(fr,c));return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def cf(cs):return tuple(sorted((ck(c) for c in cs),key=repr))
def physical(t):return fr(t['root']),cf(t['odd_cycles']),cf(t['even_cycles']),mk(t['matching'])
def jsonkey(k):
 def s(x):return [s(y) for y in x] if isinstance(x,tuple) else x
 return {'root':s(k[0]),'odd_cycles':[s(c) for c in k[1]],'even_cycles':[s(c) for c in k[2]],'matching':[s(p) for p in k[3]]}
def perfect(S):
 if not S:return [()]
 u=min(S);out=[]
 for v in sorted(S-{u}):
  if F(u,v):out.extend([((u,v),)+tail for tail in perfect(S-{u,v})])
 return out
def signatures():
 d={}
 for name,C in C5.items():
  for root,w in PD[name].items():
   mm=perfect(set(C)-{root});need(len(mm)==1,'nonunique deletion matching')
   k=(root,mk(mm[0]));need(k not in d,'signature collision');d[k]=(name,w)
 need(len(d)==19,'positive signature count');return d
def forward(q,m,e,p):
 path=q[1:];out=[]
 for eo,(x,y) in enumerate((tuple(p),tuple(p)[::-1])):
  if F(path[-1],x) and F(y,path[0]):
   cyc=tuple(path)+(x,y)
   for dr,directed in enumerate((cyc,tuple(reversed(cyc)))):
    t={'root':q[0],'odd_cycles':[list(c) for c in SAT],'even_cycles':[list(c) for c in e]+[list(directed)],'matching':[list(z) for z in m if pk(z)!=pk(p)]}
    out.append((physical(t),eo,dr))
 return out
def stats(q,m,e):
 n=len(q);A=sum((Q(len(c),2*(len(c)-1)) for c in e),Q(0))+Q(n+1,2*n)
 r=sum(not F(v,z) for v in q for p in m for z in p);lp=ja=0
 for i in range(n):
  for u,v in m:
   for x,y in ((u,v),(v,u)):
    a,b=F(q[i-1],x),F(q[(i+1)%n],y);lp+=int(a and b);ja+=int(not a and not b)
 D=2*lp;need(D==4*(len(m)*n-r)+2*ja,'R21 degree identity')
 beta=Q(1,4*n*A);K=max(Q(0),Q(len(m))-Q(r,n))/A;W=D*beta
 return {'D_I':D,'r':r,'J':ja,'A':A,'beta':beta,'K':K,'W':W,'f_s':beta/W}
def verify(row,sigs):
 q=tuple(fr(v) for v in row['Q']);m=tuple(tuple(fr(v) for v in p) for p in row['matching']);e=tuple(tuple(fr(v) for v in c) for c in row['retained_even'])
 need(len(set(q))==len(q),'Q repeats vertex');qv=set(q);mv={v for p in m for v in p};ev={v for c in e for v in c}
 need(qv.isdisjoint(mv) and qv.isdisjoint(ev) and mv.isdisjoint(ev),'support overlap')
 need(all(F(q[i],q[(i+1)%len(q)]) for i in range(len(q))),'Q F-edge failure')
 need(all(F(p[0],p[1]) for p in m),'matching F-edge failure')
 need(all(F(c[i],c[(i+1)%len(c)]) for c in e for i in range(len(c))),'retained E F-edge failure')
 st=stats(q,m,e);need((st['D_I'],st['K'],st['W'],st['f_s'])==(86,Q(51,47),Q(129,94),Q(1,86)),'source stats mismatch')
 selected=[];outs=[]
 for i,root in enumerate(q):
  qr=q[i:]+q[:i]
  for j,p in enumerate(m):
   residual=mk(z for z in m if pk(z)!=pk(p));sig=sigs.get((root,residual))
   if sig is None:continue
   name,w=sig;oo=forward(qr,m,e,p);selected.append((i,root,j,p,name,w,residual));outs.extend(oo)
 need(len(selected)==1,'expected one positive R25 operation')
 i,root,j,p,name,w,residual=selected[0]
 need((i,root,name,w)==(0,10,'T',Q(1,2)),'not T@10 positive selection')
 need(p==( ('o',7),('o',8)) and residual==((0,8),(7,9)),'borrowed pair/deletion matching mismatch')
 need(len(outs)==4 and len({x[0] for x in outs})==4,'not four distinct full directed outputs')
 stored={physical(x) for x in row['P_s']};need(len(stored)==1 and stored.issubset({x[0] for x in outs}),'stored P_s is not generated output')
 qrot=min((q[i:]+q[:i] for i in range(len(q))),key=lambda z:tuple(map(atom,z)))
 return {'source_key':{'Q':[list(v) if isinstance(v,tuple) else v for v in qrot],'matching':[list(v) for v in mk(m)],'retained_even':[list(c) for c in cf(e)]},'Q':q,'M':m,'E':e,'stats':{k:str(v) if isinstance(v,Q) else v for k,v in st.items()},'selection':{'Q_index':i,'root':root,'support':name,'weight':str(w),'borrowed_pair':p,'residual_matching':residual},'outputs':[jsonkey(x[0]) for x in outs],'stored_P_s_member':True}
def reject(label,row,sigs):
 try:verify(row,sigs)
 except ValueError as e:return {'name':label,'rejected':str(e)}
 raise AssertionError('negative control accepted: '+label)
def main(artifact,output):
 z=zipfile.ZipFile(artifact);raw=z.read('all_pool_source_rows.json');need(hashlib.sha256(raw).hexdigest()==INPUT_SHA,'sealed input SHA mismatch')
 d=json.loads(raw);opens=[r for r in d['source_rows'] if r.get('status','').startswith('OPEN')];need(len(d['source_rows'])==44 and len(opens)==8,'expected 44 rows / 8 OPEN')
 sigs=signatures();rows=[verify(r,sigs) for r in opens]
 bad=json.loads(json.dumps(opens[0]));bad['matching'][1]=[7,8]
 bad2=json.loads(json.dumps(opens[0]));bad2['retained_even'][0]=list(reversed(bad2['retained_even'][0]))
 controls=[reject('mutated_core_matching_7_9_to_7_8',bad,sigs),reject('mutated_retained_C4_orientation',bad2,sigs)]
 flat={(root,mk(perfect(set(C5[n])-{root})[0])):n for n in C5 for root in C5[n]}
 legacy_root_guard_skips=(10 not in flat)
 need(legacy_root_guard_skips,'legacy tuple-key map no longer reproduces integer-root skip')
 allkeys=[json.dumps(k,sort_keys=True,separators=(',',':')) for r in rows for k in r['outputs']]
 report={'status':'PASS_8_OPEN_ROWS_R25_SELECTOR_DIAGNOSTIC','input':{'run':47759848167,'artifact':16033692170,'member':'all_pool_source_rows.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'pinned_source_blobs':{'production':'8414f6f64cd8aa2edad910a9a8df6fc457db40c4','closure':'46fe363dbb82f9f6eeca1fba69e0a64a80b9da00'},'legacy_bug':{'POOL_SPECS_stored_key':'(root, deletion_matching) -> support','POOL_SPECS_lookup':'if root not in POOL_SPECS; then POOL_SPECS[root]','integer_root_10_is_key':False,'effect':'all eight OPEN rows are skipped before support/deletion matching is tested'},'counts':{'source_rows':44,'OPEN_rows':8,'positive_R25_rows':8,'selected_T_root10_operations':8,'forward_records':32,'distinct_complete_directed_output_keys':len(set(allkeys)),'stored_P_s_entries':8},'rows':rows,'negative_controls':controls,'scope':'Only the eight OPEN rows in this fixed 44-row artifact. Not the historical complete closure, not 44,640-column proof, not Lean/CI.'}
 out=(json.dumps(report,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode();Path(output).write_bytes(out)
 print(json.dumps({'status':report['status'],'counts':report['counts'],'legacy_bug':report['legacy_bug'],'negative_controls':controls,'report_sha256':hashlib.sha256(out).hexdigest(),'report_bytes':len(out)},sort_keys=True))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifact',required=True);p.add_argument('--output',required=True);a=p.parse_args();main(a.artifact,a.output)
