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

- The R52 §11 short-pool target does not retain a separate C4 component. The earlier claim that its 8 short slots are disjoint from 28 C14 slots because C4 is retained was invalid. This has now been replaced by a source-side inverse-key proof: the C5 pool cycle absorbs the four short-C4 vertices, which are recovered by deleting the root and closing its two C5 neighbours; the long inverse uses a separate actual C14. For every source profile with one actual C4 and one actual C14, those components are disjoint by the source partition, so the short borrowed block and long borrowed block cannot coincide. A named exact 43-vertex instance and its shared capacity ledger are recorded below.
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

This finite inequality resolves the 80 empty-pool row balance only for the sealed four high groups and their 12-core ordinary {C4,C14} target type. The separate R52 §11 C5 short-pool 8/28 slot-separation issue is resolved by the named source-side inverse-key proof below; neither result establishes arbitrary-n selector completeness.


## Latest Lean repair — 2026-12-07

The failing Run 47740622617 was triggered by `64d7ae49828d9119d81d89501365617d67d61854`; its log confirms that exact checkout. Python, receiver JSON SHA+cmp, the sealed 80-empty-pool validator and the full sealed high-group guard all passed. Lean failed at line 83 because `field_simp` had already closed the equality goal and a redundant `ring` followed. The subsequent six unknown-constant diagnostics were caused by six duplicate `#print axioms` commands after `end NarayananR62OneReceiver`.

The current Lean source removes the redundant tactic and keeps all fourteen `#print axioms` declarations inside the namespace. The workflow no longer uses a whole-file grep count. It invokes `check_lean_axioms.py`, which requires the exact fourteen fully-qualified theorem names once each, permits a theorem to have no axioms, and checks each theorem's axiom set is a subset of {propext, Classical.choice, Quot.sound}. Any missing, duplicate, unexpected declaration or non-allowlisted axiom fails the run. This correction is awaiting a new exact-SHA CI result.


## R52 §11 short-C4 / long-C14 slots in the C5 pool — exact shared ledger

The earlier `C4 is retained` explanation was wrong: the R25 pool target does not list a separate C4. The correct distinction is source-side, not a claim about two separate target components. For a source profile with one actual short C4 and one actual long C14, those are distinct disjoint cycles in the source partition. The short inverse key retains the consumed short component C4 and an adjacent block of it; the long inverse key retains the actual C14 component and an adjacent block of it. Therefore their borrowed endpoint pairs cannot coincide. In the C5 pool description, the four short-C4 vertices are absorbed into the displayed C5 together with its distinguished root; deleting that root and closing its two C5 neighbours uniquely recovers the source-side C4. The C14 remains a separate target component. This does not require a separate C4 to remain in the pool target.

### Named exact 43-vertex instance

Use root (v=10), selected core support (U=(0,8,7,9,10)), and deletion matching (D=\{(0,8),(7,9)\}\). The pool C5 is
[
C_5=(10,o_6,o_7,o_8,o_9,10),
]
so its recovered short circle is (C_4=(o_6,o_7,o_8,o_9,o_6)). The directed long component is
[
C_{14}=(o_1,o_2,o_3,o_4,o_5,2,3,4,5,6,o_0,11,1,p_0).
]
The target component sizes are C5=5, residual matching D=4 vertices, C14=14, and four satellites=20, for order 43. The short vertices \(\{o_6,o_7,o_8,o_9\}\) and long vertices \(V(C_{14})\) are disjoint. The selector support U is metadata for the R50 pool allocation; it is not counted as an extra disjoint target component.

For each (i\in\mathbb Z/4\), let (p_i=(c_i,c_{i+1})) in C4 and let (P_i=(c_{i+2},c_{i+3})). The two short inverse records are
[
Q^{s}_{i,\epsilon}=(10,P_i^{\epsilon}),\qquad M^{s}_{i}=D\cup\{p_i\},\qquad \epsilon\in\{+,-\}.
]
All eight are legal because the root-to-path-endpoint F edges exist (all four C4 vertices are ordinary), and their complete original gates are (K=W=91/47>1). Each normalized slot weight is (1/28).

