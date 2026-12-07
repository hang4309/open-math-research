#!/usr/bin/env python3
"""Reproduce and quantify the currently documented R62 T10 evidence blockers.

This is a blocker checkpoint, NOT a certificate verifier. Exit 0 means the
known blockers were reproduced exactly; it does not mean the T10 closure passed.
"""
from __future__ import annotations
import gzip
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
AUDIT = ROOT / "audit/narayanan01/r62_full_t10"
CLOSURE = AUDIT / "audit_r62_full_t10_pool_closure.py"


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    proc = subprocess.run(
        [sys.executable, "-I", str(CLOSURE), "--help"],
        cwd=ROOT, text=True, capture_output=True,
    )
    if proc.returncode == 0 or "AssertionError" not in proc.stderr:
        raise SystemExit(
            "EXPECTED_IMPORT_BLOCKER_NOT_REPRODUCED: "
            f"returncode={proc.returncode}\n{proc.stdout}\n{proc.stderr}"
        )
    print("closure_import_blocker=REPRODUCED")
    print("closure_import_stderr=" + proc.stderr.strip().splitlines()[-1])

    ext = read_json(AUDIT / "external_receiver_competition_summary.json")
    compact = read_json(AUDIT / "pool_closure_summary.json")
    verification = read_json(AUDIT / "certificate_verification.json")

    total_pool_affected = int(ext["pool_affected_inverse_incidences"])
    external_pool_affected = int(ext["external_pool_affected_inverse_incidences"])
    internal_inverse_incidences = total_pool_affected - external_pool_affected
    recovery_edges = int(verification["source_receiver_incidences"])
    gap = internal_inverse_incidences - recovery_edges
    assert total_pool_affected == 129600
    assert external_pool_affected == 25920
    assert internal_inverse_incidences == 103680
    assert recovery_edges == 92160
    assert gap == 11520

    pool_hits = sum(int(v) for v in ext["selected_support_hit_incidences"].values())
    assert pool_hits == 518400 == 4 * total_pool_affected

    closure = compact["closure"]
    assert int(closure["sources"]) == 5760
    assert int(closure["pools"]) == 1440
    print("internal_inverse_incidences=103680")
    print("recorded_recovery_edges=92160")
    print("unreconciled_internal_difference=11520")
    print("pool_hit_unit=incidence_x_pool")
    print("pool_hit_total=518400")
    print("external_pool_affected_source_rows=11520")
    print("row_level_reconciliation=NOT_PROVIDED")
    print("root10_source_output_hash=NOT_REPRODUCED")
    print("exact_branch_source_closure=BLOCKED")
    print("capacity_certificate_scope=WITHDRAWN_FROM_GLOBAL_CLAIM")
    print("checkpoint_status=BLOCKERS_REPRODUCED_NOT_CERTIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
