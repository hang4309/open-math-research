#!/usr/bin/env python3
"""Exact per-declaration Lean axiom allowlist and parser regression tests."""
import argparse,re,tempfile
from collections import Counter
from pathlib import Path

EXPECTED={
 "NarayananR62OneReceiver.formal_long_inverse_slots",
 "NarayananR62OneReceiver.exact_final_load_decomposition",
 "NarayananR62OneReceiver.exact_remaining_capacity",
 "NarayananR62OneReceiver.receiver_column_strictly_below_capacity",
 "NarayananR62OneReceiver.receiver_remaining_capacity_positive",
 "NarayananR62OneReceiver.uniform_row_restoration",
 "NarayananR62OneReceiver.two_directed_rows_share_column",
 "NarayananR62OneReceiver.short_slot_weight_capacity",
 "NarayananR62OneReceiver.long_qualified_slot_slack_nonnegative",
 "NarayananR62OneReceiver.long_missing_block_slack_nonnegative",
 "NarayananR62OneReceiver.long_slot_weight_slack_nonnegative",
 "NarayananR62OneReceiver.empty_pool_row_withdrawal_zero",
 "NarayananR62OneReceiver.short_component_slack_nonnegative",
 "NarayananR62OneReceiver.receiver_base_load_le_one",
}
ALLOWED={"propext","Classical.choice","Quot.sound"}
DEPEND=re.compile(r"'([^']+)'\s+depends on axioms:\s*\[(.*?)\]",re.S)
NO_AXIOMS=re.compile(r"'([^']+)'\s+does not depend on any axioms")
FORBIDDEN_SOURCE_PATTERNS={
 "modified axiom/opaque declaration":re.compile(r"(?m)^\\s*(?:(?:private|protected|noncomputable|partial|unsafe)\\s+)*(?:axiom|opaque)\\s+[A-Za-z_]"),
 "unsafe declaration":re.compile(r"(?m)^\\s*unsafe\\s+(?:def|theorem|opaque)\\s+"),
 "implemented_by attribute":re.compile(r"(?i)@\\[[^\\]]*\\bimplemented_by\\b"),
 "extern declaration/attribute":re.compile(r"(?i)\\bextern\\b"),
 "kernel type-check bypass":re.compile(r"(?i)\\bdebug\\.skipKernelTC\\b"),
}

class AuditError(AssertionError):pass

def parse(text):
 found={}
 for m in DEPEND.finditer(text):
  name,body=m.groups()
  found.setdefault(name,[]).append({x.strip() for x in body.split(",") if x.strip()})
 for m in NO_AXIOMS.finditer(text):
  found.setdefault(m.group(1),[]).append(set())
 return found

def audit(text):
 found=parse(text);counts=Counter({k:len(v) for k,v in found.items()})
 if set(found)!=EXPECTED:
  raise AuditError({"missing":sorted(EXPECTED-set(found)),"unexpected":sorted(set(found)-EXPECTED)})
 if any(counts[k]!=1 for k in EXPECTED):
  raise AuditError({"duplicate_declarations":{k:v for k,v in counts.items() if v!=1}})
 for name in sorted(EXPECTED):
  extra=found[name][0]-ALLOWED
  if extra:raise AuditError({"declaration":name,"non_allowlisted_axioms":sorted(extra)})
 return found

def source_audit(path):
 source=Path(path).read_text(encoding="utf-8")
 bad=[]
 for label,pattern in FORBIDDEN_SOURCE_PATTERNS.items():
  for match in pattern.finditer(source):
   line=source.count("\\n",0,match.start())+1
   bad.append({"rule":label,"line":line,"text":match.group(0)})
 if bad:raise AuditError({"forbidden_source_declarations":bad})

def expect_reject(text,label):
 try:audit(text)
 except AuditError:return
 raise AssertionError(f"{label} negative control was accepted")

def self_test(fixture):
 base=Path(fixture).read_text(encoding="utf-8")
 assert len(audit(base))==14
 first=next(iter(parse(base)))
 first_match=next(m for m in DEPEND.finditer(base) if m.group(1)==first)
 no_axiom_text=base[:first_match.start()]+f"'{first}' does not depend on any axioms"+base[first_match.end():]
 assert audit(no_axiom_text)[first]==[set()]
 expect_reject(base.replace("Quot.sound]","Quot.sound, sorryAx]",1),"additional axiom")
 expect_reject(base+"\n"+first_match.group(0),"duplicate declaration")
 expect_reject(base.replace(first_match.group(0),"",1),"missing declaration")
 expect_reject(base+"\n'Unexpected.theorem' does not depend on any axioms\n","unexpected declaration")
 for decl in ("axiom fakeFalse : False\\n","private axiom fakePrivateFalse : False\\n",
              "protected axiom fakeProtectedFalse : False\\n","opaque fakeValue : Nat\\n",
              "noncomputable opaque fakeNoncomputable : Nat\\n",
              "@[implemented_by fakeValueImpl] def fakeValue : Nat := 0\\n",
              "@[extern \\"fakeExtern\\"] def fakeExtern : Nat := 0\\n",
              "set_option debug.skipKernelTC true\\n",
              "unsafe def fakeUnsafe : Nat := 0\\n"):
  with tempfile.NamedTemporaryFile("w",encoding="utf-8",delete=False) as f:
   f.write(decl);name=f.name
  try:
   try:source_audit(name)
   except AuditError:pass
   else:raise AssertionError(f"source escape-hatch negative control accepted: {decl!r}")
  finally:Path(name).unlink(missing_ok=True)
 print("PASS: 14 Lean declarations; multiline lists; no-axiom case; extra/duplicate/missing/unexpected/source escape-hatch negative controls")

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("lean_output");ap.add_argument("--source",required=True);ap.add_argument("--self-test-fixture",required=True)
 args=ap.parse_args();self_test(args.self_test_fixture);source_audit(args.source)
 found=audit(Path(args.lean_output).read_text(encoding="utf-8"))
 print("PASS: exactly 14 expected fully-qualified theorem declarations audited once each")
 for name in sorted(EXPECTED):
  axioms=sorted(found[name][0])
  print(f"{name}: "+(", ".join(axioms) if axioms else "no axioms"))
if __name__=="__main__":main()
