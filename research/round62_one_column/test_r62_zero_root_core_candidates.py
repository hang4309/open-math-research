#!/usr/bin/env python3
"""Run the same independent verifier on the positive sample and three mutations."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path

def run(verifier,projection,audit):
    return subprocess.run([sys.executable,"-I",str(verifier),str(projection),str(audit)],
        capture_output=True,text=True)

def main(projection,audit_path,verifier):
    base=json.loads(Path(audit_path).read_text())
    with tempfile.TemporaryDirectory() as td:
        td=Path(td)
        good=td/"good.json";good.write_text(json.dumps(base))
        p0=run(verifier,projection,good)
        if p0.returncode!=0:raise SystemExit(("positive verifier failed",p0.returncode,p0.stdout,p0.stderr))
        # Remove one actual non-pool candidate edge from the data artifact.
        x=copy.deepcopy(base);x["candidate_columns"].pop()
        p1file=td/"missing_edge.json";p1file.write_text(json.dumps(x))
        p1=run(verifier,projection,p1file)
        if p1.returncode==0:raise SystemExit("verifier accepted a deleted candidate edge")
        # Mutate the complete physical receiver root.
        x=copy.deepcopy(base);x["candidate_columns"][0]["receiver_key"]["root"]=9
        p2file=td/"wrong_root.json";p2file.write_text(json.dumps(x))
        p2=run(verifier,projection,p2file)
        if p2.returncode==0:raise SystemExit("verifier accepted a wrong receiver root")
        # Reduce claimed available capacity below H + existing Delta.
        x=copy.deepcopy(base);x["candidate_columns"][0]["column"]["available_after_S0_SK"]="0"
        p3file=td/"capacity_reduction.json";p3file.write_text(json.dumps(x))
        p3=run(verifier,projection,p3file)
        if p3.returncode==0:raise SystemExit("verifier accepted a capacity-reduced receiver")
        print(json.dumps({
            "positive_exit_code":p0.returncode,"positive_stdout":p0.stdout.strip(),
            "missing_edge_mutation_exit_code":p1.returncode,"missing_edge_rejected":True,
            "wrong_root_mutation_exit_code":p2.returncode,"wrong_root_rejected":True,
            "capacity_reduction_mutation_exit_code":p3.returncode,"capacity_reduction_rejected":True
        },indent=2))
if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("usage: test_r62_zero_root_core_candidates.py projection.json audit.json verifier.py")
    main(*sys.argv[1:])
