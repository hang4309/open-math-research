#!/usr/bin/env python3
"""Expand the 16 minimum-S_W columns from the two accepted 80-key source pairs.
Uses only the separately committed independent first-tight verifier primitives;
no production or audited producer module is imported.
"""
import hashlib,json,sys
from pathlib import Path
from fractions import Fraction as Q
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round62_first_tight_column'))
import verify_first_tight_column as v
FIXED_SHA='21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78'
FIRST_REPORT_SHA='d90ddaf63d94614b501d9e282f44808ae46bf61179a1be0e9f57a024d0258e87'
R21_REPAIR_SHA='73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02'
BACKWARD_SHA='75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1'
SUP={'T':(0,8,7,9,10),'U':(4,5,6,10,9),'V':(5,6,10,9,7),'W':(6,8,7,9,10),'X1':(4,5,11,10,9),'X2':(5,7,9,10,11)}
WT={'T':{9:Q(1,2),10:Q(1,2)},'U':{9:Q(1,2),10:Q(1,2)},'V':{7:Q(3,8),9:Q(3,8),10:Q(1,4)},'W':{6:Q(1,2),8:Q(1,2)},'X1':{z:Q(1,5) for z in SUP['X1']},'X2':{z:Q(1,5) for z in SUP['X2']}}
def reject(s):raise SystemExit('TIGHT16_REJECT: '+s)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pm(L):
    if not L:return [()]
    u=min(L);out=[]
    for z in sorted(L-{u}):
        if v.adjacent(u,z):out += [((u,z),)+tail for tail in pm(L-{u,z})]
    return out
def r25_signatures():
    out={}
    for name,C in SUP.items():
        for root,w in WT[name].items():
            ms=pm(set(C)-{root})
            if len(ms)!=1:reject('nonunique positive R25 deletion matching')
            key=(root,v.matching_key(ms[0]))
            if key in out:reject('positive R25 signature collision')
            out[key]=(name,w)
    return out
def source_data(row):
    s=row['source_key'];q=tuple(map(v.fr,s['Q']));M=tuple(tuple(map(v.fr,p)) for p in s['matching']);E=tuple(tuple(map(v.fr,c)) for c in s['retained_even']);odd=(q,)+v.SAT
    fwd=[]
    for ci,C in enumerate(odd):
        for pos in range(len(C)):
            for pair in M:fwd.extend(v.forward(odd,ci,pos,M,E,pair))
    return row,s,q,M,E,odd,fwd
def inverse_cached(target,cache):
    root=v.fr(target['root']);EV=tuple(tuple(map(v.fr,c)) for c in target['even_cycles'])
    M=tuple(tuple(map(v.fr,p)) for p in target['matching']);O=tuple(tuple(map(v.fr,c)) for c in target['odd_cycles']);out=[]
    for ci,R in enumerate(EV):
        E=tuple(c for j,c in enumerate(EV) if j!=ci);L=len(R)
        for j in range(L):
            block=(R[j],R[(j+1)%L]);path=tuple(R[(j+2+k)%L] for k in range(L-2))
            legal=v.adjacent(root,path[0]) and v.adjacent(root,path[-1])
            for direction in (0,1):
                q=(root,)+(path if direction==0 else tuple(reversed(path)));M0=M+(block,);O0=(q,)+O
                sk=v.source_key(O0,M0,E)
                if sk not in cache:cache[sk]=v.metrics(O0,M0,E)
                K,W,ch=cache[sk];beta=ch[0]['beta'];selected=legal and K>=1 and W>=1
                out.append({'component':ci,'length':L,'edge_index':j,'direction':direction,'block':block,'even_cycle':R,
                    'Q':q,'M':M0,'E':E,'odd_cycles':O0,'source':sk,'legal':legal,'K':K,'W':W,'beta':beta,
                    'f':beta/W if selected else Q(0),'selected':selected})
    return out
