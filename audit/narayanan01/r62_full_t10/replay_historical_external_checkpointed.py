#!/usr/bin/env python3
"""Checkpointed replay of the archived historical external scanner predicate.

Imports the byte-exact archived original mathematical module and uses its
ledger(), source_key(), selected_pool_hits(), and target_json_key(). The row
predicate matches external_receiver_competition_scan.py. Outputs complete
external source keys, P_s sets, and qualified receiver row/slot links.
"""
import argparse, collections, gzip, hashlib, importlib.util, json, sqlite3, time
from pathlib import Path

BASE=Path('/mnt/data/r62-r62-recovered')
ORIGINAL=BASE/'audit_r62_full_t10_pool_closure.py'
TSV=Path('/mnt/data/r62-norm2-seed-1/receiver_targets.tsv')
CLOSURE=Path('/mnt/data/r62-norm2-seed-1/pool_source_closure.json.gz')
EDGES=Path('/mnt/data/r62-norm2-seed-1/source_receiver_edges.jsonl.gz')
EXPECTED={
 'original_module_bytes':24493,
 'original_module_sha256':'7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328',
 'scanner_bytes':4475,
 'scanner_sha256':'9aea350199536407487fab40c579cd7d1b5c55e7c85bd34a453e3866d299c7b3',
 'receiver_bytes':2979360,
 'receiver_sha256':'d25c38b2ee7e4205ec5d1fcfffa6b022a32f5793eb79bba0e9449880d94b9503',
 'closure_sha256':'7b598b3c2ccad669f648b6d7b94d81eebc61e80ac5b69213416e3bf4f05b32cb',
 'edges_sha256':'b86fe621d9b2a397ed5851e60a5b045741edc3f00ef84592f3b50abf7e88344f',
}
def sha(p):
 h=hashlib.sha256(); n=0
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b); n+=len(b)
 return n,h.hexdigest()
