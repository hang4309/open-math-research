#!/usr/bin/env python3
"""Run the positive case and seven exact-reason mutations through one verifier."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
def run(verifier,projection,audit):
    return subprocess.run([sys.executable,"-I",str(verifier),str(projection),str(audit)],
        capture_output=True,text=True)
def require_reject(result,name,reason):
    if result.returncode!=1:
        raise SystemExit((name+" did not exit exactly 1",result.returncode,result.stdout,result.stderr))
    if not result.stderr.startswith("INDEPENDENT_REJECT:") or reason not in result.stderr:
        raise SystemExit((name+" lacked exact verifier rejection reason",result.stderr))
    if "Traceback" in result.stderr:
        raise SystemExit((name+" failed by traceback",result.stderr))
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
        require_reject(r1,"missing_R21_exit","missing R21 exit rows")
        # Change a full physical receiver root.
        x=copy.deepcopy(base);x["receiver_columns"][0]["target_key"]["root"]=999
        wrong=d/"wrong_root.json";wrong.write_text(json.dumps(x))
        r2=run(verifier,projection,wrong)
        require_reject(r2,"wrong_receiver_root","R21 exit target set differs")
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
        require_reject(r3,"reversed_R52_inverse_cycle","R52 inverse source/slot identity-set mismatch")
        # Remove one complete R52 candidate: the independent identity-set check must reject it.
        x=copy.deepcopy(base);candidate_choice=None
        for column_index,column in enumerate(x["receiver_columns"]):
            candidates=column.get("R52_long_inverse_candidates")
            if isinstance(candidates,list) and candidates:
                candidate_choice=(column_index,candidates)
                break
        if candidate_choice is None:raise SystemExit("no R52 candidate available for missing-candidate mutation")
        candidate_column,candidates=candidate_choice;candidates.pop()
        missing_candidate=d/"missing_r52_candidate.json";missing_candidate.write_text(json.dumps(x))
        r4=run(verifier,projection,missing_candidate)
        require_reject(r4,"missing_R52_candidate","R52 inverse candidate identity-set mismatch")

        # Delete one selected-slot row from the two shared o7/C14 local certificates.
        x=copy.deepcopy(base);shared_choice=None
        for column_index,column in enumerate(x["receiver_columns"]):
            cert=column.get("shared_o7_14_slot_audit")
            if isinstance(cert,dict):
                shared_choice=(column_index,cert)
                break
        if shared_choice is None:raise SystemExit("shared o7 14-slot certificate was not emitted")
        shared_column,cert=shared_choice;cert["selected_slot_rows"].pop()
        missing_shared_slot=d/"missing_shared_14_slot.json";missing_shared_slot.write_text(json.dumps(x))
        r5=run(verifier,projection,missing_shared_slot)
        require_reject(r5,"missing_shared_14_slot","shared selected-slot physical identity-set mismatch")

        # A theorem-domain miss with no proved finite upper must remain NOT_ESTABLISHED, never zero.
        x=copy.deepcopy(base);unknown_choice=None
        for column_index,column in enumerate(x["receiver_columns"]):
            ext=column.get("external_source_intersection",{})
            if ext.get("R52_long_upper_status")=="NOT_ESTABLISHED":
                unknown_choice=(column_index,ext)
                break
        if unknown_choice is None:raise SystemExit("no NOT_ESTABLISHED R52 column available for false-zero mutation")
        unknown_column,ext=unknown_choice;ext["R52_long_Delta_upper"]="0"
        false_zero=d/"false_zero_r52_upper.json";false_zero.write_text(json.dumps(x))
        r6=run(verifier,projection,false_zero)
        require_reject(r6,"false_zero_R52_upper","external source intersection classification mismatch")

        # Find a shared o7/C14 column where a proved finite R52 upper leaves
        # an SW allowance strictly below the old component margin.
        x=copy.deepcopy(base);capacity_choice=None
        for column_index,column in enumerate(x["receiver_columns"]):
            c=column["column"]
            if c.get("R52_long_upper_status")!="PROVED_BY_COMPLETE_SELECTED_INVERSE_ENUMERATION":
                continue
            remaining=Q(c["remaining_SW_after_R21_and_R52_upper"])
            component=Q(c["remaining_component_margin"])
            if remaining+Q(1,1000)<component:
                capacity_choice=(column_index,c,remaining,component)
                break
        if capacity_choice is None:raise SystemExit("no column separates SW headroom from component margin")
        capacity_column,c,remaining,component=capacity_choice
        c["external_competition_delta_claim"]=str(remaining+Q(1,1000))
        overload=d/"external_SW_overload.json";overload.write_text(json.dumps(x))
        r7=run(verifier,projection,overload)
        require_reject(r7,"external_SW_overload","EXTERNAL_SW_CAPACITY_OVERLOAD")
        print(json.dumps({"positive_exit_code":ok.returncode,
          "missing_R21_exit_reason":r1.stderr.strip(),
          "wrong_root_reason":r2.stderr.strip(),
          "reversed_inverse_cycle_reason":r3.stderr.strip(),
          "missing_R52_candidate_reason":r4.stderr.strip(),
          "missing_shared_14_slot_reason":r5.stderr.strip(),
          "false_zero_R52_upper_reason":r6.stderr.strip(),
          "external_SW_overload_reason":r7.stderr.strip(),
          "reversal_target_column_index":selected_column,
          "reversal_full_source_key":selected_row["full_source_key"],
          "reversal_inverse_slot":selected_row["inverse_slot"],
          "missing_candidate_column_index":candidate_column,
          "false_zero_column_index":unknown_column,
          "SW_overload_column_index":capacity_column,
          "SW_remaining":str(remaining),"component_margin":str(component),
          "all_mutations_rejected":True},indent=2))
if __name__=="__main__":
    from fractions import Fraction as Q
    if len(sys.argv)!=4:raise SystemExit("usage: test_r62_zero_root_r21_repair.py projection.json audit.json verifier.py")
    main(*sys.argv[1:])