For each (j\in\mathbb Z/14), let (B_j=(y_j,y_{j+1})) and (P_j=(y_{j+2},\ldots,y_{j+13})) in C14. The long inverse records are
[
Q^{\ell}_{j,\epsilon}=(10,P_j^{\epsilon}),\qquad M^{\ell}_{j}=D\cup\{B_j\},\qquad \epsilon\in\{+,-\}.
]
There are 28 formal slots. The exact root-endpoint test makes blocks j=0,1,2,11,12 legal (10 directions). The original K/W gate then retains only j=0,1,2 (six directions); j=11,12 fail K=42/47. The six retained per-direction normalized weights are respectively (1/82,1/80,1/84), each twice.

The full keys include the common pool key `(root,U,D,directed C14)` plus the source component tag, borrowed block, direction, reconstructed Q and matching. The short borrowed endpoint set is \(\{o_6,o_7,o_8,o_9\}\); the long endpoint set is \(V(C_{14})\). They are disjoint, and source Q lengths are 3 and 13. Hence the eight short and 28 long slot identities do not collide. They nevertheless enter the SAME physical pool column and are summed together; no private short/long capacities are assigned.

With (A=47/39), \(\beta_4=13/188\), and \(\beta_{14}=3/188\), the complete old load is
[
H_s=8(1/28)=2/7,\qquad H_\ell=2(1/82+1/80+1/84)=2521/34440,
\]
[
H=H_s+H_\ell=12361/34440.
]
The 18 illegal long directions give (S_0=27/94); the four legal but K-rejected directions give (S_K=3/47); the unused qualified weight is (S_W=469453/1618680). Exact check:
[
H+S_0+S_K+S_W=1.
]
For this R50 support U, the two new-direction root weights are 1/2 each, so the aggregate physical-pool demand is (h_t=1). Therefore
[
\rho_t=\frac{H+h_t-1}{H}=1,\qquad (1-\rho_t)H+h_t=1.
]
This is the shared pool ledger: both short and long traffic are counted once in the same H, and the final pool load is exactly one. It is not two independently available capacities.

The executable certificate is `check_short_long_c5_target.py`; the one-column workflow runs it and preserves the JSON output. It asserts all 8/28 slots, legality, K/W, the disjoint full-key sets, and the exact shared ledger. This named target validates the structural argument and the exact accounting; the general noncollision follows from disjointness of the actual C4 and C14 source components. It does not prove arbitrary-n selector completeness.

## Latest exact-SHA CI failures and repairs

Run `47745362909` checked out the exact trigger revision for its run, passed Python, receiver JSON SHA/cmp, the 80-empty-pool guard and the sealed high-group overload guard. Lean compilation succeeded and printed all fourteen theorem closures. The per-declaration checker then failed because Lean wraps some axiom lists across multiple output lines; the first parser assumed one line per declaration. The parser now uses bounded multiline bracket matching, still requires the exact fourteen fully-qualified theorem names exactly once each, permits empty axiom sets, and enforces the per-theorem allowlist `{propext, Classical.choice, Quot.sound}`. New run `47746637937` is queued to validate the repaired parser and the new R52 slot certificate on one exact checkout.


## 2026-12-07 audit correction: named short-source withdrawal remains OPEN

The current exact 43-vertex script proves only the two displayed directed short-source rows and four sample recovery columns. Its four distinct original R25 pool targets each have old base load
`H_t=2501/6622`, and each has `h_t=1`, `rho_t=1`, and post-withdrawal load exactly one. Therefore the total old mass withdrawn from those four pool columns is
`4*(2501/6622)=5002/3311`.

Each of the two displayed directed short-source rows has `f_s=1/28` and four pool incidences, so its complete pool withdrawal is `ell_s=1/7`. Together the two displayed rows account for only `2/7`. The four sample recovery columns each receive `Delta_t=1/14`, again totaling `2/7`. The remaining old pool mass is exactly
`5002/3311-2/7=4056/3311`.

