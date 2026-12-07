#!/usr/bin/env python3
"""Mutation controls for separately rebuilt C5 operation provenance."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
def run(checker,sealed,provenance):
    return subprocess.run([sys.executable,"-I",str(checker),str(sealed),str(provenance)],
        capture_output=True,text=True)
def main(sealed,provenance,checker):
    base=json.loads(Path(provenance).read_text())
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        good=d/"good.json";good.write_text(json.dumps(base))
        ok=run(checker,sealed,good)
        if ok.returncode:raise SystemExit(("positive provenance check failed",ok.returncode,ok.stdout,ok.stderr))
        # Missing one direction must fail.
        x=copy.deepcopy(base);x["R25_original_pool_ledger"]["targets"][0]["new_R25_directed_source_rows"].pop()
        p1=d/"missing_direction.json";p1.write_text(json.dumps(x))
        r1=run(checker,sealed,p1)
        if r1.returncode==0:raise SystemExit("checker accepted missing directed source")
        # Reverse one directed cycle; reversal is not a legal rotation.
        x=copy.deepcopy(base);row=x["R25_original_pool_ledger"]["targets"][0]["new_R25_directed_source_rows"][0]
        row["directed_cycle"]=list(reversed(row["directed_cycle"]))
        p2=d/"reversed_direction.json";p2.write_text(json.dumps(x))
        r2=run(checker,sealed,p2)
        if r2.returncode==0:raise SystemExit("checker accepted reversed directed cycle")
        # Mutate the source's borrowed pair.
        x=copy.deepcopy(base);row=x["R25_original_pool_ledger"]["targets"][0]["new_R25_directed_source_rows"][0]
        row["operation_witness"]["borrowed_pair"]=[[99,100]]
        p3=d/"wrong_borrowed_pair.json";p3.write_text(json.dumps(x))
        r3=run(checker,sealed,p3)
        if r3.returncode==0:raise SystemExit("checker accepted wrong borrowed pair")
        print(json.dumps({"positive_exit_code":ok.returncode,
            "missing_direction_exit_code":r1.returncode,
            "reversed_direction_exit_code":r2.returncode,
            "wrong_borrowed_pair_exit_code":r3.returncode,
            "all_mutations_rejected":all(x.returncode!=0 for x in (r1,r2,r3))},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("usage: test_c5_provenance.py sealed.json provenance.json checker.py")
    main(*sys.argv[1:])
