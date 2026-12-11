#!/usr/bin/env python3
"""Minimal repaired R25 closure entrypoint for the sealed 44-row OPEN seed."""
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
def pk(p): return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def mk(m): return tuple(sorted((pk(p) for p in m),key=lambda p:tuple(map(atom,p))))
def ck(c):
    c=tuple(map(fr,c));return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def cf(cs): return tuple(sorted((ck(c) for c in cs),key=repr))
def physical(t): return fr(t['root']),cf(t['odd_cycles']),cf(t['even_cycles']),mk(t['matching'])
def as_json(k):
    def s(x):return [s(y) for y in x] if isinstance(x,tuple) else x
    # Alphabetical field order matches the committed independent report.
    return {'even_cycles':[s(c) for c in k[2]],'matching':[s(p) for p in k[3]],'odd_cycles':[s(c) for c in k[1]],'root':s(k[0])}
def perfect(S):
    if not S:return [()]
    u=min(S);out=[]
    for v in sorted(S-{u}):
        if F(u,v):out.extend([((u,v),)+tail for tail in perfect(S-{u,v})])
    return out
def positive_signatures():
    # One canonical key shape for BOTH construction and lookup.
    by_key={}
    for name,C in C5.items():
        for root,weight in PD[name].items():
            matches=perfect(set(C)-{root});need(len(matches)==1,'nonunique deletion matching')
            key=(root,mk(matches[0]))
            need(key not in by_key,'duplicate positive signature')
            by_key[key]=(name,weight)
    need(len(by_key)==19,'positive signature count is not 19')
    return by_key
def forward(q,m,e,p):
    path=q[1:];out=[]
    for x,y in (tuple(p),tuple(p)[::-1]):
        if F(path[-1],x) and F(y,path[0]):
            cyc=tuple(path)+(x,y)
            for directed in (cyc,tuple(reversed(cyc))):
                t={'root':q[0],'odd_cycles':[list(c) for c in SAT],
                   'even_cycles':[list(c) for c in e]+[list(directed)],
                   'matching':[list(z) for z in m if pk(z)!=pk(p)]}
                out.append(physical(t))
    return out
def verify(row,row_number,selector):
    q=tuple(fr(v) for v in row['Q']);m=tuple(tuple(fr(v) for v in p) for p in row['matching']);e=tuple(tuple(fr(v) for v in c) for c in row['retained_even'])
    need(len(set(q))==len(q),'Q repeats vertex');qv=set(q);mv={v for p in m for v in p};ev={v for c in e for v in c}
    need(qv.isdisjoint(mv) and qv.isdisjoint(ev) and mv.isdisjoint(ev),'support overlap')
    need(all(F(q[i],q[(i+1)%len(q)]) for i in range(len(q))),'Q F-edge failure')
    need(all(F(p[0],p[1]) for p in m),'matching F-edge failure')
    need(all(F(c[i],c[(i+1)%len(c)]) for c in e for i in range(len(c))),'retained E F-edge failure')
    selected=[];outs=[]
    for i,root in enumerate(q):
        qr=q[i:]+q[:i]
        for j,p in enumerate(m):
            # FIX: construct and query the identical complete signature key.
            deletion_matching=mk(z for z in m if pk(z)!=pk(p))
            sig=selector.get((root,deletion_matching))
            if sig is None:continue
            name,w=sig;oo=forward(qr,m,e,p);selected.append((i,root,j,p,name,w,deletion_matching));outs.extend(oo)
    need(len(selected)==1,'expected exactly one positive R25 operation')
    i,root,j,p,name,w,residual=selected[0]
    need((i,root,name,w)==(0,10,'T',Q(1,2)),'selected operation is not T@10')
    need(p==( ('o',7),('o',8)) and residual==((0,8),(7,9)),'borrowed pair/deletion matching mismatch')
    need(len(outs)==4 and len(set(outs))==4,'expected four distinct complete directed outputs')
    stored={physical(x) for x in row['P_s']};need(len(stored)==1 and stored.issubset(set(outs)),'stored P_s is not generated output')
    return {'row':row_number,'selected_signature':[root,[list(x) for x in residual]],'support':name,'weight':str(w),
            'borrowed_pair':[list(x) if isinstance(x,tuple) else x for x in p],
            'outputs':[as_json(k) for k in outs]}
def rejected(label,row,selector):
    try: verify(row,0,selector)
    except ValueError as e:return {'name':label,'rejected':str(e)}
    raise AssertionError('negative control accepted: '+label)
def fnv(s):
    h=2166136261
    for b in s.encode('utf-8'):
        h^=b;h=(h*16777619)&0xffffffff
    return f'{h:08x}'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--artifact',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    with zipfile.ZipFile(a.artifact) as z: raw=z.read('all_pool_source_rows.json')
    need(hashlib.sha256(raw).hexdigest()==INPUT_SHA,'sealed input SHA mismatch')
    data=json.loads(raw);rows=[r for r in data['source_rows'] if r.get('status','').startswith('OPEN')]
    need(len(data['source_rows'])==44 and len(rows)==8,'expected exactly 44 rows / 8 OPEN')
    index=positive_signatures();results=[verify(row,i,index) for i,row in enumerate(rows)]
    # Both mutations re-enter verify(), not a side predicate.
    bad=json.loads(json.dumps(rows[0]));bad['matching'][1]=[7,8]
    bad2=json.loads(json.dumps(rows[0]));bad2['retained_even'][0]=list(reversed(bad2['retained_even'][0]))
    controls=[rejected('mutated_core_matching_7_9_to_7_8',bad,index),rejected('mutated_retained_C4_orientation',bad2,index)]
    keys=[k for r in results for k in r['outputs']];serialized=[json.dumps(k,separators=(',',':'),ensure_ascii=False) for k in keys]
    unique={s for s in serialized};need(len(keys)==32 and len(unique)==16,'expected 32 records / 16 complete directed keys')
    row_hashes=[[fnv(json.dumps(k,separators=(',',':'),ensure_ascii=False)) for k in r['outputs']] for r in results]
    report={'status':'PASS_REPAIRED_OPEN_SEED_CLOSURE','input_sha256':INPUT_SHA,'source_rows':44,'open_rows':8,
            'positive_signatures':len(index),'forward_records':len(keys),'distinct_complete_directed_keys':len(unique),
            'rows':results,'per_row_key_fingerprints_fnv1a32':row_hashes,'negative_controls':controls,
            'scope':'8 OPEN seed rows only; not the 5,760-source fixed point or 44,640 historical receiver scan'}
    out=(json.dumps(report,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode();Path(a.output).write_bytes(out)
    print(json.dumps({'status':report['status'],'counts':{'rows':44,'OPEN':8,'positive_signatures':19,'forward_records':32,'distinct_directed_keys':16},'per_row_key_fingerprints_fnv1a32':row_hashes,'negative_controls':controls,'output_bytes':len(out),'output_sha256':hashlib.sha256(out).hexdigest()},sort_keys=True))
if __name__=='__main__':main()