This difference is not rounding and is not accounted for by the two short rows. It belongs to other originally qualified source directions in the pool baselines. They may be long-source rows, but their complete source-row withdrawals, all actual ordinary-root exits, deduplicated physical target keys, and full receiver-column loads have not yet been reconstructed in this certificate. Status: **OPEN**. Do not infer global capacity from the sample `1/14` increment or from pool post-load exactly one.

The sealed Run-74 artifact is a separate finite high-group dataset. Its raw JSON is now deterministically audited by `audit_run74_raw_flow.py`, including 31,400 pool identities, 5,280 source-row withdrawal identities, 80 empty-pool rows, and end-to-end pool/receiver negative controls. It does not replace the missing long-source reconstruction for the named R52 short-source pools.


## 2026-12-07 full four-pool source-row reconstruction

A second checker, `check_r62_all_pool_source_rows.py`, consumes the already generated `short_long_c5_target.json`; it does not rerun the sealed Run-74 computation. It reconstructs every inverse slot of the four full physical pool keys, deduplicates by the complete directed source key, recomputes every source's full pool set `P_s`, and enumerates actual recovery target keys and complete receiver ledgers.

Exact source accounting:

- 4 physical pools; each has `H_t=2501/6622`, `S0=12/47`, `SK=3/47`, `SW=94357/311234`, `rho_t=1`, `h_t=1`, and post-withdrawal load 1.
- Each pool has 36 formal inverse slots and 16 qualified incidences: 8 short and 8 long. Across the four pools this is 144 formal incidences and 64 qualified incidences.
- Deduplication by complete source key leaves 44 actual directed rows: 12 short and 32 long. Their `|P_s|) distribution is 4 rows with four pool targets, 8 rows with two pool targets, and 32 long rows with one pool target. Every row satisfies `D_I f_s=1`, and its complete loss is `ell_s=f_s sum_{t in P_s} rho_t`.
- Per pool, `H_short=2/7`, `H_long=87/946`, and `H_t=2/7+87/946=2501/6622`. Across all four pools, total withdrawn old mass is `5002/3311=8/7+174/473`.

Complete restoration ledger:

- The two short rows shown by the earlier sample account for `2/7). The other ten short rows account for `6/7). All 12 short rows use the canonical core deletion pair and four legal directed exits each. After full-key deduplication, they occupy 24 short receiver columns, each with exactly two incoming rows. All 24 complete ledgers pass; maximum final load `300722/885885`, minimum remaining margin `5355536/41636595`. Total short restoration is `8/7).
- The 32 long rows have ordinary-root counts `g_s=0,1,2) with multiplicities 8,16,8. The 24 rows with nonempty ordinary-root exit sets restore `130/473) over 192 distinct ordinary-root receiver columns, each with two incoming rows. All 192 complete ledgers pass; maximum final load `74530243/153393900`, minimum remaining margin `26551/74448`.
- The remaining eight long rows have no ordinary-root exit at this C14 profile. Each has `f_s=ell_s=1/86`; their total `4/43) is **OPEN**. This is outside the stated R52 §12 long-repair domain `e>=30); here `e=14).

An exploratory core-root-10 alternative for those eight rows has 11 algebraically legal outputs outside the four enumerated pool keys per row. It gives 44 candidate columns, two arrivals per column, maximum local final load `2515/6622), and minimum local margin `93699/311234). This is not accepted restoration: positive-layer membership and exclusion from every other R25 pool have not been proved. The exact unresolved part of the previously reported `4056/3311) is therefore `4/43), after the other `6/7+130/473) is accounted for. The checker records every full source key, pool key, recovery target key, receiver load and margin in its JSON artifact.


### Run-74 raw-artifact scope limit

