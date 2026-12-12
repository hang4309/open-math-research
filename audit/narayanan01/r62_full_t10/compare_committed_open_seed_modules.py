#!/usr/bin/env python3
"""Compare the two committed R25 modules in one checkout and one process."""
import argparse
import collections
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path

INPUT_SHA = "f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3"
ROOT = Path(__file__).resolve().parent

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot import pinned module: " + str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def plain(x):
    if isinstance(x, (tuple, list)):
        return [plain(y) for y in x]
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    return x

def strict_equal(a, b, where="$"):
    if type(a) is not type(b):
        return {"path": where, "left_type": type(a).__name__, "right_type": type(b).__name__,
                "left": repr(a), "right": repr(b)}
    if isinstance(a, dict):
        if set(a) != set(b):
            return {"path": where, "left_fields": sorted(a), "right_fields": sorted(b)}
        for k in sorted(a):
            d = strict_equal(a[k], b[k], where + "." + k)
            if d:
                return d
        return None
    if isinstance(a, list):
        if len(a) != len(b):
            return {"path": where, "left_length": len(a), "right_length": len(b)}
        for i, (x, y) in enumerate(zip(a, b)):
            d = strict_equal(x, y, f"{where}[{i}]")
            if d:
                return d
        return None
    if a != b:
        return {"path": where, "left": repr(a), "right": repr(b)}
    return None

