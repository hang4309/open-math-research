#!/usr/bin/env python3
"""Bounded stage profiler for the exact R62 production module and pinned inputs."""
import hashlib, json, sys, time
from collections import Counter
from functools import lru_cache
from pathlib import Path
HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parents[1]/"round62_one_column"))
import r62_t10_independent_fixed_point as core
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
STRUCT_SHA="9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
def need(x,m):
    if not x: raise ValueError(m)
def main(fixed_path,struct_path,out_path,sample_n=12,source_n=24):
    t0=time.perf_counter()
    fb=Path(fixed_path).read_bytes(); sb=Path(struct_path).read_bytes()
    need(hashlib.sha256(fb).hexdigest()==FIXED_SHA,"fixed input sha")
    need(hashlib.sha256(sb).hexdigest()==STRUCT_SHA,"candidate input sha")
    fixed=json.loads(fb); struct=json.loads(sb)
    load_time=time.perf_counter()-t0

    # Sample deterministically across the full index, not just adjacent first rows.
    receivers=fixed["receiver_columns"]
    candidates=struct["targets"]
    sources=fixed["source_rows"]
    def spread(xs,n):
        if n>=len(xs): return xs
        return [xs[(i*len(xs))//n] for i in range(n)]
    old_sample=spread(receivers,sample_n)
    candidate_sample=spread(candidates,sample_n)
    source_sample=spread(sources,source_n)

    raw_stats=core.source_stats
    stats_calls=0; stats_seconds=0.0; stats_unique=set()
    def counted(q,m,e):
        nonlocal stats_calls,stats_seconds
        stats_calls+=1
        key=core.source_key(q,m,e); stats_unique.add(key)
        t=time.perf_counter(); result=raw_stats(q,m,e); stats_seconds+=time.perf_counter()-t
        return result
    core.source_stats=counted

    inverse_calls=0; inverse_seconds=0.0; slots_count=0
    old_times=[]; candidate_times=[]
    uncached_fingerprints={}
    for label,rows,times in (("old",old_sample,old_times),("candidate",candidate_sample,candidate_times)):
        for row in rows:
            target=row["receiver_key"]
            t=time.perf_counter(); slots=core.inverse_slots(target); elapsed=time.perf_counter()-t
            inverse_calls+=1; inverse_seconds+=elapsed; slots_count+=len(slots); times.append(elapsed)
            uncached_fingerprints[(label, len(times)-1)] = hashlib.sha256(
                repr(slots).encode()).hexdigest()
    inverse_profile={
      "calls":inverse_calls,"slots_returned":slots_count,
      "wall_seconds":inverse_seconds,"source_stats_calls":stats_calls,
      "unique_source_keys":len(stats_unique),
      "source_stats_compute_seconds":stats_seconds,
      "old_receiver_calls":len(old_times),"candidate_calls":len(candidate_times),
      "old_median_seconds":sorted(old_times)[len(old_times)//2],
      "candidate_median_seconds":sorted(candidate_times)[len(candidate_times)//2],
    }

    # Replay exact production old recovery outputs for a deterministic source sample.
    signatures,_=core.derive_positive_root_signatures()
    source_start=time.perf_counter(); outputs_total=0; source_output_hist=Counter()
    for row in source_sample:
        sk=row["source_key"]
        q=tuple(map(core.freeze,sk["Q"]))
        matching=tuple(tuple(map(core.freeze,p)) for p in sk["matching"])
        even=tuple(tuple(map(core.freeze,c)) for c in sk["retained_even"])
        outputs=[]
        if len(q)==3:
            pairs=[core.pair_key(p) for p in matching
                   if all(isinstance(v,int) and 0<=v<12 for v in p)]
            borrowed=next(p for p in matching if core.pair_key(p)==min(pairs,key=lambda p:tuple(map(core.atom,p))))
            outputs=core.forward_outputs(q,matching,core.SATELLITES,even,borrowed)
        else:
            for i,v in enumerate(q):
                if (isinstance(v,tuple) and v and v[0]=="o"
                    and isinstance(q[i-1],tuple) and q[i-1] and q[i-1][0]=="o"
                    and isinstance(q[(i+1)%len(q)],tuple) and q[(i+1)%len(q)] and q[(i+1)%len(q)][0]=="o"):
                    qr=q[i:]+q[:i]
                    for pair in matching:
                        outputs.extend(core.forward_outputs(qr,matching,core.SATELLITES,even,pair))
        outputs_total+=len(outputs); source_output_hist[len(outputs)]+=1
    source_replay_seconds=time.perf_counter()-source_start

    # Measure exact semantic-preserving source_stats memoization on same sample.
    # Reload module source function and replay the same inverse calls with a cache.
    cache_stats=raw_stats
    cache=lru_cache(maxsize=None)(cache_stats)
    core.source_stats=cache
    cached_calls=0; cached_seconds=0.0; cached_slots=0
    cached_fingerprints={}
    for label, rows in (("old",old_sample),("candidate",candidate_sample)):
        for i,row in enumerate(rows):
            t=time.perf_counter(); slots=core.inverse_slots(row["receiver_key"])
            cached_seconds+=time.perf_counter()-t; cached_slots+=len(slots); cached_calls+=1
            cached_fingerprints[(label,i)] = hashlib.sha256(repr(slots).encode()).hexdigest()
    need(cached_fingerprints == uncached_fingerprints,
         "memoized inverse_slots changed exact slot outputs")
    info=cache.cache_info()
    report={
      "status":"EXACT_PRODUCTION_BOUNDED_PROFILE",
      "input_sha256":{"fixed":FIXED_SHA,"candidate":STRUCT_SHA},
      "production_module_git_blob":"8414f6f64cd8aa2edad910a9a8df6fc457db40c4",
      "sample":{"old_receivers":len(old_sample),"candidate_receivers":len(candidate_sample),
                "source_rows":len(source_sample),"load_seconds":load_time},
      "inverse_slots_profile":inverse_profile,
      "source_replay_profile":{"rows":len(source_sample),"outputs":outputs_total,
                               "output_histogram":dict(source_output_hist),
                               "wall_seconds":source_replay_seconds},
      "memoized_inverse_slots_profile":{
          "calls":cached_calls,"slots_returned":cached_slots,
          "wall_seconds":cached_seconds,"cache_hits":info.hits,
          "cache_misses":info.misses,"unique_source_keys":info.currsize,
          "hit_ratio":(info.hits/(info.hits+info.misses) if info.hits+info.misses else 0),
          "semantic_outputs_identical":True,
          "semantic_note":"The exact production inverse_slots and source_stats functions are used; only the pure source_stats function is memoized by its complete directed source_key. Every sample slot object has an identical SHA-256 fingerprint with and without memoization."
      },
      "projection":{
          "old_column_inverse_slots_full_calls":len(receivers),
          "candidate_inverse_slots_full_calls":len(candidates),
          "source_replay_full_rows":len(sources),
          "sample_inverse_slots_seconds_per_call":inverse_seconds/inverse_calls,
          "sample_source_replay_seconds_per_row":source_replay_seconds/len(source_sample)
      }
    }
    Path(out_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=="__main__":
    if len(sys.argv)!=5: raise SystemExit("usage: profile_r62_root2_audit.py fixed.json candidates.json report.json sample_n")
    try: main(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),max(24,int(sys.argv[4])*2))
    except Exception as e:
        print("R62_PROFILE_REJECT: "+str(e),file=sys.stderr); raise SystemExit(1)
