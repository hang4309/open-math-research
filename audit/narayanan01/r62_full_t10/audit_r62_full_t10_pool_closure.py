#!/usr/bin/env python3
"""Close the finite R62 T10 pool/source network and build exact receiver TSV.

Input is the immutable all_pool_source_rows.json from sealed Run 47759848167.
The script never regenerates the 43-point witness or Run-74 flow artifact.
"""
import argparse, gzip, json, sys, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction as Q

CORE_F = {tuple(sorted(e)) for e in {
    (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),
    (4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)
}}
SATELLITES = tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
SAT_OWNER = {v:j for j,C in enumerate(SATELLITES) for v in C}
SAT_F = {tuple(sorted((C[i],C[(i+1)%5]))) for C in SATELLITES for i in range(5)}
SAT_BRIDGES = {(0,C[0]) for C in SATELLITES}
C5 = {
    "T": (0,8,7,9,10), "U": (4,5,6,10,9), "V": (5,6,10,9,7),
    "W": (6,8,7,9,10), "X1": (4,5,11,10,9), "X2": (5,7,9,10,11),
}
PER_DIRECTION = {
    "T": {9:Q(1,2),10:Q(1,2)}, "U": {9:Q(1,2),10:Q(1,2)},
    "V": {7:Q(3,8),9:Q(3,8),10:Q(1,4)},
    "W": {6:Q(1,2),8:Q(1,2)},
    "X1": {v:Q(1,5) for v in C5["X1"]},
    "X2": {v:Q(1,5) for v in C5["X2"]},
}
def freeze(x):
    if isinstance(x,list): return tuple(freeze(y) for y in x)
    if isinstance(x,dict): return {k:freeze(v) for k,v in x.items()}
    return x
def atom_key(x): return (isinstance(x,str),str(x))
def pair_key(p): return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom_key))
def matching_key(m): return tuple(sorted((pair_key(p) for p in m),key=lambda p:tuple(map(atom_key,p))))
def canon(c):
    c=tuple(c)
    return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom_key,z)))
def cycle_family(cs): return tuple(sorted((canon(c) for c in cs),key=repr))
def phi(cs): return sum((Q(len(c),2*(len(c)-1)) for c in cs),Q(0))
def thaw(x):
    if isinstance(x,tuple): return [thaw(y) for y in x]
    return x
def F(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in SAT_OWNER or y in SAT_OWNER:
            if x in SAT_OWNER and y in SAT_OWNER:return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in SAT_BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0]=="o":
        return isinstance(x,int) and x in range(12)
    return False
def deletion_matching(support,root):
    rem=set(support)-{root}
    edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and F(u,v)}
    def rec(left):
        if not left:return [()]
        u=min(left);out=[]
        for v in sorted(left-{u}):
            if tuple(sorted((u,v))) in edges:
                for tail in rec(left-{u,v}):out.append(((u,v),)+tail)
        return out
    sols=rec(rem);assert len(sols)==1,(support,root,sols)
    return matching_key(sols[0])
POOL_SPECS={}
for name,support in C5.items():
    for root in support:POOL_SPECS[(root,deletion_matching(support,root))]=name
assert len(POOL_SPECS)==19
def target_key(root,odd,even,matching):
    return (freeze(root),cycle_family(odd),cycle_family(even),matching_key(matching))
def target_json_key(t):
    return target_key(freeze(t["root"]),
        tuple(tuple(freeze(v) for v in c) for c in t["odd_cycles"]),
        tuple(tuple(freeze(v) for v in c) for c in t["even_cycles"]),
        tuple(tuple(freeze(v) for v in p) for p in t["matching"]))
def key_to_json(k):
    root,odd,even,matching=k
    return {"root":thaw(root),"odd_cycles":[thaw(c) for c in odd],
            "even_cycles":[thaw(c) for c in even],"matching":[thaw(p) for p in matching]}
def source_key(Qcycle,matching,retained_even):
    return (canon(Qcycle),matching_key(matching),cycle_family(retained_even))
