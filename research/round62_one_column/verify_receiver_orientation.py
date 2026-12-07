#!/usr/bin/env python3
"""Build and verify per-target undirected C14 equivalence diagnostics."""
import ast
import base64
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(sys.argv[1])
OUTPUT = Path(sys.argv[2])
raw = SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "96f1eb5b2d994bfbd4e6d2d11c042a925c51c35c7415fbda18e45c7aa905b3c6"
data = json.loads(raw)

def atom_key(x):
    return (isinstance(x,str),str(x))

def canon_directed(cycle):
    cycle = tuple(cycle)
    return min((cycle[i:]+cycle[:i] for i in range(len(cycle))),
               key=lambda z:tuple(atom_key(x) for x in z))

def canon_undirected(cycle):
    cycle = tuple(cycle)
    return min(canon_directed(cycle),canon_directed(tuple(reversed(cycle))),
               key=lambda z:tuple(atom_key(x) for x in z))

items = {}
target_keys = [data["receiver_key"]]
target_keys.extend(t["target_key"] for row in data["actual_source_rows"]
                   for t in row["pool_targets"])
for key in target_keys:
    cycle = tuple(ast.literal_eval(x) for x in key["directed_C14_mod_rotation"])
    record = {
        "root":key["root"],
        "directed_C14_mod_rotation":key["directed_C14_mod_rotation"],
        "undirected_C14_equivalence_class":[repr(x) for x in canon_undirected(cycle)],
        "residual_matching":key["residual_matching"]
    }
    identity = json.dumps({
        "root":record["root"],
        "directed_C14_mod_rotation":record["directed_C14_mod_rotation"],
        "residual_matching":record["residual_matching"]
    },sort_keys=True)
    items[identity] = record

targets = [items[k] for k in sorted(items)]
receiver_cycle = tuple(ast.literal_eval(x) for x in data["receiver_key"]["directed_C14_mod_rotation"])
reverse = tuple(reversed(receiver_cycle))
assert canon_directed(receiver_cycle) != canon_directed(reverse)
assert canon_undirected(receiver_cycle) == canon_undirected(reverse)
out = {
    "scope":"undirected equivalence diagnostic for every directed receiver/pool target in the exact Run-12 one-column JSON; capacity keys remain directed",
    "source_json_sha256":hashlib.sha256(raw).hexdigest(),
    "target_count":len(targets),
    "reversal_regression":{"directed_keys_distinct":True,"undirected_classes_equal":True},
    "targets":targets
}
actual = (json.dumps(out,indent=2,sort_keys=True)+"\n").encode()
assert hashlib.sha256(actual).hexdigest() == "32b7562c6fd00b721345c67eb80b06d3b6db17254ce34194bcfed4a4281f4e22"
expected_gz_b64 = (ROOT/"research/round62_one_column/certificates/receiver_column.directed.json.gz.b64").read_bytes()
expected = gzip.decompress(base64.b64decode(expected_gz_b64.strip()))
assert hashlib.sha256(expected).hexdigest() == hashlib.sha256(actual).hexdigest()
assert actual == expected
OUTPUT.write_bytes(actual)
print(json.dumps({
    "target_count":len(targets),
    "source_json_sha256":hashlib.sha256(raw).hexdigest(),
    "orientation_json_sha256":hashlib.sha256(actual).hexdigest(),
    "directed_reversal_distinct":True,
    "undirected_equivalence_same":True
},indent=2,sort_keys=True))
