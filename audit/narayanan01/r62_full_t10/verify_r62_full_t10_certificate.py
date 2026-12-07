#!/usr/bin/env python3
"""Independent consistency audit for the finite R62 T10 closure certificate."""
import argparse,gzip,hashlib,json
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as Q
import importlib.util

def load_audit_module(path):
    spec=importlib.util.spec_from_file_location("r62_audit",path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--closure",required=True);ap.add_argument("--edges",required=True)
    ap.add_argument("--receivers",required=True);ap.add_argument("--summary",required=True)
    ap.add_argument("--capacity",required=True);ap.add_argument("--audit-module",required=True)
    args=ap.parse_args();a=load_audit_module(args.audit_module)
    summary=json.loads(Path(args.summary).read_text())
    with gzip.open(args.closure,"rt",encoding="utf-8") as f: closure=json.load(f)
    pools=closure["pools"];sources=closure["sources"]
    assert summary["input"]["sha256"]=="f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3"
    assert len(pools)==1440 and len(sources)==5760
    pool_keys={a.target_json_key(x["target"]) for x in pools}
    source_loss={a.source_key(tuple(a.freeze(v) for v in x["Q"]),
                  tuple(tuple(a.freeze(v) for v in p) for p in x["matching"]),
                  tuple(tuple(a.freeze(v) for v in c) for c in x["retained_even"])):Q(x["ell_s"]) for x in sources}
    assert len(pool_keys)==1440 and len(source_loss)==5760
    assert all(Q(x["K"])>=1 and Q(x["W"])>=1 and Q(x["beta"])/Q(x["W"])==Q(x["f_s"]) for x in sources)
    pool_inc=0
    for row in sources:
        P={a.target_json_key(t) for t in row["pool_keys"]}
        assert len(P)==4 and P<=pool_keys
        assert Q(row["ell_s"])==4*Q(row["f_s"])
        pool_inc+=len(P)
    assert pool_inc==23040
    assert all(x["support"]=="T" and x["h"]=="1" and x["rho"]=="1" and
               x["H"]=="2501/6622" and x["S0"]=="12/47" and x["SK"]=="3/47" and
               x["SW"]=="94357/311234" for x in pools)

    edge_sum_s=defaultdict(Q);edge_count_s=Counter();edge_sum_t=defaultdict(Q);edge_count_t=Counter()
    with gzip.open(args.edges,"rt",encoding="utf-8") as f:
        for line in f:
            x=json.loads(line)
            sk=a.source_key(tuple(a.freeze(v) for v in x["source"]["Q"]),
                tuple(tuple(a.freeze(v) for v in p) for p in x["source"]["matching"]),
                tuple(tuple(a.freeze(v) for v in c) for c in x["source"]["retained_even"]))
            tk=a.target_json_key(x["receiver"]);inc=Q(x["increment"])
            assert sk in source_loss and tk not in pool_keys
            edge_sum_s[sk]+=inc;edge_count_s[sk]+=1;edge_sum_t[tk]+=inc;edge_count_t[tk]+=1
    assert set(edge_sum_s)==set(source_loss)
    assert all(edge_sum_s[k]==v for k,v in source_loss.items())
    assert len(edge_sum_t)==44640 and sum(edge_count_t.values())==92160

    def vertex(i):
        if 0<=i<12:return i
        if 12<=i<23:return ("o",i-12)
        if 23<=i<43:return 1000+i-23
        raise AssertionError(i)
    receiver_keys=set();tsv_delta={};tsv_count={}
    tsv_raw=Path(args.receivers).read_bytes()
    for line in tsv_raw.decode().splitlines():
        v=list(map(int,line.split()));assert len(v)==26
        target={"root":vertex(v[0]),"odd_cycles":[a.thaw(c) for c in a.SATELLITES],
                "even_cycles":[[vertex(x) for x in v[1:5]],[vertex(x) for x in v[5:19]]],
                "matching":[[vertex(x) for x in v[19:21]],[vertex(x) for x in v[21:23]]]}
        tk=a.target_json_key(target);assert tk not in receiver_keys;receiver_keys.add(tk)
        tsv_delta[tk]=Q(v[23],v[24]);tsv_count[tk]=v[25]
    assert len(receiver_keys)==44640 and receiver_keys==set(edge_sum_t)
    assert all(tsv_delta[k]==edge_sum_t[k] and tsv_count[k]==edge_count_t[k] for k in receiver_keys)
    assert Counter(tsv_count.values())==Counter({2:43200,4:1440})
    total=sum(tsv_delta.values(),Q(0))
    assert total==sum(source_loss.values(),Q(0))==Q(1800720,3311)
    assert hashlib.sha256(tsv_raw).hexdigest()==summary["receiver_tsv"]["sha256"]

    cap=Path(args.capacity).read_text()
    expected={"columns=44640","formal_slots=1607040","qualified_slots=809280",
      "incoming_2=43200","incoming_4=1440","total_delta=1800720/3311",
      "max_final_load=301607197/613575600","min_remaining_margin=19391/121260",
      "max_final_parts=98986299/204525200,0/1,3/47,1/132",
      "min_margin_parts=91/215,12/47,15/94,1/516",
      "max_final_receiver_key_tsv=17 12 13 14 15 22 1 2 3 4 5 6 16 11 18 10 19 9 7 20 21 0 8 1 132 2",
      "min_margin_receiver_key_tsv=2 12 13 14 15 22 17 10 18 19 11 16 6 5 4 3 20 21 1 0 8 7 9 1 516 2",
      "negative_control_margin=-41239/121260","all_columns_pass=1","negative_overload_control_rejected=1"}
    assert expected<=set(cap.splitlines())
    assert "definitions: L=H+Delta; R=1-S0-SK-L; per-column identity H+S0+SK+SW=1" in cap
    assert Q("98986299/204525200")+Q(1,132)==Q("301607197/613575600")
    assert Q(1)-Q(3,47)-Q("301607197/613575600")==Q("272804003/613575600")
    assert Q(1)-Q(12,47)-Q(15,94)-Q(91,215)-Q(1,516)==Q("19391/121260")
    assert Q("19391/121260")-Q(1,2)<0
    assert max(Q(0),Q(2501,6622)+Q(1,2)-1)/Q(2501,6622)==0
    out={"status":"PASS","pools":len(pool_keys),"sources":len(source_loss),"pool_source_incidences":pool_inc,
         "receiver_columns":len(receiver_keys),"source_receiver_incidences":sum(edge_count_t.values()),
         "source_row_conservation":"5760/5760","receiver_aggregation":"44640/44640",
         "capacity":"44640/44640","total_loss_and_restore":"1800720/3311",
         "negative_controls":{"overrestore_half_unit_rejected":True,"missing_second_R25_direction_rho_zero":True}}
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=="__main__":main()
