#!/usr/bin/env python3
"""New independent reconstruction of the §70.3 V@10 witness; not a recovered original."""
import argparse, json, hashlib, zipfile
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter

CORE_F={tuple(sorted(e)) for e in {(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER={v:j for j,c in enumerate(SAT) for v in c}
SAT_F={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES={(0,c[0]) for c in SAT}
C5={"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),"W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WT={"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},"V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},"X1":{v:Q(1,5) for v in C5['X1']},"X2":{v:Q(1,5) for v in C5['X2']}}
def need(x,m):
    if not x: raise ValueError(m)
def fr(x): return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x): return (isinstance(x,str),str(x))
def F(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER:return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=='o':
        return (isinstance(y,tuple) and y and y[0]=='o') or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0]=='o':return isinstance(x,int) and x in range(12)
    return False
def pkpair(p):return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def mk(m):return tuple(sorted((pkpair(p) for p in m),key=lambda p:tuple(map(atom,p))))
def ck(c):
    c=tuple(map(fr,c));return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def fam(cs):return tuple(sorted((ck(c) for c in cs),key=repr))
def key(root,odd,even,m):return (fr(root),fam(odd),fam(even),mk(m))
def ser(x):return [ser(y) for y in x] if isinstance(x,tuple) else x
def keyjson(k):return {'root':ser(k[0]),'odd_cycles':[ser(c) for c in k[1]],'even_cycles':[ser(c) for c in k[2]],'matching':[ser(p) for p in k[3]]}
def phi(cs):return sum((Q(len(c),2*(len(c)-1)) for c in cs),Q(0))
def stats(q,m,e):
    n=len(q);A=phi(e)+Q(n+1,2*n);r=sum(not F(v,z) for v in q for p in m for z in p);lp=da=0
    for i in range(n):
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(q[i-1],x),F(q[(i+1)%n],y);lp+=int(a and b);da+=int(not a and not b)
    D=2*lp;need(D==4*(len(m)*n-r)+2*da,'R21 degree identity')
    beta=Q(1,4*n*A);K=max(Q(0),Q(len(m))-Q(r,n))/A;W=D*beta
    return {'D_I':D,'r':r,'J':da,'A':A,'beta':beta,'K':K,'W':W,'f_s':beta/W if W else Q(0)}
def perfect(left):
    if not left:return [()]
    u=min(left);out=[]
    for v in sorted(left-{u}):
        if F(u,v):out.extend([((u,v),)+tail for tail in perfect(left-{u,v})])
    return out
def signatures():
    out={}
    for name,C in C5.items():
        for root,w in WT[name].items():
            ms=perfect(set(C)-{root});need(len(ms)==1,'nonunique R25 deletion matching')
            k=(root,mk(ms[0]));need(k not in out,'R25 signature collision');out[k]=(name,w,C)
    need(len(out)==19,'R25 signature count');return out
SIG=signatures()
def forward(q,m,odd,e,borrow):
    path=q[1:];out=[]
    for ep,(x,y) in enumerate((tuple(borrow),tuple(borrow)[::-1])):
        if F(path[-1],x) and F(y,path[0]):
            cyc=tuple(path)+(x,y)
            for di,directed in enumerate((cyc,tuple(reversed(cyc)))):
                out.append((key(q[0],odd,tuple(e)+(directed,),[p for p in m if pkpair(p)!=pkpair(borrow)]),ep,di,directed))
    return out
def selected(q,m,odd,e):
    roots=[];pools=set()
    for i,root in enumerate(q):
        qr=q[i:]+q[:i]
        for mi,pair in enumerate(m):
            residual=mk(p for p in m if pkpair(p)!=pkpair(pair));sig=SIG.get((root,residual))
            if sig is None:continue
            name,w,_=sig;outs=forward(qr,m,odd,e,pair)
            need(len(outs)==4 and len({x[0] for x in outs})==4,'R25 operation must produce four distinct full keys')
            roots.append({'Q_index':i,'root':root,'matching_index':mi,'support':name,'borrowed_pair':ser(pair),'weight':str(w)})
            pools.update(x[0] for x in outs)
    return roots,pools
def inverse(k):
    root,odd,even,m=k;out=[]
    for R in even:
        other=tuple(c for c in even if c!=R);n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]);path=tuple(R[(j+2+t)%n] for t in range(n-2));legal=F(root,path[0]) and F(root,path[-1])
            for d in (0,1):
                q=(root,)+(path if d==0 else tuple(reversed(path)));st=stats(q,m+(block,),other);out.append((legal,legal and st['K']>=1 and st['W']>=1,st))
    return out
def ledger(k,h):
    rows=inverse(k);H=sum((s['beta']/s['W'] for _,ok,s in rows if ok),Q(0));S0=sum((s['beta'] for legal,_,s in rows if not legal),Q(0));SK=sum((s['beta'] for legal,ok,s in rows if legal and not ok),Q(0));SW=sum((s['beta']*(1-1/s['W']) for _,ok,s in rows if ok),Q(0))
    need(len(rows)==36 and sum(ok for _,ok,_ in rows)==36,'pool inverse slot qualification')
    need(sum((s['beta'] for _,_,s in rows),Q(0))==1 and H+S0+SK+SW==1,'exact inverse ledger partition')
    return {'formal':36,'qualified':36,'H':H,'S0':S0,'SK':SK,'SW':SW,'h':h,'rho':max(Q(0),H+h-1)/H}
def dispatch(q,m,odd,e,loss,sid):
    roots=[(i,v) for i,v in enumerate(q) if isinstance(v,tuple) and v[0]=='o' and isinstance(q[i-1],tuple) and q[i-1][0]=='o' and isinstance(q[(i+1)%len(q)],tuple) and q[(i+1)%len(q)][0]=='o']
    need(len(roots)==8,'R52 eligible ordinary roots');edges=[]
    for i,root in roots:
        for pair in m:
            outs=forward(q[i:]+q[:i],m,odd,e,pair);need(len(outs)==4 and len({x[0] for x in outs})==4,'R52 forward cardinality')
            for k,ep,di,_ in outs:edges.append({'key':k,'root':root,'endpoint_order':ep,'direction':di,'source_index':sid,'weight':loss/Q(96)})
    need(len(edges)==96,'R52 96 exits per source');return edges
def same_pool_keys(a,b):need(a==b,'opposite rows produce different complete directed P_s keys')
def same_edge_mass(edges,losses):
    need(len(edges)==192,'two-row edge count')
    for sid,loss in enumerate(losses):
        row=[x for x in edges if x['source_index']==sid];need(len(row)==96,'source edge count');need(sum((x['weight'] for x in row),Q(0))==loss,'per-source R52 mass conservation')
def verify(inputs,artifact):
    qf,mf,ef,qr,mr,er=inputs
    need(qf==(10,0)+tuple(('o',i) for i in range(10))+(11,),'forward Q mismatch')
    need(qr==(10,11)+tuple(('o',i) for i in reversed(range(10)))+(0,),'reverse Q mismatch')
    need(mf==mr and len(mf)==3 and {pkpair(p) for p in mf}=={pkpair((5,6)),pkpair((7,9)),pkpair((('o',20),('o',21)))},'matching does not match §70.3')
    need(ef==er and ef==((('o',12),('o',13),('o',14),('o',15)),),'retained C4 mismatch')
    for q in (qf,qr):
        need(len(set(q))==13 and all(F(q[i],q[(i+1)%13]) for i in range(13)),'Q not F-legal');need(all(F(x,y) for p in mf for x,y in (p,)),'matching edge not F-legal')
    selected_rows=[];pools=[];losses=[];edges=[];ledgers=[]
    for q in (qf,qr):
        roots,ps=selected(q,mf,SAT,ef);need(len(roots)==1 and roots[0]['support']=='V' and roots[0]['root']==10 and roots[0]['weight']=='1/4','R25 selector is not unique V@10')
        need(len(ps)==4,'R25 pool count');selected_rows.append(roots);pools.append(ps)
    same_pool_keys(pools[0],pools[1])
    h_by_pool={k:sum((Q(roots[0]['weight']) for roots,ps in zip(selected_rows,pools) if k in ps),Q(0)) for k in pools[0]}
    need(set(h_by_pool.values())=={Q(1,2)},'R25 per-pool h not derived as two 1/4 source weights')
    for sid,q in enumerate((qf,qr)):
        st=stats(q,mf,ef);need((st['D_I'],st['K'],st['W'],st['f_s'])==(130,Q(93,47),Q(195,94),Q(1,130)),'source statistics mismatch')
        ls=[ledger(k,h_by_pool[k]) for k in pools[sid]];need(all(x==ls[0] for x in ls),'four pool ledgers differ');need(ls[0]['H']==Q(1600058951,3176671680),'inverse H mismatch')
        loss=st['f_s']*sum((x['rho'] for x in ls),Q(0));need(loss>0,'nonpositive source loss');losses.append(loss);ledgers.append(ls);edges.extend(dispatch(q,mf,SAT,ef,loss,sid))
    same_pool_keys(pools[0],pools[1]);same_edge_mass(edges,losses)
    mult=Counter(x['key'] for x in edges);need(len(edges)==192 and len(mult)==96 and set(mult.values())=={2},'96 shared complete directed receiver keys')
    fsrc={(tuple(fr(x['source_key']['Q'])),mk(x['source_key']['matching']),fam(x['source_key']['retained_even'])) for x in artifact['source_rows']}
    fpool={(fr(x['pool_key']['root']),fam(x['pool_key']['odd_cycles']),fam(x['pool_key']['even_cycles']),mk(x['pool_key']['matching'])) for x in artifact['pool_keys']}
    frecv={(fr(x['receiver_key']['root']),fam(x['receiver_key']['odd_cycles']),fam(x['receiver_key']['even_cycles']),mk(x['receiver_key']['matching'])) for x in artifact['receiver_columns']}
    need(not ({(tuple(q),mk(mf),fam(ef)) for q in (qf,qr)} & fsrc),'source overlap with sealed fixed point');need(not (pools[0] & fpool),'pool overlap with sealed fixed point');need(not (set(mult) & frecv),'receiver overlap with sealed fixed point')
    return {'selected_roots':selected_rows,'pool_keys':[keyjson(k) for k in sorted(pools[0],key=repr)],'pool_ledgers':[[{k:str(v) if isinstance(v,Q) else v for k,v in x.items()} for x in row] for row in ledgers],'source_stats':{k:str(v) if isinstance(v,Q) else v for k,v in stats(qf,mf,ef).items()},'source_losses':[str(x) for x in losses],'r52_edges':[{'receiver_key':keyjson(x['key']),'root':ser(x['root']),'endpoint_order':x['endpoint_order'],'direction':x['direction'],'source_index':x['source_index'],'weight':str(x['weight'])} for x in edges],'distinct_receiver_keys':len(mult),'multiplicity_histogram':dict(Counter(mult.values())),'per_source_mass':[str(sum((x['weight'] for x in edges if x['source_index']==i),Q(0))) for i in range(2)]}
def main(a):
    z=zipfile.ZipFile(a.artifact)
    with z.open('r62-t10-independent-fixed-point.json') as f:raw=f.read()
    need(hashlib.sha256(raw).hexdigest()=='21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78','fixed input JSON SHA mismatch');artifact=json.loads(raw)
    qf=(10,0)+tuple(('o',i) for i in range(10))+(11,);qr=(10,11)+tuple(('o',i) for i in reversed(range(10)))+(0,);m=((5,6),(7,9),(('o',20),('o',21)));e=((('o',12),('o',13),('o',14),('o',15)),)
    report=verify((qf,m,e,qr,m,e),artifact);controls=[];badm=((5,6),(7,9),(('o',20),('o',22)))
    for label,args,reason in [('mutated_matching',(qf,badm,e,qr,badm,e),'matching does not match §70.3'),('mutated_Q_direction',(qf,m,e,(10,11)+tuple(('o',i) for i in range(10))+(0,),m,e),'reverse Q mismatch')]:
        try:verify(args,artifact)
        except ValueError as ex:need(reason in str(ex),label+' wrong rejection');controls.append({'name':label,'rejected':str(ex)})
        else:raise AssertionError(label+' accepted')
    edges=[{'source_index':x['source_index'],'weight':Q(x['weight'])} for x in report['r52_edges']];same_edge_mass(edges,[Q(x) for x in report['source_losses']]);bad=[dict(x) for x in edges];bad[0]['weight']+=Q(1,100)
    try:same_edge_mass(bad,[Q(x) for x in report['source_losses']])
    except ValueError as ex:controls.append({'name':'mutated_edge_weight','rejected':str(ex)})
    else:raise AssertionError('edge-weight mutation accepted')
    one=next(iter(selected(qf,m,SAT,e)[1]));bad_even=fam([one[2][0],tuple(reversed(one[2][1]))]);changed=(one[0],one[1],bad_even,one[3]);badp=set(selected(qf,m,SAT,e)[1]);badp.remove(one);badp.add(changed)
    try:same_pool_keys(badp,selected(qr,m,SAT,e)[1])
    except ValueError as ex:controls.append({'name':'mutated_pool_orientation','rejected':str(ex)})
    else:raise AssertionError('pool-orientation mutation accepted')
    report['negative_controls']=controls;report['artifact_member_sha256']=hashlib.sha256(raw).hexdigest();out=json.dumps(report,sort_keys=True,separators=(',',':')).encode()+b'\n';Path(a.output).write_bytes(out)
    print('V70_7_NEW_RECONSTRUCTION=PASS');print('source_stats='+json.dumps(report['source_stats'],sort_keys=True));print('pools=4; inverse_slots_per_pool=36; qualified_per_pool=36');print('r52_edges=192; distinct_directed_receiver_keys=96; multiplicity={2:96}');print('source_losses='+','.join(report['source_losses']));print('per_source_mass='+','.join(report['per_source_mass']));print('negative_controls='+json.dumps(controls,sort_keys=True));print('report_sha256='+hashlib.sha256(out).hexdigest());print('report_bytes='+str(len(out)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifact',required=True);p.add_argument('--output',required=True);main(p.parse_args())
