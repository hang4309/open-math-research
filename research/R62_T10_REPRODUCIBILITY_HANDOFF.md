# R62 T10 reproducibility handoff — blocker checkpoint

Date: 2026-12-07 (UTC+8)
Scope: `hang4309/open-math-research:narayanan-01-20261201` only.
Do not start R63. Do not touch main, CRIM, Draft PR #5, or Claude issues.
Do not rerun Run 49, Run 74, R61, or the old 43-point generator.

## 0. Exact branch checkpoint

The branch was read immediately before the checkpoint sequence at
`66f483338c60834a12b191c37b06f1082704cba2`. No concurrent/late commit was
present. The following small commits were then made sequentially, checking the
branch after each write:

- `4608d3c9872fd702a9f352559008997d234585b8`: add executable blocker reproduction.
- `5ed8bd6dfbcc9fc35348e46503e4111b32b1866d`: correct its repository-root path.
- `c39e6849277541975c77897e8462c6b244624591`: add push-triggered exact-SHA blocker CI.
- `806e2fca04089100fb1d402076973ebf31cf5434`: withdraw the old certificate PASS.
- `3da9b702d846b8580857a46a138776bb72dc9688`: mark the old README instructions historical/withdrawn.

At the time of writing this handoff, the branch was read as exactly
`3da9b702d846b8580857a46a138776bb72dc9688`, with no ahead/behind commits
relative to that SHA. Re-read the branch before any subsequent write.

## 1. Exact-SHA blocker CI receipt

