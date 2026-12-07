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
        if r1.returncode!=1:raise SystemExit(("missing R21 exit did not produce exact exit 1",r1.returncode,r1.stdout,r1.stderr))
        # Change a full physical receiver root.
        x=copy.deepcopy(base);x["receiver_columns"][0]["target_key"]["root"]=999
        wrong=d/"wrong_root.json";wrong.write_text(json.dumps(x))
        r2=run(verifier,projection,wrong)
        if r2.returncode!=1:raise SystemExit(("wrong receiver root did not produce exact exit 1",r2.returncode,r2.stdout,r2.stderr))
        # Select a real nonempty R52 inverse-source row from the positive
        # 82-column artifact. Do not fabricate a row if all columns are empty.
        x=copy.deepcopy(base)
        selected=None
        for column_index,column in enumerate(x["receiver_columns"]):
            audit=column.get("R52_long_operation_audit")
            source_rows=None if not isinstance(audit,dict) else audit.get("all_source_rows")
            if isinstance(source_rows,list) and source_rows:
                selected=(column_index,source_rows[0])
                break
        if selected is None:
            raise SystemExit("all 82 verified receiver columns have empty R52 inverse-source rows")
        selected_column,selected_row=selected
        original_cycle=copy.deepcopy(selected_row["inverse_slot"]["even_cycle"])
        reversed_cycle_value=list(reversed(original_cycle))
        if reversed_cycle_value==original_cycle:
            raise SystemExit("selected R52 inverse cycle is reversal-invariant; cannot form orientation negative control")
        selected_row["inverse_slot"]["even_cycle"]=reversed_cycle_value
        reversed_cycle=d/"reversed_inverse_cycle.json"
        reversed_cycle.write_text(json.dumps(x))
        r3=run(verifier,projection,reversed_cycle)
        if r3.returncode!=1:
            raise SystemExit(("R52 inverse reversal must be rejected with exit 1",
                r3.returncode,r3.stdout,r3.stderr))
        # Inject external traffic greater than the actual conditional headroom.
        x=copy.deepcopy(base)
        c=x["receiver_columns"][0]["column"]
        c["external_competition_delta_assumption"]=str(Q(c["remaining_component_margin"])+Q(1,1000))
        overload=d/"external_overload.json";overload.write_text(json.dumps(x))
        r4=run(verifier,projection,overload)
        if r4.returncode!=1:raise SystemExit(("external overload did not produce exact exit 1",r4.returncode,r4.stdout,r4.stderr))
        print(json.dumps({"positive_exit_code":ok.returncode,
          "missing_R21_exit_exit_code":r1.returncode,
          "wrong_root_exit_code":r2.returncode,
          "reversed_inverse_cycle_exit_code":r3.returncode,
          "external_capacity_overload_exit_code":r4.returncode,
          "reversal_target_column_index":selected_column,
          "reversal_full_source_key":selected_row["full_source_key"],
          "reversal_inverse_slot":selected_row["inverse_slot"],
          "all_mutations_rejected":all(z.returncode==1 for z in (r1,r2,r3,r4))},indent=2))
if __name__=="__main__":
    from fractions import Fraction as Q
    if len(sys.argv)!=4:raise SystemExit("usage: test_r62_zero_root_r21_repair.py projection.json audit.json verifier.py")
    main(*sys.argv[1:])