def jdump(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def vertex(i):
 if 0<=i<12:return i
 if 12<=i<23:return ('o',i-12)
 if 23<=i<43:return 1000+i-23
 raise AssertionError(i)
def initdb(db):
 db.executescript('''
 CREATE TABLE IF NOT EXISTS chunks(start INTEGER PRIMARY KEY,end INTEGER NOT NULL,formal INTEGER,qualified INTEGER,pool_inc INTEGER,external_inc INTEGER);
 CREATE TABLE IF NOT EXISTS qualified_sources(sk TEXT PRIMARY KEY);
 CREATE TABLE IF NOT EXISTS pool_sources(sk TEXT PRIMARY KEY);
 CREATE TABLE IF NOT EXISTS external_sources(sk TEXT PRIMARY KEY,source_json TEXT NOT NULL,hits_json TEXT NOT NULL,in_closure INTEGER NOT NULL,same_P INTEGER NOT NULL,reasons_json TEXT NOT NULL,first_row INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS external_incidences(sk TEXT NOT NULL,row_no INTEGER NOT NULL,slot_no INTEGER NOT NULL,target_json TEXT NOT NULL,slot_json TEXT NOT NULL,PRIMARY KEY(sk,row_no,slot_no));
 CREATE TABLE IF NOT EXISTS per_column(n INTEGER PRIMARY KEY,count INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS hit_supports(name TEXT PRIMARY KEY,count INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS hit_roots(root TEXT PRIMARY KEY,count INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS edge_pool_sources(sk TEXT PRIMARY KEY);
 ''')
 db.commit()
def bump(db,table,key,n=1):
 col={'per_column':'n','hit_supports':'name','hit_roots':'root'}[table]
 db.execute(f'INSERT INTO {table}({col},count) VALUES(?,?) ON CONFLICT({col}) DO UPDATE SET count=count+excluded.count',(key,n))
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--db',required=True);ap.add_argument('--start',type=int,required=True);ap.add_argument('--end',type=int,required=True);ap.add_argument('--final-jsonl',default=None)
 args=ap.parse_args();t0=time.time()
 identities={str(ORIGINAL):sha(ORIGINAL),str(TSV):sha(TSV),str(CLOSURE):sha(CLOSURE),str(EDGES):sha(EDGES)}
 assert identities[str(ORIGINAL)]==(EXPECTED['original_module_bytes'],EXPECTED['original_module_sha256'])
 assert identities[str(TSV)]==(EXPECTED['receiver_bytes'],EXPECTED['receiver_sha256'])
 assert identities[str(CLOSURE)][1]==EXPECTED['closure_sha256']
 assert identities[str(EDGES)][1]==EXPECTED['edges_sha256']
 spec=importlib.util.spec_from_file_location('r62',ORIGINAL);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 closure=json.load(gzip.open(CLOSURE,'rt'))
 source_set={mod.source_key(tuple(mod.freeze(v) for v in x['Q']),tuple(tuple(mod.freeze(v) for v in p) for p in x['matching']),tuple(tuple(mod.freeze(v) for v in c) for c in x['retained_even'])) for x in closure['sources']}
 pool_set={mod.target_json_key(x['target']) for x in closure['pools']}
 closure_map={mod.source_key(tuple(mod.freeze(v) for v in x['Q']),tuple(tuple(mod.freeze(v) for v in p) for p in x['matching']),tuple(tuple(mod.freeze(v) for v in c) for c in x['retained_even'])):{mod.target_json_key(t) for t in x['pool_keys']} for x in closure['sources']}
 edge_by_target=collections.defaultdict(set)
 with gzip.open(EDGES,'rt') as f:
  for line in f:
   x=json.loads(line)
   sk=mod.source_key(tuple(mod.freeze(v) for v in x['source']['Q']),tuple(tuple(mod.freeze(v) for v in p) for p in x['source']['matching']),tuple(tuple(mod.freeze(v) for v in c) for c in x['source']['retained_even']))
   edge_by_target[mod.target_json_key(x['receiver'])].add(sk)
 rows=TSV.read_text().splitlines();assert len(rows)==44640
 assert 1<=args.start<=args.end<=len(rows)
 db=sqlite3.connect(args.db);initdb(db);db.execute('PRAGMA synchronous=OFF')
 for chunk_start in range(args.start,args.end+1,1000):
  chunk_end=min(args.end,chunk_start+999)
  if db.execute('SELECT 1 FROM chunks WHERE start=?',(chunk_start,)).fetchone():
   print(json.dumps({'checkpoint_skipped':[chunk_start,chunk_end]}),flush=True);continue
  if db.execute('SELECT 1 FROM chunks WHERE NOT(end<? OR start>?)',(chunk_start,chunk_end)).fetchone():raise SystemExit('chunk overlaps committed range')
  db.execute('BEGIN');formal=qualified=pool_inc=external_inc=0
  for ix in range(chunk_start,chunk_end+1):
   line=rows[ix-1];v=list(map(int,line.split()));assert len(v)==26
   target={'root':vertex(v[0]),'odd_cycles':[list(c) for c in mod.SATELLITES],
    'even_cycles':[[vertex(x) for x in v[1:5]],[vertex(x) for x in v[5:19]]],
    'matching':[[vertex(x) for x in v[19:21]],[vertex(x) for x in v[21:23]]]}
   tk=mod.target_json_key(target);inv,_=mod.ledger(target);formal+=len(inv);this_pool=set()
   for si,slot in enumerate(inv):
    if not slot['qualified']:continue
    qualified+=1;sk=mod.source_key(slot['Q'],slot['matching'],slot['retained_even']);sktxt=jdump(mod.source_json(sk))
    db.execute('INSERT OR IGNORE INTO qualified_sources(sk) VALUES(?)',(sktxt,))
    hits=mod.selected_pool_hits(slot['Q'],slot['matching'],slot['retained_even'])
    if not hits:continue
    pool_inc+=1;this_pool.add(sktxt);db.execute('INSERT OR IGNORE INTO pool_sources(sk) VALUES(?)',(sktxt,))
    for hit in hits:
     bump(db,'hit_supports',mod.POOL_SPECS.get((hit[0],hit[3]),'unknown'));bump(db,'hit_roots',str(hit[0]))
    # Exact predicate from the archived external_receiver_competition_scan.py.
    external=(sk not in source_set or not hits<=pool_set or len(hits)!=4 or (sk in closure_map and hits!=closure_map[sk]))
    if external:
     external_inc+=1
     reasons={'not_in_seed_source_set':sk not in source_set,'hits_not_subset_seed_pools':not hits<=pool_set,'hit_count_not_four':len(hits)!=4,'closure_P_s_mismatch':sk in closure_map and hits!=closure_map[sk]}
     hit_json=jdump([mod.key_to_json(h) for h in sorted(hits,key=repr)])
     db.execute('INSERT OR IGNORE INTO external_sources VALUES(?,?,?,?,?,?,?)',(sktxt,sktxt,hit_json,int(sk in source_set),int(sk in closure_map and hits==closure_map[sk]),jdump(reasons),ix))
     slot_json=jdump({'Q':mod.thaw(slot['Q']),'matching':mod.thaw(slot['matching']),'retained_even':mod.thaw(slot['retained_even']),'legal':slot['legal'],'D_I':slot['D_I'],'beta':str(slot['beta']),'K':str(slot['K']),'W':str(slot['W']),'f_s':str(slot['f_s'])})
     db.execute('INSERT OR IGNORE INTO external_incidences VALUES(?,?,?,?,?)',(sktxt,ix,si,jdump(mod.key_to_json(tk)),slot_json))
   bump(db,'per_column',len(this_pool))
   for esk in edge_by_target.get(tk,set()):db.execute('INSERT OR IGNORE INTO edge_pool_sources(sk) VALUES(?)',(jdump(mod.source_json(esk)),))
  db.execute('INSERT INTO chunks VALUES(?,?,?,?,?,?)',(chunk_start,chunk_end,formal,qualified,pool_inc,external_inc));db.commit()
  print(json.dumps({'checkpoint':[chunk_start,chunk_end],'formal_slots':formal,'qualified':qualified,'pool_incidences':pool_inc,'external_incidences':external_inc,'unique_external_sources':db.execute('SELECT count(*) FROM external_sources').fetchone()[0],'elapsed_seconds':round(time.time()-t0,2)},sort_keys=True),flush=True)
 if args.final_jsonl:
  ranges=db.execute('SELECT start,end FROM chunks ORDER BY start').fetchall()
  if not ranges or ranges[0][0]!=1 or ranges[-1][1]!=44640 or any(ranges[i][1]+1!=ranges[i+1][0] for i in range(len(ranges)-1)):raise SystemExit('incomplete or gapped chunks')
  out=Path(args.final_jsonl);import io
  with out.open('wb') as rawout:
   with gzip.GzipFile(filename='',mode='wb',fileobj=rawout,mtime=0,compresslevel=6) as gz:
    f=io.TextIOWrapper(gz,encoding='utf-8',newline='\\n')
    for row in db.execute('SELECT sk,source_json,hits_json,in_closure,same_P,reasons_json,first_row FROM external_sources ORDER BY sk'):
     sk,src,hits,inc,same,reasons,first=row
     links=[{'receiver_row':x[0],'slot_index':x[1],'target':json.loads(x[2]),'inverse_slot':json.loads(x[3])} for x in db.execute('SELECT row_no,slot_no,target_json,slot_json FROM external_incidences WHERE sk=? ORDER BY row_no,slot_no',(sk,))]
     f.write(jdump({'source_key':json.loads(src),'P_s':json.loads(hits),'in_seed_closure':bool(inc),'same_seed_P_s':bool(same),'external_reasons':json.loads(reasons),'first_receiver_row':first,'qualified_receiver_links':links})+'\\n')
    f.flush()
  print('FINAL_JSONL',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
  per_col={str(k):v for k,v in db.execute('SELECT n,count FROM per_column ORDER BY n')}
  supports={k:v for k,v in db.execute('SELECT name,count FROM hit_supports ORDER BY name')}
  roots={k:v for k,v in db.execute('SELECT root,count FROM hit_roots ORDER BY root')}
  ext_deg={str(k):v for k,v in db.execute('SELECT c,count(*) FROM (SELECT count(*) c FROM external_incidences GROUP BY sk) GROUP BY c ORDER BY c')}
  total={name:db.execute('SELECT COALESCE(SUM('+col+'),0) FROM chunks').fetchone()[0] for name,col in [('formal_slots','formal'),('qualified_incidences','qualified'),('pool_affected_incidences','pool_inc'),('external_pool_affected_incidences','external_inc')]}
  source_set_json={jdump(mod.source_json(sk)) for sk in source_set}
  pool_sources_db={x[0] for x in db.execute('SELECT sk FROM pool_sources')}
  edge_sources_db={x[0] for x in db.execute('SELECT sk FROM edge_pool_sources')}
  report={'status':'AUDIT_COMPLETE','receiver_columns':sum(e-s+1 for s,e in ranges),'counts':total,'unique_qualified_inverse_sources':db.execute('SELECT count(*) FROM qualified_sources').fetchone()[0],'unique_pool_affected_sources':db.execute('SELECT count(*) FROM pool_sources').fetchone()[0],'pool_affected_source_set_equals_closed_5760':pool_sources_db==source_set_json,'missing_closure_sources':len(source_set_json-pool_sources_db),'external_pool_affected_sources':db.execute('SELECT count(*) FROM external_sources').fetchone()[0],'external_source_receiver_degree_distribution':ext_deg,'per_column_pool_affected_inverse_distribution':per_col,'hit_supports':supports,'hit_roots':roots,'restoration_sources_all_belong_to_closed_pool_affected_family':edge_sources_db<=source_set_json,'archive_sha256':'a9e67f60148e19ee3b3466f32d5fd1d4f79274d7c04f59cff99f4fa2763578bd','original_module_sha256':EXPECTED['original_module_sha256'],'scanner_sha256':EXPECTED['scanner_sha256'],'receiver_tsv_sha256':EXPECTED['receiver_sha256'],'external_source_jsonl_gz':{'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}}
  rp=out.with_suffix(out.suffix+'.summary.json');rp.write_text(json.dumps(report,sort_keys=True,indent=2)+'\\n',encoding='utf-8')
  print('FINAL_SUMMARY',json.dumps(report,sort_keys=True),flush=True)
 db.close()
if __name__=='__main__':main()
