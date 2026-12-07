#!/usr/bin/env python3
"""Hard assertions and a negative control over the sealed Run-74 high-group flow summary."""
import base64
import gzip
import hashlib
import json
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CERT = ROOT / "research/round62_one_column/certificates/high_group_flow_guard.json.gz.b64"
raw = gzip.decompress(base64.b64decode(CERT.read_bytes().strip()))
assert hashlib.sha256(raw).hexdigest() == "54545e2e8bf8ee9e53f26fe3a54c4ded7cb039ba1609c23dec51f7dcecef7c70"
d = json.loads(raw)
assert d["source"]["run_id"] == 47708902141
assert d["source"]["artifact_id"] == 16012973172
assert d["source"]["sha256"] == "cb7021913dd6c9eead717ba6067aac0102d52aac099e135cfdf8062d946ad917"

def overloaded(load: Q) -> bool:
    return load > 1

counts = d["counts"]
pools = d["pool_bounds"]
arr = d["arrangement_bounds"]
empty = d["empty_pool_bounds"]
assert counts["high_groups"] == 4
assert counts["valid_arrangements"] == 5280
assert counts["pool_records"] == 31400
assert counts["pool_overloaded_count"] == 0
assert counts["arrangement_overloaded_receiver_columns"] == 0
assert counts["worst_arrangement_receiver_overloaded_columns"] == 0
assert counts["cross_support_target_collisions"] == 0
assert Q(pools["maximum_rho_t"]) < 1
assert Q(pools["maximum_post_withdrawal_load"]) <= 1
assert Q(pools["maximum_h_t"]) == Q(2,3)
assert not overloaded(Q(pools["maximum_post_withdrawal_load"]))
assert not overloaded(Q(arr["maximum_final_receiver_load"]))
assert Q(arr["maximum_final_receiver_load"]) == Q(14590617991,32422790400)
assert counts["empty_pool_arrangements"] == 80
assert counts["empty_pool_by_group"] == {"0":40,"1":0,"2":0,"3":40}
assert Q(empty["maximum_final_receiver_load"]) == Q(2236705531,5124919800)
assert Q(empty["minimum_slack"]) == Q(2888214269,5124919800)
assert not overloaded(Q(empty["maximum_final_receiver_load"]))
assert len(d["receiver_audits"]) == 4
assert all(x["overloaded_columns"] == 0 for x in d["receiver_audits"])
assert all(not overloaded(Q(x["maximum_final_load"])) for x in d["receiver_audits"])

# Negative control: same overload predicate must catch an intentionally bad load.
assert not overloaded(Q(1))
assert overloaded(Q(5,4))

print(json.dumps({
    "source_run":d["source"]["run_id"],
    "arrangements":counts["valid_arrangements"],
    "pool_records":counts["pool_records"],
    "pool_overloads":counts["pool_overloaded_count"],
    "arrangement_receiver_overloads":counts["arrangement_overloaded_receiver_columns"],
    "max_pool_rho":pools["maximum_rho_t"],
    "max_post_withdrawal_load":pools["maximum_post_withdrawal_load"],
    "max_receiver_load":arr["maximum_final_receiver_load"],
    "empty_pool_rows":counts["empty_pool_arrangements"],
    "empty_pool_max_load":empty["maximum_final_receiver_load"],
    "empty_pool_min_slack":empty["minimum_slack"],
    "negative_control_detected":overloaded(Q(5,4)),
    "limits":"Validates a summary pinned to the sealed Run-74 artifact. Does not regenerate the four high groups or prove arbitrary-n completeness."
},indent=2,sort_keys=True))
