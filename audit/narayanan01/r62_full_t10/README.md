# R62 finite T10 closure: historical candidate audit (WITHDRAWN)

> **Current status: NOT REPRODUCIBLE FROM THE COMMITTED BRANCH SOURCE.**
> Do not treat the old local-candidate outputs, their hashes, or the former
> `PASS` fields as a verified T10 closure or a global receiver-capacity result.
> The current committed closure script fails during module import because it
> enumerates 30 root/deletion signatures but asserts 19. See
> `R62_T10_REPRODUCIBILITY_HANDOFF.md` and run
> `reproduce_r62_t10_blockers.py` for the exact-SHA blocker reproduction.
>
> The recovered 24,493-byte source with SHA-256
> `7bdb3c8a2127ff68f19b8a926f06ac2e2214fac7abdb18f1dd1259777b448328`
> and normalized 24,527-byte source with SHA-256
> `12f7f66736881d3959fa441966b27350cdfd19246c69ab57a402cd8e747c7867`
> are described in prior handoff evidence, but neither has yet been located
> as a byte-verifiable repository file or replayed from this branch. Until the
> exact original run source is recovered and committed, the closure outputs
> are withdrawn as certificates.

## 1. Historical input provenance (not a current acceptance)

The historical input was Run 47759848167, artifact 16033692170:
`all_pool_source_rows.json`, 1,572,427 bytes, SHA-256
`f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`.
Do not rerun Run 49, Run 74, R61, or the old 43-point generator.

## 2. Reproduce the current blocker

```bash
python3 -I audit/narayanan01/r62_full_t10/reproduce_r62_t10_blockers.py
```

A successful blocker-reproduction run means only that the current failure and
the documented count discrepancies were reproduced. It is not a mathematical
or certificate PASS. Exact-SHA GitHub Actions run:
[47819912500](https://github.com/hang4309/open-math-research/actions/runs/47819912500),
which checked out
`c39e6849277541975c77897e8462c6b244624591` and verified
`HEAD == GITHUB_SHA`.

## 3. Historical candidate commands (DO NOT USE AS CURRENT ACCEPTANCE)

The commands below document how earlier local candidate runs were attempted.
They are retained as provenance only. The committed Python closure script
currently fails at import, the verifier imports that audited module and is
therefore not independent, and the C++ checker contains non-data-driven
negative-control/decomposition checks. No current-branch acceptance follows
from running these commands or reading old output files.

The old input download, two-seed replay, C++ compilation, and verifier command
sequence is retained in Git history and prior evidence. It must not be cited
as a successful current-branch replay.

## 4. Evidence and mathematical scope

- The old 1,440-pool / 5,760-source / 44,640-column figures are historical
  local-candidate outputs only.
- The previous `certificate_verification.json` PASS has been withdrawn.
- The 44,640-column capacity result is not a global receiver-capacity proof.
- Lean 4.36.0 has not been run on the current T10 branch source.
- The arbitrary-`n` Narayanan inequality remains OPEN.
