# Exact R52 long-source exclusion at shared receivers 76 and 77

Date: 2026-12-08  
Scope: the two complete physical receiver keys in the sealed backward-intersection receipt; this is a finite, target-specific exclusion, not the general R52 theorem.

## Pinned input

- GitHub Actions artifact: `16115884413`, `narayanan-r62-receiver-backward-intersection-cccf1e0855deb4a02c12edf1bb8efec7f54d4bc4`.
- ZIP SHA-256: `f9dfee220e76d00ead3331bff08c2f5c265d3853200d22e4647e32429d309b14`.
- Member `receiver-backward-intersection.json`: 16,880 bytes, SHA-256 `75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d`.
- The member records exactly 720 sealed zero-root sources, receiver indices 76 and 77, 36 formal inverse slots and 14 selected legal slots per receiver, and the four-source intersection `{3240,3264,4302,4806}` at each receiver.

## Exact target geometry and already-known load

Both target keys have root `o7`, one ordinary C4, one directed C14, and matching `{(0,8),(7,9)}). The C4 contains zero core vertices. The C14 cycles, as stored in the pinned receipt, are:

- receiver 76: `(o10,1,2,3,4,5,6,o4,11,o6,o9,o8,10,o5)`;
- receiver 77: `(o10,o5,10,o8,o9,o6,11,o4,6,5,4,3,2,1)`.

The recorded column values are identical:
`H=4963/17028`, `S0=0`, `SK=33/94`, `SW=286093/800316`, old `Delta=0`.
The four distinct sealed source rows contribute `4/1763) at each shared physical key, not `2/1763). The latter is the two-source amount for an exclusive column. Subtracting the four-source amount gives the exact remaining selected-slot budget
`SW - 4/1763 = 271055/763092`.
The component remainder `11467/16236` is a different, larger quantity and is not the external-flow allowance.

## Exhaustive R52 long inverse-slot exclusion

For a C14 receiver, the R52 long inverse construction has `Q_length=13`; all 14 adjacent physical blocks and both directions were enumerated. The C4 slots have the wrong Q length and are not R52 long candidates.

The R52 long source gate is: ordinary Q-root, at least four core vertices in the source matching, at least one ordinary root in `G_s), endpoint-legal, and selected with `K_k >= 1` and `W_s >= 1`. An operation can reach this receiver only if the receiver root `o7` itself is in `G_s), which is position 0 of Q because the inverse Q is rooted at the target root.

Independent exact enumeration of the 28 C14 inverse slots gives 24 structurally admissible candidates. Exactly six of those have position 0 in `G_s`; all six are endpoint-legal but fail the selection gate because `K_k < 1`. Their exact values are:

| Receiver | C14 block index | Physical block | Direction | `G_s` positions | `K_k` | `W_s` |
|---|---:|---|---:|---|---:|---:|
| 76 | 8 | `(11,o6)` | 0 | `[0,1]` | `45/47` | `111/94` |
| 76 | 8 | `(11,o6)` | 1 | `[0,12]` | `45/47` | `111/94` |
| 76 | 11 | `(o8,10)` | 0 | `[0,1,12]` | `42/47` | `111/94` |
| 76 | 11 | `(o8,10)` | 1 | `[0,1,12]` | `42/47` | `111/94` |
| 76 | 12 | `(10,o5)` | 0 | `[0,11,12]` | `42/47` | `111/94` |
| 76 | 12 | `(10,o5)` | 1 | `[0,1,2]` | `42/47` | `111/94` |
| 77 | 1 | `(o5,10)` | 0 | `[0,1,2]` | `42/47` | `111/94` |
| 77 | 1 | `(o5,10)` | 1 | `[0,11,12]` | `42/47` | `111/94` |
| 77 | 2 | `(10,o8)` | 0 | `[0,1,12]` | `42/47` | `111/94` |
| 77 | 2 | `(10,o8)` | 1 | `[0,1,12]` | `42/47` | `111/94` |
| 77 | 5 | `(o6,11)` | 0 | `[0,12]` | `45/47` | `111/94` |
| 77 | 5 | `(o6,11)` | 1 | `[0,1]` | `45/47` | `111/94` |

Thus none of the six inverse sources capable of having `o7` as an R52 output root is selected. The other 18 structurally admissible candidates do not have `o7` in `G_s`, so cannot output either target. There are two selected long candidates per receiver, but their `G_s` positions are respectively `[10]` or `[3]`, never 0; they do not hit the receiver. Consequently the exact R52-long target-hit count is zero for both keys.

This conclusion is not obtained by applying the `e>=30` lemma outside its domain. It is a direct enumeration of all 36 inverse slots, with exact rational K/W gates and the target-root-in-`G_s` necessary condition. The R52 short-C4 condition is also absent: the target C4 has zero core endpoints, whereas that short-source intersection requires two. Hence the R52 short and long families contribute zero to these two receiver keys by separate, explicit exclusions.

## Scope and remaining capacity

For these two keys, the R52-family upper is therefore exactly zero by the finite exclusion above, while the known shared R50 increment remains `4/1763`. The remaining `S_W) allowance for every still-unclassified external family is `271055/763092`, not the component remainder `11467/16236`. This is a per-key statement only; it does not bound all external operation families on the other 80 columns or the 16 local minimum-`S_W` columns.

The computation was independently reproduced locally from the pinned receipt using the exact graph F-edge definition, 36-slot inverse construction, exact rational row metrics, and R52 source gate. It was not run in GitHub Actions and is not Lean evidence. The 720-row `1440/43` unrecovered mass, global external mapping, and arbitrary-n theorem remain OPEN.
