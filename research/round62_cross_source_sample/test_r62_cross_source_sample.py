#!/usr/bin/env python3
"""Same-entrypoint negative controls for the cross-source capacity sample."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
def run(verifier,fixed,r21,audit):
    return subprocess.run([sys.executable,"-I",str(verifier),str(fixed),str(r21),str(audit)],capture_output=True,text=True)
def main(fixed,r21,audit_path,verifier):
    base=json.loads(Path(audit_path).read_text())
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        good=d/"good.json";good.write_text(json.dumps(base))
        pos=run(verifier,fixed,r21,good)
        if pos.returncode!=0:raise SystemExit(("positive sample verifier failed",pos.returncode,pos.stdout,pos.stderr))
        x=copy.deepcopy(base);x["first_collision"]["all_external_exit_keys"].pop()
        p1=d/"missing_exit.json";p1.write_text(json.dumps(x));r1=run(verifier,fixed,r21,p1)
        if r1.returncode!=1:raise SystemExit(("missing exit not rejected with exact 1",r1.returncode,r1.stdout,r1.stderr))
        x=copy.deepcopy(base);x["first_collision"]["shared_receivers"][0]["target_key"]["root"]=999
        p2=d/"wrong_shared_target.json";p2.write_text(json.dumps(x));r2=run(verifier,fixed,r21,p2)
        if r2.returncode!=1:raise SystemExit(("wrong shared physical key not rejected with exact 1",r2.returncode,r2.stdout,r2.stderr))
        x=copy.deepcopy(base);x["first_collision"]["shared_receivers"][0]["aggregate_known_incoming"]="1/1763"
        p3=d/"undercounted_shared_flow.json";p3.write_text(json.dumps(x));r3=run(verifier,fixed,r21,p3)
        if r3.returncode!=1:raise SystemExit(("undercounted cross-source flow not rejected with exact 1",r3.returncode,r3.stdout,r3.stderr))
        x=copy.deepcopy(base);x["first_collision"]["shared_receivers"][0]["operation"]["directed_output"]=1
        p4=d/"wrong_direction.json";p4.write_text(json.dumps(x));r4=run(verifier,fixed,r21,p4)
        if r4.returncode!=1:raise SystemExit(("wrong directed output not rejected with exact 1",r4.returncode,r4.stdout,r4.stderr))
        print(json.dumps({"positive_exit_code":pos.returncode,"missing_exit_exit_code":r1.returncode,
            "wrong_shared_target_exit_code":r2.returncode,"undercounted_shared_flow_exit_code":r3.returncode,
            "wrong_direction_exit_code":r4.returncode,"all_mutations_rejected":all(x.returncode==1 for x in (r1,r2,r3,r4))},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=5:raise SystemExit("usage: test.py fixedpoint.json r21-repair.json audit.json verifier.py")
    main(*sys.argv[1:])
