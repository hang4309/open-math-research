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

The Run-12 Lean file at that time proved only generic uniform-restoration arithmetic and slot cardinality. Exact artifact fractions and further slack lemmas were added later. Run 47740622617/job 146370724331 checked out the older workflow-trigger SHA `64d7ae49828d9119d81d89501365617d67d61854`, not the then-current branch tip; Python, JSON SHA/cmp, the 80-row guard and sealed high-group guard passed, but Lean failed. The exact errors were `No goals to be solved` after `field_simp`, followed by six `#print axioms` unknown-constant errors because the corresponding prints had been placed outside the namespace. Both defects are now corrected in the current source; the replacement exact-SHA run must pass before claiming Lean green.

## Remaining mathematical limits

- The R52 §11 short-pool target is (C5+M4+C14+) satellites; it does not retain a C4. Therefore the earlier "8 short slots disjoint from 28 C14 slots because C4 is retained" reason is invalid for this target. A separate 8/28 nonintersection proof has not been established. Mark it OPEN.
- R21's inverse map proves the analytic injectivity. A finite no-duplicate check on ((target,borrowed block,orientation)) is reversible by construction and is not an independent injectivity proof.
- The 80 empty-pool source arrangements are RESOLVED only for the sealed four high groups and fixed 12-core ordinary {C4,C14} receiver construction. Their original f_s>0 remains in each actual receiver's baseline long inverse load by the R21 inverse identity; the finite slack inequality and all 80 exact receiver loads are recorded below. This does not establish arbitrary-n or the R52 §11 short C5 pool case.
- The one-column result is not the global 86-group or arbitrary-n receiver theorem. R52 §11 core-root short receiver type and all remaining source rows must be reconciled globally.


## Sealed 80 empty-pool source rows: finite balance inequality

The 80 no-pool arrangements were extracted read-only from Run 74 artifact 16012973172 (flow JSON SHA-256 `cb7021913dd6c9eead717ba6067aac0102d52aac099e135cfdf8062d946ad917`); no four-group computation was rerun. Their deterministic summary is sealed in `certificates/empty_pool_arrangements.json.gz.b64`. The validator `verify_empty_pool_balance.py` checks all 80 rows, their positive f_s and K/W gates, nonempty forward/reverse actual exits, empty target sums, zero withdrawals, all receiver loads below capacity, and a negative control.

For each of the 80 rows, (P_s=\varnothing), hence
[
\ell_s=f_s\sum_{t\in P_s}\rho_t=f_s\cdot0=0.
]
This does not discard its original coefficient: every actual ordinary-root exit determines a receiver key, and R21's inverse reconstruction recovers this source as one of that receiver's qualified long inverse slots. Its original coefficient (f_s=\beta/W_s=(3/188)/W_s=w_{14}/W_s) is therefore already one of the terms in the receiver's baseline (L_t). No pool withdrawal or extra restoration is needed for this unchanged row.

The base receiver inequality is the slack identity used by the original pool ledger:
[
S_0+S_K+S_W=1-H_t,
]
where
[
S_0=2(14-b)w_{14},qquad
S_K=(2b-q)w_{14},
]
[
S_W=(26/47-C_p)+
\sum_{i\in Q_{14}}w_{14}(1-1/W_i).
]
Here (ble14) is the number of legal long blocks, (qle2b) is the number of K/W-qualified directed long slots, and (Q_{14}) is that qualified-slot set. The eight short slots each have weight at most (w_4=13/188), so
[
C_p\le8w_4=26/47.
]
Every qualified long slot has (W_i\ge1). Thus (S_0,S_K,S_W\ge0), giving (H_t\le1). Together with (ell_s=0), this supplies the finite fixed-core balance for an empty-pool row: its original contribution stays in the baseline inverse column and no mass is withdrawn.

The sealed 80-row summary records:
- 40 empty rows in group 0 and 40 in group 3;
- all 80 have K>=1, W>=1, f_s>0, and actual forward/reverse exits;
- all have sum rho = ell_s = 0;
- no overloaded receiver columns;
- maximum, over all receiver columns of all 80 arrangements, is
  [
  2236705531/5124919800<1,
  ]
  leaving at least
  [
  2888214269/5124919800
  ]
  slack.

A companion guard over the complete sealed Run-74 summary checks 5,280 arrangements and 31,400 pool records: maximum rho is (76927/721597<1), maximum post-withdrawal pool load is exactly 1, pool overload count is zero, and all arrangement/receiver overload counts are zero. Its negative control feeds (5/4) to the same overload predicate and asserts rejection. This is a validator of the sealed artifact, not a rerun of the flow generator. The generator itself still records overload flags rather than asserting them; the guard provides the hard assertions for this frozen evidence.

This finite inequality resolves the 80 empty-pool row balance only for the sealed four high groups and their 12-core ordinary {C4,C14} target type. It does not settle the R52 §11 C5 short-pool 8/28 nonintersection or arbitrary-n selector completeness.


## Latest Lean repair — 2026-12-07

The failing Run 47740622617 was triggered by `64d7ae49828d9119d81d89501365617d67d61854`; its log confirms that exact checkout. Python, receiver JSON SHA+cmp, the sealed 80-empty-pool validator and the full sealed high-group guard all passed. Lean failed at line 83 because `field_simp` had already closed the equality goal and a redundant `ring` followed. The subsequent six unknown-constant diagnostics were caused by six duplicate `#print axioms` commands after `end NarayananR62OneReceiver`.

The current Lean source removes the redundant tactic and keeps all fourteen `#print axioms` declarations inside the namespace. The workflow no longer uses a whole-file grep count. It invokes `check_lean_axioms.py`, which requires the exact fourteen fully-qualified theorem names once each, permits a theorem to have no axioms, and checks each theorem's axiom set is a subset of {propext, Classical.choice, Quot.sound}. Any missing, duplicate, unexpected declaration or non-allowlisted axiom fails the run. This correction is awaiting a new exact-SHA CI result.
