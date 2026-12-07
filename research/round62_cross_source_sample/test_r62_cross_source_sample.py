#!/usr/bin/env python3
"""Same-entrypoint exact-reason negative controls for the cross-source sample."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
def run(verifier,fixed,r21,audit):
    return subprocess.run([sys.executable,"-I",str(verifier),str(fixed),str(r21),str(audit)],
        capture_output=True,text=True)
def require_reject(result,label,reason):
    combined=result.stdout+"\n"+result.stderr
    if result.returncode!=1:
        raise SystemExit((label+" did not exit exactly 1",result.returncode,combined))
    if "CROSS_SOURCE_REJECT: "+reason not in combined:
        raise SystemExit((label+" lacked the specific verifier rejection",result.returncode,combined))
    if "Traceback" in combined:
        raise SystemExit((label+" failed by traceback rather than verifier rejection",combined))
def main(fixed,r21,audit_path,verifier):
    base=json.loads(Path(audit_path).read_text())
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        good=d/"good.json";good.write_text(json.dumps(base))
        pos=run(verifier,fixed,r21,good)
        if pos.returncode!=0 or "independent_cross_source_sample_accept" not in pos.stdout:
            raise SystemExit(("positive verifier did not accept",pos.returncode,pos.stdout,pos.stderr))
        x=copy.deepcopy(base);x["first_collision"]["all_external_exit_keys"].pop()
        p1=d/"missing_exit.json";p1.write_text(json.dumps(x))
        require_reject(run(verifier,fixed,r21,p1),"missing exit","external exit key list length mismatch")
        x=copy.deepcopy(base);x["first_collision"]["shared_receivers"][0]["target_key"]["root"]=999
        p2=d/"wrong_shared_target.json";p2.write_text(json.dumps(x))
        require_reject(run(verifier,fixed,r21,p2),"wrong shared target","shared target physical key mismatch")
        x=copy.deepcopy(base);x["first_collision"]["shared_receivers"][0]["aggregate_known_incoming"]="1/1763"
        p3=d/"undercounted_shared_flow.json";p3.write_text(json.dumps(x))
        require_reject(run(verifier,fixed,r21,p3),"undercounted flow","shared column aggregate incoming mismatch")
        x=copy.deepcopy(base);x["first_collision"]["shared_receivers"][0]["operation"]["directed_output"]=1
        p4=d/"wrong_direction.json";p4.write_text(json.dumps(x))
        require_reject(run(verifier,fixed,r21,p4),"wrong direction","shared R21 operation witness mismatch")
        x=copy.deepcopy(base);x["first_collision"]["all_external_exit_keys"].append(copy.deepcopy(x["first_collision"]["all_external_exit_keys"][0]))
        p5=d/"duplicate_exit.json";p5.write_text(json.dumps(x))
        require_reject(run(verifier,fixed,r21,p5),"duplicate exit","duplicate external exit physical key")
        print(json.dumps({"positive_exit_code":pos.returncode,
          "missing_exit_exit_code":1,"wrong_shared_target_exit_code":1,
          "undercounted_shared_flow_exit_code":1,"wrong_direction_exit_code":1,
          "duplicate_exit_key_exit_code":1,
          "all_rejections_have_specific_CROSS_SOURCE_REJECT_reason":True,
          "no_mutation_failed_by_traceback":True},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=5:raise SystemExit("usage: test.py fixedpoint.json r21-repair.json audit.json verifier.py")
    main(*sys.argv[1:])
