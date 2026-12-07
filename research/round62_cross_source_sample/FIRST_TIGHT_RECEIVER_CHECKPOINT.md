# R62 first tight receiver-column checkpoint

Date: 2026-12-08 (UTC+8)
Branch: `narayanan-01-20261201`
Base read immediately before the first checkpoint: `0f8f554fca846794a592bd727834329e15823d73`

Scope: first exact minimum-`S_W` receiver in the 80 physical columns unique to the source-3264/source-4806 exit family. This is a finite conditional ledger, not a global capacity certificate.

## Accepted upstream evidence

- Exact-SHA run: [47931076746](https://github.com/hang4309/open-math-research/actions/runs/47931076746), job `147019342234`, trigger/checkout SHA `95ff3c26f9660cdbaba5436e82958fbaf04a8e2f`, success.
- Artifact: `16108798284`, 3,796 bytes, ZIP SHA-256 `e86d0833e5948601bd0ef89a32861d7d90ff5b7054a66945bdf9bd2ac5cadd01`. Downloaded locally; ZIP digest independently recomputed and matched. Members: 16,880-byte receiver JSON (SHA-256 `75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d`), producer/verifier receipts, and both mutation receipts.
- All three backward negative controls and all five forward negative controls exited 1 with their required specific reason; no mutation produced a traceback. Positive backward and forward verifiers exited 0.
- Sealed input member hashes independently recomputed: fixed point `21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78`; accepted R21 projection `774838b5e4188104cedfb20aa2dd0b99f8b64c35ca086f5db2ac2e4e99f231e6`; accepted R21 repair `73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02`.

## Deterministic first-tight-column selection

The source-3264 and source-4806 complete forward operations each produce 86 distinct physical outputs: 4 active-pool hits and 82 external exits. Their 82-key exit sets are identical. The other pair (3240, 4302) has an identical 82-key exit set; the two pairs intersect at receivers 76 and 77. Removing those two shared keys leaves 80 new columns for the 3264/4806 pair.

All 80 targets were generated from source 3264's actual forward outputs. For each target, all 36 formal inverse slots were independently reconstructed from the original R21 inverse-slot equations; each slot's complete directed source key was intersected against all 720 sealed zero-ordinary-root source keys. Exact inverse-slot arithmetic gave minimum raw `S_W=3271/20210`, attained by 8 columns. Tie-break: lexicographically first canonical JSON serialization of the normalized physical key.

Selected receiver physical-key SHA-256: `cad980879c2ff05860bfc26b906dfb2593224602ac349ceae0fc2a0c6b96297a`.

- Root: `3` (core vertex).
- Retained `C4`: `(o0,o1,o2,o3)`.
- Long `C14`, canonical rotation: `(o10,1,2,o6,o9,4,5,6,o4,11,o7,o8,10,o5)`.
- Matching: `{(0,8),(7,9)}`.
- Inverse slots: 36 formal; 22 endpoint-legal; 10 selected legal.
- Intersection with the full 720-key sealed source universe: exactly source IDs `3264` and `4806`; no other sealed source key matches any of the 36 slots.

## Exact column ledger

`H=91/215`, `S0=21/94`, `SK=9/47`, `SW=3271/20210`; exact identity `H+S0+SK+SW=1`.

Old fixed-point recovery ledger: `Delta=0`, old incoming recovery-edge count `0`.

Both matching source rows independently have `K=51/47`, `W=129/94`, `f_s=1/86`, four fully occupied `P_s` pools `{5,19,183,185}`, `rho_t=1` at each pool, actual source withdrawal `ell_s=2/43`, and 82 distinct external exits. Each contributes exactly `(2/43)/82=1/1763` to this receiver. The aggregate known R50 increment is therefore `2/1763`, not `4/1763`.

Source 3264:
`Q=(10,o5,o10,1,2,3,4,5,6,o4,11,o7,o8)`;
`M={(o6,o9),(0,8),(7,9)}`;
retained `C4=(o0,o1,o2,o3)`.
Its unique forward hit uses root position 5, matching index 0, borrowed pair `(o6,o9)`, endpoint order 0, directed output 0. The emitted directed C14 starts at `4` and is a rotation of the canonical physical cycle above.

Source 4806:
`Q=(10,o8,o7,11,o4,6,5,4,3,2,1,o10,o5)`;
`M={(o6,o9),(0,8),(7,9)}`;
retained `C4=(o0,o1,o2,o3)`.
Its unique forward hit uses root position 8, matching index 0, borrowed pair `(o6,o9)`, endpoint order 1, directed output 1. Its emitted directed C14 starts at `o6` and is a rotation of the same physical cycle.

Both complete forward operations were replayed: 86 outputs, 86 distinct physical keys, 4 active-pool hits, 82 distinct external exits, exactly one hit of the selected target per source. The full 36-slot table and directed forward witnesses are in `FIRST_TIGHT_RECEIVER_CHECKPOINT.json`.

After these two known source rows:
- selected-slot remainder: `3271/20210 - 2/1763 = 3097/19270 > 0`;
- component remainder: `1 - 91/215 - 2/1763 = 118/205 > 0`.

The source allocation is not duplicated: each source's `2/43` is spread uniformly over its same 82 distinct exits. Its 80 pair-exclusive columns plus the two shared receivers 76/77 account for exactly those 82 exits. The 76/77 loads from this pair remain part of the four-source shared-column totals already recorded upstream; they are not additional slack.

## R52 applicability and open capacity

- Short-C4 rule requires exactly two core endpoints in the target C4; this C4 has zero core endpoints. Not applicable.
- Long rule requires an ordinary target root and `e>=30`; this target root is core vertex 3 and its long even cycle has length 14. Not applicable.
- Therefore no R52 upper is certified for this column by either theorem. Do not replace this with an assumed zero. Unknown external operation families remain open.
- `3097/19270` is only the conditional selected-slot remainder after the two explicitly reconstructed source rows, not the final all-family column capacity.

Lean 4.36.0 was not run. The arbitrary-`n` conjecture remains open.