def key_text(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def run_negative_controls(helper, checker, row, h_selector, c_selector):
    bad_matching = json.loads(json.dumps(row))
    bad_matching["matching"][1] = [7, 8]
    bad_c4 = json.loads(json.dumps(row))
    bad_c4["retained_even"][0] = list(reversed(bad_c4["retained_even"][0]))
    cases = [
        ("mutated_core_matching_7_9_to_7_8", bad_matching),
        ("mutated_retained_C4_orientation", bad_c4),
    ]
    results = []
    for name, mutated in cases:
        h = helper.rejected(name, mutated, h_selector)
        c = checker.reject(name, mutated, c_selector)
        if not h.get("rejected") or not c.get("rejected"):
            raise AssertionError("negative control accepted: " + name)
        results.append({"name": name, "helper_rejected": h["rejected"],
                        "checker_rejected": c["rejected"]})
    return results

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    helper_path = ROOT / "repaired_open_seed_closure.py"
    checker_path = ROOT / "check_open_seed_r25_selector.py"
    helper_raw = helper_path.read_bytes()
    checker_raw = checker_path.read_bytes()
    expected = {
        "helper": (7892, "4721644b92b1d5e675c7a0305ce8c4f5eeeb10b7",
                   "d59e66b9b22d923a1978025df5c3b9edc61f95a6fee23f403c3eba13dbd80e85"),
        "checker": (8247, "059b8377c48682dab53f0ca82f2d3828e4ecb654",
                    "0731f4d6aea1c24b62263b6c8f62d1e74550b9b4de68bf2179cb178f9d53bbac"),
    }
    actual = {}
    for name, raw in (("helper", helper_raw), ("checker", checker_raw)):
        sha256 = hashlib.sha256(raw).hexdigest()
        import subprocess
        blob = subprocess.check_output(
            ["git", "hash-object", str(helper_path if name == "helper" else checker_path)],
            text=True).strip()
        actual[name] = {"bytes": len(raw), "git_blob": blob, "sha256": sha256}
        if (len(raw), blob, sha256) != expected[name]:
            raise SystemExit("SOURCE_IDENTITY_MISMATCH " + name + " " + repr(actual[name]))

    helper = load("r62_committed_repaired_helper", helper_path)
    checker = load("r62_committed_independent_checker", checker_path)
    with zipfile.ZipFile(args.artifact) as z:
        raw = z.read("all_pool_source_rows.json")
    input_sha = hashlib.sha256(raw).hexdigest()
    if input_sha != INPUT_SHA:
        raise SystemExit("SEALED_INPUT_SHA_MISMATCH " + input_sha)
    data = json.loads(raw)
    rows = [r for r in data["source_rows"] if r.get("status", "").startswith("OPEN")]
    if len(data["source_rows"]) != 44 or len(rows) != 8:
        raise SystemExit("EXPECTED_44_ROWS_8_OPEN")

    h_selector = helper.positive_signatures()
    c_selector = checker.signatures()
    if len(h_selector) != 19 or len(c_selector) != 19:
        raise AssertionError("positive signature count mismatch")
    row_results = []
    helper_all, checker_all = [], []
    first_difference = None
    for i, row in enumerate(rows):
        h = helper.verify(row, i, h_selector)
        c = checker.verify(row, c_selector)
        diff = strict_equal(h["outputs"], c["outputs"], f"row[{i}].outputs")
        if diff and first_difference is None:
            first_difference = diff
        # Compare selected operation fields as well as all 4 full output keys.
        h_selection = {"root": h["selected_signature"][0],
                       "residual_matching": h["selected_signature"][1],
                       "support": h["support"], "weight": h["weight"],
                       "borrowed_pair": h["borrowed_pair"]}
        c_selection = {"root": c["selection"]["root"],
                       "residual_matching": plain(c["selection"]["residual_matching"]),
                       "support": c["selection"]["support"], "weight": c["selection"]["weight"],
                       "borrowed_pair": plain(c["selection"]["borrowed_pair"])}
        selection_diff = strict_equal(h_selection, c_selection, f"row[{i}].selection")
        if selection_diff and first_difference is None:
            first_difference = selection_diff
        if diff or selection_diff:
            break
        helper_all.extend(h["outputs"])
        checker_all.extend(c["outputs"])
        row_results.append({"row": i, "output_count": len(h["outputs"]),
                            "fieldwise_outputs_equal": True, "selection_equal": True})
    if first_difference is not None:
        report = {"status": "FAIL_FULL_KEY_MISMATCH", "first_difference": first_difference,
                  "rows_compared": len(row_results), "sources": actual,
                  "input_sha256": input_sha}
        Path(args.output).write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True))
        raise SystemExit(1)
    if len(helper_all) != 32 or len(checker_all) != 32:
        raise AssertionError("expected 32 output records on each side")
    h_counts = collections.Counter(key_text(k) for k in helper_all)
    c_counts = collections.Counter(key_text(k) for k in checker_all)
    if h_counts != c_counts:
        raise AssertionError("global complete-key multiplicity mismatch")
    if len(h_counts) != 16:
        raise AssertionError("expected 16 distinct full directed keys")
    controls = run_negative_controls(helper, checker, rows[0], h_selector, c_selector)
    report = {
        "status": "PASS_EXACT_COMMITTED_MODULES_SAME_PROCESS",
        "input": {"artifact": 16033692170, "run": 47759848167,
                  "member": "all_pool_source_rows.json", "bytes": len(raw),
                  "sha256": input_sha},
        "sources": actual,
        "counts": {"source_rows": 44, "open_rows": 8,
                   "positive_signatures_helper": len(h_selector),
                   "positive_signatures_checker": len(c_selector),
                   "rows_compared": len(row_results),
                   "helper_records": len(helper_all), "checker_records": len(checker_all),
                   "distinct_complete_directed_keys": len(h_counts),
                   "global_multiplicity_distribution":
                       dict(collections.Counter(h_counts.values()))},
        "rows": row_results,
        "negative_controls": controls,
        "first_difference": None,
        "normalization": "Original module outputs compared recursively with exact Python type checks; directed cycle sequences preserved as emitted; vertex values retain int/string identity; list order and row association preserved; global multiset multiplicities checked separately."
    }
    out = (json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    Path(args.output).write_bytes(out)
    print(json.dumps({"status": report["status"], "counts": report["counts"],
                      "negative_controls": controls,
                      "report_bytes": len(out),
                      "report_sha256": hashlib.sha256(out).hexdigest()}, sort_keys=True))

if __name__ == "__main__":
    main()
