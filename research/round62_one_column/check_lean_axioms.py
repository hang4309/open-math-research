#!/usr/bin/env python3
"""Per-declaration allowlist audit for ReceiverColumn.lean #print axioms output."""
import re
import sys
from collections import Counter

EXPECTED = {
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
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
text = open(sys.argv[1], encoding="utf-8").read()
found = {}
# Lean pretty-prints long axiom lists over multiple lines. Parse the whole
# output with a non-greedy bracket match instead of assuming one line per
# theorem. The closing bracket bounds each record.
for m in re.finditer(r"'([^']+)'\\s+depends on axioms:\\s*\\[(.*?)\\]", text, re.S):
    name, body = m.groups()
    axioms = {x.strip() for x in body.split(",") if x.strip()}
    found.setdefault(name, []).append(axioms)
for m in re.finditer(r"'([^']+)'\\s+does not depend on any axioms", text):
    name = m.group(1)
    found.setdefault(name, []).append(set())

counts = Counter({name: len(values) for name, values in found.items()})
assert set(found) == EXPECTED, {
    "missing": sorted(EXPECTED-set(found)),
    "unexpected": sorted(set(found)-EXPECTED),
}
assert all(counts[name] == 1 for name in EXPECTED), counts
for name in sorted(EXPECTED):
    axioms = found[name][0]
    assert axioms <= ALLOWED, (name, sorted(axioms-ALLOWED))

print("PASS: exactly 14 expected theorem declarations audited once each")
for name in sorted(EXPECTED):
    axioms = sorted(found[name][0])
    print(f"{name}: " + (", ".join(axioms) if axioms else "no axioms"))
