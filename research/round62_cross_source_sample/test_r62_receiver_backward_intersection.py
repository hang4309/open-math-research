#!/usr/bin/env python3
"""Same-entrypoint negative controls for the receiver-backward intersection verifier."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
def run(verifier,fixed,r21,audit):
    return subprocess.run([sys.executable,"-I",str(verifier),str(fixed),str(r21),str(audit)],capture_output=True,text=True)
def reject_exact(r,reason,label):
    out=r.stdout+"\n"+r.stderr
    if r.returncode!=1 or "BACKWARD_INTERSECTION_REJECT: "+reason not in out or "Traceback" in out:
        raise SystemExit((label,r.returncode,out))
def main(fixed,r21,audit_path,verifier):
    base=json.loads(Path(audit_path).read_text())
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        good=d/"good.json";good.write_text(json.dumps(base))
        pos=run(verifier,fixed,r21,good)
        if pos.returncode!=0 or "independent_backward_intersection_accept" not in pos.stdout:
            raise SystemExit(("backward positive verifier failed",pos.returncode,pos.stdout,pos.stderr))
        x=copy.deepcopy(base);x["receiver_columns"][0]["sealed_zero_root_source_intersection"].pop()
        p1=d/"missing_source.json";p1.write_text(json.dumps(x))
        reject_exact(run(verifier,fixed,r21,p1),"intersection source count mismatch","missing source")
        x=copy.deepcopy(base);x["receiver_columns"][0]["sealed_zero_root_source_intersection"][0]["inverse_slot"]["direction"]=1
        p2=d/"wrong_slot_direction.json";p2.write_text(json.dumps(x))
        reject_exact(run(verifier,fixed,r21,p2),"source/slot field mismatch","wrong inverse slot direction")
        x=copy.deepcopy(base);x["pool_aggregation"]["pool_records"][0]["sum_inverse_f_s"]="0"
        p3=d/"wrong_pool_mass.json";p3.write_text(json.dumps(x))
        reject_exact(run(verifier,fixed,r21,p3),"pool inverse mass sum mismatch","wrong pool incidence mass")
        print(json.dumps({"positive_exit_code":0,"missing_source_exit_code":1,
          "wrong_slot_direction_exit_code":1,"wrong_pool_mass_exit_code":1,
          "all_rejections_specific":True,"no_traceback":True},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=5:raise SystemExit("usage: test.py fixedpoint.json r21.json backward-audit.json verifier.py")
    main(*sys.argv[1:])
