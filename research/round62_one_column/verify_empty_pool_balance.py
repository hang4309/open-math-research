#!/usr/bin/env python3
"""Validate the sealed 80 empty-pool arrangement summaries without rerunning Run 74."""
import base64
import gzip
import hashlib
import json
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CERT = ROOT / "research/round62_one_column/certificates/empty_pool_arrangements.json.gz.b64"
encoded = CERT.read_bytes().strip()
raw = gzip.decompress(base64.b64decode(encoded))
assert hashlib.sha256(raw).hexdigest() == "9c752af28580b261b17d12ee073afb614774b35b511b60869045f4ee347d3d00"
data = json.loads(raw)
assert data["source_artifact"]["run_id"] == 47708902141
assert data["source_artifact"]["artifact_id"] == 16012973172
assert data["source_artifact"]["flow_json_sha256"] == "cb7021913dd6c9eead717ba6067aac0102d52aac099e135cfdf8062d946ad917"

def overloaded(load: Q) -> bool:
    return load > 1

rows = data["rows"]
assert len(rows) == 80
assert data["counts"]["by_group"] == {"0": 40, "1": 0, "2": 0, "3": 40}
assert data["counts"]["all_pass_K_W"]
assert data["counts"]["all_f_positive"]
assert data["counts"]["all_have_actual_forward_exits"]
assert data["counts"]["all_have_actual_reverse_exits"]
assert data["counts"]["all_ell_zero"]
assert data["counts"]["overloaded_receiver_columns_total"] == 0
for row in rows:
    assert row["pool_targets"] == 0
    assert row["sum_rho_t"] == "0" and row["ell_s"] == "0"
    assert Q(row["K"]) >= 1 and Q(row["W"]) >= 1 and Q(row["f_s"]) > 0
    assert row["ordinary_root_exits_forward"] > 0
    assert row["ordinary_root_exits_reverse"] > 0
    assert row["overloaded_receiver_columns"] == 0
    assert not overloaded(Q(row["maximum_final_receiver_load"]))

max_load = max(Q(row["maximum_final_receiver_load"]) for row in rows)
assert max_load == Q(2236705531, 5124919800)
assert data["maximum_empty_arrangement_receiver_load"] == str(max_load)
assert Q(1) - max_load == Q(2888214269, 5124919800)

# Negative control: the exact same overload predicate must reject an overloaded
# synthetic receiver; this is not a separate hand-written condition.
assert not overloaded(Q(1))
assert overloaded(Q(5,4))

print(json.dumps({
    "source_run": data["source_artifact"]["run_id"],
    "empty_pool_rows": len(rows),
    "empty_pool_rows_by_group": data["counts"]["by_group"],
    "all_ell_zero": data["counts"]["all_ell_zero"],
    "all_original_f_positive": data["counts"]["all_f_positive"],
    "all_receiver_columns_under_capacity": True,
    "maximum_empty_row_receiver_load": str(max_load),
    "minimum_slack": str(Q(1)-max_load),
    "negative_control_overload_detected": overloaded(Q(5,4)),
    "limits": "Finite validation of the sealed four-high-group Run-74 artifact; no regeneration of the four-group flow and no arbitrary-n theorem."
}, indent=2, sort_keys=True))
