# R62 one-column inverse audit — corrected all-class checkpoint

## Fixed physical receiver key

The receiver is fixed by its complete key, not by taking the first item from an exit list:

- root: (o_{3,0});
- directed C14 modulo cyclic rotation, with reversal distinct:
  `(2,o0.0,5,6,11,10,9,o3.1,o3.2,o3.3,o3.4,o3.5,o3.6,o3.7)`;
- residual matching: ({(0,1),(3,4),(7,8)}).

The old implementation selected `physical_exits(...)[0]`, which did not encode this key. Its assertion failure at Run 47729510176 was real. The old two-source numerical receiver result is **withdrawn as incomplete**: it only searched the m4/c4 subfamily and omitted m4/c5 and m4/c6 inverse sources.

## Exhaustive inverse-source classes

For this exact receiver, its 28 formal C14 inverse slots split by the number of core vertices in the reconstructed Q13 source:

- m4/c4: 8 slots;
- m4/c5: 8 slots;
- m4/c6: 12 slots.

The m4/c4 selector candidates are matched against all 86 groups in the pinned
`m4c4_candidate_groups.json` (SHA-256
`9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d`).
The m4/c5 and m4/c6 candidates are reconstructed from the complete inherited
R50/R51 C7 support/root table and the exact mixed/ordinary matching rules in
`check_r62_fixed_core.py`. The pinned Run-31 fixed-core JSON
(`1fab189c68f550000696a315452a544c617b25e57cc949ad326391e7770d612b`)
records the structural exclusion for m4/c>=7: fewer than six core deletion
endpoints remain. Thus the relevant selector source classes for this receiver
are c4, c5, and c6, not just the 86 c4 groups.

Every inverse slot is checked against the original K>=1 and complete W>=1 gates,
then against the actual directed endpoint incidences for the fixed receiver.
A formal inverse reconstruction is not automatically an actual source-to-column
incidence.

## Global allocation on each associated core pool

For each actual old source row, its affected pool set is built using complete
keys:
[
T=(root, directed C14 modulo rotation, residual matching).
]
Within each fixed T only, repeated selector allocations are deduplicated by
((root,D)). The new checker computes each pool's (h_t) by reversing all 28
slots of that pool target and searching the relevant m4/c4, m4/c5, and m4/c6
selector classes. It records the source classes and c4 group indices supporting
each unique ((root,D)) allocation. This explicitly tests whether a selector
entry outside the 86 c4 groups contributes to the same physical pool.

For each selected target it then computes the complete (H_t), actual
[
\rho_t=\max(0,H_t+h_t-1)/H_t,
]
and for each directed old row the deduplicated complete withdrawal
[
\ell_s=f_s\sum_{t\in P_s}\rho_t.
]
Restoration is divided by the row's **complete actual ordinary-root exit set**,
not by a preselected or truncated denominator. Every contribution to the fixed
receiver is then summed across all actual source rows.

## Files and verification boundary

- `check_one_receiver_column.py`: full 28-slot inverse enumeration, c4/c5/c6 selector reconstruction, global per-pool support aggregation, actual withdrawals, and complete receiver restoration.
- `ReceiverColumn.lean`: proves the formal 14×2 slot count and generic exact uniform-restoration identities. It does **not** prove the graph enumeration, selector completeness, or receiver capacity.
- `.github/workflows/narayanan-round62-one-column.yml`: isolated Python run plus Lean setup through `leanprover/lean-action@v1.7.1`, with explicit Mathlib cache retrieval before compiling the Lean file.

No final receiver-load or positive-capacity claim is made until the corrected all-class Python output and Lean compile both pass on the same exact checkout SHA. A successful Lean arithmetic compile alone is not a graph-theoretic proof.

The earlier two-row m4/c4-only withdrawal and final-load figures are superseded and must not be reused. The arbitrary-n conjecture remains OPEN. This is one fixed receiver, not the global receiver-column family. R52 §11 core-root short-source receiver columns remain a separate obligation. No R63, main, CRIM, or Draft PR #5 changes.