The raw Run-74 audit verifies the artifact's exact source hash, 31,400 pool records, 5,280 arrangement-row withdrawal identities, 80 empty-pool arrangements, and the recorded arrangement-level receiver maxima. Its artifact does not preserve the complete 122 receiver target keys and individual loads for each of the 80 empty-pool rows; the maximum-load field is a recorded summary, not independently recomputed from 80 complete receiver ledgers. Therefore the full 80-by-122 target-key and same-column reconstruction remains OPEN. Do not describe the raw-artifact audit as a full receiver-column proof.


## 2026-12-07 #47 correction: root-10 candidates and R25 demand

Claude #47 was read in full; it has no comments and was not replied to or closed.

R49 §6 and R50 §2 establish that each of the two NEW directed R25 source rows sends weight 1/2 to root 10 for a T10 group. Both directed rows map to the same complete physical pool key, so each T10 physical pool has aggregate h_t=1. The old checker incorrectly derived h_t from membership in the two OLD I output sets pool_plus and pool_minus; that provenance is replaced by an explicit two-new-R25-direction calculation. This is not a 1/8-per-old-output allocation.

The sealed Run-49 all-pool JSON (run 47759848167, artifact 16033692170, SHA-256 f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3) shows that each of the eight zero-ordinary-root long rows has 11 candidate targets, not 11 repair exits. Full physical-key classification finds 3 T10 R25 pool targets and 8 nonpool targets per row. Across the eight rows: 12 new T10 pool keys, 32 nonpool receiver keys, two incoming zero-root rows per candidate column. Together with the four prior T10 pool keys this is a 16-pool T10 subset. Each of the twelve new T10 pools has H_t=2501/6622, S0=12/47, SK=3/47, SW=94357/311234, h_t=1, rho_t=1 and post-load exactly one.

Thus each zero-root row hits at least four T10 pools in this subset (one old plus three new), so its T10-only withdrawal lower bound is 4/86=2/43. The eight rows contribute at least 16/43, not the previously claimed exact 4/43. The 32 nonpool columns have a conditional capacity calculation assuming no further pool hits: eight exits per row, 1/172 per exit, two arrivals per column, increment 1/86, maximum final load 441523/1191960 and minimum margin 1313681/4001580. This remains conditional, not a global restoration certificate.

**OPEN:** enumerate every actual core release root and every matching pair under the original R25 selector, not just root 10; close the full physical pool family, every source row's complete P_s and ell_s, and all shared receiver columns. The previous 44-candidate/11-exit claim and exact 4/43 remainder are superseded. The new root-10 checker only classifies this finite candidate family.

The manual workflow .github/workflows/narayanan-round62-root10-candidate-audit.yml consumes the sealed Run-49 artifact read-only and checks the root-10 candidate family plus arithmetic-only Lean 4.36.0 declarations. It is workflow-dispatch only and has not yet run. The last real Lean 4.36.0 success is Run 47759848167 on exact SHA 81c2fe6f609f68378773b94ba53399c090aee5e5. Lean's fourteen declarations do not formalize graph selector or arbitrary-n capacity.


## CI hardening follow-up

`check_lean_axioms.py` now has source-level negative controls for `private axiom`, `protected axiom`, `noncomputable opaque`, `extern`, `implemented_by`, `unsafe`, and `set_option debug.skipKernelTC true`. The source scan rejects these independently of the 14-declaration `#print axioms` allowlist. The existing one-column artifact upload list was also cleaned of the deleted duplicate output and repeated Lean receipt. No new CI was triggered because the repository-wide push fanout would rerun historical R61 and sealed workflows; the new root-10 workflow is manual-dispatch only and has not yet run.


### Exact repository state after #47 audit

Current research branch HEAD is `b76c5be8599095ebcdaf0792cd83a45349edb41e`. The root-10 Python audit output was locally executed from the sealed Run-49 input and has SHA-256 `3b45a968158a845d4752fc8ebc4d7dbba64b61a348c3c575c22e6d13f5fd043c`. The new workflow is manual-dispatch only and has not run. No new Lean 4.36.0 run is claimed; the prior Run-49 exact-SHA CI remains the real Lean receipt. The source scanner's new negative controls were tested directly with Python regex fixtures; they await the manual workflow's end-to-end run.
