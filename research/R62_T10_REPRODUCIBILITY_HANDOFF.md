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