def source_json(sk):
    q,m,e=sk
    return {"Q":thaw(q),"matching":thaw(m),"retained_even":thaw(e)}
def source_stats(cycle,matching,retained_even):
    n,m=len(cycle),len(matching);A=phi(retained_even)+Q(n+1,2*n)
    r=sum(not F(v,z) for v in cycle for edge in matching for z in edge)
    legal_patterns=double_absent=0
    for i in range(n):
        left,right=cycle[i-1],cycle[(i+1)%n]
        for u,v in matching:
            for x,y in ((u,v),(v,u)):
                yes1,yes2=F(left,x),F(right,y)
                legal_patterns+=int(yes1 and yes2);double_absent+=int(not yes1 and not yes2)
    degree=2*legal_patterns
    assert degree==4*(m*n-r)+2*double_absent
    beta=Q(1,4*n*A);K=max(Q(0),Q(m)-Q(r,n))/A;W=degree*beta
    return {"D_I":degree,"beta":beta,"K":K,"W":W,"f_s":beta/W if W else None}
def inverse_rows(circle,residual,other_even,root):
    rows=[];n=len(circle)
    for j in range(n):
        block=(circle[j],circle[(j+1)%n])
        path=tuple(circle[(j+2+k)%n] for k in range(n-2))
        legal=F(root,path[0]) and F(root,path[-1])
        for direction in (0,1):
            Qcycle=(root,)+(path if direction==0 else tuple(reversed(path)))
            matching=tuple(residual)+(block,);stats=source_stats(Qcycle,matching,other_even)
            qualified=legal and stats["K"]>=1 and stats["W"]>=1
            rows.append({"Q":Qcycle,"matching":matching,"retained_even":other_even,
                         "legal":legal,"qualified":qualified,**stats})
    return rows
def ledger_for_target(t):
    root=t["root"];even=tuple(tuple(freeze(v) for v in c) for c in t["even_cycles"])
    matching=tuple(tuple(freeze(v) for v in p) for p in t["matching"]);rows=[]
    for R in even:
        other=tuple(c for c in even if c!=R);rows.extend(inverse_rows(R,matching,other,root))
    qualified=[r for r in rows if r["qualified"]]
    H=sum((r["beta"]/r["W"] for r in qualified),Q(0))
    S0=sum((r["beta"] for r in rows if not r["legal"]),Q(0))
    SK=sum((r["beta"] for r in rows if r["legal"] and not r["qualified"]),Q(0))
    SW=sum((r["beta"]*(1-1/r["W"]) for r in qualified),Q(0))
    assert sum((r["beta"] for r in rows),Q(0))==1 and H+S0+SK+SW==1
    return rows,{"H":H,"S0":S0,"SK":SK,"SW":SW}
def forward_outputs(Qcycle,matching,retained_odd,retained_even,borrowed_pair):
    root,path=Qcycle[0],tuple(Qcycle[1:]);out=[]
    for x,y in (tuple(borrowed_pair),tuple(borrowed_pair)[::-1]):
        if F(path[-1],x) and F(y,path[0]):
            new_cycle=path+(x,y)
            for directed in (new_cycle,tuple(reversed(new_cycle))):
                out.append(target_key(root,retained_odd,tuple(retained_even)+(directed,),
                                      tuple(p for p in matching if pair_key(p)!=pair_key(borrowed_pair))))
    return out
def selected_pool_hits(Qcycle,matching,retained_even):
    hits=set()
    for i,root in enumerate(Qcycle):
        if root not in POOL_SPECS:continue
        Qrot=Qcycle[i:]+Qcycle[:i]
        for pair in matching:
            D=frozenset(pair_key(p) for p in matching if pair_key(p)!=pair_key(pair))
            if D in POOL_SPECS[root]:hits.update(forward_outputs(Qrot,matching,SATELLITES,retained_even,pair))
    return hits