Workflow: `.github/workflows/narayanan-r62-t10-blocker-reproduction.yml`
Run: [47819912500](https://github.com/hang4309/open-math-research/actions/runs/47819912500)
Job: `146631455891`
Conclusion: SUCCESS (this is a successful reproduction of blockers, NOT a
successful T10 certificate).

The log proves checkout SHA equals trigger SHA:
`c39e6849277541975c77897e8462c6b244624591`.
Runtime: CPython 3.12.16. Actual output:

- `closure_import_blocker=REPRODUCED`
- `internal_inverse_incidences=103680`
- `recorded_recovery_edges=92160`
- `unreconciled_internal_difference=11520`
- `pool_hit_total=518400`
- `root10_source_output_hash=NOT_REPRODUCED`
- `checkpoint_status=BLOCKERS_REPRODUCED_NOT_CERTIFIED`

The workflow is deliberately a blocker reproducer. It does not execute Lean,
the closure computation, C++, or the old verifier. No Lean 4.36.0 receipt
exists for this checkpoint.

## 2. First blocker: exact historical closure source not recovered

The current branch file
`audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py`
constructs `POOL_SPECS` from every root in each of six C5 supports, which
creates 30 (root, deletion-matching) keys, then asserts
`len(POOL_SPECS)==19` at module import. Exact reproduction:
`python3 -I <script> --help` exits nonzero with `AssertionError`.

The 19 signatures apply only when roots are restricted to the positive-weight
root sets in `PER_DIRECTION`. That is a different selector domain. A proposed
one-line loop substitution was also tested in the prior Claude audit and then
failed later: the eight OPEN seed rows had zero `selected_pool_hits`, not four.
Do not make that substitution and call the script repaired.

The historical handoff describes two local Python source files:
- 24,493 bytes, SHA-256
  `7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328`;
- normalized 24,527 bytes, SHA-256
  `12f7f66736881d3959fa441966b27350cdfd19246c69ab57a402cd8e747c7867`.

The current repository file is not byte-identical to either source. The local
evidence archive mentioned by the previous handoff was not available in the
repository or connected conversation/library file search during this session.
The old Run-49 artifact 16033692170 is only the sealed input, not the missing
24,493/24,527-byte source. Therefore the true run source has NOT been recovered.
Do not invent a replacement from the current branch file. If the exact source
cannot be located, the corresponding closure certificate remains withdrawn.

The root-10 output hash `3b45a968…` was also not reproduced from the committed
root-10 script; the audited branch versions reportedly produce
`1d2abb8e…` and `8ec0b089…`. The exact original source/output pairing remains
unverified.

## 3. Withdrawal and verifier defects

`certificate_verification.json` now has
`status=WITHDRAWN_NOT_REPRODUCED_ON_BRANCH_HEAD` and
`capacity=NOT_CERTIFIED`. The README no longer describes the branch as a
reproducible finite audit; its old replay commands are historical provenance
only.

The previous verifier is not independent: it imports the audited closure
module for `source_key`, `target_json_key`, `freeze`, `thaw`, and
`SATELLITES`, so it also fails before reading certificate data. It checks
capacity by expected text lines rather than recomputing each column's
`H,S0,SK,SW,Delta`; its negative controls are constant arithmetic, not
mutated data passed through the same path. It does not verify all compressed
input hashes. The C++ checker's decomposition assertions reuse values derived
from the same calculation, and its negative control subtracts a constant from
the already-computed minimum margin. These cannot be cited as independent
acceptance.

The Lean source scanner findings in Claude #49/#50 remain open: several
legal axiom/opaque declarations bypass the source regex. The arithmetic-only
Lean file is not a formalization of the graph selector or arbitrary-n theorem.

## 4. 103,680 versus 92,160: exact distinction and unresolved rows

The published external scan reports:
- total pool-affected inverse incidences: 129,600;
- external pool-affected inverse incidences: 25,920;
- therefore the T10 component's inverse-incidence count is
  129,600 - 25,920 = 103,680;
- the old component certificate records 92,160 source-to-receiver recovery
  edges;
- difference: 103,680 - 92,160 = 11,520.

Thus the T10 component has 18 reported inverse incidences per 5,760 source
rows, while the old recovery edge table has 16 per row. The numeric difference
is exactly 2 per row. This is an arithmetic reconciliation of aggregate
counts only. There is no row-level evidence yet identifying the two excess
inverse incidences, proving they are non-restoring, or classifying them as
duplicates/invalid directions. Do not silently equate inverse incidences with
recovery edges.

Separately, the external scan reports 11,520 additional pool-affected source
rows and 25,920 external inverse incidences. The matching numeral 11,520 does
not establish that these external source rows are the same objects as the
11,520 internal incidence discrepancy. They are different units and must not
be conflated.

The support-hit values T=472,320 and V=46,080 sum to 518,400, which equals
4 x 129,600. Their unit is inverse-incidence x pool-hit, not inverse
incidences. The current blocker script asserts this aggregate identity and
labels the unit accordingly. A separate per-inverse-incidence T/V distribution
has not been established.

Required next artifact: a deterministic per-source reconciliation table
with full physical source key, selected pool key, R21 inverse slot identity,
qualification, whether it enters a recovery edge, and the exact reason for
every non-edge. It must sum independently to 103,680 and 92,160 and explain
the 11,520 difference row by row.

## 5. Next mathematical obligation

Only after exact source recovery and the row-level reconciliation:

1. Correct C5 output to actual forward outputs, not direction labels.
2. Rebuild the closure chain and verify root-10 output SHA from exact source.
3. Compute each pool's h_t from the two actual R25 directed outputs and complete
   physical target key; a hard-coded h_t=1 is not acceptable.
4. Compute R25 weights using positive-direction full physical keys, preserving
   orientation and endpoint normalization rules.
5. Rebuild an independent verifier without importing the audited module.
   Independently implement physical key normalization, matching endpoint
   ordering, and satellite structure.
6. Recompute H/S0/SK/SW/Delta from raw source rows, separately checking every
   source, pool, and receiver column. Check nonnegative increments and all
   conservation identities.
7. Run mutation negative controls through the same full verifier path: alter a
   closure input, remove one R25 direction, and overload a tight receiver.
8. Compile and run the corrected exact-rational C++ checker against the exact
   same-SHA outputs; remove tautological checks and string-literal newline bugs.
9. Add exact-SHA push CI for the actual closure, verifier, C++ and Lean 4.36.0.
   Do not treat the blocker workflow's green status as this acceptance.
10. Only then revisit complete source-union restoration and shared receiver
    capacity. Until then the 44,640-column PASS remains withdrawn.

No issue replies/closures were made. No main, CRIM, Draft PR #5, R61, old
43-point generator, Run 49, Run 74, or R63 work was performed.


## 6. Minimal exact source / opposite-R25-direction slice — 2026-12-07

The unavailable 24,493/24,527-byte historical run source was not pursued further.
The downloaded Run-49 artifact `16033692170` is the sealed INPUT only:
ZIP 40,604 bytes, SHA-256
`2a156d3c60b18072340c24d133882504d89e8394a6e36e574bc23c8c916bade0`.
Its `all_pool_source_rows.json` is 1,572,427 bytes with SHA-256
`f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`.
The ZIP does not contain the old closure source or the normalized/external
evidence ZIP. Do not confuse this input artifact with either missing source.

### 6.1 C5 producer/consumer schema

`research/round62_one_column/check_short_long_c5_target.py` now materializes
two actual opposite root-oriented directed C5 cycles from the selected support
instead of the string labels `forward` and `reverse`.
Each direction record carries its directed cycle, root, R50 root weight, and
complete physical target key. The aggregate demand is summed from those two
records and emitted as `new_demand_from_two_directions` (with the existing
`new_demand_h_t` alias retained).

`check_r62_all_pool_source_rows.py` now consumes the canonical field and
independently checks: exactly two records, opposite directed cycles, equal
root, equal complete physical target key, support agreement with root plus
matching endpoints, and exact rational sum of the two recorded root weights.
The previous `KeyError: new_demand_from_two_directions` schema break is addressed.

### 6.2 One actual Run-49 source row

New executable:
`research/round62_one_column/replay_r62_t10_minimal_pair.py`.

It selects `open_source_rows[0]` from the sealed input (not a fabricated source):
- Q = (10, o6, o5, 11, o4, 6, 5, 4, 3, 2, 1, o10, o9);
- matching = {(0,8),(7,9),(o7,o8)};
- retained even component = (o0,o1,o2,o3);
- computed D_I=86, K=51/47, W=129/94, f_s=1/86;
- original K/W qualification passes.

The original selected-root / borrowed-matching-pair forward operation is
replayed against all 19 positive-weight root/deletion signatures. Exactly four
distinct full physical pool keys are produced, all T at root 10. Each key keeps
the four retained satellite odd cycles, the actual C4 and directed C14, and
the residual matching {(0,8),(7,9)}. C14 reversal is not identified.

For each of the four full keys, the script constructs two actual opposite
root-oriented directed T cycles, each with the R50 root-10 weight 1/2, and
checks both map to that same complete physical key. It then enumerates every
candidate R21 inverse slot:
- 36 formal slots per pool;
- 20 endpoint-legal slots per pool;
- 16 K/W-qualified slots per pool;
- all 20 legal slots forward-reconstruct that exact full target exactly once.

Exact rational pool ledger per target:
- H=2501/6622;
- S0=12/47;
- SK=3/47;
- SW=94357/311234;
- h_t=1 from the two actual directed source records;
- rho_t=1.

The missing-second-direction negative control gives h_t=1/2 and rho_t=0.
Additional negative controls reject a mismatched complete target key and a
duplicated (non-opposite) directed cycle. Across the four pools, the source's
actual withdrawal over this selected pool set is 2/43. The source has zero
ordinary recovery exits, so this slice does NOT claim its restoration or a
receiver-capacity result.

### 6.3 Exact-SHA workflow pending

Workflow:
`.github/workflows/narayanan-r62-minimal-pair.yml`.
Run: [47825724821](https://github.com/hang4309/open-math-research/actions/runs/47825724821).
The workflow checks out the trigger SHA, downloads the sealed Run-49 input,
runs the current C5 producer and consumer, then runs the one-source slice.
At this handoff update, its job `146651453503` is still QUEUED; no CI
success is claimed yet. The run has not been manually restarted.

The push also automatically triggered 18 unrelated historical workflows.
Those runs were not intentionally launched; no historical source or workflow
file was edited to influence them. No attempt was made to cancel or rerun them.

### 6.4 Next unresolved obligation

After the minimal workflow completes, reconcile the 103,680 internal inverse
incidences against the 92,160 recorded recovery edges by a deterministic
per-source/per-receiver table. Do not assume the 11,520 aggregate difference
is two missing edges per source row. Keep the 11,520 external source ROWS and
25,920 external inverse incidences as separate units. The 518,400 support-hit
count remains incidence-times-pool, not a count of inverse incidences.

The arbitrary-n conjecture remains OPEN. No R63, main, CRIM, Draft PR #5,
issue reply, or issue closure.


### 6.5 Producer/consumer named-key correction and second exact run

The first fresh-checkout run
[47825724821](https://github.com/hang4309/open-math-research/actions/runs/47825724821)
checked out exact SHA
`e32644bd2ba75c6844461021b91de810276bd1d6`, downloaded the immutable input,
and verified its SHA. The C5 producer then ran successfully, but the consumer
failed at line 184 because the producer serialized `physical_target_key` as a
four-element array while the consumer's `key_json` contract was a named
object. This was a genuine second schema defect, not a mathematical failure.

Corrected in two sequential code commits:
- `aeefc554e3f5b25566e83682e162570096a7ad2a`: producer emits named
  `root/odd_cycles/even_cycles/matching` physical-key objects for pool and
  directed-source records.
- `11d6de59859625d8e1a997b023b1e3d8e6e720aa`: producer assertion updated to
  the named key object.
- `ebdb18e08fa4d0b49c374d3a9ed84564e55451de`: consumer's `from_json`
  accepts and reconstructs the named physical-key object into its immutable
  tuple key.
- `964f159ef88f354371d55d91bf457a4883f8f6be`: workflow now verifies exact
  checkout SHA before downloading or running any input.

The current workflow run is
[47826974975](https://github.com/hang4309/open-math-research/actions/runs/47826974975),
job `146655707022`, on exact code SHA
`964f159ef88f354371d55d91bf457a4883f8f6be`. At this handoff update it is
QUEUED; do not claim success until its logs and uploaded artifact are inspected.
The previous run's expected failure is preserved as a negative integration
finding; it was not rerun. The push automatically queued unrelated historical
workflows again. No cancellation/rerun of historical work was attempted.
