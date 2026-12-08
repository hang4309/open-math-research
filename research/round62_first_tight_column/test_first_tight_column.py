#!/usr/bin/env python3
"""Five data mutations sent through the same independent first-tight verifier."""
import copy,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path

def fail(msg):raise SystemExit("FIRST_TIGHT_TEST_FAIL: "+msg)
def main():
    if len(sys.argv)!=8:fail("usage: test fixed projection repair backward certificate verifier output_dir")
    fixed,projection,repair,backward,certificate,verifier,outdir=sys.argv[1:]
    Path(outdir).mkdir(parents=True,exist_ok=True)
    original=json.load(open(certificate,encoding="utf-8"))
    base_out=str(Path(outdir)/"first-tight-independent-report.json")
    base=subprocess.run([sys.executable,"-I",verifier,fixed,projection,repair,backward,certificate,base_out],capture_output=True,text=True)
    if base.returncode!=0 or "FIRST_TIGHT_ACCEPT" not in base.stdout or "Traceback" in base.stdout+base.stderr:
        fail("positive certificate path did not accept cleanly: "+(base.stdout+base.stderr)[-3000:])
    cases=[
      ("wrong_physical_key",lambda x:x["receiver"]["target"].__setitem__("root",2),"selected physical key mismatch"),
      ("missing_inverse_slot",lambda x:x["receiver"]["inverse_slots"].pop(),"inverse slot count mismatch"),
      ("wrong_inverse_direction",lambda x:x["receiver"]["inverse_slots"][0].__setitem__("d",1),"inverse slot identity mismatch"),
      ("wrong_source_intersection",lambda x:x["receiver"].__setitem__("exact_sealed_720_intersection",[3264]),"sealed source intersection mismatch"),
      ("undercounted_source_increment",lambda x:x["receiver"].__setitem__("known_R50_increment","1/1763"),"known R50 increment mismatch")]
    mutations=[]
    with tempfile.TemporaryDirectory(prefix="r62-first-tight-mutations-") as td:
      for name,mutate,reason in cases:
        altered=copy.deepcopy(original);mutate(altered)
        path=str(Path(td)/(name+".json"));out=str(Path(td)/(name+"-must-not-exist.json"))
        with open(path,"w",encoding="utf-8") as f:json.dump(altered,f,sort_keys=True,separators=(",",":"))
        r=subprocess.run([sys.executable,"-I",verifier,fixed,projection,repair,backward,path,out],capture_output=True,text=True)
        combined=r.stdout+"\n"+r.stderr
        if r.returncode!=1:fail(name+" returned "+str(r.returncode)+" instead of 1: "+combined[-2500:])
        if "FIRST_TIGHT_REJECT: "+reason not in combined:fail(name+" did not emit exact reason "+reason+": "+combined[-2500:])
        if "Traceback" in combined:fail(name+" failed by traceback: "+combined[-2500:])
        if os.path.exists(out):fail(name+" unexpectedly wrote an accepted report")
        mutations.append({"name":name,"exit_code":r.returncode,"required_reason":reason,"no_traceback":True})
    summary={"positive_exit_code":base.returncode,"positive_report_sha256":hashlib.sha256(Path(base_out).read_bytes()).hexdigest(),
      "mutations":mutations,"all_five_exact_rejections":True,"no_tracebacks":True}
    with open(Path(outdir)/"negative-controls.json","w",encoding="utf-8") as f:json.dump(summary,f,sort_keys=True,indent=2);f.write("\n")
    print("FIRST_TIGHT_MUTATIONS_ACCEPT",json.dumps(summary,sort_keys=True))
if __name__=="__main__":main()
