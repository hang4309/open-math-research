#!/usr/bin/env python3
"""Run positive and three mutations through the same R21 reroute verifier."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
def run(verifier,projection,audit):
    return subprocess.run([sys.executable,"-I",str(verifier),str(projection),str(audit)],
        capture_output=True,text=True)
def main(projection,audit_path,verifier):
    base=json.loads(Path(audit_path).read_text())
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        good=d/"good.json";good.write_text(json.dumps(base))
        ok=run(verifier,projection,good)
        if ok.returncode!=0:raise SystemExit(("positive verification failed",ok.returncode,ok.stdout,ok.stderr))
        # Remove a real R21 exit from the complete 82-edge allocation.
        x=copy.deepcopy(base);x["receiver_columns"].pop()
        missing=d/"missing_exit.json";missing.write_text(json.dumps(x))
        r1=run(verifier,projection,missing)
        if r1.returncode==0:raise SystemExit("verifier accepted missing R21 exit")
        # Change a full physical receiver root.
        x=copy.deepcopy(base);x["receiver_columns"][0]["target_key"]["root"]=999
        wrong=d/"wrong_root.json";wrong.write_text(json.dumps(x))
        r2=run(verifier,projection,wrong)
        if r2.returncode==0:raise SystemExit("verifier accepted wrong receiver root")
        # Reverse one complete R52 inverse even cycle. Reversal is not a
        # cyclic rotation and must not collapse to the same slot identity.
        x=copy.deepcopy(base)
        rows=x["receiver_columns"][0]["R52_long_operation_audit"]["all_source_rows"]
        if not rows:raise SystemExit("positive artifact has no R52 inverse source rows")
        rows[0]["inverse_slot"]["even_cycle"].reverse()
        reversed_cycle=d/"reversed_inverse_cycle.json"
        reversed_cycle.write_text(json.dumps(x))
        r3=run(verifier,projection,reversed_cycle)
        if r3.returncode==0:raise SystemExit("verifier accepted reversed R52 inverse cycle")
        # Inject external traffic greater than the actual conditional headroom.
        x=copy.deepcopy(base)
        c=x["receiver_columns"][0]["column"]
        c["external_competition_delta_assumption"]=str(Q(c["remaining_component_margin"])+Q(1,1000))
        overload=d/"external_overload.json";overload.write_text(json.dumps(x))
        r4=run(verifier,projection,overload)
        if r4.returncode==0:raise SystemExit("verifier accepted external capacity overload")
        print(json.dumps({"positive_exit_code":ok.returncode,
          "missing_R21_exit_exit_code":r1.returncode,
          "wrong_root_exit_code":r2.returncode,
          "reversed_inverse_cycle_exit_code":r3.returncode,
          "external_capacity_overload_exit_code":r4.returncode,
          "all_mutations_rejected":all(z.returncode!=0 for z in (r1,r2,r3,r4))},indent=2))
if __name__=="__main__":
    from fractions import Fraction as Q
    if len(sys.argv)!=4:raise SystemExit("usage: test_r62_zero_root_r21_repair.py projection.json audit.json verifier.py")
    main(*sys.argv[1:])