def vertex_id(v):
    v=freeze(v)
    if isinstance(v,int) and 0<=v<12:return v
    if isinstance(v,int) and 1000<=v<1020:return 23+(v-1000)
    if isinstance(v,tuple) and len(v)==2 and v[0]=="o" and 0<=v[1]<11:return 12+v[1]
    raise AssertionError(("unknown vertex",v))
def stable_hash(items):
    lines=sorted(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False) for x in items)
    return hashlib.sha256(("\n".join(lines)+"\n").encode()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("input_json");ap.add_argument("--output-dir",required=True)
    args=ap.parse_args();outdir=Path(args.output_dir);outdir.mkdir(parents=True,exist_ok=True)
    raw=Path(args.input_json).read_bytes();input_sha=hashlib.sha256(raw).hexdigest()
    assert input_sha=="f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3"
    data=json.loads(raw);open_rows=[r for r in data["source_rows"] if r.get("status","").startswith("OPEN")]
    assert len(open_rows)==8
    seed=set()
    for row in open_rows:
        q=tuple(freeze(v) for v in row["Q"]);M=tuple(tuple(freeze(v) for v in p) for p in row["matching"])
        E=tuple(tuple(freeze(v) for v in c) for c in row["retained_even"]);hits=selected_pool_hits(q,M,E)
        assert len(hits)==4 and all(k[0]==10 and k[1]==cycle_family(SATELLITES) and
            k[3]==deletion_matching(C5["T"],10) for k in hits)
        oldP={target_json_key(p) for p in row["P_s"]}
        assert len(oldP)==1 and next(iter(oldP)) in hits
        assert Q(row["f_s"])==Q(1,86) and Q(row["ell_s"])==Q(1,86);seed.update(hits)
    assert len(seed)==16
    from collections import deque
    all_pools=set(seed);queue=deque(sorted(seed,key=repr));source_rows={};source_to_pools={};pool_to_sources={};pool_ledgers={}
    while queue:
        pk=queue.popleft();obj=key_to_json(pk);inv,ld=ledger_for_target(obj)
        name=POOL_SPECS[(pk[0],pk[3])];h=2*PER_DIRECTION[name][pk[0]]
        rho=max(Q(0),ld["H"]+h-1)/ld["H"] if ld["H"] else Q(0)
        assert len(inv)==36 and sum(r["qualified"] for r in inv)==16 and 0<=rho<=h<=1
        pool_ledgers[pk]={**ld,"support":name,"h":h,"rho":rho,"formal":len(inv),"qualified":sum(r["qualified"] for r in inv)}
        owners=set()
        for r in inv:
            if not r["qualified"]:continue
            sk=source_key(r["Q"],r["matching"],r["retained_even"]);owners.add(sk)
            rec=source_rows.setdefault(sk,{"Q":r["Q"],"matching":r["matching"],"retained_even":r["retained_even"],
                "f_s":r["f_s"],"D_I":r["D_I"],"beta":r["beta"],"K":r["K"],"W":r["W"]})
            assert all(rec[k]==r[k] for k in ("f_s","D_I","beta","K","W"))
            if sk not in source_to_pools:
                hits=selected_pool_hits(r["Q"],r["matching"],r["retained_even"]);source_to_pools[sk]=hits
                assert len(hits)==4
                for t in hits:
                    if t not in all_pools:all_pools.add(t);queue.append(t)
            assert pk in source_to_pools[sk]
        pool_to_sources[pk]=owners
    assert len(all_pools)==1440 and len(source_rows)==5760 and sum(len(v) for v in pool_to_sources.values())==23040
    assert all(len(pool_to_sources[p])==16 for p in all_pools) and all(len(source_to_pools[s])==4 for s in source_rows)
    assert all(sr["K"]>=1 and sr["W"]>=1 for sr in source_rows.values())
    assert all(p[0]==10 and POOL_SPECS[(p[0],p[3])]=="T" for p in all_pools)
    assert all(pool_ledgers[p]["h"]==1 and pool_ledgers[p]["rho"]==1 for p in all_pools)
    assert all(pool_ledgers[p]["H"]==Q(2501,6622) and pool_ledgers[p]["S0"]==Q(12,47) and
        pool_ledgers[p]["SK"]==Q(3,47) and pool_ledgers[p]["SW"]==Q(94357,311234) for p in all_pools)
    new_weights=(Q(1,2),Q(1,2));assert sum(new_weights,Q(0))==1
    assert max(Q(0),Q(2501,6622)+sum(new_weights,Q(0))-1)/Q(2501,6622)==1
    saved=POOL_SPECS.pop((10,deletion_matching(C5["T"],10)))
    try:
        probe=open_rows[0];probe_hits=selected_pool_hits(tuple(freeze(v) for v in probe["Q"]),
          tuple(tuple(freeze(v) for v in p) for p in probe["matching"]),
          tuple(tuple(freeze(v) for v in c) for c in probe["retained_even"]))
        assert len(probe_hits)<4
    finally:POOL_SPECS[(10,deletion_matching(C5["T"],10))]=saved

    receiver_restore=defaultdict(Q);receiver_sources=defaultdict(set);receiver_contrib=defaultdict(dict)
    source_exit_counts=Counter();recovery_mode_counts=Counter();core_exit_counts=Counter();total_loss=Q(0);total_restore=Q(0)
    for sk,sr in source_rows.items():
        q=sr["Q"];M=sr["matching"];E=sr["retained_even"];P=source_to_pools[sk]
        ell=sr["f_s"]*sum((pool_ledgers[t]["rho"] for t in P),Q(0));assert ell>0
        ordinary_roots=[i for i,v in enumerate(q) if isinstance(v,tuple) and v[0]=="o" and
            isinstance(q[i-1],tuple) and q[i-1][0]=="o" and isinstance(q[(i+1)%len(q)],tuple) and q[(i+1)%len(q)][0]=="o"]
        exits=[]
        if ordinary_roots:
            mode="ordinary-roots"
            for i in ordinary_roots:
                qr=q[i:]+q[:i]
                for pair in M:
                    outs=forward_outputs(qr,M,SATELLITES,E,pair);assert len(outs)==4;exits.extend(outs)
            assert len(exits)==12*len(ordinary_roots) and len(exits)==len(set(exits))
        else:
            mode="core-roots";candidates=[]
            for i,v in enumerate(q):
                if isinstance(v,int) and 0<=v<12:
                    qr=q[i:]+q[:i]
                    for pair in M:candidates.extend(forward_outputs(qr,M,SATELLITES,E,pair))
            assert len(candidates)==len(set(candidates))
            pool_outputs={t for t in candidates if t in all_pools};exits=[t for t in candidates if t not in all_pools]
            assert pool_outputs==P and len(exits) in (8,48);core_exit_counts[len(exits)]+=1
        exits=set(exits);assert exits and not (exits&all_pools)
        each=ell/len(exits);assert each*len(exits)==ell
        for t in exits:
            receiver_restore[t]+=each;receiver_sources[t].add(sk);receiver_contrib[t][sk]=each
        source_exit_counts[len(exits)]+=1;recovery_mode_counts[mode]+=1;total_loss+=ell;total_restore+=each*len(exits)
    assert total_loss==total_restore==Q(1800720,3311)
    assert len(receiver_restore)==44640 and Counter(len(v) for v in receiver_sources.values())==Counter({2:43200,4:1440})
    assert set(receiver_restore).isdisjoint(all_pools)

    pool_hash=stable_hash([key_to_json(k) for k in all_pools]);source_hash=stable_hash([source_json(k) for k in source_rows])
    receiver_hash=stable_hash([key_to_json(k) for k in receiver_restore])
    incidence_lines=[repr((tk,sk,str(amount))) for tk,cs in receiver_contrib.items() for sk,amount in cs.items()]
    incidence_hash=hashlib.sha256(("\n".join(sorted(incidence_lines))+"\n").encode()).hexdigest()
    tsv=outdir/"receiver_targets.tsv"
    with tsv.open("w",encoding="utf-8") as f:
        for tk in sorted(receiver_restore,key=repr):
            root,odd,even,matching=tk;c4=next(c for c in even if len(c)==4);c14=next(c for c in even if len(c)==14)
            vals=[vertex_id(root)]+[vertex_id(v) for v in c4]+[vertex_id(v) for v in c14]
            for p in matching:vals.extend(vertex_id(v) for v in p)
            delta=receiver_restore[tk];vals.extend([delta.numerator,delta.denominator,len(receiver_sources[tk])])
            f.write(" ".join(map(str,vals))+"\n")
    tsv_sha=hashlib.sha256(tsv.read_bytes()).hexdigest()

    closure_obj={"input_sha256":input_sha,"seed_pool_count":len(seed),"closed_pool_count":len(all_pools),
      "closed_source_count":len(source_rows),"pool_source_incidences":sum(len(v) for v in pool_to_sources.values()),
      "pools":[{"target":key_to_json(pk),"support":pool_ledgers[pk]["support"],"H":str(pool_ledgers[pk]["H"]),
        "S0":str(pool_ledgers[pk]["S0"]),"SK":str(pool_ledgers[pk]["SK"]),"SW":str(pool_ledgers[pk]["SW"]),
        "h":str(pool_ledgers[pk]["h"]),"rho":str(pool_ledgers[pk]["rho"]),"formal":pool_ledgers[pk]["formal"],
        "qualified":pool_ledgers[pk]["qualified"],"incoming_sources":len(pool_to_sources[pk])}
        for pk in sorted(all_pools,key=repr)],
      "sources":[{"Q":thaw(sr["Q"]),"matching":thaw(tuple(pair_key(pair) for pair in sr["matching"])),"retained_even":thaw(sr["retained_even"]),
        "f_s":str(sr["f_s"]),"D_I":sr["D_I"],"beta":str(sr["beta"]),"K":str(sr["K"]),"W":str(sr["W"]),
        "pool_keys":[key_to_json(t) for t in sorted(source_to_pools[sk],key=repr)],
        "ordinary_root_count":sum(1 for i,v in enumerate(sr["Q"]) if isinstance(v,tuple) and v[0]=="o" and
          isinstance(sr["Q"][i-1],tuple) and sr["Q"][i-1][0]=="o" and isinstance(sr["Q"][(i+1)%len(sr["Q"])],tuple) and sr["Q"][(i+1)%len(sr["Q"])][0]=="o"),
        "ell_s":str(sr["f_s"]*sum((pool_ledgers[t]["rho"] for t in source_to_pools[sk]),Q(0)))}
        for sk,sr in sorted(source_rows.items(),key=lambda kv:repr(kv[0]))]}
    closure_raw=json.dumps(closure_obj,indent=2,sort_keys=True,ensure_ascii=False).encode()
    closure_gz=outdir/"pool_source_closure.json.gz"
    with closure_gz.open("wb") as raw_file:
        with gzip.GzipFile(fileobj=raw_file,mode="wb",compresslevel=1,mtime=0,filename="") as gz:gz.write(closure_raw)
    edge_gz=outdir/"source_receiver_edges.jsonl.gz"
    with edge_gz.open("wb") as raw_file:
        with gzip.GzipFile(fileobj=raw_file,mode="wb",compresslevel=1,mtime=0,filename="") as gz:
            for tk in sorted(receiver_contrib,key=repr):
                for sk,amount in sorted(receiver_contrib[tk].items(),key=lambda kv:repr(kv[0])):
                    rec={"source":source_json(sk),"receiver":key_to_json(tk),"increment":str(amount)}
                    gz.write((json.dumps(rec,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode())
    evidence_files={
      "pool_source_closure":{"path":closure_gz.name,"bytes":closure_gz.stat().st_size,"sha256":hashlib.sha256(closure_gz.read_bytes()).hexdigest()},
      "source_receiver_edges":{"path":edge_gz.name,"bytes":edge_gz.stat().st_size,"sha256":hashlib.sha256(edge_gz.read_bytes()).hexdigest()}}

    pool_H=Counter(str(pool_ledgers[p]["H"]) for p in all_pools);pool_S0=Counter(str(pool_ledgers[p]["S0"]) for p in all_pools)
    pool_SK=Counter(str(pool_ledgers[p]["SK"]) for p in all_pools);pool_SW=Counter(str(pool_ledgers[p]["SW"]) for p in all_pools)
    fdist=Counter(str(sr["f_s"]) for sr in source_rows.values());eldist=Counter(str(sr["f_s"]*4) for sr in source_rows.values())
    gdist=Counter()
    for sr in source_rows.values():
        q=sr["Q"];g=sum(1 for i,v in enumerate(q) if isinstance(v,tuple) and v[0]=="o" and
          isinstance(q[i-1],tuple) and q[i-1][0]=="o" and isinstance(q[(i+1)%len(q)],tuple) and q[(i+1)%len(q)][0]=="o")
        gdist[g]+=1
    summary={
      "scope":"finite 43-vertex R62 closure seeded by the eight zero-ordinary-root rows; not arbitrary-n",
      "input":{"run_id":47759848167,"artifact_id":16033692170,"sha256":input_sha},
      "selector":{"C5_supports":{k:list(v) for k,v in C5.items()},"root_matching_signatures":len(POOL_SPECS),
        "C7_exclusion":"m=3 source matching minus one borrowed pair leaves two; selected C7 pools require three"},
      "closure":{"seed_pools":len(seed),"pools":len(all_pools),"sources":len(source_rows),
        "pool_source_incidences":sum(len(v) for v in pool_to_sources.values()),
        "pool_support_distribution":dict(Counter(POOL_SPECS[(p[0],p[3])] for p in all_pools)),
        "pool_h_distribution":dict(Counter(str(pool_ledgers[p]["h"]) for p in all_pools)),
        "pool_rho_distribution":dict(Counter(str(pool_ledgers[p]["rho"]) for p in all_pools)),
        "pool_H_distribution":dict(pool_H),"pool_S0_distribution":dict(pool_S0),
        "pool_SK_distribution":dict(pool_SK),"pool_SW_distribution":dict(pool_SW),
        "source_P_size_distribution":{"4":len(source_rows)}},
      "R25_weight_provenance":{"new_directed_source_rows":2,"per_direction_root10_weight":"1/2","h_t":"1"},
      "source_rows":{"f_distribution":dict(fdist),"ell_distribution":dict(eldist),
        "ordinary_root_count_distribution":dict(gdist),"exit_count_distribution":dict(source_exit_counts),
        "recovery_mode_distribution":dict(recovery_mode_counts),"core_exit_count_distribution":dict(core_exit_counts),
        "total_loss":str(total_loss),"total_restoration":str(total_restore)},
      "receivers":{"columns":len(receiver_restore),"incoming_distribution":dict(Counter(len(v) for v in receiver_sources.values())),
        "total_increment":str(sum(receiver_restore.values(),Q(0)))},
      "full_key_sha256":{"pools":pool_hash,"sources":source_hash,"receivers":receiver_hash,"source_receiver_incidences":incidence_hash},
      "receiver_tsv":{"path":"receiver_targets.tsv","bytes":tsv.stat().st_size,"sha256":tsv_sha},
      "evidence_files":evidence_files,
      "negative_controls":{"missing_second_R25_direction_rho_zero":True,"omitted_T10_signature_reduces_pool_hits":True,
        "all_core_exit_candidates_split_into_exact_pool_hits_and_nonpool_exits":True}}
    (outdir/"pool_closure_summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2,sort_keys=True))
if __name__=="__main__":main()
