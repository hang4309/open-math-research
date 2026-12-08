#!/usr/bin/env python3
"""Independent exclusion of the eight non-component R21 inverse sources from R25 pools."""
import hashlib,json,sys
from pathlib import Path
from fractions import Fraction as Q

FIXED_SHA='21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78'
REPORT_SHA='d90ddaf63d94614b501d9e282f44808ae46bf61179a1be0e9f57a024d0258e87'
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
CORE_F={tuple(sorted(e)) for e in {(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SUP={'T':(0,8,7,9,10),'U':(4,5,6,10,9),'V':(5,6,10,9,7),'W':(6,8,7,9,10),'X1':(4,5,11,10,9),'X2':(5,7,9,10,11)}
WT={'T':{9:Q(1,2),10:Q(1,2)},'U':{9:Q(1,2),10:Q(1,2)},'V':{7:Q(3,8),9:Q(3,8),10:Q(1,4)},'W':{6:Q(1,2),8:Q(1,2)},'X1':{v:Q(1,5) for v in SUP['X1']},'X2':{v:Q(1,5) for v in SUP['X2']}}

def fail(s):raise SystemExit('R25_EXCLUSION_REJECT: '+s)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fr(x):return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x):return (isinstance(x,str),str(x))
def adj(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=='o':return (isinstance(y,tuple) and y and y[0]=='o') or (isinstance(y,int) and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=='o':return isinstance(x,int) and 0<=x<12
    return False
def ep(p):return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def mm(m):return tuple(sorted((ep(p) for p in m),key=repr))
def rot(c):
    c=tuple(map(fr,c));return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def fam(cs):return tuple(sorted((rot(c) for c in cs),key=repr))
def sk(odd,m,e):return (fam(odd),mm(m),fam(e))
def serialize(x):return [serialize(y) for y in x] if isinstance(x,tuple) else x
def pm(left):
    if not left:return [()]
    u=min(left);out=[]
    for v in sorted(left-{u}):
        if adj(u,v):out.extend([((u,v),)+tail for tail in pm(left-{u,v})])
    return out
def signatures():
    out={}
    for name,C in SUP.items():
        for root,w in WT[name].items():
            ms=pm(set(C)-{root})
            if len(ms)!=1:fail('nonunique positive R25 deletion matching')
            key=(root,mm(ms[0]))
            if key in out:fail('positive R25 signature collision')
            out[key]={'support':name,'weight':str(w),'matching':[list(e) for e in mm(ms[0])]}
    return out
def main(fixed_path,report_path,out_path):
    if sha(fixed_path)!=FIXED_SHA:fail('fixed-point SHA mismatch')
    if sha(report_path)!=REPORT_SHA:fail('accepted independent report SHA mismatch')
    fixed=json.load(open(fixed_path));report=json.load(open(report_path))
    if len(fixed['source_rows'])!=5760:fail('internal source row universe is not 5760')
    imap={}
    for row in fixed['source_rows']:
        s=row['source_key'];q=tuple(map(fr,s['Q']));M=tuple(tuple(map(fr,p)) for p in s['matching']);E=tuple(tuple(map(fr,c)) for c in s['retained_even'])
        k=sk((q,)+SAT,M,E)
        if k in imap:fail('duplicate complete internal source key')
        imap[k]=row['source_id']
    if len(imap)!=5760:fail('internal full source-key map cardinality')
    sig=signatures();stored={}
    for z in fixed['derived_positive_root_signatures']['rows']:
        stored[(z['root'],mm(z['deletion_matching']))]={'support':z['support'],'weight':z['per_direction_weight'],'matching':[list(e) for e in mm(z['deletion_matching'])]}
    if len(sig)!=19 or sig!=stored:fail('independently reconstructed 19-signature R25 table differs from fixed point')
    selected=report['selected_inverse_slots']
    if len(selected)!=36:fail('selected receiver inverse slot table is not 36')
    active=[z for z in selected if z['endpoint_legal'] and z['selected_R21_source']]
    if len(active)!=10:fail('selected legal inverse source count is not 10')
    matched=[];unmatched=[]
    for z in active:
        s=z['complete_source_key'];key=sk(s['odd_cycles'],s['matching'],s['retained_even']);sid=imap.get(key)
        row={'slot':{'component':z['component'],'length':z['length'],'edge_index':z['edge_index'],'direction':z['direction'],'block':z['block']},
             'complete_source_key':s,'K':z['K'],'W':z['W'],'f_st':z['f_st'],'internal_source_id':sid}
        if sid is not None:matched.append(row)
        else:
            Qcycle=tuple(map(fr,s['odd_cycles'][0]));M=tuple(tuple(map(fr,p)) for p in s['matching']);routes=[]
            for root in Qcycle:
                for pair in M:
                    residual=mm(p for p in M if ep(p)!=ep(pair))
                    sigrow=sig.get((root,residual))
                    if sigrow is not None:routes.append({'root':serialize(root),'borrowed_pair':serialize(pair),'signature':sigrow})
            if routes:fail('an unmatched selected inverse source has a positive R25 route')
            if len(Qcycle)!=3 or Qcycle[0]!=3:fail('unexpected unmatched inverse source shape')
            row.update({'Q_length':len(Qcycle),'R25_positive_routes':routes,'R25_P_s_count':0,'R25_withdrawal_upper':'0'})
            unmatched.append(row)
    if sorted(x['internal_source_id'] for x in matched)!=[3264,4806]:fail('internal source intersection is not exactly 3264/4806')
    if len(unmatched)!=8:fail('unmatched selected legal inverse source count is not eight')
    if any(x['R25_P_s_count']!=0 for x in unmatched):fail('unmatched R25 pool count is nonzero')
    result={'schema':'r62-first-tight-r25-exclusion-v1','input_sha256':{'fixed_point':FIXED_SHA,'independent_first_tight_report':REPORT_SHA},
      'internal_source_universe':{'source_rows':5760,'unique_complete_source_keys':len(imap)},
      'positive_R25_signature_universe':{'independently_reconstructed_count':len(sig),'matches_fixed_point_table':True},
      'selected_legal_inverse_slots':10,'matched_internal_source_rows':matched,'unmatched_internal_source_rows':unmatched,
      'conclusion':'The eight selected legal inverse source keys absent from the 5,760-row internal component have no positive R25 root/deleted-matching signature, hence P_s is empty and their R25 withdrawal is exactly zero. This does not bound other external operation families or R52 competition.'}
    Path(out_path).write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n')
    print('R25_EXCLUSION_ACCEPT',json.dumps({'internal_sources':5760,'positive_signatures':19,'matched_sources':[3264,4806],
      'unmatched_selected_legal_sources':8,'unmatched_R25_P_s_count':0,'R25_withdrawal_upper':'0'},sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)!=4:fail('usage fixedpoint.json independent-report.json output.json')
    main(*sys.argv[1:])
