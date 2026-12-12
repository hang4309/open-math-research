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

## 7. C5 physical-key schema failure: exact diagnosis and repair — 2026-12-07

The previous queued run was read from its actual job log:
- Run 47826974975, job 146655707022, exact checkout
  964f159ef88f354371d55d91bf457a4883f8f6be.
- Checkout SHA and Run-49 input SHA both passed.
- Producer failed at check_short_long_c5_target.py:211:
  all(x["physical_target_key"]==physical_target_json(key) for x in direction_sources).
- Consumer and one-source inverse step were skipped.

Root cause: new_r25_direction_sources serialized the forward direction's
physical_target_key with physical_target_json(target_key), a named object,
but serialized the reverse direction with serial(target_key), a legacy
four-element array. The two values represented the same tuple but were
different JSON schemas. The assertion correctly detected a producer defect.
It was not removed or weakened.

The producer now has an explicit normalizer and fieldwise comparison for
root, directed odd_cycles, directed even_cycles, and matching. Only these
equivalences are normalized:
- cyclic rotation of a directed cycle;
- permutation of matching pairs;
- endpoint order within each undirected matching pair.

Reversal of either directed cycle family remains distinct. Self-tests include
a passing old-array/new-object equivalence, accepted cycle rotation and
matching reorder, and rejected mutations of root, odd-cycle orientation,
even-cycle orientation, and matching. These are actual data mutations.

First exact-SHA run after this repair:
- Run 47831779795, job 146672258161, exact checkout
  459007b93c1b276a1d4b5a0659d9277d2d8f19b5: SUCCESS.
- Producer, consumer, and actual Run-49 one-source replay all completed.
- Artifact 16064923843, 33,692 B, ZIP SHA-256
  8bb1308f4537277bcee13f0c9eed67e695eedfde3404f4a2542b82889c1b36db.
- Downloaded and parsed artifact output hashes:
  - C5 producer JSON, 87,974 B:
    d8f6f54b7ac1534c6e24ff9b2bb2fa61e89b9f928e6c700047792acd1d3d7da2;
  - consumer JSON, 1,572,427 B:
    f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3;
  - actual one-source replay JSON, 27,787 B:
    52425c3c8276fcc7f27e822a711ce2bb8e6189359c62cd55d29ed8c149c9ca17.
- Actual Run-49 source row: D_I=86, K=51/47, W=129/94,
  f_s=1/86; four distinct selected physical pools; 144 formal inverse
  slots, 80 endpoint-legal, 64 K/W-qualified; actual withdrawal over those
  four pools 2/43. Each pool has h_t=1, rho_t=1, 36 formal, 20 legal,
  16 qualified slots, and 20 exact forward roundtrips.
- Per-pool missing-direction negative control: h_t=1/2, rho_t=0;
  mismatched full-target and duplicate-orientation controls rejected.

The key-field test coverage was then expanded to test each of the four fields
and both directed-cycle reversal rules. A subsequent exact-SHA run:
- Run 47832168071, job 146673598851, exact checkout
  4b0eb1076e3a95a798a862459cb687a10b66df88: SUCCESS.
- Artifact 16063674905, 33,730 B, ZIP SHA-256
  015106c3d9b14597408edab22e52e948579d882d042b300b2f6314fb2210fc01.
- Downloaded and parsed output confirmed the physical-key schema regression
  passes all four field mutations, both directed reversals are rejected,
  and legal rotations/matching permutations are accepted. The 4-pool /
  144-slot / 80-legal / 64-qualified / 2/43 one-source result remained
  unchanged.

### Direction-specific target provenance hardening

A further audit caught that simply serializing both direction records as named
objects was not enough to establish independent target provenance if each
record copied the expected key. The current producer no longer copies the
expected key into either direction record. For each of the two opposite R25
directions it:
1. takes the corresponding opposite old source row;
2. runs the original forward operation with its actual matching and borrowed
   pair;
3. obtains the complete physical target key from that operation's output;
4. compares the generated key to the expected pool key using the
   fieldwise legal-equivalence normalizer;
5. records the source row, matching, retained odd/even components, and
   borrowed pair as an operation witness.

The consumer independently replays both operation witnesses and requires
exactly one generated target to equal the recorded full physical key. This
prevents a direction record from passing merely by copying the expected key.

These final provenance changes are committed in:
- 44e3e8a6b8e5171dc1f8df8549ecb59cb14f6358 (producer derives each target);
- 5fe44ed27f68f6cae91dfda75b0794b967b4f838 (consumer independently replays
  each direction witness);
- 5abf43f12bf9945683379278693fbfd27119489b (actual Run-49 one-source
  replay emits independently generated direction targets and witnesses).

The exact-SHA workflow for this final provenance-hardening code is
Run 47832808251, job 146675820884, triggered at
5abf43f12bf9945683379278693fbfd27119489b. It subsequently completed FAILURE on the producer with NameError for the
nonexistent standalone names C5/PER_DIRECTION. This was fixed in
a59e180f628bc4991a218ee1afcfad5d5e470e02 by using the actual local
R25_SUPPORT_CYCLE and R50_T_ROOT_WEIGHTS. The later exact-SHA run
47833360163 on that corrected code passed and its artifact was inspected
(see §7 final provenance-hardening acceptance). The preceding success at
4b0eb107... did not validate the three later commits.

The actual Run-49 one-source result remains a finite named slice only. It
does not prove restoration for the zero-ordinary-root source, does not close
the global T10 component, and does not reconcile the 103,680/92,160 global
counts. No Lean 4.36.0 execution occurred in these runs.


### Final provenance-hardening exact-SHA acceptance — 2026-12-07

The first run of the provenance-hardening commits exposed a real implementation
error, not a mathematical counterexample:
- Run 47832808251, job 146675820884, checked out
  5abf43f12bf9945683379278693fbfd27119489b and verified the Run-49 input.
- The producer failed with NameError because the new helper referred to
  C5/PER_DIRECTION names that do not exist in this standalone one-column
  producer. The actual local names are R25_SUPPORT_CYCLE and
  R50_T_ROOT_WEIGHTS.
- Corrected in commit
  a59e180f628bc4991a218ee1afcfad5d5e470e02. No assertion was removed.

The final exact-SHA run:
- Run 47833360163, job 146677748279: SUCCESS.
- Trigger SHA and checkout SHA both equal
  a59e180f628bc4991a218ee1afcfad5d5e470e02.
- Run-49 input SHA check passed.
- Current producer, consumer, and actual one-source four-pool inverse replay
  all completed. The minimal-pair acceptance step printed PASS.
- Artifact 16063739707, 34,584 B, ZIP SHA-256
  07727f9132be566f297bb50afed4ad128f3c72b986c9cb76d5e5fe3b1f28f9fa.
- Artifact downloaded and parsed:
  - C5 producer JSON, 107,951 B, SHA-256
    c7348ad0a79b9b40dacfbbd5748eee22192042a1625243166afacbb91c93c73f;
  - consumer JSON, 1,572,427 B, SHA-256
    f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3;
  - actual one-source replay JSON, 45,443 B, SHA-256
    d32933081b3bcd93fa0cc2ad87b82727a8108b9667ba2fec512c5707392cd1ea.

The final artifact confirms:
- Producer's physical-key schema tests pass: root mutation, odd-cycle
  reversal, even-cycle reversal, and matching mutation are rejected;
  cycle rotations and matching pair/endpoint order are accepted.
- Consumer independently replays both operation witnesses for every pool.
- The actual Run-49 source has four distinct physical T10 pools.
- Each of the two opposite R25 direction records carries its own old-source
  forward-operation witness and a target key generated from that operation,
  not copied from the expected key.
- Per pool: h_t=1 and rho_t=1; 36 formal inverse slots, 20 endpoint-legal,
  16 K/W-qualified, and 20 exact forward roundtrips.
- Across the four pools: 144 formal, 80 endpoint-legal, 64 K/W-qualified
  inverse incidences; source withdrawal over these pools is 2/43.
- Per-pool negative controls: omitting the second direction gives h_t=1/2
  and rho_t=0; mismatched full target and duplicate orientation are rejected.

This is now a verified finite one-source/four-pool slice with independent
direction target provenance and consumer replay. It is not a global source
closure, does not establish restoration for the zero-ordinary-root row, and
does not reconcile the global 103,680 inverse incidences against 92,160
recovery edges. Do not infer the 11,520 external source rows from that
aggregate difference. The next mathematical task may now start with unique
physical inverse-source reconstruction for this selected component, then
the row-level global count reconciliation. Lean 4.36.0 was not run.


## 8. Unique inverse-source union for the four exact physical pools — 2026-12-07

The successful final artifact 16063739707 was independently downloaded and
parsed. Its C5 consumer output is the named 43-vertex R52 four-pool profile,
not the arbitrary-n theorem. The consumer enumerates every inverse slot of
the four complete physical pool keys and deduplicates by the complete source
key.

Exact result:
- 4 distinct physical T10 pool targets;
- 36 formal inverse slots and 16 K/W-qualified inverse incidences per pool;
- 64 qualified source/pool incidences total;
- 44 distinct qualified physical source rows after deduplication;
- 32 long rows and 12 short rows;
- each of the four pools has exactly 16 distinct incoming source rows;
- source-to-pool multiplicity: 32 source rows hit one pool, 8 hit two pools,
  and 4 hit all four pools; 32 + 16 + 16 = 64 incidences;
- the total deduplicated source loss across this four-pool named component is
  5002/3311, matching the consumer's all_four_pool_old_mass and mass_identity.

This is a real finite unique-source union for these four physical targets. It
does not identify 64 incidences with 64 unique sources. The one selected
Run-49 OPEN source row previously audited is one of these rows: it has
P_s size four and its own selected four-pool withdrawal is 2/43. The 44-row
consumer union is a broader named profile and must not be conflated with the
single OPEN input row.

The consumer also marks long-source restoration incomplete:
- long source loss total 174/473;
- long rows with ordinary exits: 130/473;
- long rows without ordinary exits: 4/43, still OPEN;
- short source loss total: 8/7.

Thus the pool-side unique reverse union is now counted, but the full row
restoration ledger is not closed even on this named profile. In particular,
the 4/43 zero-ordinary-exit long-source mass is not assigned a proven
recovery exit by this computation.

The global 103,680 inverse-incidence versus 92,160 recovery-edge reconciliation
remains a separate, larger obligation. The 64/44 figures above concern only
the four named pool targets and cannot be subtracted from or used to explain
the global 11,520 difference. No claim is made that the 11,520 external
source rows equal the 11,520 internal aggregate discrepancy.

The final exact-SHA run 47833360163 / job 146677748279 succeeded on source
SHA a59e180f628bc4991a218ee1afcfad5d5e470e02. Artifact 16063739707
(34,584 B) has ZIP SHA-256
07727f9132be566f297bb50afed4ad128f3c72b986c9cb76d5e5fe3b1f28f9fa.
The three artifact members and hashes are recorded in §7 above.

The push automatically queued 14 unrelated historical workflows in addition
to the targeted minimal-pair workflow. No historical workflow was manually
rerun, and no historical workflow/source files were edited. No Lean 4.36.0
execution occurred.


## 9. Sealed internal-source sample and 44-row batch reconciliation — 2026-12-07

### 9.1 One exact internal source row: independent pool inverse and original recovery map

The sealed Run-49 artifact 16033692170 was downloaded read-only. Its ZIP
is 40,604 bytes, SHA-256
2a156d3c60b18072340c24d133882504d89e8394a6e36e574bc23c8c916bade0.
The embedded all_pool_source_rows.json is 1,572,427 bytes, SHA-256
f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3.
This input contains 44 deduplicated source rows and four pool targets; it is
not the 5,760-source or 103,680-incidence global scan.

New executable:
research/round62_one_column/audit_r62_one_internal_source.py.

It selects actual sealed source_rows[0] and independently:
- computes D_I, r, J, beta, K, W and f_s from the graph and source key;
- enumerates all 144 formal inverse slots of the four pool targets;
- finds exactly one slot equal to the complete source key;
- verifies that slot is endpoint-legal and K/W-qualified;
- verifies the pool is exactly the source's original P_s;
- reconstructs the two opposite root-10 T-support R25 directions, each with
  weight 1/2, h_t=1;
- replays the original ordinary-root forward operation for all 12 recovery
  targets and compares the complete physical-key set to the sealed
  ordinary_recovery_targets;
- finds exactly one R21 inverse slot for each recovery receiver target.

Sample source:
Q=(10,o10,1,2,3,4,5,6,o4,11,o5,o6,o7);
M={(0,8),(7,9),(o8,o9)};
retained even component=(o0,o1,o2,o3).
Exact values: D_I=88, r=22, J=10, beta=3/188, K=51/47,
W=66/47, f_s=1/88, ell_s=1/88.
The selected pool inverse slot is the C14 block (o8,o9), block index 12,
direction 0, with K/W qualification. The original recovery root is o6;
the 12 recovery edges each carry 1/1056, summing to 1/88. Every receiver
key is matched to exactly one inverse slot. All 12 generated receiver keys
equal the sealed original mapping.

Exact-SHA workflow:
Run 47836035923, job 146687085468, checkout SHA
d2a3d3b7fa1576bad55c24d89bb213f0b7c532c3: SUCCESS.
Artifact 16066577429, 3,420 bytes, ZIP SHA-256
7a99dabab819195c09e1b88ead223ba2e376e4958a51254e6284d533de2aa03b.
The JSON member is 84,602 bytes, SHA-256
712f5832f6b8a338c1250ef374caf1cf24ea52d91a2ca30040bfa0b20239b772.
Actual negative controls reject receiver-root mutation, removal of one
original recovery edge, missing/duplicate R25 direction, and directed C14
reversal. Lean 4.36.0 was not run.

### 9.2 Batch reconciliation of the complete sealed 44-source / four-pool profile

New executable:
research/round62_one_column/audit_r62_internal_source_batch.py.

It independently recomputes the inverse slots for each of the four complete
pool keys, deduplicates sources by full directed Q + matching + retained-even
key, reconstructs every source's original pool set P_s, and rebuilds the
two distinct original recovery-map schemas:
- long sources: ordinary_roots and ordinary_recovery_targets;
- short sources: canonical_core_pair and recovery_targets.

This distinction matters. An initial local batch attempt that inspected only
ordinary_recovery_targets omitted the short rows' separate recovery_targets
map. The final checker handles both schemas and does not count the eight
long zero-ordinary-root rows' unproved candidate targets as actual recovery
edges.

Exact local batch result, then reproduced by exact-SHA Actions:
- 4 pool targets, 144 formal inverse slots, 64 K/W-qualified pool/source
  incidences, 44 distinct source rows;
- inverse-incidence multiplicity per source: 32 sources hit one pool,
  8 hit two pools, 4 hit all four pools;
- all 44 independently reconstructed P_s sets equal their sealed P_s;
- no qualified pool inverse slot is unowned;
- 432 actual recovery edges generated, 432 sealed recovery edges;
- all 44 source rows' complete generated recovery-key sets equal the
  corresponding sealed original recovery-map sets;
- each recovery edge records its complete source key, all P_s pool keys,
  complete receiver-column key, original forward operation (root, borrowed
  pair, endpoint order and directed output), unique R21 inverse slot identity,
  K/W qualification, f_s/per-exit weight, and original-map membership;
- four pool ledgers each recompute H/S0/SK/SW from their inverse slots and
  derive h_t=1 from two opposite R25 directions of weight 1/2, rho_t=1.

Mass accounting for this named 44-row profile:
- total source loss: 5002/3311;
- actual recovery mass: 4694/3311;
- still-unrestored mass: 4/43;
- long loss 174/473, long actual recovery 130/473, long open 4/43;
- short loss 8/7, short actual recovery 8/7, short open 0.

The eight long rows with no ordinary roots remain open, each with source loss
1/86. Their candidate targets are not counted as actual edges. The 12 short
rows use the separate four-edge recovery_targets mapping and are fully
reconciled. This is a finite named-profile result, not the global
103,680/92,160 reconciliation.

Exact-SHA workflow:
Run 47837962029, job 146693776296, checkout SHA
d533f247326a0a3a12955f1fafdf9e45d37897e3: SUCCESS.
The job verified checkout SHA before and after execution and verified the
sealed input SHA. Artifact 16067539759, 54,524 bytes, ZIP SHA-256
53c92db12d0ced377097ab359fb1ee6dc199dbd1cb2e3621f51a848b1a271de2.
Downloaded JSON member r62-internal-source-batch.json: 3,196,201 bytes,
SHA-256
4bf5f6ddfd463889bcf497c59c954aefd2dc8cf710accd77b93b20a1ba684f40.
Actual negative controls reject removal of one inverse incidence, removal of
one recovery edge, receiver-root mutation, directed even-cycle reversal,
missing R25 direction, and duplicate R25 direction.

### 9.3 First missing global evidence row: located, not invented

The current sealed input artifact contains only the 44-row / four-pool named
profile described above. The accessible
audit/narayanan01/r62_full_t10/external_receiver_competition_summary.json
is a summary object only: it reports 249,660 unique qualified inverse
sources, 17,280 pool-affected sources, 5,760 seed-component sources,
11,520 external pool-affected source rows, 129,600 pool-affected inverse
incidences, and 25,920 external inverse incidences. It has no per-source
records, no physical source keys, no pool keys, no inverse-slot identities,
and no original recovery-edge mapping. The Run-49 artifact list for
47759848167 contains only artifact 16033692170; it does not contain a
global 103,680/92,160 row ledger.

Therefore the first uncheckable global record is the first source row in the
external 11,520-row set: its ordinal count is reported, but its physical key
and qualifying inverse-slot identity are absent from every currently
available sealed artifact/file. There is likewise no raw global recovery
edge row table from which to identify the first of the reported 92,160
recovery edges. No row ID is fabricated.

The 44-source batch proves 64 qualified pool incidences and 432 actual
recovery edges for its finite profile only. It cannot be subtracted from the
global totals or used to explain 11,520. The 11,520 external source ROWS and
11,520 aggregate incidence DIFFERENCE remain different units.

The next global obligation is blocked until the original external scan's
row-level output (full source keys and slot identities) and the original
recovery mapping/edge output (full source-to-receiver keys) are recovered.
Re-running an old sealed workflow is not an acceptable substitute. No global
103,680 or 92,160 claim is upgraded by this finite batch.

### 9.4 Workflow fanout and scope

The push automatically queued 18 unrelated historical workflows alongside
the targeted batch workflow. None was manually rerun; no historical workflow
or source file was edited. Main, CRIM, Draft PR #5, R61 and R63 were untouched.
Claude issues were not replied to or closed. No Lean 4.36.0 execution
occurred.


## 9. Independent R25-selected T10 reachable subpopulation and OPEN restoration gap — 2026-12-07

### 9.1 Exact provenance and acceptance

The branch was re-read from the user-supplied base
`19ee22dfc09f125ab97919f222a45dd76a114957`. The independent closure
implementation and seed manifest were committed in the research branch; the
final executable source SHA is
`5c57a7a4251db2e25943a589c315cf29c90691c8`.

The seed is not the old source table and not an old aggregate. It is exactly
the four complete physical pool keys from the independently verified batch
artifact:
- source run 47837962029, job 146693776296;
- artifact 16067539759,
  `narayanan-r62-internal-source-batch-d533f247326a0a3a12955f1fafdf9e45d37897e3`;
- archive SHA-256
  `53c92db12d0ced377097ab359fb1ee6dc199dbd1cb2e3621f51a848b1a271de2`;
- member `r62-internal-source-batch.json`, 3,196,201 bytes,
  SHA-256 `4bf5f6ddfd463889bcf497c59c954aefd2dc8cf710accd77b93b20a1ba684f40`;
- source code SHA `d533f247326a0a3a12955f1fafdf9e45d37897e3`.

The fixed-point generator is
`research/round62_one_column/r62_t10_independent_fixed_point.py`;
the provenance manifest is
`research/round62_one_column/r62_t10_independent_closure_seed.json`;
the exact-SHA workflow is
`.github/workflows/narayanan-r62-independent-fixed-point.yml`.

Exact-SHA run:
- Run 47847555674, job 146727282545: SUCCESS.
- trigger SHA and checkout SHA both equal
  `5c57a7a4251db2e25943a589c315cf29c90691c8`.
- the seed artifact member SHA was verified before generation;
- generator, exact checkout post-check, JSON acceptance checks, and artifact
  upload all passed.
- [Run 47847555674](https://github.com/hang4309/open-math-research/actions/runs/47847555674).

Artifact 16073620534:
- ZIP size 5,675,657 bytes;
- ZIP SHA-256
  `936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4`;
- member `r62-t10-independent-fixed-point.json`, 326,372,621 bytes;
- member SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.

The artifact was downloaded, decompressed, parsed, and its complete key
tables and rational ledgers inspected independently.

An earlier run 47846531342 failed because the workflow named the seed
artifact incorrectly. That failure is not evidence against the generator.
The artifact name was corrected to the exact GitHub artifact name; run
47847090890 also completed successfully on its earlier code version. The
final run above validates the later source, including the explicit seed-only
versus full-P_s gap fields. No historical source files or old workflows were
edited or manually rerun.

### 9.2 Least fixed point: operation-derived counts, not preset targets

The generator derives the positive R25 root signatures by:
1. iterating all six R25 C5 supports;
2. iterating only roots with positive R50 per-direction weights;
3. independently finding the unique perfect matching on support minus root;
4. joining a source only when (root, residual matching) equals one of those
   derived signatures;
5. applying the original selected-root / borrowed-matching-pair forward
   operation, preserving both endpoint orders and both directed even-cycle
   orientations.

It does not hardcode a 30-to-19 selector count. It dynamically derives 19
positive root/deletion signatures. In this reachable fixed point, only the
T support at root 10 is actually used.

Starting from four complete seed pool keys, the exact frontier layers are:
- 4 processed, 38 new, cumulative 42 pools / 44 sources;
- 38 processed, 90 new, cumulative 132 / 264;
- 90 processed, 156 new, cumulative 288 / 720;
- 156 processed, 220 new, cumulative 508 / 1,464;
- 220 processed, 256 new, cumulative 764 / 2,440;
- 256 processed, 248 new, cumulative 1,012 / 3,496;
- 248 processed, 200 new, cumulative 1,212 / 4,440;
- 200 processed, 132 new, cumulative 1,344 / 5,136;
- 132 processed, 68 new, cumulative 1,412 / 5,544;
- 68 processed, 24 new, cumulative 1,436 / 5,720;
- 24 processed, 4 new, cumulative 1,440 / 5,760;
- 4 processed, 0 new: fixed point.

Thus this independently generated reachable component has:
- 1,440 distinct full physical pool keys;
- 5,760 distinct qualified physical source rows;
- 23,040 pool/source inverse incidences;
- every source has exactly four generated P_s pool keys;
- every source's full generated P_s set equals the set of complete pool keys
  whose inverse slots produced it;
- every pool has 36 formal inverse slots and 16 K/W-qualified slots.

These are counts of this new reachable component. They are not asserted to
equal the old historical global 103,680/92,160 population. No old aggregate
was used as a target or an input.

### 9.3 First genuinely new physical pool and opposite-direction replay

The first seed pool in stable physical-key order has root 10, C4
`(o0,o1,o2,o3)`, directed C14
`(o10,1,2,3,4,5,6,o4,11,o5,o6,o7,o8,o9)`, and matching
`{(0,8),(7,9)}`.

Its first inverse source that generates a nonseed pool is:
- Q = `(10,o3,o0)`;
- matching = `{(o1,o2),(0,8),(7,9)}`;
- retained even component = the above C14;
- inverse slot: component 0 (C4), length 4, block index 1,
  borrowed block `(o1,o2)`, direction 0;
- endpoint legal = true;
- D_I=28, K=91/47, W=91/47, beta=13/188, f_s=1/28;
- selected nonzero root = 10, support T, R50 weight 1/2 per direction.

Its complete generated P_s contains four full physical pool keys: two are
the original seed keys and two are genuinely new. The first new target has:
- root 10;
- odd cycles equal to the four retained satellite C5s;
- directed C4 `(o0,o2,o1,o3)`;
- directed C14 unchanged as above;
- matching `{(0,8),(7,9)}`.

The other new C4 target is `(o0,o3,o1,o2)`, with the same C14 and matching.
The opposite inverse source Q `(10,o0,o3)`, with the same matching and
retained C14, independently regenerates the same four P_s targets. The
artifact records the full source keys, inverse slot, borrowed pair, endpoint
order, directed output, both opposite R25 directed support cycles, their
1/2 weights, and both old-source forward-operation witnesses.

For every one of the 1,440 pool keys, the generator finds and verifies both
opposite old-source forward witnesses. Each pool's R25 support is T at root
10, h_t=1 from the two actual 1/2 direction weights, and rho_t=1. The
identical exact pool inverse ledger across all 1,440 targets is:
- H_t=2501/6622;
- S0=12/47;
- SK=3/47;
- SW=94357/311234;
- 36 formal slots, 16 qualified slots.

### 9.4 Separate actual recovery-edge table and receiver columns

The generator separately rebuilds the R52 restoration operation from every
unique source row:
- short Q length 3: the canonical core matching pair, four actual forward
  outputs per source;
- long Q length 13: every ordinary root with two ordinary neighbours, and
  every matching pair, four actual outputs per root/pair;
- long sources with no ordinary root receive zero actual recovery edges and
  remain explicitly OPEN.

Computed source distribution:
- 2,880 short sources, 4 recovery edges each: 11,520;
- 1,440 long sources with one ordinary root, 12 each: 17,280;
- 720 long sources with two ordinary roots, 24 each: 17,280;
- 720 long sources with no ordinary root: 0;
- total actual recovery edges: 46,080.

Each generated recovery edge is joined to exactly one inverse slot of its
complete receiver physical key. All 46,080 receiver inverse slots are
endpoint-legal and K/W-qualified. The 46,080 edges are distinct under the
full source/receiver/operation identity.

The 21,600 complete receiver columns have:
- 20,160 columns with two incoming recovery edges;
- 1,440 columns with four incoming recovery edges;
- every receiver capacity check passes;
- maximum final load = 301607197/613575600;
- minimum remaining margin = 5355536/41636595.

Exact aggregate mass in this newly generated reachable component:
- total source loss = 1800720/3311;
- actual recovery mass = 1689840/3311;
- unrecovered mass = 1440/43;
- the 720 long zero-ordinary-root rows account for exactly 1440/43.

The eight zero-ordinary-root long rows in the first four-pool seed generation
are separately listed. Their full positive-root P_s has four targets each,
so their full-P_s loss is 16/43. The old batch's 4/43 figure was restricted
to the intersection with the original four seed pools (one pool per row);
the new generator records that seed-only intersection loss as 4/43 separately
from the full-P_s loss 16/43. This is not a contradiction: it is the
explicitly measured change when P_s is expanded to all actual forward
targets rather than clipped to the four initial seeds.

### 9.5 Negative controls and boundaries — previous claim withdrawn

> **WITHDRAWN:** the earlier sentence "The actual generator rejects" the
> following mutations was not established by the sealed artifact. The four
> booleans stored by the original generator were not sufficient evidence that
> a mutated generator output had been passed through the acceptance path.
> Do not cite those booleans as negative-control results.

The later independent audit in §32 sends five real mutations of the sealed
fixed-point data through its own acceptance functions: missing R25 direction,
wrong pool root, reversed directed R25 cycle, missing recovery edge, and
pool/ordinary-receiver overlap. All five are rejected with exact reasons and
without traceback. This validates those data-acceptance checks; it does not
claim that the original fixed-point generator source itself was mutation-
tested. Generator-source mutation coverage remains OPEN.

**Global limitation:** this fixed point is the complete positive-R25 T-root-10
component reachable from the four verified seed pools. It does not include
unreachable/external source populations. Its 23,040 inverse incidences and
46,080 actual recovery edges are not to be substituted for the old historical
103,680 and 92,160 aggregate counts. The external 11,520 source ROWS are not
included and have a different unit from the 11,520 aggregate incidence
difference. The global reconciliation remains OPEN.

No Lean 4.36.0 execution occurred. No main, CRIM, Draft PR #5, R63, issue
reply, or issue closure occurred.


## 10. One zero-ordinary-root long source: core-root candidate audit — 2026-12-07

### 10.1 Exact input and selected source

The branch was re-read before writing at
`f377e7b2c9843379c531c629d199bc6f0133abcf`, identical to the user-specified
HEAD. The fixed-point input is the already verified Run 47847555674 artifact
16073620534. It was downloaded read-only; the fixed-point member is 326,372,621
bytes, SHA-256
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.
No prior workflow was rerun.

Selected the actual zero-ordinary-root long source `source_id=3240` from
the fixed-point output:
- Q = (10,o5,o10,1,2,3,4,5,6,o4,11,o6,o7);
- M = {(o8,o9),(0,8),(7,9)};
- retained even component = (o0,o1,o2,o3);
- D_I=86, K=51/47, W=129/94, beta=3/188, f_s=1/86;
- full P_s has four distinct physical pool keys, IDs 17,23,153,155;
- full-P_s source loss = 2/43;
- ordinary-root set is empty.

Its only positive R25 root/deletion selection is root 10, support T, deleting
the ordinary matching pair (o8,o9), with each opposite directed cycle weight
1/2. Those four outputs are exactly the four selected P_s pool keys.

### 10.2 Original R52 forward operation on the other matching pairs

The audit independently applies the original endpoint-order / directed-even
output operation at the source's root to each of the three actual matching
pairs. It does not inject targets into P_s or call them restored.

- Borrow (o8,o9): four outputs, all four hit the already selected P_s and are
  rejected as pool hits.
- Borrow (0,8): four outputs, all outside P_s.
- Borrow (7,9): four outputs, all outside P_s.

The eight non-pool outputs are pairwise distinct complete physical receiver
keys. For each, the independent inverse enumerator reconstructs exactly one
R21 slot whose full source key equals source 3240. Every such inverse slot is
endpoint-legal and K/W-qualified. No target is a duplicate or a selected-pool
hit.

Each candidate receiver has 36 formal inverse slots. Its matched source slot
has D_I=86, K=51/47, W=129/94, beta=3/188. Depending on the physical
directed target, 16 or 18 slots are K/W-qualified.

### 10.3 Exact candidate receiver columns and authorization obstruction

The eight candidates form four pairs with identical column ledgers (the pair
members differ by the actual endpoint/directed output orientation). Exact
per-column values:

1. H=427663/1191960, S0=27/94, SK=0, SW=19830499/56022120,
   available=67/94, existing Delta=0, remaining margin=19830499/56022120.
2. H=29027/85140, S0=15/47, SK=0, SW=1360211/4001580,
   available=32/47, existing Delta=0, remaining margin=1360211/4001580.
3. H=60427/178020, S0=15/47, SK=0, SW=2856571/8366940,
   available=32/47, existing Delta=0, remaining margin=2856571/8366940.
4. H=1841393/5162580, S0=27/94, SK=0, SW=86400959/242641260,
   available=67/94, existing Delta=0, remaining margin=86400959/242641260.

Existing Delta and incoming edge count are recomputed from the 46,080 actual
recovery edges in this fixed-point component; all eight candidate columns
have zero incoming edges in that component. This is NOT a claim that external
competition is zero. External source/receiver competition is not present in
this input projection and remains unknown.

**No candidate is authorized for allocation.** For both core borrowed pairs,
the residual matching in the candidate target is respectively
{(o8,o9),(7,9)} or {(o8,o9),(0,8)}. Neither pair is one of the 19 independently
derived positive R25 root/deletion signatures at root 10 (the only positive
root-10 T signature is {(0,8),(7,9)}). The root 10 of this length-13 source
also does not satisfy the original R52 long-source ordinary-root condition.
Therefore these are algebraically legal core-root forward candidates, not
permitted positive-layer R52 restoration edges. The audit allocates zero
restore weight and leaves source 3240 OPEN. The positive local receiver
margins do not repair the missing operation authorization.

### 10.4 Independent verifier and actual mutation exit codes

New files:
- `research/round62_one_column/audit_r62_zero_root_core_candidates.py`;
- `research/round62_one_column/verify_r62_zero_root_core_candidates.py`;
- `research/round62_one_column/test_r62_zero_root_core_candidates.py`;
- workflow `.github/workflows/narayanan-r62-zero-root-core-candidates.yml`.

To avoid reparsing the 326 MB fixed-point JSON for every mutation, the workflow
uses jq to make a compact projection containing the exact source 3240, its
four complete P_s pool keys, the 19 positive signatures, and all 46,080
existing recovery-edge receiver keys/weights. The projection is 15,115,331
bytes, SHA-256
`3f87efce076c172e644eef00e40d7e55fc5cf37d0701ffd486d7224f7e1b5196`.
The producer and verifier both check this exact projection SHA.

The verifier independently regenerates the candidate forward set, recomputes
the inverse slots and H/S0/SK/SW, sums existing Delta from actual recovery
edges, checks positive-root authorization, and validates the complete
candidate receiver key set. It does not trust the producer's boolean
acceptance fields.

Local execution of the exact committed logic against the projection gave:
- positive verifier subprocess exit code 0;
- deleted-candidate-edge mutation exit code 1;
- wrong-receiver-root mutation exit code 1;
- reduced-available-capacity mutation exit code 1.

All three mutations are sent through the same verifier CLI entry point as the
positive artifact. The capacity mutation is rejected by recomputing the
claimed available capacity and testing H + existing Delta against it, not by
checking a printed PASS string.

Local audit JSON: 105,434 bytes, SHA-256
`5aa53490741543d15bcd2253fcad43f538f6fbc7e680ad8ffd412fe95f9e9447`.
The eight complete receiver keys, source key, operation endpoint/direction,
unique inverse slot identities, and exact column ledgers are recorded in that
JSON.

### 10.5 Exact-SHA CI pending

Code/workflow commit and trigger SHA:
`3d7f78fdbdab2028628f0c197dc1903a6eb62140`.
Exact-SHA workflow Run 47853953773, job 146749739833. At this handoff update,
the job is still QUEUED. No CI success or uploaded artifact is claimed yet.
Once it starts, it verifies the fixed-point artifact/member SHA, regenerates
the compact projection and verifies its SHA, runs producer and independent
verifier, then executes the three mutations as subprocesses and records their
actual exit codes. It uploads projection, audit JSON, and verifier/mutation
logs. The earlier 1,440-pool fixed-point run is not rerun.

The push automatically queued unrelated historical workflows. None was
manually rerun or edited. Main, CRIM, Draft PR #5, R63, and Claude issues remain
untouched. No Lean 4.36.0 execution occurred.


## 11. Exhaustive row-local route obstruction for source 3240 — 2026-12-07

### 11.1 Exact branch and previous acceptance

Before this continuation the branch was compared against the supplied tip
`b8a39bec212c24a32de10bb882e33b10b179e051`; they were identical.
The previous zero-root candidate workflow was independently reread:
- Run 47853953773, job 146749739833;
- exact checkout/trigger SHA
  3d7f78fdbdab2028628f0c197dc1903a6eb62140;
- SUCCESS, with projection/input SHA checks, independent positive verifier,
  three same-entrypoint mutations, exact checkout post-check, and artifact
  upload all completed.
- Artifact 16076566247, 226,530 B, ZIP SHA-256
  e515e7e374b6e25e621a4b48da2bad27d66905c49f6a251a32220348b032b826.

No previous fixed-point closure or historical workflow was rerun.

### 11.2 Exhaustive R25 root/deletion scan on source 3240

The audit producer was strengthened to enumerate every pair
(Q-position i, matching edge M_j) in the actual source row, rotate Q to that
root, delete M_j, independently normalize the residual matching, and look it
up in the 19 support-deletion signatures derived from the original six R25
C5 supports and positive R50 per-direction weights. It does not just trust
the stored selected_positive_roots list.

The independent verifier repeats this scan from the raw source key and
recomputes every authorized forward output. Result:
- 13 Q positions x 3 matching deletions = 39 possible root/deletion choices;
- exactly one has a positive R25 signature;
- it is Q position 0, root 10, deleting (o8,o9), residual matching
  {(0,8),(7,9)}, support T;
- per-direction weight is 1/2; the two opposite directions sum to exactly 1;
- the original forward operation has four outputs, and all four are in the
  source's complete four-key P_s;
- authorized positive R25 outputs outside P_s: zero.

Thus no positive-R25-selected-root route from source 3240 reaches any of the
eight non-pool candidate receiver columns. The other two borrowed pairs do
produce algebraically valid outputs, but their residual matchings are not
positive R25 root/deletion signatures. They remain unauthorized candidates.

### 11.3 R50 row conservation and R52 exit obstruction

The exact R50 row update is
`f'_{st}=f_{st}-1_{t in P_s} rho_t f_{st}+ell_s pi_{st}`,
where `ell_s=sum_{t in P_s}rho_t f_{st}`, `pi_s` is a probability
distribution of total mass one, and its support A_s must consist of actual
legal exits disjoint from all active pools.

For source 3240, the four P_s pools each have rho=1 and f_s=1/86, hence
`ell_s=4/86=2/43`. The row's only positive R25-selected root/deletion
route has all four outputs inside P_s, so it cannot serve as the disjoint
exit set A_s. The original R52 long-source construction instead uses
ordinary roots with two ordinary cyclic neighbours, with 12 actual exits
per such root. Source 3240 has no ordinary root, so g_s=0 and the R52 exit
set has cardinality 12*g_s=0.

For positive ell_s, R50 requires a nonempty A_s and sum pi_s=1. Here the
permitted R52 A_s is empty. With no new exit, the row sum after withdrawing
the pool loss is exactly
`1-ell_s=41/43`, not one. A different source row's pi cannot fill this
row's missing mass: the identity is imposed separately for each physical
source row. Adding 2/43 to another row changes that other row, not source
3240. A genuine cross-source exchange would still need an actual legal
outgoing edge from source 3240 and a complete coupled row/column operation;
no such exchange is among the established R21/R25/R50/R52 operations
examined here.

This is a complete obstruction witness for the explicitly defined family:
(a) all positive R25 support-deletion routes from this source, and
(b) the R52 ordinary-root exit distribution used by the existing R50
row-conservation repair. It is NOT a theorem that no imaginable extension
or new exchange operation could ever work. A new operation would need its
own source-row conservation proof, nonnegative weights, full physical
receiver columns, and global capacity proof.

### 11.4 Capacity is not the obstruction; no local spare is permission

The eight algebraic non-pool targets remain separately recorded with their
exact H/S0/SK/SW and current component Delta. Their local margins are
positive, but this does not create an authorized source-to-target edge.
Current Delta is only the sum over the 46,080 edges in the generated
fixed-point component, not an upper bound on external competition.
No candidate allocation was made.

### 11.5 New exact-SHA verification in progress

The exhaustive producer and independent verifier are committed in:
- producer commit c2f135ad4f3fb764826adab8fde151c58fe9745f, subsequently
  corrected for preserving the signature table in 46dbde34fea935720e01556fce7a691efece74a6;
- independent verifier commit
  4f4fd6d1c04034a8ef88386307f4ed8962cf168e.

The targeted workflow was automatically triggered at exact source SHA
4f4fd6d1c04034a8ef88386307f4ed8962cf168e:
Run 47859423492, job 146769173393. At this handoff update the job remains
QUEUED. Do not claim the exhaustive scan passed CI until the run logs and
artifact are inspected. The previous Run 47853953773 validates the prior
candidate verifier, not these new exhaustive route-scan additions.

The targeted workflow will rerun the fixed-point projection and the positive
candidate audit, but will not rerun the old fixed-point generator or any
historical round. Push fanout also queued unrelated old workflows; none was
manually rerun or edited. Main, CRIM, Draft PR #5, R63, and Claude issues
remain untouched. Lean 4.36.0 was not run.


## 12. Source 3240 restored by the original R21 k-odd I-layer — 2026-12-07

### 12.1 Exact branch and repaired prior route-scan receipt

Before this continuation the research branch was compared against
`390acbe6814108153a9fbf6c02dc1f4f9d80b94e`; the branch was identical.

The previous 39-choice R25/R52 route scan had failed at compile time because
the producer's return dictionary closed one brace too early. The minimal
syntax repair did not remove or weaken the 13-root x 3-borrowed-pair scan.
After repair, the exact-SHA run:
- Run 47863029668, job 146781906878;
- trigger and checkout SHA
  `c70dc52c3e34977ce1cb3fa87e856f308fe0cf2a`;
- all specialized producer/verifier compilation, producer, independent
  verifier, three same-entrypoint mutations and artifact upload: SUCCESS;
- positive verifier exit code 0; missing edge, wrong root and reduced-capacity
  mutations each exit code 1;
- artifact 16078774359, 227,350 bytes, ZIP SHA-256
  `235cbdad9c4627d92bb533145ddb9d776c3703f429e17e2a6249b88091da475b`.

This closes only the old R25/R52 route-scan implementation defect and its
specified local operation-family obstruction. It does not establish that all
possible R21 exits are unavailable.

### 12.2 New operation: use the already existing R21 I relation, not a new R25 pool

The earlier obstruction only ruled out:
(a) positive R25 root/deletion routes for source 3240, and
(b) the R52 long-source ordinary-root exit family. It did not rule out the
original R21 I-layer exits. R50 permits `A_s` to be any actual legal old
exit disjoint from every active pool; it does not require the exit to be a
R25 positive-root route or an R52 ordinary-root route.

Source 3240 has five actual directed odd cycles:
- the 13-cycle
  `(10,o5,o10,1,2,3,4,5,6,o4,11,o6,o7)`;
- the four retained satellite C5 cycles.

It has matching
`{(o8,o9),(0,8),(7,9)}`, retained even skeleton C4
`(o0,o1,o2,o3)`, and no ordinary R52 root.

For each odd-cycle channel i use the original ROUND21 definitions
`Phi(E)=sum_R |R|/[2(|R|-1)]`,
`A_i=Phi(E)+(L_i+1)/(2L_i)`,
`K_i=max(0,m-r_i/L_i)/A_i`, and per actual I edge
`beta_i=1/(4 L_i A_i)`. The five channel values, independently recomputed
from the graph, are:

| channel | L_i | r_i | A_i | K_i | actual I degree | beta_i |
|---|---:|---:|---:|---:|---:|---:|
| core Q | 13 | 22 | 47/39 | 51/47 | 86 | 3/188 |
| satellite 1 | 5 | 29 | 19/15 | 0 | 0 | 3/76 |
| satellite 2 | 5 | 29 | 19/15 | 0 | 0 | 3/76 |
| satellite 3 | 5 | 29 | 19/15 | 0 | 0 | 3/76 |
| satellite 4 | 5 | 29 | 19/15 | 0 | 0 | 3/76 |

Consequently
`K_k(s)=sum_i K_i=51/47>1`, so this source is in the original R21 selected
row domain. Its actual total old row weight is
`W_s=86*(3/188)=129/94`, and each of its 86 actual R21 I edges has normalized
weight
`f_st=beta_i/W_s=(3/188)/(129/94)=1/86`.

The complete R21 forward operation was enumerated over all five odd-cycle
channels, every root, every one of the three matching pairs, both endpoint
orders, and both directed even-cycle orientations. Actual result:
- 86 distinct R21 source-to-target edges and 86 distinct physical targets;
- all 86 arise from the 13-cycle channel; each satellite channel has degree 0;
- exactly four targets are the source's four full P_s pools;
- the other 82 targets are distinct non-pool exits.

The 82 exits are disjoint from all 1,440 active physical pools in the verified
T10 fixed point. A second, graph-wide R25 exclusion check derives all 19
positive root/deletion signatures from the six original R25 C5 supports and
their positive R50 weights; none of the 82 exits has any of those
(root,residual-matching) signatures. Thus they are not merely outside the
currently reached 1,440-pool component: they cannot be a positive R25 pool
under the derived R25 signature universe.

The F graph on the 44 relevant vertices (12 core, 20 satellite, 12 ordinary)
is connected. This verifies the ROUND21 connectivity hypothesis used to
exclude the independent-component extension. The R21 target has exactly four
retained odd cycles, so the old one-odd S/C/P and modern rows (whose outputs
have at most two odd cycles) cannot enter this target layer. The full R21
inverse enumeration below includes every possible k-odd I inverse, not only
the 5,760 rows in the T10 fixed point.

### 12.3 Exact R50 row redistribution: no new source row and no double count

Each of the four P_s pools has h_t=1 and rho_t=1 in the verified fixed point.
Therefore
`ell_s=sum_{t in P_s}rho_t f_st=4/86=2/43`.

Choose the 82 actual R21 exits as A_s, with the uniform distribution
`pi_st=1/82`. Every exit is disjoint from every active R25 pool signature.
The added amount per exit is
`ell_s*pi_st=(2/43)/82=1/1763`.

The final weight on each of the 82 original physical R21 edges is
`1/86+1/1763=1/82`. The four pool edges are reduced to zero. Hence the
source row is exactly conserved:
[
86(1/86)-4(1/86)+82(1/1763)=82(1/82)=1.
]
The increment is added to the existing 82 distinct source-target edges; no
edge is duplicated, no R25 direction is counted twice, and no mass is
borrowed from another source row. This is precisely the R50 row update with
`A_s` chosen from the original R21 I relation.

### 12.4 All 82 R21 receiver columns and conditional external headroom

For each of the 82 complete physical receiver keys, the verifier enumerates
all inverse identities from both actual even cycles. There are 36 formal
slots per target: 2|C4| + 2|C14| = 8+28. Each inverse source includes the
reconstructed odd cycle plus all four retained satellite cycles. The
verifier recomputes the full five-channel K_k and W_s, rather than reusing
the earlier single-cycle R52 K/W values.

For each receiver column:
- `B=sum_formal beta=1`, matching the ROUND21 inverse identity;
- `H=sum beta/W_s` over endpoint-legal selected inverse sources
  (K_k>=1);
- `S0=(1-B)+sum beta` over endpoint-illegal formal slots;
- `SK=sum beta` over endpoint-legal but K_k-unselected slots;
- `SW=sum beta*(1-1/W_s)` over endpoint-legal selected slots;
- exact conservation: `H+S0+SK+SW=1`.

The original source 3240 is found as exactly one endpoint-legal selected
inverse of each of its 82 receiver targets, with the expected edge weight
1/86. The existing R52 restoration-edge table from the fixed-point component
has zero incoming edges and Delta=0 at these 82 targets. This is a statement
about the 46,080-edge component table only, not a claim that global external
competition is zero.

Across all 82 columns:
- H ranges from 4963/17028 to 1297622239/2669053860;
- S0 ranges from 0 to 33/94;
- SK ranges from 0 to 33/94;
- SW ranges from 3271/20210 to 8415171769/18683376920;
- the new R50 increment is 1/1763 in every column;
- minimum remaining component margin after this source is
  `56166625441/109431208260` (approximately 0.5132596664).

Thus source 3240 is restored by original R21 exits with positive receiver
headroom inside the verified component. The global capacity conclusion is
conditional: for every one of these physical columns, any additional external
Delta must not exceed that column's recorded remaining component margin.
External Delta is not available in the present projection, so no unconditional
global capacity claim is made.

### 12.5 New implementation and exact-SHA CI status

New files:
- `research/round62_one_column/make_r62_zero_root_r21_projection.py`;
- `research/round62_one_column/audit_r62_zero_root_r21_repair.py`;
- `research/round62_one_column/verify_r62_zero_root_r21_repair.py`;
- `research/round62_one_column/test_r62_zero_root_r21_repair.py`;
- workflow `.github/workflows/narayanan-r62-zero-root-r21-repair.yml`.

The deterministic projection contains source 3240, all 1,440 active pool keys,
and all 46,080 existing component recovery receiver/weight records. It is
built read-only from the already verified fixed-point artifact, whose member
SHA remains
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.
Projection: 15,583,620 bytes, SHA-256
`774838b5e4188104cedfb20aa2dd0b99f8b64c35ca086f5db2ac2e4e99f231e6`.

The workflow compiles all four specialized Python files, builds and verifies
the pinned projection, runs the R21 producer, runs a separate read-only
verifier that independently recomputes the full five-cycle R21 inverse
columns, then sends missing-exit, wrong-root, and external-capacity-overload
mutations through the same verifier CLI and records actual subprocess exit
codes.

The first workflow attempt, Run 47865868441, job 146791900947, compiled and
built the projection but failed in the producer with a KeyError: it read
`channels[0]["beta"]` while the channel record's actual field is
`beta_i`. This was corrected; no mathematical assertion was removed.

The latest exact-SHA run after adding full R25-signature disjointness and
independent F-connectivity verification is:
- trigger/checkout SHA
  `71b6db128e8e954d11d8f11181dd6f865fa33dac`;
- Run 47866854728, job 146795389698;
- at the time this handoff was written, the job was still QUEUED.
Do not claim exact-SHA CI acceptance until its compile, producer, independent
verifier, mutation exit codes, and artifact upload are read from the completed
run. Earlier fixed-point and 39-choice route-scan green runs do not validate
this new R21 reroute.

No historical workflow was manually rerun or edited. Main, CRIM, Draft PR #5,
R63 and Claude issues remain untouched. Lean 4.36.0 was not run.


## 13. R21 witness audit, 36-slot source intersection, and external-column classification — 2026-12-08

### 13.1 Re-read of the prior exact-SHA failure

The branch tip was rechecked against
`d98b40353658db04ce91471edbf0b7f8876d5c5e`; it was identical before
this continuation.

Run 47866854728 / job 146795389698 checked out exact source SHA
`71b6db128e8e954d11d8f11181dd6f865fa33dac`. Python compilation,
projection SHA, and producer all passed. The producer generated 86 R21
edges, 4 pool hits, 82 non-pool exits, 82 receiver columns, row increment
1/1763, and exact row sum one. The independent verifier failed with
`INDEPENDENT_REJECT: R21 operation witness mismatch`; all negative controls
and artifact upload were skipped.

The failure log did not print the first field's actual/expected values, so
the precise differing operation field is not recoverable from that run.
No mismatch is being guessed or relabelled as a harmless normalization.
A subsequent diagnostic edit initially introduced its own verifier bug:
it treated the independently replayed operation witness dictionary as a
tuple and raised `KeyError: 0` after the fieldwise comparison. This was a
debugging error, not evidence about the operation.

### 13.2 Fieldwise witness diagnostic and orientation-safe comparison

The verifier now reports the first mismatch by named fields:
- odd-cycle index;
- root position;
- root;
- matching index;
- undirected borrowed pair (endpoint order normalized only);
- endpoint-attachment order;
- directed output index;
- directed-even cycle modulo cyclic rotation only.

It separately compares the complete physical receiver key against the
independently generated R21 forward target. Directed-cycle reversal is not
identified with rotation. The raw producer record now also stores the
directed-even operation cycle so that the verifier can inspect its orientation
rather than relying only on the normalized target key.

The `KeyError: 0` was fixed by comparing the independently generated target
key `k` (the key of the verifier's own forward-operation enumeration) rather
than indexing the operation-witness dictionary as if it were a tuple.

### 13.3 Every inverse source is now explicitly recorded for each receiver

The producer output has been expanded to include all 36 inverse-source
intersections for each of the 82 target columns. Each entry contains:
- component index, actual even-circle length, adjacent block index,
  inverse direction and the complete block;
- complete reconstructed five-odd source key, including directed cycles,
  all three matching pairs and retained even skeleton;
- endpoint legality;
- complete R21 (K_k), (W_s), (\beta), normalized (f_{st});
- whether the source passes the original R21 selected-row gate.

The independent verifier reconstructs all 36 slots itself, matches them by
the complete slot identity, and compares every complete source key and exact
rational field. A 36-slot count alone is not accepted.

### 13.4 [WITHDRAWN] External source classes and R50 column slack — superseded by §§14–15

> **WITHDRAWN.** The blanket assertion that every one of the 82 receiver targets has core root 10 is false. Consequently the R25/R52/legacy exclusion list and the resulting zero-external-Delta conclusion below are not valid for the full 82-column set. Retain the text only as the historical, now-refuted argument. Use the actual mixed-root classification in §§14–15; in particular an ordinary root with e=14 is outside the e>=30 theorem domain and remains NOT_ESTABLISHED.

For each receiver target, the earlier (withdrawn) argument asserted:
- singleton root is core vertex 10, not an ordinary vertex;
- its retained C4 is entirely ordinary (all four vertices are (o_i));
- it retains exactly four odd cycles;
- its ((root,matching)) pair is not any of the 19 derived positive R25
  root/deletion signatures;
- F is connected on the relevant 44-vertex graph.

Consequently the known source classes intersect as follows:

1. **R21 I-layer:** all possible inverse sources are exactly the 36 formal
   slots recorded above. Their complete selected old load is (H); endpoint
   invalid slots contribute (S_0); endpoint-legal but original-(K_k)
   unselected slots contribute (S_K); selected rows' unused
   (\beta(1-1/W_s)) contributes (S_W). The exact R21 identity is
   (H+S_0+S_K+S_W=1). These are all column slack components, not three
   additional source loads. The 82 new legal R21 edges are charged to this
   same physical column capacity.
2. **R25 positive pool traffic:** excluded because the complete receiver
   root and residual matching are not one of the 19 positive signatures.
3. **R52 short repair:** excluded because the R52 short receiver C4 must
   contain two core endpoints and two ordinary vertices; this receiver's
   C4 is all ordinary.
4. **R52 long repair:** excluded because its receiving root is ordinary;
   this receiver's root is core vertex 10.
5. **Old one-odd S/C/P and modern source operations:** excluded by target
   spectrum; those operations produce at most two odd cycles, whereas this
   receiver retains four.
6. **Independent-component extension:** excluded by the independently
   checked F-connectivity condition.

Thus the known R21/R25/R52/legacy operation families give no external
R50 (Delta) at these 82 physical columns beyond the R21 old load (H)
and the new source-3240 increment. The 46,080-edge fixed-point recovery
table independently contributes (Delta_{\\rm component}=0) at these
targets. This conclusion is scoped to the source-operation families above;
it is not a claim about unspecified new operations outside that audited
universe.

The column accounting is:
[
H+S_0+S_K+S_W=1,\\qquad
Delta_{\\rm old}=0,\\qquad
Delta_{3240}=1/1763.
]
The post-reroute known load is (H+1/1763), and the residual
(S_0+S_K+S_W-1/1763) is positive in all 82 columns. The exact minimum
remaining margin after this source remains
`56166625441/109431208260`. The producer stores each column's exact
(H,S_0,S_K,S_W,Delta_{\\rm component},Delta_{3240}), and the 36 inverse
source identities. No component-zero-to-global-zero inference is used.

### 13.5 Latest exact-SHA run pending

The detailed witness verifier, directed-cycle comparison, 36-source
intersection ledger, and external-class checks are committed in the current
producer/verifier files. Latest exact-SHA workflow:
- trigger SHA `f5dcf119ee5871dd0c3cfdf811ae38836360f8a0`;
- Run 47872580789, job 146815706778;
- at this handoff update the job remains QUEUED.
Do not claim success until the run logs show producer, independent verifier,
all same-entrypoint mutations, exact checkout recheck and artifact upload.
The previous green fixed-point and zero-root candidate runs do not validate
this R21 reroute.

No Lean 4.36.0 run occurred. No historical fixed-point generation or old
round workflow was manually rerun. Main, CRIM, Draft PR #5, R63 and Claude
issues remain untouched.


## 14. Correction: R21 receiver roots are mixed; first ordinary-root case exposes R52 long scope — 2026-12-08

The §13 statement that all 82 R21 receiver columns have core root 10 is
withdrawn. It is false. The failed producer run 47872580789 / job
146815706778 stopped at the first receiver whose actual root was
`o5`, with retained C4
`(o0,o1,o2,o3)`. This directly contradicts the earlier blanket
root-10 assertion. Do not cite §13's R52-long exclusion as a proved
classification.

The actual producer loop does not guarantee a constant root: it enumerates
all 86 R21 forward outputs over every root position of the 13-cycle. The
receiver root must be read from each complete target key. The first observed
ordinary-root target has:
- root `o5`;
- retained C4 `(o0,o1,o2,o3)`, all four vertices ordinary;
- retained long even circle length 14 (C14);
- four retained odd satellite cycles;
- three matching pairs as encoded in its complete physical target key.

This geometry has C4 core-endpoint count 0. Therefore it does NOT meet R52
short receiver geometry, which requires exactly two core endpoints in the
ordinary C4. However it does have an ordinary root, so it is a candidate
receiver geometry for the R52 long branch. Its long even-circle length is
only 14, while Theorem 52.2 / §12's long repair estimate assumes e>=30.
Thus that theorem cannot be invoked for this target. A length-13 inverse
source reconstructed by deleting a block from C14 is a formal long-shape
candidate, but it is outside the e>=30 R52 theorem domain. This is a domain
limitation, not a proof that no R52-style source could exist under a separately
proved small-e extension.

The producer has been corrected to remove the false all-core-root assertion.
For each of the 82 targets it now records:
- actual root and exact C4 core-endpoint count;
- actual longest even-circle length;
- whether the R52 short receiver geometry is met;
- whether the R52 long theorem's ordinary-root and e>=30 hypotheses hold;
- every formal 36-slot inverse source that has Q length e-1, ordinary root,
  at least four core vertices in its matching, and at least one ordinary
  root on Q, with its complete source key, exact K_k/W_s/beta/f_st and slot
  identity.

The independent verifier reconstructs this R52-long inverse candidate list
from the 36 slots and compares every full source key and rational weight.
It does not trust the producer's list.

Capacity accounting is strengthened to require the R50 increment
1/1763 to be covered by S_W alone at every column:
`S_W > 1/1763`. This is safer than spending S0 or SK, which represent
invalid/unselected formal directions and are not assumed freely allocable.
The per-column residual SW after this increment is recorded. The exact full
column identity remains `H+S0+SK+SW=1`; existing component Delta and the
new source increment are kept separate. External Delta is only excluded for
the source-operation families whose geometric/spectral hypotheses are
actually verified; otherwise the remaining SW is a conditional upper
allowance, not an assertion of zero external traffic.

The revised producer and verifier commits are:
- producer `91c32a921bbf1f40856052a588f2d7c18d7cddbb`;
- verifier `d842dcac324bf58ea6ccb46644474549e21db9e6`.

The targeted exact-SHA workflow triggered at
`d842dcac324bf58ea6ccb46644474549e21db9e6`:
Run 47876023384, job 146827812423. At this handoff update it is QUEUED.
Do not claim acceptance until producer, independent verifier, all three
same-entrypoint mutations, final SHA check and artifact upload complete.
The previous Run 47866854728 failed on the false geometry assertion; it did
not establish the 82-column external R52 exclusion.

Lean 4.36.0 has not been run. No fixed-point generator or historical
workflow was rerun. Main, CRIM, Draft PR #5, R63 and Claude issues remain
untouched.


## 15. First ordinary-root receiver and exact R52 long inverse scan — 2026-12-08

### 15.1 Withdrawal of the §13 blanket R52-long exclusion

Section 13's statement that every R21 receiver root is core vertex 10 is
explicitly withdrawn. The exact producer loop enumerates all roots of the
13-cycle. The first non-pool receiver in the actual R21 output order has
ordinary root `o5`; its retained C4 is
`(o0,o1,o2,o3)`, entirely ordinary. This was the first failing case in
Run 47872580789 / job 146815706778:
`AssertionError: (R52 short/long exclusion geometry failed, (o,5),
((o,0),(o,1),(o,2),(o,3)))`.
The assertion was invalid and has been removed. The true receiver family is
mixed-root; it must be classified per full target key.

### 15.2 First receiver: exact full physical key and forward witness

The first receiver is generated from source 3240 by:
- original source odd cycle
  `Q=(10,o5,o10,1,2,3,4,5,6,o4,11,o6,o7)`;
- root position 1, root `o5`;
- borrowed matching pair `(o8,o9)`;
- endpoint attachment order 0, i.e. (o8,o9);
- directed output 0, i.e. retain the forward cycle order.

The rooted source is
`(o5,o10,1,2,3,4,5,6,o4,11,o6,o7,10)`.
The generated directed C14 is
`(o10,1,2,3,4,5,6,o4,11,o6,o7,10,o8,o9)`.
The retained C4 is `(o0,o1,o2,o3)`; the residual matching is
`{(0,8),(7,9)}`; the four satellite odd cycles are unchanged.

The complete physical receiver key is:
```text
root = o5
odd_cycles = [
  (1000,1001,1002,1003,1004),
  (1005,1006,1007,1008,1009),
  (1010,1011,1012,1013,1014),
  (1015,1016,1017,1018,1019)
]
even_cycles = [
  (o0,o1,o2,o3),
  (o10,1,2,3,4,5,6,o4,11,o6,o7,10,o8,o9)
]
matching = {(0,8),(7,9)}
```
The reverse directed C14 is a distinct physical target, not a rotation. Its
R21 source witness is retained separately.

### 15.3 First formal R52-long inverse that can replay this receiver

Delete the adjacent block `(11,o6)` from the C14 (zero-based block index 8)
and use inverse direction 0. This reconstructs the full source:
```text
Q = (o5,o7,10,o8,o9,o10,1,2,3,4,5,6,o4)
M = {(0,8),(7,9),(11,o6)}
retained_even = (o0,o1,o2,o3)
retained_odd = Q plus the same four satellite C5 cycles
```
It has five core vertices in its matching, two ordinary roots
`{o5,o9}`, so g_s=2. Its independently recomputed complete R21 values are:
`K_k=45/47`, `W_s=111/94`, `beta=3/188`,
`f_st=1/74`. The original K gate fails because 45/47<1. The R52
ordinary-root operation at root o5, borrowing exactly (11,o6), does reproduce
the receiver target, but this formal source is NOT an admitted old row and
therefore contributes no R52 restoration edge.

A second important inverse is block `(o6,o7)`, index 9, direction 0:
`Q=(o5,10,o8,o9,o10,1,2,3,4,5,6,o4,11)`.
It has K=51/47, W=66/47 and g_s=1, but its only ordinary root is o9,
not o5. Its R52 ordinary-root exits have root o9 and therefore cannot
produce this receiver with root o5. This is the first case showing why
"ordinary receiver root" alone does not imply R52 traffic: the inverse
source's actual G_s must contain that same root.

The complete 28-slot C14 inverse scan is now recorded per receiver. For each
formal long-shaped inverse source it stores the full source key, slot cycle
and block, core matching vertices, every actual ordinary root, g_s, exact
K_k/W_s/beta/f_st, whether it passes the original K gate, and an independent
forward replay from the receiver root using the deleted block. The scan does
not infer eligibility from the target's root label.

### 15.4 Exact R52 §3 operation and conservative loss bound

For every inverse source that is actually selected by the original R21 gate
and has g_s>0, the producer reconstructs its complete positive-R25 P_s from
all derived root/deleted-matching signatures and original forward outputs.
It then independently executes the original R52 §3 ordinary-root operation:
for every root in G_s, every one of the three matching pairs, both endpoint
attachment patterns and both directed outputs. It verifies exactly 12g_s
distinct exits, all rooted at actual ordinary roots and disjoint from active
R25 pools.

For each such row, it records:
- complete P_s physical keys and their R25 root/deletion witnesses;
- exact old edge weight f_st=beta_Q/W_s;
- known active-component `sum rho_t f_st`;
- every P_s key outside the 1,440-pool verified component;
- the rigorous global row-loss bound
  `ell_s <= |P_s| f_st`, using only the original R50 constraint
  `0<=rho_t<=h_t<=1`;
- the per-exit bound `ell_s/(12g_s)`;
- whether the exact receiver key is one of this source's R52 exits.

The receiver's external R52 Delta upper is the sum of these per-exit upper
bounds over distinct admitted inverse source rows whose R52 operation
actually produces this receiver. This is stronger than comparing against the
46,080 internal recovery edges and does not assume unknown outside-pool rho
values are zero.

### 15.5 Column slack: reserve S_W first

For every receiver, the exact R21 inverse identity is recomputed:
`H+S0+SK+SW=1`. The R50 increment from source 3240 is
`Delta_3240=1/1763`. We do not treat S0 or SK as freely spendable: S0
represents endpoint-invalid formal slots and SK represents endpoint-legal
but original-K-unselected slots. The safer budget is the selected rows'
actual unused normalization `S_W`.

The revised producer requires, for every column,
`S_W > Delta_3240 + Delta_R52_upper`.
It records `Delta_component`, `Delta_3240`, the independently reconstructed
R52 long upper, and the remaining SW after both. Any operation family not
covered by the explicit R21/R25/R52/legacy inverse classification remains
an additional conditional external Delta; it must fit the residual SW.
No inference from component Delta=0 to global Delta=0 is used.

### 15.6 Latest exact-SHA validation

The revised producer and verifier commits:
- producer `659304ac34d7d8e58c8fc8e61c7c31243625f4c2`;
- verifier `66d9cb236484974b79d0535cd2694f916f3cfa7e`;
- further independent R52 inverse/forward witness verifier
  `aef58206b3bc0b98c0e7da52a3ccb72d86bc1d77`.

The targeted workflow at the latest code SHA is
Run 47878463325, job 146836419745. At this handoff update it is QUEUED.
Do not claim producer, independent verifier, negative controls or artifact
upload succeeded until each step is read from the completed exact-SHA run.
Earlier green runs do not validate this R52 source-family audit.

No old fixed-point generator or historical round was rerun. Lean 4.36.0
was not run. Main, CRIM, Draft PR #5, R63 and Claude issues remain untouched.


### 15.7 Syntax-only repair and latest run

The first exact-SHA run containing the full R52 operation audit,
Run 47878463325 / job 146836419745, stopped at the local compile step.
The producer's `target_hit_operation.directed_even` list comprehension was
missing its closing square bracket. This was a syntax-only error; no
mathematical condition or assertion was changed. It was fixed in commit
`533391e953ecde78d7d577fb757a327646f77dee`.

The new exact-SHA workflow is Run 47878762036, job 146837463387. At this
handoff update it remains QUEUED. Its checkout is expected to be the exact
syntax-repaired code SHA `533391e953ecde78d7d577fb757a327646f77dee`.
Do not claim compile, R52 candidate replay, independent verification,
mutations, or artifact acceptance until this run completes and its logs and
artifact are inspected.


## 16. R21/R52 producer dependency-order repair and separate one-column schema failure — 2026-12-08

### 16.1 Exact starting state

Before edits the research branch was compared with the user-specified tip
`183b0391a7f2aabcad580e35116381a8f818b964`; it was identical.

### 16.2 First R21/R52 failure: unbound R52 audit on both receiver-root branches

Run 47878762036 / job 146837463387 checked out
`533391e953ecde78d7d577fb757a327646f77dee`. It passed:
- exact checkout;
- fixed-point artifact download and SHA;
- all four specialized Python compilations;
- deterministic projection generation.

The producer reached the receiver loop and failed because it read
`r52_audit["rigorous_R52_Delta_upper_using_rho_le_1"]` before assigning
`r52_audit`. The assignment was below the read. This dependency-order bug
was shared by ordinary-root and core-root receivers: both branches entered
the same loop and could hit the read before the common audit call.

No verifier, negative control or upload ran in that attempt.

The assignment was moved above the R52 upper-bound read, so each receiver
first executes `r52_long_operation_audit(...)` and only then reads its
exact R52 upper. No root branch bypasses the audit.

### 16.3 Second producer failure: inverse slot record schema

The next exact-SHA run:
- Run 47883618066 / job 146854661588;
- source SHA `8b145c427301b664503f49f184591ece40c35fac`;
- exact checkout, artifact SHA, compile and projection all passed;
- producer failed with `NameError: target_key is not defined` during the
  R52 inverse-root forward replay.

The replay comparison now binds the current physical receiver key directly
from `edge["target"]` before enumerating inverse candidates, then compares
the independently generated operation output to that key.

That correction exposed the actual inverse-slot record schema: producer
`inverse_slots()` returns the native fields `block` and `direction`, not a
nested `slot` tuple. The R52 audit serializer incorrectly read
`z["slot"][4]` and `z["slot"][3]`, causing a subsequent
`KeyError: 'slot'`.

The producer now serializes the exact same native `block` and
`direction` fields that its inverse enumerator generated. No slot is
removed, no inverse identity is merged, and no orientation equivalence is
broadened.

### 16.4 Latest exact-SHA producer attempt

The slot-schema correction is commit
`55d69a651afec742eda342250ef5d45e480b198a`. The latest targeted run is
Run 47884149988 / job 146856556663. At this handoff update it is QUEUED.
It must still complete producer, independent verifier, three same-entrypoint
mutations, exact checkout/output hash verification, and artifact upload.
No success is claimed yet.

The immediately preceding run 47883821333 / job 146855380273 passed
compile and projection, but failed in the producer with the slot-schema
`KeyError`; independent verification, mutations and upload were skipped.

### 16.5 Separate one-column inverse audit: actual first key mismatch and next missing witness field

This is a DIFFERENT workflow from the source-3240 R21/R52 reroute:
- Run 47878762110 / job 146837461016 was the independent
  `Narayanan R62 one-column inverse audit`;
- it passed Run-74 raw-flow rebuild, all-class inverse/selector audit,
  empty-pool checks, sealed 43-point artifact SHA/JSON checks;
- it failed at `check_r62_all_pool_source_rows.py:190` before its later
  direction replay and Lean steps.

The first comparison was between two unlike JSON schemas:
- actual sealed `physical_target_key` is a positional four-element array
  `[root, odd_cycles, even_cycles, matching]`;
- consumer `key_json(pk)` is a named object with keys
  `root`, `odd_cycles`, `even_cycles`, `matching`.

For the first pool the actual array decodes to root 10, the four satellite
C5s, the C4/C14 pair and matching `{(0,8),(7,9)}`. The consumer's
canonical named object represents the same decoded physical tuple. The
failure was container-shape mismatch, not a demonstrated different
physical key. The consumer was changed to compare
`from_json(item["physical_target_key"]) == pk`, and the same normalization
was applied to any present per-direction target key. The sealed input was
not modified.

That rerun then reached the next independent schema gap:
`KeyError: 'new_R25_directed_source_rows'`. The actual sealed target item
contains `H_t,S0,SK,SW,new_demand_from_two_directions,
physical_target_key,post_withdrawal_load,rho_t,selector_support_metadata`;
it does NOT contain `new_R25_directed_source_rows`, `directed_cycle`,
or `operation_witness`. Those fields are not present anywhere in the
sealed `short_long_c5_target.json`. Thus the old consumer script expects
operation provenance that this sealed C5 artifact never supplied. It is
incorrect to treat this as another physical-key mismatch or to invent the
missing two directed source records.

The schema-normalization checker commit is
`19755abe697bb894791400d7511c7fcb025fa1ac`; its separate workflow
Run 47883655218 / job 146854791867 passed all preceding steps and then
failed on the missing `new_R25_directed_source_rows` field. Its preserved
evidence artifact is 16087010427 (11,936 B), ZIP SHA-256
`2bf5c6b20c44b94b1a1f4968cfcc16e85eff0752ab9d5c696d8ba4508e3aa430`.
The artifact contains the sealed input and diagnostics, but not a successful
full source-row reconstruction. Lean was skipped in this failed workflow.

This one-column job is not the exact-SHA R21/R52 source-3240 workflow.
Its failure must not be used to claim the R21 producer failed at the same
stage, and its early green steps must not be called a complete inverse audit.

### 16.6 Current evidence boundary

- Source 3240's R21 producer has not yet passed after the two dependency /
  slot-schema fixes.
- Its independent verifier, three mutation exit codes and final artifact
  are not yet available for the latest SHA.
- The 82 physical receiver keys and per-column 36-slot ledgers remain the
  intended acceptance scope; no expansion to the other 719 sources occurs.
- The separate one-column sealed C5 artifact lacks explicit per-direction
  operation witnesses. No such witnesses are fabricated and no sealed input
  is rewritten.
- No Lean 4.36.0 success is claimed; the separate one-column Lean steps were
  skipped after its source-row checker failed.

No old fixed-point closure was rerun. Main, CRIM, Draft PR #5, R63 and Claude
issues remain untouched.


## 17. Independent verifier JSON contract repair and original C5 provenance regeneration — 2026-12-08

### 17.1 Exact starting tip

Before this continuation, branch `narayanan-01-20261201` was compared with
the requested tip `ff71802e0a1a12f14fb35a6a57b2d8a574c4c744`; status was
identical.

### 17.2 R21 verifier failure: actual argument type at key_json

Run 47884149988 / job 146856556663 checked out exact SHA
`55d69a651afec742eda342250ef5d45e480b198a`. It passed checkout, fixed-point
input SHA, compilation, projection and producer generation of all 82
receiver columns. The independent verifier failed at:
- `verify_r62_zero_root_r21_repair.py:330`: call
  `r52_long_audit(r["target_key"], slots, active, signatures)`;
- `r52_long_audit:208`: `key_json(target_key)`;
- `key_json:41`: attempts `k[0]`, raising `KeyError: 0`.

The actual call argument is the producer's named physical-key JSON object:
`{"root":...,"odd_cycles":...,"even_cycles":...,"matching":...}`.
The verifier's independent `pk(target_key)` normalizer converts that object
to the verifier's own tuple representation. `key_json` accepts only that
tuple representation. The failure was therefore a consumer protocol error,
not a physical-target mismatch.

Minimal fix: the verifier now returns
`key_json(pk(target_key))`. This does not read producer-computed derived
fields, does not relax directed-cycle orientation, and does not bypass any
inverse slot. The independently generated tuple remains the key authority.

### 17.3 Next R21 exact-SHA run exposed a structural mismatch, not yet fixed

The next run, Run 47887288504 / job 146867688363, checked out the verifier
fix and passed compile, projection and producer. It then failed at the
independent comparison:
`INDEPENDENT_REJECT: R52 long source family/operation/weight ledger mismatch`.
Negative controls, output SHA verification and upload were skipped.

The verifier now has a recursive first-field-difference diagnostic, committed
as `25c27e485feb6148ade508c01816acea6dbb084a`. The next exact-SHA run must
identify the first differing path/value. Until that difference is read and
reconciled by independent forward/inverse replay, the 82-column R21/R52
certificate is not accepted.

Latest targeted run for this diagnostic commit:
Run 47887846388, job 146869679657, currently QUEUED at this handoff.
Do not report success until all steps, same-entrypoint negative controls,
output hashes and artifact upload complete.

### 17.4 Separate one-column audit: rebuild operation provenance from the original producer

The sealed C5 artifact from Run 47756075560 / artifact 16032635450 has
member `short_long_c5_target.json` SHA-256
`5df4bd4585ebcaccbb4246dc666f338b9350f8b3bc7b1e473279fdb6c3cb6184`.
It intentionally stores the four physical target keys and scalar pool
ledger, but not `new_R25_directed_source_rows` or `operation_witness`.

The sealed artifact was produced by the source at run
47756075560 / checkout 562cbe8e6a2c1191a09108190b387943c0dceeed.
That version of check_short_long_c5_target.py did NOT store
new_R25_directed_source_rows or operation_witness; it stored only the scalar
pool ledger and four physical target keys. The explicit opposite-direction
witness reconstruction was added later in commit
fd9419a2cf943b464076e677706851647d4fb4eb (2026-12-07 20:56 Beijing).
Therefore the following provenance is from a post-seal modified producer,
not from the producer version that created the sealed artifact. Its source
contains new_R25_direction_sources(...), runs forward_outputs(...) for each
direction, requires exactly one regenerated full physical target key, and
stores for each direction:
- direction index and directed cycle;
- root and original R50 root weight;
- full old source Q and matching;
- retained odd and even cycles;
- borrowed matching pair;
- independently regenerated full physical target key.

The sealed artifact remains read-only. A separate invocation of the later
post-seal producer revision regenerates a provenance JSON. The consumer accepts
the sealed C5 JSON and this separately regenerated provenance JSON as two
inputs, independently compares their complete physical keys and scalar
pool ledger fields, then replays each of the two stored direction witnesses.
No missing fields are added to the sealed artifact and no witness is fabricated.

The consumer changes are in
`research/round62_one_column/check_r62_all_pool_source_rows.py`;
three same-entrypoint mutation controls are in
`research/round62_one_column/test_r62_c5_rebuilt_provenance.py`;
the dedicated workflow is
`.github/workflows/narayanan-r62-c5-provenance-reconstruction.yml`.

It downloads the already sealed artifact 16032635450 read-only, checks the
member SHA, reruns only the deterministic original 43-point C5 producer
(not the historical Run-74 fixed-point/flow closure), requires the rebuilt
producer output to match the same exact member SHA, and passes sealed input
plus rebuilt provenance separately to the source-row checker. It then tests
missing-direction, reversed-directed-cycle and wrong-borrowed-pair mutations
through the same checker entry point.

The exact-SHA run is Run 47887742156 / job 146869312857, currently QUEUED.
No producer, checker, mutation or upload success is claimed yet.

The immediately preceding one-column run 47887288421 / job 146867687799
passed Run-74 raw-flow reconstruction, all-class inverse/selector audit,
empty-pool checks and sealed C5 SHA/JSON checks, then failed because the
consumer expected the absent operation-witness field. Its later Lean
steps were skipped. This run is separate from the source-3240 R21/R52 run.

### 17.5 Current evidence boundary

- R21 producer has generated all 82 physical columns in the latest relevant
  runs, but no independent verifier has yet passed the full R52 source-family
  comparison.
- The first named-object/tuple mismatch is fixed; the current remaining
  mismatch has a first-path diagnostic but is not yet identified.
- The one-column provenance gap now has a reproducible route through the
  original deterministic producer, but exact-SHA CI is still pending.
- The exact 82-column minimum S_W and its same-key R52 upper are not accepted
  until the R21 independent verifier passes and its complete artifact is
  inspected. The earlier 0.5133 value remains only a component-capacity
  calculation, not a certified S_W minimum.
- No expansion to the remaining 719 source rows.
- Lean 4.36.0 has not been run for the current 82-column certificate.
  The separate one-column failed workflow skipped Lean after its source-row
  reconstruction failed.

No sealed input was edited. No historical fixed-point closure was rerun.
Main, CRIM, Draft PR #5, R63 and Claude issues remain untouched.


## 18. JSON-boundary fixes and separate C5 semantic provenance pinning — 2026-12-08

### 18.1 Exact starting tip

Before edits, branch `narayanan-01-20261201` was compared with requested
tip `4e45834bdf66ce3c8ee1fe2a9a2fce12f6b37fee`; it was identical.
HANDOFF §§16–17 were reread.

### 18.2 R21/R52 first-path diagnostic: exact list/tuple boundary mismatch

Run 47887846388 / job 146869679657 checked out diagnostic verifier commit
`25c27e485feb6148ade508c01816acea6dbb084a`. It passed checkout, fixed
input SHA, compilation, projection and producer. The independent verifier
reported its first exact difference:

```
$.all_source_rows[0].P_s_pool_rows[0].R25_route
producer: [1, 2] (list)
verifier: (1, 2) (tuple)
```

The values have identical ordered integer elements and identify the same
root-position / matching-index pair. The producer JSON encoder serializes
its tuple as a JSON array. The independent verifier's in-memory tuple was
being compared before JSON-boundary conversion.

The verifier now constructs only this output field as
`[info["route"][0], info["route"][1]]`. It does not use recursive
tuple/list-insensitive equality, sort the indices, or change the route
itself. The recursive first-difference diagnostic remains enabled for every
other field. This is a narrowly scoped representation correction.

### 18.3 Next exact-SHA R21 run

The route-index serialization fix is commit
`c88369a839a9def438d724069ec9f9084341b1f5`. Its exact-SHA run
47891546729 / job 146882830719 passed compile, projection and the full
82-column producer, then the verifier exposed the next exact boundary
difference:

```
$.all_source_rows[0].root
producer: ['o', 5] (list)
verifier: ('o', 5) (tuple)
```

This is the same ordinary-root vertex represented as JSON list versus
in-memory tuple. It is not a root mismatch. The verifier adds a small
`json_vertex` serializer for only the explicitly emitted vertex-valued
fields: per-row root, R25 route root, target-hit operation root and
receiver_root. Full physical keys remain independently normalized and
compared; directed cycle reversal remains distinct. No blanket recursive
coercion is used.

The exact diagnostic run's later mutation, output-SHA and artifact steps
were skipped. Therefore the 82-column verifier remains unaccepted.

Latest targeted exact-SHA run for this root serialization fix:
- code SHA `8528d08b26368ec4a1968f873a811bab9db736c6`;
- Run 47891836777, job 146883864196;
- QUEUED at this handoff update.
The run must complete the producer, independent verifier, three same-entry
mutations, output hashes and upload before acceptance.

### 18.4 C5 sealed input versus rebuilt provenance: byte hashes are intentionally different

The previous C5 workflow Run 47887742156 / job 146869312857 passed the
sealed input download and SHA check, then compiled the original producer,
but failed because it incorrectly required the rebuilt output (which contains
two operation witnesses) to have the exact same byte SHA as the sealed C5
artifact (which has no such fields). The sealed and rebuilt schemas are
intentionally different; equality of their full byte hashes is neither
expected nor a valid semantic criterion.

The C5 workflow was changed to:
1. Pin the sealed input member SHA independently:
   `5df4bd4585ebcaccbb4246dc666f338b9350f8b3bc7b1e473279fdb6c3cb6184`.
2. Pin the exact workflow checkout SHA and record the original producer's
   Git blob SHA-1 and file SHA-256.
3. Run the original deterministic C5 producer twice with the same fixed
   repository source and fixed embedded inputs.
4. Require byte-identical rebuilt outputs via `cmp`, and record the
   rebuilt output SHA-256 separately from the sealed input SHA.
5. Feed sealed input and rebuilt provenance as separate files to the
   consumer. The consumer compares complete directed physical keys and
   scalar ledger fields semantically, then independently replays both
   direction witnesses.
6. Send missing-direction, directed-cycle-reversal and wrong-borrowed-pair
   mutations through the same consumer entry point.
7. Upload sealed input, both rebuilt outputs, source hashes, semantic
   consumer output and mutation receipts.

No bytewise equality is required between the sealed JSON and the rebuilt
JSON. The sealed artifact is not modified, and no direction record is
invented. The original deterministic producer source currently has Git blob
SHA `1e630c2d3560a261d6a901619e60e820c3d9a017`; the consumer source blob
SHA is `95dd9222d3c974623870da308b8e527c766a63f2`. The producer file SHA-256
and rebuilt output SHA-256 are to be recorded by the exact-SHA workflow.

The revised C5 workflow commit is
`6e4965020d78463008b620fc45267b994572b961`; exact-SHA Run
47891603588 / job 146883027645 remains QUEUED at this handoff update.
No C5 provenance reconstruction, semantic comparison, negative-control
or artifact success is claimed yet.

### 18.5 Current acceptance boundary

- The R25 route list/tuple difference and ordinary-root list/tuple difference
  have narrowly scoped JSON-boundary serializers. The next R21 run must
  determine whether further real differences remain.
- No R21 negative controls or final artifact have yet completed after these
  fixes.
- The previous C5 output-SHA failure is recognized as an invalid bytewise
  cross-schema comparison; the new workflow separately pins sealed and
  rebuilt bytes and compares only the semantic fields and full operation
  witnesses.
- C5 exact-SHA run is still queued; no direction replay or mutation pass is
  claimed.
- The exact 82-column minimum S_W, all same-key R52 external upper bounds,
  and overlap with prior old Delta are not yet accepted. The component-only
  0.5133 figure remains insufficient.
- No expansion to the other 719 long sources.
- Lean 4.36.0 has not been run for this current R21/R52 certificate.

Push fanout queued unrelated historical workflows; none was manually
rerun. No old closure or fixed-point generation was restarted. Main, CRIM,
Draft PR #5, R63 and Claude issues remain untouched.


### 18.6 Latest C5 run: deterministic bytes proven; one sealed-schema field mismatch fixed

Run 47891603588 / job 146883027645 checked out the workflow revision that
separates sealed and rebuilt hashes. It completed:
- sealed C5 member SHA check;
- original producer/consumer/test compilation;
- two executions of the original deterministic producer;
- byte-for-byte `cmp` of the two rebuilt outputs.

Both rebuilt outputs had SHA-256
`c7348ad0a79b9b40dacfbbd5748eee22192042a1625243166afacbb91c93c73f`.
This is deliberately different from the sealed C5 member SHA
`5df4bd4585ebcaccbb4246dc666f338b9350f8b3bc7b1e473279fdb6c3cb6184`,
because the rebuilt output carries direction operation witnesses absent
from the sealed input. The two rebuilt outputs are byte-identical, so the
fixed producer/source/input combination is deterministic in this run.

The semantic consumer then failed at
`check_r62_all_pool_source_rows.py:247` with
`KeyError: 'new_demand_h_t'`. This field is an alias present in the rebuilt
provenance schema but absent from the sealed C5 schema. The sealed field is
`new_demand_from_two_directions`. The consumer now compares:
- the independently summed two direction root weights against the sealed
  `new_demand_from_two_directions`;
- the same sum against the rebuilt provenance's `new_demand_h_t`.

This is a schema-specific field mapping, not a relaxation of the rational
value equality. The sealed artifact remains unchanged.

The correction is commit
`7481562afc051f731716b09601cb1fb8dd1442b2`. Its exact-SHA C5 workflow:
Run 47892087285 / job 146884759593, currently QUEUED.
The semantic source-row checker, three same-entrypoint mutations, output
hash checks and upload have not yet run for this corrected schema mapping.

### 18.7 Latest R21 exact-SHA run remains queued

The verifier's explicit JSON-boundary serializers for R25 route indices and
ordinary-root vertices are committed in
`8528d08b26368ec4a1968f873a811bab9db736c6`. Exact-SHA run
47891836777 / job 146883864196 remains QUEUED at this handoff update.
It must still produce and independently verify all 82 columns, execute all
three negative controls, hash outputs and upload an artifact.

No R21 positive verifier result is claimed. No 82-column minimum S_W or
same-key R52/old-Delta capacity result is accepted yet.


## 19. C5 provenance fully accepted; R52 candidate mismatch narrowed to typed root serialization — 2026-12-08

### 19.1 Exact starting tip

Before this continuation, branch `narayanan-01-20261201` was compared with
requested tip `dac9db84baaf986619d41d20eaa3b5ab69ffb663`; it was identical.
HANDOFF §18 was reread.

### 19.2 C5 provenance reconstruction is now complete and accepted

The corrected C5 exact-SHA workflow is:
- Run 47892087285;
- job 146884759593;
- exact trigger and checkout SHA
  `7481562afc051f731716b09601cb1fb8dd1442b2`;
- conclusion SUCCESS.

Actual completed steps:
1. sealed C5 artifact download and exact member SHA check;
2. compile original producer, consumer and mutation harness;
3. run original deterministic C5 producer twice;
4. `cmp` of both rebuilt outputs;
5. semantic sealed/rebuilt source-row comparison;
6. independent replay of both directed R25 witnesses for every pool;
7. missing-direction, reversed-directed-cycle and wrong-borrowed-pair negative controls through the same checker entry point;
8. exact checkout/output SHA verification;
9. artifact upload.

Subprocess receipts:
- positive checker exit code 0;
- missing direction exit code 1;
- reversed directed cycle exit code 1;
- wrong borrowed pair exit code 1;
- all mutations rejected = true.

Hashes:
- sealed C5 member:
  `5df4bd4585ebcaccbb4246dc666f338b9350f8b3bc7b1e473279fdb6c3cb6184`;
- rebuilt provenance output and repeat:
  `c7348ad0a79b9b40dacfbbd5748eee22192042a1625243166afacbb91c93c73f`;
- semantic all-pool source-row JSON:
  `f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`;
- artifact 16093585184, 42,040 bytes;
- ZIP SHA-256:
  `3a79b3048890bb603868cd6a04c98066f4890857a90bc2ccdf53be79793b2221`.

The artifact was downloaded and its ZIP SHA-256 independently recomputed; it matches the recorded digest. Its eight members include the sealed C5 JSON, both byte-identical rebuilt provenance JSONs, producer source hashes, semantic all-pool source-row JSON (1,572,427 bytes), and negative-control receipt. This closes the one-column C5 two-direction provenance gap for the sealed 43-point target. It does NOT imply Lean passed; Lean was not part of this workflow.

### 19.3 R21/R52 exact first difference after prior narrow JSON fixes

The previous R21 run:
- Run 47895423438;
- job 146896552327;
- code SHA `8528d08b26368ec4a1968f873a811bab9db736c6`;
- compile, projection and 82-column producer all passed;
- independent verifier failed before mutations, output hashes and upload.

The diagnostic's exact first mismatch was:
```
$.R52_long_inverse_candidates[0].ordinary_roots[0]
producer: ['o', 9] (list)
verifier: ('o', 9) (tuple)
```
The root vertex is identical; the producer JSON boundary emits a list while the verifier held a tuple. The verifier now emits each `ordinary_roots` vertex through the explicit `json_vertex` serializer. It does not alter the set of ordinary roots or the (g_s) count.

### 19.4 Candidate source family comparison now uses complete inverse-slot identity

The prior comparison of candidate arrays by list position was not sufficient to distinguish:
- a true candidate-set mismatch;
- two equal sets emitted in different enumeration orders;
- a duplicate inverse source or duplicate slot.

The verifier now independently constructs a map for each candidate row keyed by:
1. the complete reconstructed physical source identity (all directed odd cycles, matching, retained even skeleton; cycle rotation only, no reversal);
2. the complete inverse-slot identity: oriented target even cycle modulo rotation, adjacent physical block, and inverse direction.

It rejects duplicate identities independently in producer and verifier lists. It compares producer-only and verifier-only identity sets explicitly. Only if those sets agree does it compare every field of each corresponding candidate row using the strict first-field diagnostic. Thus list order is not used as identity, but neither are duplicates hidden or direction erased. All K/W, ordinary-root, full source-key and forward replay fields remain in the exact per-identity comparison.

The current code commits are:
- route-index boundary correction: `c88369a839a9def438d724069ec9f9084341b1f5`;
- ordinary-root vertex boundary correction: `8528d08b26368ec4a1968f873a811bab9db736c6`;
- candidate identity-set / first-field diagnostic: `bc5a030b7a0edcc80a631e4667a1322595f0d47a`;
- ordinary-roots JSON vertex correction:
  `ef293ff6c578b139a8780cdde9e46e5ef5f27a9b`.

The exact-SHA workflow for the latest verifier is:
- Run 47895702387;
- job 146897540490;
- trigger/checkout SHA `ef293ff6c578b139a8780cdde9e46e5ef5f27a9b`;
- QUEUED at this handoff update.

Do not claim R21 acceptance until the candidate identity sets match, all 82 complete physical columns verify, the three same-entrypoint mutations have exit code 1, output hashes are checked, and the artifact is uploaded and inspected.

### 19.5 Current mathematical evidence boundary

- C5 sealed/rebuilt provenance: accepted for the exact 43-point artifact and two directed R25 witnesses, with three real negative controls.
- R21 source-3240 producer: still generates all 82 columns, but the latest independent R52 candidate family comparison has not yet passed.
- The 36 inverse slots and full directed source keys remain in the output and are checked independently.
- No certified minimum (S_W) over all 82 columns is available until the R21 verifier succeeds and the artifact is inspected.
- No same-key aggregate of old (Delta), source-3240 increment and every admitted R52 external upper has been accepted yet.
- No expansion to the other 719 long sources.
- Lean 4.36.0 has not been run.

No old fixed-point closure or historical workflow was manually rerun. Main, CRIM, Draft PR #5, R63 and Claude issues remain untouched.


## 20. R52 ordinary-root vertex/index type repair — 2026-12-08

### 20.1 Exact starting point

Before edits the branch was compared against requested tip
`d20d542f68577b4848b41a89e5debc4f1cb2527e`; it was identical.
HANDOFF §19 was reread.

### 20.2 Actual type of ordinary_roots in the failing candidate loop

Run 47895702387 / job 146897540490 checked out exact SHA
`ef293ff6c578b139a8780cdde9e46e5ef5f27a9b`. It passed exact checkout,
input artifact SHA, compilation, projection build and 82-column producer.
The verifier then failed at line 401:
`TypeError: tuple indices must be integers or slices, not tuple`.

The producer and verifier source were read side by side. In the
`R52_long_inverse_candidates` loop, both construct
`ordinary_roots` by appending `v`:
```python
for qi, v in enumerate(Q):
    ...
    ordinary_roots.append(v)
```
Thus this list contains vertex values such as `("o",9)`, not positions.
The separate helper `r52_long_audit` uses a different variable `G` and
appends `qi` positions. The candidate-loop serializer incorrectly reused
the position-index convention:
`json_vertex(q[i]) for i in ordinary_roots`.
Indexing Q by the tuple vertex caused the TypeError.

Minimal correction:
`"ordinary_roots": [json_vertex(v) for v in ordinary_roots]`.
This changes only the JSON boundary. It preserves the exact root set and
g_s count. No inverse slot, source key, direction or assertion is removed.

### 20.3 Local reproduction boundary

A local Python reproducer using the exact typed vertex convention was run:
- old expression `json_vertex(q[i])` raised the same TypeError;
- direct `json_vertex(v)` emitted the expected JSON arrays;
- local typed reproducer passed.

The full 326 MB fixed-point projection and both repository scripts are not
available together in the local container: network access to GitHub is
unavailable, and the prior failing R21 run did not upload its generated
projection because verification failed before the upload step. Therefore a
full local producer-plus-verifier execution on the complete projection was
NOT performed. This limitation is explicit; the next exact-SHA workflow
performs the full pinned-projection run. Do not describe the small typed
reproducer as a full projection test.

### 20.4 Minimal commit and exact-SHA workflow

Verifier fix commit:
`c424bb0837067534eb3dc1afcc1a5a88aedfd56b`.

Latest exact-SHA workflow:
- Run 47899319468;
- job 146910273736;
- trigger/checkout SHA
  `c424bb0837067534eb3dc1afcc1a5a88aedfd56b`.

Observed at handoff update:
- checkout: success;
- fixed-point input download and SHA: success;
- four-file Python compilation: success;
- deterministic projection build: success;
- full 82-column producer: success;
- independent verifier: IN_PROGRESS;
- three same-entrypoint mutations, final output hashes and upload: not yet run.

Do not claim the full verifier passed until its completed job log shows exit
code zero, all three mutation subprocesses exit one, exact SHA recheck and
artifact upload.

C5 §19 is already accepted and is not rerun. No Lean 4.36.0 run occurred.
No old closure was rerun, no other 719 sources were expanded, and main,
CRIM, Draft PR #5, R63 and Claude issues remain untouched.


### 20.5 Next R21 difference: inverse even-cycle rotation, not a source mismatch

The exact-SHA run after the ordinary-root vertex fix was:
- Run 47899319468;
- job 146910273736;
- checkout SHA `c424bb0837067534eb3dc1afcc1a5a88aedfd56b`.

It passed checkout, fixed-point input SHA, all four Python compilations,
projection generation and the complete 82-column producer. The independent
verifier advanced past the previous TypeError and reported:

```
$.all_source_rows[0].inverse_slot.even_cycle[0][1]
producer: 9
verifier: 10
```

The candidate identity maps had already matched by:
- complete physical source identity;
- oriented even cycle modulo rotation;
- adjacent physical block;
- inverse direction.

Therefore this is a difference in the arbitrary starting vertex of the
same oriented inverse even cycle, not a different source or a reversed
direction. The identity key's `rot()` normalizes cyclic rotations only and
does not reverse the cycle. The fieldwise comparison was still comparing
the raw serialized starting positions.

The verifier now copies the two candidate rows and normalizes only
`slot.even_cycle` with that same rotation-only canonicalizer before the
strict field comparison. It leaves `slot.block`, `slot.direction`, full
source key, ordinary-root set, K/W, beta/f and forward replay untouched.
This does not use blanket recursive equality and does not identify reversal
with rotation.

A local Python test was run for:
- the exact ordinary-root vertex-vs-index TypeError and corrected direct
  vertex serialization;
- rotation accepted;
- reversal rejected.

Both local checks passed. This is a focused local test, NOT a full local
82-column projection run. The local container cannot fetch the repository
source tree from GitHub; the full fixed-point projection was only run in
the exact-SHA GitHub workflow. Be explicit about this boundary.

Verifier change commit:
`baabaa75896f8467dbbbaef3d231c6c5c4833590`.

A workflow-only comment commit was added to force an exact-SHA rerun:
`a14d61f24973a308d9baf66366098bedcd40b9b6`.
At the time of this handoff update, the GitHub commit-run listing returned
no run for either the verifier commit or the workflow refresh commit. Thus
there is no exact-SHA CI receipt yet for the rotation-only comparison edit.
Do not infer a run exists from the previous Run 47899319468; that run
checked out the prior verifier SHA and failed at the raw cycle-start field.

No R21 positive verifier, negative controls, output hash or artifact upload
has passed after the latest comparison edit. The 82-column minimum S_W and
same-key Delta aggregation remain unaccepted. C5 §19 remains accepted and
was not rerun. Lean 4.36.0 was not run.


## 21. R21 workflow trigger audit after rotation-only inverse-slot fix — 2026-12-08

### 21.1 Exact starting tip

Before edits, branch `narayanan-01-20261201` was compared with requested
tip `a68254dcd0a40923522776f35837227e8c219e7b`; it was identical.
HANDOFF §20 was reread.

### 21.2 Actual ordinary-root fix and next verifier failure

Run 47899319468 / job 146910273736 checked out exact SHA
`c424bb0837067534eb3dc1afcc1a5a88aedfd56b`. It passed exact checkout,
fixed-point input download/SHA, four specialized Python compilations,
projection build and all 82 producer columns. The verifier advanced beyond
the ordinary-root TypeError and failed at the first candidate's inverse
slot:
```
$.all_source_rows[0].inverse_slot.even_cycle[0][1]
producer: 9
verifier: 10
```
The full candidate identity had already matched by complete source key and
oriented inverse-slot identity. The remaining field represented the same
oriented even cycle with a different cyclic starting vertex.

Commit `baabaa75896f8467dbbbaef3d231c6c5c4833590` normalizes only
`slot.even_cycle` modulo cyclic rotation immediately before strict
fieldwise comparison. It leaves the physical adjacent block and inverse
direction exact. The rotation canonicalizer does not reverse orientation.
No recursive loose equality or candidate sorting is used.

### 21.3 Actual R21 workflow trigger configuration

The exact workflow file is
`.github/workflows/narayanan-r62-zero-root-r21-repair.yml`. At the time
of inspection its push trigger is:
- branch exactly `narayanan-01-20261201`;
- paths exactly include the projection builder, producer, verifier,
  mutation harness, and the workflow YAML itself.

Thus the verifier path modified by commit `baabaa...` is explicitly
included in the push path filter. The workflow previously ran on exact SHA
`c424bb...` (Run 47899319468), proving the workflow is enabled and its
branch/path configuration can trigger.

A workflow-only change added `workflow_dispatch:` in commit
`bf0e7b25aa86afcbc7380035bbae5dd5fa48398b`, retaining the same push
branch/path filter. This makes the workflow manually dispatchable through
GitHub's workflow-dispatch API/UI and defaults checkout to the selected
ref's `github.sha`.

However, the connected GitHub tool inventory exposes only run listing,
job/artifact/log reads, and rerun of an existing failed run/job. It does NOT
expose `createWorkflowDispatch` / `workflow_dispatch`. A rerun of
47899319468 would re-execute its old SHA `c424bb...`, not the new verifier
SHA, and is therefore not an acceptable substitute.

The commit-run listing for `bf0e7b...` returned only unrelated historical
workflow runs and no R21 run. The current branch push path should match the
workflow's self-path filter, so available evidence does NOT prove that the
path filter itself excluded the run. It proves only that no R21 run was
created/visible for that commit. The cause (GitHub event delivery / token
trigger suppression / repository Actions configuration) cannot be
distinguished from the available read-only evidence. Do not assert a
specific cause without a real event/run record.

### 21.4 Latest repository state and acceptance boundary

- rotation-only verifier commit:
  `baabaa75896f8467dbbbaef3d231c6c5c4833590`;
- workflow-dispatch enablement commit:
  `bf0e7b25aa86afcbc7380035bbae5dd5fa48398b`;
- latest HANDOFF commit: this section's commit.

No R21 run has been returned for the latest rotation-only verifier SHA or
the workflow-dispatch enablement SHA. The latest completed full-projection
run remains 47899319468 / job 146910273736, which failed at the raw cycle
start comparison before negative controls, output hashes and artifact
upload. No latest-SHA positive verifier, mutation receipts or artifact are
available.

C5 §19 remains accepted and was not rerun. No old fixed-point closure was
rerun. No other 719 sources were expanded. The 82-column minimum S_W,
same-key old Delta, R52 upper and external overlap are not certified.
Lean 4.36.0 was not run. Main, CRIM, Draft PR #5, R63 and Claude issues
remain untouched.


## 22. R52 long-operation inverse-slot cycle normalization at the correct comparison path — 2026-12-08

### 22.1 Exact starting state and confirmed failing receipt

Before edits, the research branch was compared with requested tip
`cbc9e461ae157240aa20e8875da70d4f99f9e6dc`; it was identical.
HANDOFF §21 was reread.

Run 47902726734 / job 146919691552 checked out exact SHA
`bf0e7b25aa86afcbc7380035bbae5dd5fa48398b`. It passed exact checkout,
fixed-point input download/SHA, specialized Python compilation, projection
build and all 82 producer columns. The independent verifier failed at the
earlier comparison of
`R52_long_operation_audit.all_source_rows[*].inverse_slot.even_cycle`:
`producer[0][1]=9`, `verifier[0][1]=10`.
Negative controls, output hashes and upload were skipped.

This is NOT the later
`R52_long_inverse_candidates[*].slot.even_cycle` comparison, where
rotation-only normalization had already been added. The failing path is
the earlier `claimed_r52 = R52_long_operation_audit` comparison.

### 22.2 Actual data types and exact inverse-slot identity

Both producer and verifier build the R52 audit row from a complete inverse
slot. Its identity consists of:
- full reconstructed source key (all directed odd cycles, matching,
  retained even skeleton);
- the oriented even cycle modulo cyclic rotation only;
- the physical adjacent block;
- inverse direction.

The new comparison independently builds a map for producer and verifier
rows keyed by exactly these components. It rejects duplicate identities on
either side and reports producer-only/verifier-only identities before
comparing row fields. This establishes whether the same source and inverse
slot are present independent of list order.

For a matched identity, the verifier explicitly reads and retains both raw
directed cycles, computes `rot(raw_cycle)` independently, and requires the
two canonical oriented cycles to be equal. It then records the first full
rotation witness (both raw cycles, common canonical cycle, complete source
key, block and inverse direction) and a count of slots whose raw start
positions differed. Reversal cannot pass this test because `rot()` does not
reverse the sequence. Block, direction, source key, K/W, beta/f and all
remaining fields are compared strictly by the first-field diagnostic.
Only `inverse_slot.even_cycle` is normalized at this JSON comparison
boundary.

The producer output itself remains unchanged; the verifier independently
reconstructs the row and emits the rotation witness in its acceptance
summary. The later `R52_long_inverse_candidates` comparison retains its
separate, previously implemented rotation-only normalization.

### 22.3 Negative controls

The R21 mutation harness now runs four actual data mutations through the
same verifier CLI:
1. remove a real R21 exit;
2. change a complete receiver root;
3. reverse one R52 inverse even cycle (not a rotation);
4. inject external Delta above the receiver's remaining capacity.

The positive case must exit 0. All four mutations must exit 1. The inverse
cycle reversal control specifically checks that the newly permitted
rotation normalization does not identify reversal with rotation.

### 22.4 Latest code and trigger status

Verifier comparison/rotation witness commit:
`79471f159bf46e740ddd34e04373f27d6c5b7d33`.

The additional four-way mutation harness commit:
`0dcfb8b10ddf4d197416272f6ac23cf65d46238a`.

The exact R21 workflow already has a push path filter including both the
verifier and mutation harness. The workflow also has `workflow_dispatch`
from the earlier configuration commit. No workflow trigger file was
modified in this continuation.

The commit-run lookup for code SHA
`5b5f38c24e5d70340b695f628e203debba2f7dd0` returned no R21 workflow run.
The connected GitHub action interface has no workflow-dispatch creation
operation; it only exposes read/list and rerun-existing-job operations.
Rerunning job 146919691552 would execute its old checkout SHA
`bf0e7b...`, not the new verifier. Therefore it is not used as a false
substitute for exact-SHA acceptance.

At this handoff update:
- latest code SHA is `5b5f38c24e5d70340b695f628e203debba2f7dd0`;
- the workflow's dispatch capability is configured, but no dispatch run
  exists in the available run records;
- no full-projection local run was performed;
- no latest-SHA producer/verifier/negative-control receipt, output SHA or
  artifact is claimed.

### 22.5 Remaining acceptance boundary

C5 §19 remains accepted and was not rerun. No old closure or fixed-point
generator was rerun. No other 719 source rows were expanded. The 82-column
minimum S_W and same-key aggregation of old Delta, source-3240 increment
and R52 upper remain unaccepted until the exact-SHA verifier and artifact
pass. Lean 4.36.0 was not run. Main, CRIM, Draft PR #5, R63 and Claude
issues remain untouched.


## 23. R21 verifier column-count fix and real nonempty-row reversal control — 2026-12-08

### 23.1 Exact starting state

Before edits, branch `narayanan-01-20261201` was compared with requested
tip `2a213ef27b823e2d5eff5411da7484cdb0944e56`; it was identical.
HANDOFF §22 was reread.

### 23.2 Two completed historical receipts rechecked

**Run 47904645147 / job 146925990348**, exact SHA
`79471f159bf46e740ddd34e04373f27d6c5b7d33`:
- full fixed-point input, projection, 82-column producer and independent
  verifier passed;
- the original three mutations exited 1;
- exact checkout/output SHA checks and upload passed;
- artifact 16097182645, 601,316 bytes, ZIP SHA-256
  `df83b5b7998f2c85b116e0f045303c112ac988e1e7421e27540b5ad319d3d75d`.

The artifact was downloaded and its ZIP digest independently recomputed.
The JSON contains exactly 82 receiver columns and exactly 36 inverse slots
per receiver (2,952 total). However, the verifier's success summary said
`columns=2`. The reason is a variable-shadowing bug described below. The
outer loop did iterate the original receiver list; the final `len(rows)`
reported the last inner R52 source-row list length instead of the receiver
count. Do not use the printed value 2 as the number of columns processed.

**Run 47904985593 / job 146927100243**, exact SHA
`0dcfb8b10ddf4d197416272f6ac23cf65d46238a`:
- producer and independent positive verifier passed;
- negative-control step failed before running the inverse-cycle mutation:
  `positive artifact has no R52 inverse source rows`;
- final SHA and upload were skipped.

This was caused by the harness examining only
`receiver_columns[0]`, whose R52 `all_source_rows` is empty. It was not
evidence that all 82 columns lack R52 inverse sources.

### 23.3 Actual artifact proves a nonempty R52 source row exists

The successful Run 479046 artifact was downloaded to the working container.
Its ZIP SHA-256 is exactly the recorded
`df83b5b7998f2c85b116e0f045303c112ac988e1e7421e27540b5ad319d3d75d`.
Independent JSON inspection found:
- receiver columns: 82;
- columns with nonempty R52 `all_source_rows`: 26;
- total R52 inverse source rows: 52;
- first nonempty column, zero-based index 8;
- that column has two actual R52 inverse source rows.

The first such row is a real reconstructed source, not a fabricated
negative-control fixture. Its complete source key and inverse slot are
stored in the artifact. The updated harness scans all 82 receiver columns,
selects the first real nonempty R52 row, records its full source key and
slot, reverses that row's actual directed even cycle, and sends the mutated
audit through the same verifier CLI. If every column is empty, it fails
explicitly and does not invent a row.

All four mutations now require exact subprocess exit code 1:
1. remove one real R21 exit;
2. change a full receiver root;
3. reverse a real R52 inverse even cycle (not a rotation);
4. inject external Delta above the remaining column capacity.
The positive verifier must exit 0. The reverse-cycle test is applied to an
actual source row selected from the complete positive artifact, not a
synthetic row.

### 23.4 Verifier's outer-row shadowing fix and explicit 82 x 36 coverage

The independent verifier previously used:
```python
rows = audit["receiver_columns"]
for label, rows, dst in ...:
    ...
return {"columns": len(rows)}
```
The inner R52 source-row variable shadowed the outer receiver list. Although
the outer iterator still traversed the original list, the summary reported
the length of the last inner source-row list, which happened to be 2.

The verifier now:
- names the outer list `receiver_rows`;
- names inner R52 records `audit_rows`;
- increments `processed_columns` once for each receiver after its inverse
  slots are independently regenerated;
- asserts each receiver has exactly 36 formal inverse slots;
- asserts exactly 82 receivers were processed;
- asserts 82 per-column slot counts are present and all equal 36;
- returns `columns=82`, `inverse_slots_per_column=[36]`, and
  `total_inverse_slots=2952`.

A scan of the verifier confirms the remaining local variable `rows`
inside `r52_long_audit` is function-local and no longer shadows the
outer `receiver_rows` variable.

### 23.5 Latest exact-SHA run

The code changes are committed:
- verifier count/slot coverage fix:
  `b8c8695b5155dbc6dca2b62999753eed334ff4db`;
- real-row four-negative-control harness:
  `c68cf1d60d4ff5164b611c67b78b0fb0c3b680a1`;
- workflow step label updated to four mutations:
  `4503cc5a5ff5cd634135f91c47328cf1c97b3b6a`.

The exact R21 push workflow has been triggered:
- Run 47908719685;
- job 146940083449;
- trigger SHA `4503cc5a5ff5cd634135f91c47328cf1c97b3b6a`;
- exact branch `narayanan-01-20261201`;
- at this handoff update, job status QUEUED.

Do not claim the new 82-column counter, reversal negative control, four exact exit codes, final hashes or artifact upload passed until this exact run completes and its logs and artifact are read. The prior artifact is evidence for choosing a real mutation row, not a substitute for the new SHA's acceptance.

### 23.6 Preliminary capacity inspection (not yet re-certified by the new verifier)

The downloaded prior success artifact has 82 receiver records and 36 inverse slots
per record. Direct rational inspection of those records gives:
- minimum recorded (S_W) before the source-3240 increment:
  (3271/20210), attained at eight receiver columns (zero-based indices
  26 through 33);
- source-3240 increment at every receiver:
  (1/1763);
- minimum (S_W) after that increment:
  (133641/828610);
- old component (Delta) at all 82 receivers: 0;
- R52 long external upper at all 82 receivers: 0;
- actual R52 source rows: 52 across 26 columns, but none of those admitted
  R52 rows has a forward exit hitting one of these 82 receiver columns;
- same-key combined known increment is therefore (0+1/1763+0), with
  no old-(Delta)/R52 double count in this artifact.

The eight tied minimum-S_W receiver keys have roots 2 or 3, the same retained
ordinary C4, the same residual matching ({(0,8),(7,9)}), and distinct
directed C14 physical keys recorded in the artifact. The exact first key
(index 26) has root 2 and directed C14
((o10,1,o8,o9,3,4,5,6,o4,11,o6,o7,10,o5)).
Its column values are (H=91/215), (S_0=12/47),
(S_K=15/94), (S_W=3271/20210), old component
(Delta=0), new R21 increment (1/1763), and R52 upper 0.
Its 36 inverse slots are present in the artifact: 8 from C4 and 28 from
C14, with each adjacent block represented in both directions.

These figures are preliminary artifact calculations from the earlier
`79471...` run. They become the accepted current certificate only after
Run 47908719685 confirms the explicit 82-column/2,952-slot verifier checks,
the four negative controls, final output hashes and artifact upload.
Unknown operation families remain bounded only by the residual per-column
capacity; no global external-zero claim is made.

C5 §19 remains accepted and was not rerun. No old closure or fixed-point
generator was rerun. No other 719 sources were expanded. Lean 4.36.0 was
not run. Main, CRIM, Draft PR #5, R63 and Claude issues remain untouched.


## 24. R21 82-column certificate accepted; four real negative controls and minimum S_W audited — 2026-12-08

### 24.1 Exact-SHA CI acceptance

Run 47908719685 / job 146940083449 completed with conclusion SUCCESS.
The workflow trigger and checkout SHA are both
`4503cc5a5ff5cd634135f91c47328cf1c97b3b6a`, branch
`narayanan-01-20261201`.

Every job step completed successfully:
1. exact checkout verification;
2. pinned fixed-point artifact download and SHA check;
3. all four specialized Python files compiled;
4. deterministic full projection generated and SHA checked;
5. original R21 producer generated all 82 receiver columns;
6. independent verifier passed;
7. four same-entrypoint mutations passed;
8. final checkout and output SHA checks passed;
9. artifact upload passed.

The independent verifier's actual output is:
```
R21_R50_INDEPENDENT_VERIFICATION_ACCEPT
{"columns":"82","inverse_slots_per_column":"[36]",
 "total_inverse_slots":"2952",
 "min_margin":"56166625441/109431208260",
 "source_loss":"2/43","increment":"1/1763"}
```
This is the corrected receiver count. It no longer reports the shadowed
inner R52 list length.

### 24.2 Four actual negative-control receipts

The same positive audit and same verifier CLI produced:
- positive exit code: 0;
- missing R21 exit: 1;
- wrong full receiver root: 1;
- reversed real R52 inverse even cycle: 1;
- external-capacity overload: 1;
- `all_mutations_rejected=true`.

The R52 orientation mutation selected a real nonempty source row from
receiver column index 8 (zero-based), rather than inventing one. Its
complete source key is:
```text
Q = (o5,10,o8,o9,o10,1,2,3,4,5,6,o4,11)
M = {(o6,o7),(0,8),(7,9)}
retained even = (o0,o1,o2,o3)
```
The selected inverse slot has physical block `(o6,o7)`, direction 0,
and the full C14 cycle recorded in the negative-control receipt. Reversing
that actual directed cycle was rejected with exit code exactly 1. This
confirms the rotation normalization does not identify reversal with
rotation.

### 24.3 Downloaded artifact and member hashes

Artifact:
- ID `16100516177`;
- size 601,674 bytes;
- ZIP SHA-256
  `2dedad447d4e31c604fcea17fe4d368a5e562ba5789a4e96e91e2165bb5374a7`.

The ZIP was downloaded and the digest independently recomputed. Members:
- `r62-zero-root-r21-projection.json`: 15,583,620 bytes,
  SHA-256 `774838b5e4188104cedfb20aa2dd0b99f8b64c35ca086f5db2ac2e4e99f231e6`;
- `r62-zero-root-r21-repair.json`: 12,889,858 bytes,
  SHA-256 `73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02`;
- `r62-r21-verifier.txt`: 213 bytes,
  SHA-256 `d8330e2755e4365fc3d1d23c5a5683d8102766eecf213b409ff32f425244a690`;
- `r62-r21-negative-controls.json`: 1,948 bytes,
  SHA-256 `28891e1ac1eda72e7709f7bd369f19944e0eb5e780cb3ca895c2f262f8c9f096`.

The accepted repair JSON contains 82 distinct complete physical receiver
keys, 36 formal inverse slots per key, and 2,952 inverse slot records.
Every column has passed independent source-key, R21 operation, R52 source
family, inverse-slot and exact rational capacity verification.

### 24.4 Minimum S_W across all 82 columns

The minimum (S_W) is:
\[
\boxed{\min_t S_W(t)=\frac{3271}{20210}}.
]
It is attained by eight columns, zero-based indices 26–33. Their complete
physical keys share:
- four odd cycles: the four satellite C5s
  ((1000,ldots,1004)), ((1005,ldots,1009)),
  ((1010,ldots,1014)), ((1015,ldots,1019));
- retained C4 ((o0,o1,o2,o3));
- matching ({(0,8),(7,9)});
- root 2 for indices 26–29 and root 3 for indices 30–33.

Their eight distinct directed C14 keys (the order shown is the directed
physical order, not identifying reversal with rotation) are:

| index | root | directed C14 |
|---:|---:|---|
| 26 | 2 | ((o10,1,o8,o9,3,4,5,6,o4,11,o6,o7,10,o5)) |
| 27 | 2 | ((o10,o5,10,o7,o6,11,o4,6,5,4,3,o9,o8,1)) |
| 28 | 2 | ((o10,1,o9,o8,3,4,5,6,o4,11,o6,o7,10,o5)) |
| 29 | 2 | ((o10,o5,10,o7,o6,11,o4,6,5,4,3,o8,o9,1)) |
| 30 | 3 | ((o10,1,2,o8,o9,4,5,6,o4,11,o6,o7,10,o5)) |
| 31 | 3 | ((o10,o5,10,o7,o6,11,o4,6,5,4,o9,o8,2,1)) |
| 32 | 3 | ((o10,1,2,o9,o8,4,5,6,o4,11,o6,o7,10,o5)) |
| 33 | 3 | ((o10,o5,10,o7,o6,11,o4,6,5,4,o8,o9,2,1)) |

At index 26 the exact column ledger is:
[
H=91/215,quad S_0=12/47,quad S_K=15/94,quad
S_W=3271/20210.
]
At indices 30–33, (S_0=21/94) and (S_K=9/47);
(H) and (S_W) remain the same. Each row satisfies the independently
verified identity (H+S_0+S_K+S_W=1).

The source-3240 increment is exactly (1/1763) at every receiver. The
minimum S_W remaining after this increment is:
[
\boxed{\frac{3271}{20210}-\frac1{1763}
       =\frac{133641}{828610}>0}.
\]
No (S_0) or (S_K) is spent.

### 24.5 Complete 36-slot ledger at the first minimum key

For the index-26 representative, the C4 contributes 8 slots: each of its
four adjacent blocks ((o0,o1),(o1,o2),(o2,o3),(o3,o0)) occurs in
directions 0 and 1. All eight are endpoint-legal and selected, with
(K=65/47), (W=65/47), (\beta=13/188), and (f=1/20).

The oriented C14 inverse cycle is represented, up to rotation only, by
[
(3,4,5,6,o4,11,o6,o7,10,o5,o10,1,o8,o9).
]
Each of its 14 adjacent blocks below occurs in both directions, giving
the remaining 28 slots:

| adjacent block | endpoint legal | (K_k) | (W_s) | selected |
|---|---:|---:|---:|---:|
| ((3,4)) | no | 39/47 | 99/94 | no |
| ((4,5)) | no | 36/47 | 87/94 | no |
| ((5,6)) | no | 36/47 | 51/47 | no |
| ((6,o4)) | no | 42/47 | 51/47 | no |
| ((o4,11)) | no | 45/47 | 51/47 | no |
| ((11,o6)) | yes | 45/47 | 54/47 | no |
| ((o6,o7)) | no | 51/47 | 117/94 | no |
| ((o7,10)) | yes | 42/47 | 105/94 | no |
| ((10,o5)) | yes | 42/47 | 105/94 | no |
| ((o5,o10)) | no | 51/47 | 117/94 | no |
| ((o10,1)) | yes | 42/47 | 51/47 | no |
| ((1,o8)) | yes | 42/47 | 54/47 | no |
| ((o8,o9)) | yes | 51/47 | 129/94 | yes |
| ((o9,3)) | no | 48/47 | 117/94 | no |

All 28 C14 slots have (\beta=3/188). Only the two directions for
((o8,o9)) are selected; each has (f=1/86). All other C14 slots have
(f=0). Together with the eight C4 slots this gives exactly 36 slots.
The selected normalized inverse load is (H=91/215), as in the column
ledger.

### 24.6 Same-key old Delta, R52 upper and no double counting

For all 82 accepted physical receiver keys:
- existing fixed-component (Delta=0);
- existing incoming recovery-edge count is 0;
- source-3240 R50 increment is (1/1763);
- rigorous R52-long external (Delta) upper is 0.

The R52 audit still contains 52 formal selected inverse-source records
across 26 columns, but independently replayed R52 ordinary-root exits
hit none of these 82 receiver keys. Thus the sum of actual R52 receiver
hits is 0 and the per-column R52 upper is 0. This is not an assumption
that formal inverse sources do not exist; it is the result of complete
forward target comparison.

At every receiver the same-key known allocation is therefore:
\[
\Delta_{\rm old}+\Delta_{3240}+\Delta_{R52}
=0+\frac1{1763}+0=\frac1{1763}.
\]
No old edge is counted again as a new R52 edge, and no component-zero
assumption is used for unclassified operation families. The exact minimum
(S_W) remaining after these known terms is (133641/828610). Any
additional, not-yet-classified external operation must fit within the
remaining per-column allowance; this does not establish a universal
external-competition-zero theorem.

The verifier's separate minimum component margin is
(56166625441/109431208260). This is not (S_W); the two quantities
must not be conflated.

### 24.7 Final scope

The source-3240 R21 reroute is now accepted as an exact-SHA, 82-column,
2,952-slot executable certificate with four real negative controls and a
downloaded, hash-verified artifact. The C5 provenance work in §19 remains
accepted and was not rerun.

This closes only the source-3240 R21 reroute and its audited 82 receiver
columns. It does not close the remaining 719 long sources or the original
arbitrary-(n) theorem. No other 719 sources were expanded. Lean 4.36.0
was not run. No old closure/fixed-point generator was rerun. Main, CRIM,
Draft PR #5, R63 and Claude issues remain untouched.


## 25. First real cross-source collision and shared-column aggregation sample — 2026-12-08

### 25.1 Exact starting tip, sealed inputs and §24 text repair

Before this work, branch `narayanan-01-20261201` was compared with
`069f5a7e9912a1e6a235dbdeea90f3286580712f`; it was identical.
HANDOFF §24 was reread.

The sealed fixed-point artifact was downloaded read-only:
- artifact 16073620534, ZIP 5,675,657 bytes;
- ZIP SHA-256
  `936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4`;
- member `r62-t10-independent-fixed-point.json`, 326,372,621 bytes;
- member SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.

The accepted source-3240 R21 artifact was also reused read-only:
- artifact 16100516177, ZIP 601,674 bytes;
- ZIP SHA-256
  `2dedad447d4e31c604fcea17fe4d368a5e562ba5789a4e96e91e2165bb5374a7`;
- member `r62-zero-root-r21-repair.json`, 12,889,858 bytes;
- member SHA-256
  `73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02`.

No fixed-point generator, source-3240 producer, C5 task or old closure was rerun.

A byte-level scan of HANDOFF §24 found 12 nonprinting control characters caused by escaped LaTeX backslash sequences (backspace/form-feed). These were repaired to literal `\beta`, `\boxed`, `\frac`, and the same-key `\Delta` equation was restored to proper display-math delimiters. A subsequent full-file scan found zero nonprinting control characters. No mathematical content was changed.

### 25.2 First cross-source collision found by the original forward R21 operation

The sealed fixed point has exactly 720 `zero_ordinary_root_long_rows`,
including source 3240. The other 719 are the next scope. I scanned only the
ordered prefix 3241 through 3264, not all 719.

For each source in this prefix, the original R21 forward operation was
replayed over all five odd cycles, every root position and all three matching
pairs, preserving endpoint order and the two directed outputs separately.
For source IDs 3241–3263:
- each had 86 distinct forward outputs;
- 4 outputs hit its own active (P_s) pools;
- 82 outputs were external exits, all physically distinct;
- (K_k=51/47), (W_s=129/94), (f_s=1/86);
- none hit the accepted 82 receiver physical keys from source 3240.

The first nontrivial collision is source **3264**. This is a real source row
from the sealed `zero_ordinary_root_long_rows`, not a synthetic mutation.

Its complete source key is:
```text
Q = (10,o5,o10,1,2,3,4,5,6,o4,11,o7,o8)
M = {(o6,o9),(0,8),(7,9)}
retained even = (o0,o1,o2,o3)
four retained satellite C5s = (1000..1004), (1005..1009),
                              (1010..1014), (1015..1019)
```
Its original R21 metrics independently recompute to
[
K_k=51/47,\\qquad W_s=129/94,\\qquad f_s=1/86.
]
The complete forward operation produces 86 distinct directed physical
targets: four own-pool hits and 82 distinct external exits. The four pool
IDs are `[5,19,183,185]`, each with (h_t=\rho_t=1). Source 3240's
four pool IDs are `[17,23,153,155]`; the two source rows' (P_s) sets
are disjoint.

### 25.3 Exact two-column overlap and operation witnesses

Source 3264's 82 external exits intersect the accepted source-3240 receiver
set in exactly two full physical keys: receiver indices 76 and 77.

Both have root (o_7), four unchanged satellite C5s, retained C4
((o_0,o_1,o_2,o_3)), and matching ({(0,8),(7,9)}). Their directed
C14s are distinct physical orientations:

**Receiver index 76**
```text
root = o7
C14 = (o10,1,2,3,4,5,6,o4,11,o6,o9,o8,10,o5)
R21 operation:
  odd cycle index = 0
  root position = 11
  root = o7
  matching index = 0
  borrowed pair = (o6,o9)
  endpoint order = 0
  directed output = 0
  directed output cycle =
    (o8,10,o5,o10,1,2,3,4,5,6,o4,11,o6,o9)
```

**Receiver index 77**
```text
root = o7
C14 = (o10,o5,10,o8,o9,o6,11,o4,6,5,4,3,2,1)
R21 operation:
  odd cycle index = 0
  root position = 11
  root = o7
  matching index = 0
  borrowed pair = (o6,o9)
  endpoint order = 0
  directed output = 1
  directed output cycle =
    (o9,o6,11,o4,6,5,4,3,2,1,o10,o5,10,o8)
```
The target-key C14 is the corresponding directed output modulo cyclic
rotation only. The two directed outputs remain separate.

### 25.4 R21 inverse uniqueness and source-row conservation

For each of source 3264's 82 distinct external exits, all 36 formal inverse
slots were independently reconstructed from the target. In every column:
- exactly 36 slots were present;
- the complete source key of 3264 matched exactly one inverse slot;
- that slot was endpoint-legal and passed the original (K,W\ge1) gate;
- its normalized weight was exactly (1/86).

Thus this source has 82 distinct forward external targets and a unique
selected inverse witness in every target. This is the finite sample needed
to justify assigning one source-row increment to each exit, rather than
independently reusing a column budget.

Its four fully occupied (P_s) pools withdraw:
[
\ell_{3264}=4\cdot\frac1{86}=\frac2{43}.
]
Uniform distribution over its 82 distinct legal external exits gives:
[
\delta_{3264}=\frac{\ell_{3264}}{82}=\frac1{1763},
\qquad
82\delta_{3264}=\frac2{43}.
]
The source-3240 row has the same per-exit increment (1/1763), but its
(P_s) pool set is disjoint. The shared receiver keys therefore receive
two distinct source-row contributions, not one duplicated representation
of the same operation.

### 25.5 Reusable cross-source column aggregation rule

For each source (s), let (E_s) be its set of distinct, legal,
externally allocated full physical receiver keys, and let
(ell_s) be the actual withdrawn (P_s) mass. Its per-exit contribution
is (delta_s=ell_s/|E_s|).

For a physical receiver key (t), the cross-source R50 load is:
[
A_{R50}(t)=\sum_{s: t\in E_s}\delta_s.
]
This is aggregated by the full directed physical target key, not by
component labels, root alone, or a local copy of (S_W). The edge ledger's
deduplication identity is
[
(\text{complete directed source key},
 \text{operation witness including direction},
 \text{complete physical receiver key}).
]
Two genuinely different sources reaching the same receiver are both
counted. The same source-operation edge appearing in two ledgers is counted
once. Reverse directed outputs are not merged.

The proof obligation has two distinct checks:
[
A_{R50}(t)+\Delta_{R52}^{\rm upper}(t)
  +\Delta_{\rm other,selected}^{\rm upper}(t)<S_W(t),
]
and the full-column check
[
H_t+\Delta_{\rm old}(t)+A_{R50}(t)
  +\Delta_{\rm other}^{\rm upper}(t)\le1.
]
The first protects the original selected-slot slack; the second protects
the complete column load. They are not interchangeable. Unknown operation
families remain explicit upper-bound obligations, not silently zero.

### 25.6 [SUPERSEDED] Historical two-source partial load at the first collision — corrected by §26.4

> **SUPERSEDED.** The value 2/1763 below was the exact subtotal for the
> two-source sample containing only source 3240 and source 3264. It was not
> the complete same-key incoming load at receivers 76 and 77. Section 26.4
> subsequently reconstructed four distinct sources and corrected the total
> to 4/1763. The old residual below is not the final residual and must not
> be cited as an exact full-column margin.

At the earlier two-source checkpoint, receiver indices 76 and 77 had:
- old component Delta=0;
- old incoming recovery-edge count 0;
- source-3240 increment 1/1763;
- source-3264 increment 1/1763.

Thus the two-source subtotal was 2/1763. The then-computed selected-slot
remainder 11692589/32812956 and component remainder 493873/698148 were
conditional on that incomplete source set. They are retained only as a
historical checkpoint. The corrected four-source result and its residuals
are in §26.4.

### 25.7 Executable checkpoint and exact-SHA CI

New files:
- `research/round62_cross_source_sample/produce_r62_cross_source_sample.py`
  reuses the original R21 forward operation implementation and scans only
  the 24-row prefix ending at the first collision;
- `research/round62_cross_source_sample/verify_r62_cross_source_sample.py`
  independently reconstructs source keys, forward targets, inverse slots
  and the two shared-column capacity ledgers;
- `research/round62_cross_source_sample/test_r62_cross_source_sample.py`
  sends missing-exit, wrong-shared-target, undercounted-flow and wrong-
  direction mutations through the same independent verifier;
- `.github/workflows/narayanan-r62-cross-source-sample.yml`
  downloads the two already sealed artifacts read-only and verifies their
  exact member hashes before executing the new sample.

The local prototype run against the downloaded, hash-verified artifacts
found the first collision at source 3264, checked all 82 inverse
uniqueness witnesses, and computed the exact shared-column loads above.
The committed producer/verifier pair is awaiting its exact-SHA GitHub run.

The initial exact workflow run is Run 47914965461 / job 146962237508,
trigger SHA `a741fe2c03814d4012da5efafa84f4202f554bc1`, branch
`narayanan-01-20261201`. At this handoff update the job is QUEUED. Do not
claim committed-script CI, mutation receipts or artifact upload passed until
the run completes and the exact logs/artifact are inspected. The later
HANDOFF-only LaTeX cleanup does not alter the workflow's code checkout.

### 25.8 Scope

Only sources 3241–3264 were scanned. The first collision is source 3264;
the remaining 695 zero-ordinary-root long rows have not been expanded.
This sample establishes a reusable per-source increment and per-receiver
aggregation rule and a real two-source shared-column witness, not a global
719-source capacity theorem. The other 5,760-source positive-root fixed
point and historical 103,680/92,160 aggregates are not re-run or treated as
the new sample's truth.

C5 §19 and source-3240 R21 §24 remain accepted and were not rerun. No old
closure/fixed-point generation was rerun. Lean 4.36.0 was not run. Main,
CRIM, Draft PR #5, R63 and Claude issues remain untouched.


### 25.9 Commit and workflow status update

The cross-source sample implementation is persisted in these sequential commits:
- original-operation producer: `d2f737794e31b71559edd892eff8c68f0428a2dd`;
- independent verifier initial version: `32b1faff863663bb822de09d148b1650255c9e9b`;
- verifier physical-key set correction: `0d9e1599de12ed33cdc8336d32e5a07d9ac31dde`;
- verifier complete source/operation witness comparison:
  `e4f88c33326ff692ab95b5383b67e8693db7b06c`;
- verifier exact aggregate and residual checks:
  `589df82762028784a4287deb3c3ae68bfd3f395a`;
- four same-entrypoint mutation harness:
  `8271e6aa00a28f5dcc12feaa3e4181906b3d29d8`;
- focused workflow:
  `a741fe2c03814d4012da5efafa84f4202f554bc1`;
- HANDOFF §25 and §24 nonprinting-LaTeX cleanup:
  `98cfa0c5f661e54441ac16dbf11bf6c4834cdfac`, with final display-math repair in
  `73dce8e31ae5ecf1fc48dc51b2b513cc44407009`.

The focused workflow run is Run 47914965461 / job 146962237508,
trigger SHA `a741fe2c03814d4012da5efafa84f4202f554bc1`, currently QUEUED.
The push also automatically queued unrelated historical workflows due
their existing repository path filters; none was manually rerun. Do not
treat their queue state as evidence for this sample. No committed-script
CI success, negative-control receipt or artifact upload is claimed yet.


## 26. Reverse all 720 zero-root source keys at receivers 76/77; four-source collision families — 2026-12-08

### 26.1 Exact starting tip and forward-sample artifact receipt

Before this continuation, branch `narayanan-01-20261201` was compared with
requested tip `5cae555d13e2341fff0df4d581b819a53a06c215`; it was identical.
HANDOFF §25 was reread.

The earlier forward sample Run 47914965461 / job 146962237508 was re-read:
- exact trigger/checkout SHA
  `a741fe2c03814d4012da5efafa84f4202f554bc1`;
- fixed-point and accepted R21 member SHA checks passed;
- prefix 3241–3264 and source-3264 sample producer passed;
- independent verifier passed;
- positive exit 0 and four mutation exits 1;
- final SHA checks and artifact upload passed.

Artifact 16103941902 was downloaded and inspected:
- 4,156 bytes;
- ZIP SHA-256
  `75576e485b82c6b6a96e698db16710f3507271017013c424975cbe6f07dc1b62`;
- members: `cross-source-sample.json` (72,177 bytes),
  `independent-verifier.txt` (368 bytes),
  `negative-controls.json` (210 bytes).
The ZIP digest was independently recomputed and matches. The sample JSON
SHA-256 is `e75286fe106c02ed0d1c7a21fbbbce376b55df9391f19a3c28a3bfc37fe38a26`.
The independent verifier receipt records 24 source rows, first collision
3264, 86 forward outputs, 4 pool hits, 82 external exits, and 2,952 inverse
slots. The original four negative controls each exited 1.

### 26.2 Direct receiver-backward intersection over the complete sealed 720-source set

The sealed fixed-point artifact 16073620534 and accepted R21 artifact
16100516177 were downloaded read-only again; their member SHA-256 values
remain the §25 values:
- fixed point: `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- accepted R21 repair: `73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02`.

I independently enumerated all 36 formal inverse slots at each accepted
receiver 76 and 77, retained the 14 endpoint-legal, (K,W)-selected slots,
and intersected their complete directed source keys with the entire sealed
`zero_ordinary_root_long_rows` set of 720 source keys. For every matching
source I replayed the original forward operation and required exactly one
hit of the receiver's complete physical key.

At EACH receiver the intersection is exactly:
\[
\boxed{\{3240,3264,4302,4806\}}.
\]
There are no other selected legal inverse slots at either receiver whose
complete source key belongs to the sealed 720-row zero-ordinary-root-long
family. This is a finite exact negative result for that sealed source
universe, not a claim about other operation families outside it.

The four distinct complete source keys are:

**Source 3240**
```text
Q=(10,o5,o10,1,2,3,4,5,6,o4,11,o6,o7)
M={(o8,o9),(0,8),(7,9)}
retained C4=(o0,o1,o2,o3)
```

**Source 3264**
```text
Q=(10,o5,o10,1,2,3,4,5,6,o4,11,o7,o8)
M={(o6,o9),(0,8),(7,9)}
retained C4=(o0,o1,o2,o3)
```

**Source 4302** — the third distinct true source:
```text
Q=(10,o7,o6,11,o4,6,5,4,3,2,1,o10,o5)
M={(o8,o9),(0,8),(7,9)}
retained C4=(o0,o1,o2,o3)
```

**Source 4806** — the fourth distinct true source:
```text
Q=(10,o8,o7,11,o4,6,5,4,3,2,1,o10,o5)
M={(o6,o9),(0,8),(7,9)}
retained C4=(o0,o1,o2,o3)
```

All four rows independently recompute:
[
K_k=51/47,quad W_s=129/94,quad f_s=1/86,
quad ell_s=2/43,quad |E_s|=82,
quad delta_s=ell_s/82=1/1763.
]
Each has 86 distinct forward outputs, 4 active (P_s) pool hits and 82
distinct external exits. For each of its 82 exits, the source has exactly
one endpoint-legal, selected inverse slot with the same complete source
key and weight (1/86). Thus all four rows have 82/82 inverse uniqueness
witnesses, 328 source-target inverse checks total.

### 26.3 The four rows form two identical-exit pairs, not four independent target sets

Full forward target-set comparison gives:
- source 3240 and source 4302 have exactly the same 82 external physical
  receiver keys;
- source 3264 and source 4806 have exactly the same 82 external physical
  receiver keys;
- these two 82-key sets intersect in exactly receivers 76 and 77;
- each set has 80 keys outside the other.

Equivalently, across the 162 distinct receiver keys:
- 80 are hit by sources 3240 and 4302, two distinct source rows;
- 80 are hit by sources 3264 and 4806, two distinct source rows;
- 2 (indices 76 and 77) are hit by all four source rows.

The exact source-row (P_s) pool sets are:
- sources 3240 and 4302 both use ([17,23,153,155]);
- sources 3264 and 4806 both use ([5,19,183,185]);
- the two four-pool families are disjoint.

Thus (P_s) overlap between source rows is real and must not be silently
called disjoint. The sealed `pool_inverse_incidences` table resolves the
pool-side accounting for these eight pools: each pool has 16 distinct
endpoint-legal, (K/W)-qualified inverse source incidences, and the exact
sum of all 16 (f_s) values equals that pool's (H_t). For each of the
eight pools:
[
H_t=2501/6622,quad S_0=12/47,quad S_K=3/47,quad
S_W=94357/311234,quad h_t=\rho_t=1,
]
and (H_t+S_0+S_K+S_W=1). The two members of the corresponding source
pair each contribute (1/86) to this already aggregated (H_t); the
other 14 incidence weights sum to (2347/6622). Therefore these two
source incidences are not added a second time to (S_W): they are already
included in the pool's exact 16-incidence (H_t) ledger. This verifies
pool-level incidence accounting for these eight pools, not a universal
pool-capacity theorem for all other sources.

### 26.4 Corrected same-key receiver loads at 76 and 77

Each of the four source rows contributes (1/1763) to both receivers.
Therefore the correct total at each shared key is:
[
A_{R50}(t)=4/1763,
]
not the earlier two-source sample value (2/1763).

For both accepted receiver columns 76 and 77:
[
H=4963/17028,quad S_0=0,quad S_K=33/94,quad
S_W=286093/800316,
]
old (Delta=0), old incoming recovery-edge count (=0), and the
accepted source-3240 R52-long external upper is 0. The selected-slot
remainder after all four known source rows is:
\[
\frac{286093}{800316}-\frac4{1763}
=\boxed{\frac{271055}{763092}}>0.
\]
The full component remainder is separately
\[
1-\frac{4963}{17028}-\frac4{1763}
=\frac{11467}{16236}>0.
\]
No (S_0) or (S_K) is spent. Other unclassified external families remain
an explicit obligation.

### 26.5 Next 80+80 receiver families: local exact arithmetic, not yet CI accepted

The 80 keys in the source-3264/source-4806 exit set outside receivers 76/77
were independently enumerated from the original inverse-slot formulas.
Each has 36 formal slots; source 3264 and source 4806 each have exactly one
selected legal inverse slot in every such target. The source-3240/source-
4302 pair's other 80 targets are already among the accepted source-3240
82-column certificate and are hit by both rows.

For the 80 new source-3264/source-4806-only keys:
- old fixed-point recovery-edge count is 0 and old (Delta=0) at all 80;
- each source contributes (1/1763), so the known same-key R50 total is
  (2/1763);
- the minimum raw (S_W) is (3271/20210), attained by 8 of these 80;
- after the two known source increments, the minimum remaining selected
  slack is
  \[
  \frac{3271}{20210}-\frac2{1763}
  =\boxed{\frac{3097}{19270}}>0.
  \]
- the minimum occurs at roots 2 or 3; the retained C4 has zero core
  endpoints, so the R52 short-receiver geometry requiring exactly two
  core endpoints is false; the long even cycle has length 14 and the
  target root is core, so the R52 long theorem domain (ordinary target
  root and (e\ge30)) is false.

For the source-3240/source-4302 pair's other 80 accepted keys, the source-
3240 artifact already supplies their exact (H,S_0,S_K,S_W), old
(Delta=0), and R52 upper 0. Adding source 4302's distinct
(1/1763) contribution gives the same minimum remaining (S_W),
(3097/19270), on 8 of those 80.

Across the 162 known receiver keys, the minimum remaining (S_W) after
these four source rows' known increments is therefore (3097/19270),
attained by 16 columns (8 from each disjoint 80-key family). Receivers
76/77 have larger remaining slack (271055/763092).

These 80+80 capacity figures are exact local calculations from the sealed
inputs and original inverse formulas, but the newly committed backward
intersection CI has not yet certified this expanded 162-column ledger.
The R52 short/long domain exclusions above are not a bound for every
unclassified external operation family. Unknown-family upper bounds remain
OPEN; no universal zero-competition claim is made.

### 26.6 Stronger exact-reason negative controls and new CI

The original forward-sample verifier now checks both the list length and
the set cardinality of `all_external_exit_keys`; duplicate physical keys
cannot disappear inside a set comparison.

Its mutation harness now requires not only exit code exactly 1, but the
specific `CROSS_SOURCE_REJECT: <reason>` diagnostic and absence of
`Traceback`. It adds a fifth mutation that duplicates a real external exit
key. The four prior mutations remain.

New reverse-intersection files:
- `produce_r62_receiver_backward_intersection.py`: receiver-backward
  enumeration and exact pool/receiver ledger;
- `verify_r62_receiver_backward_intersection.py`: independent inverse
  enumeration, full 720-key intersection, forward replay, and pool H_t
  aggregation;
- `test_r62_receiver_backward_intersection.py`: missing-source,
  wrong-slot-direction and wrong-pool-mass mutations, each requiring an
  exact `BACKWARD_INTERSECTION_REJECT` reason and no traceback;
- `.github/workflows/narayanan-r62-receiver-backward-intersection.yml`:
  downloads fixed point, accepted R21 and prior forward-sample artifacts
  read-only, verifies all three member hashes, runs both backward and
  strengthened forward verifiers/controls, and uploads the new receipts.

Relevant commits:
- reverse producer `eef34c3075fb82dfe7341f5f827dc39770e38d80`;
- forward duplicate-key guard `2ebf9cff34baf611504707a2a845d299e3018e91`;
- missing-vs-duplicate exit diagnostic `3897c9a3b76e241994a2a0a7c37af4da79511fda`;
- forward exact-reason/fifth mutation harness
  `1cb9a1eaec83720f51517076d9fce8744b83e7af`;
- backward verifier `848f24f824300af3079083b307b9a665792b2a84`;
- receiver capacity fields `6c56716284b52ba86e031b10c6d5d51c087af473`;
- backward verifier fieldwise pool/column checks
  `d96b6d25334fc2b7be52e39889ada79fb130fa0e`;
- backward exact-reason negative controls
  `8a8ce96b6b67154137191afc589d46009f5fa725`;
- focused exact-SHA workflow
  `c8941770897162537f827d4f2e58239b98e4edba`.

Run 47921576486 / job 146985709573 is the exact-SHA backward-intersection
workflow for trigger/checkout SHA
`c8941770897162537f827d4f2e58239b98e4edba`. It was QUEUED at this
handoff update. No committed-script backward verifier, strengthened
forward negative-control, final output SHA or artifact success is claimed
until this run completes and its logs/artifact are inspected.

C5 §19 and source-3240 R21 §24 remain accepted and were not rerun. The
original 24-row forward sample's already accepted part was not recomputed;
only its artifact was downloaded and inspected, and its verifier/harness
were added to the new exact-SHA workflow solely for the requested stronger
duplicate-key/reason-specific acceptance. No old closure or fixed-point
generation was rerun. No other 695 zero-root sources were expanded. Lean
4.36.0 was not run. Main, CRIM, Draft PR #5, R63 and Claude issues remain
untouched.


### 26.7 General source-to-column feasibility criterion (proved, global inputs still OPEN)

Let (S) be any finite set of source rows, (T) the set of complete
directed physical receiver keys, (E_s\subseteq T) the distinct legal
external exits of source (s), (ell_s\ge0) its actual withdrawn mass,
and (c_t\ge0) the selected-slot capacity remaining at receiver (t)
after old (Delta), the certified R52 upper and all other already
classified loads.

If source mass may be routed flexibly over its legal exits, an allocation
(x_{s,t}\ge0), supported only on (t\in E_s), exists with
[
\sum_{t\in E_s}x_{s,t}=\ell_s,\\qquad
\sum_{s:t\in E_s}x_{s,t}\le c_t
]
if and only if every subset (U\subseteq S) satisfies the max-flow/min-cut
inequality
[
\boxed{\sum_{s\in U}\ell_s
\le \sum_{t\in N(U)}c_t},
\qquad N(U)=\bigcup_{s\in U}E_s.
]
This is the exact bipartite flow criterion; it is not permissible to test
each source against the full (c_t) independently.

For the fixed uniform row rule used in the current R50 sample,
(x_{s,t}=\ell_s/|E_s|), feasibility is equivalent to the explicit
whole-column inequalities
[
\boxed{\sum_{s:t\in E_s}\frac{\ell_s}{|E_s|}\le c_t
\quad\text{for every complete physical receiver key }t.}
]
The four-source sample realizes this rule: two 82-key exit sets, each
shared by two distinct source rows, intersect in two keys. The exact
column loads are (2/1763) on each of the 160 set-only keys and (4/1763
on the two intersection keys. The 8+8 minimum-slack keys in the two
set-only families both leave (3097/19270) after these known increments;
the intersection keys leave (271055/763092).

This lemma supplies the reusable aggregation/feasibility rule, but it does
not prove the 719-source theorem: the complete (E_s), actual (ell_s),
all same-key old/R52/other-family bounds (c_t), and every subset cut (or
the uniform per-column loads) still have to be certified for the remaining
sources and all their target keys.


### 26.8 Exact-SHA workflow retry after a member-hash pinning mistake

The first backward-intersection workflow, Run 47921576486 / job 146985709573,
checked out exact SHA `c8941770897162537f827d4f2e58239b98e4edba` but stopped
at the sealed-input download step. The fixed-point and R21 member SHA checks
passed. The cross-sample check incorrectly compared the JSON member against
the enclosing ZIP digest `75576e...` instead of the member digest
`e75286fe106c02ed0d1c7a21fbbbce376b55df9391f19a3c28a3bfc37fe38a26`.
No Python compile, backward producer/verifier, mutations or output artifact
ran in that attempt. This was a workflow input-hash pinning error, not a
mathematical or Python failure.

The workflow was corrected to pin the member SHA. The new exact-SHA run is
Run 47923459527 / job 146992442242, trigger/checkout SHA
`c9fd9956a1eda8ea0f563b3a86b65cfb88bad199`, currently QUEUED. Its next
steps must independently execute the full 720-key reverse intersection,
four-source forward replay, 128 pool-incidence checks, exact-reason negative
controls, the strengthened duplicate-exit forward control, final hashes and
artifact upload. No success is claimed yet.


## 27. Receiver-backward verifier witness-key direction and pool-schema fixes — 2026-12-08

### 27.1 Exact starting state

Before edits, branch `narayanan-01-20261201` was compared with requested
tip `1aa7aaf5bc68ee66e0da6135f730afd753a71291`; it was identical.
HANDOFF §26 was reread.

### 27.2 Confirmed first failure and narrow witness-key correction

Run 47923459527 / job 146992442242 checked out exact SHA
`c9fd9956a1eda8ea0f563b3a86b65cfb88bad199`. It passed:
- exact trigger/checkout SHA;
- all three sealed artifact member SHA checks;
- specialized Python compilation;
- reverse producer over all 720 sealed zero-root sources.

The independent verifier failed at line 96 with:
`KeyError: 'cycle_index'`.

Source inspection establishes the actual sides:
- `aw` is the independently reconstructed verifier witness, whose key is
  `odd_cycle_index` (from the independent R21 verifier's `emit`);
- `bw` is the producer certificate witness, whose key is
  `cycle_index` (from the original audit producer's `forward_channel`).

The mapping is explicitly `verifier_field -> producer_field`. The old code
looked up `aw[producer_field]` and `bw[verifier_field]`, reversing the
mapping. It now compares `aw[verifier_field]` against
`bw[producer_field]`, preserving strict key presence and equality. There
is no fallback for missing keys.

For `directed_even` only, if the raw arrays differ, each side is canonicalized
using the independent verifier's cycle-rotation-only `rot`. The canonical
sequences must agree. This accepts a different cyclic starting vertex but
never reverses the directed cycle. Root, root position, matching index,
borrowed pair, endpoint order, directed output, full source key and inverse
slot remain strict.

A local focused test confirmed:
- verifier-to-producer field mapping passes;
- same-orientation cyclic rotation passes;
- reversal is rejected.

This is a small mapping/rotation test, not a substitute for the full
workflow.

The correction is commit
`7cecc7ecb74c18d2588d0b3aa16a491a70acb502`.

### 27.3 Next exact-SHA run exposed a separate pool-record schema mismatch

To ensure the corrected code ran in the focused workflow, the workflow job
pins the verifier revision in environment metadata. Run
47927573655 / job 147006946643 checked out exact SHA
`99b68662a49ea28f007bcb1462d6240199f7678d`. It passed sealed downloads,
all SHA checks, compilation and the complete 720-source producer. It passed
the corrected forward-operation witness comparison and advanced to the
pool aggregate fieldwise comparison, where the first failure was:
`KeyError: 'source_ids'`.

This is a schema-name mismatch, not a missing incidence list:
- backward producer serializes the field as `incidence_source_ids`;
- independent verifier's computed record calls the same semantic field
  `source_ids`.

The verifier now has an explicit strict field map:
`incidence_source_ids -> source_ids`.
The mass field remains checked separately as
`sum_inverse_f_s -> sum_f_s`. Pool IDs, (H_t,S_0,S_K,S_W),
incidence counts, source identities and exact incidence mass remain
independently recomputed and compared. No pool record or assertion was
removed.

The narrow schema fix is commit
`89724ea7040a1c615da522ee9fee190f99fc00e8`.

### 27.4 Latest exact-SHA acceptance

The focused workflow push has created:
- Run 47927849747;
- job 147007913518;
- trigger/checkout SHA
  `89724ea7040a1c615da522ee9fee190f99fc00e8`;
- branch `narayanan-01-20261201`.

At this HANDOFF update the job is QUEUED. The next expected checks are
the full independent 720-key receiver intersection, exact four-source
forward replays, all 128 pool incidence records, backward three mutations,
strengthened forward five mutations, exact output SHA checks and artifact
upload. No success is claimed yet.

### 27.5 Scope and next mathematics

No 162-column expansion is accepted by this run; this workflow certifies
the 76/77 reverse intersection and the eight (P_s) pool incidence ledgers.
The 16 locally identified minimum-slack keys and all 162 receiver
capacity ledgers still require a separate independently generated and
verified artifact. Do not promote local arithmetic to CI acceptance.

The four-source reverse intersection and source-row increments remain the
current finite evidence:
- exact sealed zero-root source universe: 720;
- source IDs at each of receivers 76/77: 3240, 3264, 4302, 4806;
- each source row has (ell_s=2/43), 82 distinct external exits and
  per-exit contribution (1/1763);
- two source pairs have identical 82-key exit sets, with two shared keys
  between the pairs.

Unknown external operation families remain OPEN. The max-flow/min-cut
criterion in §26.7 is the reusable global feasibility condition, but no
global 719-source cut or per-column bound has been proved.

C5 §19 and source-3240 R21 §24 remain accepted and were not rerun. No old
closure or fixed-point generation was rerun. Lean 4.36.0 was not run.
Main, CRIM, Draft PR #5, R63 and Claude issues remain untouched.


### 27.6 Exact negative-control failure and correction

Run 47927849747 / job 147007913518 checked out exact SHA
`89724ea7040a1c615da522ee9fee190f99fc00e8`. It passed sealed downloads,
all member hashes, compilation, the full reverse producer, and the
independent verifier including all 720 source keys, both receiver
intersections and 128 pool-incidence records. It then failed during the
backward mutation harness on the wrong-slot-direction mutation.

The verifier correctly detected the mutation at the strict
`source/slot field mismatch` assertion, but the shared `reject` helper
attempted string concatenation with a tuple diagnostic:
`"BACKWARD_INTERSECTION_REJECT: " + msg`.
This raised a secondary `TypeError`, so the harness correctly rejected
the run because it did not receive the required specific verifier reason.
The underlying mutation was detected; the diagnostic wrapper was faulty.

The helper now formats tuple diagnostics as a stable string beginning
`BACKWARD_INTERSECTION_REJECT: source/slot field mismatch`, retaining the
remaining tuple detail with `repr`. No assertion or mutation was removed.
The fix is commit
`c10b1899262553acaa8cdd6829e73e16bce90ceb`.

The new exact-SHA run is:
- Run 47928176737;
- job 147009084387;
- trigger/checkout SHA
  `c10b1899262553acaa8cdd6829e73e16bce90ceb`;
- status QUEUED at this update.

The retry must still demonstrate all three backward mutations with their
specific rejection reasons and no traceback, then the strengthened five
forward mutations, final input/output hashes and artifact upload. The
previous run's successful producer and positive verifier do not substitute
for this retry's negative-control and artifact receipts.


## 28. Forward cross-source verifier tuple-diagnostic fix — 2026-12-08

### 28.1 Exact starting state and prior run receipts

Before edits, branch `narayanan-01-20261201` was compared with requested
tip `eee63f553e494c7317e517d63e7da4bfc6c9ed37`; it was identical.
HANDOFF §27 was reread.

Run 47928176737 / job 147009084387 checked out exact SHA
`c10b1899262553acaa8cdd6829e73e16bce90ceb`. It passed exact checkout,
the three sealed member SHA checks, Python compilation, the full 720-key
backward producer, the independent backward verifier, both receiver
intersections, the four-source set and all 128 pool-incidence records.
The three backward negative controls passed their specific rejection
checks.

The positive forward verifier also passed. The strengthened forward
negative-control step failed on its second mutation, wrong shared target.
The forward verifier correctly reached:
`reject(("shared target physical key mismatch", i))`
but its line-76 helper attempted
`"CROSS_SOURCE_REJECT: " + msg`, raising
`TypeError: can only concatenate str (not "tuple") to str`.
The mutation harness therefore correctly rejected the run: the intended
specific reason was not emitted, and a traceback occurred. The remaining
three forward mutations, final SHA and artifact upload were skipped.

### 28.2 Narrow forward reject() correction

All forward verifier `reject((...))` call sites were reread. They cover:
- source row profile;
- source metrics;
- forward edge uniqueness;
- pool/exits partition;
- scan summary;
- complete source key;
- P_s/edge counts;
- earlier-prefix no-hit condition;
- shared target physical key;
- shared R21 operation witness;
- old incoming edge;
- shared column ledger;
- aggregate incoming;
- S_W residual;
- component residual.

The five harness-expected reasons were checked against their exact
assertion sites:
1. missing exit -> `external exit key list length mismatch`;
2. wrong shared target -> `shared target physical key mismatch`;
3. undercounted flow -> `shared column aggregate incoming mismatch`;
4. wrong direction -> `shared R21 operation witness mismatch`;
5. duplicate exit -> `duplicate external exit physical key`.

The helper now formats tuple diagnostics safely:
```python
def reject(msg):
    if isinstance(msg, tuple) and msg and isinstance(msg[0], str):
        detail = msg[0] + (": " + repr(msg[1:]) if len(msg) > 1 else "")
    else:
        detail = str(msg)
    raise SystemExit("CROSS_SOURCE_REJECT: " + detail)
```
No assertion, mutation or expected rejection reason was removed. The
duplicate-key guard remains before list-length checking, so the duplicated
82nd key is specifically reported as a duplicate, while a genuinely
missing key is reported as a length mismatch. The harness still requires
exact exit code 1, the exact reason prefix and absence of `Traceback`.

Fix commit:
`95ff3c26f9660cdbaba5436e82958fbaf04a8e2f`.

### 28.3 New exact-SHA run

The normal focused workflow push triggered:
- Run 47931076746;
- job 147019342234;
- trigger SHA `95ff3c26f9660cdbaba5436e82958fbaf04a8e2f`;
- branch `narayanan-01-20261201`.

At this HANDOFF update the job is QUEUED. It must rerun the backward
producer/verifier, all three backward controls, the forward verifier and
all five exact-reason forward controls, followed by final input/output SHA
checks and artifact upload. No success is claimed yet.

### 28.4 Mathematical scope

The backward positive evidence remains the finite 720-source intersection
at receivers 76 and 77, with four selected source keys and 128 pool
incidence records. The forward positive evidence remains the two-source
collision sample and its two shared columns. The four-source intersection
and 162-column aggregate are not a global theorem. The 162-column ledger
has not yet received an independent artifact acceptance. No other 695
sources were scanned. C5, source 3240 and old closure were not rerun.
Lean 4.36.0 was not run. Main, CRIM, Draft PR #5, R63 and Claude issues
remain untouched.


## 29. First tight column in the 3264/4806 80-key family — 2026-12-08

### 29.1 Exact starting state and read-only issue audit

The handoff was reread through §28 before the new column work. Claude issues #47–#50 were read in full (including comments); all four remain OPEN with zero comments. No issue was replied to or closed.

The branch was read at the user-supplied starting tip `0f8f554fca846794a592bd727834329e15823d73`. The first small checkpoint was committed, read back, and then corrected after canonical physical-key tie-breaking was independently checked. Current checkpoint files are:
- `research/round62_cross_source_sample/FIRST_TIGHT_RECEIVER_CHECKPOINT.md`;
- `research/round62_cross_source_sample/FIRST_TIGHT_RECEIVER_CHECKPOINT.json`.

The final read-back values are the current ones; earlier intermediate checkpoint versions used a noncanonical raw-cycle tie-break and are superseded. The JSON's physical-key SHA is `cad980879c2ff05860bfc26b906dfb2593224602ac349ceae0fc2a0c6b96297a`.

### 29.2 Exact 80-column candidate family and deterministic minimum

Sources 3264 and 4806 each replay to 86 distinct physical outputs: 4 active-pool hits and 82 external exits. Their complete 82-key external exit sets agree. The other pair, 3240 and 4302, likewise has a common 82-key exit set. The two pair-sets intersect exactly at receivers 76 and 77, leaving 80 pair-exclusive receiver keys for 3264/4806.

For each of those 80 complete physical keys, all 36 formal inverse slots were reconstructed and each complete directed source key was compared with the full sealed 720-key zero-ordinary-root source universe. Exact local arithmetic gives minimum raw `S_W=3271/20210`, attained by 8 columns. The deterministic tie-break is lexicographic order of the canonical JSON serialization of the normalized physical key. The selected first key has root 3, retained C4 `(o0,o1,o2,o3)`, long C14 in canonical rotation
`(o10,1,2,o6,o9,4,5,6,o4,11,o7,o8,10,o5)`,
and matching `{(0,8),(7,9)}`.

Its inverse ledger has 36 formal slots, 22 endpoint-legal slots and 10 selected legal slots. The complete 720-key intersection of all 36 inverse slots is exactly source IDs 3264 and 4806. No other sealed source key matches any slot.

### 29.3 Exact selected-column accounting

`H=91/215`, `S0=21/94`, `SK=9/47`, `SW=3271/20210`, with exact identity
`H+S0+SK+SW=1`. The old fixed-point recovery ledger has `Delta=0` and zero old incoming recovery edges.

Both matching sources have `K=51/47`, `W=129/94`, `f_s=1/86`, four fully occupied `P_s` pools `{5,19,183,185}`, and `h_t=rho_t=1` on each of those four pool keys. Each source's actual withdrawal is `ell_s=2/43`, distributed over 82 distinct external exits, so its contribution to this receiver is exactly `1/1763`. The aggregate known increment is `2/1763`.

Source 3264's unique target hit uses root position 5, matching index 0, borrowed pair `(o6,o9)`, endpoint order 0 and directed output 0. Source 4806's unique target hit uses root position 8, matching index 0, the same borrowed pair, endpoint order 1 and directed output 1. Both full forward replays have 86 outputs, 86 distinct physical keys, 4 pool hits, 82 external exits and exactly one hit of this target. Their complete Q, matching, retained C4 and directed output witnesses are in the JSON receipt.

After these two known source rows, selected-slot remainder is
`3271/20210 - 2/1763 = 3097/19270`; component remainder is
`1 - 91/215 - 2/1763 = 118/205`. These are conditional remainders after the two named source rows only. Each source's total withdrawal is accounted for exactly once across its 82 exits; the 80 pair-exclusive keys plus the two shared keys 76/77 exhaust that same 82-key exit set. The contributions to 76/77 are already part of the four-source shared-column totals and are not additional source slack.

### 29.4 R52 scope and remaining unknown families

The retained C4 has zero core endpoints, not the two required by the R52 short-C4 rule. The target root is core vertex 3 and the long even cycle has length 14, so the R52 long rule's ordinary-root and `e>=30` hypotheses also fail. Neither R52 theorem supplies an upper bound here. The R52 upper is therefore `NOT_ESTABLISHED`, not zero. Unknown external operation families remain OPEN; `3097/19270` is not a final all-family capacity certificate.

### 29.5 Local mutation checks versus CI status

A local second-pass verifier recomputed the selected key, all 36 inverse slots, exact 720-key intersection, column identity, both forward replays and aggregate increment. Five mutated receipt probes were rejected with specific reasons and no traceback:
- wrong target: `physical receiver key mismatch`;
- missing slot: `inverse slot count mismatch`;
- wrong direction: `inverse slot identity/metric mismatch`;
- wrong source intersection: `sealed source intersection mismatch`;
- undercounted source increment: `known R50 increment mismatch`.

These are local checks, not a committed mutation harness and not an exact-SHA CI acceptance for the new 80-column scan. No CI PASS is claimed for the selected first-tight column.

The checkpoint push also triggered existing workflows because their branch/path filters are broad. Run 47946502654 (job 147073264016), `Narayanan R62 first cross-source capacity sample`, completed successfully on the checkpoint commit. It validates the earlier prefix through first collision 3264: 24 source IDs, 86 forward outputs, 4 pool hits, 82 exits, 2 shared receivers 76/77, 2,952 inverse slots, four actual-reason mutations and artifact 16117076105. It does NOT validate the new 80-key family or this selected tight column.

Run 47946502577 (job 147073264960), the existing receiver-backward-intersection workflow, was automatically triggered and has now completed successfully. It checked all 720 sealed zero-root sources; receivers 76/77; 36 formal slots and 14 selected legal slots per receiver; matching source IDs 3240, 3264, 4302, 4806; eight pools and 128 pool-incidence records; and aggregate incoming 4/1763 per shared receiver. Its three backward mutations and five forward mutations all returned exit code 1 with their specific reasons and no traceback. Artifact 16115884413 was downloaded and independently checked: ZIP size 3,796 bytes, ZIP SHA-256 f9dfee220e76d00ead3331bff08c2f5c265d3853200d22e4647e32429d309b14; the receiver JSON member SHA-256 is 75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d. Its 76/77 and pool-incidence work is not evidence for the new 80-column scan. These broad-trigger runs were not deliberately launched as a request to redo old closures. No Lean 4.36.0 run was performed.

No C5, 3240-source closure, old full closure, 695-source scan, R61, main, CRIM, Draft PR #5 or R63 work was intentionally started. The arbitrary-`n` conjecture remains OPEN.


## 30. Independent 80-column first-tight receiver acceptance and R25 exclusion — 2026-12-08

### 30.1 Starting tip and scope

The requested starting state was b57f85195522b908ad74d1f4d3ab7e833d158153; §29 and
research/round62_cross_source_sample/FIRST_TIGHT_RECEIVER_CHECKPOINT.json
were reread. The canonical root-3 physical key SHA is
cad980879c2ff05860bfc26b906dfb2593224602ac349ceae0fc2a0c6b96297a.
The superseded root-2/20-slot intermediate is not used.

Only branch narayanan-01-20261201 was modified. No main, CRIM, Draft PR #5,
R63, Claude issue reply or issue closure was performed. The new verifier does
not import any project producer or audited module.

### 30.2 Independent verifier and exact 80-column selection

New files:
- research/round62_first_tight_column/verify_first_tight_column.py;
- research/round62_first_tight_column/test_first_tight_column.py;
- .github/workflows/narayanan-r62-first-tight-column.yml.

The standalone verifier independently implements physical-key normalization,
directed forward operations, the 36 inverse-slot enumeration, exact rational
K/W/beta/H/S0/SK/SW accounting, and complete source-key normalization. It
checks the raw SHA-256 of all four sealed inputs before parsing them:
- fixed point 21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78;
- accepted R21 projection 774838b5e4188104cedfb20aa2dd0b99f8b64c35ca086f5db2ac2e4e99f231e6;
- accepted R21 repair 73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02;
- accepted 76/77 backward receipt 75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d.

The verifier regenerates all 86 outputs for each of sources 3264, 4806,
3240 and 4302, checks 86 distinct physical keys, four active-pool hits and
82 external exits per source, verifies both within-pair 82-key exit-set
identities, and independently identifies the two cross-pair shared physical
keys as receivers 76 and 77. Removing exactly those two shared keys leaves
the 80 unique columns in each pair family.

For every one of the 80 source-3264/4806 columns it recomputes all 36 formal
inverse slots and the exact column decomposition. It selects the minimum
raw S_W, then breaks the eight-way tie by lexicographic order of canonical
JSON serialization of the normalized physical key. The independently
selected key is the required root-3 key SHA
cad980879c2ff05860bfc26b906dfb2593224602ac349ceae0fc2a0c6b96297a.
Its exact counts are 36 formal slots, 22 endpoint-legal slots and 10
selected legal slots. Its full 720-key source intersection is exactly
3264 and 4806.

The exact selected-column ledger is
H=91/215, S0=21/94, SK=9/47, SW=3271/20210, with exact sum 1.
Old Delta=0 and old incoming edge count 0. Sources 3264 and 4806 each
have K=51/47, W=129/94, f_s=1/86, source loss 2/43, and 82
distinct external exits. Their per-exit contribution is 1/1763, giving
the exact combined known increment 2/1763. Conditional selected-slot
remainder is 3097/19270; conditional component remainder is 118/205.
The 80-column report includes each full physical key, each column's exact
H/S0/SK/SW, selected-slot count and 720-source intersection, as well as
all 36 complete directed inverse source keys and metrics for the selected
column.

### 30.3 Exact-SHA CI acceptance and five real mutations

The first three attempts exposed verifier/certificate contract mismatches,
not mathematical counterexamples: tie-break wording, exact zero serialization
(0/1), and an operation-root field absent from the stored witness schema.
Each was corrected without deleting an assertion or weakening direction
checks. The accepted exact-SHA run is:

- Run 47951118134;
- job 147089160198;
- trigger and checkout SHA
  ca1869c284852e4c4015eeaa6dbc22d41d7f39d1;
- Python 3.12.16;
- job conclusion SUCCESS.

The workflow verifies checkout SHA at both start and end. It downloads the
four sealed inputs read-only, verifies each member SHA, runs the independent
80-column verifier, runs the positive certificate and all five mutations
through that same verifier entrypoint, hashes all inputs/scripts/outputs,
and uploads the receipts.

The five mutations all exited exactly 1 with their specific reason and no
traceback:
1. wrong physical key — selected physical key mismatch;
2. missing inverse slot — inverse slot count mismatch;
3. wrong inverse direction — inverse slot identity mismatch;
4. wrong source intersection — sealed source intersection mismatch;
5. undercounted source increment — known R50 increment mismatch.

The positive certificate exited 0. All five mutations were actual edits to
the committed certificate JSON, not constant-arithmetic probes.

Artifact 16119710860:
- ZIP size 8,420 bytes;
- ZIP SHA-256
  4c8ba8ad0704bb77c820e5350db81d4a13b3eec1988d3e9ac8e11996b903955a;
- independent report 65,713 bytes, SHA-256
  d90ddaf63d94614b501d9e282f44808ae46bf61179a1be0e9f57a024d0258e87;
- negative-controls receipt SHA-256
  90230a2d32fd8a3be7d639c0b378ce8b4550d57170faae2b6b69d126a1cf4af7;
- run manifest SHA-256
  8d936240b596c64fb0fde738f3515792325621f94865b325eb111bd8329b7615.

The artifact was downloaded and its ZIP digest independently recomputed.
The report was read back: 80 candidate columns, eight minimum columns,
36 selected-key inverse slots, exact 22/10 legality counts, both source
forward witnesses and the exact conditional capacity figures.

The earlier broad-trigger runs 47946502654 and 47946502577 are not evidence
for this 80-column certificate. Other historical workflows were automatically
queued by broad repository path filters during the pushes; they were not
manually rerun and are not used as acceptance. No C5, old closure, R61,
695-source scan or Lean run was part of this workflow.

### 30.4 Eight remaining selected inverse sources: exact R25 exclusion

A second independent local checker was added:
- research/round62_r25_exclusion/verify_first_tight_r25_exclusion.py;
- research/round62_r25_exclusion/FIRST_TIGHT_R25_EXCLUSION.json.

It pins the fixed-point SHA and the accepted independent 80-column report SHA.
It independently reconstructs all 19 positive R25 root/deletion-matching
signatures from the six original supports and their positive root weights,
then verifies exact equality with the fixed point's stored 19-signature table.
It also constructs a unique complete physical source-key map for all 5,760
internal source rows.

Among the selected receiver's ten legal selected inverse slots:
- exactly two complete source keys match the internal 5,760-row map:
  3264 and 4806;
- the other eight complete directed source keys are absent from that
  internal component;
- for each of those eight keys, every Q-root and every deleted matching pair
  was tested against all 19 positive R25 signatures; there are zero hits.

Thus each of those eight keys has empty R25 positive-pool set P_s and
exactly zero withdrawal under the R25 pool-withdrawal mechanism. This is a
selector-derived zero, not an assumption that an unknown external source
has zero loss. The two matched sources retain their already checked
2/43 withdrawals and 1/1763 contribution each.

This closes the R25-withdrawal obligation for all ten selected legal inverse
sources of this receiver. It does not establish that the eight unmatched
keys are globally nonexistent, and it does not bound other external
operation families or R52 competition. R52 short-C4 geometry still has zero
core C4 endpoints instead of two; R52 long still has a core target root and
e=14 instead of an ordinary root with e>=30. Therefore the R52 upper
remains NOT_ESTABLISHED, not zero.

The R25 exclusion checker was run locally against the pinned fixed point and
accepted independent report; it was not run in GitHub Actions. Its JSON
preserves all eight complete source keys and the two matched keys. Do not
describe this secondary exclusion as CI-certified.

### 30.5 Reusable capacity criterion and remaining open obligation

For any complete physical receiver key t, let c_t be its selected-slot
capacity after old Delta, any genuinely proved R52 upper and all other
already classified same-key loads. For a source row s, let E_s be its
distinct legal external exit set and ell_s its actual R25 withdrawal.
Under the uniform R50 redistribution rule, the required whole-column
inequality is
sum_{s:t in E_s} ell_s/|E_s| <= c_t.
A source cannot spend its full ell_s independently against every target:
its one source withdrawal is shared across its entire distinct exit set.
For flexible nonuniform routing, the reusable exact feasibility condition
is the bipartite max-flow/min-cut inequality for every source subset U:
sum_{s in U} ell_s <= sum_{t in N(U)} c_t.

For this first tight column, the two known sources contribute 2/1763;
the eight other selected legal inverse sources have zero R25 withdrawal.
The unresolved obligation is now sharply delimited: identify and bound
same-key contributions from operation families not represented by these
selected R21 inverse sources, especially the R52 families whose two known
lemmas do not apply here. The conditional remainders 3097/19270 and
118/205 must not be promoted to final all-family capacity.

No Lean 4.36.0 run was performed. The arbitrary-n conjecture remains OPEN.


## 31. Expand the two source-pair families to the 16 minimum-S_W columns — 2026-12-08

### 31.1 Scope and pinned inputs

After §30's exact-SHA acceptance for the first selected column, a local
reproducible expansion was run with:
- fixed point SHA-256
  21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78;
- accepted first-tight independent report SHA-256
  d90ddaf63d94614b501d9e282f44808ae46bf61179a1be0e9f57a024d0258e87;
- accepted R21 repair SHA-256
  73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02;
- accepted 76/77 backward receipt SHA-256
  75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d.

New reproducibility files:
- research/round62_tight16_expansion/verify_tight16.py;
- research/round62_tight16_expansion/README.md.

The expansion reuses only the independently authored primitives in
research/round62_first_tight_column/verify_first_tight_column.py. It imports
no production or audited producer module. It verifies the accepted first
family's 80 complete keys from the independent report and the second
family's 80 keys from the accepted 82-column R21 repair artifact after
removing the two shared receivers 76/77. For all 80 second-family keys it
recomputes H/S0/SK/SW from the 36 stored inverse-slot records and checks
the exact conservation identity.

### 31.2 Sixteen tight keys and exact per-column accounting

The source-3264/4806 family has 80 unique receiver keys and exactly eight
minimum-S_W keys. The source-3240/4302 family also has 80 unique receiver
keys and exactly eight minimum-S_W keys. The two families share exactly
receivers 76 and 77; after removing them, the 16 minimum physical keys are
all distinct.

All 16 attain S_W=3271/20210. Each has:
- 36 formal inverse slots;
- 22 endpoint-legal slots;
- 10 selected legal slots;
- H=91/215;
- old Delta=0 and old incoming recovery-edge count 0;
- known R50 same-key increment 2/1763;
- conditional selected-slot remainder 3097/19270;
- conditional component remainder 118/205.

S0 and SK split between the root-2 and root-3 columns, while H and S_W
are common across all 16. Every target retains an all-ordinary C4 and a
directed C14; its root is core. The R52 short-C4 condition requiring two
core C4 endpoints and the R52 long condition requiring an ordinary target
root with e>=30 both fail. The R52 upper remains NOT_ESTABLISHED.

### 31.3 Selected inverse-source and R25 classification across all 16

For each of the 16 columns, the independently enumerated 36 slots contain
10 selected legal inverse sources:
- first family: exactly the two internal source rows 3264 and 4806;
- second family: exactly the two internal source rows 3240 and 4302;
- the other eight selected legal inverse keys per column are absent from
  the complete 5,760-row internal source-key map.

The 19 positive R25 root/deletion-matching signatures were independently
reconstructed and compared exactly with the fixed-point signature table.
For every one of those eight unmatched short inverse keys per column, all
Q roots and all deleted matching pairs were tested against all 19 signatures.
There were zero positive R25 routes. Thus their R25 P_s is empty and their
R25 withdrawal is exactly zero. This is not an assumption that unknown
external rows have zero loss; it is a selector-derived exclusion.

Each corresponding known long source has K=51/47, W=129/94, f_s=1/86,
loss 2/43 and 82 distinct external exits. Each contributes 1/1763 to
each of its own 82 exits. The two-source same-key increment is exactly
2/1763 for each of the 16 keys.

The full 16-column report, including all 36 complete directed inverse source
keys per column and all eight short-source exclusion witnesses per column,
was generated locally by verify_tight16.py. The report output was not
committed as a large generated blob; the pinned script and input hashes
reproduce it. This 16-column expansion is LOCAL evidence, not an exact-SHA
GitHub Actions acceptance. Only the first root-3 column has the dedicated
CI acceptance in §30.

### 31.4 Remaining open obligation

The 16-column R25 source accounting is exact: the only positive R25
withdrawal contributors among the ten selected legal inverse sources are
the two corresponding known source rows. The other eight selected short
inverse sources have no positive R25 signature and hence no R25 withdrawal.

This does not close all external competition. R52's two known lemmas do not
apply to these target geometries, and their failure is not an upper bound
of zero. Any remaining operation families must be bounded by complete
same-key contributions. Under uniform R50 redistribution, the required
column test is the sum over all sources s with t in E_s of ell_s/|E_s|
against the actual residual capacity c_t. For flexible routing, the exact
condition is the max-flow/min-cut inequality for every source subset U:
sum over s in U of ell_s is at most the sum of c_t over t in N(U).
Do not independently charge a source's full withdrawal to each of its
82 exits.

No Lean 4.36.0 run was performed. No C5, old closure, R61, 695-source scan,
main, CRIM, Draft PR #5, R63 or Claude issue activity was performed.
The arbitrary-n conjecture remains OPEN.


## 32. R49/R50 T10 pool capacity versus ordinary receiver resources — 2026-12-08

### 32.1 Original definitions settle the 15/47 question

The original definitions were read, not inferred from field names:
- research/NARAYANAN_01_ROUND49.md, blob
  dee1b5068281992563b43b8ccf69fc18f84d2279, §3;
- research/NARAYANAN_01_ROUND50.md, blob
  8b0b5c50e635966bdbd9cd9d5358545004218887, §2.

R49 §3 says each new directed C5 source assigns its stated root weight to
each corresponding active group pool; the two directed sources aggregate to
h=1 at each T10 pool. R50 §2 defines the active-pool budget separately:
H_t*(1-rho_t)+h_t <= 1. It then defines ordinary receiving columns by
h_t=0, with Delta_t <= 1-H_t under the complete old load. Crucially,
the actual old-row exit set A_s must be disjoint from every active pool with
h_t>0. These are separate physical target roles, not two names for one
column budget.

### 32.2 Sealed seed pool and full physical-key partition

The original four-pool seed artifact was downloaded and checked:
- run 47837962029, artifact 16067539759;
- ZIP SHA-256
  53c92db12d0ced377097ab359fb1ee6dc199dbd1cb2e3621f51a848b1a271de2;
- member r62-internal-source-batch.json SHA-256
  4bf5f6ddfd463889bcf497c59c954aefd2dc8cf710accd77b93b20a1ba684f40.

Its first §9.3 seed pool matches fixed-point pool_id 120 by the complete
physical key. The fixed-point member is pinned to SHA-256
21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78.
For pool_id 120:
- H_t = 2501/6622;
- S0 = 12/47;
- SK = 3/47;
- SW = 94357/311234;
- the two actual opposite directed R25 rows each carry root weight 1/2;
- both generated full physical target keys equal this pool key;
- h_t = 1, rho_t = 1, post-withdrawal load = 1;
- the R50 active-pool capacity is 1, with exact margin 0.

The 32/47 = 1-S0-SK diagnostic and 15/47 difference are arithmetically
correct, but applying that R21 ordinary-receiver headroom to an active
T10 pool is a cross-role comparison, not a valid overload test. S0/SK are
part of the inverse-slot decomposition of the pool's unused complement;
the pool's old H is withdrawn under rho=1 and its R25 h=1 then occupies
the unit pool budget. The ordinary receiver keys are a disjoint target set.

### 32.3 Full sealed-set audit and real mutation acceptance

New independent audit files:
- research/round62_pool_budget_audit/audit_t10_pool_budget.py;
- research/round62_pool_budget_audit/README.md;
- .github/workflows/narayanan-r62-pool-budget-audit.yml.

The verifier imports no fixed-point or R21 producer/auditor module. It
independently reconstructs the 19 positive R25 root/deletion-matching
signatures and each pool's 36 inverse slots, recomputes H/S0/SK/SW, checks
both directed R25 target identities and exact h/rho/post values, and checks
the full physical-key partition.

The pinned audit found:
- 1,440 active T10 pool keys, all with the same exact ledger profile
  H=2501/6622, S0=12/47, SK=3/47, SW=94357/311234, h=1, rho=1,
  post-withdrawal=1;
- 21,600 ordinary receiver keys;
- pool/ordinary-receiver physical-key intersection exactly 0;
- all 46,080 actual recovery edges land in the ordinary receiver set and
  none lands in an active pool;
- every ordinary receiver satisfies its recorded H+Delta<=1 and the
  stricter R21 Delta<=SW gate;
- one seed pool (pool_id 120) reaches all 1,440 pools and all 5,760
  component source rows through the sealed pool/source incidence relation.

Five actual mutations were sent through the same audit functions and
rejected with exit code 1 and no traceback:
1. remove one R25 direction — R25 direction count mismatch;
2. change the pool root — pool root/deletion signature absent;
3. reverse one directed R25 cycle — R25 opposite direction mismatch;
4. remove one actual recovery edge — actual recovery edge count mismatch;
5. insert a pool key into the ordinary receiver set —
   pool/ordinary-receiver physical-key overlap.

Exact-SHA CI:
- run 47959002480, job 147116177736;
- trigger and checkout SHA
  96eee4823c0d3fc4a1c944ab744aed4f94ddd2de;
- Python 3.12.16;
- all steps SUCCESS, including start/end checkout verification, both
  sealed-member SHA checks, independent audit, all five mutations and upload.

Artifact 16122187608:
- ZIP size 63,758 bytes;
- ZIP SHA-256
  1630b5ddc8b24bd92378cf65725789e849a66cc65fcb8c84a888810adea6f589;
- report member SHA-256
  aa2db9d8651bf009cc23e6f1078ab1147779818d4115ce6c2760875378bec431;
- manifest member SHA-256
  8892058791258f67d1b0e4876cb89fa8714016e9c2de1e97d1718ec21419d67c.

The ZIP was downloaded and its digest independently recomputed. The 1,440
per-pool ledger records were read back. The audit does not alter or replace
either sealed input.

### 32.4 Keep the 1440/43 global gap separate

The same sealed fixed-point artifact still has 720 zero-ordinary-root long
source rows and total unrecovered mass 1440/43. They have no actual recovery
edges in the sealed result. This is still OPEN. It is not the four-pool seed
subset's earlier partial loss, nor the 44-row/one-source local R21
redistribution arithmetic, nor the later 16-column conditional capacity
ledger. No amount in those partial ledgers is a restoration certificate
for the 720-row 1440/43 gap.

### 32.5 Issue-status ledger after #51–54 source review

The latest Claude issues #51–54 and related #47–50 were read in full;
all have zero GitHub comments. Current status is:

- #54.1: OPEN pending the #55 interval-premise gate. The formula
  `H(1-rho)+h=min(1,H+h)` is an identity only after `0<H<=1` and
  `0<=h<=1` are established; the earlier `post>1` rejection alone was
  tautological and did not check those hypotheses. The first-seed T10 pool
  has `h=rho=1`, exactly at the boundary.
- #54.2: OPEN. The 720 zero-root long rows still have 1440/43 unrecovered.
  The old §9 “closure” wording needs a local correction and the single-seed
  reachability result above must be distinguished from full restoration.
- #54.3: OPEN pending an in-place withdrawal marker at the original §13.4
  text and a corrected §14 classification.
- #54.4: OPEN pending correction of the §17.4 producer/artifact chronology.
- #54.5: OPEN. R50 incoming operation families beyond the verified R21
  subset still need a source-domain argument; K=45/47 forms cannot be
  silently excluded.
- #54.6: OPEN pending an in-place correction of §25.6 and a bound for the
  remaining 76/77 inverse-source families.
- #54.7: OPEN pending exact run/head/status repairs for the cited historical
  entries.
- #54.8: OPEN pending the requested equation-format cleanup.
- #52.1: The pool audit's original five data mutations cover only its
  original data-acceptance checks. The new sixth `h=2` mutation exercises
  the explicit R50 interval gate, but does not validate the old producer's
  tautological negative-control booleans.
- #52.2: OPEN. Source loss recomputation and receiver-accepted restoration
  must be distinguished from the arithmetic identity ell/|A_s| times |A_s|.
- #52.3: OPEN. The 39-row zero-root exhaustive table, its 19 authorized
  signatures and the additional authorization/output mutations still need
  independent derivation and same-entrypoint rejection tests.
- #53.1: OPEN. Ordinary-root e<30 must remain NOT_ESTABLISHED, never be
  assigned an unsupported zero upper.
- #53.2: OPEN. External competition must be bounded by S_W-inc (with any
  proved upper subtracted), not the larger full-component margin.
- #53.3: OPEN. The hardcoded RESTORED status needs a conditional status.
- #53.4: OPEN. Rotation witnesses and the currently unreachable
  beyond-rotation check need correction.
- #53.5: OPEN. Add real missing-R52-candidate and false-zero-upper mutations.
- #53.6: OPEN. Keep the cross-source 2/1763 two-source contribution distinct
  from the 4/1763 four-source aggregate at receivers 76/77.
- #53.7: OPEN. The backward verifier still needs to derive its source
  intersection and counts rather than treating expected constants as the
  derivation.
- #51.1: OPEN. The root10 notation_lint false positive still needs a
  same-checker, zero-unresolved acceptance.
- #51.2–3: OPEN. The unused backward-verifier pin and missing dependency
  paths need exact blob verification and trigger coverage.
- #51.4: OPEN. The old fixed-point workflow still prints PASS without
  gating the OPEN 1440/43 status; this new pool audit does not retroactively
  repair that workflow.
- #51.5: OPEN. Existing R21/C5 test harnesses still need explicit rejection
  prefixes/reasons and a no-Traceback requirement.
- #51.6: OPEN. Historical HANDOFF run-state references need exact final
  conclusions and head SHAs.

No Lean 4.36.0 run was performed in this audit. The arbitrary-n conjecture
remains OPEN. No main, CRIM, Draft PR #5, R63, or Claude issue mutation was
performed.




- #55.1: The R50 interval-premise gate is implemented and exact-SHA CI
  passed on `941c2f70704d7beb53da29c431b94f79d2dd524b` (Run
  `48047583663`, job `147412626599`). The same capacity helper rejected
  `h=2` with exact reason `R50 pool h out of range`, exit code 1 and no
  traceback. This closes only the interval-premise checker defect, not
  #55.2–#55.4 or the full pool-capacity proof.
- #55.2: OPEN. The 21,600 ordinary receiver columns still need all 36 inverse
  slots independently recomputed and their `Delta_t` rebuilt from actual
  recovery edges, not read from stored fields.
- #55.3: OPEN. Independently recompute every source withdrawal, every actual
  recovery-edge weight and row sum; the 720-row `1440/43` unrecovered mass
  remains OPEN.
- #55.4: OPEN. The pool/source incidence relation must be checked against
  qualified inverse slots and exact `f_st=beta/W_s` weights.
- #56.1: OPEN. The R25 exclusion and tight16 expansion are local calculation
  evidence only; they have no exact-SHA CI workflow at this checkpoint.
- #56.2: The narrow root-token lint repair and its successful main CI are
  recorded in §34.5. That result applies to its exact SHA only.
- #56.3: OPEN. Mark §29.5 superseded in place by §30.3 and align its old
  mutation-reason wording with the accepted verifier.
- #56.4: OPEN. Add the structural explanation for the eight R25-excluded
  short inverse sources to §30.4, including the root-on-Q and deleted-pair
  route definition.

## 33. Session handoff: T10 pool-budget audit, first-tight column and remaining R62 obligations — 2026-12-08

### 33.1 Exact branch state and scope of this handoff

At the start of this handoff update, the actual branch tip was
`bb47a32b5f4e5a4095076e576ccf993065f43464`, not the older session tip
`79ff10e837019aeaefd7d9671adcd0e3a9d07cc7`. The branch history between
those tips was read. This update appends this section only; §32 and all
earlier sections are retained.

The user-requested starting tip `79ff10e837019aeaefd7d9671adcd0e3a9d07cc7`
contains the first-tight 16-column local expansion. Subsequent commits added
the T10 pool-budget audit, its exact-SHA workflow and the §32 status ledger.
The latest tip's own commit `bb47a32b5f4e5a4095076e576ccf993065f43464`
also marks §9.5 generator-mutation claims withdrawn, marks §13.4 withdrawn,
corrects the post-seal C5 producer chronology, and marks the old §25.6
two-source margin as superseded by §26.4.

Only `narayanan-01-20261201` is in scope. No main, CRIM, Draft PR #5,
R63, email, or Claude issue reply/closure was performed. Claude issues
#47–#54 were read-only; the issue-status details remain in §32.5.

### 33.2 First-tight receiver work retained from the previous checkpoint

The canonical root-3 first-tight receiver remains the sole accepted
single-column certificate:
- physical-key SHA-256
  `cad980879c2ff05860bfc26b906dfb2593224602ac349ceae0fc2a0c6b96297a`;
- 36 formal inverse slots, 22 endpoint-legal, 10 selected legal;
- full sealed 720-key source intersection exactly 3264 and 4806;
- actual source withdrawals `2/43) each, distributed over 82 distinct
  external exits, hence `1/1763` per source at this receiver and
  `2/1763` combined;
- conditional selected-slot remainder `3097/19270`;
- conditional component remainder `118/205`.

Its dedicated exact-SHA CI is Run `47951118134`, job `147089160198`,
trigger/checkout SHA
`ca1869c284852e4c4015eeaa6dbc22d41d7f39d1`, Python 3.12.16, SUCCESS.
The positive certificate and five real data mutations ran through the same
independent verifier; all five mutations exited 1 with their specified
reasons and no traceback. Artifact `16119710860` was downloaded and its
ZIP digest independently checked. This is the first-tight-column
specialized CI, not a proof of all external competition.

The 16 minimum-`S_W` columns (eight from each source-pair family
3264/4806 and 3240/4302) were expanded locally. They are not an exact-SHA
CI acceptance. The eight non-component selected short inverse sources per
column were locally checked against all 19 positive R25 signatures and
had no positive R25 route. That closes only their R25 pool-withdrawal
obligation, not other external operation families.

### 33.3 T10 pool budget: actual definition and exact-SHA audit

The §54.1 question is resolved for the audited T10 component by the original
R49/R50 resource definitions and a complete physical-key partition; it is
not a mathematical counterexample.

For an active T10 pool, the original pool rule is
`rho_t=max(0,H_t+h_t-1)/H_t`, so
`H_t(1-rho_t)+h_t=min(1,H_t+h_t)<=1`.
For an ordinary receiver column, the separate ledger is checked against
its own `H_t+Delta_t<=1` and the stricter R21 external increment gate
`Delta_t<=S_W`. These are distinct target roles. The diagnostic
`1-S0-SK=32/47` and difference `15/47` are arithmetically correct,
but applying that ordinary-receiver headroom as an active-pool cap is
not licensed by the original definitions.

The sealed four-pool seed profile and the generated reachable component
give:
- 1,440 active T10 pool physical keys, each with
  `H=2501/6622`, `S0=12/47`, `SK=3/47`,
  `S_W=94357/311234`, `h=1`, `rho=1`,
  and post-withdrawal load exactly 1;
- both opposite R25 directions have weight `1/2` and regenerate the
  same complete physical pool key, so `h=1) is derived from the two
  actual directed witnesses, not from a label-only counter;
- 21,600 ordinary receiver physical keys;
- pool/ordinary-receiver key intersection exactly empty;
- all 46,080 actual recovery edges land in the ordinary receiver set,
  with none landing in an active pool;
- every ordinary receiver in this generated component passes its
  recorded component-load check and the R21 `Delta<=S_W` gate.

The dedicated audit is committed in the sequence:
- `da7578766904830e1d131ea319a829b482ffd948`: independent pool/receiver
  budget audit;
- `c8aaea4001b007585ecf88616f95b15da1b9f995`: matching normalization;
- `96eee4823c0d3fc4a1c944ab744aed4f94ddd2de`: exact-SHA workflow;
- `e655b3070b451b75e1f313a2955bf4d75cb76c31`: §32 budget distinction;
- `5dc6d5f66faf33065affee59592576e214feb42f`: audit and issue-status
  receipt;
- `b3071f2b02dbb6568e2fc8e89c094f588ba7be80`: one-seed reachability;
- `bb47a32b5f4e5a4095076e576ccf993065f43464`: withdrawal markers and
  superseded-margin corrections.

Dedicated pool-budget CI: Run `47959002480`, job `147116177736`,
trigger/checkout SHA
`96eee4823c0d3fc4a1c944ab744aed4f94ddd2de`, Python 3.12.16,
SUCCESS. It checked the sealed member hashes, independently reconstructed
the 19 positive R25 signatures and all 1,440 pool ledgers, checked the
full-key disjointness and 46,080 recovery-edge destinations, and ran five
actual data mutations through the same acceptance functions. All five
returned exit code 1 with the required specific reason and no traceback.
Artifact `16122187608` was downloaded and its ZIP digest independently
recomputed. This is the T10 pool-budget audit CI; it is separate from the
first-tight-column CI in §30 and does not certify the 16-column expansion
or arbitrary-n theorem.

### 33.4 Failures, superseded evidence and still-open global gaps

The earlier root-3 first-tight verifier attempts had three genuine
certificate/verifier contract failures before the accepted Run 47951118134:
tie-break wording mismatch, zero rational serialization mismatch
(`0/1`), and a forward-witness field absent from the stored schema.
Those were corrected without removing the intended direction or identity
checks. The accepted run above supersedes those failed attempts.

The original fixed-point generator's four stored negative-control booleans
were not genuine generator-source mutation evidence. The latest commit
`bb47a32` explicitly withdraws the old §9.5 claim. The five mutations in
the later pool-budget audit validate its data-acceptance functions; they do
not mutation-test the original generator source. Generator-source mutation
coverage remains OPEN.

The following are not closed:
- The 720 zero-ordinary-root long source rows still have total source loss
  `1440/43` with no actual recovery edges in the sealed fixed-point result.
  This is a distinct OPEN mass gap, not the four-pool seed subset's earlier
  partial loss and not the 16-column conditional increment.
- The historical global external-source scan and row-level source/receiver
  mapping are not reconstructed by the 1,440-pool reachable component.
  Historical aggregate counts such as 103,680 inverse incidences,
  92,160 recovery edges and 11,520 external source rows must not be
  silently reconciled by subtracting the new component counts; the units
  differ and the row-level mapping remains unavailable.
- The first-tight column and 16-column expansion still do not bound all
  external operation families. In particular R52's short-C4 and long
  `e>=30` lemmas do not apply to the root-3 C4-all-ordinary/C14 geometry;
  `NOT_ESTABLISHED` is not zero.
- The 16-column report is local evidence. Only the first-tight column and
  the T10 pool-budget audit have their own dedicated successful exact-SHA
  CI runs.
- Issues #51–#54 retain the individual OPEN items recorded in §32.5.
  In particular #52.2, #52.3, #53.1–#53.7, #54.2–#54.8 and #51's
  remaining CI/documentation items must not be treated as resolved by the
  pool-budget audit.
- No Lean 4.36.0 run is claimed by this session or by the pool-budget
  audit. The arbitrary-n conjecture remains OPEN.

### 33.5 First next step

The first next task is #54.2, not another capacity sweep: preserve the
withdrawal marker now present in §9.5, and finish the source-level accounting
for the 720 zero-ordinary-root long rows. Recover or reconstruct a
reproducible row-level ledger containing each complete directed source key,
its `P_s`, actual loss, candidate versus actual recovery targets, and
the exact reason no actual recovery edge is generated. Keep the full
`1440/43` explicitly OPEN unless a real receiver-accepted routing proof
is supplied. Do not infer restoration from `ell/|A_s|` arithmetic or
from reachability of the 1,440-pool component.

Only after that source-level OPEN gap is documented should the work return
to the remaining same-key external families for the 16 tight columns and
the general upper-bound obligation. Do not scan 695 sources, rerun sealed
C5/3240 closures, or upgrade the local 16-column report to CI evidence
without a new exact-SHA run. No Lean run was performed.


## 34. #53: exact receiver accounting at shared ordinary-root C14 columns 76 and 77 — 2026-12-08

### 34.1 Starting point and pinned evidence

This section preserves §§32–33 and starts from the actual branch state after the earlier handoff commit. The pinned receiver receipt is artifact `16115884413`, ZIP SHA-256 `f9dfee220e76d00ead3331bff08c2f5c265d3853200d22e4647e32429d309b14`; its `receiver-backward-intersection.json` member is 16,880 bytes with SHA-256 `75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d`.

The two disputed complete physical keys are receiver indices 76 and 77. Both have root `o7`, C4+C14 even cycles, matching `{(0,8),(7,9)}`, 36 formal inverse slots, and 14 selected legal inverse slots. The exact 720-row intersection at each is `{3240,3264,4302,4806}`. The C4 has zero core endpoints; the C14 has length 14. Thus neither the R52 short-C4 theorem (which requires two core endpoints) nor the R52 long theorem (`e>=30`) applies directly.

### 34.2 Independent finite accounting of all 14 selected inverse slots

I independently enumerated all 36 inverse slots for each complete target key, using the exact directed cycle/block/direction identity, graph F-edge relation, exact rational row metrics, R25 signature derivation, and the R52 source gate. The 14 selected legal slots split exactly into 8 C4 rows, 4 C14 zero-root rows, and 2 C14 borrowed-pair rows. The same class counts and exact metrics occur at both receivers:

| Class | Count | Q length | Exact row metrics | Positive R25 pool set | Ordinary-root candidate exits | Target hits | Increment to target |
|---|---:|---:|---|---:|---:|---:|---:|
| C4 inverse rows | 8 | 3 | `K=W=117/47`, `f=1/36`, `G_s=[0,1,2]` | 0 | 36 per row | 1 per row | 0, since `ell_upper=|P_s|f=0` |
| C14 zero-root rows | 4 | 13 | `K=51/47`, `W=129/94`, `f=1/86`, `G_s=[]` | 4 | 0 ordinary-root exits | 1 via the sealed R21-I row | `1/1763` per source |
| C14 borrowed-pair rows | 2 | 13 | `K=51/47`, `W=66/47`, `f=1/88`, `G_s=[10]` or `[3]` | 4 | 12 per row | 0 | 0 |

Slot identities:

- Both receivers: C4 block indices 0, 1, 2, 3, each in both directions. Each of these eight rows is endpoint-legal and selected, has three ordinary roots, and replays to the target once. But each has no positive R25 signature (`P_s=0`), so its exact source-loss upper and R52 increment are zero.
- Receiver 76: C14 block indices 9 and 10, each in both directions, are the four zero-root rows. They are the sealed sources `{3240,3264,4302,4806}`. Each has `f=1/86`, source loss `2/43`, 82 original R21-I exits, and increment `1/1763` to this receiver.
- Receiver 76: C14 block index 13, pair `(o5,o10)`, both directions, is the two borrowed-pair rows. Their `G_s` positions are `[10]` and `[3]`; each has 12 R52 exits but neither outputs receiver root `o7`.
- Receiver 77: C14 block indices 3 and 4, each in both directions, are the four zero-root rows, again the same four sealed sources and `1/1763` each.
- Receiver 77: C14 block index 0, pair `(o10,o5)`, both directions, is the two borrowed-pair rows. Their `G_s` positions are `[3]` and `[10]`; each has 12 R52 exits but neither outputs receiver root `o7`.

Thus `14 = 8 + 4 + 2`. The eight C4 rows do reach the target and have 36 ordinary-root candidate exits each, but have `P_s=0`; the two borrowed-pair rows have positive pool sets but miss the target root; the four zero-root rows are exactly the four sealed R21-I sources. The complete selected-slot contribution to each shared receiver is exactly `4/1763`; the other ten selected slots contribute zero. This is local finite arithmetic evidence only. It did not resolve #54.6: the 8/4/2 classification and twelve-row R52 candidate table had no producer script or exact-SHA CI at this point. The later production integration and exact-SHA status are tracked separately below.

### 34.3 R52 long-source necessary-condition check

For a C14 receiver, the R52 long inverse construction has `Q_length=13`; all 14 adjacent physical blocks and both directions were enumerated. Of the 28 C14 slots, 24 satisfy the preliminary long-source structure (ordinary Q root, at least four core matching vertices, and nonempty `G_s`). A source can output this receiver only if target root `o7` itself is in `G_s`, i.e. position 0 of Q.

For each receiver, six of its 24 preliminary candidates have position 0 in `G_s`; the two-receiver table therefore has twelve rows total. All twelve are endpoint-legal but fail the selection gate because `K_k` is either `42/47` or `45/47`, strictly below 1; all have `W_s=111/94`. The exact block, direction, and `G_s` positions are recorded in `research/round62_cross_source_sample/R52_O7_C14_EXCLUSION.md`. The other 18 preliminary candidates do not have `o7` in `G_s` and cannot output this receiver. Two other candidates per receiver pass the K/W gate, but their `G_s` is `[10]` or `[3]`, never position 0, so their target-hit count is zero.

This is a direct finite inverse-slot exclusion, not an application of the `e>=30` theorem outside its domain. For the C4 rows, the short-C4 theorem's hypothesis is absent; their zero increment is established instead by the exact `P_s=0` computation above. The full 14-slot classification, rather than theorem-domain failure, is the reason the two non-720 classes contribute zero at these targets.

### 34.4 Same-key capacity accounting

For each shared receiver 76/77, the four distinct sealed sources contribute `4/1763`; do not substitute the exclusive-column two-source amount `2/1763`. The recorded `S_W=286093/800316`, so after the four-source increment the remaining selected-slot allowance is exactly

`286093/800316 - 4/1763 = 271055/763092`.

The component remainder `11467/16236` is separate and larger. Any further external increment must be bounded by the remaining `S_W` amount, not by `1-H` or by the component remainder. This closes the 14 selected inverse slots for these two keys; it does not certify external families outside this inverse construction or any of the other 80 columns.

### 34.5 #51 notation-lint repair and CI boundary

The #51 root-token false positive was real on `bb47a32`: the exact main CI log for Run `47960141818`, job `147120100527`, reported the compact identifier `root-10` as the shorter `root-1` token in three lines and skipped Lean and the axiom audit. A first broad boundary edit at `36befe8173064fe53c740836d0c95b7d32d69a7c` changed unrelated `and-160` exception tokenization; its main CI failed. The next attempt `1abba41dcc7eaaa2db5f4f5f5f7aee8e47b1eec7` had an unbalanced regex group and failed at compile time. Both are superseded failures.

The narrow correction is committed at `92e095fdead6a7591ce5db73a65ad5331c1e2a53`: only the root-plus-single-digit alternative requires a non-digit boundary, while all other word-plus-digit alternatives retain their previous behavior. Exact-SHA main verification Run `48043166246`, job `147397434857`, checked out that SHA and completed SUCCESS. Its real log reports notation lint over 152 files, 103 candidate lines and 103 reviewed exceptions, with `unresolved: []` and `stale_exceptions: []`; the compact `root-10` identifier is no longer mis-tokenized as `root-1`. Lean 4.36.0 compiled `Narayanan01` and `Narayanan44RootWord`; the exact 23-declaration axiom check passed with only `propext`, `Classical.choice`, and `Quot.sound`. This main CI run is not a Lean formalization of the new receiver-specific finite accounting.

Two R62-specific exact-checkout workflows subsequently completed successfully on `d44015c4f5a2210d5df171ef95f846ff15c20333`:

- First cross-source prefix sample: Run `48044466573`, job `147401917761`, exact trigger and checkout SHA both `d44015c4f5a2210d5df171ef95f846ff15c20333`, SUCCESS. Artifact `16159842706`, ZIP SHA-256 `277d302ce90b8f8aff434eab5dfd127eafbb92e1ed618600f08b2676e507bc7d`; `cross-source-sample.json` SHA-256 `e75286fe106c02ed0d1c7a21fbbbce376b55df9391f19a3c28a3bfc37fe38a26`. It verifies the first collision at source `3264`: `K=51/47`, `W=129/94`, `f=1/86`, four P_s pool hits, source loss `2/43`, 82 unique external exits, per-exit increment `1/1763`, and two receiver hits. The same-entrypoint negative controls for missing exit, wrong shared target, undercounted shared flow, wrong direction, and duplicate exit key all returned exact exit code 1 with specific rejection reasons and no traceback. Scope is only zero-root source IDs `3241..3264`; the other 695 rows were not scanned.
- Receiver-backward intersection: Run `48044466575`, job `147401918719`, same exact trigger and checkout SHA, SUCCESS. Artifact `16160546498`, ZIP SHA-256 `d0172f360767d863f5bcd5edbde0ab1ce6d00b04a14c34b0728f8b05ec29f662`; its receiver JSON is 16,880 bytes with SHA-256 `75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d`. It rebuilt the receiver intersection from all 720 sealed source keys, checked inverse slots, source intersections, forward replays, pool totals, and exact-reason negative controls. It reproduces 14 selected legal slots and the four-source intersection at receivers 76 and 77.
- Limitation: this backward workflow had `R62_BACKWARD_VERIFIER_REVISION=7cecc7e...` in its environment, but no step enforced that value against the verifier blob. Therefore #51.2 remains OPEN, and this green run does not resolve #53.7's hardcoded-answer concern.

These are successful specialized runs on the exact SHA above, not a scan of all 695 remaining sources, not a Lean proof of §34, and not evidence that the 720-row `1440/43` mass has been recovered. Other broad-trigger historical workflows were automatically queued by the documentation pushes; no manual rerun was requested.

### 34.6 Remaining OPEN obligations

- #53.1's exact shared receiver keys 76 and 77 are now wired into the R21 producer/verifier through the independently recomputed 14-slot certificate in §36. Other ordinary-root `e<30` columns are classified by complete selected R52-long inverse enumeration when all positive R25 pool keys are known; otherwise their upper is `NOT_ESTABLISHED`. Exact-SHA acceptance is pending in §36; a general uniform lemma remains OPEN.
- #53.2 now uses `S_W - actual R21 increment - proved R52-long upper` as the external allowance; the component margin remains a separate diagnostic. Other-family external Delta is explicitly `NOT_ESTABLISHED`, never assumed zero. The narrow-band overload mutation is pending exact-SHA acceptance in §36; no global external-source bound is claimed.
- #53.3 now emits `CONDITIONALLY_RESTORED_PENDING_EXTERNAL_CAPACITY`; #53.4 rotation-witness output remains OPEN. #53.5 now has same-verifier missing-candidate, false-zero-upper, missing-14-slot, and SW-overload mutations; exact-SHA acceptance is pending in §36.
- #53.6–#53.7 remain OPEN as verifier defects: the cross-source and backward-intersection verifiers still need to derive source intersections and counts rather than hardcode expected answers, with exact length/key-set checks.
- #54.6 remains OPEN pending an exact-SHA producer/verifier run that independently derives the 8/4/2 classification and twelve-row K-gate sensitivity table from the two full physical receiver keys. The other #54 capacity, 720-row and historical-documentation obligations also remain OPEN.
- The 720 zero-root rows and total unrecovered mass `1440/43` remain OPEN; no recovery is inferred from a row-sum identity.
- The global external-source mapping, all other operation families, Lean formalization of this graph-specific exclusion, and the arbitrary-n theorem remain OPEN.
- Issues were not replied to or closed. No main, CRIM, Draft PR #5, or R63 change was made.


## 35. #55.1: R50 pool interval hypotheses are now explicit — 2026-12-08

### 35.1 Exact starting state and minimal code checkpoint

The actual research branch HEAD before this checkpoint was `0c4a5584254bf13b5bc486e36c38fa1811b1755f`. The current code commit is `941c2f70704d7beb53da29c431b94f79d2dd524b`; only `research/round62_pool_budget_audit/audit_t10_pool_budget.py` was changed. The existing exact-SHA workflow `.github/workflows/narayanan-r62-pool-budget-audit.yml` is path-triggered by this directory and pins the two sealed input members by SHA.

### 35.2 What changed

The old checker computed `rho=max(0,H+h-1)/H`, then `post=(1-rho)H+h`, and rejected only if `post>1`. Algebraically this always gives `post=min(1,H+h)`; therefore that rejection cannot detect `h>1`. Issue #55's example `H=2501/6622,h=2` demonstrates the defect: the old formula still returns `post=1`.

The shared helper `validate_pool_capacity(H,h)`, called by the positive pool-row acceptance path, checks the substantive hypotheses `0<H<=1` and `0<=h<=1`. The subsequent bounds `0<=rho<=1` and `post<=1`, and the identity `post=min(1,H+h)`, are algebraic consequences of those hypotheses and are not independent rejection tests. In the sealed T10 data, the two opposite R25 directions each contribute `1/2`, so `h=1` exactly at the upper boundary.

The direct `h=2` negative control checks the helper in isolation only. A seventh negative control changes a real pool row's R25 signature weight and both direction records consistently to 1, updates its aggregate `h_t=2`, and calls the complete `check_pool_row` acceptance path; it must reject with `R50 pool h out of range`. This is distinct from the function-only test and exercises the signature-to-data path.

### 35.3 What remains unproved

For the sealed T10 pool population, the actual two directed R25 witnesses still give `h=1`, and the computed `rho=1`; this is equality at the upper boundary, not positive slack. The identity `post=1` is now correctly described as a consequence of the formula after its hypotheses, not as the substantive premise check.

Still OPEN under #55:
- receiver columns: recompute all 36 inverse slots per physical receiver and derive every H/S0/SK/SW value independently;
- withdrawals and conservation: recompute source `ell_s`, sum `rho_t H_t`, and derive `Delta_t` from the actual edge list, not stored aggregate fields;
- incidence: prove the sealed pool/source incidence rows equal the qualified inverse-source relation with exact `f_st=beta/W_s` values.

The 720 zero-ordinary-root rows and `1440/43` unrecovered mass remain OPEN. The row-sum identity is not a recovery certificate.

### 35.4 Exact-SHA CI receipt

The dedicated pool-budget workflow completed SUCCESS:
- Run `48047583663`, job `147412626599`;
- trigger and actual checkout SHA both
  `941c2f70704d7beb53da29c431b94f79d2dd524b`;
- Python 3.12.16; sealed fixed-point and seed member SHA checks passed;
- all 1,440 pool ledgers and the 21,600-key receiver partition were
  processed; 46,080 stored recovery edges were counted;
- six mutations all returned exact exit code 1, including
  `pool_h_out_of_range` with reason `R50 pool h out of range`; all six
  receipts record no traceback. This is the original six-control run only;
  it does not include the later signature-weight data-path mutation.
- output retains 720 zero-root rows and `1440/43` as OPEN.

Artifact `16161812915`: ZIP size 63,839 bytes, ZIP SHA-256
`3cffe07dd7b700211b54cb2e7f0ae10e8f87fe0030f082a1e7f54fbf40f1b097`.
The JSON member is 621,664 bytes, SHA-256
`764788f64457d146900a79d195b44988368348fac4e0b8edc3553c36e5419c84`;
the manifest records the script SHA-256
`a86125dce8c739002478c168b315f874bcf8b5a7edaef6bdcb9bc77823f379aa`.
This exact-SHA success certifies the narrow interval gate and the existing
pool audit checks only. It does not certify receiver-column recomputation,
source withdrawal conservation, or the pool/source incidence relation.
No R25/tight16 CI is claimed; those remain local evidence pending #56.1.

No main, CRIM, Draft PR #5, R63, or Claude issue mutation was performed.


## 36. #53 production integration: SW-only external allowance and exact shared-o7 14-slot certificate — 2026-12-08

### 36.1 Exact code checkpoint

Starting branch HEAD for this code sequence was `802441f99a9672d1e95896910c098ed620e0f1d7`. The current code checkpoint is `34211fe52e441e9825f70bc123816ad59c2239c8` on `narayanan-01-20261201`. Changed only:
- `research/round62_one_column/audit_r62_zero_root_r21_repair.py`;
- `research/round62_one_column/verify_r62_zero_root_r21_repair.py`;
- `research/round62_one_column/test_r62_zero_root_r21_repair.py`.

The source projection SHA remains `774838b5e4188104cedfb20aa2dd0b99f8b64c35ca086f5db2ac2e4e99f231e6`; fixed-point SHA remains `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.

### 36.2 R52 upper classification

The old producer/verifier set an external upper to zero whenever the short geometry and the `e>=30` long theorem domain were both false. That inference is withdrawn. The current code instead enumerates every selected legal inverse source for the target's long-cycle length and derives each complete positive-R25 pool set and ordinary-root exit set. For every active pool key it checks `0<=h_t<=1` and `0<=rho_t<=1`; if any positive pool key is outside the verified active component, or the short-C4 geometry requiring a separate bound is present, the R52-long upper status remains `NOT_ESTABLISHED`. Otherwise the finite selected inverse enumeration supplies the exact R52-long upper, including for `e<30`. This is a finite target-by-target enumeration, not an extension of the old `e>=30` theorem.

### 36.3 External capacity gate

The component margin `1-H-Delta_component-Delta_R21` is retained only as a component diagnostic. The external allowance is now computed as `S_W - Delta_R21 - proved_R52_long_upper`. If the R52 upper is not established, the remaining SW field is the literal `NOT_ESTABLISHED`. The other-family external competition claim is also `NOT_ESTABLISHED`, never the old default zero. A numeric hypothetical external claim is rejected if it exceeds this SW-only remainder.

The status is now `CONDITIONALLY_RESTORED_PENDING_EXTERNAL_CAPACITY`, not `RESTORED`, while other-family competition remains unknown.

### 36.4 Production integration of the two shared o7 receivers

The producer and independent verifier now recognize the two complete physical receiver keys by their normalized physical-key SHA-256 values:
- receiver 76: `ccf17759b5127a6a30cf91bd60ae694a84d06c7222ca4a4892606bffe6f09d83`;
- receiver 77: `2879e7aeeca143a388970493ede0b199086d835f14b647bcacfc3c1a83901670`.

For each key, the verifier independently reconstructs all 36 inverse slots, selects all 14 legal slots, rebuilds positive-R25 pool sets from the 19 signatures and forward operations, reconstructs ordinary-root exit sets, and matches the four C14 zero-root sources against the sealed 720-row source table. It independently rebuilds each of those four sources' 86 R21-I edges, 4 pool hits, 82 external exits, one hit at the receiver, source loss `2/43`, and per-exit increment `1/1763`.

The 14 selected slots must split exactly:
- 8 C4 inverse rows with `P_s=0`, 36 ordinary-root candidate exits, one target hit, and zero source loss;
- 4 C14 zero-root rows, source IDs `3240,3264,4302,4806`, no ordinary-root R52 exits, with the four actual R21-I increments totalling `4/1763`;
- 2 C14 borrowed-pair rows with `P_s=4`, 12 ordinary-root exits each, `G_s=[10]` or `[3]`, and zero target hits.

The exact per-column ledger is recomputed as `H=4963/17028`, `S0=0`, `SK=33/94`, `S_W=286093/800316`; after the actual four-source increment, the remaining SW is `271055/763092`. The local certificate records all 14 full source keys and inverse-slot identities. This is specific to these two physical keys, not a global bound.

### 36.5 Same-verifier negative controls and exact-SHA CI status

The updated test harness requires exact `INDEPENDENT_REJECT:` prefixes, the expected reason, exit code 1, and no traceback. It includes missing R21 exit, wrong receiver root, reversed inverse cycle, missing R52 candidate, missing shared-o7 14-slot row, false zero R52 upper, and an external claim set to `remaining_SW+1/1000) while still below the broader component margin.

The exact-SHA workflow for code SHA `34211fe52e441e9825f70bc123816ad59c2239c8` is Run `48050831772`, job `147423801961`. At the time this handoff section was written it was still QUEUED; no producer/verifier acceptance, mutation pass, artifact, or upload is claimed for this SHA yet. The previous Run `48049145540` on `12063b0e30688899a3cd474d18b4a3872132b996` had its positive producer and independent verifier pass for all 82 columns and 2,952 inverse slots, but its mutation harness failed because it expected the wrong reversal rejection reason. It is a superseded failure, not acceptance.

### 36.6 Scope and still-open items

- #53.1–#53.3 and #53.5 are implemented in this code checkpoint but remain pending the exact-SHA run above.
- #53.4 rotation witness emission remains OPEN.
- #53.6–#53.7 remain OPEN: the standalone cross-source and backward-intersection verifiers still need to derive all source intersections/counts rather than hardcode expected answers, and the backward workflow's revision pin remains unenforced.
- #55.2–#55.4 remain OPEN: all 21,600 receiver columns still need independent inverse-slot recomputation, all source withdrawals and actual recovery-edge conservation must be independently derived, and the pool/source incidence relation must be rebuilt.
- The 720 zero-root rows and unrecovered mass `1440/43` remain OPEN. No row-sum identity is treated as recovery.
- #56.1 remains local evidence only: R25 exclusion and tight16 still have no exact-SHA CI receipt. Do not promote them to CI-certified results.
- No Lean formalization of the two finite receiver certificates was added. The arbitrary-n theorem remains OPEN.

No main, CRIM, Draft PR #5, R63, or Claude issue mutation was performed.


## 37. R21 shared-o7 certificate projection v2 and exact rerun — 2026-12-08

### 37.1 Superseding code state

This section supersedes §36's code-checkpoint and pending-run details. The actual current branch HEAD is `996de2180642a95967937ac164af7b94427c1a16`. The deterministic R21 projection is now schema `r62-zero-root-r21-projection-v2`, pinned to SHA-256
`6a014a221876041a9b60532c64a8d3ee11af89fa8d0645e5cc8da876675d4634`.

The projection retains the original source-3240 row and 1,440 pool rows, and now additionally carries:
- all 720 sealed zero-ordinary-root source keys with their source IDs;
- the four full source rows for IDs `3240,3264,4302,4806`.

This is the minimum reproducible input needed for the production checker to derive the two shared receivers' 14-slot classification and independently replay the four source rows' 86 R21-I operations. The workflow, producer and verifier all pin the same v2 projection digest.

### 37.2 Superseded failure

Run `48050831772`, job `147423801961`, checked out `34211fe52e441e9825f70bc123816ad59c2239c8`. It compiled the scripts and built the pinned v1 projection, but the producer failed before the independent verifier because the v1 projection did not include `zero_ordinary_root_long_rows`. This is a real input-schema omission, not a mathematical rejection and not a successful audit. The new v2 projection fixes that missing input; the failed run remains part of the execution history.

### 37.3 Current exact-SHA run

The v2 code commit `996de2180642a95967937ac164af7b94427c1a16` triggered R21 reroute Run `48051683163`, job `147426718368`. At this handoff update the run was still QUEUED. No v2 producer success, independent verifier success, mutation pass, artifact, or upload is claimed. The main research verification for this SHA is also pending. Only after both exact logs are inspected may §53.1–#53.5 be upgraded from implemented/pending to accepted.

The prior `12063b0` positive producer/verifier run and the `34211fe` projection-input failure are superseded evidence; neither certifies v2.

No additional sources were scanned. The 695-source remainder, #55.2–#55.4, R25/tight16 exact-SHA CI, the 720-row `1440/43` unrecovered mass, and the arbitrary-n theorem remain OPEN. No main, CRIM, Draft PR #5, R63, or Claude issue mutation was performed.


## 38. #57 audit, corrected shared-slot producer/verifier, and exact rerun — 2026-12-08

### 38.1 Claude #57 read and mapped

Issue #57 was read in full with its zero comments. It identifies three substantive requirements:
1. The 8/4/2 shared-o7 selected-slot classification and the 12-row K-gate table must be generated by code from the two complete receiver keys, not only written in a local Markdown note.
2. The table is six candidates per receiver, twelve total, not six total.
3. The R50 pool premise is the signature-derived `h<=1`; `rho<=1` and `post<=1) follow algebraically and are not independent tests. The isolated `h=2` helper call is not sufficient without a mutation through the signature-to-`check_pool_row` data path.

The local-only §34.2/§34.6 language has been downgraded: §34.2 now explicitly says it did not resolve #54.6, and §34.6 keeps #54.6 OPEN until exact-SHA production verification. §34.3 now says six per receiver and twelve total.

### 38.2 #55.1 signature-to-data-path negative control

Pool-budget code and README now distinguish the real interval premise from the algebraic identity. The seventh mutation changes the derived signature weight and both direction records to 1, sets the row aggregate `h_t=2`, and calls the complete `check_pool_row` acceptance function. It rejects with `R50 pool h out of range`.

Exact-SHA pool-budget CI:
- Run `48054804857`, job `147437451766`;
- trigger and checkout SHA `ab9f1f5eb5b1421b2dc93763561546fd05eaad72`;
- SUCCESS, all seven mutations exit 1 without traceback;
- seed pool 120 has `h=1,rho=1,post=1`;
- 1,440 pools and 21,600 ordinary receivers checked; 720 zero-root rows and `1440/43` remain OPEN.

Artifact `16165323922`, ZIP size 63,864 bytes, ZIP SHA-256
`4012efcff1a32a032e7ff9cf59fefdf858d4863faa47d44856f1f6fb0f0018da`.
The downloaded JSON member was independently inspected: seven named negative controls each report exit code 1 and no traceback. The seventh is `signature_weight_h2_data_path`, with the exact expected rejection reason.

### 38.3 R21 producer slot-shape repair and subsequent exact failures

The original v2 failure on `996de218` was the producer's incorrect `z["slot"]` lookup. The producer inverse-slot constructor actually returns the named fields `component_index, even_length, block_index, direction, block, even_cycle`; the producer now serializes those exact fields rather than inventing a nested `slot` object.

Subsequent actual runs exposed additional test/code issues:
- Run `48054521263`, SHA `662b5212`: producer positive generation succeeded, but its target-root mutation compared the changed-root hit count against the original K-gate count (both zero). The mutation was corrected to compare against the widened-K-gate hit count.
- Run `48054561721`, SHA `5d4469ca`: producer generation succeeded; the independent verifier was from the earlier revision and rejected the newer certificate shape. This was superseded by the independently implemented verifier helper.
- Run `48054639316`, SHA `4b2acbec`, and Run `48054687995`, SHA `e528cf94`: producer generation succeeded but the independent shared-o7 certificate comparison rejected. The verifier now reports the first differing JSON path/value instead of a generic mismatch.
- The producer and verifier now independently enumerate all 36 inverse slots and all 14 selected legal slots, derive complete positive-R25 physical-key sets, ordinary-root exit keys and hit counts, rebuild the four sealed source rows' actual R21-I edges, and emit per-slot target increments and full root-exit keys.
- The candidate-gate sensitivity calculation enumerates the six target-root candidates per receiver from all 36 slots. It computes the original `K>=1` gate and the widened `K>=42/47` mutation from the actual `K,W,\\beta), graph routes and complete target keys. The per-receiver output includes all six candidate rows; the two-receiver workflow summary asserts twelve total.

The three #57 mutation semantics are executed in both producer and independent verifier:
- remove one of the four source rows: the remaining increment is recomputed as `3/1763` and the four-source mass validator rejects;
- change the target root to a distinct ordinary vertex: the widened-gate target-hit count is recomputed and must change;
- widen the K gate from 1 to `42/47`: six candidate hits are recomputed at each receiver, twelve across both.

These are computed from the actual slot/source/route records; no answer rows are inserted as literals. The R21 workflow now prints the two per-receiver class counts, source mass, SW remainder, six candidate rows' aggregate count, widened-gate hits and root-mutation result into the CI log.

### 38.4 Current exact-SHA run, still pending

The current code-and-workflow checkpoint is `f2821bf1cf092276307ef56c9f7d5dc246bb1550`. Its R21 exact-SHA run is `48056316743`, job `147442629473`; the main research verification is `48056316711`, job `147442628889`. Both were QUEUED when this section was written. No success, artifact, or mutation pass is claimed yet. The next required evidence is the full producer, independent verifier, seven R21 same-entrypoint mutations, shared-o7 summary step, exact start/end checkout SHA, and uploaded artifact.

### 38.5 Remaining scope

- #53.1–#53.5 remain pending exact-SHA R21 acceptance; #53.4 rotation-witness output is still OPEN.
- #53.6–#53.7 remain OPEN; the standalone cross-source/backward verifiers still need complete independently derived source intersections and enforced revision pins.
- #55.2–#55.4 remain OPEN: 21,600 receiver columns, source withdrawal/recovery conservation, and pool/source incidence all require independent recomputation.
- #56.1 R25/tight16 remains local evidence without exact-SHA CI; #56.3–#56.4 remain OPEN.
- The 720 zero-root rows and unrecovered `1440/43` remain OPEN. The arbitrary-n theorem remains OPEN.
- Issue #57 remains OPEN and untouched. No issues were replied to or closed. No main, CRIM, Draft PR #5 or R63 research changes were made.
- Personal Gmail review found no additional read, completed Narayanan GitHub notifications eligible for archive. The open Issue #11 thread was retained; CRIM and OEIS notifications were unrelated and retained. No email was deleted or sent, and no email content was copied into GitHub.



## 39. Shared-o7 K-gate candidate identity: list-order and rotation-origin audit — 2026-12-08

### 39.1 Exact first mismatch and independent diagnosis

The exact R21 run on `f2821bf1cf092276307ef56c9f7d5dc246bb1550` (Run `48056316743`, job `147442629473`) completed the producer but failed the independent verifier at
`$.shared_o7_14_slot_audit.K_gate_sensitivity.candidate_rows[0].G_s`:
producer list length 3, verifier list length 2. The verifier's earlier comparison was positional over candidate-row arrays, even though the two generators can enumerate the same physical inverse slots from different cycle starting vertices. That failure did not establish a mathematical disagreement about the ordinary-root set.

The next exact run on `a27dd06596217dec2010bc991e71794b5ebd571d` (Run `48061057616`, job `147458929024`) independently enumerated the producer and verifier candidate tables and reported the next mismatch at
`candidate_rows[0].slot.block_index`: producer 0, verifier 12. The complete canonical slot identity had already matched. The differing block index is a local coordinate relative to the arbitrary starting vertex of the same directed even cycle; it is not part of the physical inverse-slot identity. Likewise component index depends on cycle-list order.

### 39.2 Correct identity and ordinary-root definition

The candidate rows are now keyed and sorted by the invariant identity:
- the directed even cycle modulo cyclic rotation only (never reversal);
- the complete physical adjacent block, with endpoint order normalized as an undirected matching pair;
- the inverse direction.

The certificate retains the full Q sequence and, at every position, the actual vertex, predecessor, successor, and a Boolean indicating whether all three are ordinary. The independently implemented producer and verifier both define ordinary vertices by the tagged ordinary-vertex representation `("o", index)`; `G_s` is the set of positions whose vertex and both cyclic neighbours are ordinary. This preserves the mathematical set while excluding arbitrary `component_index` and `block_index` labels from equality comparison. Those local indices remain available in the complete 36-slot ledger elsewhere in the certificate.

The two scripts do not copy each other's candidate answers: each independently constructs its inverse slots, derives the ordinary-root witnesses from its own Q, derives the R25 pool routes and target exits, then sorts by the canonical physical slot identity. A same-identity row must still agree in Q, every neighbour witness, `G_s`, K/W/f, pool count, exits, and target hits. Any actual difference in these mathematical fields remains a hard verifier rejection.

### 39.3 Current exact-SHA run, pending

After the canonical identity and local-index corrections, current code SHA is
`1fcf8acead5387bc13f792e28b5faa105553cc58`.
- R21 dedicated run `48061476163`, job `147460365441`: QUEUED.
- Main research verification `48061476337`, job `147460365950`: QUEUED.

No producer/verifier acceptance, negative-control pass, final SHA check, or artifact upload is claimed for this SHA yet. The prior run `48061057616` remains a genuine failure on the earlier `a27dd06` SHA; the intermediate producer-only run `48061048530` is not the current exact-SHA evidence.

### 39.4 Pool-budget evidence correction

§35.4 is corrected to describe only the original six-control Run `48047583663` on `941c2f70704d7beb53da29c431b94f79d2dd524b`, artifact `16161812915`. It does not claim the seventh signature-data-path mutation.

The separate seven-control Run `48054804857` on `ab9f1f5eb5b1421b2dc93763561546fd05eaad72`, artifact `16165323922`, including the real signature-weight-to-`check_pool_row` data-path rejection, remains recorded in §38.2. Both artifacts and their own hashes are retained; neither receipt is substituted for the other.

### 39.5 Scope and next action

The immediate next step is to inspect the exact-SHA R21 run above. If producer and independent verifier agree, inspect both receiver rows' full Q/ordinary-neighbour witnesses, all seven same-verifier mutations, the two-column CI summary, exact start/end checkout SHA, and the uploaded artifact bytes before upgrading any claim. If any mathematical field differs, stop at the first full physical slot identity and resolve it from the graph definition rather than relaxing comparison.

Only after that dedicated workflow is genuinely green should #55.2–#55.4 begin with a small independently generated source-withdrawal / actual-edge conservation / pool-incidence certificate. Do not scan all 720 rows as a substitute for a targeted certificate. The 720 zero-root rows, unrecovered mass `1440/43`, global source conservation, and arbitrary-n theorem remain OPEN. No issue was replied to or closed; no main, CRIM, Draft PR #5, or R63 changes were made. Gmail was not rescanned in this continuation; previously retained follow-up messages remain untouched.


## 40. Canonical full-source serialization and next exact rerun — 2026-12-08

### 40.1 Evidence from the first identity-sorted comparison

On exact code SHA `1fcf8acead5387bc13f792e28b5faa105553cc58`, Run `48061476163`, job `147460365441`, the producer completed but the independent verifier rejected at
`$.shared_o7_14_slot_audit.selected_slot_rows[0].full_source_key.retained_even[0][0]`: producer serialized integer `10`, verifier serialized ordinary vertex `["o",10]`.

This is a raw cycle starting-point discrepancy, not a different physical retained-even cycle: the complete source identity is defined by `source_key=(family(odd), matching_key(M), family(E))`, where `family`/ `fam` canonicalize cycles modulo rotation and sort the cycle family. The previous `source_json` serializer emitted raw input cycle order and starting vertices, so it did not serialize the same equivalence class as the source-key identity it purported to describe.

### 40.2 Corrected serialization

Both independently implemented `source_json` functions now serialize:
- `odd_cycles` through their own rotation-only cycle-family canonicalizer;
- `matching` through their own canonical matching-key function;
- `retained_even` through their own rotation-only cycle-family canonicalizer.

This removes arbitrary starting vertices and family order while preserving directed cycle orientation: reversal is not identified with rotation. The Q sequence and its per-position ordinary-neighbour witnesses remain separately present in the candidate sensitivity rows, so this normalization does not discard the actual directed inverse-source evidence.

### 40.3 Current exact rerun

Current code SHA: `ce4f61cc453165f21312287a2ba5611f579feaf9`.
- Dedicated R21 run `48062266815`: QUEUED at handoff time.
- Main research verification `48062266591`: QUEUED at handoff time.

The preceding `1fcf8ace` run is a real failure and has no negative-control, final-hash, or artifact acceptance. No claims are promoted by this correction alone. The next exact run must pass producer, independent verifier, the full same-verifier mutation harness, both shared-o7 per-column logs, start/end checkout SHA, and artifact upload before #54.6 or #53.1–#53.5 are upgraded.

The #55.1 evidence distinction remains: §35.4 is the six-control `941c2f7` receipt, while §38.2 is the seven-control signature-data-path `ab9f1f5` receipt. Both artifacts remain separately recorded. #55.2–#55.4, 720 rows / `1440/43`, and the arbitrary-n theorem remain OPEN. No issue was replied to or closed, and no main, CRIM, Draft PR #5, R63, or Gmail changes were made.


## 41. #57 selected-slot increment discrepancy: full physical-key join and source-edge trace — 2026-12-08

### 41.1 Exact latest failure

The exact R21 workflow on `ce4f61cc453165f21312287a2ba5611f579feaf9` (Run `48062266815`, job `147463115419`) completed producer generation but failed the independent verifier at
`$.shared_o7_14_slot_audit.selected_slot_rows[8].R21_increment_to_target`:
producer `0`, verifier `1/1763`. There was no artifact; the mutation, summary, end-SHA and upload steps were skipped. The main CI on that SHA was green, but does not certify the R21 verifier.

The first interpretation is deliberately NOT a mathematical counterexample. `selected_slot_rows` was compared as a JSON list by array index. The two scripts enumerate inverse slots independently, and no complete physical identity join had yet been done for this list. The observed values alone therefore do not establish that both sides are describing the same inverse source.

### 41.2 Narrow physical-identity correction

On the new code checkpoint, producer and verifier each attach a canonical identity to every selected row:
- complete full source key (odd cycle family modulo rotation, matching, retained-even family modulo rotation);
- the directed even cycle modulo rotation only;
- the complete physical adjacent block;
- inverse direction.

The verifier builds separate producer/verifier maps keyed by that identity, rejects duplicate identities, rejects a differing identity set, then compares every field for each matched identity. It does not pair by list index or change an expected increment. The canonical selected-slot record omits only local `component_index` and `block_index`, which depend on cycle-list and rotation origins; the full 36-slot ledger retains these coordinates. The complete source key, directed cycle orientation, physical block, direction, K/W/beta/f, P_s set, R52 exit keys, target hit and increment remain strict comparison fields.

For each selected zero-root source row, both implementations now emit the source ID and full canonical source key, all 86 actual directed R21 target physical keys, the four actual pool-hit physical keys, all 82 external-exit physical keys, the actual 76/77 receiver key, the target hit count, normalized old edge weight and per-exit increment. This makes the disputed `0` versus `1/1763` trace auditable from the source identity and actual edge partition instead of relying on a summary number.

This is a diagnostic and comparison correction, not yet a successful independent mathematical verification. The next exact run must establish whether the two increment values belong to the same physical inverse identity. If the same identity still differs, the complete source ID, P_s keys, all 86 edges, four pool hits, 82 exits and target hit are the first data to inspect. Do not weaken the check.

### 41.3 Exact-SHA rerun

Current branch code SHA is `7144c77c84647cd7c4597bff1abda2da7728f2ce`. The two file commits were:
- producer `97a5d7178f4d54d37bee291df0094748b9a3879a`;
- independent verifier `7144c77c84647cd7c4597bff1abda2da7728f2ce`.

Exact-SHA runs:
- R21 dedicated Run `48064105580`, job `147469493458`: QUEUED at this checkpoint;
- main research verification Run `48064105596`: QUEUED at this checkpoint.

No producer/verifier acceptance, negative-control pass, final checkout SHA, or artifact upload is claimed yet. The previous `ce4f61c` failure remains recorded and is not superseded by a queued run.

### 41.4 Remaining scope

No #55.2–#55.4 source-conservation certificate has been started before the shared-slot verifier is accepted. The 720 zero-root rows, unrecovered `1440/43`, global source conservation, and arbitrary-n theorem remain OPEN. Issue #57 remains open and untouched. No main, CRIM, Draft PR #5, R63, or Gmail changes were made.


## 42. Correct shared-o7 certificate presence contract — 2026-12-08

### 42.1 Exact failure and why the valid positive run was called "missing"

Exact R21 Run `48064105580`, job `147469493458`, checked out `7144c77c84647cd7c4597bff1abda2da7728f2ce`. Producer generation succeeded. The independent verifier exited 1 with
`INDEPENDENT_REJECT: shared o7 14-slot certificate missing`; the shared summary, mutations, end-SHA check and artifact upload were skipped.

This was a verifier presence-contract bug, not a missing producer certificate at the two target keys. The producer writes the `shared_o7_14_slot_audit` field on every one of the 82 receiver rows. Its value is a full certificate only when `shared_o7_14_slot_audit()` recognizes one of the two complete shared-o7 physical keys (76 or 77); for the other 80 receiver keys the function intentionally returns Python `None`, serialized as JSON `null`.

The verifier independently calls the same kind of physical-key recognizer. It therefore also obtains `shared_14 is None` on those 80 non-shared receiver rows. But its old guard unconditionally required the producer field to be a dict:
`if not isinstance(claimed_shared,dict): reject("shared o7 14-slot certificate missing")`.
Thus it rejected the first ordinary non-shared receiver row even though producer and verifier agreed that no shared-o7 certificate should exist there. The real shared-o7 certificates were not the object being rejected.

### 42.2 Narrow correction

On exact starting HEAD `2c3a75cbb685664996d24bd968c0d1caae1d691d`, only the independent verifier's presence contract was changed. It now branches on the independently computed `shared_14`:
- if the independently reconstructed physical key is not one of the two shared-o7 keys (`shared_14 is None`), the producer field must also be exactly `None`; an unexpected certificate is rejected;
- if the independently reconstructed physical key is shared-o7, the producer field must be a dict with a selected-slot list, otherwise it is rejected with the more precise message `shared o7 14-slot certificate missing at recognized physical key`.

For a recognized key, all existing full-identity, duplicate-key, identity-set, per-row and summary comparisons remain unchanged. No default certificate, producer-derived verifier result, skipped check, or weakened missing-certificate condition was introduced.

### 42.3 Exact rerun

The correction is committed at `4b69b2dc590290f93b2064db23c60ccd457aa85c`. Exact-SHA runs:
- R21 dedicated Run `48067361470`, job `147480773676`;
- main research verification Run `48067361612`.

At this handoff update both runs were still in progress. The R21 job had passed checkout, exact-SHA check, fixed-point artifact download, Python compilation and deterministic projection construction; producer generation was still running. No producer/verifier acceptance, full negative-control pass, two-column log, final SHA, or artifact is claimed yet.

### 42.4 Next acceptance gate

If producer and verifier complete, inspect the first actual shared-key full physical slot identity at which any field differs. For each zero-root selected row, independently compare the source ID and canonical full source key, all 86 directed R21 edge keys, the four active-pool hits, all 82 external exit keys, the exact receiver physical key, actual target-hit count, normalized old edge weight, and per-exit increment. In particular, the earlier `0` versus `1/1763` discrepancy is not resolved until both sides are joined by full directed physical identity and the target edge is shown or absent in the actual 86-edge set.

The R21 workflow must still pass its full same-verifier mutation harness, print both receiver 76/77 certificates and six candidate rows each, verify start/end checkout SHA, and upload an artifact whose bytes and hashes are checked. Main CI success alone does not satisfy this gate.

No #55.2–#55.4 work is started before the shared-o7 verifier is accepted. The 720-row `1440/43` unrecovered mass and arbitrary-n theorem remain OPEN. No issue was replied to or closed; no main, CRIM, Draft PR #5, R63, or Gmail changes were made.


## 43. Shared-o7 positive verifier accepted; exact-reason mutation expectation corrected — 2026-12-08

### 43.1 Positive verification on `4b69b2d`

R21 Run `48067361470`, job `147480773676`, on exact code SHA `4b69b2dc590290f93b2064db23c60ccd457aa85c` completed producer generation, independent read-only verification, and the two-column shared-o7 summary step successfully.

The summary log contains both recognized complete physical keys:
- receiver 76, SHA-256 `ccf17759b5127a6a30cf91bd60ae694a84d06c7222ca4a4892606bffe6f09d83`;
- receiver 77, SHA-256 `2879e7aeeca143a388970493ede0b199086d835f14b647bcacfc3c1a83901670`.

For each independently verified receiver, the log reports:
- selected-slot class counts `8 C4_Ps_empty + 4 C14_zero_ordinary_root + 2 C14_borrowed_pair`;
- four-source increment `4/1763`;
- `S_W=286093/800316);
- remaining SW `271055/763092);
- four-source omission mutation recomputes `3/1763) and is rejected;
- six K-gate sensitivity candidates, zero original-gate hits and six widened-`K>=42/47` hits.

Across both keys this is 12 candidates. The verifier's full physical-identity join passed, including the `R21_increment_to_target` field. Thus the earlier `0` versus `1/1763` difference at `selected_slot_rows[8]` was an array-position mismatch, not a same-physical-slot mathematical disagreement: once rows were joined by full source key, directed even cycle modulo rotation, physical block and inverse direction, every field agreed. The successful run establishes this comparison result, but its artifact upload did not occur because the subsequent mutation harness failed; a new log step has therefore been added to print all 14 slot identities and increments per receiver explicitly.

### 43.2 Mutation harness failure was an expected-reason mismatch

The same run then failed in the missing-shared-slot negative control. The mutation correctly removed one selected-slot row, and the independent verifier rejected it with the more precise reason:
`shared selected-slot physical identity-set mismatch`.
The test harness still expected the older generic reason
`shared o7 14-slot certificate mismatch`.
The verifier rejection itself was correct; the harness's expected diagnostic was stale. There was no traceback. Because the harness exited nonzero, final checkout/hash verification and artifact upload were skipped. This run is therefore positive-verifier SUCCESS but overall R21 workflow FAILURE, not full acceptance.

### 43.3 Narrow correction and explicit slot logging

The mutation harness now expects the actual exact rejection reason `shared selected-slot physical identity-set mismatch`; it still requires exit code 1, the `INDEPENDENT_REJECT:` prefix, and no traceback. No negative control was removed or weakened.

The R21 workflow's shared-o7 summary now prints, for every one of the 14 selected slots at each receiver: class, complete canonical physical slot identity, K/W/beta/f, positive-R25 pool count, ordinary-root positions, R52 exit count, target-hit count, R21 increment to target, and sealed zero-root source ID. This provides a readable record of the exact slot carrying zero versus `1/1763`, rather than a positional row number.

### 43.4 New exact-SHA run

Current branch HEAD is `4205106b7ee095affe9e5768dccabad326c76a99). Exact runs:
- R21 Run `48068015871` on `4205106b7ee095affe9e5768dccabad326c76a99`: QUEUED at checkpoint creation;
- R21 Run `48068006975` on `8204a2c8c82f521d7db9884e33299980b1e4a3a2`: IN_PROGRESS; this run contains the corrected mutation reason and detailed per-slot log step;
- main Run `48068006851` on `8204a2c8c82f521d7db9884e33299980b1e4a3a2`: IN_PROGRESS.

No complete mutation pass, final checkout SHA, artifact, or uploaded-byte verification is claimed yet. The `4b69b2d` positive run's missing artifact is not reconstructed or treated as uploaded.

### 43.5 Scope

The positive verifier now accepts both shared receiver certificates and the 8/4/2, 12-candidate summaries. Full R21 acceptance still awaits the corrected exact-reason mutation run, final SHA check and artifact. #55.2–#55.4 remain deferred until that acceptance. The 720-row `1440/43` unrecovered mass and arbitrary-n theorem remain OPEN. No issue was replied to or closed, and no main, CRIM, Draft PR #5, R63, or Gmail changes were made.


## 44. Corrected missing-slot negative-control reason and detailed per-slot run — 2026-12-08

The `4b69b2d` exact R21 run established positive producer, independent verifier, and both shared-o7 summary checks. It then failed only in the mutation harness because the missing-selected-slot mutation was correctly rejected by the verifier as `shared selected-slot physical identity-set mismatch`, while the test expected an obsolete generic reason. The harness now expects the actual precise reason and still requires exit code 1, `INDEPENDENT_REJECT:`, and no traceback.

The workflow summary now prints all 14 selected rows per receiver, including canonical complete physical identity, class, K/W/beta/f, positive-R25 pool count, ordinary-root positions, R52 exit count, target-hit count, R21 increment to target, and sealed source ID. This is specifically to expose the exact oriented slot/target-hit responsible for the earlier positional `0` versus `1/1763` display. The full-identity independent verifier already passed; no same-identity increment mismatch was found.

Latest code/workflow HEAD before this handoff append: `4205106b7ee095affe9e5768dccabad326c76a99`.
- R21 Run `48068015871`, job `147483069260`: IN_PROGRESS; producer and independent verifier steps passed, shared-o7 summary passed, mutation harness still running. It includes the new per-slot detailed log step.
- R21 Run `48068006975`, job `147483037803`, on `8204a2c8c82f521d7db9884e33299980b1e4a3a2`: IN_PROGRESS at the mutation harness; positive producer/verifier and shared summary passed.
- Main Run `48068006851`, job `147483037598`, on `8204a2c8c82f521d7db9884e33299980b1e4a3a2`: IN_PROGRESS.

Neither R21 run has yet reached final checkout/hash verification or artifact upload. No negative-control pass or artifact is claimed. After completion, inspect the full mutation receipts, both per-receiver 14-row logs, start/end SHA, artifact member bytes and SHA before upgrading the round. The 720-row `1440/43` unrecovered mass, #55.2–#55.4, and arbitrary-n theorem remain OPEN. No issue, main, CRIM, Draft PR #5, R63, or Gmail changes.


## 45. Source 0 independent withdrawal / actual recovery-edge certificate — 2026-12-08

### 45.1 Pinned input and exact-SHA execution

The source-conservation checker reads the sealed fixed-point JSON from Run `47847555674`, artifact `16073620534`. The independently downloaded artifact ZIP was 326,372,621 bytes with SHA-256
`936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4`.
Its JSON member is 326,372,621 bytes and SHA-256
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.

The new independent checker is `research/round62_source_conservation_audit/audit_r62_source_conservation.py`. It reconstructs source ID 0 from the full source key and the 19 original R25 root/deletion-matching signatures, regenerates its positive pool targets and its actual short-core recovery outputs, and independently recomputes the SW of one associated actual receiver. It does not import the producer or read a producer-computed source certificate.

Exact-SHA workflow:
- Run `48075575295`, job `147509530303`;
- checkout/trigger SHA `80e49f21a51ce9216dabccf81f011c498f3056dd);
- SUCCESS, including fixed-point input SHA check, Python compile, source certificate, final checkout SHA equality and artifact upload.
- Report JSON SHA-256 `1232caa3da801e1c5b9bf11f8b55a32cc7601400de4e0b6a211dafafe1312b68`.
- Artifact `16173997130`, 1,916 bytes, ZIP SHA-256 `e76d6cd7288b87ae7be09c78b24c5e991971e01edf74194c532dd424d522e041`. The ZIP and JSON member were independently downloaded and rehashed; both matched the upload receipt / workflow log.

### 45.2 One-source reconstruction: source ID 0

The independently reconstructed source key is:
- `Q=(10,o0,o1));
- matching `{o2,o3}, {0,8}, {7,9}`;
- retained even cycle `(o10,o5,o6,o7,o8,o9,11,o4,6,5,4,3,2,1)`;
- `D_I=28), `K=W=91/47), `beta=13/188), `f_s=1/28).

From the original 19 R25 signatures, the only selected positive operation is root 10, support T, weight 1/2, matching deletion index 0, borrowing `{o2,o3}`. Replaying the complete forward operation gives exactly four distinct physical pool targets. Their pool IDs are `0,240,720,1200`, agreeing with the source row and all four source-0 rows in `pool_inverse_incidences`.

For each of these four pools, the checker independently enumerates all 36 inverse slots and verifies that source 0 is exactly one qualified inverse with `f_st=1/28). It recomputes `H=2501/6622), the inverse ledger identity `H+S0+SK+SW=1), both directed R25 cycles, their generated complete physical target keys, and the original signature weights. It obtains `h_t=1) and `rho_t=1) for each pool. Thus each pool withdraws `rho_t f_st=1/28), and
`ell_0=4/28=1/7).

### 45.3 Regenerated actual recovery edges and conservation

The checker independently rebuilds the short-core recovery operation from the source Q, matching and retained even skeleton. It selects the actual core borrowed pair `{0,8}` and regenerates four distinct directed receiver targets. It matches all four stored source-0 edge records by complete receiver physical key, root, borrowed pair, endpoint order, directed-output direction and operation kind; it also checks the complete source key, directed even cycle orientation, source mass and the receiver's unique qualified inverse-slot receipt.

The four regenerated edges have `pi=1/4). Each receives `ell_0*pi=1/28), so the actual stored source-0 edge weights sum to `1/7). The source-level residual is exactly zero:
`withdrawal 1/7 - actual restore 1/7 = residual 0`.

The checker also sums every actual recovery-edge row by complete receiver physical key and verifies the full receiver table's `Delta_t` and incoming-edge count for every receiver key. For one actual source-0 receiver, it independently recomputes all 36 inverse slots and its SW, obtaining `SW=16659157/83273190`; the sealed receiver's existing `Delta_t` is `1/14`.

### 45.4 Global totals: cross-sums, not global independent reconstruction

The report checks the exact sealed-ledger cross-sums:
- sum of the 5,760 stored source-loss rows: `1800720/3311`;
- sum of the 1,440 stored `rho_t H_t` pool rows: `1800720/3311`;
- sum of the stored actual recovery-edge restore rows: `1689840/3311`;
- difference: `1440/43`, exactly the stored source-loss mass for the 720 zero-ordinary-root long rows with no actual recovery edges.

These are explicitly cross-sums of the sealed source/pool/edge ledgers, not a claim that every source operation, all 1,440 pool inverse families, or every receiver's 36 inverse slots has been independently regenerated. The 720 no-edge rows and their `1440/43` mass remain OPEN for a complete restoration theorem.

### 45.5 Three real negative controls

All three run through the same checker predicates as the positive certificate:
1. Delete one of source 0's four actual recovery edges: rejected by the full directed edge-set comparison.
2. Replace one source-0 pool-incidence ID by a non-`P_s` pool: rejected by the source-to-pool association check.
3. Mutate the sample actual receiver's stored SW by `+1/1763`: rejected by the independent 36-slot SW recomputation.

All three report `true` in the uploaded certificate. The artifact was independently downloaded and its ZIP/JSON hashes verified.

### 45.6 Issue status and limits

- #55.2: PARTIAL. The actual edge ledger is independently re-summed into every receiver's `Delta_t` and incoming count, and one actual receiver's SW is independently rebuilt from 36 inverse slots. All 21,600 receiver inverse-slot/SW calculations remain OPEN.
- #55.3: PARTIAL. Source 0's withdrawal, four complete directed recovery edges, restore weights and zero residual are independently reconstructed. The global totals above are sealed-ledger cross-sums, not a 5,760-source independent operation replay.
- #55.4: PARTIAL. Source 0's four positive-R25 physical pool targets and four pool inverse incidences are independently reconstructed and matched. The full 1,440-pool / 5,760-source incidence relation remains OPEN.
- The 720 zero-root no-edge rows and `1440/43` unrecovered mass remain OPEN; no recovery is inferred from a row-sum identity.
- The arbitrary-n theorem remains OPEN. Issue #55 remains open and untouched. No issue was replied to or closed, and no main, CRIM, Draft PR #5, R63, or Gmail changes were made.

The main research verification Run `48075575097` on the same SHA was still QUEUED at this handoff update; the dedicated source-conservation workflow is independently green and does not claim main CI success.


### 45.7 Failed attempts retained in the execution history

The first workflow revisions are not counted as successful evidence:
- Run `48074960504` on `ef06857c02c4ced70898b76c7c646cc52adb6718` failed at checkout because the workflow expressions had an unintended literal backslash before `${{` expressions.
- Run `48075049062` on `22f4972b5b4744e68c26dc39abef44573ef78144` also failed at checkout for that same workflow-expression defect.
- Run `48075307473` on `9f85e7d3a83d1270744a456917a98128a53bbfe9` passed checkout, fixed-point download/SHA verification and Python compilation, then failed in the certificate with `NameError: key_json is not defined`; no final hash or artifact was produced.
- The missing serializer was added, and Run `48075575295` on `80e49f21a51ce9216dabccf81f011c498f3056dd` then passed the entire dedicated workflow and produced the independently verified artifact `16173997130`.

These failures remain failures; they are not overwritten by the successful run.


### 46. Structurally distinct source 1440: independent R25 pool and R52 restoration reconstruction

The starting branch tip for this continuation was verified as
`a463bcfe856e99b3aaf9568117fb3cbfd9ff8fd2`; its HANDOFF blob matched the
branch's current file. The prior §45 source-0 evidence was retained and not
recomputed. The fixed-point ZIP was independently downloaded again:
5,675,657 bytes, SHA-256
`936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4`.
Its JSON member was 326,372,621 bytes, SHA-256
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.

A genuinely different long source was selected: source ID 1440. Its complete
source key is:
```text
Q=(10,o10,1,2,3,4,5,6,o4,11,o5,o6,o7)
M={(o8,o9),(0,8),(7,9)}
retained_even={(o0,o1,o2,o3)}
```
The independent R21 recomputation gives
`D_I=88`, `K=51/47`, `W=66/47`, `beta=3/188`,
`f_s=1/88`, and sealed source loss `1/22`. The selected positive
R25 signature is still root 10, support T, per-direction weight 1/2.
This is not the long-recovery root: under the R52 §3 definition
`G_s={v in Q: v and both cyclic neighbours are ordinary}`, the unique
ordinary root is `o6`.

#### 46.1 Forward source-to-pool reconstruction

The checker independently regenerates the 19 R25 root/deletion-matching
signatures from the six C5 profiles and their exact weights, then replays
the complete source Q, matching and retained even skeleton. The four
distinct full physical pool keys map to pool IDs
`95,119,120,121`, exactly matching source 1440's P_s association.

#### 46.2 Reverse pool-to-source reconstruction

For each of those four pool physical keys, the checker enumerates all 36
inverse slots and independently recomputes endpoint legality, K/W qualification,
and exact rational weights. Each pool has 16 qualified inverse sources.
It constructs a unique map from all 5,760 complete source keys, then matches
every qualified slot against that map and compares the complete 16-ID set
against both `pool_keys.inverse_source_ids` and
`pool_inverse_incidences`, including each incidence's full source key and
component/block/direction receipt. Each of the four pools contains source
1440 exactly once.

Each pool recomputes:
- `H=2501/6622`, `S0=12/47`, `SK=3/47`,
  `SW=94357/311234`;
- the two directed R25 cycles and their full generated physical target keys;
- `h=1`, `rho=1`, and the inverse-ledger identity
  `H+S0+SK+SW=1`.

Thus source 1440's exact pool withdrawal is
`4*(rho*f_st)=4/88=1/22`. This is a four-pool local reconstruction, not
the complete 1,440-pool/5,760-source incidence proof.

#### 46.3 R52 long-ordinary recovery reconstruction

Using the R52 §3 ordinary-root rule rather than the sealed edge rows, the
checker derives the unique `G_s={o6}`. For each of the three source matching
pairs it regenerates both endpoint attachment patterns and both directed
outputs, producing 12 distinct complete receiver physical keys. The 12
generated identities match all 12 stored source-1440 recovery records by
root, borrowed pair, endpoint order, direction, operation kind and full
receiver key. The directed receiver even-cycle orientation and each stored
receiver inverse-slot receipt are independently checked against all 36
recomputed slots of that receiver.

The source's equal per-exit allocation is `pi=1/12`; each edge restores
`(1/22)/12=1/264`. The 12 actual edge weights sum to `1/22`, so the
source-level residual is exactly zero.

#### 46.4 Negative controls

The same association and edge-set predicates reject all six mutations:
- missing forward P_s association;
- duplicate forward P_s association;
- missing reverse pool-to-source association;
- duplicate reverse pool-to-source association;
- wrong complete recovery target physical key;
- wrong directed recovery orientation.

#### 46.5 Exact-SHA CI and uploaded artifact

The independent checker is
`research/round62_source_conservation_audit/audit_r62_source1440.py`;
the exact-SHA workflow is
`.github/workflows/narayanan-r62-source1440-conservation.yml`.

The checker and workflow were committed on the research branch in commits
`9a6da788546e8613124be386dae55a4d1bf5157f`,
`cf9aad80c809f9cab79fe0f575327dcae0d4be6d`, and the R52-root-definition
correction `c1159a513d289e14157976b454b593c48ad50675`.

Final dedicated run:
- Run `48090241123`, job `147561585904`, SUCCESS;
- trigger SHA and actual checkout SHA both
  `c1159a513d289e14157976b454b593c48ad50675`;
- Python 3.12 setup, `py_compile`, fixed-point SHA check, source-1440
  reconstruction, exact checkout-SHA check, and artifact upload all SUCCESS;
- report JSON SHA-256
  `20484f295a00c19cc0defb504f1fbeebb68cc07500eaeeb1cfbd8940b832bec9`.

Artifact `16181745147` was independently downloaded and rehashed:
- ZIP: 2,420 bytes, SHA-256
  `5933c123cbf7f6a405c2a4cf7604ad1641a19ab8967e9c847cfcd5eca0ee1983`;
- JSON: 3,583 bytes, SHA-256
  `20484f295a00c19cc0defb504f1fbeebb68cc07500eaeeb1cfbd8940b832bec9`;
- log: 2,557 bytes, SHA-256
  `1c137631558a92a593f3a79061b9aa66c6a2185bf7d6bd29ab61844ced2a4aed`;
- SHA receipt: 104 bytes, SHA-256
  `4597cad97bad0698faad099105e4e001b76bcd1a8a79003df5370223afa75a39`.

For source 0's earlier artifact `16173997130`, the independently
downloaded ZIP is 1,916 bytes with SHA-256
`e76d6cd7288b87ae7be09c78b24c5e991971e01edf74194c532dd424d522e041`;
its JSON member is 7,845 bytes with SHA-256
`1232caa3da801e1c5b9bf11f8b55a32cc7601400de4e0b6a211dafafe1312b68`.
This clarifies the ZIP size versus the JSON member size.

Main CI is kept separate from this dedicated Python certificate. The earlier
main research run `48075575097` on `80e49f21...` is now completed SUCCESS,
including its Lean step. The main research run `48090241140` for the newer
checker commit `c1159a5...` was still QUEUED at this handoff update. The
source-1440 dedicated workflow does not run Lean and makes no Lean claim.

#### 46.6 Scope and issue status

This closes only the source-1440 finite reconstruction and its exact
source-level conservation. It does not close the global 21,600 receiver
inverse-slot/SW calculations, the complete pool-source incidence relation,
the 720 zero-ordinary-root long rows and their `1440/43` open mass, or the
arbitrary-size theorem. Issue #55.3 and #55.4 remain PARTIAL and open; no
issue was replied to or closed. No main, CRIM, Draft PR #5, or R63 changes
were made.

For the new personal GitHub notifications, only the three failed source-0
workflow notices corresponding to Runs `48074960504`, `48075049062`,
and `48075307473` were read and archived, since those failures are now
explicitly recorded in §45.7. The previously checked notification batch was
not rescanned; no other mail was archived or deleted.


### 47. Exhaustive finite R25 signature classification and all-source/all-pool incidence reconstruction

#### 47.1 Starting point, immutable input and exact finite domain

Starting branch HEAD was verified as
`657fdf6eedb5ebf999035b7c021528781db274c4`; §46 was read and retained.
The immutable fixed-point input was not regenerated:
- JSON SHA-256:
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- domain: 5,760 source rows, 1,440 physical pool keys, 23,040 stored
  pool/source incidence rows.

No source-0 or source-1440 certificate was rerun. The previous source-1440
receipt remains `pi=1/12`; the earlier conversational table's `1/6`
was a typo and is not used.

#### 47.2 Original R25 root/deletion-matching signature derivation

The checker independently regenerates the six C5 support cycles
`T,U,V,W,X1,X2`, their declared positive root weights, the induced F-edge
graph on each support after root deletion, and every perfect matching of the
four remaining vertices. It rejects non-unique deletion matchings and
duplicate root/matching keys. This yields exactly 19 distinct signatures:

| Support | Positive roots | Signature count |
|---|---|---:|
| T | 9, 10 | 2 |
| U | 9, 10 | 2 |
| V | 7, 9, 10 | 3 |
| W | 6, 8 | 2 |
| X1 | 4, 5, 9, 10, 11 | 5 |
| X2 | 5, 7, 9, 10, 11 | 5 |
| Total | | 19 |

For each of the 5,760 source rows, the checker recomputes its R21 metrics
from the full source key, enumerates every root rotation and matching pair,
looks up the independently derived residual deletion signature, and
regenerates all four full physical R25 target keys. It does not use the
stored `selected_positive_roots`, `P_s_pool_ids`, or incidence rows as
generation inputs.

Finite-population result: all 5,760 sources have exactly one positive
operation, and all 5,760 operations are the same signature:
root 10, support T, deletion matching `{(0,8),(7,9)}`, per-direction
weight `1/2`. This signature accounts for 5,760 source rows, 23,040
source-to-pool incidences, and 2,880 directed pool-direction rows.
Each of the other 18 derived signatures has zero source hits and zero
pool-direction hits in this finite source population. The existence of
those signatures in the R25 signature system is not mistaken for an actual
incidence in this fixed point.

#### 47.3 Full forward and reverse physical-key reconstruction

The forward pass independently rebuilds four distinct complete physical
pool keys for every source and joins those keys to the unique 1,440-key pool
map. It checks the resulting four pool IDs against the stored source row
only after generation.

The reverse pass independently enumerates all 36 inverse slots for every
one of the 1,440 complete pool keys, recomputes endpoint legality and exact
K/W qualification, and maps every qualified inverse back to a unique
complete source key. It checks all 16 qualified sources per pool against
both stored inverse-source lists and incidence rows. For every incidence it
also checks the complete source key, complete pool key, component/block/
direction identity, borrowed block, endpoint legality, K/W qualification,
`D_I,K,W,beta,f_st`, and the P_s membership flag.

The complete pair sets are identical:
- forward source-to-pool pairs: 23,040;
- reverse pool-to-source pairs: 23,040;
- canonical forward pair SHA-256:
  `fe5cbd1d737721bf2cf33060278f444f0c5efdb5115728b6b9d6afcb17c4edca`;
- canonical reverse pair SHA-256: the same value.

All 5,760 source keys and 1,440 pool physical keys are unique. Every source
has exactly four regenerated pool keys; every pool has exactly 16 qualified
inverse sources. The pool classification is uniform across all 1,440 keys:
support T, root 10, weight 1/2, 16 qualified sources and 16 incidence rows.

The checker recomputes every pool's 36-slot H/S0/SK/SW ledger, derives
`h_t` from the two actual directed R25 records, derives `rho_t`, and
checks the exact inverse-ledger identity. It then recomputes every source's
withdrawal from its four regenerated P_s keys and those pool rho values.
All 5,760 source-loss rows match the recomputed exact rationals.

#### 47.4 Structural profile and the 720-row obstruction

The raw source-key profile is:
- Q length 3, D_I=28: 2,880 sources;
- Q length 13, D_I=86: 1,440 sources;
- Q length 13, D_I=88: 1,440 sources.

Independently applying the R52 ordinary-root definition
`G_s={v in Q: v and both cyclic neighbours are ordinary}` gives:
- Q length 3, G_s=0: 2,880 short sources (their recovery operation is the
  separate short-core branch);
- Q length 13, G_s=0: 720 long sources;
- Q length 13, G_s=1: 1,440 long sources;
- Q length 13, G_s=2: 720 long sources.

The independently derived 720 zero-root long source IDs exactly match the
sealed zero-root family. Their pool withdrawals remain positive and sum to
`1440/43`; the recomputed withdrawal across all 5,760 sources is
`1800720/3311`.

This settles the finite source-to-pool side of #55.4. It does not create
R52 recovery exits for the 720 zero-root rows. In fact, the result isolates
the obstruction: every zero-root row still has the same four positive
root10/T pool targets and contributes to the withdrawal ledger, but its
R52 ordinary-root set is empty. The unrecovered `1440/43` therefore
remains OPEN.

#### 47.5 Five real negative controls

The positive source/pool relation and directed physical-key acceptance
predicates were reused for all mutations:
1. missing forward source-to-pool association: rejected;
2. duplicate forward association: rejected;
3. missing reverse pool-to-source association: rejected;
4. duplicate reverse association: rejected;
5. reversed directed even-cycle target, modulo rotation only: rejected as a
   wrong complete physical target.

All five controls are reported true in the certificate.

#### 47.6 Exact-SHA workflow, main CI and artifact

New checker:
`research/round62_source_conservation_audit/audit_r62_full_source_pool.py`.

Exact-SHA workflow:
`.github/workflows/narayanan-r62-full-source-pool.yml`.

Commits:
- checker: `f77e3d2b68be6ce3c2eac07e6afcf4118754fca3`;
- workflow: `92da24d46343ca729593a0e5ce8d4aed3190b1f7`;
- workflow activation checkpoint: `91888ebd8c6631769162967fb7a0cbb713dbacc0`.

Dedicated workflow Run `48096902245`, job `147585387238`: SUCCESS.
The log proves trigger SHA and actual checkout SHA both equal
`91888ebd8c6631769162967fb7a0cbb713dbacc0`. Python 3.12.16 setup,
both `py_compile` steps, immutable input download/SHA verification,
full 5,760-source/1,440-pool reconstruction, exact checkout SHA check and
artifact upload all succeeded.

Report JSON SHA-256:
`387852915cabe06b2dda793669590f3308f45671d899d044fe865531f4e124d0`.

Artifact `16183198192` was independently downloaded and rehashed:
- ZIP: 2,895 bytes, SHA-256
  `96f16887a8686c380450ce561db12cc684ef1750874a548a2f673a36086740e5`;
- report JSON: 8,543 bytes, SHA-256
  `387852915cabe06b2dda793669590f3308f45671d899d044fe865531f4e124d0`;
- log: 4,981 bytes, SHA-256
  `b1117a63b118c3a79c8e3be258b5d865b67bfb6fd82f7e60359e69de9c17f55f`;
- SHA receipt: 104 bytes, SHA-256
  `75aedb8e9ee203eb31f3688faee35f7f5c300ed05e92df6bef90e7ce8d425dda`.

The main research verification Run `48096902279` on the same triggering
SHA was still QUEUED at this handoff update. The dedicated source-pool
workflow does not run Lean. No Lean success or formalized theorem is
claimed for this checkpoint.

#### 47.7 Scope and issue status

The full finite source-pool incidence relation in the sealed 5,760/1,440
fixed point is now independently reconstructed in both directions, with
exact physical-key joins, source-loss recomputation and mutation controls.
This is finite evidence, not a statement about arbitrary graphs or
unbounded n.

#55.4's finite source-pool association obligation is addressed by this
certificate. #55.3 remains PARTIAL because this checker does not independently
reconstruct every R52 actual recovery operation or prove restoration for the
720 zero-root rows. The 21,600 receiver inverse-slot/SW computations also
remain OPEN. The `1440/43` open mass and the arbitrary-n theorem remain
OPEN. Issues #53–#57 were read only; none was replied to, edited or closed.
No main, CRIM, Draft PR #5, or R63 changes were made.

No new personal GitHub notification for this repository appeared in the
inbox search after the prior archive pass; no mail was archived, deleted or
sent in this continuation.


#### 47.8 Main CI follow-up status

After the §47.6 write, a status poll showed main research verification Run
`48096902279` on the exact checker/workflow SHA
`91888ebd8c6631769162967fb7a0cbb713dbacc0` had advanced from QUEUED to
IN_PROGRESS. Its checkout, revision/hash recording and notation checks were
complete; `leanprover/lean-action@v1` was IN_PROGRESS. No Lean conclusion
was available at this poll, so no Lean pass is claimed.

The subsequent HANDOFF-only commit `8b7d9ced42d9bc0925648b342ea990945b6703e0`
triggered main research verification Run `48097502377`, also IN_PROGRESS
at the follow-up poll. The dedicated Python source-pool workflow remains
Run `48096902245` SUCCESS on its exact SHA; it is not a Lean run.


## 48. Paired core-root I-splice candidates for four zero-root long sources — 2026-12-08

### 48.1 Structural obstruction and alternative root class

The R52 long repair uses
`G_s={v in Q: v and both cyclic Q-neighbours are ordinary}`.
For the 720 long rows with `G_s=empty`, this particular operation has no
root. This is a statement about the R52 ordinary-root selector, not a proof
that every F-legal I-splice is absent.

A different sufficient local condition is available in the fixed graph:
if a source matching contains a pair `{a,b}` of ordinary vertices, then
both attachment patterns at any chosen Q-root `v` are F-legal, because
each ordinary endpoint is F-adjacent to every distinct ordinary or core
vertex in Q. In particular, a core root can be used even when `G_s` is
empty. This only establishes graph legality. It does not by itself establish
a useful receiver column or capacity; those must be checked by complete
directed physical key and all inverse slots.

### 48.2 Four-source witness, not a 720-row sweep

A targeted witness was built from the four already identified zero-root
long rows `3240,3264,4302,4806`. No source-0, source-1440, full #55.4
association, or 720-row candidate sweep was rerun. Each of these four rows
has `|Q|=13`, `D_I=86`, `f_s=1/86`, four positive R25 pools, and
source loss `ell_s=2/43`. Each has `G_s=empty`, but its matching contains
an all-ordinary pair:
- sources 3240 and 4302: `{o8,o9}`;
- sources 3264 and 4806: `{o6,o9}`.

The first pair is spliced at core root 1; the second at core root 4.
The root is in Q, the borrowed pair is disjoint from Q, and the two
attachment endpoints are checked directly in F. For each pair of source
rows, opposite endpoint orders and opposite output directions produce
the same complete directed receiver key.

### 48.3 Receiver A: sources 3240 and 4302

Complete receiver key:
```json
{"root":1,
 "odd_cycles":[[1000,1001,1002,1003,1004],[1005,1006,1007,1008,1009],
               [1010,1011,1012,1013,1014],[1015,1016,1017,1018,1019]],
 "even_cycles":[[["o",0],["o",1],["o",2],["o",3]],
                [["o",10],["o",8],["o",9],2,3,4,5,6,["o",4],11,
                 ["o",6],["o",7],10,["o",5]]],
 "matching":[[0,8],[7,9]]}
```

- Source 3240: predecessor `o10`, borrowed pair `(o8,o9)`,
  successor `2`, endpoint order `(o8,o9)`, output direction 0.
- Source 4302: predecessor `2`, borrowed pair `(o8,o9)`,
  successor `o10`, endpoint order `(o9,o8)`, output direction 1.

Both operations are F-legal. The receiver's 36 inverse slots were
independently rebuilt. The source identities, with Q compared modulo
cyclic rotation only, match exactly two qualified slots:
`(component=1, block=12, direction=0)` for 3240 and
`(component=1, block=12, direction=1)` for 4302. Both have
`D=86, K=51/47, W=129/94, beta=3/188, f=1/86`.

The full column partition is:
- `H=2153/5676`, `S0=27/94`, `SK=9/94`;
- `SW=63413/266772`;
- existing actual incoming `Delta=0`;
- the two candidate sources demand `4/43`, leaving
  `38597/266772` of SW.

The key is not one of the 1,440 active pool keys and is absent from the
stored actual-recovery receiver/edge sets.

### 48.4 Receiver B: sources 3264 and 4806

Complete receiver key:
```json
{"root":4,
 "odd_cycles":[[1000,1001,1002,1003,1004],[1005,1006,1007,1008,1009],
               [1010,1011,1012,1013,1014],[1015,1016,1017,1018,1019]],
 "even_cycles":[[["o",0],["o",1],["o",2],["o",3]],
                [["o",10],1,2,3,["o",6],["o",9],5,6,["o",4],11,
                 ["o",7],["o",8],10,["o",5]]],
 "matching":[[0,8],[7,9]]}
```

- Source 3264: predecessor `3`, borrowed pair `(o6,o9)`,
  successor `5`, endpoint order `(o6,o9)`, output direction 0.
- Source 4806: predecessor `5`, borrowed pair `(o6,o9)`,
  successor `3`, endpoint order `(o9,o6)`, output direction 1.

Both operations are F-legal. The receiver's 36 inverse slots were
independently rebuilt. The source identities match exactly two qualified
slots: `(component=1, block=12, direction=0)` for 3264 and
`(component=1, block=12, direction=1)` for 4806. Both have
`D=86, K=51/47, W=129/94, beta=3/188, f=1/86`.

The full column partition is:
- `H=93/301`, `S0=12/47`, `SK=15/94`;
- `SW=7813/28294`;
- existing actual incoming `Delta=0`;
- the two candidate sources demand `4/43`, leaving
  `5181/28294` of SW.

This key is also outside every active pool and absent from the stored
actual-recovery receiver/edge sets.

### 48.5 Proposed source allocation and mutation controls

For this four-source witness, each source assigns `pi=1` to its one
selected receiver edge. Its proposed restoring weight is therefore
`ell_s*pi=2/43`; its source-level residual after this single edge is zero.
Each new receiver receives two such edges, total demand `4/43`. The two
receiver keys are distinct, and the per-column SW checks above include the
competition between the two candidate sources sharing each target.

Four same-predicate negative controls reject:
1. missing one source-to-column assignment;
2. duplicate source-to-column assignment;
3. reversing the complete directed target cycle (rotation is normalized,
   reversal is not);
4. changing the inverse-slot direction receipt.

This is a concrete candidate allocation on two new physical columns, not
yet a globally accepted R50 reroute. The witness only accounts for these
four source rows (combined candidate mass `8/43`). It does not exclude
additional operation families outside the sealed source ledger, nor does
it prove a reusable pairing for the remaining 716 zero-root rows.

### 48.6 Checker, exact-SHA workflow and scope

The targeted checker is
`research/round62_source_conservation_audit/audit_r62_zero_root_core_splice.py`;
the dedicated workflow is
`.github/workflows/narayanan-r62-zero-root-core-splice.yml`.
The local run used the sealed fixed-point JSON SHA-256
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`,
reconstructed the two target keys, all 72 inverse slots, exact column
partitions and four negative controls successfully. The exact-SHA workflow completed successfully; its receipt and
independently rehashed artifact are recorded in §48.7 below. The dedicated
workflow is Python-only and provides no Lean evidence.

The checker is Python-only and does not run Lean. No Lean claim is made.
The 716 remaining zero-root sources, all-source candidate-column competition,
global actual-edge/SW accounting, the 21,600 receiver columns, and the full
`1440/43` remain OPEN. The arbitrary-n theorem remains OPEN. Issues
#53–#57 were read only and not replied to or closed. No main, CRIM, Draft
PR #5, or R63 changes were made.


#### 48.7 Exact-SHA CI and artifact receipt

Dedicated workflow Run `48101781578`, job `147602738173`: SUCCESS.
The trigger SHA and actual checkout SHA both equal
`69b2a19710fa1c32948ec790c4f73b7f53da3a46`. The actual log confirms:
fixed-point input SHA check, Python 3.12 setup, `py_compile`, both
candidate receiver reconstructions, all four mutation controls, final
checkout SHA check, and artifact upload succeeded.

The report JSON SHA-256 is
`ad2c7326aeab00b796fa86766e52d22e39bb947f0fddc5e037c91baceee995a0`.
Artifact `16186653013` was independently downloaded and rehashed:
- ZIP: 3,265 bytes, SHA-256
  `f6cae93c854825212ecce003826233eda8b489034a8538c043717ad3eaeab48a`;
- JSON: 10,112 bytes, SHA-256
  `ad2c7326aeab00b796fa86766e52d22e39bb947f0fddc5e037c91baceee995a0`;
- log: 4,596 bytes, SHA-256
  `d2c88b7cbf6268a639f55c407e9f9988ccbcaec1a7781ba66f82cf0b245ed8f8`;
- SHA receipt: 102 bytes, SHA-256
  `a513d366e7a29c6274fce498296be8a4cb23d48056ca8010ef689fd2d34f537e`.

Main research verification Run `48101781581` on the same commit was
QUEUED at the follow-up poll. The dedicated workflow does not invoke Lean;
no Lean result or formalized theorem is claimed.

#### 48.8 Unintended existing source-0 workflow path trigger

The existing source-0 workflow
`.github/workflows/narayanan-r62-source-conservation.yml` has a broad
path filter on `research/round62_source_conservation_audit/**`. Adding
the targeted checker under that directory unintentionally matched this
filter. This automatically started source-0 workflow Run `48101347029`
(SUCCESS) on the initial checker-file commit and queued a second source-0
run `48101781350` on the later checker checkpoint; the latter was
IN_PROGRESS at this handoff update. Neither was manually dispatched.
This was an unintended CI path-filter side effect, not part of the new
core-root witness. No source-0 or source-1440 code/data was edited.
Do not make further commits under that directory during this continuation,
because they may trigger the broad source-0 workflow again. The in-progress
run is left untouched; no rerun action was requested or issued.



## 49. Root-2 pairing: exact-SHA seven-mutation run and downloaded artifact — 2026-12-09

### 49.1 Exact source and dedicated Python run

The branch continuation's checker commit is
`bf856f54f3becae9c35196161e968037f307f577`. Dedicated v3 workflow Run
`48292609242`, job `148263713390`, completed SUCCESS. The job log records
both checkout and trigger SHA as exactly
`bf856f54f3becae9c35196161e968037f307f577`. CPython was `3.12.16`;
`py_compile`, sealed-input SHA verification, the complete 720-row / 1,440
column rebuild, final checkout-SHA check, and artifact upload all succeeded.

The run's actual report log lists all seven mutation controls as rejected,
with these reasons:

- missing source: `target must have exactly two reverse-orientation sources`;
- duplicate source: `duplicate source-to-target association`;
- wrong root: `wrong complete directed physical target`;
- wrong orientation: `wrong complete directed physical target`;
- wrong inverse direction: `wrong inverse direction receipt`;
- wrong SW: `receiver inverse-column exact ledger mismatch`;
- wrong source pi: `source outgoing pi does not sum to one`.

This is a dedicated Python certificate run, not Lean and not a proof of the
arbitrary-n theorem. The seven controls were executed by this exact run; do
not rerun them merely to reconfirm this receipt.

### 49.2 Artifact independently downloaded and rehashed

Artifact `16278882994` was downloaded through the GitHub artifact endpoint
and independently hashed from the downloaded ZIP bytes:

- ZIP size: 100,601 bytes;
- ZIP SHA-256: `56efe44ddfb3480b43f46c86bfe4995ca32535a674e8a9ade678d0faece511cf`,
  matching the Actions upload digest;
- `r62-zero-root-pairing.json`: 3,035,731 bytes, SHA-256
  `8a7708e387037a6a09aee3bb981105ade84b152251fbc504e2793d33d08f967e`;
- `r62-zero-root-pairing.log`: 7,822 bytes, SHA-256
  `d58cb59c8333a9a4c62722f41f28e3eed584b5cbac79a962d8f76882a4f1c0c3`;
- `r62-zero-root-pairing.sha256`: 98 bytes, SHA-256
  `8f86934b46d64ad46ba0a5f436ff3620767cc86d5f5356b88d4d1b4ea0ddac40`.

The report itself records the seven rejection reasons above. The report's
finite flow fields state 720 rows, 360 pairs, 1,440 columns, 2,880 directed
source-to-receiver edges, and equal aggregate withdrawal/restoration
`1440/43`. Those are outputs of this finite checker and are not yet accepted
as a globally complete restoration proof: structural claims in §49.3 below
still require correction or explicit UNVERIFIED status, and all external
receiver competition remains outside this run's scope.

### 49.3 Structural claims still not certified by this artifact

Inspection of the exact committed checker and the downloaded report found:

1. The report's `Q_templates.A/B` strings are literal constants. Although the
   loop verifies every raw source Q is an F-cycle and checks its core
   subsequence and binary ordinary/nonordinary pattern, it does not derive
   the displayed complete A/B words from the source rows and independently
   test every displayed word edge. The report template strings therefore
   remain unverified labels, not a generated structural certificate.
2. `target_odd_cycle_count` is hard-coded as 4. The target builder inserts
   `SAT` directly, and the report does not count odd cycles from every
   generated complete physical target.
3. `f_connected()` starts with `range(12)` and the four SAT cycles. It omits
   all ordinary vertices from its vertex set and does not construct their
   F-incidences. Its `True` value is not a connectivity proof for the full
   graph.
4. The prose excluding old S/C/P and modern A/P/B operations is hard-coded;
   no executable enumeration of those operation families and their complete
   outputs is performed. Mark this exclusion UNVERIFIED until an executable
   source/target coverage proof is supplied.
5. The current finite report still does not prove the complete directed target
   key universe, the full old/new target intersection, or all-source
   competition across all 21,600 receiver columns and actual recovery edges.

Accordingly, `1440/43` is a finite checker aggregate, not an accepted
closed global restoration result. No Lean execution or arbitrary-n theorem
is established here.

### 49.4 Immediate structural repair checkpoint

The next code revision must derive the two directed Q template words from
actual rows, retain each direction separately, and check every cyclic F-edge
on those reconstructed words. It must derive each target's odd-cycle count
from the complete generated target payload. The connectivity routine must
construct the complete graph vertex set, including every ordinary vertex
appearing in the sealed input and the ordinary universe specified by the
model, and add/check all F-edges under the actual `core.F` relation before
running a graph traversal. If the complete graph is disconnected, report the
actual component partition as a counterexample instead of returning a
hard-coded conclusion. The S/C/P and A/P/B exclusion is to be reported as
UNVERIFIED unless the checker actually enumerates the operations, their
complete outputs, and the competing target keys.

The seven-mutation run above is sealed evidence and is not to be rerun merely
for confirmation. Any structural repair must use a new exact SHA and a new
focused run. Keep changes under `research/round62_zero_root_pairing/` to avoid
the broad source-0 path trigger. Main, CRIM, Draft PR #5, Claude issues and
R63 remain untouched.



## 50. Data-derived Q words, odd-cycle census and full finite F-graph connectivity — 2026-12-09

### 50.1 Implementation checkpoint

The structural checker was revised in
`research/round62_zero_root_pairing/audit_r62_zero_root_pairing.py`:
- removed the hard-coded `PATTERN_A/PATTERN_B` word selectors; the two directed
  word classes are now derived from the 720 raw source Q rows;
- retained representative raw directed Q words and their binary ordinary /
  core patterns in the report, with counts derived from the input;
- checked every cyclic edge of every raw Q against `core.F` (13 edges per
  source row);
- derived the odd-cycle count histogram from every generated complete target
  payload and checked each reported odd cycle has odd length and every edge is
  in `core.F`;
- replaced the incomplete connectivity helper with a graph built from the
  twelve core vertices, all twenty satellite vertices, and every ordinary
  atom recursively present in the sealed input. Every unordered vertex pair
  is tested with `core.F`, and connectivity is reported from an actual DFS
  component partition;
- replaced the old S/C/P and A/P/B prose conclusion with explicit
  `status=UNVERIFIED`, because no executable enumeration of those operation
  families and their complete outputs is present.

Code commits after the §49 evidence checkpoint:
- `f90f65f4e0ee017dd3969e7099bb5564bdd623f7`: structural computation changes;
- `28e5e8c6c6b5660e52ee03d42e986bd9fe03a25c`: report-field cleanup.

### 50.2 Independent recomputation from the sealed input

The downloaded fixed-point input used by the exact-SHA workflow is
`r62-t10-independent-fixed-point.json`, 326,372,621 bytes, SHA-256
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.
A separate read of this input gives:

- 720 raw zero-ordinary-root directed Q rows;
- two derived ordinary/core word-pattern classes, 360 rows each;
- 60 distinct actual labelled Q words within each pattern class (the
  representative raw words are recorded by the revised checker rather than
  substituting a fabricated fixed template string);
- all 720 Q cycles have 13 cyclic F-edges each, for 9,360 edge checks;
- the sealed input contains 11 distinct ordinary atoms: `o0,o1,o2,o3,o4,o5,o6,o7,o8,o9,o10`;
- the full finite F graph has 43 vertices (12 core + 20 satellite + 11
  ordinary), 232 edges, and one connected component of size 43 under the
  `core.F` relation.

The full graph connectivity result is therefore positive for this explicit
43-vertex finite model. It does not establish connectivity for an arbitrary
input graph or arbitrary n.

### 50.3 Focused CI state and remaining proof boundary

The v3 exact-SHA workflow was triggered by the structural code change:
Run `48295763957`, workflow
[Narayanan R62 root-2 zero-root pairing and column certificate v3](https://github.com/hang4309/open-math-research/actions/runs/48295763957).
At the time of this handoff edit, its job was QUEUED; no CI success is claimed
for the structural revision yet. The earlier §49 seven-mutation run remains
the sealed successful receipt and is not rerun as part of this change.

The odd-cycle census is over the actual finite generated target payloads;
the old S/C/P and modern A/P/B competing-operation exclusion remains
UNVERIFIED. Full old/new directed target-key coverage, cross-source and
external competition over all 21,600 receiver columns, actual restoration
edges, and the arbitrary-n theorem remain OPEN. In particular, the earlier
`1440/43` aggregate is not promoted to a globally closed restoration proof.

The structural code changes stay under `research/round62_zero_root_pairing/`;
no new file was written under the broad source-0 trigger directory. Main,
CRIM, Draft PR #5, Claude issues and R63 remain untouched.


## 51. Structural run receipt and external-competition boundary — 2026-12-09

### 51.1 Exact-SHA structural run

The branch tip before this section was
`9ed183cc2572bee260f6a936166133a1fdbccc63`. The structural code revision
actually executed by the dedicated v3 workflow is
`28e5e8c6c6b5660e52ee03d42e986bd9fe03a25c`; this is the workflow's
`head_sha`, and must not be described as the handoff/documentation tip.

Run [48295763957](https://github.com/hang4309/open-math-research/actions/runs/48295763957),
job `148274611181`: SUCCESS. The run's exact checkout and trigger SHA are
`28e5e8c6c6b5660e52ee03d42e986bd9fe03a25c`. The job log confirms input
SHA `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`,
Python 3.12.16, both py_compile steps, full pairing reconstruction, exact
checkout check, and artifact upload.

Artifact `16280166914`, name
`narayanan-r62-zero-root-pairing-28e5e8c6c6b5660e52ee03d42e986bd9fe03a25c`,
reported size 101,255 bytes and upload digest
`a5b6bb4a659ef500c0d1177012feb4bbb5fa9421a154f65963393a731aab8d0b`.
It was independently downloaded. ZIP size is 101,255 bytes and recomputed
SHA-256 exactly matches the upload digest. Members:
- `r62-zero-root-pairing.json`: 3,038,483 bytes,
  SHA-256 `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`;
- `r62-zero-root-pairing.log`: 8,660 bytes,
  SHA-256 `3b8ed53219f309a9a0c2388b46a18b4eb35a048d9a4c4e24561b3d3c12bc7cb6`;
- `r62-zero-root-pairing.sha256`: 98 bytes,
  SHA-256 `addc5716499eff6ba8efeafa52610f35b48baa84546384232748be0acb8d925b`.

The JSON reports 720 raw Q rows, 9,360 cyclic Q-edge checks, 1,440
generated target keys, 28,800 odd-cycle-edge checks, odd-cycle histogram
`{4:1440}`, and a 43-vertex/232-edge finite F graph with one component of
size 43. These are finite sealed-model computations only. The old S/C/P and
modern A/P/B competing-operation exclusion is explicitly
`UNVERIFIED`. The JSON field `existing_actual_Delta=0` is a stored value,
not an independently reconstructed proof of zero external competition.

### 51.2 First remaining obligation: external competition by full physical key

The next task is not to rerun the structural checker or the seven mutation
controls. Build a bounded, reproducible independent audit of the existing
operation definitions and the 1,440 complete candidate physical keys.
Preserve the complete key tuple (root, odd-cycle family, even-cycle family,
matching) and directed cycle orientation; do not collapse reversal into
rotation. For each operation family, record the raw source, operation choice,
actual generated output, normalized full key, direction, and whether it
intersects a candidate key. Report distinct-key collisions and same-key
directional multiplicity separately.

The audit must derive the operation outputs from the actual S/C/P and A/P/B
definitions already in the repository, not from the prose exclusion in the
report. First identify a finite structural bound on operation choices from
those definitions and the sealed 43-vertex model; enumerate only that bounded
choice space. If the definitions or source ledger are insufficient to bound
the domain, state the missing definition/input explicitly rather than starting
an unbounded search. A concrete same-physical-key competitor is a counterexample
to the claimed exclusion and must include both complete directed witnesses.

### 51.3 Capacity and proof boundary

The per-candidate inverse-column ledger currently reports
`SW=3271/20210`, candidate incoming `1/43`, and nominal remainder
`2801/20210`. This is not a complete capacity proof while external
operation families and their incoming flow are unaccounted for. Do not use
`existing_actual_Delta=0` as evidence. The next audit must either compute
all actual competing source-to-target edges and their exact rational weights
for each full directed physical key, or provide a structural proof that no
such edges exist in the bounded domain. If neither is achieved, retain the
unresolved external mass as an explicit unknown and do not claim the 1,440
columns have spare capacity.

Keep three scopes separate:
1. the explicit 43-vertex finite candidate graph and its verified connectivity;
2. the complete finite receiver SW ledger, including external competing
   operation families and actual recovery edges (still OPEN);
3. the arbitrary-`n` Narayanan inequality (still OPEN; no Lean theorem or
   general proof follows from this finite audit).

No structure or seven-control rerun is requested. Continue only on
`narayanan-01-20261201`, under
`research/round62_zero_root_pairing/` for new audit code, to avoid the broad
source-0 path trigger. Main, CRIM, Draft PR #5, R63, and Claude issues remain
untouched; no mail activity.


## 52. Bounded external-competition audit for the 1,440 root-2 keys — 2026-12-09

### 52.1 Inputs and reproducible implementation

A new independent auditor was added at
`research/round62_zero_root_pairing/audit_r62_external_competition.py`
(Git blob `e50fd4561c96c9db20a693e31abc29d5dd08b404`) and dedicated
workflow `.github/workflows/narayanan-r62-external-competition.yml`.
It is outside the broad source-0 trigger directory. The script does not import
the root-2 producer/checker and independently normalizes full directed
physical keys: directed cycles are identified only under cyclic rotation,
reversal remains distinct, matching endpoint order is normalized, and root,
odd-cycle family, even-cycle family and matching all remain in the key.

Pinned inputs:
- independent fixed-point JSON SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- structural pairing JSON SHA-256
  `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.
The structural JSON comes from the previously accepted structural run
`48295763957`, whose actual code checkout was
`28e5e8c6c6b5660e52ee03d42e986bd9fe03a25c`; no structure or seven-control
rerun was used as progress in this audit.

Local CPython execution completed with exit code 0. The generated report is
2,503,578 bytes, SHA-256
`ceda3672004b306a166a2d337af082abed99195b05b93540e1cd8bca2def47de`.
Its canonical complete-key manifest has SHA-256
`2187fefdda6195f3b391b7e83e3eb537c5d57999771eef6105cd21ef8e9ec81e`.
The report retains all 1,440 full directed receiver keys and their two
source IDs, not merely aggregate counts.

### 52.2 Full-key intersection against the recorded component

The independently rebuilt candidate profile is:
- 1,440 distinct complete directed keys;
- every key has root 2, four odd cycles, and even-cycle lengths 4 and 14;
- 720 source rows, each with four distinct candidate outputs.

The pinned fixed-point input has 1,440 pool keys, 21,600 receiver columns,
5,760 source rows and 46,080 actual recovery-edge records. The auditor
recomputed intersections by complete physical key:
- candidate versus active pool keys: 0;
- candidate versus all recorded receiver columns: 0;
- candidate versus all recorded actual recovery edges: 0;
- matched actual recovery-edge records: 0;
- recomputed actual-component `Delta` on these candidate keys: exactly 0.

The 46,080 actual edges split into 34,560 `long-ordinary` and 11,520
`short-core`; neither family has an exact candidate-key hit. Reversing each
of the two even-cycle directions separately also produces zero reverse-only
hits against the pool, receiver and actual-edge key sets. This explicitly
distinguishes directed targets rather than merging reversal with rotation.

This proves zero intersection only for the recorded fixed-point component.
It is not a complete external-source universe and is not used as a global
zero-`Delta` assertion.

### 52.3 Structural exclusion of the documented S/C/P and A/B/P families

The candidate target spectrum is four retained odd cycles for every one of
the 1,440 keys. The frozen operation definitions give a direct structural
exclusion, without unbounded enumeration:

- Old one-odd S splits one odd cycle into at most two odd cycles.
- Old one-odd C retains at most one odd cycle while changing an even cycle.
- Old one-odd P retains the old odd cycle and creates a triangle, hence at
  most two odd cycles.
- Modern A and B start from a triangle; modern P starts from a 5-cycle.
  Their recorded operations have at most two odd cycles.
- Modern J has a different even/2-cycle signature; MAIN is entirely even.

The exact source references are
`research/NARAYANAN_01_ROUND21.md` Git blob
`19260901ddc733f77dd0a740e355150d3c842230`, §5, and
`research/NARAYANAN_01_ROUND36.md` Git blob
`29c2429ae0dff6cbba9ce55417f9c1212d3ed87c`, §4 target-spectrum paragraph.
Since each candidate has four odd cycles, none of these documented families
can produce any of the candidate complete keys. This is a family-wide
spectrum argument, not a claim that all possible new operations have been
enumerated.

The same structural report records the full finite F graph as 43 vertices,
232 edges, one component of size 43. Thus the independent-component
extension is excluded in this finite candidate graph. The ROUND22
triangle-split family has no long even cycle, and nonempty-path extensions
have path length at least two; candidates instead have C14 and singleton
root. These are finite-model exclusions, not arbitrary-graph statements.

### 52.4 Capacity: known exclusions and the remaining conditional bound

The candidate inverse-column ledger remains
`H=91/215`, `S0=12/47`, `SK=15/94`,
`SW=3271/20210`. The proposed candidate incoming amount is `1/43`,
so the exact residual is
`SW - 1/43 = 2801/20210`.

For the documented S/C/P, modern A/B/P, J, MAIN, ROUND22 and
nonempty-path families, the structural signatures above exclude a same-key
external edge. For the 46,080-edge recorded component, exact-key recomputation
also gives zero incoming edge mass. Any still-unclassified external family
must therefore satisfy the conditional per-column requirement
`Delta_unknown <= 2801/20210` at every candidate key if this proposed
allocation is to fit the recorded SW budget.

This is an allowance, not a derived global upper bound on unknown traffic.
No complete operation definition/output ledger was found here for every
possible additional four-odd-cycle operation with the same C4+C14 and
matching signature. Its external mass remains unknown. The full receiver
SW ledger is therefore OPEN, and no global 1,440-column capacity acceptance
is claimed. The arbitrary-`n` Narayanan inequality remains OPEN; no Lean
proof or general theorem follows.

### 52.5 Exact-SHA workflow status at checkpoint creation

The dedicated workflow is
`.github/workflows/narayanan-r62-external-competition.yml`.
Latest code SHA at this checkpoint:
`9a8af5b5a7c706e0e49a1d7d27bd4d74c8df25f7`.
This status is superseded by §53.4: Run `48300980446`, job `148292874685`, completed SUCCESS on exact trigger/checkout SHA `9a8af5b5a7c706e0e49a1d7d27bd4d74c8df25f7`; artifact `16283187045` was independently downloaded and rehashed. The local prototype report in §52.1 is not byte-identical to the CI report in §53.4 (2,503,578 versus 2,503,606 bytes), so its SHA is not a CI artifact hash. Use the CI artifact's JSON SHA `653666ebdf0e121afe2f624d38ec79a6a8570d0b1fbffd35be1aa817bb026800` as the remote report identity. The complete-key manifest hash is separately recorded in §52.1.

No structure/negative-control rerun, Lean run, issue reply/closure, email,
main, CRIM, Draft PR #5 or R63 action was performed.


## 53. Reverse I-coverage reduction for the 1,440 root-2 receiver keys — 2026-12-10

### 53.1 Scope and exact inverse identity bound

This checkpoint starts from branch HEAD
`9036cec7e687773adab5e62f09dce5ee2d102d0f` and the finite
candidate-key manifest in §52. It does not rerun the §50 structural job or
the §49 seven mutation controls.

Every candidate receiver key has the already checked profile:
- singleton root 2;
- four actual unlabelled odd cycles;
- two actual directed even cycles, of lengths 4 and 14;
- the remaining matching retained as part of the complete physical key.

Apply the inverse-I reconstruction stated in
`research/NARAYANAN_01_ROUND21.md` §4. For each actual even cycle
`R` of length `2r`, an inverse identity is specified by:
1. the choice of this actual even cycle `R`;
2. one of its `2r` adjacent two-vertex blocks, restored as the borrowed
   2-cycle;
3. one of at most two orientations of the reconstructed old odd cycle,
   closed through the singleton root.

The retained odd cycles are unlabelled and unchanged. There is no extra
choice of a retained odd cycle and hence no factor `k`. Reversal of a
directed cycle remains distinct; only cyclic rotation is normalized.

For the candidate even-cycle pair, the complete combinatorial inverse
identity upper bound is therefore
`2*4 + 2*14 = 36` per full receiver key:
- C4: 4 adjacent blocks times 2 reconstructed directions = 8 identities;
- C14: 14 adjacent blocks times 2 reconstructed directions = 28 identities.

Across 1,440 distinct receiver keys this is at most 51,840
(key, even-cycle, adjacent-block, reconstructed-direction) identities.
This is a finite bound derived from the actual receiver profile, not a
claim that all 36 identities are F-legal or qualify as positive restoring
sources. Legality, source-domain membership, full source-key deduplication,
and positive restoration mass still have to be evaluated per identity.

### 53.2 Exact ROUND21 inverse-I weight bound

For the two actual even cycles,
`Phi(E)=4/(2*3)+14/(2*13)=2/3+7/13=47/39`.

ROUND21 §4 assigns each inverse identity associated with a cycle `R`
the weight
`1/(4*(|R|-1)*Phi(E))`. Thus:
- each of the 8 C4 identities has weight
  `1/(4*3*(47/39)) = 13/188`, total `26/47`;
- each of the 28 C14 identities has weight
  `1/(4*13*(47/39)) = 3/188`, total `21/47`.

The complete inverse-I weight is
`26/47 + 21/47 = 1`. Any subset surviving the F-legality and source
qualification tests has weight at most 1. This is the ROUND21 inverse-I
column lemma applied to this exact even-cycle profile. It is not the T10
`S_W` capacity calculation and must not be used as a substitute for it.

### 53.3 What this does not cover

This reduction closes only the combinatorial choice bound for the
ROUND21 I inverse family on the 1,440 candidate receiver keys. It does not
enumerate or exclude:
- all concrete F-legal reconstructed sources among the 36 identities;
- source identities that coincide after complete physical-key
  normalization, or their distinct directional multiplicities;
- any additional four-odd-cycle operation not covered by the ROUND21 I
  definition;
- an operation outside the recorded source ledger that produces the same
  complete directed key;
- the actual external restoration mass for any candidate column.

The §52 zero-intersection result remains limited to the sealed 5,760-row
source component and its 46,080 recorded recovery edges. The documented
one-odd S/C/P and modern A/B/P families remain structurally excluded by
their at-most-two-odd-cycle output spectrum; that is separate from this
I-inverse enumeration. The exact unknown external mass remains unbounded
by the present evidence. In particular, the per-column allowance
`2801/20210` is still only a conditional ceiling, not a proved upper bound.

The next executable audit should generate all 36 inverse identities from
each complete receiver key, check every reconstructed directed cycle edge
against the actual `F` relation, reconstruct the full source key and
matching, apply the exact source qualification predicates, deduplicate by
full source identity while retaining direction multiplicity, and sum the
actual restoring weights. It must then compare the resulting per-key
external mass with `2801/20210`. If any operation family cannot be
derived from a finite definition in ROUND21/ROUND36/the repository, record
that family as an explicit unknown rather than treating the 36-slot I bound
as global coverage.

### 53.4 §52 exact-SHA CI receipt, independently rehashed

The previously pending §52 dedicated run has now completed:
[Run 48300980446](https://github.com/hang4309/open-math-research/actions/runs/48300980446),
job `148292874685`: SUCCESS. Trigger SHA and actual checkout SHA both
equal `9a8af5b5a7c706e0e49a1d7d27bd4d74c8df25f7`.
The job log confirms the fixed-point and structural artifact downloads,
Python 3.12.16, auditor compilation, full-key intersections and operation
spectrum checks, final checkout-SHA check, and artifact upload.

Artifact `16283187045` was independently downloaded and rehashed:
- ZIP: 95,569 bytes, SHA-256
  `5b3a5efc22f07e5738aa7d48bc756fc6951208cb2550dda058d345807a96ed14`;
- JSON: 2,503,606 bytes, SHA-256
  `653666ebdf0e121afe2f624d38ec79a6a8570d0b1fbffd35be1aa817bb026800`;
- log: 5,233 bytes, SHA-256
  `7223d182ec2bbf861cb0de2b63b977e31177cb49fffeafdd90802942ce75b383`;
- SHA receipt: 101 bytes, SHA-256
  `238faab90227a45d2fd45d02fc59e6e811d6412eba58a56f9858e7d9006a1034`.

The successful audit confirms 1,440 candidate keys, zero intersections
against the recorded pool/receiver/actual-edge tables, and the documented
operation-spectrum exclusions. Its own report explicitly leaves
undocumented four-odd-cycle operations, the complete external-source
universe, and arbitrary-n mass bounds unproved. This run is Python-only;
no Lean execution is claimed.

### 53.5 Issues and remaining theorem boundary

Claude issues #53–#62 were read without replies or state changes. They
contain additional independent checker/CI findings; in particular, the
negative-control and stale-run concerns in #59–#62 must not be hidden by
the successful §52 workflow. This checkpoint does not claim those findings
are fixed.

The 1,440/43 restoration result, the per-column unknown-external-flow
bound, and the arbitrary-n Narayanan inequality remain OPEN. No Lean
formalization or Lean run was performed. No main, CRIM, Draft PR #5,
R63, or email action was performed.


## 54. Actual ROUND21 I inverse candidates and T10 source weights — 2026-12-10

### 54.1 Exact inputs and executable checkpoint

Starting branch HEAD was
`62c41ab6a34e1f77375b9d680bb4f30eee7453a1`; this checkpoint is committed
only on `narayanan-01-20261201`.

New executable:
`research/round62_inverse_i_candidates/audit_round21_i_candidates.py`.

Dedicated workflow:
`.github/workflows/narayanan-r62-inverse-i-candidates.yml`.
Its path filter names only this auditor and its own workflow. It does not
edit or rerun the §50/§51 structural generator or the §49 mutation suite.

Pinned inputs:
- fixed-point JSON SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- structural 1,440-target JSON SHA-256
  `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.

The auditor imports the committed pure graph/inverse-slot primitives, but
independently rebuilds full directed source identities, R25 positive-root
selection, forward I outputs, and T10 source losses. Directed cycle reversal
is distinct; only rotation is normalized. It retains the full Q, four
satellite odd cycles, retained even family, matching, and direction.

### 54.2 Local deterministic reconstruction result

A local CPython run on the two pinned inputs produced:

- 1,440 complete receiver keys;
- 51,840 formal inverse identities;
- 558,720 directed Q-edge F checks;
- 28,800 F-legal inverse identities;
- all 28,800 F-legal candidates had exactly one forward replay to their
  original complete directed receiver key;
- 14,400 occurrences passed the T10 source gate (K\\ge1,W\\ge1);
- 3,600 distinct full directed source keys after rotation-only
  normalization, each occurring at exactly four receiver keys;
- 1,800 opposite-direction source pairs, with reversal kept distinct.

Per receiver key, the 20 F-legal inverse identities split as follows:
- 8 C4 inverses, all (K=65/47, W=65/47, D_I=20, f_s=1/20);
- 12 C14 inverses, of which 2 pass (K\\ge1), and 10 fail that gate.
  The two passing C14 inverses have
  (K=51/47, W=129/94, D_I=86, f_s=1/86).

The 3,600 selected directed source keys split into:
- 2,880 C4-source keys with no positive R25 root signature, hence
  (P_s=\\varnothing) and exact T10 source loss (0);
- 720 C14-source keys, exactly matching the sealed zero-ordinary-root
  source rows. Each has one selected positive R25 root, four distinct
  active (P_s) pool targets, (f_s=1/86), and reconstructed source loss
  (4(1/86)=2/43). All four pool targets are in the pinned active pool
  universe and have recorded (\\rho_t=1); no unknown pool (\\rho) occurs
  for these selected sources.

For the ROUND21 inverse-I column lemma, the weight uses
(\\Phi(E_t)) of the complete target even family (C4+C14), not only
the retained source even family. The exact per-column sum over all 20
F-legal I inverses, including the 10 sources failing the selected-source
K gate, is (35/47<1).

For the T10 proposed core-root-2 restoration allocation, the 720 positive
loss sources each split their (2/43) loss over their four actual forward
outputs with (pi=1/4). Thus each source contributes (1/86) to each
of its four targets. Each receiver key has exactly two opposite-direction
positive-loss sources, so the reconstructed T10 candidate incoming mass
is (1/43) per key, and the 1,440-key total is (1440/43).
The 8 C4 inverses per key contribute zero T10 loss because their exact
positive-R25 selector produces no pool targets. The exact per-key slack
comparison is
(SW-1/43=3271/20210-1/43=2801/20210).

This is an operation-family result for ROUND21 I and the T10 selected
positive-R25 source rule. It does not establish the completeness of every
four-odd-cycle operation. The 10 C14 inverse identities failing (K\\ge1)
remain in the ROUND21 inverse load bound but are not selected T10 source
rows. The 1,440/43 restoration result is still not globally closed.

### 54.3 Exact-SHA workflow state at this handoff write

The new exact-SHA workflow was automatically triggered:
[Run 48465803582](https://github.com/hang4309/open-math-research/actions/runs/48465803582),
job `148877390501`, trigger SHA
`36544e8a6b531e5aac746eda1374ad1a79f403b4`.
This status is superseded by §55.1: Run `48465803582`, job `148877390501`, completed FAILURE on exact checkout `36544e8a6b531e5aac746eda1374ad1a79f403b4`; the reconstruction stopped at the four-hit assertion. §54.2 remains local deterministic evidence only. No successful artifact or CI proof is claimed for this run.

The push also queued unrelated historical workflows through their existing
branch/path triggers. They were not manually dispatched, rerun, or used as
evidence for this checkpoint; no cancellation was issued.

### 54.4 Issues and remaining boundary

The current open Claude issue list ends at #62; issues #53–#62 remain open
and have zero comments in the latest issue snapshots. No issue was replied
to or closed.

No Lean formalization or Lean run was performed. The external mass of any
undocumented non-I four-odd-cycle operation remains unknown. The
per-column unknown external-flow bound, the globally accepted (1440/43)
restoration, and the arbitrary-n Narayanan inequality remain OPEN.
No main, CRIM, Draft PR #5, or R63 changes were made; no mail was accessed.


## 55. Correct inverse-source candidate multiplicity by actual forward replay — 2026-12-10

### 55.1 Original exact-SHA failure and pinned inputs

This continuation began from the previously verified handoff tip
`6324b81083829406d12b6fd664c23edd412d22dc`. The branch remains
`narayanan-01-20261201`.

The first dedicated candidate audit
[Run 48465803582](https://github.com/hang4309/open-math-research/actions/runs/48465803582),
job `148877390501`, ran on exact checkout/trigger SHA
`36544e8a6b531e5aac746eda1374ad1a79f403b4`. Checkout, Python 3.12.16,
both pinned input downloads, and both py_compile steps succeeded. The
reconstruction step then exited 1 with the exact final diagnostic:

`R62_ROUND21_I_CANDIDATE_REJECT: deduplicated directed source does not occur at exactly four receiver keys`.

The final checkout-SHA and artifact-upload steps were skipped. The Actions
artifact list has zero artifacts. This failure is retained as a real
checker failure; it is not a Lean failure and is not evidence against the
source/column arithmetic by itself.

The independently downloaded inputs were:
- fixed-point JSON: 326,372,621 bytes, SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- structural receiver JSON: 3,038,483 bytes, SHA-256
  `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.

### 55.2 First counterexample in the original assertion iteration order

An independent local reconstruction of all 1,440 candidate receiver keys,
using the same two byte-pinned inputs and the committed F/inverse-slot
definitions, found 28,800 F-legal inverse identities and 10,800 distinct
full directed source-row keys. Within one receiver key, no source key had
a repeated inverse slot.

The first source key in the original dictionary/insertion order that
violates the universal four-receiver assertion is:

- directed Q cycle, rotation-normalized only:
  `(o10, 2, o7, o6, 11, o4, 6, 5, 4, 3, o9, o8, 1)`;
- retained odd-cycle family: the four sealed satellite C5 cycles;
- retained even cycle: `(o0,o1,o2,o3)`;
- matching:
  `{(o5,10),(0,8),(7,9)}`;
- inverse operation root: `2`;
- R21 statistics: `D_I=70`, `beta=3/188`,
  `K=42/47`, `W=105/94`, `f_s=1/70`.

This source has no positive R25 root signature:
`selected_positive_roots=[]` and `P_s_count=0`. It also fails the
selected-source gate because `K=42/47<1`. It is therefore not one of
the K/W-qualified T10 source rows used in the proposed restoration
allocation.

Its two distinct candidate receiver hits are exactly:
- receiver index 0, inverse slot `(component=1, block=1, direction=0)`;
- receiver index 1, inverse slot `(component=1, block=12, direction=1)`.

Their complete receiver keys are:

```json
{"root":2,"odd_cycles":[[1000,1001,1002,1003,1004],[1005,1006,1007,1008,1009],[1010,1011,1012,1013,1014],[1015,1016,1017,1018,1019]],"even_cycles":[[["o",0],["o",1],["o",2],["o",3]],[["o",10],["o",5],10,["o",7],["o",6],11,["o",4],6,5,4,3,["o",9],["o",8],1]],"matching":[[0,8],[7,9]]}
{"root":2,"odd_cycles":[[1000,1001,1002,1003,1004],[1005,1006,1007,1008,1009],[1010,1011,1012,1013,1014],[1015,1016,1017,1018,1019]],"even_cycles":[[["o",0],["o",1],["o",2],["o",3]],[["o",10],1,["o",8],["o",9],3,4,5,6,["o",4],11,["o",6],["o",7],10,["o",5]]],"matching":[[0,8],[7,9]]}
```

For this source, the actual ROUND21 I forward replay has 12 distinct
F-legal full outputs across its three matching-pair choices, but exactly
two of those outputs lie in the finite 1,440-key candidate receiver
universe. The two observed inverse hits equal that independently
reconstructed intersection. This is neither a duplicate inverse slot nor
a missing forward output; it is a source whose candidate-universe
intersection has size two.

### 55.3 Correct finite statement and replacement verifier

The universal statement

`every F-legal inverse source occurs at exactly four candidate receiver keys`

is false and is withdrawn.

The replacement is a stronger, source-by-source identity:

`observed inverse receiver keys(s) = independently generated F-legal ROUND21 I outputs(s) intersect the pinned candidate receiver-key universe`.

It preserves complete directed physical keys; cycle rotation alone is
normalized, and reversal remains distinct. The verifier separately rejects
duplicate occurrences of the same source/receiver slot. It does not impose
a fixed candidate-hit count on K/W-unqualified inverse sources.

The local deterministic census is:
- 10,800 distinct F-legal directed source-row keys;
- 7,200 K/W-unqualified keys: each has 2 candidate receiver hits, while
  its full forward replay has 12 distinct F-legal outputs;
- 3,600 K/W-qualified selected keys: each has 4 candidate receiver hits;
  among these, 2,880 C4 sources have 12 distinct full forward outputs,
  and 720 C14 sources have 4;
- all 10,800 observed inverse-hit sets exactly equal their independently
  generated forward-output intersection with the 1,440-key candidate set;
- no duplicate same-source/same-receiver inverse slot was found.

The selected-source four-hit statement therefore remains valid for the
3,600 K/W-qualified rows, but not for every F-legal inverse source. The
first counterexample is unqualified (`K=42/47`) and does not enter the
T10 selected-source set. The per-column candidate incoming calculation
`1/43` and its finite 1,440-column sum `1440/43` are not refuted by
this counterexample. They remain conditional finite-audit results, not
a globally closed restoration theorem.

The executable auditor was corrected in
`research/round62_inverse_i_candidates/audit_round21_i_candidates.py`:
- commit `4ef919aab57348db88fea8f785bb11a81a7b2bdb` introduced
  forward-output reconstruction, exact candidate-set intersection, and
  same-verifier negative controls;
- its first run, Run `48468287702`, failed in the direction-mutation
  control because reversing the first target maps exactly to the other
  observed opposite-direction target. The positive coverage calculation
  had completed; the control expected the wrong rejection reason. No
  artifact was uploaded.
- commit `afc00a0f07e18795e5cc0a0913e71d8133957afe` corrected this
  negative control: reversal now deliberately merges two distinct
  directed outputs and must be rejected by the same verifier's duplicate
  source/receiver guard. The other controls remove a candidate output and
  duplicate an inverse slot, each through that same verifier entrypoint.

### 55.4 Corrected exact-SHA run and independently rehashed artifact

The corrected exact-SHA workflow is
`.github/workflows/narayanan-r62-inverse-i-candidates.yml`.
Run [48468540499](https://github.com/hang4309/open-math-research/actions/runs/48468540499),
job `148886654882`: SUCCESS. The exact trigger and checkout SHA both
equal `afc00a0f07e18795e5cc0a0913e71d8133957afe`. The job log confirms
both pinned input SHA checks, Python 3.12.16, py_compile, the complete
inverse-source/forward-output coverage audit, all three same-verifier
negative controls, final checkout-SHA equality, and artifact upload.

The report records:
- 1,440 receiver keys; 51,840 formal inverse identities;
- 558,720 directed Q-edge F checks;
- 28,800 F-legal inverse identities and 28,800 exact forward roundtrips;
- 14,400 K/W-qualified inverse occurrences and 3,600 distinct
  K/W-qualified source keys;
- 10,800 distinct F-legal directed source-row keys in total;
- source/receiver forward coverage histogram:
  7,200 unqualified source keys each have 2 observed candidate hits,
  matching 2 independently replayed hits from 12 full F-legal outputs;
  2,880 qualified source keys each have 4 hits from 12 outputs; and
  720 qualified source keys each have 4 hits from 4 outputs;
- zero source/receiver coverage mismatches and zero duplicate
  same-source/same-receiver inverse slots;
- all three negative controls rejected: missing candidate output,
  duplicate same-receiver slot, and directed reversal merging two distinct
  outputs.

The first assertion-order counterexample is confirmed by the CI report:
`K=42/47`, `W=105/94`, `D_I=70`, `beta=3/188`,
`f_s=1/70`, `P_s_count=0`, and no positive R25 root. Its two
candidate hits are receiver indices 0 and 1; its full forward replay has
12 distinct F-legal outputs, exactly 2 of which lie in the candidate set.

Artifact `16363214852` was downloaded and independently rehashed:
- ZIP: 232,451 bytes, SHA-256
  `58d328738512fefe7fc66eec90ea06384270b485af25f14fb022a2cac7e9d712`;
- JSON: 14,439,604 bytes, SHA-256
  `19ce7f23ce6e786a1a62719b308c990e0054b61355d08029cf1e8c2594207e0b`;
- log: 4,330 bytes, SHA-256
  `d8519dbcefab6d32352bcb605af8d91fb6e7597e07c862eb5ff66ba9e3bc4a74`;
- SHA receipt: 101 bytes, SHA-256
  `4c4c01ce106cfd85070262684fb5ed64670b726d06dabf89f14c1d343ec26c0b`.

The preceding Run `48468287702` on
`4ef919aab57348db88fea8f785bb11a81a7b2bdb` remains recorded as a
negative-control harness failure: the directed-reversal mutation correctly
collapsed to the opposite already-observed target, but the test expected a
different rejection reason. The correction in `afc00a0` tests that exact
duplicate rejection and the new run passes. Run `48465803582` remains the
original four-hit assertion failure; neither failed run has an artifact.

No Lean formalization or Lean run was performed. Undocumented non-I
four-odd-cycle operations, the per-column unknown external-flow bound
`2801/20210`, globally closed `1440/43` restoration, and the arbitrary-n
Narayanan inequality remain OPEN. No main, CRIM, Draft PR #5, R63, issue
reply/closure, or email action was performed.


## 56. Structural exclusion of documented non-I production rules on the 1,440 complete receiver keys — 2026-12-10

### 56.1 Exact continuation and sealed target input

Starting branch HEAD was
`b554d0807688a44cc5eaf28d970bd89585fe3f25`; no I-family computation
was repeated. The already successful I-candidate audit remains Run
`48468540499`, job `148886654882`, exact SHA
`afc00a0f07e18795e5cc0a0913e71d8133957afe`, with the §55 artifact
and report hashes unchanged.

This checkpoint uses the already sealed structural receiver manifest
from Run `48295763957`, artifact `16280166914`, built from structural
code SHA `28e5e8c6c6b5660e52ee03d42e986bd9fe03a25c`. The input member
`r62-zero-root-pairing.json` is pinned by SHA-256
`9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.
No receiver key or source row was regenerated.

### 56.2 Actual complete-key geometry

For each of the 1,440 complete directed receiver keys, the sealed profile
is rechecked:
- singleton root (v=2);
- four actual directed odd cycles, all length five, exactly the four
  satellite C5s;
- two actual directed even cycles of lengths four and fourteen;
- complete matching ({(0,8),(7,9)}), with endpoint set
  (D={0,8,7,9}).

The exact F primitive from the committed R62 graph model gives:
[
N_F(2)\\cap\\bigcup_{i=1}^4 V(C_i)=\\varnothing,\\qquad
N_F(2)\\cap D=\\varnothing.
]
The target odd-cycle root-neighbor count is zero on all 1,440 keys.
The reconstructed full F graph has exactly 43 vertices, 232 edges and
one connected component. These facts are recomputed by the new checker
from the pinned input and the exact graph primitive, not read from the
old static exclusion flag.

### 56.3 Rule-by-rule inverse exclusion

The production definitions and source domains are separated as follows.

| Recorded rule | Actual source/output domain | Necessary inverse condition at this target | Result |
|---|---|---|---|
| Old S odd-cycle split | One old odd cycle is split into two directed odd cycles; other old cycles are retained | Root must be F-adjacent to one endpoint on each of two target odd cycles | Excluded: root 2 has no F-neighbor in any target odd cycle |
| Old C even-cycle contraction | Release a vertex from an old even cycle and close the remaining path; retain the old odd cycle | Insert root into an edge of a target odd cycle, requiring F-edges to both edge endpoints | Excluded: no root-to-target-odd-cycle F edge |
| Old P two-domino conversion | Two old 2-cycles create a directed triangle; old odd cycle is retained | A target odd cycle must be a triangle | Excluded: all four target odd cycles are C5 |
| R25 zero-domino deletion | Choose an odd cycle, release one vertex, pair the remaining path consecutively; retain other odd cycles and E | Root plus all matching endpoints recover the operated induced chordless F-cycle | Excluded: for (U={2,0,8,7,9}), the induced F-degree multiset is ((0,1,1,2,2)), not the all-two degree sequence of C5 |
| Recorded triangle-split extension | Singleton root plus a newly created output 2-cycle | Root must be F-adjacent to both endpoints of an output 2-cycle | Excluded: root 2 has no F-neighbor among D |
| Modern A/B/P | Recorded modern sources have odd support length three (A/B) or five (P); their S/C/P outputs have at most two odd cycles | Four-odd-cycle target spectrum | Excluded by the operation-spectrum proof in ROUND20 §5.2 |
| Modern J | Recorded modern B-family J output | Its actual even-cycle/2-cycle signature | Excluded by the distinct signature in ROUND20 §5.2 |
| MAIN | MAIN target family | All-even target | Excluded: target has four odd cycles |
| Independent-component extension | Requires an eligible independent odd component of F | F must have such a component | Excluded: the exact reconstructed F graph is connected |

The local S/C predicates deliberately apply even if one tries to extend
the old one-odd S move to a source with additional retained odd cycles:
the local split still needs root attachments to both split target cycles.
Likewise the C predicate is the actual inverse of inserting the released
root into an edge of the contracted odd cycle. No density or generic
odd-count heuristic is used for these two exclusions.

ROUND36 residual relays are not another forward production rule: they
redistribute mass on already existing actual legal source-target edges.
They cannot create a new physical receiver key.

Exact rule-definition references (current branch Git blobs):
- `research/NARAYANAN_01_ODD_SPLIT.md`,
  blob `8c2bec5b2f28e9750a59b0be3bc84b03aca13799`, §§1–2: S forward
  split and inverse chord requirements.
- `research/NARAYANAN_01_TWO_ODD_JOINT_HALL.md`,
  blob `05d39e2b384a2c223f54f93a5863ff73e37e2924`, §§3.1–3.3:
  exact S/C/P forward and inverse definitions.
- `research/NARAYANAN_01_ROUND21.md`,
  blob `19260901ddc733f77dd0a740e355150d3c842230`, §§4–5:
  I inverse accounting and old/modern source spectrum.
- `research/NARAYANAN_01_ROUND20.md`,
  blob `1993846031517a0ca656bd88453bee06e1e830e9`, §§5.1–5.2:
  old one-odd S/C/P, modern A/B/P/J and MAIN output spectra.
- `research/NARAYANAN_01_ROUND25.md`,
  blob `0f0c3670d2ac65a765c0121f3f8a4dfe87eb545a`, §§2–3:
  zero-domino and triangle-split domains, and their overlap with I.
- `research/NARAYANAN_01_ROUND36.md`,
  blob `29c2429ae0dff6cbba9ce55417f9c1212d3ed87c`, §§2–3:
  residual redistribution network on existing actual edges.

### 56.4 Reproducible checker and exact-SHA workflow

New checker:
`research/round62_non_i_rule_audit/audit_documented_non_i_exclusions.py`,
blob `ceedf0e8fea1b72638f96a7c203a1ff4307ef1c0`.

New workflow:
`.github/workflows/narayanan-r62-non-i-rule-audit.yml`,
blob `f1a34d117ee1238acc74ffdc95be029bddc1253a`.

The checker pins the structural JSON SHA, reconstructs the 43-vertex F
graph using the committed exact F predicate, checks every one of the 1,440
complete keys, and recomputes the S/C/P, triangle-split, zero-domino and
component-extension necessary predicates. It reports the unclassified
families separately; it does not convert the static
`other_operation_spectrum_exclusion=UNVERIFIED` field into evidence.

The exact-SHA run is
[48470183195](https://github.com/hang4309/open-math-research/actions/runs/48470183195),
job `148892140958`: SUCCESS. Trigger SHA and actual checkout SHA both
equal `7651e4ac4e708bb0e9059a38c7dbeecb5a747aa2`. The actual job log
confirms pinned input download/hash, Python 3.12.16, both py_compile
steps, the all-1,440-key F-predicate reconstruction, exact checkout-SHA
equality, and artifact upload.

The successful report records zero S inverse candidates, zero C inverse
candidates, zero P-triangle candidates, zero triangle-split candidates,
and zero zero-domino inverse candidates across all 1,440 keys. Every key
has zero root-F-neighbors in its four target odd cycles. Every zero-domino
support U has induced F-degree multiset `(0,1,1,2,2)`. The reconstructed
F graph is 43 vertices, 232 edges, one component.

Artifact `16365074797` was downloaded and independently rehashed:
- ZIP: 69,128 bytes, SHA-256
  `64d23eb169ff69cea8add86b310538bd2f88c7080f3a4966e7b0be4a09807a0f`;
- JSON: 961,587 bytes, SHA-256
  `f2a20e0ea49dc65124fb478652d5ab8ad90bea537ac926451bb630ec0fdeb98d`;
- log: 5,726 bytes, SHA-256
  `6bc7e2a17ced3c597e87115563d554a573e3637630335693a49d3d6024d4924d`;
- SHA receipt: 108 bytes, SHA-256
  `845fefd2ba876eafb452aafd48dc62640f9b46a7e5f5f11c9659d9affef9157b`.

This is a Python structural audit, not a Lean run. It validates the
necessary local inverse predicates of the documented S/C/P, zero-domino
and triangle-split definitions; the modern A/B/P/J and MAIN exclusions
use their separately cited analytic output-spectrum definitions.

### 56.5 First remaining branch and theorem boundary

The first unclassified branch is now explicit: a non-I production rule
not defined by the repository's S/C/P, R25 zero-domino, modern A/B/P/J,
MAIN, or independent-component-extension definitions, whose source has
three odd cycles (or another local support) and whose output can be the
same singleton-root, four-C5, C4+C14, matching-({(0,8),(7,9)})
complete directed key. Any nonempty-residual-path operation that can
reduce to that same key is also unclassified.

The repository does not provide a closed grammar or exhaustive theorem
for every conceivable non-I operation family. This checkpoint therefore
proves zero same-key incoming identities only for the documented families
above. It does not prove that unknown non-I external mass is zero or
bounded by (2801/20210).

The finite candidate inflow (1/43) per column and (1440/43) total
remain the §55 ROUND21-I/T10 allocation only. The globally accepted
(1440/43) restoration, the unknown external-flow bound
(2801/20210), and the arbitrary-n Narayanan inequality remain OPEN.
No Lean formalization or Lean run was performed. No main, CRIM, Draft
PR #5, R63, issue reply/closure, or email action was performed.


## 57. Actual T10 withdrawal/recovery map source-domain closure — 2026-12-10

### 57.1 Exact continuation

Starting branch HEAD was
`c89285a8dfbcfea8b7ad30c13f29acfbaeb4b090`. The §55 ROUND21-I
candidate audit and §56 documented non-I structural exclusions are
retained and not rerun. This checkpoint derives the source-domain
constraints of the actual T10 withdrawal and R52 recovery map; it is
not a new enumeration of I inverse slots.

The pinned receiver input is the same previously sealed
`r62-zero-root-pairing.json`, SHA-256
`9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.

### 57.2 Actual map definitions force a five-odd, empty-path source

The actual source-to-pool withdrawal/recovery code is
`research/round62_one_column/r62_t10_independent_fixed_point.py`,
blob `8414f6f64cd8aa2edad910a9a8df6fc457db40c4`.
Its forward I operation retains every old odd cycle, releases one
vertex of one operated odd cycle Q, borrows one matching domino, and
creates the new even cycle from Q minus the released vertex plus that
domino. The source objects in this T10 map are full-cover objects with
empty residual path.

Consequently, for a complete receiver with four retained satellite C5s,
two even cycles C4+C14, and two remaining dominoes, any source in this
actual I recovery map must have:
- all four C5s unchanged, plus the operated odd cycle Q: exactly five
  odd cycles in the source;
- source matching size three: the receiver's two dominoes plus the
  borrowed domino;
- empty residual path;
- exactly one old even cycle retained, with the other receiver even
  cycle being the newly created I output;
- (|Q|=|R|-1), where R is the designated new even cycle.

There are only two source *shapes* at this level:
1. designate C4 as the new I cycle: (|Q|=3), retain C14;
2. designate C14 as the new I cycle: (|Q|=13), retain C4.

This is a direct invariant of the implemented I map, not a claim about
other mathematical transformations. In particular, a three-odd source
cannot be a source row of this actual recovery map, and a source with a
nonempty residual path cannot be an input row of this full-cover map.

For a particular designated root v and borrowed pair {a,b}, the actual
I edge still requires one of the two F attachment patterns:
[
F(operatorname{pred}_Q(v),a)land F(b,operatorname{succ}_Q(v)),
quad	ext{or}quad
F(operatorname{pred}_Q(v),b)land F(a,operatorname{succ}_Q(v)).
]
Each legal attachment has its two directed output orientations. This
section records the necessary edge condition; it does not rerun the
previous I incidence audit.

### 57.3 The additional positive T10 withdrawal gate

The actual positive R25 selector is derived from the fixed root/deletion
signature table in
`research/round62_zero_root_pairing/r62_pairing_primitives.py`,
blob `02ef6b913ac69f7e164c58ea49c86c3eb99bae70`.
For the T10 component, the selected signature is:
- selected R25 root 10;
- support (T=(0,8,7,9,10));
- per-direction weight (1/2);
- the selected borrowed pair is the third, ordinary-endpoint matching
  pair, leaving residual matching ({(0,8),(7,9)}).

The two endpoint attachment orders and two directed even-cycle
orientations give four distinct physical R25 pool keys. On the closed
T10 component (\\rho_t=1) at each, so the source withdrawal is
[
\\ell_s=\\sum_{t\\in P_s}\\rho_t f_{st}=4f_s.
]
This is one source-row withdrawal, not four separate row balances.

The actual R52 recovery policy in the same generator is:
- for (|Q|=3), choose the designated core matching pair and use its
  four legal I outputs;
- for (|Q|=13), use every ordinary root whose two cyclic neighbours
  are ordinary, and every matching pair; each root/pair contributes
  the two endpoint orders and two output directions;
- if no such ordinary root exists, the code emits no recovery edge.
  The source loss is then not silently treated as restored.

For each source, the edge allocation is the actual (ell_s) divided
by its number of generated recovery edges. Thus any proposed competitor
to a *specific recovery receiver* must match the complete target key,
the selected root, the borrowed matching pair, both F attachment edges,
and the direction. It must also be charged against that receiver's
actual H/S0/SK/SW ledger. A same-shape source is not by itself a
same-key competitor.

### 57.4 Reproducible source-domain contract and exact-SHA run

New checker:
`research/round62_t10_map_domain/audit_t10_map_source_domain.py`,
blob `pending-readback`.

New workflow:
`.github/workflows/narayanan-r62-t10-map-domain.yml`.

It reads only the pinned 1,440-key receiver manifest, checks complete
key uniqueness and the four-C5/C4+C14/two-domino profile, and derives
the two necessary R52-I source shapes above. It does not enumerate
inverse I slots or repeat §55/§56. Its output distinguishes the
implemented five-odd/empty-path source domain from hypothetical
unimplemented operations.

Exact-SHA run
[48472532691](https://github.com/hang4309/open-math-research/actions/runs/48472532691),
job `148900048732`, trigger SHA
`4b1df4d88fe71e9c55239faab178f03dd4e6413c`. At this handoff write
the run was QUEUED; no execution log or artifact is claimed. Update
after the actual job and independently rehashed artifact are read.

### 57.5 First remaining branch and exact scope distinction

The implemented T10 recovery map has a closed source domain: five odd
cycles, empty residual path, the stated matching/even-skeleton normal
form, the positive T10 R25 selector, and the R52 I recovery policy.
This proves only what the current algorithm itself can produce.

It does not prove that every conceivable non-I construction is
impossible. The documented three-odd S split is already excluded by
§56's actual root-to-target-C5 F-edge test. A different, undocumented
three-odd transformation has no production definition in the
repository, so no F-edge predicate, source weight, or inverse rule can
be derived for it. Likewise, a nonempty-residual-path operation that
consumes or rearranges the old path is not defined by the current T10
map and remains unclassified.

Therefore the first remaining branch is an explicitly defined
three-odd or nonempty-path non-I production rule, if one is to be
introduced; absent such a definition, it is not valid to infer zero
same-key traffic. The unknown external mass remains unknown.

The per-column unknown external-flow bound (2801/20210), globally
accepted (1440/43) restoration, and arbitrary-n Narayanan inequality
remain OPEN. No Lean formalization or Lean run was performed. No main,
CRIM, Draft PR #5, R63, issue reply/closure, or email action was
performed.


### 57.6 Local deterministic execution and current remote CI state

The new checker was independently executed locally against the downloaded
pinned input. Command:
`python -I audit_t10_map_source_domain.py r62-zero-root-pairing.json report.json`.
Python compilation and execution both succeeded. The report confirms
1,440 unique complete receiver keys and exactly 1,440 instances of each
derived source *shape*: Q3 + retained C14, and Q13 + retained C4.
Each shape has five source odd cycles, three matching pairs and an empty
residual path. The JSON report SHA-256 is
`04abe742afa17fd7ec7aaf85621088217265caabd863aad35db98f15abf31c4d`.

The exact-SHA remote workflow remains
[Run 48472532691](https://github.com/hang4309/open-math-research/actions/runs/48472532691),
job `148900048732`, trigger SHA
`4b1df4d88fe71e9c55239faab178f03dd4e6413c`. At this update it is still
QUEUED; no remote success or artifact is claimed. The local report is
not substituted for CI. The earlier actual related CI remains §56 Run
`48470183195`, which verified the documented non-I exclusions.


## 58. Recomputed actual allocator flow into the 1,440 root-2 keys — 2026-12-10

### 58.1 Exact inputs and production-code pin

This continuation starts from §57 tip
`52c5815d888ecb1ddc4a07af266bc470ff099d59`. No §55–57 audit was
rerun. Inputs are the already sealed artifacts:
- actual fixed-point JSON SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- 1,440 structural candidate JSON SHA-256
  `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.

The production allocator source is
`research/round62_one_column/r62_t10_independent_fixed_point.py`,
Git blob `8414f6f64cd8aa2edad910a9a8df6fc457db40c4`. The new audit
imports that exact module and re-executes its two recovery branches;
it does not use `existing_actual_Delta`, the stored candidate-edge
intersection flag, or the stored `actual_recovery_edges` as the source
of its candidate-flow conclusion.

### 58.2 Unique actual production entries and weights

The actual R62 fixed-point allocator has these recovery entries:

1. **Short-core entry.** For a source with `|Q|=3`, require exactly two
   all-core matching pairs, choose the canonical minimum pair, root at
   `Q[0]`, and generate the two endpoint attachment orders and two
   directed output orientations. It writes the complete target physical
   key (root, all four retained satellite C5s, retained even cycle, new
   directed even cycle, and residual matching). The source's one loss
   `ell_s` is divided over its four outputs, so each edge is
   `ell_s/4`.

2. **Long-ordinary entry.** For `|Q|=13`, use every ordinary vertex
   whose two cyclic neighbours are ordinary, and every matching pair.
   Each eligible root/pair generates both endpoint orders and both
   directions. The source's one loss is divided by its complete number
   of generated outputs.

3. **Zero-ordinary-root entry.** If a long source has no eligible ordinary
   root, the actual code emits no recovery edge. Its positive source loss
   remains open; no synthetic core-root edge is silently inserted.

For every source, the audit recomputes its pool withdrawal from the pinned
pool rows:
`ell_s = sum_{p in P_s} rho_p * f_s`.
It then rebuilds the exact target keys and edge weights from the production
branches and compares them with the stored edge receipts.

### 58.3 Recomputed actual allocator census and complete receiver reconciliation

The deterministic reconstruction gives:
- 5,760 unique source rows;
- exit-count histogram: 2,880 sources with 4 exits, 1,440 with 12,
  720 with 24, and 720 with zero exits;
- 46,080 positive recovery edges: 11,520 `short-core` and
  34,560 `long-ordinary`;
- short-core roots are all core root 10; long-ordinary roots are
  ordinary vertices o5 through o9;
- the 720 zero-exit sources are exactly the sealed zero-ordinary-root
  long rows;
- total source loss recomputed: `1800720/3311`;
- actual positive restoration recomputed: `1689840/3311`;
- zero-exit open mass recomputed: `1440/43`.

The rebuilt edge multiset (source ID, operation kind, root, borrowed
pair, endpoint order, direction, and complete directed receiver key)
equals the stored 46,080-edge multiset exactly. Every stored positive
per-exit weight equals `ell_s / generated_exit_count`. The audit also
recomputes `Delta_t` and incoming edge count for all 21,600 actual
receiver columns; both match the fixed-point receiver ledger exactly.

### 58.4 Result for the 1,440 candidate keys: actual versus proposed flow

All 1,440 candidate keys have core singleton root 2 and matching
`{(0,8),(7,9)}). The recomputed fixed allocator has:
- zero positive edge records whose complete receiver key is one of the
  1,440 candidates;
- zero actual positive inflow per candidate key;
- zero actual positive inflow in total over the candidate set.

This is not inferred from a stored zero-Delta field. It follows from
rebuilding all 46,080 production outputs. The only actual production
roots are core root 10 in the short branch and ordinary roots in the
long branch; no candidate root-2 key is emitted. The 720 source IDs
attached to the candidate manifest are precisely the zero-exit long
sources, so the fixed long-ordinary branch emits no edge for them.

The proposed root-2 repair is a different edge family and is not present
in the fixed allocator's 46,080 records. Its proposed arithmetic remains:
two zero-exit source rows per candidate, each with loss `2/43`,
each assigning `pi=1/4` to that candidate, hence `1/86` per source
and `1/43` per candidate. This is a proposed new allocation, not an
already-booked actual flow.

The exact candidate column ledger is
`H=91/215`, `S0=12/47`, `SK=15/94`,
`SW=3271/20210`. After the proposed `1/43`, the arithmetic remainder
is `2801/20210`. With the current fixed allocator's recomputed inflow
zero, the candidate's current booked recovery increment is zero; the
proposed `1/43` must be kept separate.

### 58.5 First remaining allocation entry: ROUND36 residual redistribution

This closes the positive-flow coverage of the **implemented fixed R62
recovery allocator** and the proposed root-2 repair's bookkeeping
distinction. It does not close every allocation permitted by the broader
ROUND36 residual network.

ROUND36 §§2–3 defines a separate residual-flow mechanism on selected old
rows and allowed old source-to-column edges, with reverse capacities
`f_st`, forward ceilings `u_st-f_st`, and one residual capacity
`r_t` per target column. That mechanism is not an extra list of
positive edges in the fixed-point generator and has no completed
1,440-column R36 flow/cut certificate in this checkpoint.

For the candidate keys, the known qualified inverse relation has the
already established 8 short C4 slots and 2 long C14 slots. The short
sources have empty selected-pool sets; the two long sources are the
paired zero-root rows. This identifies the known R21 row identities
that can directly meet these columns. It does not by itself bound
rerouting through those rows or intermediate columns under an arbitrary
R36 residual flow. Nor does it exclude an unlisted non-I production
mechanism.

Thus the first remaining entry is the actual R36 residual-flow allocation
on this selected row/column relation: it needs a concrete flow and
receiver receipts, or a cut certificate that bounds its net increment
at each of the 1,440 keys. The broader unknown non-I source family
remains separately unclassified. No unknown traffic is assigned zero.

### 58.6 Executable checkpoint and remote CI state

New checker:
`research/round62_actual_allocator_audit/audit_r62_actual_allocator_coverage.py`,
blob `5fb53214d746ca6a33793d13a994426be18e2df3`.

New exact-SHA workflow:
`.github/workflows/narayanan-r62-actual-allocator-audit.yml`,
blob `8c389e8dde331ef9639c025638b36fdba517e34c`.

The local deterministic reconstruction against the two pinned JSON
inputs passed. The corrected exact-SHA workflow also completed:
[Run 48475824200](https://github.com/hang4309/open-math-research/actions/runs/48475824200),
job `148911009289`, SUCCESS. The exact trigger and checkout SHA both
equal `f6d2b29b228926fae398fe1a24f2da257e03cb24`. The actual log confirms
the production allocator blob check, pinned input downloads, Python
3.12.16 compilation, full source/edge recomputation, all 21,600 receiver
Delta/count reconciliations, final checkout-SHA equality, and artifact
upload.

Artifact `16368142322` was downloaded and independently rehashed:
- ZIP: 3,226 bytes, SHA-256
  `2dcaa1c1d7e1d103616f204cc51da467d462a9d864e5311d0c5cf7ad463670c0`;
- JSON: 3,463 bytes, SHA-256
  `4a7f3d7efa383970cf5279a6d953e3ffba87ad6056e91ba0a2f2488a486f1882`;
- log: 3,057 bytes, SHA-256
  `38dc48b78cea428d31eeba0d72de3dc4f7c8cd189e668c4a3bfbb636cc2cac4f`;
- SHA receipt: 106 bytes, SHA-256
  `0990919c748bbfc469e3a31c3b5e5ff06ec421e922872c9e1a5a71b538d4a1fb`.

The uploaded report independently states 46,080 recomputed positive
edges, exact stored identity/weight equality, 21,600 receiver reconciliations,
zero actual hits in the 1,440 candidate keys, and separates the proposed
`1/43` repair from the actual allocator's zero booked inflow.

The preceding workflow-file commit
`41cb7c97d2c887ce1c16bac0cf20d1f552f59599` had an escaping defect in
GitHub expression literals and is superseded by the corrected workflow
blob above. Its run is not used as evidence.

No Lean formalization or Lean run was performed. The unknown external
flow bound `2801/20210`, global `1440/43` restoration, and arbitrary-n
Narayanan inequality remain OPEN. No main, CRIM, Draft PR #5, R63,
issue reply/closure, or email action was performed.


## 59. ROUND36 reverse-reachable residual network for the 1,440 candidate columns — 2026-12-10

### 59.1 Exact continuation and input pins

This checkpoint starts from §58 tip
`d63231aca8f57ad73b5f076640f62b3188b9c5a1`. It does not rerun
§55–58 or the fixed allocator audit.

Pinned inputs:
- fixed-point JSON SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- 1,440 candidate JSON SHA-256
  `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.

Production primitive source:
`research/round62_one_column/r62_t10_independent_fixed_point.py`,
Git blob `8414f6f64cd8aa2edad910a9a8df6fc457db40c4`.

### 59.2 Row-set split prevents double counting

The candidate column's complete qualified R21 load is
[
H=8(1/20)+2(1/86)=2/5+1/43=91/215.
]
The R36 old selected-row set (S) contains only the 2,880 qualified
short C4 inverse rows:
- 8 such old rows at each candidate column;
- each has (D_I=20), original (K,W\\ge1), and (f_{st}=\\beta_s/W_s=1/20);
- each has no positive R25 selector root, hence no T10 pool withdrawal;
- each old row has four candidate neighbours among its 20 F-legal I outputs.

The two long C14 inverse rows at each candidate are NOT placed in (S).
They are the 720 zero-ordinary-root rows already recorded in §55/§58:
- 720 rows, paired into 360 opposite-direction groups;
- each has source loss (2/43), four proposed restoration targets, and no
  actual fixed-allocator recovery edge;
- their existing normalized candidate-column contribution is frozen
  traffic (2(1/86)=1/43) per candidate.

Thus the candidate's frozen outside traffic is
[
h_t=S0+SK+1/43,
]
while the selected old row load is (H_S=2/5). The actual R36 residual is
[
r_t=1-h_t-H_S=SW=\\boxed{3271/20210}.
]
This split treats the long rows as frozen baseline plus a separate proposed
restoration demand; they are not counted both as old rerouting rows and
as new group demand.

### 59.3 Full reverse-reachable old relation

For each selected short source row (s), the auditor generates every
F-legal ROUND21 I forward output over every Q root, every matching pair,
both endpoint attachment orders, and both directed output orientations.
The complete old relation (N(s)) is therefore generated from the
actual forward rule, not inferred from a cached candidate-incidence table.

Exact local reconstruction:
- selected old rows: 2,880, all (D_I=20);
- allowed directed old edges: 57,600;
- distinct full directed physical target columns, including intermediate
  columns: 18,720;
- each candidate key has exactly 8 selected old rows;
- each selected old row has exactly 4 candidate neighbours;
- each proposed group reverse-reaches 32 selected old rows. The 2,880
  short rows overlap across four groups each; this overlap is retained,
  not treated as private group capacity.

For each legal old edge,
[
f_{st}=1/20,\\qquad u_{st}=1,\\qquad u_{st}-f_{st}=19/20.
]
The reverse arc capacity is the actual normalized old weight (f_{st});
the forward capacity is the R36 §3.1 unrestricted ceiling on the same
declared legal relation. The edge relation is separate from the fixed
allocator's 46,080 recovery edges and from the proposed new group edges.

Canonical local manifests:
- old-row keys SHA-256:
  `8d35fab0ab8da4393b282f2edbd3080ef81c19f6a0daaf1322709b6c8da05325`;
- all 18,720 intermediate/candidate target keys SHA-256:
  `bfe3490230ba04b26c74d70a040f0f00dd694e51c9f928b8257870b2255cbe15`;
- 57,600 directed old-edge identities SHA-256:
  `0e5e3ba00f426f1800ddb4f65977d7640ba362519de4fa8e8f9e07ea880e41ed`.

The R36 cut (36.4) for candidate subsets does not require a fabricated
outside-column residual. For (Z) contained in the 1,440 candidate keys,
each selected row has (k_s=|N(s)cap Z|le4), so
[
sum_{t
otin Z}(u_{st}-f_{st})
=(20-k_s)19/20ge k_s/20=f(s,Z).
]
Therefore the exact row-min term is (f(s,Z)). Double counting the eight
selected old rows at each candidate gives
[
sum_{sin S}f(s,Z)=|Z|,2/5.
]
Together with (r_t=SW), the candidate-subset cut RHS is
[
|Z|\\left(2/5+3271/20210\\right)=|Z|\\cdot 2271/4042.
]

### 59.4 Proposed repair demand and explicit feasible R36 flow

The 360 opposite-direction groups partition the 1,440 candidate keys
into four-key sets (P_g). Their proposed demand is the two frozen
long-row losses:
[
d_g=2(2/43)=4/43.
]
For any candidate subset (Z), the number of complete four-key groups
contained in (Z) is at most (|Z|/4), so
[
sum_{g:P_gsubseteq Z}d_gle |Z|/43
< |Z|\\cdot 2271/4042.
]
The strict cut slack is at least (2177/4042) per candidate key. For
one complete group, the R36 cut capacity is (4542/2021), against
demand (4/43).

There is also an explicit joint feasible flow, requiring no old-row
reroute arcs: send (1/43) from each proposed group to each of its four
candidate keys, then send that amount through the candidate's residual
sink arc. This saturates (4/43) per group and (1440/43) in total.
It is a proposed new allocation, not an edge in the fixed allocator's
old 46,080-edge table.

After this proposed flow, each candidate sink has exactly
[
SW-1/43=\\boxed{2801/20210}
]
remaining. Hence any further net increment that is actually admitted
through the same R36 candidate-column sink arc is bounded by
(2801/20210) per candidate.

This is conditional on the same R36 column-capacity model. It does NOT
prove that every conceivable non-I operation is represented by one of
these group nodes or that all unknown external traffic must enter through
this declared relation. The first missing input remains a complete
production definition for each unclassified non-I operation: its source
identity, directed target set (P_g), demand, and allowed old-row/column
incidences. Unknown external traffic is not set to zero.

### 59.5 Executable checkpoint and exact-SHA CI state

New checker:
`research/round62_r36_subnetwork/audit_r36_candidate_subnetwork.py`,
blob `7709df4507d7b3d33f121004eaf5a26233b3f6e9`.

New workflow:
`.github/workflows/narayanan-r62-r36-subnetwork.yml`,
corrected blob `26601ba33d5cf25abcd9e54abf5854c9e1c6cd0b`.

The local prototype produced the exact row/column/edge counts and
manifest hashes above. The exact committed checker additionally verifies
the zero-positive-R25-root condition for all selected short rows and the
opposite-direction pairing of all 360 frozen long-row groups.

Exact-SHA run:
[48479949220](https://github.com/hang4309/open-math-research/actions/runs/48479949220),
job `148924803179`, trigger SHA
`cdd3e9457f40996efb3eed4843f1b8443d099ddd`. This status is superseded: Run `48479949220`, job `148924803179`, completed SUCCESS on exact trigger/checkout SHA `cdd3e9457f40996efb3eed4843f1b8443d099ddd`. Artifact `16369797164` is independently downloadable (570,076-byte ZIP; SHA-256 `6c91d4a41c36e84e61052154bbdd133ebe2e04d550a242f7b2bbc40fc6d5ed20`). This run is the remote receipt for the R36 candidate subnetwork, not a global external-flow proof.

No Lean formalization or Lean run was performed. The unknown non-I
external-flow bound, global (1440/43) restoration in the presence of
every external family, and arbitrary-n Narayanan inequality remain OPEN.
No main, CRIM, Draft PR #5, R63, issue reply/closure, or email action was
performed.


## 60. Root-2 repair reconciled with the original 5,760-row R21/R25/R52 ledger — 2026-12-10

### 60.1 Exact inputs and independent artifact download

This checkpoint starts from the §59 handoff tip
`6869864e4891a40515abe266cc0b4be9839015cb`. It does not rerun
§55–59. The actual fixed-point and 1,440-key structural inputs were
downloaded and byte-hashed:
- fixed-point JSON:
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- structural candidate JSON:
  `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.

The prior R36 edge artifact `16369797164` was independently downloaded:
570,076 bytes, ZIP SHA-256
`6c91d4a41c36e84e61052154bbdd133ebe2e04d550a242f7b2bbc40fc6d5ed20`.
Its report, 57,600-edge manifest, and receipt were inspected. The pinned
fixed-point JSON contains the original 5,760 source rows, 46,080 old
R52 recovery edges, 21,600 old receiver columns, and 720 zero-exit long
rows.

### 60.2 Correct ledger interpretation: these are old R21 rows with deficits

The 720 rows are existing qualified ROUND21 source rows (matching size
three), not new ROUND25 rows (whose matching size is zero). Therefore they
must not be represented as 360 new ROUND25 group rows under ROUND36 §2.1.
The §59 four-key pairing is a convenient direction-pair index, not a
change in source-row type.

For each of the 720 source rows, the actual definitions give:
- operated directed Q has length 13;
- (D_I=86), (K\\ge1), (W\\ge1);
- every one of its 86 full directed F-legal I outputs has original
  normalized weight (f_{st}=\\beta_s/W_s=1/86);
- the selected positive R25 signature is root 10, support
  (T=(0,8,7,9,10)), with the actual borrowed domino ((o_8,o_9))
  and per-direction weight (1/2);
- its exact (P_s) contains four actual R25 pool keys, each with
  (\\rho_t=1), so its already-applied withdrawal is
  (ell_s=4(1/86)=2/43).

The four (P_s) edges have already been removed by the R25 pool closure.
Every such pool column has (\\rho_t=1), (h_t=1), and
post-withdrawal load 1; none is an old R52 recovery receiver column.
**The root-2 repair does not withdraw from those pool columns again.**
After the already-applied R25 withdrawal, each source row retains 82 of
its 86 old I edges, total row mass (82/86=41/43).

### 60.3 Actual root-2 outputs and complete directed repair edges

For each of the 720 full source keys, regenerate all 86 I outputs from
the production F predicate and forward operation. Exactly four distinct
outputs per source lie in the 1,440 complete candidate-key manifest.
Each of these four:
- is generated by rotating the same directed Q to root 2;
- borrows the same actual ((o_8,o_9)) matching pair selected by its
  positive T-support R25 operation;
- uses one of the two endpoint attachment orders and one of the two
  directed even-cycle orientations;
- has all directed even-cycle edges F-legal, retains the four actual
  satellite C5s and the old C4, and leaves matching ({(0,8),(7,9)});
- matches the complete candidate physical key, including root, every
  directed cycle, residual matching, and orientation.

There are 2,880 new repair edges, each of weight (1/86). Each source
row adds one such edge to each of its four candidate outputs. The
candidate outputs were already among the row's 82 surviving old I edges
at baseline weight (1/86); the repair increments those same source-edge
weights to (2/86=1/43). Thus each repaired row is conserved exactly:
[
82/86+4/86=1.
]

The 720 source rows form 360 opposite-Q-direction pairs. Every candidate
key is reached by exactly the two source IDs recorded in its manifest,
one from each direction. Thus each of the 1,440 candidate columns receives
[
2(1/86)=1/43.
]
The source-side repair demand is exactly
[
720(2/43)=2880/86=\\boxed{1440/43}.
]

### 60.4 Original H/S0/SK/SW and old recovery are counted once

For each candidate, the audit recomputes the inverse slots rather than
trusting the stored ledger:
- 8 qualified short C4 rows contribute
  (H_{\\rm short}=8(1/20)=2/5);
- the two qualified long C14 rows are exactly the two source rows in the
  candidate manifest and contribute
  (H_{\\rm long}=2(1/86)=1/43);
- hence the original (H=91/215), with
  (S0=12/47), (SK=15/94), (SW=3271/20210).

The original (H_{\\rm long}=1/43) remains in the baseline. It is not
removed and re-added. The new root-2 repair contributes a separate
(1/43). No old R52 recovery edge targets any candidate key; all 46,080
old R52 edges and their total mass are left unchanged. All 21,600 old
receiver columns remain capacity-feasible.

The final candidate load is therefore
[
H+S0+SK+1/43
=\\frac{17409}{20210}<1,
]
leaving exactly
[
\\boxed{2801/20210}
]
at every candidate. The 1,440 new candidate columns are disjoint from
the old R52 receiver-column table. The already-closed R25 pool columns
are also unchanged; no pool withdrawal is counted twice.

### 60.5 Where (1440/43) closes

In the pinned reachable fixed-point population:
- 5,040 source rows already receive their exact source loss through the
  unchanged 46,080 old R52 recovery edges, total
  (1689840/3311);
- the remaining 720 source rows have zero old recovery edges and are
  restored by the 2,880 new root-2 edges, total
  (1440/43=110880/3311).

Consequently:
[
\\frac{1689840}{3311}+\\frac{1440}{43}
=\\frac{1689840+110880}{3311}
=\\boxed{\\frac{1800720}{3311}},
]
which equals the total source loss of all 5,760 rows. Every row in this
pinned reachable population is restored exactly once. This finite
source-row conservation statement was subsequently verified by exact-
production Run 48502629623 on checkout bb14b7ccf53386cf9d3266f766020cce1a1e2daf,
using checker blob a5ffca0b7904c7312d470bd0a267d6aa6cd6267f.

Thus (1440/43) closes at the **finite R21 source-row conservation /
R52 restoration layer for this 5,760-row reachable fixed point**. It is
not a closure of the historical external 11,520-row source population,
does not classify every non-I operation, and is not an arbitrary-(n)
theorem.

### 60.6 Reproducible checker and local replay receipt

New executable:
`research/round62_root2_ledger_repair/audit_root2_repair_ledger.py`,
blob `c6ec503963f904fcc4e0297e674941be27819128`.

The checker regenerates the full 86-output directed I relation for every
zero-exit source, recomputes each (P_s) using the positive R25 selector,
checks the four root-2 outputs and their F edges/directions/full keys,
recomputes each candidate's inverse-slot H/S0/SK/SW ledger, and reconciles
old plus new row restoration and column capacity. It emits the 2,880
full-key repair edges as JSONL.

Local independent deterministic replay against the byte-pinned artifacts
passed. Its mirror-primitive prototype produced:
- report SHA-256
  `193397fefd6119597433cc6d84be127a500ff2fd88513a6fda5fc0c1fe240c65`;
- 2,880-edge JSONL SHA-256
  `2cd7a46140527412170cd99650f3f59aa6ad389ce2cf01a612a7c980027d3da9`,
  2,606,400 bytes.

Compact receipt:
`research/round62_root2_ledger_repair/LOCAL_REPLAY_RECEIPT.json`.
The receipt labels these as local prototype outputs, not a remote CI
artifact. The later exact-production CI report SHA differs because the CI
report includes run-specific timing and cache telemetry; the complete
2,880-edge JSONL SHA is identical across local and CI outputs. The local
whole-report SHA is not a CI artifact identity.

No dedicated remote CI was run for this checkpoint. The receipt/handoff
commit uses `[skip ci]` to avoid triggering the repository's broad legacy
workflow set again. The two earlier code pushes in this continuation
(`a52364a440cf7f60cc38dad65634f5034502fb84` and
`a082722735ce1110806477de41ea464345823c2d`) automatically triggered
the repository's existing round 45–60/R61 workflows; those runs completed
SUCCESS, but they were automatic push side effects, were not manually
dispatched, and are not evidence for this new root-2 repair. No §55–59
result is being re-used as a new run.

No Lean formalization or Lean run was performed. No historical external
11,520-row closure, unknown non-I operation bound, or arbitrary-(n)
Narayanan inequality is claimed. No main, CRIM, Draft PR #5, R63,
issue reply/closure, or email action was performed.


## 61. Exact-production CI for the 5,760-row root-2 finite repair — 2026-12-10

### 61.1 Starting point and exact source pins

This continuation starts from the §60 handoff tip
`85ddfc15398c54a1c47d028a06e5dab2f3b20646`. No §55–59 audit or
historical fixed-point generation was rerun.

The actual production allocator module is pinned by Git blob
`8414f6f64cd8aa2edad910a9a8df6fc457db40c4`:
`research/round62_one_column/r62_t10_independent_fixed_point.py`.

The strengthened exact-data verifier is
`research/round62_root2_ledger_repair/audit_root2_repair_ledger.py`,
blob `6f4969ae34b28a2c9abc8cebc682e0cba38e0248`. It imports the
production module from the exact checkout; the previous local mirror
receipt in §60 is not treated as evidence for this checkpoint.

Pinned inputs are the already existing immutable artifacts:
- fixed-point artifact `16073620534`, from Run `47847555674`,
  member SHA-256
  `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`;
- candidate artifact `16280166914`, from Run `48295763957`,
  member SHA-256
  `9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb`.

### 61.2 What the exact-production checker now does

The checker is run only after the workflow verifies both Git blobs and
both input member SHA-256 values. It uses the checked-out production
module's actual `F`, `forward_outputs`, `positive_pool_outputs`,
`derive_positive_root_signatures`, `inverse_slots`, and physical-key
normalization.

It independently:
1. checks every old R52 edge source key, source weight receipt, and
   per-source allocation count;
2. rebuilds the actual old-edge `Delta_t) and incoming-edge count from
   all 46,080 stored old recovery edges;
3. recomputes the inverse-slot H/S0/SK/SW ledger for all 21,600 old
   receiver columns, and checks the reconstructed Delta, final load,
   remaining margin, and capacity against the source records;
4. recomputes the candidate H/S0/SK/SW ledger from all 36 inverse slots
   for each of the 1,440 new candidate keys;
5. regenerates all 86 F-legal directed I outputs for each of the 720
   zero-exit sources using the exact production forward operation;
6. replays the actual positive R25 selector and verifies its four
   already-withdrawn P_s pool keys, root 10, support T, direction weight,
   (\\rho=1), and no second withdrawal;
7. selects the four root-2 outputs, verifies both endpoint orders and
   both directions, every F edge, complete target physical key, and
   their existing baseline weight (1/86);
8. adds exactly one (1/86) repair increment to each of those four
   existing source-target edges, checks every source row sums to one,
   every candidate receives exactly two source contributions (1/43),
   and every candidate column remains at or below capacity.

The same `verify_joint_repair` entrypoint is used for the positive
reconciliation and four mutation controls:
- remove one repair edge;
- flip one output direction while keeping its old target key;
- duplicate-book one repair edge;
- raise one repair increment enough to exceed the target column capacity.

The corrected verifier checks the full old receiver ledger, not merely
the stored `capacity_pass` flag. It is intended to emit the complete
2,880-edge JSONL plus a report with per-source and per-column checks.

### 61.3 Narrow exact-SHA workflow and current state

Workflow:
the dedicated root-2 ledger-repair workflow,
blob `f8727eab013690da9b927f33e6675f152ccfd605`.

The corrected narrow run is
[48488510343](https://github.com/hang4309/open-math-research/actions/runs/48488510343),
job `148953308537`, exact trigger/checkout SHA
`886d221afc1950fcbf8f7d25c287e985ccb78233`. This status is superseded by §62.1: Run `48488510343`, job `148953308537`, completed FAILURE on exact checkout `886d221afc1950fcbf8f7d25c287e985ccb78233`, with the serialized-source `recovery_edge_count` schema mismatch. It produced no report, edge manifest, or artifact.

Two earlier narrow runs are not evidence:
- Run `48488113035`, job `148951976616`, checked the earlier
  verifier blob `568cf6e26773daf96bf9c124a3fe04644ca89b1b`; its
  missing-edge negative-control diagnostic was subsequently corrected.
- Run `48488494033` was automatically triggered at an intermediate
  commit where the workflow's checker-blob pin lagged the checker update;
  it is a stale-pin preflight, not a validation result.

The pushes automatically queued some pre-existing round 45–60/R61
workflows through their existing push triggers. They were not manually
dispatched or rerun and are not evidence for this finite-repair audit.
No historical round was used as a substitute for this exact-SHA run.
The final HANDOFF commit uses `[skip ci]` to avoid another broad push
trigger.

### 61.4 Scope boundary and next step

Until Run `48488510343` completes and its actual job log and uploaded
report/edge manifest are independently read and rehashed, the 5,760-row
finite repair remains locally/structurally specified, not newly
CI-verified. The prior §60 local mirror result is not upgraded.

If the exact-production run passes, the next task is the first
source-by-source audit of the historical additional 11,520 external
rows: recover the first complete normalized source key, its actual
production entry, direction, F-legal outputs, and positive weight, then
test whether it can hit one of the same 1,440 complete candidate keys.
Do not infer zero external traffic from this finite 5,760-row result.

The finite (1440/43) closure remains scoped to the pinned 5,760-row
reachable population. Historical 11,520-row coverage, the global
unknown-flow bound (2801/20210), and the arbitrary-(n) Narayanan
inequality remain OPEN. No Lean formalization or Lean run was performed.
No main, CRIM, Draft PR #5, R63, issue reply/closure, or email action
was performed.


## 62. Correct serialized-source recovery contract after exact-production CI failure — 2026-12-10

### 62.1 Preserved failed run and precise cause

Starting point was §61 tip
`43c8d0e6e05567cc3b6e663e6b9f993cf48566cd`. The requested narrow
production replay Run
`48488510343`, job `148953308537`, actually FAILED on exact checkout
`886d221afc1950fcbf8f7d25c287e985ccb78233`. Its actual log confirms:
both fixed input member SHA checks passed, the production module and
checker py_compile passed, and the main audit failed at
2026-12-10 06:40:35 UTC with
`R62_ROOT2_LEDGER_REPAIR_REJECT: 'recovery_edge_count'`. The report,
edge manifest, final SHA receipt, and artifact upload were skipped.
No artifact exists for that failed run.

The root cause was a schema mismatch, not a mathematical counterexample:
`recovery_edge_count` and `per_exit_restore` are transient fields
written into the in-memory `source_map` at production module lines
463–463, but they are intentionally absent from serialized
`fixed_point.source_rows` (the serialized source row schema is emitted
earlier with source identity, D_I/K/W/beta/f_s/P_s/source_loss only).
The actual serialized per-exit weights live on each member of
`actual_recovery_edges`. The checker had incorrectly attempted to read
the transient in-memory fields from serialized rows.

### 62.2 Corrected source reconstruction

The checker now removes that invalid dependency. It regenerates every
source row's actual R52 output family directly from the checked-out
production module:
- `|Q|=3`: production canonical core-pair selection and its four
  short-core outputs;
- `|Q|=13`: the exact ordinary-root eligibility test, every eligible
  root, every matching pair, and the four forward outputs per root/pair;
- zero eligible ordinary roots: the production empty-output branch.

For each serialized source, the regenerated output count and per-exit
weight are computed as
[
N_s=|\\operatorname{Outputs}_{\\rm production}(s)|,\\qquad
p_s=ell_s/N_s
]
(with (N_s=0) only for the exact long zero-root cohort). The checker
then compares the regenerated full directed identity set
(source ID, complete target physical key, operation kind, root, borrowed
pair, endpoint order, direction) against the 46,080 actual edge records.
It checks every serialized edge's `per_exit_restore` against the
independently regenerated (p_s), checks edge-index completeness, and
checks source-row sums against the source's actual `source_loss`.
No missing field is replaced by a default, and no count is compared to
itself.

The four same-entry negative controls remain: missing edge, wrong
direction, duplicate booking, and over-capacity mutation. The corrected
missing-edge test expects the actual receiver-source-incidence diagnostic.
The same `verify_joint_repair` positive verifier remains the entrypoint
for all four mutations.

### 62.3 Corrected exact-SHA run

Corrected checker blob:
`c12d2efedaae089e19b7a721838a73b5f4632791`.

Production module blob remains:
`8414f6f64cd8aa2edad910a9a8df6fc457db40c4`.

Workflow blob:
`16863bbec74aef7ec7718075ca562430cad19dbd`.

The corrected workflow run is
[48490674208](https://github.com/hang4309/open-math-research/actions/runs/48490674208),
job `148960504237`, trigger/checkout SHA
`432d76325d9534515b0b5502ecf39a9f8f5215e2`. This status is superseded by §63.1: Run `48490674208`, job `148960504237`, completed CANCELLED on exact checkout `432d76325d9534515b0b5502ecf39a9f8f5215e2`; it hit the 60-minute workflow timeout after the main audit ran, and produced no report, edge manifest, or artifact.

Intermediate runs are preserved and not treated as success:
- Run `48490534196`, job `148960057193`, failed at the workflow
  preflight because it pinned the prior checker blob
  `6f4969ae34b28a2c9abc8cebc682e0cba38e0248`, while the checkout
  already contained the newer checker.
- Run `48490592401`, job `148960241677`, was queued on the
  intermediate checker/workflow commit `61082e08149629a67e7550812209d96592b7734c`;
  it is not the final corrected workflow run.
- Run `48488510343` remains the actual serialized-field KeyError failure
  described above.

The final HANDOFF commit uses `[skip ci]`; it does not replace or alter
the exact checkout SHA of Run `48490674208`.

### 62.4 Scope boundary

Until Run `48490674208` completes, the 5,760-row finite repair is not
newly verified against the corrected exact-production source-row
reconstruction. Do not proceed to historical external 11,520-row
source search before that run's actual job log and artifact are checked.

No §55–59 audit was rerun. No Lean formalization or Lean run was
performed. The finite (1440/43) claim remains scoped to the pinned
5,760-row population; historical external-source coverage, unknown
external-flow bounds, and the arbitrary-(n) Narayanan inequality
remain OPEN. No main, CRIM, Draft PR #5, R63, Claude issue reply/closure,
or email action was performed.


## 63. Cost diagnosis and semantic-preserving R62 verifier optimization — 2026-12-10

### 63.1 Exact canceled run

Starting point is §62 tip
`ce86f0b1f1a772c9100d4e3f367365955cf49167`. The corrected exact-
production replay Run
[48490674208](https://github.com/hang4309/open-math-research/actions/runs/48490674208),
job `148960504237`, completed as CANCELLED, not failed mathematically.
Its exact checkout was
`432d76325d9534515b0b5502ecf39a9f8f5215e2`. Input SHA checks, both
blob pins and both py_compile steps passed. The main audit ran from
06:54:41.897 UTC to 07:54:45.763 UTC and was cancelled at the workflow's
60-minute timeout. It produced no report, edge manifest, final checkout
receipt or artifact. There was no mathematical rejection diagnostic.

### 63.2 First concrete cost defect: repeated full old-edge key reconstruction

The first directly countable pathological operation was in the candidate
column loop: for each of 1,440 candidates, the checker rebuilt
`{physical_key(edge.receiver_key) for edge in old_edges}` over all
46,080 old recovery edges. This performs
[
1440\times46080=66,355,200
]
full physical-key normalizations and repeated cycle/matching sorting.
The same fact was already available from the old-edge target counter.
The checker now computes `old_receiver_key_set=set(old_by_target)`
once, then does O(1) membership checks. This is semantics-preserving:
the set contains the same complete directed physical keys.

A second avoidable scan built the two source IDs for each candidate by
rescanning all 720 repaired source rows 1,440 times (1,036,800
source/key membership checks). It is now inverted once into
`candidate_sources_by_key`, then checked against each target's manifest.

### 63.3 Repeated forward regeneration inside the same-entry verifier

The original positive verifier called the exact production
`forward_outputs` once for every one of the 2,880 repair edges. It was
then repeated by the missing-edge and over-capacity negative controls,
which both traverse the complete edge set. Thus the same
(source, root-2 rotation, borrowed pair) forward output family was
regenerated across three full passes; the direction-mismatch negative
control also entered the verifier.

The checker now records a complete production-output lookup while it
regenerates all 86 actual I outputs for each of the 720 source rows.
The joint verifier checks every repair edge against that exact
production-generated lookup, keyed by source ID, root, complete
borrowed pair, endpoint order and direction. All complete target keys,
F edges, source receipts, row sums and candidate capacities are still
checked. The four negative controls use the same verifier and same
lookup, so mutations cannot bypass the positive path.

### 63.4 Inverse-slot source-statistics memoization and bounded profile

The expensive inverse-slot loop invokes `source_stats(q,m,e)` for
each of the 36 slots of each receiver. The function is pure in its full
directed source arguments. The verifier now wraps that exact production
function with a bounded `lru_cache(maxsize=200000)`, keyed by the full
`(Q, matching, retained-even)` tuple. It does not cache by an
orientation-free key. No slot, source, target, direction or weight is
removed. Cache hit/miss counts are included in the final report.

A bounded exact-production profiler was added:
`research/round62_root2_ledger_repair/profile_root2_audit_cost.py`,
blob `33c4b214c9ae76b418132932c4b78e3d0100dc6e`. It samples 16 old
receiver columns, 16 candidate columns and 32 source rows from the
byte-pinned inputs, records raw inverse-slot/source-statistics timings,
then repeats inverse-slot calls with memoization and checks the SHA-256
fingerprint of every complete returned slot list is identical. This is
profiling, not a reduced-coverage proof.

### 63.5 Full checker instrumentation and exact pins

The optimized full checker is
`research/round62_root2_ledger_repair/audit_root2_repair_ledger.py`,
blob `a5ffca0b7904c7312d470bd0a267d6aa6cd6267f`.
It emits stage timings for:
- input load/index;
- all 21,600 old receiver inverse ledgers;
- regenerated old-source output identities and weights;
- all 720 root-2 source rows and 2,880 edge generation;
- all 1,440 candidate inverse ledgers;
- positive joint verification and four negative controls;
- report and edge serialization.

The exact production module remains blob
`8414f6f64cd8aa2edad910a9a8df6fc457db40c4`. The full workflow pins
the exact optimized checker blob and production module blob.

### 63.6 Actual profiling and full-run status

The bounded exact-production profile completed:
[Run 48502357407](https://github.com/hang4309/open-math-research/actions/runs/48502357407),
job 148999527135, exact trigger/checkout SHA
8d59c8907b6aa6af05e5605a7bde107b42ddf13c. Artifact 16381876028 was
independently downloaded: ZIP 2,171 bytes, SHA-256
6728aaa9ac34c034fcc5dde0bf61cad1c7ab0313ac01a538620d9e3480d07418;
profile JSON SHA-256
3fd6748412b437c34ed437dc688566aba5f6d37980325f55d668b739c6791c03.
The 32-call sample returned 1,152 slots and identical complete output
fingerprints with and without memoization. It had zero cache hits because
the sampled source keys were unique; do not infer a cache speedup from
this bounded timing sample.

Optimized exact-production full replay:
[Run 48502629623](https://github.com/hang4309/open-math-research/actions/runs/48502629623),
job 149000455180, completed SUCCESS. The actual job log confirms exact
trigger/checkout SHA
bb14b7ccf53386cf9d3266f766020cce1a1e2daf. Artifact 16382760970 was
independently downloaded and every member rehashed:
- ZIP: 214,784 bytes, SHA-256
  4358143f58921880bd75a182f71f890a66c9f090faf02718db45ccbd51ecf536;
- report: 11,688,581 bytes, SHA-256
  055e5fd621b350d2fdc255719dd77c9d7d77136f9436e04d731bc57e797c160a;
- 2,880-edge JSONL: 2,606,400 bytes, SHA-256
  2cd7a46140527412170cd99650f3f59aa6ad389ce2cf01a612a7c980027d3da9;
- log: 4,883 bytes, SHA-256
  6c24dc0d7289c3a7d8a4fa2adb4836cf767f5b623fbe1dae21279b6f90af94b9.

The report confirms 720 repaired source rows, 2,880 directed repair
edges, 1,440 candidate columns, all source rows conserved, all candidate
columns within capacity, and four same-entry mutation controls rejected.
The original 46,080 old edges and 21,600 old receiver columns were
recomputed; no old edge targets a candidate key. The source-statistics
cache recorded 141,120 hits and 688,320 misses. The full audit took
139.234963 seconds before serialization; the old 21,600-column ledger
stage took 91.328872 seconds.

The local mirror-prototype report hash in §60.6
(193397fefd6119597433cc6d84be127a500ff2fd88513a6fda5fc0c1fe240c65)
is not the CI report hash: the CI report includes run-specific timing
and cache telemetry. Do not compare these whole-report hashes as if
they were deterministic equivalents. The 2,880-edge JSONL hash is
identical to the local replay receipt and is the deterministic manifest
cross-check. The downloaded CI artifact, not the local prototype, is
the evidence for this run.

On the same bb14b7c push, seven unrelated legacy workflow runs failed:
48502629618, 48502629671, 48502629765, 48502629665, 48502629712,
48502629639, and 48502629674. The research-verification run
48502629618 and the R61 notation job inside 48502629712 explicitly
failed because notation_lint found the single unregistered token
root-2 in the workflow-path prose line. The R61 Lean and symbolic jobs
in 48502629712 succeeded. The other five failed runs are not used as
evidence for this R62 audit; their failures are not attributed to the
notation token without a separate diagnosis. No legacy workflow was
rerun here.

### 63.7 Scope and next step

The optimized full replay now verifies the finite 5,760-row population
against the exact production allocator. This supersedes the queued and
timeout states in §§61.3 and 62.3, but does not extend the finite result
to the historical external 11,520 pool-affected sources or arbitrary n.

The next obligation is to identify whether any historical external
pool-affected ROUND21-I source can hit the 1,440 candidate keys under
the complete directed physical-key relation. The exact candidate inverse
census is recorded in §64. Relative to the pinned 5,760-row population
boundary used by the exact-production repair, it excludes same-key
ROUND21-I collisions from outside sources with nonempty P_s on these
1,440 keys. The historical 11,520 count remains unverified; this does
not compute external source losses or prove a global external-flow bound.
The remaining non-I and full 44,640-column domains stay OPEN.

No Lean formalization or Lean run was performed. No main, CRIM, Draft
PR #5, R63, issue reply/closure, or email action was performed.


## 64. Historical external-source competition: exact ROUND21-I exclusion on the 1,440 candidate keys — 2026-12-10

### 64.1 Read-only issue and source boundary

Claude issues #63, #64, and #65 were read in full, including comments.
No issue was replied to or closed. Their warnings are retained:
the aggregate external summary is not a row-level source manifest;
non-I operation exclusions and negative-control coverage are not
upgraded by the finite root-2 replay; and the previous handoff had stale
run states and damaged LaTeX control characters.

The historical aggregate snapshot is
audit/narayanan01/r62_full_t10/external_receiver_competition_summary.json,
Git blob 77d8ee5779d88edc5947e7089df49c5f3d347db5. It reports 44,640
receiver columns, 1,607,040 formal inverse slots, 809,280 qualified
inverse incidences, 249,660 unique qualified inverse sources, 17,280
pool-affected sources, 5,760 seed-component sources, and 11,520
external pool-affected source rows with 25,920 external pool-affected
inverse incidences. This is historical provenance, not an accepted
current-branch result: the sibling README
(audit/narayanan01/r62_full_t10/README.md, blob
42274d7c51b09a58a6e0f6a094fec2569621caed) explicitly marks the old
1,440-pool / 5,760-source / 44,640-column outputs WITHDRAWN and says
they are not reproducible from the committed branch source. The
aggregate JSON contains counts only, not the 44,640 complete receiver
keys or the 11,520 full directed source keys.

The current closure source
(audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py,
blob 46fe363dbb82f9f6eeca1fba69e0a64a80b9da00) has a top-level
30-versus-19 POOL_SPECS assertion, as documented in the README. The
Issue #48 also records that changing the loop to the 19 positive-weight
roots exposes a second failure: the eight OPEN seed rows return zero
selected pool hits rather than four. The original 24,493-byte source
(SHA-256 7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328)
and normalized 24,527-byte source
(SHA-256 12f7f66736881d3959fa441966b27350cdfd19246c69ab57a402cd8e747c7867)
are not present as byte-verifiable files in this branch.

The read-only blocker script
(audit/narayanan01/r62_full_t10/reproduce_r62_t10_blockers.py,
blob 23f7708ba72b614cf68cbba4a3ab3bb2c3f4531d) was itself executed in
Run 47819912500, job 146631455891, on exact checkout
c39e6849277541975c77897e8462c6b244624591. The job completed SUCCESS
as a blocker reproduction, not as a closure pass. Its actual log reports
closure_import_blocker=REPRODUCED, row_level_reconciliation=NOT_PROVIDED,
root10_source_output_hash=NOT_REPRODUCED,
exact_branch_source_closure=BLOCKED, and
capacity_certificate_scope=WITHDRAWN_FROM_GLOBAL_CLAIM. It records the
following unit discrepancy: 129,600 total pool-affected inverse incidences minus
25,920 external incidences gives 103,680 internal inverse incidences;
the withdrawn certificate records 92,160 source-to-receiver recovery
edges, leaving a difference of 11,520. It separately reports 11,520
external source rows, but explicitly says row-level reconciliation is
NOT_PROVIDED and the root-10 source-output hash is NOT_REPRODUCED.
These equal integers are not evidence that the two sets are identical.
The 518,400 selected-support hits are pool-hit incidences (four per
pool-affected inverse incidence), not source rows.

The historical Run 47759848167 artifact 16033692170 is not the missing
global manifest. I independently downloaded its 40,604-byte ZIP
(SHA-256 2a156d3c60b18072340c24d133882504d89e8394a6e36e574bc23c8c916bade0).
Its all_pool_source_rows.json member is 1,572,427 bytes with SHA-256
f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3,
and contains 44 deduplicated source rows (32 long, 12 short; 8 OPEN),
not 11,520 external rows. Its other receiver data is a one-column
profile, not the 44,640-key manifest. The artifact was inspected only;
the old 43-point generator and Runs 49/74 were not rerun.

Issue #48 was also read read-only for provenance. It independently
documents the missing scan script, the 11,520 incidence discrepancy,
the unit mismatch, the uncommitted original source, and the hardcoded
root-10 pool-weight mapping. No issue was replied to or closed.


### 64.2 First candidate competition class: complete ROUND21-I inverse census

The first class that can actually share one of the 1,440 candidate
receiver keys is the exact ROUND21-I inverse family. This was already
reconstructed from the real operation, not inferred from the
aggregate count:

- Workflow Run 48468540499, job 148886654882, completed SUCCESS on
  exact checkout afc00a0f07e18795e5cc0a0913e71d8133957afe.
- Checker:
  research/round62_inverse_i_candidates/audit_round21_i_candidates.py,
  blob 563724e4faf654a923be5701728796f84f017eb3.
- Exact inverse primitives:
  research/round62_zero_root_pairing/r62_pairing_primitives.py,
  blob 02ef6b913ac69f7e164c58ea49c86c3eb99bae70.
- Artifact 16363214852 was independently downloaded. ZIP size
  232,451 bytes, SHA-256
  58d328738512fefe7fc66eec90ea06384270b485af25f14fb022a2cac7e9d712.
  The JSON member is 14,439,604 bytes, SHA-256
  19ce7f23ce6e786a1a62719b308c990e0054b61355d08029cf1e8c2594207e0b.

For each of the 1,440 complete directed candidate keys, the actual
ROUND21 inverse enumerator generates 36 formal identities: 8 from C4
and 28 from C14. The audit evaluates every identity against the actual
F predicate, reconstructs the full directed source key, and checks the
forward operation returns exactly the same full target key. Across the
1,440 keys this gives 51,840 formal identities, 28,800 F-legal
identities, and 14,400 K/W-qualified inverse incidences. Reversal is
not merged; only cyclic rotation is normalized.

Every candidate receiver has exactly 10 qualified inverse incidences:
8 C4 and 2 C14. The 3,600 unique qualified source keys split exactly:

1. 2,880 new C4 source keys, each occurring at four candidate receiver
   keys, hence 11,520 source-to-candidate incidences. Every one has
   D_I=20, K=W=65/47, beta=13/188, f_s=1/20, no selected positive
   R25 root, P_s empty, and exact T10 source loss zero. These are
   positive-weight ROUND21-I incoming sources, but they are not
   pool-affected sources. The count 11,520 here is incidences, not
   the historical 11,520 distinct external pool-affected source rows.
2. 720 C14 source keys, each with four selected active P_s pool keys,
   f_s=1/86, and source loss 2/43. Their membership in the pinned
   5,760-row repair input is confirmed by the full-key cross-artifact
   match below; they are not additional rows outside that input.

The per-receiver qualified inverse weight is therefore exactly
8(1/20)+2(1/86)=91/215, matching the candidate H ledger. The 720 C14 source IDs are present in the exact-production repair
manifest; the cross-artifact match below confirms membership by full
source key, not ID alone.

The 720 C14 source keys were also cross-matched against the exact-
production Run 48502629623 artifact 16382760970. Using the complete
directed source key with rotation-only normalization, all 720 inverse
source IDs and keys match the 720 distinct source IDs in the 2,880-edge
repair manifest: 720/720 key matches, zero ID mismatches, zero missing
keys on either side, and exactly four repair edges per source ID. This
cross-artifact match confirms that the active-P_s C14 class is inside
the pinned 5,760-row population used by the exact-production repair,
not an additional external source class. The exact-production report has
2,880 repair edges, all with increment 1/86; each of the 720 matched
source IDs has exactly four exits, conserving its 2/43 source loss.

### 64.3 Exact exclusion proved, and its limit

This is the exact ROUND21-I conclusion for the 1,440 candidate keys:

Under the actual ROUND21-I inverse relation and the pinned 5,760-row
population boundary used by Run 48502629623, no qualified source
outside that input with a nonempty selected R25 pool set can produce
any of these candidate keys. Every possible same-key source
must occur in the candidate's complete 36-slot inverse list. Across
all 1,440 keys, the only non-seed qualified source class consists of
2,880 C4 source keys with empty P_s and zero R25 pool loss. The other 720 qualified source keys with nonempty P_s are exactly the
720 source rows matched to the pinned 5,760-row repair input by full
source key. Thus, relative to the pinned 5,760-row population boundary, the
candidate inverse census excludes every external pool-affected source
from same-key ROUND21-I collisions on this 1,440-key target set.

Applying that result to the historical 11,520 count is conditional:
if those reported rows are in fact external pool-affected ROUND21-I
sources under the original selector, none can be a same-key source for
these 1,440 candidate keys. The historical count and row identities
themselves remain unverified because the original global scan and its
row-level output are not committed.


This is not the global external-flow bound. It excludes one exact
collision class on one finite target set. It does not reconstruct the
11,520 historical external source rows, their complete P_s sets, their
source losses, their recovery exits to other receiver columns, or
shared capacity across all 44,640 receiver columns. It does not exclude
an undocumented non-I operation. The 1,440/43 restoration result
remains scoped to the pinned 5,760-row source population.

The numerical equality between 11,520 C4 source-to-candidate incidences
and 11,520 historical external source rows is accidental in the present
evidence and must not be used to identify the two sets.

### 64.4 Next executable obligation

First recover the byte-exact original 24,493-byte closure/source program
or its normalized 24,527-byte form, then recover the missing external
scan program and row-level output. The current branch has neither.
Do not substitute the 44-row Run-12 artifact for the 11,520 external
rows, and do not treat the withdrawn summary as a manifest.

With the exact source restored, rebuild the 44,640 complete receiver
keys and enumerate all 11,520 reported external pool-affected source
rows by full directed key. Retain every source-to-pool incidence and
direction, recompute each complete selected P_s and rho-weighted source
loss from the production R25 selector, and regenerate every production
R52 recovery exit. Reconcile the 103,680 internal inverse incidences
against the 92,160 recorded recovery edges row by row. Only then can
external receiver increments and a reproducible global capacity bound
be calculated. Do not infer external flows from the 1,440 candidate
inverse census or the withdrawn 5,760-row local closure.


### 64.5 Validation and scope record

The handoff's previously corrupted LaTeX control characters were
restored in this commit; the root-2 notation-lint trigger was rewritten
as root-2 prose without changing the lint rule. A direct control-character scan of the updated HANDOFF found zero
control characters. The exact PATTERN from notation_lint.py was applied
to this HANDOFF alone: zero candidate lines and zero stale exceptions.
The full repository notation_lint.py was not run in this continuation,
so no full-repository lint exit code is claimed. No Lean formalization or Lean run was performed.

No main, CRIM, Draft PR #5, R63, issue reply/closure, or email action
was performed.


## 65. Historical external-source recovery and one positive-flow witness — 2026-12-10

### 65.1 Exact historical-source search and byte-level result

This continuation started from the user-specified checkpoint
5b6681ee98dddc49d28172447bb93c3f556ee07e. The branch remains
narayanan-01-20261201. Claude issues #48, #63, #64, and #65 were read
read-only, including comments; all four remain open with zero comments.
The latest open issue scan still ends at #65. No newer issue was found.
No issue was replied to or closed.

The historical manifest at commit
66f483338c60834a12b191c37b06f1082704cba2 has Git blob SHA-1
2dd0697318d1d861460adc9ed765cf9c61f716ea. It records:
- original Python closure source: 24,493 bytes, SHA-256
  7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328;
- normalized Python source: 24,527 bytes, SHA-256
  12f7f66736881d3959fa441966b27350cdfd19246c69ab57a402cd8e747c7867,
  historical Git blob SHA-1
  71976441bccb1d4dfdc9e30d4acf34732d86e224;
- original C++ source: 6,817 bytes, SHA-256
  0d6b350fc89ce7a279e6881cd852d0492cbfb0bfbfcfc92329dfd6992e967f93;
- independent verifier: 5,888 bytes, SHA-256
  e718e6ffa4cf004fc9d8da2b34206b40083685288b6136f3bdde96cf847d88f7.

The manifest also identifies two local evidence archives:
- r62-t10-normalized-replay-evidence.zip: 5,363,070 bytes,
  SHA-256
  43059645a117ef65c309de08a746e01298056037a5743d2e4db7462d79f44a30;
- r62-t10-normalized-and-external-audit.zip: 5,367,602 bytes,
  SHA-256
  a9e67f60148e19ee3b3466f32d5fd1d4f79274d7c04f59cff99f4fa2763578bd.

Neither archive nor either exact Python source byte sequence was found
in the authorized repository history or available GitHub Actions
artifacts. The current committed closure file is a different object:
audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py,
Git blob 46fe363dbb82f9f6eeca1fba69e0a64a80b9da00, 20,347 bytes.
The adjacent README, blob
42274d7c51b09a58a6e0f6a094fec2569621caed, explicitly marks the
historical closure outputs WITHDRAWN and NOT REPRODUCIBLE from the
committed branch source. It records the import-time 30-signature versus
19-signature assertion and the second seed replay failure after the
obvious loop restriction: eight OPEN seed rows yield zero selected pool
hits rather than four. No old source was silently substituted.

The historical Run 47759848167, Artifact 16033692170, was
independently downloaded and inspected: ZIP 40,604 bytes, SHA-256
2a156d3c60b18072340c24d133882504d89e8394a6e36e574bc23c8c916bade0;
its all_pool_source_rows.json member is 1,572,427 bytes,
SHA-256
f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3.
It contains 44 deduplicated source rows (32 long, 12 short, 8 OPEN),
not the historical 11,520 external rows and not a 44,640 receiver-key
manifest. The blocker reproduction Run 47819912500, job
146631455891, completed SUCCESS only because it reproduced the
documented blockers: row_level_reconciliation=NOT_PROVIDED,
root10_source_output_hash=NOT_REPRODUCED, and
exact_branch_source_closure=BLOCKED. It is not a closure PASS.

The committed external-competition auditor
research/round62_zero_root_pairing/audit_r62_external_competition.py,
blob e50fd4561c96c9db20a693e31abc29d5dd08b404, is the bounded
1,440-candidate comparison described in §64. It compares complete
candidate keys against the pinned 5,760-source/21,600-receiver/46,080-edge
component and applies the documented family-spectrum exclusions. It is
not the missing 44,640-column historical scanner and does not emit the
11,520 external source rows.

### 65.2 Three distinct meanings of 11,520

Do not merge these counts:

1. **Historical external source rows:** the aggregate
   external_receiver_competition_summary.json, Git blob
   77d8ee5779d88edc5947e7089df49c5f3d347db5, reports 11,520 distinct
   external pool-affected source rows and 25,920 external
   pool-affected inverse incidences. It contains no source IDs or
   complete directed source keys; this remains an aggregate claim,
   not a reconstructed row set.
2. **Internal incidence/edge discrepancy:** 129,600 total
   pool-affected inverse incidences minus 25,920 external inverse
   incidences gives 103,680 internal inverse incidences. The withdrawn
   certificate records 92,160 source-to-receiver recovery edges.
   Their numerical difference is 11,520, but the units are
   inverse incidences versus recovery edges, not source rows.
3. **§64 candidate incidence count:** 2,880 distinct C4 inverse
   source keys, each incident to four candidate receiver keys, give
   11,520 source-to-candidate incidences. These are not the historical
   11,520 external pool-affected source rows.

The aggregate's 518,400 selected-support hits are also not source rows:
they count inverse-incidence × pool-hit pairs (four pool hits per
pool-affected inverse incidence), split as T=472,320 and V=46,080.
The historical summary explicitly leaves complete P_s sets, row losses,
recovery exits, and shared receiver increments unassembled.

### 65.3 Minimal positive-flow source outside the sealed component

A constructed, production-shaped source was independently replayed
locally against the pinned fixed-point input using the available mirror
primitive file. It is a valid source under the F relation and the
R21/R25/R52 operation formulas; it is not claimed to be a historical
row. The exact input provenance is Run 47847555674, Artifact
16073620534, member SHA-256
21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78
(326,372,621 bytes). The exact production module inspected at that
run's checkout 5c57a7a4251db2e25943a589c315cf29c90691c8 is
research/round62_one_column/r62_t10_independent_fixed_point.py,
Git blob 8414f6f64cd8aa2edad910a9a8df6fc457db40c4.

The constructed source is:
- directed odd cycle Q=(10,o_5,o_10);
- matching M={(0,8),(7,9),(o_1,o_2)};
- retained directed even 14-cycle
  E=(o_0,1,o_3,2,o_4,3,o_6,4,o_7,5,o_8,6,o_9,11).

Every Q, matching, and E edge is F-legal; Q, M, and E have pairwise
disjoint vertex supports. The source statistics are
D_I=28, beta=13/188, K=W=91/47, and f_s=1/28.

The actual positive R25 signature is support T at vertex 10, borrowing
(o_1,o_2) with per-direction root weight 1/2. The opposite directed
source Q produces exactly the same four complete directed P_s pool
keys. For each of the four keys, the two directions derive h_t=1;
the recomputed 36-slot pool ledger is:
- qualified inverse slots: 8;
- H=2/7, S0=15/47, SK=6/47, SW=88/329;
- rho_t=max(0,H+h_t-1)/H=1.

Thus the source has four active P_s pool keys and exact positive loss
ell_s=f_s*sum(rho_t)=1/7. All four pool keys are disjoint from the
pinned 1,440-pool component, and the source key is absent from the
pinned 5,760 source rows.

The actual R52 short-core branch has exactly two core matching pairs,
(0,8) and (7,9). Its canonical selected borrowed pair is (0,8).
The production-shaped forward operation yields four distinct complete
directed receiver keys, all outside the pinned 21,600 receiver columns.
Each receives 1/28. Every receiver inverse ledger has 36 formal
slots and 12 qualified slots:
- H=255271/1081080, S0=28/47, SK=0;
- SW=8542783/50810760;
- available after S0/SK is 19/47;
- final load after this source's increment is 41983/154440;
- remaining margin is 961159/7258680 > 0.

The four R25 pool C4 cycles are respectively
(o_1,o_10,o_5,o_2),
(o_1,o_2,o_10,o_5),
(o_1,o_2,o_5,o_10), and
(o_1,o_5,o_10,o_2);
each target also contains the same four satellite C5s, the directed E
cycle above, root 10, and matching {(0,8),(7,9)}.

The four R52 receiver C4 cycles are respectively
(o_5,o_10,0,8),
(8,0,o_10,o_5),
(o_5,o_10,8,0), and
(0,8,o_10,o_5);
each target also contains the same four satellite C5s and E cycle,
root 10, and matching {(7,9),(o_1,o_2)}. This records the complete
directed physical-key family, not merely a cycle-length profile.

This is a constructed positive-flow witness outside the sealed
5,760-source/1,440-pool component. It demonstrates that positive
external R25 withdrawal is possible under the operation definitions;
it does not identify the constructed source as a member of the
historical 11,520-row set or prove that its four R52 receivers belong
to the withdrawn historical 44,640-column universe. Both historical
memberships remain UNKNOWN without the missing manifests.

The local mirror replay report is
/mnt/data/r62_external_audit/local_witness_report.json, 18,321 bytes,
SHA-256
6a593eb19942455a8f2d2ec0970a85d542552549095040256bb471b0c7fcafa6.
Its primitive mirror file SHA-256 is
dce1d763959fd402a353bfad271f42f4fab2830f621712ae7636575eb99546a2.
This is a local mirror replay, not an exact-production module run,
not a GitHub Actions artifact, and not a clean-clone repository receipt.
Its four same-entry controls rejected: wrong reverse direction, wrong
R25 borrowed pair, missing P_s key, and wrong directed R52 receiver
orientation. Do not promote this local report to a production-CI PASS.

### 65.4 Narrow production auditor and exact failure boundary

A narrow exact-production auditor was added:
research/round62_external_source_witness/audit_production_valid_external_source.py,
current Git blob dacd375222499052e7ec0233b95c690496bb53a8.
It imports the exact production module blob above, pins the fixed input
SHA, recomputes P_s, both directions' h_t, pool rho, source loss, all
four R52 exits and receiver ledgers, and routes four mutations through
the same verify_witness entrypoint. Its workflow is
.github/workflows/narayanan-r62-external-source-witness.yml,
blob a158c0e547f7ade38939cfd6845a108e7648d358, with a path filter
for only this auditor and workflow.

Exact-production Run 48536657266, job 149117672507, checked out
dc6e38689e51caaedad37720b9e67dbaa31d7824. The production module blob
pin passed, the 326,372,621-byte fixed input download and SHA check
passed, and both py_compile steps passed. The audit then stopped before
the witness calculation at the historical-summary Git-blob check:
the script had encoded the Git blob header terminator as two literal
characters, backslash followed by zero, instead of a NUL byte. This is
a reproducible implementation failure, not a mathematical rejection.
The code was corrected in the current branch commit
7621e2365d7c7a8cb0a998f6d02837ff7bca4109 to use the actual NUL byte
in the Git blob SHA-1 preimage. That corrected script has not been
rerun; no exact-production witness artifact or CI PASS is claimed.

The push that produced dc6e386 automatically triggered 17 legacy
round-45–61/research workflows in addition to the narrow witness job.
This was an automatic push side effect, not a manual dispatch or a
deliberate rerun of closed tests. Those legacy jobs later completed
SUCCESS, but none is used as evidence for this external-source witness.
The narrow witness job itself FAILED at the SHA gate described above.
The 17 automatic legacy run IDs were 48536657262, 48536657253,
48536657160, 48536657277, 48536657158, 48536657179, 48536657016,
48536657203, 48536657164, 48536657215, 48536657120, 48536657035,
48536657118, 48536657128, 48536657053, 48536657193, and
48536657127; all completed SUCCESS. Their results are not used as
external-source evidence. No further non-skip push was made after that
fan-out; the correction and handoff commits use [skip ci].

### 65.5 Remaining missing inputs and next step

The remaining missing inputs are concrete:
1. the byte-exact 24,493-byte or 24,527-byte original closure source;
2. the original global external-scan program and its invocation/input
   manifest;
3. all 44,640 complete directed receiver keys (or exact generator inputs);
4. all 11,520 historical external source IDs and full directed
   (Q,M,E) keys;
5. each external source's complete selected P_s set, each pool's
   recomputed H/S0/SK/SW/h/rho, and the source's exact weighted loss;
6. all production R52 recovery exits, complete directed receiver keys,
   per-exit increments, and row-by-row reconciliation of the
   103,680-versus-92,160 discrepancy.

The next step is to recover the original evidence archive or reconstruct
the missing receiver/source manifests from a separately verified
generator. Then run the committed narrow auditor on the exact production
module without triggering the broad legacy workflow set. Until that is
possible, the 11,520 historical source-row count remains aggregate-only,
the 44,640 receiver universe remains unverified, and no global
external-flow or capacity bound is claimed.

No Lean formalization or Lean run was performed. No main, CRIM, Draft
PR #5, R63, issue reply/closure, or email action was performed.


## 66. Exact-artifact root-2 key census and external-source boundary — 2026-12-10

### 66.1 Exact §65.4 production replay status

The branch HEAD at the start of this continuation was
dc21271dabd8b339a21c1b16b2e35ff81fa34ba5. The handoff blob was
45dc52382636346651612a68af2848ba3514e8eb. The corrected auditor at
this HEAD is Git blob dacd375222499052e7ec0233b95c690496bb53a8;
its pinned production module is Git blob
8414f6f64cd8aa2edad910a9a8df6fc457db40c4. The summary SHA-1 check
in the corrected auditor uses an actual NUL byte in the Git blob
preimage. The earlier Run 48536657266 / job 149117672507 remains the
only run of that auditor and failed before the witness calculation on
the prior literal-backslash-zero bug. That job was not rerun.

Artifact 16073620534 from Run 47847555674 was downloaded again.
The ZIP is 5,675,657 bytes, SHA-256
936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4.
Its sole JSON member is 326,372,621 bytes, SHA-256
21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78.

A clean local execution of the corrected §65.4 auditor was blocked:
the downloaded fixed input is present in /mnt/data, but the exact
auditor and full production module were not materialized as local
source files. The raw GitHub endpoint was inaccessible from the
container and git ls-remote failed because the container could not
resolve github.com. The GitHub connector returned the source text for
inspection, but that did not create byte-identical local source files.
Therefore no python -I execution of the §65.4 auditor, no py_compile
of those two exact files, no exit code, no log, and no report SHA-256
are claimed. Python 3.13.5 is available locally. This is an
environment/source-materialization blocker, not a witness rejection.
No workflow was dispatched, no push was made to trigger this auditor,
and the old dc6e386 job was not rerun. No Lean run occurred.

### 66.2 Exact same-key ROUND21-I census and repair cross-match

The following immutable artifacts were downloaded and their ZIP and
member hashes independently checked:

- Structural candidate Artifact 16280166914, Run 48295763957:
  ZIP 101,255 bytes, SHA-256
  a5b6bb4a659ef500c0d1177012feb4bbb5fa9421a154f65963393a731aab8d0b;
  JSON member SHA-256
  9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb.
- ROUND21-I inverse census Artifact 16363214852, Run 48468540499:
  ZIP 232,451 bytes, SHA-256
  58d328738512fefe7fc66eec90ea06384270b485af25f14fb022a2cac7e9d712;
  JSON member 14,439,604 bytes, SHA-256
  19ce7f23ce6e786a1a62719b308c990e0054b61355d08029cf1e8c2594207e0b.
- Root-2 repair Artifact 16382760970, Run 48502629623:
  ZIP 214,784 bytes, SHA-256
  4358143f58921880bd75a182f71f890a66c9f090faf02718db45ccbd51ecf536;
  repair report SHA-256
  055e5fd621b350d2fdc255719dd77c9d7d77136f9436e04d731bc57e797c160a;
  2,880-edge JSONL SHA-256
  2cd7a46140527412170cd99650f3f59aa6ad389ce2cf01a612a7c980027d3da9.

A separate local read-only comparison was run with Python 3.13.5:
python3 -I /mnt/data/compare_r62_target_source_keys.py
Exit code: 0. The comparison script is 7,705 bytes,
SHA-256 29f17199ed800a2f4979c03913f2cce4b4b473cf489106edbbc08336e2e7e004.
Its stdout log is 1,620 bytes, SHA-256
af732c7c37566d03acc5c1e5a11b77758902c41108eea5f99e650f1e25edc147.
This is a local cross-artifact comparison of the pinned JSON data,
not an execution of the production allocator or the §65.4 auditor.

The full-key comparison normalizes cycle rotation only, keeps reversal
distinct, and sorts endpoints within matching pairs. For the R52 edge
source records, the four retained satellite odd cycles are restored
from the candidate target because the R52 operation preserves them.
The Q cycle is compared modulo rotation, not reversal. Results:

- All 1,440 structural candidate physical keys equal the 1,440
  distinct target keys in the root-2 repair edge list; zero missing,
  zero extra.
- All 1,440 structural full-key digests match the 1,440 receiver-key
  digests in the ROUND21-I inverse census.
- The repair list has 2,880 edges: exactly two incoming repair rows
  per candidate target and exactly four outputs per source.
- The 720 positive-root ROUND21-I source keys match the 720 repair
  source keys after the stated Q-rotation normalization. There are
  zero missing keys on either side and zero source-ID mismatches.
  All 720 inverse-census rows are marked existing fixed-point sources.
- Each of these 720 sources has f_s=1/86, complete source loss 2/43,
  and four active P_s pool keys. They are existing rows, not 720
  additional external source rows.
- The root-2 repair report records 1,440 verified candidate columns,
  2,880 verified edges, 720 verified sources, source conservation,
  and all candidate columns within capacity. Its four same-entry
  controls (direction mismatch, duplicate booking, missing edge,
  over-capacity) all rejected. It records zero old R52 edges already
  at these candidate keys.

The complete ROUND21-I inverse census reports 51,840 formal inverse
identities, 28,800 F-legal identities, 14,400 K/W-qualified
occurrences, and 3,600 distinct qualified source keys. Each candidate
column has 20 F-legal inverse identities and 10 qualified identities:
eight from C4 and two from C14. Of the 3,600 qualified source keys,
2,880 are C4 sources with D_I=20, K=W=65/47, beta=13/188,
f_s=1/20, no selected positive R25 root, and P_s empty. The other
720 are the existing C14 sources described above, with one positive
T-at-10 root signature and four active P_s keys. The 7,200 remaining
deduplicated inverse source keys in the artifact are K/W-unqualified;
they are not admitted positive R21-I source rows.

This is a target-specific result: the known positive ROUND21-I
traffic at the exact 1,440 repair keys is already accounted for by
the 720 existing source rows. It is not a new external positive
source witness. The root-10 constructed source in §65 is a different
physical-key family and is not used in this comparison.

### 66.3 Operation-level exclusion and exact remaining boundary

The target keys have a singleton root, four retained odd cycles, and
the C4+C14 even skeleton. The operation-level exclusions in
ROUND21 §5 and ROUND36 §4 give the following direct spectrum argument:

- Each old one-odd S/C/P source starts with one odd cycle. S can
  produce at most two odd cycles; C retains at most one while
  changing an even cycle; P retains the old odd cycle and adds a
  triangle, again at most two.
- The recorded modern A/B/P operations also produce at most two odd
  cycles. MAIN is entirely even. The recorded J family has a
  different even/2-cycle signature.
- The recorded ROUND22 triangle-split output has no long even C14.
  Recorded nonempty-path extensions have path length at least two,
  unlike the singleton-root target.
- The structural artifact records the full F graph as connected,
  with 43 vertices, 232 edges, and one component of size 43.
  Under the connected-F hypothesis used in ROUND21/ROUND36, the
  independent-component extension has no eligible component.

These are exclusions derived from the documented operation
definitions and target structure, not a claim that the earlier
external auditor's hardcoded numerical spectrum fields are themselves
a proof. Together with the complete finite inverse-I census, they
exclude an additional source from the documented operation families
at these exact target keys.

Still OPEN: an undocumented or genuinely new non-I operation with
four retained odd cycles and the same C4+C14/matching geometry has
not been exhaustively enumerated or structurally excluded. No global
bound for such unclassified traffic follows. The old 11,520 external
source-row aggregate and 44,640 receiver-column universe remain
unreconstructed and were not used as inputs here. No inference is
made from the stored existing_actual_Delta field.

The root-2 repair report also doubles a source-to-target edge from
1/86 to 1/43 by adding 1/86. Issue #63's question about the rule
permitting that same-edge increment above f_s remains a separate
proof obligation; this section does not resolve it or promote the
finite repair to a global capacity theorem.

### 66.4 Historical archives and next step

A fresh read-only GitHub code search for both historical archive
filenames and both historical Python SHA-256 values returned no
matches. The available artifact inventories for Runs 47759848167,
47847555674, 48295763957, 48300980446, 48468540499, and
48502629623 contain the artifacts listed above, but neither
r62-t10-normalized-replay-evidence.zip nor
r62-t10-normalized-and-external-audit.zip. The byte-exact historical
24,493-byte and 24,527-byte closure programs and the original global
external-scan entrypoint remain unavailable.

The next mathematical step is not to reuse the root-10 example or
the historical 11,520 count. It is to identify any remaining
documented or proposed non-I operation whose actual definition can
preserve all four odd cycles and produce the same complete C4+C14
target key. For each such family, derive its inverse source form and
positive weight from the operation itself, then either produce one
same-key source witness or prove its inverse conditions impossible.
Until unclassified same-spectrum operations are closed, global
external competition and global receiver capacity remain OPEN.

Issues #48, #63, #64, and #65 were reread read-only, including
comments; all remain open with zero comments. No newer issue was
found. No issue reply or closure, no main/CRIM/Draft PR #5 change,
no R63, no email, no Lean run, and no workflow dispatch occurred.


## 67. Same-edge restoration rule and exact root-2 accounting — 2026-12-11

### 67.1 Exact source-byte identity and the production replay boundary

Starting HEAD: 5348079d4e2ab6bbb590f5f474f9b89fb4357510.
Starting HANDOFF blob: 6a4115309d37dd26b9e7e53887df1dba829d47e7.
The three requested GitHub Contents API base64 reads were performed at
that exact commit. The decoded bytes were checked using the Git blob
preimage "blob <byte-count><NUL><content>"; each computed SHA-1 equals
both the API blob and the expected pin:

- auditor, 17,513 bytes:
  dacd375222499052e7ec0233b95c690496bb53a8;
- production fixed-point module, 33,913 bytes:
  8414f6f64cd8aa2edad910a9a8df6fc457db40c4;
- historical summary JSON, 1,894 bytes:
  77d8ee5779d88edc5947e7089df49c5f3d347db5.

The fixed input was taken only from Run 47847555674 / Artifact
16073620534. The downloaded ZIP is 5,675,657 bytes, SHA-256
936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4.
Its sole JSON member is 326,372,621 bytes, SHA-256
21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78.

The exact GitHub source bytes were available to the connector and their
Git blob identities were verified, but they were not materialized as
local source files in the Python execution container. The container
cannot resolve github.com, and the connector's base64 response is not
a local filesystem object. Consequently the corrected auditor was NOT
run with Python -I, and neither exact source was py-compiled locally.
No positive-witness exit code, log hash, report hash, CI PASS, or Lean
result is claimed. The prior Run 48536657266 remains the old pre-fix
failure; it was not rerun. No workflow was dispatched and no push was
used to trigger the legacy workflow fan-out.

### 67.2 The 1/86 to 1/43 same-edge increase is compatible with R36

Claude issue #63 item 12 asks whether changing one directed source-to-
target edge from 1/86 to 2/86 violates the source weight f_s=1/86.
The answer is NO under the explicit R36 residual-capacity model, and
the exact root-2 repair report supplies the missing row accounting.

R36 §2 defines the normalized current edge weights by
f_st=b_st/W_s with the COMPLETE source row summing to one. It then
chooses final edge ceilings u_st >= f_st; for unrestricted redistribution
over the selected legal relation, u_st=1 is sufficient. The residual
network has a forward source-to-target arc of capacity u_st-f_st and
reverse withdrawal capacity f_st. Therefore f_st is the current edge
weight, not the final per-edge ceiling. An edge may increase above f_st
provided the increase is funded by withdrawals in the same conserved
source row and does not exceed u_st-f_st.

For every one of the 720 repaired sources, the exact production report
records:
- D_I=86 and each original candidate source-to-target edge has
  baseline f_st=1/86;
- four selected R25 pool edges, each of weight 1/86, were withdrawn
  once with rho=1;
- source loss is 4/86=2/43;
- four actual root-2 R52 outputs are restored, each by an increment
  of 1/86;
- each same directed edge therefore has final weight
  1/86+1/86=2/86=1/43;
- post-withdrawal row mass is 82/86=41/43, and final row mass is
  82/86+4/86=1.

For each changed edge, u_st-f_st=1-1/86=85/86, so the increment
1/86 is strictly within the forward residual capacity. The four
increments from one source sum exactly to its four withdrawn pool
weights. The report states that the P_s pool keys were already
rho=1 replaced and were not withdrawn a second time. Thus the
1/43 final edge weight is not an additional 1/43 withdrawal and
does not create mass: it is a baseline 1/86 edge plus a funded
1/86 increment.

This establishes compatibility with the R36 u=1 model for the
pinned 720-source finite repair. It does not prove a global external
flow bound or extend the repair beyond the pinned source population.

### 67.3 Independent exact-rational check of the row accounting

The downloaded Artifact 16382760970 report was checked locally by a
small independent verifier. Command:

    python -I /mnt/data/check_r62_same_edge_row_conservation.py

Exit code: 0. The input report is 11,688,581 bytes, SHA-256
055e5fd621b350d2fdc255719dd77c9d7d77136f9436e04d731bc57e797c160a.
The verifier is 4,849 bytes, SHA-256
48496a2383a47ccaa7e9844028ccfde0dc9cfd9451532f520e623d52b712ae50.
Its stdout log is SHA-256
03e07ad2db099faf84497a3fda6613ef6fc581a95045cd3bc34c76a05fed51f3.

It checked all 2,880 edge rows grouped into 720 sources and 1,440
complete target keys:
- exactly four repair edges per source;
- exactly two source edges per complete target key;
- every baseline edge 1/86, increment 1/86, final edge 1/43;
- each source's four increments sum to its 2/43 loss;
- each source's post-withdrawal mass 82/86 plus increments is one;
- every increment is below u-f=85/86 and every final edge is below u=1.

This is an exact-rational audit of the downloaded production report.
It is not an execution of the production allocator or the §65.4
constructed-source auditor, and is not a CI or Lean result.

### 67.4 Narrowed non-I same-key competition domain

The exact candidate key family is not described only by cycle lengths:
it has root 2, the four actual satellite C5 cycles, matching pairs
{0,8} and {7,9}, and the two directed even cycles C4 and C14. Reversal
remains distinct.

The documented non-I operation families that can be tested against
this key are narrowed as follows:

1. Old one-odd S/C/P and modern A/B/P: ROUND21 §5 gives their output
   odd-cycle spectra, which do not produce a target with exactly the
   four retained odd cycles in this key. The recorded J family has a
   different even/2-cycle signature; MAIN is entirely even.
2. ROUND22 triangle-splitting: its target has no long even cycle,
   whereas this key contains an actual C14.
3. The exact ROUND25 zero-domino family: its source has no old
   2-cycles, so the root plus all four target matching endpoints must
   reconstruct the deleted induced chordless C5. The structural
   artifact records that root 2 has no F-edge to any of the four
   matching endpoints, so this inverse condition fails.
4. The root-based S/C/P and triangle-split inverse predicates in the
   documented rules require the root to attach to target odd-cycle
   vertices or to both endpoints of a target matching pair. The
   structural artifact records no F-neighbor from root 2 to the four
   matching endpoints. The satellite cycles are joined to the core
   only through the designated bridge at core vertex 0, not root 2.
   These exact root-2 inverse predicates therefore cannot produce
   this key.

The preceding are operation-definition arguments, not acceptance of
the old non-I audit script. That script at the current commit,
blob ceedf0e8fea1b72638f96a7c203a1ff4307ef1c0, still has the literal
zero-domino counter increment by zero and lacks same-entry negative
controls; issue #63 also flags its hardcoded spectrum labels and
issue #64 flags the missing negative controls. The structural artifact
itself labels its other-operation spectrum exclusion UNVERIFIED.
No result from that script is used here.

Still OPEN is any additional or undocumented non-I operation that
can generate exactly the same complete directed key while respecting
the original positive-weight rule. In particular, variants that retain
some pre-existing matching pairs are not silently identified with the
strict no-old-2-cycle zero-domino family. To enter the remaining
candidate class, an operation must supply a positive source row,
produce the same four directed satellite cycles and root-2 matching
geometry, and output the exact C4+C14 even skeleton with the same
orientation data. No different-key example, historical aggregate
count, or finite spectrum label is counted as a collision.

### 67.5 Issue and documentation boundary

Claude issues #48, #63, #64, #65, and new #66 were read read-only,
including comments. All remain open and have zero comments. No reply
or closure was made. Issue #66 reports remaining LaTeX corruption in
older HANDOFF sections (including a missing not-in command, a tab
inside a text command, and doubled backslashes). This section is
written without LaTeX commands and does not claim those older
documentation defects are repaired.

Next step: keep the exact R36 row-accounting proof as the finite
justification for the 1/43 same-edge final weight, then derive the
actual inverse conditions for any remaining non-I operation capable
of preserving the complete root-2 target key. For each such rule,
either reconstruct a positive-weight same-key source from its actual
forward operation or prove the inverse condition impossible. The
historical 11,520 source-row set and 44,640 receiver-key universe
remain unverified; no global external-flow or capacity bound follows.

No Lean formalization or Lean execution was performed. No main, CRIM,
Draft PR #5, R63, issue reply/closure, or email action was performed.


## 68. Actual R62 allocator entrypoints and same-key non-I inverse filter — 2026-12-11

### 68.1 Production entrypoint inventory: the audited R62 scheduler is I-only

The starting branch HEAD was
ed3491a5e71c16f3a1bb4e7bc416677f41faebbb; the starting HANDOFF blob
was db482a26038d55fdd7a05477a9f8e4c250855e2e.

The exact current R62 allocator audit entrypoint is
.github/workflows/narayanan-r62-actual-allocator-audit.yml
(blob 8c389e8dde331ef9639c025638b36fdba517e34c). It pins the
production fixed-point module
research/round62_one_column/r62_t10_independent_fixed_point.py
(blob 8414f6f64cd8aa2edad910a9a8df6fc457db40c4), downloads Run
47847555674 / Artifact 16073620534 and Run 48295763957 / Artifact
16280166914, then runs:

    python -I research/round62_actual_allocator_audit/audit_r62_actual_allocator_coverage.py \
      /tmp/r62-fixed/r62-t10-independent-fixed-point.json \
      /tmp/r62-structure/r62-zero-root-pairing.json \
      /tmp/r62-actual-allocator-coverage.json

The auditor is blob 5fb53214d746ca6a33793d13a994426be18e2df3.
Its build(row) has exactly three implemented source branches:

1. short-core: Q length 3, exactly two all-core matching pairs;
   borrow the canonical minimum pair; two endpoint orders and two
   directed outputs, giving four actual I outputs. Edge weight is
   source loss divided by four.
2. long-ordinary: Q length 13; use each ordinary root whose two
   cyclic neighbours are ordinary, and every matching pair; each
   legal root/pair gives two endpoint orders and two directions.
   Edge weight is source loss divided by the total generated outputs.
3. zero_ordinary_root: Q length 13 with no eligible ordinary root;
   no recovery edge is emitted and the positive withdrawal remains
   open.

The fixed-point module's forward_outputs is the I splice: release
the first vertex of rooted Q, borrow one existing matching pair,
join the remaining directed path to that pair in either endpoint
order, and retain both directed even-cycle orientations. The borrowed
pair is removed from the matching; all other matching pairs, odd
cycles, and old even cycles are retained. The module contains no
S/C/P, modern A/B/P/J, MAIN, or triangle-splitting dispatcher.

A separate finite root-2 repair workflow (workflow blob
0905a476e5674390628cb4faf30f0c0bd397eddc) and its auditor
research/round62_root2_ledger_repair/audit_root2_repair_ledger.py
(blob a5ffca0b7904c7312d470bd0a267d6aa6cd6267f) also call this same
forward_outputs I primitive at root 2. That finite repair is an
extension of the I schedule to the 720 zero-exit rows, not a
non-I production operation.

Thus the three branches above exhaust the source shapes implemented
by the current R62 actual-allocator reconstruction. This is not a
claim that every mathematical operation ever discussed in the
research notes is implemented, nor a closed grammar of all possible
future operations. The non-i-rule-audit workflow is a structural
checker, not a production dispatcher.

### 68.2 Documented non-I rules versus unimplemented variants

The repository's relevant documented mathematical relations are:

- Old one-odd S/C/P: NARAYANAN_01_ACTUAL_T2_AMPLIFICATION.md
  (blob 14acacc4d5f4a1b7d97fb0f47943abc97df08119) and
  NARAYANAN_01_TWO_ODD_JOINT_HALL.md
  (blob 05d39e2b384a2c223f54f93a5863ff73e37e2924).
  S splits one odd cycle into two; C contracts an old even cycle
  into an odd cycle; P uses two old 2-cycles to create a triangle.
  These are documented weighted relations, not entries in the
  current R62 production allocator.
- Modern A/B/P, J, and MAIN are documented in ROUND21 §5
  (blob 19260901ddc733f77dd0a740e355150d3c842230) and the earlier
  operation notes. Their recorded output spectra are respectively
  at most two odd cycles, a different even/2-cycle signature for J,
  and all-even for MAIN.
- ROUND22 triangle-splitting is a documented relation
  (blob 71a44578169db9b92eea2022f1f28759aad2508a); its target has
  no long even cycle.
- ROUND25 zero-domino deletion is documented in
  NARAYANAN_01_ROUND25.md (blob
  0f0c3670d2ac65a765c0121f3f8a4dfe87eb545a). Its source has no
  old matching pairs.
- The B five-vertex switching note
  NARAYANAN_01_B_FIVE_VERTEX_SWITCHING.md (blob
  c91e33f1f73e46271184f32aa228b33143dcf993) is an author proof
  note for a different local root/four-cycle-or-two-domino target
  layer, not a production allocator entry for the present four-C5 key.
- ROUND36's residual relay is a redistribution through already
  existing legal source/target edges, not an additional forward
  production operator.

Two natural extensions are not defined as production rules in the
current R62 code: (a) apply S/C/P while retaining additional odd
cycles from a multi-odd source; (b) generalize ROUND25 deletion so
that some old matching pairs survive while new pairs are made from
the deleted odd cycle. The following target-side conditions test
these extensions rather than silently treating them as implemented.

### 68.3 Exact full-key structural result, including partial matching retention

The input was the complete structural artifact from Run 48295763957 /
Artifact 16280166914. Its ZIP is 101,255 bytes, SHA-256
a5b6bb4a659ef500c0d1177012feb4bbb5fa9421a154f65963393a731aab8d0b.
The JSON member is 3,038,483 bytes, SHA-256
9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb.

The structural test used the exact F predicate and four satellite
cycle definitions from r62_pairing_primitives.py, Git blob
02ef6b913ac69f7e164c58ea49c86c3eb99bae70. It read every complete
directed receiver key without reversing any cycle; only cycle
rotation was normalized for the distinct-key check.

Results over all 1,440 targets:

- All 1,440 full directed physical keys are distinct and have root 2,
  four actual directed C5s, actual directed C4 and C14, and matching
  pairs {0,8} and {7,9}.
- Root 2 has zero F-neighbours among all 20 vertices of the four
  retained odd cycles, for all 1,440 targets.
- Root 2 has zero F-neighbours among the four matching endpoints,
  for all 1,440 targets.
- No target odd cycle is a triangle.

For old S inverse, including the proposed multi-odd extension that
retains the other odd cycles, the root must attach in F to an endpoint
on each of the two odd cycles being joined. There is no such root
neighbour. For C inverse, the root must attach to both endpoints of
an edge in the target odd cycle; there is no such edge. P inverse
requires a target triangle, and none exists. The recorded triangle-
split inverse requires root adjacency to both endpoints of an output
matching pair; that also fails.

For the partial-matching ROUND25-style deletion variant, let k be the
number of new matching pairs formed from the deleted odd cycle
C_(2k+1). The target has only two matching pairs, so k>=3 is
impossible by cardinality. For k=1 or k=2, enumerate every subset of
target matching pairs as the proposed new pairs; all remaining target
pairs are allowed to be old pairs retained by the source. The inverse
support is root 2 plus the endpoints of the selected new pairs. Across
all targets this gives:

- k=1: 2,880 complete subset cases, zero induced odd-cycle hits;
- k=2: 1,440 complete subset cases, zero induced odd-cycle hits.

Every such support has root degree zero in its induced F graph, whereas
a chordless odd-cycle inverse requires degree two at the root. Therefore
the natural partial-matching deletion variant cannot produce any of
these exact targets. This conclusion is about that explicitly defined
delete-and-pair operation, not arbitrary operations that merely happen
to preserve some matching pairs.

### 68.4 Reproduction command and result identity

A local checker was run with Python 3.13.5:

    python -I /mnt/data/audit_r62_root2_non_i_partial_matching.py \
      /mnt/data/github-actions-artifact-16280166914.zip

Exit code: 0. The checker validates the ZIP and JSON member SHA-256
before reading targets, verifies all 1,440 complete directed keys,
and tests all 4,320 partial-matching inverse subsets.

- Checker: 7,976 bytes, SHA-256
  2839ce355a49c6a8e70084f0b02b4ba516ef4a12ae499fa8a26e41c8b57602e1.
- JSON report: 1,745 bytes, SHA-256
  3a61205e9e7e4d8172b273831b4a3516927832b8e67686349fc8b61feeab75db.
- Captured stdout log: 1,745 bytes, the same SHA-256
  3a61205e9e7e4d8172b273831b4a3516927832b8e67686349fc8b61feeab75db.

This is a local structural inverse-filter result on the pinned
1,440-key artifact. It is not execution of the production allocator,
not a CI run, and not Lean. The existing audit_documented_non_i_exclusions.py
(blob ceedf0e8fea1b72638f96a7c203a1ff4307ef1c0) is not used as proof:
issues #63/#64 already identify its hardcoded counter/spectrum and
missing same-entry negative controls.

### 68.5 Exact scope and remaining open branches

For the currently implemented R62 actual-allocator branches, the
inventory in §68.1 is exhaustive: all supported short-core,
long-ordinary, and zero-ordinary-root source cases are explicit, and
all emit only I edges or no edge. No non-I positive-weight production
entry exists in that implementation to supply a same-key witness.

For the repository-documented non-I rules listed in §68.2, the
target-side structural conditions in §68.3 exclude the applicable
S/C/P, triangle, partial-matching deletion, modern, J, and MAIN
families at these exact keys. This is not an exhaustive theorem over
every document or every possible extension. In particular, any
unrecorded operation with a source containing three or more retained
odd components, a nonempty residual path, or a different local
rewriting rule remains unclassified until its actual forward rule,
positive source weight, and full directed output key are supplied.

Historical 11,520 external source rows, the 44,640 receiver-key
universe, and global receiver capacity remain OPEN. The §65.4 exact
production positive example and four same-entry negative controls
remain unexecuted. No Lean result is claimed.

Issues #48, #63, #64, #65, and #66 were read read-only, including
comments; all remain open with zero comments. No newer issue was
found. No issue reply/closure, main/CRIM/Draft PR #5 change, R63,
email, workflow dispatch, or Lean execution occurred.


## 69. ROUND21-I same-key inverse flow versus the actual R52 dispatch — 2026-12-11

### 69.1 Terminology: which even cycle is being inverted

For a target with even skeleton {C4,C14}, distinguish the two inverse families:

- **New C4:** the inverse consumes the target C4, so the source has a
  3-cycle Q and retains C14.
- **New C14 / retained C4:** the inverse consumes the target C14, so
  the source has a 13-cycle Q and retains C4.

This naming avoids conflating the consumed cycle with the even cycle
retained in the source.

No §54/§66 inverse census or old CI was rerun. The starting inputs and
receipts remain those already sealed:

- fixed-point JSON SHA-256
  21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78;
  Run 47847555674 / Artifact 16073620534;
- structural 1,440-key JSON SHA-256
  9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb;
  Run 48295763957 / Artifact 16280166914;
- ROUND21-I inverse census Run 48468540499 / job 148886654882,
  exact checkout afc00a0f07e18795e5cc0a0913e71d8133957afe,
  Artifact 16363214852, successful;
- actual root-2 production replay Run 48502629623,
  exact checkout bb14b7ccf53386cf9d3266f766020cce1a1e2daf,
  Artifact 16382760970, successful.

The inverse auditor is
research/round62_inverse_i_candidates/audit_round21_i_candidates.py
(blob 563724e4faf654a923be5701728796f84f017eb3). Its directed
forward splice is the same operation body as
research/round62_one_column/r62_t10_independent_fixed_point.py
(blob 8414f6f64cd8aa2edad910a9a8df6fc457db40c4, forward_outputs).
The production dispatch rules are separately pinned in
research/round62_actual_allocator_audit/audit_r62_actual_allocator_coverage.py
(blob 5fb53214d746ca6a33793d13a994426be18e2df3).

### 69.2 New C4: 2,880 distinct inverse source keys, but zero positive R25 loss

The complete inverse census has eight F-legal C4 inverse identities
per receiver key: four adjacent blocks and two source directions.
All eight pass the ROUND21 K/W gate. Across 1,440 targets this is
11,520 source-to-target incidences, deduplicating to 2,880 complete
directed source keys; each source key occurs at exactly four candidate
receiver keys.

For each such source:

- Q has length 3; the source matching consists of the target's two
  core pairs plus the selected adjacent C4 block;
- D_I=20, beta=13/188, K=65/47, W=65/47, and normalized f_s=1/20;
- the exact R25 positive-root selector returns no root and P_s is
  empty; the reconstructed T10 source loss is exactly zero;
- none is an existing row in the sealed 5,760-source fixed-point input.

Therefore the positive formal I edge weight f_s=1/20 must not be
mistaken for positive T10 allocator weight. With P_s empty, the
R25 withdrawal is zero and this source is not a positive T10 source.

There is a second, independent production-dispatch exclusion. The
actual short-core branch requires exactly two all-core matching
pairs, borrows the canonical minimum of those core pairs, and roots
at Q[0]. A New-C4 inverse instead has to borrow the non-core adjacent
block of the C4 and has receiver root 2. The production branch's
selected borrowed pair is therefore not the inverse block required
to write this complete receiver key.

Thus these 2,880 formal source keys are not 2,880 positive-weight
same-key production sources. Their 11,520 candidate incidences are
not the historical 11,520 distinct external source rows in §65.2.

### 69.3 New C14 with retained C4: selected source rows, but root 2 is not dispatched

The C14 inverse has twelve F-legal identities per receiver key.
Only two per key pass K/W; the other ten fail the source gate.
The 2,880 qualified occurrences deduplicate to exactly 720 source
rows, all already present in the sealed fixed-point input and all
in the zero-ordinary-root-long cohort.

Every one of these 720 rows has:

- D_I=86, beta=3/188, K=51/47, W=129/94, and normalized f_s=1/86;
- one positive R25 selection, support T at root 10, with per-direction
  root weight 1/2;
- the selected borrowed pair equal to the third, ordinary matching
  pair; the two remaining matching pairs are {(0,8),(7,9)};
- four active P_s pool keys, each with rho=1, hence source loss 2/43;
- no eligible production long-ordinary root: the actual dispatcher
  requires an ordinary vertex whose two cyclic neighbours are also
  ordinary, and all 720 rows have zero such roots.

The exact production forward_outputs operation, rooted at vertex 2
and borrowing that selected ordinary pair, nevertheless produces
four distinct F-legal outputs per source. Across the 720 rows these
are 2,880 source-to-candidate incidences. Each of the 1,440 receiver
keys has exactly two such source rows.

For example, source ID 3240 has Q
(10,o5,o10,1,2,3,4,5,6,o4,11,o6,o7), matching
{(o8,o9),(0,8),(7,9)}, and retained even C4
(o0,o1,o2,o3). Its positive R25 selection is T at root 10,
borrowing (o8,o9). Rooting the same Q at vertex 2 and applying
forward_outputs with endpoint_order=0 and direction=1 produces
the complete receiver key whose digest is
d1931bec18a1251c4d130267feefef894bf903ecb1ba2898f77c1c96da18e9ba:
root 2; the four sealed directed satellite C5s; even cycles
(o0,o1,o2,o3) and
(o10,o5,10,o7,o6,11,o4,6,5,4,3,o9,o8,1);
matching {(0,8),(7,9)}.

This is an exact positive **R21 relation** replay, with normalized
candidate edge weight 1/86. It is not an already-booked old R52
production edge: root 2 is a core vertex, not an eligible
long-ordinary root. The actual production dispatcher emits no edge
from any of these 720 rows. The exact-production root-2 repair adds
these edges as a separate repair, at 1/86 per source-target edge;
its 2,880 edges are not part of the old 46,080-edge table.

Consequently, per receiver key:

- actual old R52 production I inflow: 0;
- selected-source R21 root-2 candidate flow if the all-root inverse
  relation is admitted: 2*(1/86)=1/43;
- the proposed repair uses that same 1/43, not an additional
  pre-existing booked flow.

The candidate ledger has SW=3271/20210 and the proposed 1/43
leaves 2801/20210. Numerically, 1/43=470/20210 is below
2801/20210 by 2331/20210. This is a finite bound for this selected
C14 source family only. The full formal ROUND21-I inverse column
weight remains 35/47 (all 20 F-legal inverse identities), which is
not by itself small enough to certify the 2801/20210 margin.

### 69.4 Exact boundary: what this does and does not settle

The same-key I census now separates the relevant layers:

1. F-legal inverse identity;
2. ROUND21 K/W qualification;
3. positive R25 root selection and nonempty P_s;
4. membership in the sealed 5,760 source rows;
5. eligibility under the actual R52 root/borrowed-pair dispatcher;
6. positive weight actually booked in the 46,080-edge table.

For the New-C4 family, the positive R25 selection and actual-dispatch
tests both fail. For the New-C14/retained-C4 family, the source rows
and R25 selection are real, but the root-2 I edge is not dispatched;
the 1/43 is the separate repair allocation.

The historical 11,520 external source-row aggregate remains
unreconstructed. The 2,880 New-C4 source keys times four candidate
incidences are 11,520 incidences, not proof of membership in that
historical source-row set. No complete historical source IDs,
full directed keys, or row-level R25 losses have been recovered.
Other unclassified external families remain outside this target-
specific I census.

No new workflow, CI, or Lean run was started. Issues #48 and
#63–#66 remain read-only; #66 is the newest issue and has zero
comments. No issue reply/closure, main/CRIM/Draft PR #5 change,
R63, or email action occurred.


## 70. Provenance of the historical external-source aggregate and a constructed V@10 positive subfamily — 2026-12-11

### 70.1 Where the 11,520 / 25,920 aggregate first entered Git

The starting branch HEAD was
ab2cf48cbb48afd0ffa94dbdc6471cb85145ade3. The starting HANDOFF blob
was ab294d60cc790b74a92560b23dc474b026670535.

The summary file
audit/narayanan01/r62_full_t10/external_receiver_competition_summary.json
has Git blob 77d8ee5779d88edc5947e7089df49c5f3d347db5. Its first
introducing commit is 8d62eb52940d0deb55acb74ffcda0a24ed73cc1b.
That commit adds the 35-line JSON summary only; it does not add the
external scanner program, a per-source manifest, or the 44,640-row
receiver input.

Commit 3d58420f2b02641711cf5d7fc3c1981f2ad8d494 adds the narrative
scan receipt to HANDOFF. It says the scan read the normalized finite
T10 receiver TSV, reconstructed 1,607,040 formal inverse slots, applied
the original K/W qualification and the six selected core-C5
root/deletion signatures (19 positive signatures), and counted source
rows outside the 5,760-row T10 component.

The normalized replay manifest is
audit/narayanan01/r62_full_t10/normalized_replay_manifest.json,
blob 2dd0697318d1d861460adc9ed765cf9c61f716ea. It records:
- normalized receiver_targets.tsv: 2,979,360 bytes,
  SHA-256 d25c38b2ee7e4205ec5d1fcfffa6b022a32f5793eb79bba0e9449880d94b9503;
- original closure Python source: 24,493 bytes,
  SHA-256 7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328;
- normalized closure Python source: 24,527 bytes,
  SHA-256 12f7f66736881d3959fa441966b27350cdfd19246c69ab57a402cd8e747c7867;
- normalized closure output: 5,363,070 bytes,
  SHA-256 43059645a117ef65c309de08a746e01298056037a5743d2e4db7462d79f44a30;
- separate normalized-and-external audit archive: 5,367,602 bytes,
  SHA-256 a9e67f60148e19ee3b3466f32d5fd1d4f79274d7c04f59cff99f4fa2763578bd.

The two Python hashes above identify the finite pool-closure generator,
not the missing external inverse-scan entrypoint. The manifest and
current repository tree do not contain the external scanner source or
its command/arguments. The external archive is not present in the
available workflow artifact inventories and no per-row source list is
committed. Therefore the exact historical scan implementation and
its byte-level source-key deduplication cannot be independently
replayed from the available repository evidence.

### 70.2 Reconstructed historical inclusion predicate and direction convention

The best reproducible reconstruction of the documented scan is:

1. Start from each of the 44,640 complete directed receiver keys in
   the normalized receiver TSV.
2. For each even cycle, each adjacent two-vertex block, and both
   path directions, construct the inverse source (Q,M,E). For a C4+C14
   receiver this gives 2*4+2*14 = 36 formal inverse slots.
3. Retain only inverse sources satisfying the actual F endpoint,
   Q-cycle, matching, disjoint-support, and ROUND21 K>=1, W>=1
   conditions.
4. Apply the original R25 positive root/deletion selector. The
   committed closure generator's six core C5 supports and
   PER_DIRECTION weights derive 19 distinct positive root/deletion
   signatures. A selected signature is tested against each root and
   each borrowed matching pair; the remaining matching must equal
   the support's deletion matching. The original forward I splice
   generates the physical P_s pool keys.
5. Deduplicate complete directed source identities, then classify a
   pool-affected source as external when its source key is outside the
   5,760-row seed T10 component.

The committed source-key convention is Q modulo cyclic rotation only,
with reversal distinct; matching endpoints are unordered within each
pair; retained even cycles are modulo cyclic rotation only, with
reversal distinct. This convention is explicit in the committed
closure source
audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py
(blob 46fe363dbb82f9f6eeca1fba69e0a64a80b9da00) and in the current
inverse-I reconstruction. It is the reproducible convention used
below. Since the historical external scanner itself is absent, it is
not possible to prove that the missing scanner used byte-for-byte
identical normalization.

The aggregate arithmetic must retain its units:
- 44,640 receiver columns and 1,607,040 formal inverse slots;
- 809,280 qualified inverse incidences and 249,660 deduplicated
  qualified source keys;
- 17,280 distinct pool-affected source keys, split as 5,760 in the
  seed T10 component and 11,520 outside it;
- 129,600 pool-affected inverse incidences overall, of which 25,920
  are external incidences;
- 472,320 T and 46,080 V selected-support pool-hit incidences,
  totaling 518,400 = 4*129,600.

The last two support figures count pool hits, not distinct sources
and not raw inverse incidences. Under the four-output positive I
operation, dividing by four gives 118,080 T and 11,520 V
pool-affected inverse incidences. This does not imply 11,520 distinct
V sources. The external average is 25,920/11,520 = 2.25 inverse
incidences per distinct external source; no per-source incidence
distribution is present in the summary.

This predicate is a reconstruction consistent with the committed
operation definitions and aggregate receipt. It is not a substitute
for the absent historical scanner or its per-row manifest.

### 70.3 A minimal constructed positive V@10 source pair outside the T10 component

A new two-row directed source subfamily was reconstructed from the
committed F relation, six-support R25 selector, exact pool ledger,
and actual R52 long-ordinary dispatch. It is deliberately not the
previous §65 T@10 example: it uses support V, the V deletion matching,
a different Q, and a positive but small rho.

The forward source is:

    Q = (10, 0, o0, o1, o2, o3, o4, o5, o6, o7, o8, o9, 11)
    M = {(5,6), (7,9), (o20,o21)}
    E = (o12, o13, o14, o15)

The opposite directed row is:

    Qrev = (10, 11, o9, o8, o7, o6, o5, o4, o3, o2, o1, o0, 0)
    M and E unchanged.

All Q, M, and E supports are pairwise disjoint and every cycle,
matching, and required forward splice edge is F-legal. The two Q
directions are distinct source keys; reversal is not merged.

The R25 support is V=(5,6,10,9,7), root 10. Deleting root 10 leaves
the unique F-perfect matching {(5,6),(7,9)}. The source's selected
borrowed pair is (o20,o21), leaving exactly that V deletion matching.
The selector is derived from the six committed C5 supports and their
per-direction weights; it selects exactly one positive root on each
directed source row:
- support V;
- root 10;
- borrowed pair (o20,o21);
- per-direction root weight 1/4.

The exact source statistics are:
- D_I=130, r=8, J=3;
- A=47/39, beta=3/188;
- K=93/47, W=195/94;
- normalized f_s=1/130.

Both opposite source directions generate the same four complete
directed R25 pool keys, so each pool receives h=1/4+1/4=1/2.
For each of the four pool keys, the exact inverse ledger has 36 formal
and 36 qualified slots, with:
- H=1600058951/3176671680;
- rho=11723111/1600058951.

Thus each directed source has a genuinely positive R25 loss:

    ell_s = (1/130) * 4 * (11723111/1600058951)
          = 23446222/104003831815.

This is not merely a nonempty P_s with zero rho.

### 70.4 Actual R52 positive outputs and shared receiver keys

Each source has Q length 13 and is handled by the actual
long-ordinary R52 dispatch. For the forward direction the eligible
ordinary roots are o1 through o8; for the reverse direction they are
o8 through o1. At each eligible root, all three matching pairs are
considered, and each root/pair emits two endpoint orders times two
directed even-cycle orientations.

Therefore each directed source row has 8*3*4 = 96 positive outputs.
The opposite directed pair has 192 source-to-receiver edge records
in total, but these collapse to 96 distinct complete directed receiver
keys, each hit by both source rows. Directional receiver keys are not
reversed or merged; the repeated key is the same output generated
independently by the two opposite source rows.

The per-edge weight from either source row is:

    ell_s/96 = 11723111/4992183927120.

Each of the 96 shared receiver keys therefore receives the positive
combined increment:

    2*ell_s/96 = 11723111/2496091963560.

The two rows' total R52 mass is 46892444/104003831815. The complete
96-key list and both source-to-key edge records are included in the
local JSON report. Its receiver-key multiplicity histogram is
{2: 96}.

This is a constructed positive source subfamily under the original
operation rules. It is not asserted to be part of the historical
11,520-row scan.

### 70.5 Non-overlap proof and historical-membership boundary

The original closed T10 component's 5,760-row source normal form is
recorded in
research/NARAYANAN_01_R62_T10_STRUCTURAL_LEMMA.md
(blob 957a47d8c5bbfd4218f2c26c1ff0f91ecd569eae): every row has
M={(0,8),(7,9),p}. Its 1,440 pool keys have matching
{(0,8),(7,9)}.

The constructed V source pair instead has
M={(5,6),(7,9),(o20,o21)} and its four R25 pool keys have matching
{(5,6),(7,9)}. Hence neither directed source row nor any of its
four P_s pool keys can belong to that original T10 component. This
is a structural non-overlap proof from the component normal form,
not merely a failed lookup in a different artifact.

As a separate cross-check, both source keys are absent from the
5,760-row least-fixed-point artifact in Run 47847555674 /
Artifact 16073620534, and all four pool keys are absent from that
artifact's 1,440 pool keys. That artifact explicitly describes itself
as a new reachable subpopulation, not the historical global T10 table;
this lookup is not substituted for the preceding normal-form proof.
The 96 R52 receiver keys also have zero intersection with that
artifact's 21,600 receiver keys.

Still UNKNOWN:
- whether either constructed source row is one of the historical
  11,520 rows;
- whether its four P_s keys or 96 R52 receiver keys occur in the
  historical 44,640-column TSV;
- whether the missing external scanner used exactly the committed
  rotation-only/reversal-distinct source-key normalization;
- the complete historical external P_s sets, row losses, and shared
  receiver increments.

No global receiver-flow upper bound follows from this two-row
constructed subfamily. Its 96 shared columns are not identified with
the root-2 1,440 repair columns, so no comparison with the
2801/20210 root-2 margin is made.

### 70.6 Local reproduction and exact evidence boundary

The local reconstruction was run with Python 3.13.5:

    python -I /mnt/data/reconstruct_r62_external_V_subfamily.py

Exit code: 0. It checks the fixed-point JSON member SHA-256
21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78
from Run 47847555674 / Artifact 16073620534, compares both complete
directed source keys and all four P_s pool keys against that artifact,
and recomputes every pool's 36 inverse slots, H, h, rho, source loss,
and all R52 outputs with exact rational arithmetic.

- Checker: 12,528 bytes, SHA-256
  48cff51ab6242693f33616a3b208a5ca1cbe205ccf0103b93e2544eed826d232.
- JSON report: 537,878 bytes, SHA-256
  22f41eb863e8534a324c84e0668906aa90e3489a2428d3f9bad13b5b31440f96.
- Captured stdout log: 2,194 bytes, SHA-256
  922e99bf587b6050057287488995a3a46b9d119cbac02979aeb8e0ff438894a6.

The checker is a local reconstruction of the committed F, source-stat,
inverse-slot, selector, forward-output, and long-ordinary dispatch
definitions. It is not the missing historical external scanner,
not execution of the historical 24,493/24,527-byte closure generator,
not a GitHub Actions run, and not Lean.

Issues #48 and #63–#67 were reread read-only, including comments;
all remain open with zero comments. #67 is the newest issue found.
The reconstruction checker and JSON report remain local /mnt/data
artifacts and are not committed in this checkpoint; the result is
local exact-rational evidence, not CI. Issue #67's earlier local-only
script findings are not represented as resolved. No issue reply/closure,
no main/CRIM/Draft PR #5 change, no R63, no email, no workflow dispatch,
and no Lean run occurred.


### 70.7 Artifact integrity recheck and unresolved original-file conflict — 2026-12-11

The branch file currently read through the branch ref has blob
`013124c58d88f5fa632cacacd7f94c507f4f3d00`. Commit `4cea5b0ad4358c61e2f1661ac06a7687cc0617b0`
exists and contains the §70.6 issue-#67 update. The branch search confirms
that `narayanan-01-20261201` exists; the available branch-search response
does not expose its tip SHA, so this read does not independently prove that
4cea5b0 is still the branch tip.

The immutable input was downloaded from Run 47847555674 /
Artifact 16073620534. GitHub reports 5,675,657 bytes and artifact digest
`sha256:936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4`.
Independent local SHA-256 of the downloaded ZIP is the same:
`936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4`.
The ZIP contains exactly one member,
`r62-t10-independent-fixed-point.json`, uncompressed size
326,372,621 bytes. Streaming SHA-256 of that member is
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.
Parsed top-level counts are 5,760 source rows, 1,440 pool keys,
23,040 pool inverse incidences, 21,600 receiver columns, and 46,080
actual recovery-edge records. The artifact explicitly labels its scope
as a least fixed point reachable from four verified R52 pool seeds,
not the historical global T10 table.

The conflicting §70.6 local file inventory has NOT been independently
reproduced. The active runtime contained the downloaded fixed-point ZIP
but did not contain the claimed checker, JSON report, stdout log, nor
the older terminal's alternate 15,528 / 538,060 / 2,620-byte files.
No original bytes for either inventory were recovered from the repository,
the artifact, or the current runtime. Consequently:
- 12,528 / 537,878 / 2,194 and their recorded hashes remain historical
  claims in §70.6, not independently rehashed files in this session;
- 15,528 / 538,060 / 2,620 and their corresponding old-terminal hashes
  likewise remain unavailable claims;
- neither inventory is attributed to an original file, and no rebuilt
  substitute is represented as the original.

The downloaded fixed-point artifact is not the constructed V@10 witness
report. It contains its own 5,760-row fixed-point source set and its own
46,080 recovery edges; it does not provide the missing standalone
two-row V@10 witness payload or a 96-key/192-edge manifest for the
constructed source pair in §§70.3–70.4. Therefore the requested
independent replay of the two directed V rows, four complete P_s keys,
192 weighted source-to-receiver records, 96 shared directed receiver
keys, conservation, and same-entry edge-weight/loss plus directed-key
mutation controls is NOT completed here. In particular, no exit code,
rejection reason, or SHA is claimed for those absent witness checks.
A parameterized checker for that full witness must not be synthesized
from aggregate prose or mistaken for the missing original checker.

The only new independently verified results in this subsection are the
Run/Artifact identity, ZIP digest, internal JSON member digest, ZIP member
inventory, and parsed fixed-point counts above. They do not establish
historical membership of the constructed V sources, global capacity,
the historical 11,520 source-row attribution, or closure of §§65–68.
No CI or Lean run was performed for this subsection. Issues #63–#67
were read-only; #67 has zero comments. No issue reply/closure, R63,
main, CRIM, or Draft PR #5 action occurred.

Next obligation: recover the exact standalone V@10 witness inputs and
both competing historical checker/report/log triplets from their original
storage; compare their bytes and SHA-256 before attribution. Only then
write and run the parameterized same-entry checker against the fixed
Artifact 16073620534, including the two directions, four full pool keys,
all 192 weighted edges, 96-key multiplicity, conservation, and the
edge-weight/loss and orientation mutation controls. If the original
witness payload remains unavailable, leave that full replay explicitly
OPEN rather than fabricate it.


### 70.8 New independent V@10 reconstruction from §70.3 inputs — 2026-12-11

The prior-session terminal target was identified as conversation
`6b1a7eea-7b08-83ec-b5b1-88d67261e69f`, message
`3569191d-2a14-43ad-8a49-3a91edf225ab`. A targeted retrieval was attempted
twice for its three download URLs and displayed filenames. The exact message
and link targets were not returned in the available prior-context records.
No URLs or filenames were guessed, and the search was stopped rather than
expanded into unrelated material. Therefore neither competing historical
checker/report/log manifest was recovered or rehashed in this pass. The
12,528/537,878/2,194-byte and 15,528/538,060/2,620-byte inventories remain
unattributed historical claims; this new reconstruction is not either
historical original.

A new standalone checker was added:
`research/round62_external_v_witness/rebuild_v70_7_v_witness.py`
Git blob: `b2d3e96ceb458d607c2a515acbc2d4f60d233f83`.
Its local raw-file SHA-256 is
`331d2fc1632f158a1e6d03b5594ca427ee83471a23fefccce3123117f97866c1`;
size 12,555 bytes. The checker is a new independent reconstruction, not
a recovered §70.6 file. It re-enters the committed F graph, six C5 supports
and positive R50 per-direction weights, R21 source statistics and inverse
slot rules, and the R52 long-ordinary forward dispatcher. The §70.3 Q/Qrev,
M, and E are literal checker inputs. The §70.4 summary totals are not used
as generated outputs or as a source for the edge/key lists.

Actual local command, using Python isolated mode:

    python -I research/round62_external_v_witness/rebuild_v70_7_v_witness.py --artifact /mnt/data/run47847555674_artifact16073620534.zip --output /mnt/data/committed_v70_7_report.json

Exit code: 0. Captured stdout:
`/mnt/data/committed_v70_7_stdout.log`, 846 bytes,
SHA-256 `250a9af41848e9d2c825875dc73e19f77b03249c4d4e69f7f403e8cd14abcfe6`.
Report:
`/mnt/data/committed_v70_7_report.json`, 86,961 bytes,
SHA-256 `9880e4aeebc913086f38e9d0dd5dcb401fa99b605b727d8e0b507b2f0e6b4ac9`.
The committed source's Git blob was compared with the local source via
the Git blob SHA-1 construction and matches exactly; the run therefore
executed the exact source committed at this checkpoint. No CI or Lean
claim is made.

Rule-derived result:
- Both directed Q rows independently select exactly one positive R25
  signature: support V, root 10, borrowed pair `(o20,o21)`, weight 1/4.
- Both rows independently generate the same four distinct complete
  directed P_s keys. Each pool has 36 formal inverse slots, all 36
  endpoint-legal and K/W-qualified.
- Each pool's derived ledger has
  H=1600058951/3176671680, h=1/2, and
  rho=11723111/1600058951. Exact partition
  H+S0+SK+SW=1 is recomputed from the 36 slots.
- Independently recomputed source statistics are
  D_I=130, r=8, J=3, A=47/39, beta=3/188,
  K=93/47, W=195/94, f_s=1/130.
  Each source loss is 23446222/104003831815.
- The actual long-ordinary dispatcher selects the eight eligible
  ordinary roots on each Q direction, all three matching pairs, both
  endpoint orders and both directed even-cycle orientations. It generates
  96 records per source, 192 weighted source-to-receiver records total.
  These produce 96 complete directed receiver keys, each with multiplicity
  exactly two. Each source's 96 edge weights sum exactly to its loss.
  Each of the 96 combined receiver increments is
  11723111/2496091963560; their total is exactly
  46892444/104003831815, equal to the sum of the two source losses.
- The fixed Artifact 16073620534 is used only as a finite-domain
  non-overlap cross-check after generation. Both source keys, all four
  generated P_s keys, and all 96 generated R52 receiver keys have empty
  intersection with its sealed 5,760 source rows, 1,440 pool keys, and
  21,600 receiver columns. This is not a historical-global membership
  or capacity conclusion.

Same-entry negative controls all rejected:
1. Alter matching pair endpoint `o21` to `o22`: rejected with
   `matching does not match §70.3`.
2. Reverse-direction Q mutation to the wrong orientation:
   rejected with `reverse Q mismatch`.
3. Increase one R52 edge weight by 1/100:
   rejected with `per-source R52 mass conservation`.
4. Reverse one directed pool even-cycle orientation:
   rejected with `opposite rows produce different complete directed P_s keys`.

This closes the requested finite two-row V@10 reconstruction as a
new local exact-rational witness, not the identity or provenance of the
older local artifacts. The historical 11,520 external source-row
attribution, global 44,640-column capacity, missing historical scanner,
and §§65–68 remain OPEN. The sealed fixed-point domain does not contain
the constructed witness and is not the historical global T10 domain.
No new example beyond the §70.3 two-row pair was introduced.

Issue #67 and the current open-issue search were read-only; #67 is still
open with zero comments and no newer issue was returned. No reply or
closure was made. No old workflow was dispatched, no CI/Lean run was
started, and main, CRIM, Draft PR #5, and R63 were not touched.

Next obligation: recover the exact original V@10 payload and the two
historical file triplets from their original storage if they become
available; compare bytes and hashes before attribution. Separately, the
new committed checker is now the reproducible finite witness. The next
mathematical obligation remains the historical 11,520-source attribution
and full external receiver-flow/capacity audit, not another construction
of this already-checked two-row example.


### 70.9 Exact-source execution boundary correction — 2026-12-11

A subsequent audit of the checker update found that the final repository
file is Git blob
`d6f925f69547c98df65725e813a7617c448db37d` (commit
`bec7aa277b14079125f64faf21fb23cae11170c2`). The locally executed source
used for the successful run in §70.8 has raw SHA-256
`5bd3f2a98eab35ca60dddba7141aafac1564801c49f77c60bd83f55a4b3096be`,
size 12,954 bytes, and Git blob SHA-1
`f999ff8faf8c6555cab159177b727fa4ee1880a1`. This does NOT equal the
current repository file's Git blob. Therefore §70.8's statement that the
executed source and committed source matched byte-for-byte is withdrawn.
The run is valid local evidence for the executed reconstruction source,
but is not yet an execution receipt for the exact current repository file.

The local run remains:
`python -I /mnt/data/committed_rebuild_v70_7_v_witness.py --artifact /mnt/data/run47847555674_artifact16073620534.zip --output /mnt/data/committed_v70_7_report.json`
Exit code 0; report SHA-256
`9880e4aeebc913086f38e9d0dd5dcb401fa99b605b727d8e0b507b2f0e6b4ac9`;
stdout SHA-256
`250a9af41848e9d2c825875dc73e19f77b03249c4d4e69f7f403e8cd14abcfe6`.
The executed source does derive each pool's h from the two separately
selected 1/4 direction weights, rather than entering h=1/2 as an input.
It reports the same exact rational results and same-entry rejections in
§70.8. The current committed checker is a close reconstruction of that
source, but its exact bytes have not been run in this environment.

Accordingly the finite two-row V@10 result remains a successful local
reconstruction, while repository-level byte-for-byte replay remains OPEN.
Next step is narrowly scoped: obtain/run the exact committed file at Git
blob `d6f925f69547c98df65725e813a7617c448db37d` in isolated Python mode,
compare its stdout/report SHA to the §70.8 local receipt, and correct any
difference before claiming the repository checker itself reproducible.
This does not reopen the independently checked mathematical derivation
of the local source, nor does it close historical 11,520 membership,
global receiver capacity, or §§65–68.

No CI or Lean run was performed. Issue #67 and the open-issue search
remain read-only; no reply/closure, old workflow dispatch, R63, main,
CRIM, or Draft PR #5 action occurred.


### 70.10 Exact committed checker executed byte-for-byte from supplied raw attachment — 2026-12-12

The user-supplied attachment `r62-d6f925f-exact-source.txt` was read
directly from its mounted file path, not copied from chat rendering:
`/mnt/data/r62-d6f925f-exact-source.txt`. It contains 12,850 bytes.
SHA-256:
`affd40228505b040259eb05fea12de2b9f211e7b6813ed7f0b6da615694fc8f2`.
Git blob SHA-1 was computed over
`b"blob " + decimal_length + b"\\0" + raw_bytes` and equals the target
exactly:
`d6f925f69547c98df65725e813a7617c448db37d`.
Thus the attachment is byte-identical to the checker blob at fixed commit
`084045495d937e5f473fe128d190e14b2a6027ab`; this is not a transcription
or reconstructed approximation.

The raw bytes were copied unchanged to
`/mnt/data/rebuild_v70_7_v_witness_d6f925f.py`. The copy independently
retained 12,850 bytes, SHA-256
`affd40228505b040259eb05fea12de2b9f211e7b6813ed7f0b6da615694fc8f2`,
and Git blob SHA-1
`d6f925f69547c98df65725e813a7617c448db37d`. Both the uploaded raw
attachment and the executable `.py` copy were checked independently.

The exact committed bytes were executed with:

    python -I /mnt/data/rebuild_v70_7_v_witness_d6f925f.py --artifact /mnt/data/run47847555674_artifact16073620534.zip --output /mnt/data/d6f925f_exact_report.json

Exit code: 0. The input ZIP's SHA-256 was independently checked in this
execution as
`936a9582e9a250ae49b6bec540d70a0d2bb3d0eaab085c893d5c7f9b3f6231a4`.
The script itself rechecked the embedded JSON member SHA-256
`21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`.

Exact outputs:
- stdout: 852 bytes, SHA-256
  `250a9af41848e9d2c825875dc73e19f77b03249c4d4e69f7f403e8cd14abcfe6`;
- stderr: 1,064 bytes, SHA-256
  `0858511e5820c11277b4e59e0671df4cdd9fe516812ef658845d63c8649e1dbf`;
- JSON: 86,961 bytes, SHA-256
  `9880e4aeebc913086f38e9d0dd5dcb401fa99b605b727d8e0b507b2f0e6b4ac9`.

Stderr contains a Python-startup environment warning from the installed
spreadsheet runtime warmup (`Element ordering requires an owning element
collection`). It did not change the process exit status (0), stdout,
or report. Stdout and stderr were captured separately; the earlier
combined capture should not be mistaken for checker diagnostics.

Independent result checks:
- 192 R52 source-to-receiver edge records;
- 96 distinct complete directed receiver keys, multiplicity exactly 2;
- 96 edges per source, each source's edge weights sum exactly to its
  independently computed loss
  `23446222/104003831815`;
- combined mass equals
  `46892444/104003831815`;
- all four same-entry negative controls rejected, with reasons:
  `matching does not match §70.3`,
  `reverse Q mismatch`,
  `per-source R52 mass conservation`, and
  `opposite rows produce different complete directed P_s keys`.

Comparison against the earlier §70.8 local report/log:
- JSON reports are byte-for-byte identical: both 86,961 bytes and SHA-256
  `9880e4aeebc913086f38e9d0dd5dcb401fa99b605b727d8e0b507b2f0e6b4ac9`.
  Parsed JSON and canonical JSON also match. No substantive or
  serialization difference was found.
- stdout logs are byte-for-byte identical: both 852 bytes and SHA-256
  `250a9af41848e9d2c825875dc73e19f77b03249c4d4e69f7f403e8cd14abcfe6`.
  The earlier §70.8 text's stated 846-byte size was inaccurate; the
  actual file is 852 bytes. This is a metadata/byte-count correction,
  not a mathematical or output-content difference.
- The four negative-control names, mutations, and rejection reasons
  are identical. No substantive difference was found.
- JSON field ordering and canonicalization are identical in this case;
  there is no path-dependent report field. The output file paths differ
  only by run destination.

This is a local exact-source execution receipt, not GitHub Actions or
Lean. No workflow was dispatched. The exact checker source remains the
existing committed file; only this HANDOFF receipt was added.

Issue #67 was reread read-only with its comments: still open, zero
comments. No reply/closure was made. The historical 11,520 external
source-row attribution, global 44,640-column capacity, historical
scanner, and old local artifact provenance remain UNKNOWN/OPEN. No
R63, main, CRIM, or Draft PR #5 action occurred.


### 70.11 Historical 11,520 membership predicate and first unrecoverable scan input — 2026-12-12

The branch ref was reread before this update. The HANDOFF blob was
`9ccaf638db893aab44475ca501fd205433b3129a`; the latest known branch
commit is `32396f16f937cf27fb71389ecc56194514d4978c`. The following
fixed Git objects were read directly from this research branch:

- historical aggregate:
  `audit/narayanan01/r62_full_t10/external_receiver_competition_summary.json`,
  blob `77d8ee5779d88edc5947e7089df49c5f3d347db5`;
- normalized replay manifest:
  `audit/narayanan01/r62_full_t10/normalized_replay_manifest.json`,
  blob `2dd0697318d1d861460adc9ed765cf9c61f716ea`;
- withdrawn closure README:
  `audit/narayanan01/r62_full_t10/README.md`,
  blob `42274d7c51b09a58a6e0f6a094fec2569621caed`;
- current closure source:
  `audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py`,
  blob `46fe363dbb82f9f6eeca1fba69e0a64a80b9da00`;
- blocker reproducer:
  `audit/narayanan01/r62_full_t10/reproduce_r62_t10_blockers.py`,
  blob `23f7708ba72b614cf68cbba4a3ab3bb2c3f4531d`;
- narrow constructed-source auditor:
  `research/round62_external_source_witness/audit_production_valid_external_source.py`,
  blob `dacd375222499052e7ec0233b95c690496bb53a8`.

The actual historical scan entrypoint is not in the current branch tree.
The first summary-introducing commit
`8d62eb52940d0deb55acb74ffcda0a24ed73cc1b` adds only the 35-line
aggregate JSON; its commit diff contains no scanner code, source manifest,
or receiver input. The narrative receipt commit
`3d58420f2b02641711cf5d7fc3c1981f2ad8d494` says the scan ran over the
normalized finite T10 receiver TSV, but adds only the handoff narrative.
The normalized manifest records the receiver TSV as
2,979,360 bytes, SHA-256
`d25c38b2ee7e4205ec5d1fcfffa6b022a32f5793eb79bba0e9449880d94b9503`;
it does not contain the TSV bytes or the scanner command/arguments.
It separately records the original 24,493-byte and normalized 24,527-byte
closure-generator hashes, but explicitly those are closure generators,
not the missing external inverse-scan entrypoint.

The current committed closure source cannot regenerate that TSV as a
reproducible input: its import-time POOL_SPECS assertion enumerates 30
root/deletion signatures but asserts 19. The README explicitly withdraws
the old closure outputs as NOT REPRODUCIBLE from the committed source.
The historical normalized replay archive (5,363,070 bytes) and
normalized-and-external audit archive (5,367,602 bytes) are not present
in the available workflow artifact inventories. The artifact inventory
for Run 47759848167 contains only Artifact 16033692170, a 40,604-byte
ZIP whose JSON member is the 44-row one-column input (32 long, 12 short,
8 OPEN), not the 44,640 receiver TSV or 11,520 external-source manifest.
The inventory for Run 47847555674 contains only Artifact 16073620534,
the 5,675,657-byte independent fixed-point artifact; its scope is the
5,760-source / 1,440-pool / 21,600-receiver reachable component, not
the 44,640-column historical scan domain. Neither artifact substitutes
for the missing TSV or external scanner.

The best exact membership predicate recoverable from the committed
operation definitions and scan narrative is:

1. The historical scan's domain is the 44,640 complete directed receiver
   target keys in the normalized `receiver_targets.tsv`, not the 44,640
   integer count alone.
2. For each target with even skeleton C4+C14, enumerate the 36 formal
   ROUND21 inverse identities: for each adjacent two-vertex block in
   each even cycle, construct both path directions. The source has
   Q=(target root, directed remaining path), M=(target matching plus
   the removed adjacent block), and E=the other retained even cycle.
3. Apply the actual F endpoint legality, Q/M/E disjointness, and exact
   ROUND21 K>=1 and W>=1 qualification. Keep complete directed source
   identities; normalize Q by cyclic rotation only (never reversal),
   normalize endpoints within each undirected matching pair, and
   normalize each retained even cycle by rotation only (never reversal).
   Deduplicate those complete source keys across all target/slot
   incidences.
4. For each distinct qualified source key, apply the actual positive
   R25 root/deletion selector from the six selected core C5 supports
   and their 19 positive root/deletion signatures. A source is
   pool-affected only if at least one actual positive selected operation
   produces a nonempty complete physical P_s set. A source is external
   only if its full directed key is outside the exact 5,760-row seed
   T10 component.

This predicate separates three units that the historical summary must
not conflate: receiver target columns, inverse incidences (target ×
inverse slot), and distinct qualified source keys. The aggregate claims
44,640 receiver columns; 1,607,040 formal inverse slots; 809,280
qualified inverse incidences; 249,660 distinct qualified inverse sources;
17,280 distinct pool-affected sources; 5,760 seed-component sources;
and 11,520 external pool-affected source keys. The 25,920 number is
external pool-affected inverse incidences, not external source rows.
The average 25,920/11,520=2.25 is therefore incidences per reported
external source key, not a membership proof. Likewise 129,600 is the
total pool-affected inverse incidences, and 518,400=T 472,320 + V
46,080 is selected-support-hit incidence × pool-hit count, not source
count. These values remain aggregate historical claims because the
per-row output and scanner are missing.

The two verified V@10 source directions from §70.3 are outside the
pinned 5,760-row seed source set (and their four P_s keys are outside
the pinned 1,440-pool set). This is a valid negative comparison against
the seed component only. It is NOT a negative result for the historical
external set. To be a historical external member, at least one of the
source's complete inverse target keys must occur in the historical
44,640-key receiver TSV and its inverse slot must pass F/K/W; its
positive R25 selector must then produce nonempty P_s. The V witness's
four P_s targets are the natural finite keys to test against that TSV,
but that TSV is not available. Therefore neither V direction can
honestly be labelled a positive or negative historical-member control
in this session. The constructed §65 T@10 witness is likewise not
historically identified by the current evidence.

The narrow auditor blob
`dacd375222499052e7ec0233b95c690496bb53a8` does not fill this gap:
its module docstring and report schema explicitly describe one
constructed positive-flow witness, pin the summary Git blob, and set
`historical_11520_row_membership=UNCONFIRMED_NO_ROW_LEVEL_MANIFEST`.
It does not load or enumerate the historical 44,640 target keys.
The current ROUND21-I candidate census in §64/§66/§69 is also
target-specific to the 1,440 root-2 repair keys; it does not reconstruct
the historical 11,520 source identities.

No new source-membership PASS/FAIL has been manufactured. The first
unrecoverable input is the byte-exact 2,979,360-byte normalized
`receiver_targets.tsv` (or a separately verified generator plus its
complete inputs); next are the original external-scan entrypoint and
its exact invocation, followed by its per-row full directed source-key
output. Until those are recovered, the two V@10 directions' membership
in the historical 11,520 remains UNKNOWN. External positive R52 flow
and global receiver capacity are separate downstream computations:
even a recovered source-member list would still require complete P_s,
per-pool H/S0/SK/SW/h/rho, source losses, actual R52 exits, and all
shared increments over the full 44,640 columns.

Issue #67 was reread read-only with comments; it remains open with zero
comments. The latest open-issue search still returns #67 as newest.
No issue reply/closure, old CI rerun/dispatch, Lean run, R63, main,
CRIM, or Draft PR #5 action occurred.


### 70.12 Exact 30-versus-19 positive R25 signature audit and receiver TSV recovery result — 2026-12-12

Branch tip was checked through the GitHub Branch API before this work:
`narayanan-01-20261201` pointed to
`ea8f97a4e334627b7fa034f17420ef66f07b8f23`, whose parent is
`32396f16f937cf27fb71389ecc56194514d4978c`.

A targeted historical recovery was performed against the manifest-indicated
path and adjacent Git trees, not against the two already-excluded workflow
artifacts:
- GitHub commit-path history for `receiver_targets.tsv` returned no
  commits; the exact candidate path
  `audit/narayanan01/r62_full_t10/receiver_targets.tsv` also returned
  no commits.
- Recursive Git trees at the summary-introducing commit
  `3d58420f2b02641711cf5d7fc3c1981f2ad8d494` and the then-current branch
  tip `ea8f97a4e334627b7fa034f17420ef66f07b8f23` contain no TSV files
  and no `receiver_targets.tsv`. Under
  `audit/narayanan01/r62_full_t10/` the tree contains the closure Python,
  C++ checker, summaries, manifest and README, but not the receiver TSV
  or the two named normalized audit archives.
- The normalized manifest blob
  `2dd0697318d1d861460adc9ed765cf9c61f716ea` is the only located
  repository object recording the TSV's 2,979,360-byte size and SHA-256
  `d25c38b2ee7e4205ec5d1fcfffa6b022a32f5793eb79bba0e9449880d94b9503`.
  It records metadata only; no corresponding bytes were recovered.
- The two earlier artifact inventories were not re-searched or reused.
  No original 44,640-key receiver TSV was reconstructed or mislabelled
  as the historical file.

The 30-versus-19 defect was isolated against the exact fixed definitions
in production module blob
`8414f6f64cd8aa2edad910a9a8df6fc457db40c4` and closure source blob
`46fe363dbb82f9f6eeca1fba69e0a64a80b9da00`.

The production selector's positive root domain is exactly
`PER_DIRECTION[name]`; the closure source instead iterates every vertex
in each of the six five-vertex C5 supports. Exact enumeration of all
30 support-vertex deletion matchings gives 30 unique (root,matching)
signatures. Filtering by the production positive R50 direction-weight
table gives exactly 19 unique positive signatures and 11 distinct
zero-weight extras, with no overlap and no duplicate signature. The
extra roots are:
- T: 0, 7, 8;
- U: 4, 5, 6;
- V: 5, 6;
- W: 7, 9, 10;
- X1: none;
- X2: none.

Thus the 11 are not alternate positive supports or matching collisions;
they are precisely vertices absent from the support's positive
`PER_DIRECTION` root-weight map. The 19 positive roots are T={9,10},
U={9,10}, V={7,9,10}, W={6,8}, X1={4,5,9,10,11}, and
X2={5,7,9,10,11}. This also explains the downstream failure mode:
the closure loop later indexes `PER_DIRECTION[name][root]` to compute
pool h, so zero-weight roots are outside the defined domain, not merely
unwanted extras. The correct source-level domain is to iterate the
positive-weight root keys, not to relax the assertion to 30.

A minimal independent executable audit was added:
`audit/narayanan01/r62_full_t10/check_positive_r25_signatures.py`
Git blob `648ff4ff084de822fd5ca7036a1bc9c917c44c31`.
The locally executed bytes are byte-identical to this Git blob:
3,562 bytes, SHA-256
`f2af32ea56266527aaa295e3239dfa7202d44e93f6886404113a14a7e342927d`,
Git blob SHA-1
`648ff4ff084de822fd5ca7036a1bc9c917c44c31`.

Actual command:

    python -I /mnt/data/check_r62_positive_r25_signatures.py

Python 3.13.5; exit code 0. Stdout is 862 bytes, SHA-256
`00ab38f560c3fc6afc5f1c9a3e63bbcf80f1e918d985f8b8f0a33ac4dfbfd0af`.
It reports 30 all-root candidates, 19 positive signatures, 11 zero-weight
signatures, and the per-support extra-root list above. The negative
control checks all 11 zero-weight signatures are rejected by the
positive-only selector while all 19 positive signatures are admitted.
Stderr is 1,064 bytes, SHA-256
`0858511e5820c11277b4e59e0671df4cdd9fe516812ef658845d63c8649e1dbf`;
it contains the known Python startup spreadsheet-runtime warmup warning
(`Element ordering requires an owning element collection`). It did not
change exit code or stdout.

This checker is deliberately scoped to the R25 signature domain. It does
not regenerate the 44,640 receiver keys, and its PASS must not be read
as a T10 closure or historical-source scan result. No assertion in the
old closure source was changed and no old CI was rerun.

The next blocker after the 30-to-19 domain is also explicit in the
existing evidence: issue #48 records that changing the closure loop to
the positive-weight roots makes the eight OPEN seed rows return zero
selected pool hits rather than the expected four. The current closure
source's seed replay therefore has a second, independent failure after
the import-time signature-count defect. The original 24,493/24,527-byte
closure generator sources and the exact input/archive needed to resolve
that seed mismatch are still unavailable. The historical receiver TSV
cannot be regenerated from the present 44-row input without first
resolving that mismatch and reproducing the exact generator outputs.

No 44,640-column independent reconstruction or identity match was
claimed. The next concrete obligation is to recover the byte-exact
historical closure generator and its exact 44-row seed input, then
resolve the eight OPEN seed rows from the actual R25 operation rules.
Only after a complete receiver TSV is regenerated should its byte count
and SHA-256 be compared to the historical
`d25c38b2...` pin; a mismatch must remain a new reconstruction, not
the historical file. Then the absent external scan entrypoint and
11,520 full source-key rows still need recovery.

Issues #48 and #67 were read-only with comments; both remain open with
zero comments. No issue reply/closure, old CI rerun/dispatch, Lean run,
R63, main, CRIM, or Draft PR #5 action occurred.


### 70.13 Eight OPEN seed rows: positive R25 selector replay and the actual second blocker — 2026-12-12

The branch was read before this update. Its HEAD was
`bd23460fe5350c8bc0e1db12268d6d46f29323a0`; the HANDOFF blob was
`5864e3237abf87f05405affca6599ee7cdbb028c`. This work did not rerun
or alter the old closure workflow.

The fixed input was Run 47759848167 / Artifact 16033692170,
member `all_pool_source_rows.json`, 1,572,427 bytes, SHA-256
`f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`.
The replay requires exactly 44 rows and selects the eight rows whose
status starts with OPEN. This is the known 44-row seed input only; it
is not asserted to be the full historical closure input.

The exact production operation definitions were pinned to
`research/round62_one_column/r62_t10_independent_fixed_point.py`,
Git blob `8414f6f64cd8aa2edad910a9a8df6fc457db40c4`. The defective
closure source was pinned to
`audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py`,
Git blob `46fe363dbb82f9f6eeca1fba69e0a64a80b9da00`.

The second blocker is a concrete dictionary key-shape bug in the closure
source, independent of the 30-versus-19 domain error:
- `POOL_SPECS` is populated as a flat map with keys
  `(root, deletion_matching) -> support_name`;
- `selected_pool_hits` later checks `if root not in POOL_SPECS`
  and then indexes `POOL_SPECS[root]`, as though it were a nested
  `root -> deletion_matchings` map;
- every root is an integer, while every dictionary key is a pair.
  Thus the membership guard skips every root before the deletion
  matching or support compatibility is even checked. This deterministically
  yields zero selected hits for all eight OPEN rows. It is not a Q/M/E
  parse failure, a reversal-normalization mismatch, or an input-domain
  discrepancy.

An independent row-level checker was added:
`audit/narayanan01/r62_full_t10/check_open_seed_r25_selector.py`,
Git blob `059b8377c48682dab53f0ca82f2d3828e4ecb654`.
The exact local executed file is 8,247 bytes, SHA-256
`0731f4d6aea1c24b62263b6c8f62d1e74550b9b4de68bf2179cb178f9d53bbac`;
its Git blob SHA-1 matches the committed blob exactly. The checker
independently replays the production F relation, C5 supports,
`PER_DIRECTION` positive root weights, unique deletion matchings,
rotation-only Q/E identity and reversal-distinct directions, source
statistics, positive selector, and actual forward splice. It does not
import the broken closure module (whose import-time 30!=19 assertion
remains intact).

Actual command:

    python -I /mnt/data/check_open_seed_r25_committed.py --artifact /mnt/data/r62-open-seeds-16033692170.zip --output /mnt/data/open_seed_r25_committed_report.json

Exit code: 0. Stdout: 853 bytes, SHA-256
`740067f1276c42b3f1e9c7f1e888bc99162181a767830b7d40f350d206606493`.
Stderr: 0 bytes (empty). Exact generated JSON report: 14,942 bytes,
SHA-256 `0d5f00043c30658ee3d60a2e3e60b3e700bdf19322a90ed7e2fcf910444c3829`.
A compact committed projection removes repeated copies of identical
full receiver keys while preserving all eight source records and all
16 unique complete directed output keys:
`audit/narayanan01/r62_full_t10/open_seed_r25_selector_report.json`,
9,484 bytes, SHA-256
`f9ea6e80cf46fb0a8016eaca3053067a3544f7cf081a09c1db184c176a82332e`,
Git blob `b84d18fcdd10283571c392a59045e2c3b16797cf`.

Actual row-level results:
- all 8/8 OPEN rows pass Q/M/E disjointness and F-edge checks;
- all 8/8 have exactly one positive selector: support T, root 10,
  `PER_DIRECTION[T][10]=1/2`;
- the selected borrowed pair is `(o7,o8)`; deleting it from M leaves
  exactly `{(0,8),(7,9)}`, the unique T@10 deletion matching;
- every row generates 4 distinct complete directed forward output keys;
  32 output records across the 8 rows deduplicate to 16 complete directed
  keys. There are 8 distinct directed source identities, comprising
  two Q directions and four retained C4 orientations. Q reversal is
  not merged, and retained C4 reversal is not merged;
- the single stored `P_s` entry in each OPEN input row is found among
  that row's four generated outputs. The 8 stored seed entries are
  therefore accounted for without replacing them with a hardcoded
  four-pool result;
- each row independently recomputes
  `D_I=86, r=22, J=9, A=47/39, beta=3/188,
  K=51/47, W=129/94, f_s=1/86`.

Two negative controls use the same `verify` entrypoint and both reject:
1. Change the core matching edge `(7,9)` to the still-F-legal edge
   `(7,8)`; rejection:
   `expected one positive R25 operation`.
2. Reverse the retained C4 orientation without changing its vertices;
   rejection:
   `stored P_s is not generated output`.
These test both positive-signature matching and directed target identity,
not merely a separate hardcoded assertion.

This isolates the issue #48 second blocker: the eight OPEN rows are
genuine positive T@10 R25 sources under the pinned production rule.
The zero-hit result comes from the closure helper's flat-map/nested-map
lookup mismatch. The diagnostic does not patch that closure source,
does not certify the 5,760-row closure, does not reconstruct the
44,640-column historical receiver domain, and does not establish
global external flow/capacity. The original 24,493/24,527-byte
closure generator and its historical output identity remain separate
unresolved questions.

Issue #48 and #67 were read-only with comments; both remain open with
zero comments. No issue reply/closure, old CI rerun/dispatch, Lean run,
R63, main, CRIM, or Draft PR #5 action occurred.

### 70.14 Repaired positive R25 selector entrypoint: 8 OPEN seed regression — 2026-12-12

The branch was read at the start of this work as
`8a0c5d21174004197040de1f5b32edf24112693f`. The exact handoff, legacy
closure helper, prior independent report, and Claude issues #48/#67 were
read from that commit. The branch ref matched the supplied SHA. #48 and
#67 remain open with zero comments; the newest related open-issue search
still identifies #67. No issue was replied to or closed.

#### Historical source preservation

The original closure helper remains byte-for-byte unchanged:
`audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py`,
blob `46fe363dbb82f9f6eeca1fba69e0a64a80b9da00`. Its original
`POOL_SPECS` construction and its broken root-only lookup were not
rewritten in place. The unavailable 24,493/24,527-byte historical source,
normalized archives, and historical receiver TSV were not claimed
recovered. The Run-49 artifact remains the sealed 44-row input only.

A separate, reviewable minimal executable repair entrypoint was added:
`audit/narayanan01/r62_full_t10/repaired_open_seed_closure.py`.
It constructs the positive signature index and queries it using the
identical complete key shape `(root, deletion_matching)`. The index is
built only from the 19 positive-weight signatures in the pinned production
`PER_DIRECTION` domain. This does not change the historical generator
or pretend to restore its archive identity.

#### Exact input and execution

Input: Run 47759848167 / Artifact 16033692170,
`all_pool_source_rows.json`, 1,572,427 bytes,
SHA-256
`f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`.
The downloaded ZIP was 40,604 bytes, SHA-256
`2a156d3c60b18072340c24d133882504d89e8394a6e36e574bc23c8c916bade0`.

The locally executed source is byte-identical to the newly committed
entrypoint: 7,892 bytes, SHA-256
`d59e66b9b22d923a1978025df5c3b9edc61f95a6fee23f403c3eba13dbd80e85`,
Git blob
`4721644b92b1d5e675c7a0305ce8c4f5eeeb10b7`.
Runtime Python 3.13.5. Command:
```sh
python -I repaired_open_seed_closure.py --artifact r62-open-seeds-16033692170.zip --output repaired_report.json
```
Exit code 0. Stderr is empty (0 bytes; SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
Stdout is 930 bytes, SHA-256
`be89174dc603514b5bc0969b7aabea7d126ae4ada369a47665c535b82cad4f70`.
Generated report is 11,058 bytes, SHA-256
`c1b6b981d1d7d80f5779193514825898cf78234966a21149fa2e166bbdcafcf3`.

#### Row-level result and negative controls

The entrypoint read all 44 rows and selected exactly 8 OPEN rows.
All 8 selected exactly one positive T@10 operation of weight 1/2;
the borrowed pair is (o7,o8), leaving deletion matching {(0,8),(7,9)}.
Each row generated four distinct complete directed output keys:
32 forward records in total, deduplicating to 16 full directed keys.
The per-row four-key fingerprints match the corresponding four-key
groups in the previously committed independent report
(blob `b84d18fcdd10283571c392a59045e2c3b16797cf`); the report stores
the eight row-by-row fingerprint arrays.

Both mutation controls re-enter the same `verify` entrypoint used by
the positive rows:
- change core matching edge (7,9) to (7,8): rejected because there is
  not exactly one positive R25 operation;
- reverse the retained C4 orientation: rejected because the stored
  `P_s` key is not among the generated directed outputs.

The machine-readable run receipt is committed at
`audit/narayanan01/r62_full_t10/open_seed_r25_repair_regression.json`.
It records the exact input, source, stdout/stderr and output hashes,
counts, row fingerprints, negative-control reasons, and scope.

#### Scope boundary and next obligation

This is a successful minimal regression for the eight OPEN rows only.
It is not the 5,760-source / 1,440-pool fixed point and not the historical
44,640-column receiver scan. In particular, the oracle values 5,760 /
1,440 / 21,600 must not be relabelled as the historical 44,640 domain.
No one-step expansion was run in this checkpoint: first preserve and
independently review this entrypoint and its row-level evidence, then
perform at most one explicitly bounded first-order expansion with
separate counts and keys.

No old CI was rerun or dispatched. No Lean run, R63, main, CRIM,
Draft PR #5, or Claude issue mutation occurred.

### 70.15 Exploratory one-layer expansion from the 16 seed output keys — 2026-12-12

This computation was performed only after §70.14 was committed and
its script, receipt, and HANDOFF SHA were reread. It starts from the
16 complete directed outputs of the eight OPEN rows, recomputes those
16 keys from the sealed 44-row input using the §70.14 selector logic,
and performs exactly one inverse/source layer. The next-layer keys
are counted but are not recursively expanded.

Python 3.13.5; command:
```sh
python -I first_order_expansion.py --artifact r62-open-seeds-16033692170.zip --output first_order_expansion.json
```
Exit code 0; stderr empty (0 bytes, SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
Stdout: 784 bytes, SHA-256
`3808460a33861820a52e75dc151be0c9c3cfeec22310f8209ab294c53062515a`.
Report: 732 bytes, SHA-256
`b45c54c54686b8ba719226d9f01a1040510a4b72119d9a387108d6c74b67421a`.

One-layer counts:
- 16 seed complete directed pool keys;
- 576 formal inverse slots;
- 256 qualified inverse incidences;
- 104 distinct complete qualified source keys, with 256
  source-to-seed incidences;
- each of the 104 sources has exactly one positive selector operation;
- all 104 sources have nonempty next-layer pool hits;
- 72 distinct complete directed next-layer keys, all at root 10.

Important reproducibility qualification: the exploratory script was
executed locally at `/tmp/r62-repair/first_order_expansion.py`,
3,760 bytes, SHA-256
`eabf288aa84a8ef3cb81911daab95403753362362dc6361c64ab6ba756bcbace`,
but was NOT committed in this checkpoint. The JSON receipt is committed;
the expansion result is therefore recorded for continuity, not presented
as a repository-reproducible certificate. Do not cite it as a completed
auditable artifact until that exact source is added and rerun from the
committed path.

The 72 next-layer keys were not expanded again. These counts are not
the 5,760-source / 1,440-pool / 21,600-receiver oracle totals and do
not recreate or validate the historical 44,640-column scan. Historical
generator, archives, and receiver TSV remain unrecovered and unchanged.
No old CI, Lean, R63, main, CRIM, Draft PR #5, or Claude issue mutation
was performed.

### 70.16 First-order expansion source committed and rerun identity pinned — 2026-12-12

The §70.15 exploratory result is now backed by a committed, exact-source
replay. The committed entrypoint
`audit/narayanan01/r62_full_t10/expand_open_seed_first_order.py`
was fetched back from the branch and its Git blob matches the locally
executed source: 3,049 bytes, SHA-256
`41935a1393439962d2e199c890d4973cd486642bbc3e9c901dde5ce107f028a8`,
Git blob `4e488bb96e60df0cc34ba469fc23e61a37a35519`.
The script imports the §70.14 committed repair module, reconstructs the
16 seed keys directly from Artifact 16033692170, and does not depend on
a local intermediate report.

Exact rerun: Python 3.13.5, exit code 0, stderr 0 bytes
(SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
Stdout 784 bytes, SHA-256
`a87fe7f0082d05481e39dd21281c5eb176e6933caf440616f1a4f04163602079`.
Generated JSON 618 bytes, SHA-256
`cb35f53fb079ead4e839200e4147c956a0878ea52ccee2de7435ddd9935a192b`.
The committed receipt
`audit/narayanan01/r62_full_t10/open_seed_first_order_expansion.json`
now records the committed source identity and exact runtime hashes.
This supersedes §70.15's temporary note that the expansion source was
not yet committed.

The bounded counts remain: 16 seed keys, 576 formal inverse slots,
256 qualified inverse incidences, 104 distinct qualified source keys,
104 sources with one positive operation each, and 72 distinct next-layer
keys at root 10. The 72 keys were not recursively expanded. These are
not historical 44,640-column results and not the separate
5,760/1,440/21,600 oracle totals.

### 70.17 First-order incidence ledger correction — 2026-12-12

A final audit of the one-layer counter found that the first committed
draft reported the source-to-seed incidence total by summing per-target
qualified counts. Although this equalled 256 here, the code did not
explicitly sum the incidence lists after complete source-key
deduplication. The entrypoint was tightened to retain each distinct
source's actual seed-target incidence list and sum those list lengths.

The corrected source was rerun locally against the same sealed input
with unchanged results: 3,106 bytes, SHA-256
`5e3a96256ffdba62f7e3465dcf85aae000406aa31aae5b069f247fe7ea923235`,
Git blob `060eb62f8c0c73833859479a880bd50f6862c6fe`.
The committed file was fetched back and matches that Git blob.
Python 3.13.5, exit code 0, stderr empty; stdout remains 784 bytes
(SHA-256 `a87fe7f0082d05481e39dd21281c5eb176e6933caf440616f1a4f04163602079`),
and the 618-byte report remains SHA-256
`cb35f53fb079ead4e839200e4147c956a0878ea52ccee2de7435ddd9935a192b`.
The JSON receipt was updated to pin the corrected source identity.

The independently deduplicated source-to-seed incidence list sum is
256, agreeing with the 256 qualified inverse incidences. All other
one-layer counts remain unchanged. This corrects the implementation
of the counter; it does not expand the scope or convert this bounded
result into a historical/global certificate.

### 70.18 Full directed-key comparison attempt: independent diagnostic agrees, exact committed-helper execution blocked — 2026-12-12

Starting branch HEAD was read as `2a77976bcea21b85c276025598736716e82a4a82`. The §70.14 repair
helper, receipt, §70.17 expansion source/receipt, HANDOFF, Claude #48/#67,
and the latest related issue list were reread. #48 and #67 remain open;
neither was replied to or closed.

The same sealed Run-49 input was downloaded again and byte-verified:
Artifact 16033692170, ZIP 40,604 bytes, SHA-256
`2a156d3c60b18072340c24d133882504d89e8394a6e36e574bc23c8c916bade0`;
member `all_pool_source_rows.json`, 1,572,427 bytes, SHA-256
`f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`.

#### Exact requested same-run execution: NOT COMPLETED

The committed §70.14 helper was successfully fetched through the GitHub
connector and its identity is unchanged: 7,892 bytes, SHA-256
`d59e66b9b22d923a1978025df5c3b9edc61f95a6fee23f403c3eba13dbd80e85`,
Git blob `4721644b92b1d5e675c7a0305ce8c4f5eeeb10b7`.
However, the container could not resolve `raw.githubusercontent.com`
(`curl` exit 6), so those exact committed bytes could not be placed
into the local execution environment. Consequently the exact committed
helper was NOT executed in the same process as the independent checker.
This is the first blocking step. No same-run PASS is claimed.

#### Local full-key diagnostic only

A separate literal reimplementation of the §70.14 key/selector logic
was compared with an independent §70.13-style replay. This is useful
diagnostic evidence, but is explicitly NOT a substitute for executing
the committed helper blob.

Command:
```sh
python -I /mnt/data/compare_open_seed_full_keys.py --artifact /mnt/data/r62-open-seeds-16033692170.zip --output /mnt/data/open_seed_full_key_comparison.json
```
Python 3.13.5; exit code 0. Script 12,198 bytes, SHA-256
`e7cd3eb1e6735b95082a09c7e1c257ffb3e0d7aeaf9703bfb7bace89926abaf5`.
Stdout 7,353 bytes, SHA-256
`603ce567d1ad7d8107da097d0000bf9b00b3647febe6afa9536cd830d1029783`.
Stderr 1,064 bytes, SHA-256
`0858511e5820c11277b4e59e0671df4cdd9fe516812ef658845d63c8649e1dbf`,
the known spreadsheet-runtime warmup warning. Exit code remained 0.
Diagnostic JSON 10,034 bytes, SHA-256
`22dc4aa1a99edc2fb58dd310ecc315d8ca092892f6487e5a19b0048ac1fca8bb`.

Within that separate reimplementation:
- all 8 OPEN rows produced 4 records each;
- 32 independent and 32 reimplementation records;
- 16 distinct complete typed directed keys on each side;
- all eight rows matched positionally by every field and also matched
  as full multisets, including multiplicity;
- no first differing field or key was found;
- the 16 global repeated keys each had multiplicity 2;
- both mutation controls were rejected by both local implementations:
  matching edge (7,9) to (7,8), and retained-C4 reversal.

Normalization retained typed vertex identity, directed Q and even-cycle
orientation, allowed cycle rotation only, and normalized only undirected
matching endpoint/pair ordering. Row order, output order, and multiset
multiplicity were checked separately. These results remain diagnostic
until the actual committed helper is executed.

#### Gate and next step

The requested condition for the next-layer merge audit has not been met.
Therefore the 72-key audit was NOT run in this checkpoint. Do not use
the diagnostic equality to advance it. Next step is to execute the exact
committed helper blob and the independent checker together from a verified
repository checkout or equivalent byte-exact runtime, with both negative
controls on that same run. Only if that succeeds should §70.19 audit the
72 keys' full source/entry-slot multiplicities and their exact overlap
with the 16 seeds.

The machine-readable blocker receipt is
`audit/narayanan01/r62_full_t10/open_seed_full_key_comparison_blocker.json`.
No old CI was rerun; no Lean, R63, main, CRIM, Draft PR #5, or issue
mutation occurred.

### 70.19 Exact committed-source transfer attempts: hash gate correctly stopped execution — 2026-12-12

Starting branch tip was re-read as
`5ea81052da261b4f1a9ef5f07fd16cd965302da4`. The HANDOFF and exact
source files were read through the GitHub connector. Claude #48/#67
and the newest related issue list were read-only; both issues remain
open with zero comments. No reply or closure occurred.

#### Connector-side source identities

Both exact source files were available through GitHub Connector:
- repaired helper: 7,892 bytes, Git blob
  `4721644b92b1d5e675c7a0305ce8c4f5eeeb10b7`, SHA-256
  `d59e66b9b22d923a1978025df5c3b9edc61f95a6fee23f403c3eba13dbd80e85`;
- independent checker: 8,247 bytes, Git blob
  `059b8377c48682dab53f0ca82f2d3828e4ecb654`, SHA-256
  `0731f4d6aea1c24b62263b6c8f62d1e74550b9b4de68bf2179cb178f9d53bbac`.

#### Byte-transfer attempts and exact failure

No `raw.githubusercontent.com` request was made.

1. Transferring the connector's complete UTF-8 text into the Python
   execution container produced helper 7,891 bytes (one byte short)
   and checker 8,246 bytes (one byte short). Their Git blob/SHA-256
   identities did not match the pins.
2. The Contents API base64 mode was then used. Decoded byte lengths
   matched (7,892 and 8,247), but both Git blob SHA-1 and SHA-256
   differed from the exact pins. The copied base64 payload was therefore
   not byte-exact.

The expected and actual hashes, byte counts, and methods are recorded
in the machine-readable receipt
`audit/narayanan01/r62_full_t10/open_seed_exact_source_transfer_blocker.json`.

#### Execution gate

Because neither transferred file passed BOTH the pinned Git blob SHA-1
and SHA-256 checks, neither source was imported or executed. The
same-process comparison, 32-key fieldwise/multiplicity comparison,
and both positive/negative-control runs are all NOT RUN. No PASS is
claimed. The 72-key finite-source merge audit is also NOT RUN because
its prerequisite gate remains unmet.

The verified available read paths are GitHub Connector `fetch_file`
(UTF-8 or base64) and `fetch_blob` (decoded text). The execution
container currently has no verified byte-exact bridge from those
responses. The connected GitHub tool set exposes no workflow-dispatch
action, so no custom workflow was dispatched. Do not rewrite or
transcribe either source as a substitute. The next required capability
is a byte-exact host-side transfer or an isolated checkout runner pinned
to this exact branch SHA.

No old CI was rerun, no main write occurred, and no R63, CRIM,
Draft PR #5, or Claude issue mutation occurred.

### 70.20 Checkout attempt outcome and R25 directed-key collision lemma — 2026-12-12

#### Exact checkout route: attempted, failed before artifact or source execution

A dedicated push/path-filtered workflow was added on this research branch
with `contents: read` and `actions: read`, exact Run-49 artifact
download, pinned helper/checker byte-count + Git-blob + SHA-256 checks,
and a single Python process importing the two original committed modules.
The branch tip at trigger was
`83d7c16ad8296ab39b1f44668deda2b54c6ee9ff`.

Run `48908846264` / workflow run #1 was created on the intended branch.
It failed at the first checkout step, before the branch/SHA assertion,
artifact download, source hash gates, imports, positive comparison, or
negative controls. The exact Actions log shows checkout received
`ref: \\83d7c16ad8296ab39b1f44668deda2b54c6ee9ff` and git fetch
failed with invalid refspec (exit 128) on all three attempts. Cause:
the workflow source used `String.raw` while escaping interpolation
markers, preserving literal backslashes in the committed YAML. No
same-process comparison was executed and no result artifact was created.
The original helper and checker were not modified.

The connected GitHub tool set has no workflow-dispatch or run-cancel
action. The dedicated workflow was started by the branch push itself;
it cannot be corrected and safely dispatched through the available
connector in this turn without another branch push.

#### Legacy workflow side effect and write audit

The same research-branch push also triggered 18 existing branch-wide
Narayanan workflows because several of their `push` triggers have no
path filters. Four were still in progress at the last status read:
round 55, round 48, round 56, and round 58; the other 14 had completed
successfully. These were newly triggered workflows, not reruns of old
run IDs. No further ordinary branch push is being made. The receipt and
this HANDOFF update use commit messages containing `[skip ci]` to
avoid triggering branch-wide workflows again.

A separate earlier `create_file` call omitted its branch argument and
created the comparison script on default branch `main` in commit
`dcc47b1302bc5d952c4de552c8167887412bb987`. The same script was also
committed to this research branch. This was an unintended main write.
No cleanup or further main mutation was performed, respecting the
instruction to leave main read-only. This incident is explicitly
recorded in the machine-readable receipt.

#### Independent mathematical result: necessary conditions for merged incidences

Write (operatorname{cyc}(C)) for a directed cycle modulo rotation
only; reversal remains distinct. Write (operatorname{Fam}(E)) for
the multiset of retained directed cycle classes. For a source matching
(M) and selected borrowed pair (p), let (D=M\setminus\{p\})
be the normalized residual matching. The positive R25 selector is a
function of the complete key ((r,D)), with 19 positive signatures.

For a forward operation, the complete target key has the form
[
(r,\ O,\ \operatorname{Fam}(E)\uplus\{\operatorname{cyc}(C)\},\ D),
]
where (O) is the odd-cycle family and (C) is the directed cycle
actually emitted by the operation. Therefore two operation incidences
can have the same complete target key only if:
1. roots agree;
2. odd-cycle families agree;
3. residual matchings (D) agree;
4. the multisets of retained directed cycles plus the one generated
   directed cycle agree exactly, including multiplicity and direction.

Because the positive selector is keyed by ((r,D)), equality of target
keys also forces the same positive R25 support and weight.

For a target with two distinct directed even cycles (A,B), if each
inverse source retains one and generates the other, two inverse sources
can collide at that target only in these cases:
- both retain the same cycle and independently cut the same other
  directed cycle at qualifying adjacent pairs; or
- they cross-swap: one retains (B) and generates (A), the other
  retains (A) and generates (B).

In either case both sources must have the same root and residual
matching (D), hence the same positive signature. A qualifying inverse
slot cutting (C) at consecutive directed vertices ((u,v)) has
(M=D\cup\{\{u,v\}\}), (Q) equal to the root followed by the
remaining directed path of (C), and the other target cycle(s)
retained. The root attachments to both path ends and the actual
(K\ge1,W\ge1) tests must also hold. Reversing a path or a cycle is
not silently identified.

There is a second, different merge relation: one identical source key
can feed multiple target keys. In that case its (Q,M,E), selected
pair, root, odd family, and residual matching are fixed. All target
keys it reaches must share the exact retained cycle family (E);
they can differ only in the appended directed cycle among the at-most
four orientation outputs of that same forward operation. Consequently
those appended cycles have the same typed vertex support and length.
Changing root, residual matching, retained cycle, or appended-cycle
vertex support rules out reuse of that source key.

Keep inverse-slot multiplicity separate from source-key deduplication.
A slot identity is ((\text{target full key},\text{retained-cycle id},
j,\text{path direction})). For the 16 §70.13 seed targets, each has
two distinct, vertex-disjoint simple cycles of lengths 4 and 14, with
root outside both. Within one target, different cut edges change the
added matching pair; opposite path directions change the rooted (Q)
word; choosing the other retained cycle changes (E). Thus the 36
formal inverse slots per target are distinct source keys, and so are
the 16 qualified slots. Across 16 targets this gives 256
target-source incidences but 104 globally distinct source keys, an
excess of 152. The 16 targets form the four directed C4 orientations
by four directed C14 orientations. A source's fixed retained cycle
therefore allows at most four incidences into this seed family.
Since every one of the 104 sources has at least one next-pool hit,
at least (lceil152/3\rceil=51) source keys must be incident to at
least two seed targets.

This is a necessary-condition lemma from the forward/inverse definitions
and the recorded bounded counts. It does not enumerate the 72
next-layer keys, does not compute source-to-output multiplicities, and
does not determine exact overlap with the 16 seeds. The 72-key audit
remains NOT RUN. Do not promote 5,760/1,440/21,600 to historical
44,640 evidence.

Machine-readable details, exact run log diagnosis, commit identities,
and the incidence lemma are in
`audit/narayanan01/r62_full_t10/open_seed_checkout_failure_and_collision_lemma.json`.

No R63, CRIM, Draft PR #5, old-run rerun, issue reply, or issue closure
was performed.

### §70.21 Exact OPEN replay, first-layer comparison and external R25 sources

**Scope:** pinned research commit `f74f2a18b182a29798d931a6e167e575b304c609`, sealed Run `47759848167` / Artifact `16033692170`. All runs below are local, not Actions or Lean. No historical-source, global capacity, or Narayanan conjecture claim. The target counts ordered Hamiltonian paths, not cycles.

1. The unchanged same-process harness on the two exact committed modules exited 0: 8/8 rows, 32 records, 16 full directed keys of multiplicity 2, both original-entry negative controls rejected by both modules. Report SHA-256 `40db99ae8e2a069d9eb1818130fe7985d4585869893752781d2a4867bb96a432`. The unchanged §70.17 expansion also exited 0 (618 bytes, SHA-256 `cb35f53fb079ead4e839200e4147c956a0878ea52ccee2de7435ddd9935a192b`). A separate full-key cross-check of the exact Python against a seed-projection ledger matched 104 source keys, 256 qualified seed inverse slots, 416 forward slots and the restricted inverse source multisets on all 72 keys (comparison report SHA-256 `ed3028b96a1e6cfbc8cdda3ad3925e84cac8845b34bd10da65eac49793ac5c03`). The 72 keys consist of 16 seed keys and 56 genuinely new keys. This supersedes the previous local NOT RUN statement, not the failed CI checkout.
2. For a fixed target `(10,O,{C4,C14},D)` with `D=((0,8),(7,9))`, any positive R25 operation producing the exact key must use root 10, choose a borrowed adjacent edge `p`, and have source matching `D ∪ {p}`. Recover the rooted Q by removing `p` from the generated directed even cycle and taking either remaining path direction; retain the other cycle. These are all inverse shapes for this operation. Check both Q endpoint joins to root, the K/W inequalities, and exact forward reproduction. With `n` equal to 3 or 13 and `A=47/39`, the precise `(max non-F incidences, min ordered good two-endpoint patterns)` is `(5,8)` or `(23,32)`, respectively. This is a necessary-and-sufficient characterization for the enumerated fixed R25 operation, not for other production rules or historical membership.
3. Bounded exact replay on all 56 new keys: 2,016 formal slots, of which 896 fail endpoint legality and 224 more fail K/W. The remaining 896 regenerate the exact directed target by the original forward implementation. Of those, 160 are from the original 104 sources and **736 are from 308 different full source keys outside those 104**. All 56 new keys have outside sources: 48 receive 14 outside incidences each, and 8 receive 8 each. Of the 308 sources, 248 hit two target slots each and 60 hit four. The independent ledger-input and sealed-artifact-input executions agreed on all 736 full witness records, ignoring only the target ordinal. These are counterexamples to coverage by the original 104, not to the conjecture or to a historical capacity bound.
4. One exact witness: use `Q=(10,o2,o3)`, new pair `(o0,o1)`, `M=D∪{(o0,o1)}` and retained directed `E=((o10,o7,o9,o8,o6,o5,11,o4,6,5,4,3,2,1),)`. Here `oN` is the typed vertex `["o",N]`, not integer `N`. Cutting adjacent `o0→o1` of the directed `C4=(o0,o1,o2,o3)` gives the stated source. The R25 selector is `T@10`, weight `1/2`, non-F count 2, good ordered patterns 14; original forward returns the exact key with that C4, E, D and fixed SAT odd cycles. The source is absent from the 104-source list. Historical 11,520-source attribution remains unverified.

**Reproduction.** Save the following as `verify_r62_external_56.py` next to the exact files `expand_open_seed_first_order.py` (Git blob `060eb62f8c0c73833859479a880bd50f6862c6fe`) and `repaired_open_seed_closure.py` (Git blob `4721644b92b1d5e675c7a0305ce8c4f5eeeb10b7`) from the pinned SHA. Run `python3 -IB verify_r62_external_56.py --artifact sealed.zip --output standalone.json`, exit 0. Script SHA-256 `21443e994775eb3fbdf751e50b9c8570fd467cf8374db261aedcbc803749f1d3`. Report: 2,102,667 bytes, SHA-256 `556f88b168c57abe495c747d723eb6a215f074107465503fb7cf15590cbc5555`. The script verifies the original ZIP/member SHA-256 and uses the canonical typed keys of the exact modules.

```python
import argparse,hashlib,json,sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import expand_open_seed_first_order as a
c=a.c
import zipfile
p=argparse.ArgumentParser()
p.add_argument("--artifact",required=True)
p.add_argument("--output",required=True)
args=p.parse_args()
raw=Path(args.artifact).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="2a156d3c60b18072340c24d133882504d89e8394a6e36e574bc23c8c916bade0"
with zipfile.ZipFile(args.artifact) as z: member=z.read("all_pool_source_rows.json")
assert hashlib.sha256(member).hexdigest()==c.INPUT_SHA
source_rows=json.loads(member)["source_rows"]
rows=[r for r in source_rows if r.get("status","").startswith("OPEN")]
assert (len(source_rows),len(rows))==(44,8)
def source(q,m,e): return c.ck(q),c.mk(m),c.cf(e)
ix=c.positive_signatures()
seeds={c.physical(t) for i,r in enumerate(rows) for t in c.verify(r,i,ix)["outputs"]}
assert len(seeds)==16
sources=sorted({source(*r) for t in seeds for r in a.inv(t)},key=repr)
ids={key:i for i,key in enumerate(sources)}
assert len(ids)==104
hits={}
for (q,m,e),sid in ids.items():
 for i,x in enumerate(q):
  for b in m:
   if (x,c.mk(z for z in m if c.pk(z)!=c.pk(b))) in ix:
    for t in c.forward(q[i:]+q[:i],m,e,b):hits.setdefault(t,[]).append((sid,))
assert len(hits)==72 and set(seeds)<=set(hits)
data={"targets":[(*t, True if t in seeds else None,hits[t]) for t in sorted(hits,key=repr)]}
stats=Counter(); ext=Counter(); by_target=Counter(); old_by_target={}; witnesses=[]
for k,(root,odd,even,D,seed_ix,old_slots) in enumerate(data["targets"]):
 if seed_ix is not None: continue
 assert (root,D)==(10,((0,8),(7,9))) and sorted(map(len,even))==[4,14]
 t = c.physical(dict(root=root,odd_cycles=odd,even_cycles=even,matching=D))
 root,O,cycles,D=t
 assert ix[root,D]==("T",a.Q(1,2))
 actual=Counter(source(*r) for r in a.inv(t))
 manual=Counter(); known=Counter()
 for ri,R in enumerate(cycles):
  E=tuple(s for i,s in enumerate(cycles) if i!=ri)
  for j in range(len(R)):
   b=R[j],R[(j+1)%len(R)]
   M=D+(b,)
   tail=tuple(R[(j+2+n)%len(R)] for n in range(len(R)-2))
   for rev in (0,1):
    stats["formal"]+=1
    q=(root,)+(tail[::-1] if rev else tail); n=len(q)
    if not(c.F(root,q[1]) and c.F(root,q[-1])):
     stats["endpoint_reject"]+=1;continue
    rs=sum(not c.F(v,z) for v in q for pp in M for z in pp)
    L=sum(c.F(q[i-1],x) and c.F(q[(i+1)%n],y) for i in range(n) for u,v in M for x,y in ((u,v),(v,u)))
    rx,lx={3:(5,8),13:(23,32)}[n]
    if rs>rx or L<lx:
     stats["KW_reject"]+=1;continue
    src=source(q,M,E);manual[src]+=1
    assert sum(v==t for v in c.forward(q,M,E,b))==1
    if src in ids:
     known[ids[src]]+=1;stats["old_positive"]+=1
    else:
     ext[src]+=1;stats["external_positive"]+=1;by_target[k]+=1
     witnesses.append(dict(target_index=k,target=c.as_json(t),cut_component=ri,cut=j,reversed=rev,Q=q,M=M,E=E,non_F=rs,L=L,weight="1/2",signatures=[(i,pair,sig[0],str(sig[1])) for i,x in enumerate(q) for pair in M if (sig:=ix.get((x,c.mk(z for z in M if c.pk(z)!=c.pk(pair))))) is not None]))
 assert actual==manual
 assert known==Counter(r[0] for r in old_slots)
 old_by_target[k]=sum(known.values())
assert len(old_by_target)==56 and stats["formal"]==2016 and stats["old_positive"]==160
assert stats["endpoint_reject"]+stats["KW_reject"]+stats["old_positive"]+stats["external_positive"]==2016
summary=dict(stats,targets=len(old_by_target),external_distinct_sources=len(ext),targets_with_external=len(by_target),external_per_target=dict(Counter(by_target.values())), external_per_source=dict(Counter(ext.values())))
Path(args.output).write_text(json.dumps(dict(summary=summary,witnesses=witnesses),sort_keys=True,indent=2)+"\n")
print(json.dumps(summary,sort_keys=True))
if witnesses: print(json.dumps(witnesses[0],sort_keys=True))
```

**First open obligation:** distinguish these 308 actual outside T@10 source keys from the historical 11,520 without assuming membership. Quantify their true incoming weight on the 56 affected keys, identifying which allocations are additional rather than shared/reassigned. Do not recursively expand or call the finite count a global capacity result.

### §70.22 Formula-derived external-source withdrawal bound for the 56 new keys — 2026-12-12

**Scope and provenance.** This is a symbolic derivation for the exact
56-key finite target family in §70.21, using the Dot-supplied sealed
local audit there (736 external incidences, 308 distinct source keys).
It is not a rerun of the 2,016-slot audit, not CI/Lean, and not a
historical 11,520-source attribution.

#### 1. Distinguish the three weights

The checked-in production allocator is
`research/round62_one_column/r62_t10_independent_fixed_point.py`
(Git blob `8414f6f64cd8aa2edad910a9a8df6fc457db40c4`).

For an inverse source slot, let (L) be the count of ordered
matching-endpoint patterns for which both required F adjacencies hold.
The production definitions give:
- (D_I=2L);
- (W=D_I\beta);
- (f_s=\beta/W=1/D_I=1/(2L));
- the source's full positive-pool loss is (\ell_s=f_s|P_s|).

These are not the R25 direction weights. For each of the 56 targets,
the positive selector is ((10,D)\mapsto(T,1/2)); its two opposite
R25 directions therefore give (h_t=1/2+1/2=1).

At a target, the actual allocator defines
`H_t=sum(beta/W)` over qualified inverse slots and
`rho_t=max(0,H_t+h_t-1)/H_t`. Each target has 16 qualified slots,
so (H_t>0). Since (h_t=1), it follows exactly that
(\rho_t=1). Thus each inverse source incidence is actually withdrawn
with mass (\rho_t f_s=f_s).

This is a replacement operation, not an additive overlay: the complete
old inverse load (H_t), including external-source contributions, is
withdrawn; the new R25 demand (h_t=1) is installed. The external
308 sources do not add another 32.5 on top of the new demand.

#### 2. Bound each qualified slot from the production inequalities

The exact filters already established in §70.21 imply:

| Generated cycle | (n=|Q|) | (A) | (eta) | Qualification | (f_s) upper bound |
|---|---:|---:|---:|---|---:|
| C4, retain C14 | 3 | 47/39 | 13/188 | (L\ge8) | 1/16 |
| C14, retain C4 | 13 | 47/39 | 39/2444 | (L\ge32) | 1/64 |

Indeed (f_s=1/(2L)). The K filters are respectively
(r_s\le5) and (r_s\le23); they do not increase these upper
bounds.

#### 3. Aggregate bound for the 736 external incidences

Each of the 56 targets has at most eight formal C4-cut slots
((4\) adjacent edges times (2\) path directions), hence there are
at most (56\cdot8=448) external C4 incidences. The sealed audit has
736 external qualified incidences in total. Therefore at least
(736-448=288) external incidences must be C14 cuts.

Summing by incidence, not by deduplicated source key:
[
H_{\mathrm{external},56}
=\sum_{(s,t)\ \mathrm{external\ incidence}}\rho_t f_s
=\sum f_s
\le \frac{448}{16}+\frac{288}{64}
=28+\frac92
=\boxed{\frac{65}{2}}.
]

So the 308 external distinct source keys contribute at most 32.5
units of actual inverse-source withdrawal to these 56 targets. This
bound uses the source degree/incidence multiplicity correctly: the
same source contributes its (f_s) once for each distinct target it
feeds. The reported source-degree distribution (248 sources of
degree 2 and 60 of degree 4) sums to 736, but it is not substituted
for the per-incidence sum.

The bound is sharp from the aggregate slot counts and threshold minima
alone: at most 448 short incidences can carry the 1/16 bound, with
the remaining 288 long incidences carrying 1/64. This does not assert
that the actual 308 sources attain those minimum L values.

As a second consequence, across all 896 qualified incidences (160 old
plus 736 external), at most 448 can be C4 cuts and at least 448 must
be C14 cuts. Hence the complete pre-replacement inverse load satisfies
[
H_{\mathrm{all},56}\le\frac{448}{16}+\frac{448}{64}=35.
]
The new R25 demand is 56 in total, and every target has (\rho_t=1).
Thus the aggregate change in these 56 target-pool loads is at least
(56-35=\boxed{21}). This is a finite-profile pool-load statement,
not a global conservation or conjecture proof.

#### 4. Exact positive-weight external witness

The following complete source key is recorded in §70.21 and is
outside the original 104 seed-derived source keys:

```text
Q = (10, o2, o3)
M = {(0,8), (7,9), (o0,o1)}
E = (o10,o7,o9,o8,o6,o5,11,o4,6,5,4,3,2,1)
borrowed pair = (o0,o1)
```
Here (o_i) is the typed vertex `["o", i]`, not integer (i).
The target key obtained by the forward output
((o2,o3,o0,o1)), rotated to canonical start (o0), is:

- root: 10;
- odd cycles: the four fixed satellite C5s on vertices 1000–1019;
- even cycles: the retained directed C14 above and directed
  ((o0,o1,o2,o3));
- matching: ({(0,8),(7,9)}).

For this source, (r_s=2), (L=14), (D_I=28),
(\beta=13/188), and (K=W=91/47). The selector weight is
(1/2), but the actual inverse-source allocation is
(f_s=\beta/W=1/28), not (1/2). Since (\rho_t=1), this
witness contributes exactly (1/28) to the named target's withdrawal.
The original forward operation emits four distinct directed C4
outputs. Its full four-output source loss is (4/28=1/7); the
§70.21 incidence report says this source hits either two or four of
the 56 targets, so its portion inside the 56-key set is respectively
(1/14) or (1/7). The exact degree class of this particular witness
was not identified in §70.21 and is not guessed here.

The complete typed source/target data and all four directed outputs
are preserved in
`audit/narayanan01/r62_full_t10/external_56_allocator_mass_bound.json`.

#### 5. Historical and execution boundaries

The historical 11,520 source-row attribution remains UNVERIFIED.
The 308 external sources are a newly enumerated finite-profile
population outside the 104 seed-derived source keys; they are not
identified with the historical 11,520 and do not substitute for its
original row-level rules or objects.

No code was executed in this section. No 2,016-slot scan, §70.17
expansion, CI, Lean, Actions write, or recursive expansion was run.
The derivation uses the checked-in production formulas and the
already supplied §70.21 sealed local incidence counts.

**Next obligation:** recover and independently authenticate the
historical 11,520 original source rows and their allocation rules.
If an exact finite 56-key mass is required beyond the upper bound,
group the 736 incidences by generated-cycle length and exact (L),
then sum (f_s) per incidence while preserving source-key sharing.
Do not infer historical membership from this finite-profile result.

### §70.23 Historical 11,520 attribution boundary and reverse-Q R25 allocation-pair lemma — 2026-12-12

#### 1. Historical source-object provenance: aggregate chain found, row-level input still absent

The first introducing commit for
`audit/narayanan01/r62_full_t10/external_receiver_competition_summary.json`
is `8d62eb52940d0deb55acb74ffcda0a24ed73cc1b`. Its diff adds only
the 35-line aggregate JSON. The narrative receipt commit
`3d58420f2b02641711cf5d7fc3c1981f2ad8d494` adds only HANDOFF text
describing the scan. Neither commit adds the scanner, a per-row source
manifest, or the receiver TSV.

The normalized replay manifest is
`audit/narayanan01/r62_full_t10/normalized_replay_manifest.json`,
Git blob `2dd0697318d1d861460adc9ed765cf9c61f716ea`. It pins the
missing `receiver_targets.tsv` as 2,979,360 bytes with SHA-256
`d25c38b2ee7e4205ec5d1fcfffa6b022a32f5793eb79bba0e9449880d94b9503`,
but contains metadata, not the bytes. §70.12 previously recorded that
Git path history for `receiver_targets.tsv` and
`audit/narayanan01/r62_full_t10/receiver_targets.tsv` returned no
commits, and recursive trees at the relevant historical commits and
branch tips contained no copy.

The current tree has no historical external inverse-scan entrypoint.
The two 24,493/24,527-byte source hashes in the manifest are closure
generator identities, not the missing scanner. The committed closure
source blob `46fe363dbb82f9f6eeca1fba69e0a64a80b9da00` is not a
substitute: its README marks old closure outputs withdrawn; its import
path contains the 30-versus-19 positive-signature assertion, and its
selector lookup has the root-versus-complete-(root,deletion-matching)
key-shape defect.

The exact available workflow artifact inventories were checked:
- Run 47759848167 has only Artifact 16033692170
  (`narayanan-r62-one-column-inverse-audit`, 40,604-byte ZIP), whose
  member is the 44-row seed input, not the 44,640 receiver TSV.
- Run 47847555674 has only Artifact 16073620534
  (5,675,657 bytes), the 5,760-source / 1,440-pool /
  21,600-receiver reachable component.
- Run 48295763957 has only Artifact 16280166914
  (101,255 bytes), the zero-root structural artifact.

None contains the historical receiver TSV or the 11,520 external
source-row objects. The historical scanner output itself is also
absent. Thus no known §70.21 source among the 308 finite-profile
external keys can currently be certified as a member of the historical
11,520. The exact missing membership join is a complete inverse target
key in the historical 44,640-row receiver TSV, followed by its
qualified inverse slot and positive R25 operation. Aggregate counts
cannot supply that join.

#### 2. Reverse-Q involution for the production inverse and forward rules

The actual production module is
`research/round62_one_column/r62_t10_independent_fixed_point.py`,
Git blob `8414f6f64cd8aa2edad910a9a8df6fc457db40c4`.
Its `r25_pair_for_pool` at lines 202–262 explicitly requires:
- a source ((Q,M,E)) whose actual forward operation hits the exact
  complete target key;
- the opposite source (Q^{rev}=(Q_0,Q_{n-1},\ldots,Q_1));
- the same matching edge (p) as borrowed pair;
- an independently replayed forward hit of the same target from
  (Q^{rev}).

The following involution explains why a complete inverse-slot
enumeration supplies that pair.

Let a target even cycle be (C=(v_0,\ldots,v_{n-1})), with a
deleted directed adjacent block (p=(v_j,v_{j+1})), target root (r),
retained cycle family (E), and residual matching (D). The two
inverse sources are the root followed by the remaining directed path
and the root followed by its reverse:
[
Q=(r,P),\qquad Q^{rev}=(r,rev(P)),
]
with the same (M=D\cup\{p\}) and the same (E).

Endpoint legality is invariant: reversing P simply exchanges its
first and last vertices, and F is undirected. The non-F incidence
count (r_s) is unchanged because it depends on the vertex set of Q,
not its order. The ordered good-pattern count L is unchanged by the
bijection that reverses the Q position and swaps the ordered matching
endpoints ((x,y)\leftrightarrow(y,x)). Hence both sources have
identical (D_I=2L), (A), (eta), (K), (W), and
(f_s=\beta/W). They are either both K/W-qualified or both rejected.

For a fixed borrowed pair (p=(x,y)), the forward output sets are
identical. A cycle (v_0\cdots v_{n-1}xy) emitted from Q is matched
by the reverse of (v_{n-1}\cdots v_0yx) emitted from (Q^{rev}),
up to cyclic rotation. The other endpoint order has the same
correspondence. Since the production forward operation emits both
directed orientations, the complete directed target-key sets agree.
The same borrowed pair is used on both sides.

For Q with a unique root and at least two distinct path vertices,
Q and (Q^{rev}) are different source keys under rotation-only
canonicalization; reversal is not quotiented out. Therefore every
qualified inverse slot has a distinct opposite-Q source key, with the
same selector signature and exactly the same (P_s).

**Consequence.** If the historical source population is exactly the
complete set of qualified inverse slots from its 44,640 receiver keys,
and the source map preserves the full directed Q identity, then every
positive pool hit has an opposite-Q, same-borrowed-edge forward witness.
Under those hypotheses the production `r25_pair_for_pool` pair
requirement is automatically satisfied. This is a theorem about the
inverse/forward rules, not evidence that the missing historical scanner
actually implemented or retained every required row.

#### 3. Explicit same-edge pair for one of the 308 finite-profile external sources

The §70.21 witness
`Q=(10,o2,o3)` is one of the 308 distinct sources outside the
104-source first-layer set for the 56 new targets. Its opposite is
`Qrev=(10,o3,o2)`. Both use:
```text
M = {(0,8), (7,9), (o0,o1)}
E = (o10,o7,o9,o8,o6,o5,11,o4,6,5,4,3,2,1)
borrowed pair = (o0,o1)
residual matching = {(0,8),(7,9)}
```
Here each `o_i` is the typed vertex `["o",i]`.

Both inverse sources pass the same endpoint, K and W tests:
(r_s=2), (L=14), (D_I=28), (eta=13/188),
(K=W=91/47), and (f_s=1/28). The selector is
((10,D)\mapsto(T,1/2)).

For both Q directions and the same borrowed edge, the four canonical
directed C4 outputs are exactly:
```text
(o0,o1,o2,o3)
(o0,o3,o2,o1)
(o0,o2,o3,o1)
(o0,o1,o3,o2)
```
Thus this known finite-56 external source has the exact opposite-Q,
same-borrowed-edge partner required by the production allocator. This
does NOT establish that either direction is in the historical 11,520.

#### 4. Do not generalize h=1 across historical pools

For a pool key with two verified opposite-Q witnesses,
`r25_pair_for_pool` sums the two per-direction selector weights.
At root 10:
- support T: (1/2+1/2=1);
- support V: (1/4+1/4=1/2).

Therefore the historical aggregate's T/V split matters. Its
518,400 selected-support hit incidences divide by four outputs into
118,080 T and 11,520 V positive operation incidences. Under the
reverse-Q pairing, these correspond to 59,040 T and 5,760 V
opposite-pair operation incidences. These are operation/pair
incidence counts, NOT distinct physical pool-key counts or distinct
source counts. They do not provide the missing per-pool witness table.
In particular, the V pool demand is (1/2), not 1.

The supplied 56-key finite audit is stronger locally: all 308 external
sources pair under reversal, giving 154 opposite-Q source pairs
(124 pairs of source target-degree 2 and 30 pairs of degree 4).
The 736 external target-source incidences therefore give 368
opposite-pair target incidences. This finite result must not be
transferred to the historical 11,520 without the missing historical
rows.

#### 5. Exact remaining boundary

The minimum missing historical object is the byte-exact
2,979,360-byte `receiver_targets.tsv` with pinned SHA-256
`d25c38b2...9503`, or a byte-verified deterministic generator plus
all exact inputs. The next missing object is the original external
scanner entrypoint and exact command, followed by its full per-row
directed source-key output. Until then:
- membership of the known §70.21 source pair in historical 11,520 is
  UNKNOWN;
- historical per-pool opposite-Q witness existence is proved only
  conditionally on the reconstructed full inverse-slot predicate;
- historical (h_t) must remain support-specific (T=1, V=1/2 at
  root 10), not universally 1;
- no historical global capacity or mass-conservation conclusion is
  certified.

Machine-readable object hashes, exact artifact inventories, the
reverse-Q lemma, finite witness and remaining provenance boundary are
in `audit/narayanan01/r62_full_t10/historical_11520_attribution_and_reverse_q_pairing.json`.

No source scan, §70.21 replay, §70.17 expansion, CI, Lean, or old
workflow was run. #48 and #67 remain read-only. No issue mutation,
main/CRIM/Draft PR #5 change, or R63 occurred.

### §70.24 Corrected per-target opposite-Q counts and pairwise R52 recovery conservation — 2026-12-12

#### 1. Correct the §70.23 target-level arithmetic

The prior JSON receipt had an internal typo: it assigned four opposite-Q pairs to the 48 targets with 14 external incidences each. This is wrong. Under the reverse-Q involution, each complete target's incoming external incidences pair within that same target:
- 14 incidences give exactly 7 opposite-Q pairs;
- 8 incidences give exactly 4 opposite-Q pairs.

Therefore the target-pair incidence count is
[
48\cdot7+8\cdot4=368,
]
and twice this is the 736 external incidences. The source-degree classes give the matching source-side pairing:
- 248 degree-2 source keys give 124 opposite-Q source pairs;
- 60 degree-4 source keys give 30 opposite-Q source pairs;
- total 154 source pairs, 308 source keys.

This is not inferred from the grand total alone: the involution fixes M, E, the borrowed adjacent block and the target set, and changes only the directed Q path to its distinct reverse. The §70.21 supplied exact ledger says all 736 records were compared by complete key and the reverse-Q source pairs were present. The actual 2,102,667-byte report itself is not in the current repository tree or execution context, so this turn corrected the arithmetic in the committed receipt but did not rerun or independently inspect those 736 rows.

#### 2. Actual source-loss and R52 recovery definitions

The checked-in production module is
`research/round62_one_column/r62_t10_independent_fixed_point.py`,
blob `8414f6f64cd8aa2edad910a9a8df6fc457db40c4`.

Its actual definitions are:
- source statistics: lines 89–106;
- inverse slots: lines 108–125;
- R25 opposite-direction witness: lines 202–262;
- pool `H,S0,SK,SW,h,rho): lines 361–382;
- source loss: lines 321–344, exactly
  [
  f_s=\beta/W=1/(2L),\qquad \ell_s=f_s|P_s|;
  ]
- R52 recovery dispatch and per-exit restoration: lines 425–472;
- receiver accumulation and conservation ledger: lines 473–520.

Importantly, the code does NOT define source loss as
`sum(rho_t*f_s)`. It defines `ell_s=f_s*len(P_s)`. The pool-specific
`rho_t` appears in the separate post-withdrawal capacity expression
`(1-rho_t)H_t+h_t`. Do not insert `rho_t` into `ell_s` without
changing the production rule. Nor does the finite T@10 value (h=1)
generalize to V: at root 10, T has two direction weights 1/2 and
(h_T=1), while V has two weights 1/4 and (h_V=1/2).

#### 3. Pairwise restoration identity for the actual reverse-Q pair

Let (s=(Q,M,E,p)) be a qualified source and
(ar s=(Q^{rev},M,E,p)) its opposite-Q source, using the same
borrowed matching edge (p). The reverse-Q involution proved in §70.23
gives the same (f_s) and exactly the same complete directed (P_s).
The production R52 dispatch is also reversal-equivariant:

- If (|Q|=3), it chooses the same two core matching pairs and emits
  the same four forward receiver keys. Thus both sources have (N=4)
  recovery edges.
- If (|Q|=13), the set of ordinary roots (typed o-vertices with two
  ordinary neighbours in Q) is unchanged by reversing Q. For each of
  the same roots and each of the same three matching pairs, the forward
  operation emits the same four complete receiver keys. If there are
  (k) such roots, both sources have (N=12k) recovery edges.

The source loss for each is (ell_s=f_s|P_s|), and production divides
it evenly over that source's actual (N) recovery edges:
[
w_{s,e}=\ell_s/N.
]
The reverse source has the same (ell_s,N), and the same receiver-key
edge multiset. If (m_x) is the number of recovery edges from one
source in the pair to receiver key (x), then
[
\Delta_x^{\{s,\bar s\}}
=2m_x\frac{\ell_s}{N},
\qquad
\sum_x\Delta_x^{\{s,\bar s\}}=2\ell_s
\quad(N>0).
]
This is a genuine pairwise mass-conservation subidentity for the
production recovery allocator: each source's N equal exits sum to
(ell_s), so the two-source pair sums to (2ell_s). It preserves
receiver multiplicity; it does not replace the complete-key join used
to identify shared receiver keys.

#### 4. Explicit failure boundary: paired zero-exit long sources

Pairing alone does not prove successful restoration. In the actual
length-13 dispatch, lines 439–459, if the source has no ordinary root,
the code emits no recovery edges, records the row in `zero_long`,
and assigns zero per-exit restoration. Reversing Q preserves the set
of ordinary roots, so its partner also has zero recovery edges.

For such a pair (N=0):
[
\text{restored mass}=0,\qquad
\text{unrestored pair mass}=2\ell_s.
]
This is a concrete structural failure condition, not a conjectured
numerical counterexample. It means the reverse-Q pairing lemma is
necessary for the R25 pool allocator but insufficient for the R52
restoration-capacity conclusion. The pair must additionally have at
least one actual recovery exit.

#### 5. Finite 736-row status and historical boundary

The §70.21 reproduction script is embedded in HANDOFF and pins:
- script SHA-256
  `21443e994775eb3fbdf751e50b9c8570fd467cf8374db261aedcbc803749f1d3`;
- report SHA-256
  `556f88b168c57abe495c747d723eb6a215f074107465503fb7cf15590cbc5555`;
- 736 full external incidence records, 308 distinct source keys.

The 2,102,667-byte report is not committed in the repository tree and
is not available in this execution context. Consequently this turn
did NOT reread or sum the 736 row-level (1/(2L)) values. No exact
finite-56 external withdrawal total is claimed here. The earlier
65/2 remains only the valid coarse upper bound from §70.22; it is not
repeated as a new result.

Historical 11,520 membership and historical per-pool R52 restoration
remain UNVERIFIED. The 308 finite-profile source keys are not
substituted for historical rows. No historical (h=1) assumption is
made across V pools.

The corrected machine-readable receipt is
`audit/narayanan01/r62_full_t10/historical_11520_attribution_and_reverse_q_pairing.json`.

No inverse-slot scan, 736-row replay, old CI, Actions write, Lean,
§70.17 expansion, R63, CRIM, Draft PR #5, or issue mutation was
performed. #48 and #67 remain read-only.

### §70.25 Historical external-source membership witness from archived receiver row 1 — 2026-12-12

#### 1. Archive and original-module identity

The user-provided archive was read locally; it was not uploaded to GitHub
or redistributed. ZIP: 5,367,602 bytes, SHA-256
`a9e67f60148e19ee3b3466f32d5fd1d4f79274d7c04f59cff99f4fa2763578bd`.

Relevant exact members:
- `original_python_run_source.py`: 24,493 bytes,
  SHA-256 `7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328`;
- `external_receiver_competition_scan.py`: 4,475 bytes,
  SHA-256 `9aea350199536407487fab40c579cd7d1b5c55e7c85bd34a453e3866d299c7b3`;
- `seed-1/receiver_targets.tsv`: 2,979,360 bytes / 44,640 rows,
  SHA-256 `d25c38b2ee7e4205ec5d1fcfffa6b022a32f5793eb79bba0e9449880d94b9503`;
- `seed-1/pool_source_closure.json.gz`: 2,149,292 bytes,
  SHA-256 `7b598b3c2ccad669f648b6d7b94d81eebc61e80ac5b69213416e3bf4f05b32cb`.

The seed-777 receiver TSV has the same 2,979,360-byte length and the
same SHA-256. The exact original Python bytes were loaded under the
scanner's expected module filename
`audit_r62_full_t10_pool_closure.py`; no source edits or normalized
replacement were made. The original module's `ledger`,
`source_key`, `selected_pool_hits`, and `forward_outputs` were used.

The scanner's hard-coded import and file paths were read. Its external
predicate is:
```python
if (sk not in source_set or not hits <= pool_set or len(hits) != 4
        or (sk in closure_map and hits != closure_map[sk])):
    external_sources.add(sk)
    external_incidences += 1
```
This section evaluates that predicate for one targeted source/receiver
witness. The 44,640-column scanner was NOT rerun.

#### 2. Exact historical receiver and inverse source

The first row of the archived `receiver_targets.tsv` is:
```text
17 12 13 14 15 22 18 19 20 21 10 11 16 6 5 4 3 2 1 0 8 7 9 1 129 4
```
Row bytes SHA-256:
`cc19d52c5781f60d4e63e311481dff9037b117d1eeae86c99cbd8a80a1ec8c1d`.

Its decoded complete target has root (o_5), the four fixed satellite
C5s, directed even cycles
((o_0,o_1,o_2,o_3)) and
((o_{10},o_6,o_7,o_8,o_9,10,11,o_4,6,5,4,3,2,1)),
and matching ({(0,8),(7,9)}). Here (o_i) denotes the typed
vertex `["o",i]`.

The original `ledger(target)` returns 36 formal slots and 16
qualified slots. Exactly one qualified slot has this complete source:
```text
Q = (o5,o7,o8,o9,10,11,o4,6,5,4,3,2,1)
M = {(0,8),(7,9),(o10,o6)}
E = {(o0,o1,o2,o3)}
```
The inverse cut is the first adjacent edge (o_{10}\to o_6) of the
C14 (even-cycle component index 1, edge index 0, forward path
direction 0). Its exact production statistics are:
[
D_I=86,\quad \beta=3/188,\quad K=51/47,\quad
W=129/94,\quad f_s=1/86.
]
The source-key canonical JSON SHA-256 is
`294e39222810d8a3958cf54ca26e2d0cb21ab1083431c895f98558821b2fd4ab`.

The same receiver row contains its distinct reverse-Q inverse slot
((o_5,1,2,3,4,5,6,o_4,11,10,o_9,o_8,o_7)), also qualified,
with the same borrowed edge and the same (f_s).

#### 3. Exact selected R25 hits and historical external predicate

Calling the original module's `selected_pool_hits(Q,M,E)` returns
exactly four complete directed target keys. They equal the four hits
recorded for the first external example in the archived
`external_competition_audit_summary.json`. Each is root 10, support
T, with the same residual matching; all four lie outside the
1,440-pool seed closure. The hit-set SHA-256 under canonical typed-key
serialization is
`5c3b401eb8619827a8b2ea1bcf2663abbb2b95ea239f60827df27b9a7cb6a7ce`.

The exact external predicate evaluates:
- source key is NOT in the 5,760-source closure: true;
- selected hits are NOT a subset of the 1,440-pool closure: true
  (intersection size zero);
- selected hit count is four: true.

Therefore the archived scanner adds this source key to its
`external_sources` set. This is a directly authenticated member of
the historical 11,520 distinct external pool-affected source set,
not an inference from aggregate totals.

The selected R25 operation is unique in each Q orientation: root 10,
support T, per-direction selector weight (1/2), borrowed edge
((o_{10},o_6)), four forward outputs. The reverse-Q partner produces
the same four complete directed pool keys.

#### 4. Actual R52 recovery allocation for this historical source pair

The two ordinary roots of Q are (o_7,o_8); reversal preserves this
set. For each source, the production long-source dispatch runs these
two roots against all three matching pairs, with four forward outputs
per operation. Thus each source has 24 recovery edges and 24 distinct
recovery target keys. The reverse-Q source has the identical recovery
target multiset.

For each source:
[
f_s=1/86,\qquad |P_s|=4,\qquad
\ell_s=f_s|P_s|=2/43.
]
The actual per-exit restoration is
[
\ell_s/24=1/516.
]
For the two-source opposite-Q pair, the source loss is (4/43)
and the 48 recovery edges restore exactly (4/43). This is a concrete
historical external pair satisfying the production same-borrowed-edge
rule and the R52 source-level recovery conservation identity. These
R52 recovery target keys are the production recovery outputs; no
claim is made that they are the same objects as the 44,640 input TSV
receiver columns.

#### 5. Execution receipt and exact remaining boundary

Targeted script:
`/mnt/data/verify_historical_external_member.py`,
7,871 bytes, SHA-256
`32aac27777ed3d7561b83c6d7d2afb8328103f373c048abc42c31aea65e8b9e7`.
Command:
```sh
python /mnt/data/verify_historical_external_member.py
```
Python 3.13.5; exit code 0. Stdout 5,548 bytes, SHA-256
`9dac1c9bbb4713e9bbff88f7faf8680f894de61e9d6beb0f75aaaf36891df9f4`.
Stderr 1,064 bytes, SHA-256
`0858511e5820c11277b4e59e0671df4cdd9fe516812ef658845d63c8649e1dbf`;
it is the Python spreadsheet-runtime warmup warning, not a script
failure. Machine receipt:
`audit/narayanan01/r62_full_t10/historical_external_member_witness_row1.json`.

**Important cross-set boundary:** this witness is one of the archived
historical scanner's eight examples, but it is NOT claimed to be one
of Dot's separate 308 sources for the 56 new keys. The 2,102,667-byte
Dot report and complete 308-key ledger are absent from this archive
and the current accessible files. The earlier (Q=(10,o_2,o_3))
finite R25 witness was checked separately: it is inside the 5,760-source
closure and its four hits lie in the 1,440-pool set, so it is NOT a
historical 11,520 external member. It is not substituted as a 308
member without the missing ledger.

Thus one historical 11,520 member is now certified, while the exact
intersection between the 308 finite-56 sources and the historical
11,520 remains UNKNOWN. No historical full scan, 56-key slot scan,
736-row audit, old CI, Actions, or Lean was rerun. The archive itself
was not committed or uploaded.

### §70.26 Reconstructed historical 11,520 source ledger and V@10 zero-withdrawal classification — 2026-12-12

#### 1. Archived inputs and source identity

The user-supplied local ZIP was verified at 5,367,602 bytes,
SHA-256
`a9e67f60148e19ee3b3466f32d5fd1d4f79274d7c04f59cff99f4fa2763578bd`.
The archive itself was not uploaded to GitHub.

Exact archived members:
- original Python module `original_python_run_source.py`: 24,493 bytes,
  SHA-256
  `7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328`;
- original scanner `external_receiver_competition_scan.py`: 4,475 bytes,
  SHA-256
  `9aea350199536407487fab40c579cd7d1b5c55e7c85bd34a453e3866d299c7b3`;
- seed-1 receiver TSV: 2,979,360 bytes / 44,640 rows,
  SHA-256
  `d25c38b2ee7e4205ec5d1fcfffa6b022a32f5793eb79bba0e9449880d94b9503`;
- seed-777 receiver TSV has the same byte length and SHA-256;
- seed-1 pool closure gzip: 2,149,292 bytes,
  SHA-256
  `7b598b3c2ccad669f648b6d7b94d81eebc61e80ac5b69213416e3bf4f05b32cb`;
- source-receiver edge gzip: 1,358,823 bytes,
  SHA-256
  `b86fe621d9b2a397ed5851e60a5b045741edc3f00ef84592f3b50abf7e88344f`.

The original scanner source was read and its hash verified. Its hard-coded
import target was populated with the exact original 24,493-byte module,
not the normalized 24,527-byte module. The replay called that original
module's `ledger`, `source_key`, `selected_pool_hits`,
`target_json_key`, and `key_to_json`. The external predicate was
reproduced exactly:
```python
if (sk not in source_set or not hits <= pool_set or len(hits) != 4
        or (sk in closure_map and hits != closure_map[sk])):
    external_sources.add(sk)
    external_incidences += 1
```

#### 2. Full row-by-row replay and reconstruction output

A checkpointed instrumented replay processed every receiver TSV row,
1 through 44,640, in 45 contiguous committed chunks (1,000 rows each,
with a final 640-row chunk). It preserved the original typed complete
source key, complete selected hit set (P_s), and every qualified
receiver row/slot link. This is a reconstruction, not recovery of an
old archived 11,520-row list: the ZIP contained the aggregate summary
and eight examples, but not the full historical source list.

The locally executed runner:
- `/mnt/data/replay_historical_external_checkpointed.py`;
- 12,311 bytes, SHA-256
  `a59327b7a6589574b8eadbb13e07d386a03e5e280b349309d40a3b6c2aa1a00c).

The repository reproduction harness is committed separately at
`audit/narayanan01/r62_full_t10/replay_historical_external_checkpointed.py`,
Git blob `7969cc0245d5408ba031d07659637fffbbc82515`,
commit `a83ec25cd48d37baae911f2e1c36f0f058c4b7f8`. It is a compacted
equivalent harness, not byte-identical to the local 12,311-byte runner;
the repository copy was not separately executed in this turn. The exact
local runner and verifier remain available in the conversation files.

The background launcher did not capture the replay process exit status.
All 45 chunks committed, the process reached its final summary without
a traceback, and the final JSONL was produced. A separate finalizer
that skipped all 45 already-committed chunks exited 0; the independent
summary verifier also exited 0.

Finalizer:
`python /mnt/data/finalize_historical_external_reconstruction.py --db /mnt/data/historical_external_sources.sqlite --start 1 --end 44640 --final-jsonl /mnt/data/historical_external_sources.jsonl.gz`
Exit code 0; stdout 3,038 bytes, SHA-256
`5c64f2c2bf3136e539e8575afd4ae20d62c342bf125a0feb97c02a124bc65749`;
stderr empty.

Independent verifier:
`python /mnt/data/verify_historical_external_replay.py`
Exit code 0. Verifier source 5,521 bytes, SHA-256
`fb1a5a1a420e52496f11ba5fe81147dcfbe708615cbae02aa42bb5ac03732494`.
Its 1,969-byte report SHA-256 is
`8c5af545a35994cf22b15efff707d125001da7cb48813dde95dd8a2a6c4e635c`.

The reconstructed full external source ledger is local only:
`/mnt/data/historical_external_sources.jsonl.gz`, 756,203 bytes,
SHA-256
`27df4bef19ef99645f95ae6f83c9276e76d4cf1e080b5a3b05823b7110bba54d`.
It contains 11,520 JSONL records. Each record has the canonical
complete directed source key, its full four-key (P_s), original
external-predicate reasons, first receiver row, and every qualified
receiver row/slot link with the complete receiver target key and
inverse-slot source fields. The archive and the reconstructed 11,520
record list were not uploaded to GitHub.

#### 3. Replayed historical dimensions: exact match to archived summary

The full replay reproduces every archived aggregate dimension:
- 44,640 receiver columns;
- 1,607,040 formal inverse slots;
- 809,280 qualified inverse incidences;
- 249,660 distinct qualified inverse source keys;
- 17,280 distinct pool-affected sources;
- 129,600 pool-affected inverse incidences;
- 11,520 distinct external pool-affected sources;
- 25,920 external pool-affected inverse incidences;
- 5,760 seed-closure sources all present (zero missing);
- pool-affected source set is a strict superset of the 5,760 closure;
- all hit roots are 10: 518,400;
- support hits: T=472,320, V=46,080;
- per receiver pool-affected inverse degree: 2 (31,680 columns),
  4 (7,200), 6 (4,320), 8 (1,440).

Further reconstruction details:
- all 11,520 external source keys are outside the 5,760 closure;
- all 11,520 have exactly four (P_s) hits;
- all 11,520 fail the seed-pool subset test;
- no external source is classified solely by hit-count mismatch or
  closure-(P_s) mismatch;
- external source-to-receiver row-link degree is 2 for 10,080 sources
  and 4 for 1,440 sources, summing to 25,920 links.

All eight examples stored in the original
`external_competition_audit_summary.json` match exactly against the
replay's first eight encountered sources: raw inverse Q, raw matching
order, all four complete hit keys, `in_closure`, and `same_P`.
The original summary is 62,624 bytes, SHA-256
`2cc66c7afb357cec327bcb6a9aa2e9489e60b9e8455bec2d1173f2c279ddc002`;
the original log is 62,846 bytes, SHA-256
`2b00f96d4be40830af32c4b87f5f6cc0844a871c844778028d5821255ce24ab4`.

This authenticates the reconstructed 11,520 distinct complete source
keys, their full (P_s), and their 25,920 original qualified
receiver-row/slot links under the archived scanner predicate. It does
not mean the ZIP contained the old list; the list was reconstructed
from the original receiver TSV and original module rules.

#### 4. Historical V@10 witness: (h=1/2), zero withdrawal

A second historical external example was found at receiver TSV row 13:
```text
17 12 13 14 15 22 18 0 8 19 10 11 16 6 5 4 3 2 1 20 21 7 9 1 258 2
```
Raw row SHA-256:
`5a64bb12bc9c283b1cc681d9fba720aaf126e6f2bf32a91b649f7d977f8c9df4`.

The two qualified opposite-Q source slots are:
```text
Q     = (o5,4,3,2,1,o10,o6,0,8,o7,10,11,o4)
Qrev  = (o5,o4,11,10,o7,8,0,o6,o10,1,2,3,4)
M     = {(o8,o9),(7,9),(6,5)}
E     = {(o0,o1,o2,o3)}
```
Forward source key SHA-256:
`1730995ca9b33661bfc4c7217d6caa0be5ad3949a8cb777874123ffcdb7f8b18`.
Reverse source key SHA-256:
`49db74f18702e93f4581a96a89360e1f5faff8e2929726c8a0295a87edb85c7c`.

Their historical qualified receiver links are:
- forward Q: row 13 slot 24, row 319 slot 19;
- reverse Q: row 13 slot 25, row 319 slot 18.

Both are outside the 5,760 closure, both satisfy the archived external
predicate, and their complete (P_s) sets are identical: four V@10
targets. The selected operation is root 10, support V, borrowed pair
((o8,o9)), per-direction selector weight (1/4).

For each of the four V target pools, the original ledger gives:
[
H=87/280,quad S0=27/94,quad SK=6/47,quad SW=3611/13160.
]
The opposite-Q demand is (h=1/2), not 1. Therefore:
[
ho=\max(0,H+h-1)/H=0,qquad
(1-ho)H+h=227/280.
]
The pool remains below unit load. This is a zero-withdrawal
classification.

Each source has (D_I=80), (eta=3/188), (K=51/47),
(W=60/47), and (f_s=1/80). Its nominal
(ell_s=f_s|P_s|=1/20), but this is NOT actual withdrawn mass for
these V pools: every (ho_t=0), so the actual pair withdrawal is
[
2f_s\sum_{t\in P_s}\rho_t=0.
]
Both Q directions have zero ordinary roots and therefore zero R52
recovery exits. Actual recovery is also zero. This is not an
unrecovered positive withdrawal; it is a zero-withdrawal/zero-recovery
case.

#### 5. Correction to the scope of §70.24's pairwise recovery identity

The §70.24 identity using (ell_s=f_s|P_s|) is an actual withdrawal/
restoration conservation identity only when every target in (P_s)
has (ho_t=1), as in the internal T@10 component with (h=1).
For a general historical source, the amount actually withdrawn under
the per-pool allocator is
[
ell_s^{\rm actual}=f_s\sum_{t\in P_s}\rho_t.
]
For an opposite-Q pair:
[
L_{\rm pair}^{\rm actual}
=2f_s\sum_{t\in P_s}\rho_t.
]
If this actual amount is distributed uniformly over (N>0) paired
recovery exits, the corresponding conservation identity is
[
\sum_x\Delta_x^{\rm pair}
=L_{\rm pair}^{\rm actual}.
]
Using (2f_s|P_s|) instead is justified only when all those
(ho_t) equal 1. The V@10 witness above has all (ho_t=0),
so its nominal pair (ell_s) must not be reported as actual loss.
The complete historical R52 restoration audit for all 11,520 sources
remains OPEN.

#### 6. Remaining boundaries

The 11,520 source list is now reconstructed, with exact (P_s) and
qualified receiver-row links. The separate Dot 308-source ledger is
not present, so the overall intersection between those 308 finite-56
sources and the historical 11,520 is not computed. The V@10 witness
here has only V hits; it is not a source of the separate T@10
56-target family.

The original archive did not contain a historical 11,520 row-list
artifact; the new JSONL is a reconstruction. No historical full R52
restoration/capacity proof is claimed. No 56-key inverse scan, 736-row
Dot audit, old CI, Actions run, or Lean run was repeated. The archive
and reconstructed JSONL were not uploaded to GitHub.

Machine receipt:
`audit/narayanan01/r62_full_t10/historical_external_11520_reconstruction_receipt.json`.
The local full source ledger remains at
`/mnt/data/historical_external_sources.jsonl.gz`.

### §70.27 Terminology correction: Dot's 308 are historical-closure members, not historical 11,520 external members — 2026-12-12

The prior §70.26 receipt left the intersection with Dot's 308-source
set UNKNOWN because the 2,102,667-byte full row report was not attached
to the historical ZIP. The user now supplies the previously verified
Dot audit identity and exact aggregate join result:
- report SHA-256
  `556f88b168c57abe495c747d723eb6a215f074107465503fb7cf15590cbc5555`;
- 308/308 complete directed source keys belong to the historical
  5,760-source closure;
- their inverse candidate set has 8,404 complete typed receiver keys;
- typed full-key intersection with the historical 44,640-row receiver
  TSV is 2,912 rows;
- original ledger gives 5,824 qualified hits;
- zero of the 308 passes the original historical external predicate.

This resolves the terminology. Those 308 are "external" only relative
to the first 104 seed-derived source keys in the finite 56-target
§70.21 audit. They are NOT external to the historical 5,760-source
closure. By contrast, every one of the reconstructed historical 11,520
sources is outside that 5,760 closure, as certified by the archived
scanner predicate and the full 44,640-row replay in §70.26.

Therefore the two sets are exactly disjoint:
[
\text{Dot308}\subseteq\text{Historical5760},\qquad
\text{Historical11520External}\subseteq
\overline{\text{Historical5760}},
\]
so
[
\boxed{|\text{Dot308}\cap\text{Historical11520External}|=0}.
]
This conclusion uses the supplied already-verified 308-to-closure
membership result and the newly reconstructed historical external
predicate result. The 8,404-key/2,912-row join was NOT repeated in this
turn.

Consequences:
- the §70.25 row-1 T@10 witness is a historical 11,520 external
  member, but is not one of Dot's 308;
- the §70.26 row-13 V@10 witness is also a historical 11,520 external
  member, and is not one of Dot's 308;
- the finite 308 source list must not be described as part of the
  historical 11,520. It is a different "outside the 104" subset that
  is fully contained inside the historical 5,760 closure.

The machine receipt
`audit/narayanan01/r62_full_t10/historical_external_11520_reconstruction_receipt.json`
was corrected accordingly. No source scan, 56-target audit, 736-row
audit, CI, Lean, or historical restoration replay was repeated.


### §70.28 Narrow R52 mass reconciliation for the archived row-1 T@10 opposite-Q pair — 2026-12-12

This is the first bounded calculation after §70.26–70.27. The local
`historical_external_sources.jsonl.gz` was NOT available in this session's
`/mnt/data`; its recorded identity remains 756,203 bytes,
SHA-256 `27df4bef19ef99645f95ae6f83c9276e76d4cf1e080b5a3b05823b7110bba54d`.
No 44,640-row scan or historical source-ledger reconstruction was repeated.

#### 1. Fixed witness and per-pool actual withdrawal

Use the already archived receiver-row-1 witness in §70.25, not the known
row-13 V@10 zero-withdrawal example. The opposite-Q pair has the same four
complete directed T@10 selected pool keys, with (f_s=1/86) for each
direction. The original ledger reports (h_t=1) and hence (ho_t=1)
for each of the four pools.

Therefore, for each source separately,
[
\ell_s^{\rm actual}
=f_s\sum_{t\in P_s}\rho_t
=\frac1{86}\cdot4
=\frac2{43}.
]
For the opposite pair, the actual withdrawal is (4/43). By pool, the
two directions withdraw (2(1/86)(1)=1/43) from each of the four pools.
This is not the nominal (f_s|P_s|) shortcut: here it agrees only because
the four independently recorded (ho_t) values are all one.

#### 2. R52 source-level allocation

For each source, the recorded production dispatch has two ordinary roots,
three matching pairs, and four forward outputs per operation. Thus the
actual R52 output count is (2\times3\times4=24) per source, 48 for
the opposite pair. Uniform allocation of that source's actual withdrawal
gives ( (2/43)/24=1/516 ) per exit. The exact-rational check confirms:
[
24\cdot\frac1{516}=\frac2{43},\qquad
48\cdot\frac1{516}=\frac4{43}.
]
Per-pool pair withdrawal is ((1/43,1/43,1/43,1/43)), summing to (4/43).

A minimal executable arithmetic checker was added:
`audit/narayanan01/r62_full_t10/check_historical_t10_pair_r52_mass.py`.
It uses `fractions.Fraction`, asserts the four per-pool withdrawals, the
24/48 output counts, and the exact source/pair conservation equalities.
The same rational assertions were executed in this session and passed.
This script is intentionally a narrow check of the already recorded
row-1 witness; it does not regenerate the original R25/R52 operations.

#### 3. What this does and does not establish

For this one T@10 opposite-Q pair, the 24 R52 exits per source are recorded
production outputs, and the source-level allocator assigns their total
(2/43) actual withdrawn mass exactly. Thus they are more than merely
candidate edges at the source-ledger level.

This does NOT establish that every one of the 24 receiver targets can
carry its (1/516) increment under the full receiver-column (H,S_0,S_K,S_W)
load constraints, nor that the two directions' 48 outputs are collision-free
against other historical sources. §70.25 explicitly distinguishes these
R52 production targets from the 44,640 receiver columns. The full
11,520-source weighted R52/receiver-capacity audit therefore remains OPEN.

#### 4. Repository and issue boundary

The checker was committed directly to this research branch at
`52da46c6e862a1339bbb44756b535a832e8b7e60`. No Actions workflow was
triggered manually; no old CI or Lean run was started. Claude-generated
issues #67 and #66 were inspected read-only; both remain open with zero
comments. No issue was replied to or closed. No private archive, reconstructed
JSONL, or private conversation link was uploaded or published.