def slot_json(z,internal,sealed):
    src={'odd_cycles':[v.serial(c) for c in z['odd_cycles']], 'matching':v.serial(z['M']),
         'retained_even':[v.serial(c) for c in z['E']]}
    return {'component':z['component'],'length':z['length'],'edge_index':z['edge_index'],'direction':z['direction'],
      'block':v.serial(z['block']),'even_cycle':v.serial(z['even_cycle']),'complete_source_key':src,
      'endpoint_legal':z['legal'],'K':str(z['K']),'W':str(z['W']),'beta':str(z['beta']),
      'selected_R21_source':z['selected'],'f_st':str(z['f']),
      'internal_source_id':None if z['source'] not in internal else internal[z['source']]['source_id'],
      'sealed_720_source_id':None if z['source'] not in sealed else sealed[z['source']]['source_id']}
def main(fixed_path,first_path,r21_path,back_path,out_path):
    for p,h,label in ((fixed_path,FIXED_SHA,'fixed point'),(first_path,FIRST_REPORT_SHA,'first tight report'),
                      (r21_path,R21_REPAIR_SHA,'R21 repair'),(back_path,BACKWARD_SHA,'backward receipt')):
        if sha(p)!=h:reject(label+' SHA mismatch')
    fixed=json.load(open(fixed_path));first=json.load(open(first_path));r21=json.load(open(r21_path));back=json.load(open(back_path))
    internal={};sealed={}
    for row in fixed['source_rows']:
        s=row['source_key'];q=tuple(map(v.fr,s['Q']));M=tuple(tuple(map(v.fr,p)) for p in s['matching']);E=tuple(tuple(map(v.fr,c)) for c in s['retained_even']);k=v.source_key((q,)+v.SAT,M,E)
        if k in internal:reject('duplicate complete internal source key')
        internal[k]=row
    for row in fixed['zero_ordinary_root_long_rows']['rows']:
        s=row['source_key'];q=tuple(map(v.fr,s['Q']));M=tuple(tuple(map(v.fr,p)) for p in s['matching']);E=tuple(tuple(map(v.fr,c)) for c in s['retained_even']);k=v.source_key((q,)+v.SAT,M,E)
        if k in sealed:reject('duplicate complete sealed source key')
        sealed[k]=row
    if len(internal)!=5760 or len(sealed)!=720:reject('source universe cardinality')
    active={v.physical_key(p['pool_key']):p for p in fixed['pool_keys']}
    shared={v.physical_key(r['target_key']):r['receiver_index'] for r in back['receiver_columns']}
    if set(shared.values())!={76,77}:reject('backward shared receiver index set')
    sig=r25_signatures();stored={(z['root'],v.matching_key(z['deletion_matching'])):(z['support'],Q(z['per_direction_weight'])) for z in fixed['derived_positive_root_signatures']['rows']}
    if len(sig)!=19 or sig!=stored:reject('independent R25 19-signature table mismatch')
    frows=first['all_80_columns']
    if len(frows)!=80 or len({v.physical_key(z['physical_key']) for z in frows})!=80:reject('first 80-key candidate set')
    fmin=[z for z in frows if Q(z['SW'])==Q(3271,20210)]
    if len(fmin)!=8 or first['candidate_scan']['minimum_SW']!='3271/20210':reject('first-family minimum set')
    fkeys=[z['physical_key'] for z in sorted(fmin,key=lambda z:v.canonical_key_json(v.physical_key(z['physical_key'])))]
    rrows=r21['receiver_columns'];rkeys={v.physical_key(z['target_key']) for z in rrows}
    if len(rrows)!=82 or len(rkeys)!=82:reject('accepted R21 82-column key set')
    second=[z for z in rrows if v.physical_key(z['target_key']) not in shared]
    if len(second)!=80:reject('second 80-key candidate set')
    for row in second:
        slots0=row['inverse_source_intersections']
        if len(slots0)!=36:reject('second-family inverse-slot coverage')
        B=sum((Q(z['beta']) for z in slots0),Q(0))
        S0=(1-B)+sum((Q(z['beta']) for z in slots0 if not z['endpoint_legal']),Q(0))
        SK=sum((Q(z['beta']) for z in slots0 if z['endpoint_legal'] and not z['selected_R21_source']),Q(0))
        SW=sum((Q(z['beta'])*(1-1/Q(z['W_s'])) for z in slots0 if z['endpoint_legal'] and z['selected_R21_source']),Q(0))
        H=sum((Q(z['f_st']) for z in slots0 if z['endpoint_legal'] and z['selected_R21_source']),Q(0))
        col=row['column']
        if (H,S0,SK,SW)!=(Q(col['H']),Q(col['S0']),Q(col['SK']),Q(col['SW'])) or H+S0+SK+SW!=1:
            reject('second-family stored 36-slot column arithmetic')
    smin=[z for z in second if Q(z['column']['SW'])==Q(3271,20210)]
    if len(smin)!=8:reject('second-family minimum set')
    skeys=[z['target_key'] for z in sorted(smin,key=lambda z:v.canonical_key_json(v.physical_key(z['target_key'])))]
    source={}
    for sid in (3240,3264,4302,4806):
        row,s,q,M,E,odd,fwd=source_data(next(z for z in fixed['source_rows'] if z['source_id']==sid))
        pool=[z for z in fwd if z[0] in active];exits=[z for z in fwd if z[0] not in active]
        K,W,ch=v.metrics(odd,M,E)
        if len(fwd)!=86 or len({z[0] for z in fwd})!=86 or len(pool)!=4 or len(exits)!=82:reject('four-source forward partition')
        if (K,W,ch[0]['beta']/W)!=(Q(51,47),Q(129,94),Q(1,86)) or Q(row['source_loss'])!=Q(2,43):reject('four-source row profile')
        if not all(Q(active[z[0]]['h_t'])==1 and Q(active[z[0]]['rho_t'])==1 for z in pool):reject('four-source pool occupancy')
        source[sid]={'row':row,'fwd':fwd,'exits':exits,'pool_ids':sorted(active[z[0]]['pool_id'] for z in pool)}
    if {z[0] for z in source[3264]['exits']}!={z[0] for z in source[4806]['exits']}:reject('first source-pair exit-set identity')
    if {z[0] for z in source[3240]['exits']}!={z[0] for z in source[4302]['exits']}:reject('second source-pair exit-set identity')
    cross={z[0] for z in source[3264]['exits']}&{z[0] for z in source[3240]['exits']}
    if set(cross)!=set(shared):reject('cross-pair shared key identity')
    fset={v.physical_key(z['physical_key']) for z in frows}
    sset={v.physical_key(z['target_key']) for z in second}
    if fset!={z[0] for z in source[3264]['exits']}-set(shared):reject('first 80-key set not generated by source 3264')
    if sset!={z[0] for z in source[3240]['exits']}-set(shared):reject('second 80-key set not generated by source 3240')
    allkeys=[v.physical_key(k) for k in fkeys+skeys]
    if len(allkeys)!=16 or len(set(allkeys))!=16:reject('16 tight physical keys are not distinct')
    oldmap={};oldcount={}
    for edge in fixed['actual_recovery_edges']:
        k=v.physical_key(edge['receiver_key']);oldmap[k]=oldmap.get(k,Q(0))+Q(edge['per_exit_restore']);oldcount[k]=oldcount.get(k,0)+1
    cache={};columns=[]
    for key in allkeys:
        target=v.key_object(key);slots=inverse_cached(target,cache)
        if len(slots)!=36:reject('tight column inverse slot count')
        B=sum((z['beta'] for z in slots),Q(0))
        S0=(1-B)+sum((z['beta'] for z in slots if not z['legal']),Q(0))
        SK=sum((z['beta'] for z in slots if z['legal'] and not z['selected']),Q(0))
        SW=sum((z['beta']*(1-1/z['W']) for z in slots if z['legal'] and z['selected']),Q(0))
        H=sum((z['f'] for z in slots if z['legal'] and z['selected']),Q(0))
        if H+S0+SK+SW!=1 or H!=Q(91,215) or SW!=Q(3271,20210):reject('tight column exact decomposition')
        selected=[z for z in slots if z['legal'] and z['selected']]
        if len(selected)!=10:reject('tight column selected-slot count')
        ids=sorted({internal[z['source']]['source_id'] for z in selected if z['source'] in internal})
        family=[3240,4302] if ids==[3240,4302] else [3264,4806]
        if ids!=family:reject('tight column selected source intersection')
        unmatched=[]
        for z in selected:
            if z['source'] in internal:continue
            Qcycle=z['Q'];routes=[]
            for root in Qcycle:
                for pair in z['M']:
                    residual=v.matching_key(p for p in z['M'] if v.edge_pair(p)!=v.edge_pair(pair))
                    if (root,residual) in sig:routes.append((root,pair,sig[(root,residual)]))
            if routes or len(Qcycle)!=3 or not isinstance(Qcycle[0],int):reject('unmatched short inverse source has R25 positive route')
            unmatched.append({'complete_source_key':{'odd_cycles':[v.serial(c) for c in z['odd_cycles']],
              'matching':v.serial(z['M']),'retained_even':[v.serial(c) for c in z['E']]},
              'Q_length':3,'K':str(z['K']),'W':str(z['W']),'f_st':str(z['f']),
              'R25_positive_routes':[],'R25_P_s_count':0,'R25_withdrawal':'0'})
        if len(unmatched)!=8:reject('tight column does not have eight R25-excluded short sources')
        for sid in family:
            hits=[z for z in source[sid]['fwd'] if z[0]==key]
            if len(hits)!=1:reject('matched source forward target multiplicity')
        old=oldmap.get(key,Q(0));incoming=oldcount.get(key,0)
        if old!=0 or incoming!=0:reject('tight column old incoming recovery')
        increment=Q(2,1763);remaining=SW-increment;component=1-H-increment
        if remaining!=Q(3097,19270) or component!=Q(118,205):reject('tight column conditional capacity arithmetic')
        c4=next(c for c in key[2] if len(c)==4);c4core=sum(isinstance(z,int) and 0<=z<12 for z in c4)
        e=max(len(c) for c in key[2] if len(c)>4);root=key[0]
        if c4core!=0 or e!=14 or not isinstance(root,int):reject('R52 geometry classification')
        slot_rows=[slot_json(z,internal,sealed) for z in slots]
        columns.append({'physical_key_sha256':hashlib.sha256(v.canonical_key_json(key).encode()).hexdigest(),
          'physical_key':v.key_object(key),'root':root,'H':str(H),'S0':str(S0),'SK':str(SK),'SW':str(SW),
          'formal_slots':36,'endpoint_legal_slots':sum(z['legal'] for z in slots),'selected_legal_slots':10,
          'matched_source_ids':family,'unmatched_short_sources':unmatched,'inverse_slots':slot_rows,
          'old_Delta':'0','old_incoming':0,'known_R50_increment':'2/1763',
          'remaining_SW_conditioned_on_two_sources':'3097/19270','component_remaining_conditioned_on_two_sources':'118/205',
          'R52_short_applicable':False,'R52_long_applicable':False,'R52_upper':'NOT_ESTABLISHED'})
    result={'schema':'r62-tight-16-column-expansion-v1','input_sha256':{'fixed_point':FIXED_SHA,'first_tight_report':FIRST_REPORT_SHA,
      'r21_repair':R21_REPAIR_SHA,'backward_receipt':BACKWARD_SHA},
      'candidate_families':{'first_pair':[3264,4806],'first_pair_candidates':80,'first_pair_minimum_count':8,
        'second_pair':[3240,4302],'second_pair_candidates':80,'second_pair_minimum_count':8,
        'shared_receivers':[76,77],'all_16_physical_keys_distinct':True,'minimum_SW':'3271/20210'},
      'source_profile':{'K':'51/47','W':'129/94','f_s':'1/86','loss':'2/43','distinct_exits':82,'per_exit':'1/1763',
        'P_s_pool_ids_by_source':{str(sid):source[sid]['pool_ids'] for sid in source}},
      'R25_signature_count':19,'R25_signature_table_matches_fixedpoint':True,'columns':columns,
      'scope':'Across these 16 minimum-S_W columns, the only selected R21 inverse sources with positive R25 routes are the two corresponding known source rows. The other eight selected short inverse sources per column have empty R25 P_s and zero R25 withdrawal. This does not bound other external operation families; R52 upper remains NOT_ESTABLISHED.'}
    Path(out_path).write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n')
    print('TIGHT16_ACCEPT',json.dumps({'columns':16,'minimum_SW':'3271/20210','source_pairs':[[3264,4806],[3240,4302]],
      'all_16_distinct':True,'slots_per_column':36,'selected_per_column':10,'R25_excluded_short_sources_per_column':8,
      'known_increment_per_column':'2/1763','conditional_SW_remainder':'3097/19270','R52_upper':'NOT_ESTABLISHED'},sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)!=6:reject('usage fixedpoint.json first-tight-report.json r21-repair.json backward.json output.json')
    main(*sys.argv[1:])
