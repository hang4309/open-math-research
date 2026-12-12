#!/usr/bin/env python3
"""Exact-rational arithmetic check for the §70.25 historical T@10 opposite-Q pair.

This is deliberately a narrow replay of the already-recorded row-1 witness.
It does NOT reconstruct source keys, regenerate R25/R52 outputs, or certify
receiver-column capacity. Those require the private historical inputs.
"""
from fractions import Fraction as F
import json

# Frozen witness identity from HANDOFF §70.25.
f = F(1, 86)
pool_count = 4
rho = [F(1, 1)] * pool_count
ordinary_roots_per_source = 2
matching_pairs = 3
outputs_per_operation = 4
sources = 2

# R25: actual opposite directions have the same four complete T@10 keys.
actual_withdrawal_per_source = f * sum(rho, F(0))
actual_withdrawal_pair = sources * actual_withdrawal_per_source

# R52: each source dispatches 2 roots x 3 matching pairs x 4 outputs.
exits_per_source = ordinary_roots_per_source * matching_pairs * outputs_per_operation
exits_pair = sources * exits_per_source
allocation_per_exit = actual_withdrawal_per_source / exits_per_source
allocated_per_source = exits_per_source * allocation_per_exit
allocated_pair = exits_pair * allocation_per_exit

assert actual_withdrawal_per_source == F(2, 43)
assert actual_withdrawal_pair == F(4, 43)
assert exits_per_source == 24 and exits_pair == 48
assert allocation_per_exit == F(1, 516)
assert allocated_per_source == actual_withdrawal_per_source
assert allocated_pair == actual_withdrawal_pair

# Per-pool withdrawal from the two opposite sources: 2 * (1/86) * rho_t.
per_pool_pair_withdrawal = [sources * f * x for x in rho]
assert per_pool_pair_withdrawal == [F(1, 43)] * 4
assert sum(per_pool_pair_withdrawal, F(0)) == actual_withdrawal_pair

print(json.dumps({
    "status": "SOURCE_LEVEL_R52_ARITHMETIC_RECONCILED",
    "witness": "HANDOFF §70.25 archived receiver row 1; two opposite-Q sources",
    "f_s": str(f),
    "P_s_size": pool_count,
    "rho_by_pool": [str(x) for x in rho],
    "actual_withdrawal_per_source": str(actual_withdrawal_per_source),
    "actual_withdrawal_pair": str(actual_withdrawal_pair),
    "pair_withdrawal_by_pool": [str(x) for x in per_pool_pair_withdrawal],
    "R52_exits_per_source": exits_per_source,
    "R52_exits_pair": exits_pair,
    "uniform_allocation_per_exit": str(allocation_per_exit),
    "allocated_per_source": str(allocated_per_source),
    "allocated_pair": str(allocated_pair),
    "receiver_capacity": "NOT_CHECKED",
    "scope": "source-level allocation conservation only; not a 44,640-column capacity proof"
}, sort_keys=True, indent=2))
