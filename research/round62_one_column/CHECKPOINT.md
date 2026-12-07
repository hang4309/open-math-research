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


## Run-12 exact artifact and all-class result

Run `47734694279`, job `146351879326`, completed successfully on exact checkout
`d8c1e3d3bde6a2939b1a9d2f9612b34a65803c33`. The Python audit, Lean installation/Mathlib cache step, and Lean compile all succeeded on that same checkout. Artifact `16023551895` contains `receiver_column.json` (172,097 bytes, SHA-256
`96f1eb5b2d994bfbd4e6d2d11c042a925c51c35c7415fbda18e45c7aa905b3c6`); archive size 5,496 bytes, archive SHA-256
`1f2b7ef3868810e5566ac2d97207e1ce5dc88e390d8a79ee0902e2116665025c`.

The exact receiver audit reports 28 formal inverse slots, all 28 passing K/W; 24 actual receiver-exit slots; and 18 actual selected directed old rows (m4/c4=2, m4/c5=4, m4/c6=12). There are 80 row-target incidences and 40 distinct full pool-target keys. All actual exit denominators are retained: 106 for each c4 row, 96 or 94 for c5 rows, and 86 for c6 rows.

Exact withdrawal/contribution groups:
- c4 (2 rows): ell (13069258205502412/4930712716763394855) each; contribution (6534629102751206/261327773988459927315) each
- c5 block 1 (2 rows): ell (727760323/600330174507) each; contribution (727760323/57631696752672) each
- c5 block 6 (2 rows): ell (217065354122/158035160834367) each; contribution (108532677061/7427652559215249) each
- c6 (12 rows): ell (4717/4277664) each; contribution (4717/367879104) each

Receiver baseline:
[
C_p=1/6,quad L_t=154030007/700348320,quad H_t=270754727/700348320.
]
Combined restoration:
[
31545500083852666498689307769478809410102855441/
122100779418518558210810883413064813622458807796620.
]
Final load:
[
377885747319967835969525410167689235289099359011009/
976806235348148465686487067304518508979670462372960
approx0.38685845119045914<1.
]
Remaining capacity:
[
598920488028180629716961657136829273690571103361951/
976806235348148465686487067304518508979670462372960.
]

The committed deterministic gzip/base64 certificate is
`certificates/receiver_column.json.gz.b64`; the directed/undirected diagnostic certificate is `certificates/receiver_column.directed.json.gz.b64`. The second certificate adds each target's undirected C14 equivalence class while retaining the directed C14 key. A directed 14-cycle and its reversal correspond to distinct successor permutations, hence distinct permanent terms and separate directed capacity columns. The current checker asserts directed keys differ under reversal while undirected classes agree.

The Run-12 Lean file at that time proved only generic uniform-restoration arithmetic and slot cardinality. The exact artifact fractions have since been added to `ReceiverColumn.lean`; the new exact-fraction Lean and axiom-audit run is pending on the current branch SHA. Do not attribute the later Lean theorems to Run 12.

## Remaining mathematical limits

- The R52 §11 short-pool target is (C5+M4+C14+) satellites; it does not retain a C4. Therefore the earlier "8 short slots disjoint from 28 C14 slots because C4 is retained" reason is invalid for this target. A separate 8/28 nonintersection proof has not been established. Mark it OPEN.
- R21's inverse map proves the analytic injectivity. A finite no-duplicate check on ((target,borrowed block,orientation)) is reversible by construction and is not an independent injectivity proof.
- The 80 empty-pool source arrangements have (ell_s=0) from the empty target sum, but this alone does not prove the original (f_s>0) source-row contribution is correctly retained in the complete source-union account. The required inequality/bookkeeping is OPEN.
- The one-column result is not the global 86-group or arbitrary-n receiver theorem. R52 §11 core-root short receiver type and all remaining source rows must be reconciled globally.
