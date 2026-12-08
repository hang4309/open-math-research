# Exact receiver accounting for shared ordinary-root C14 columns 76 and 77

Date: 2026-12-08
Scope: two exact physical receiver keys from the sealed backward-intersection receipt. This is a finite, target-specific inverse-slot audit, not a general R52 theorem.

## Pinned input

- GitHub Actions artifact: `16115884413`, `narayanan-r62-receiver-backward-intersection-cccf1e0855deb4a02c12edf1bb8efec7f54d4bc4`.
- ZIP SHA-256: `f9dfee220e76d00ead3331bff08c2f5c265d3853200d22e4647e32429d309b14`.
- Member `receiver-backward-intersection.json`: 16,880 bytes, SHA-256 `75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d`.
- The member records 720 sealed zero-root sources, receiver indices 76 and 77, 36 formal inverse slots and 14 selected legal slots per receiver, and the four-source intersection `{3240,3264,4302,4806}` at each receiver.

## Exact target geometry and shared load

Both target keys have root `o7`, C4+C14 even cycles, matching `{(0,8),(7,9)}`, 36 formal inverse slots, and 14 selected legal inverse slots. The C4 has zero core vertices. The C14 cycles are:

- receiver 76: `(o10,1,2,3,4,5,6,o4,11,o6,o9,o8,10,o5)`;
- receiver 77: `(o10,o5,10,o8,o9,o6,11,o4,6,5,4,3,2,1)`.

The recorded column values are identical: `H=4963/17028`, `S0=0`, `SK=33/94`, `SW=286093/800316`, old `Delta=0`. Four distinct sealed source rows contribute `4/1763` at each shared physical key, not `2/1763`; the latter is the two-source amount for an exclusive column. The remaining selected-slot budget is exactly `SW - 4/1763 = 271055/763092`. The component remainder `11467/16236` is a different, larger quantity and is not the external-flow allowance.

## Exhaustive classification of all 14 selected legal inverse slots

All 36 inverse slots were enumerated for each complete target key. The 14 selected legal slots split exactly into 8 C4 rows, 4 C14 zero-root rows, and 2 C14 borrowed-pair rows. The same class counts and exact metrics occur at both receivers:

| Class | Count | Q length | Exact row metrics | Positive R25 pool set | Ordinary-root candidate exits | Target hits | Increment to target |
|---|---:|---:|---|---:|---:|---:|---:|
| C4 inverse rows | 8 | 3 | `K=W=117/47`, `f=1/36`, `G_s=[0,1,2]` | 0 | 36 per row | 1 per row | 0, since `ell_upper=|P_s|f=0` |
| C14 zero-root rows | 4 | 13 | `K=51/47`, `W=129/94`, `f=1/86`, `G_s=[]` | 4 | 0 ordinary-root exits | 1 via the sealed R21-I row | `1/1763` per source |
| C14 borrowed-pair rows | 2 | 13 | `K=51/47`, `W=66/47`, `f=1/88`, `G_s=[10]` or `[3]` | 4 | 12 per row | 0 | 0 |

Slot identities:

- Both receivers: C4 block indices 0, 1, 2, 3, each in both directions. Each of these eight rows is endpoint-legal, selected, has three ordinary roots, replays to the target once, but has no positive R25 signature and therefore zero source loss and zero R52 increment.
- Receiver 76: C14 block indices 9 and 10, each in both directions, are the four zero-root rows. They are the sealed sources `{3240,3264,4302,4806}`. Each has `f=1/86`, source loss `2/43`, 82 original R21-I exits, and increment `1/1763` to this receiver.
- Receiver 76: C14 block index 13, pair `(o5,o10)`, both directions, is the two borrowed-pair rows. Their `G_s` positions are `[10]` and `[3]`; they have 12 R52 exits each but neither outputs receiver root `o7`.
- Receiver 77: C14 block indices 3 and 4, each in both directions, are the four zero-root rows, again the same four sealed sources and `1/1763` each.
- Receiver 77: C14 block index 0, pair `(o10,o5)`, both directions, is the two borrowed-pair rows. Their `G_s` positions are `[3]` and `[10]`; they have 12 R52 exits each but neither outputs receiver root `o7`.

Thus `14 = 8 + 4 + 2`. The eight C4 rows really do replay to the target and have 36 ordinary-root candidate exits each, but `P_s=0`, so their exact loss upper is zero. The two borrowed-pair rows have positive pool sets and ordinary exits, but their ordinary-root sets omit `o7`, so their target-hit count is zero. The four zero-root rows are exactly the four sealed sources and each contributes `1/1763`. The complete selected-slot contribution to each shared receiver is therefore `4/1763`; the other ten selected slots contribute zero.

## R52 long-source necessary-condition check

For a C14 receiver, the R52 long inverse construction has `Q_length=13`; all 14 adjacent physical blocks and both directions were enumerated. Of the 28 C14 slots, 24 satisfy the preliminary long-source structure (ordinary Q root, at least four core matching vertices, and nonempty `G_s`). A source can output the receiver only if `o7` itself is in `G_s`, i.e. position 0 of Q.

Exactly six of the 24 preliminary candidates have position 0 in `G_s`. All six are endpoint-legal but fail the R52 selection gate because `K_k` is either `42/47` or `45/47`, strictly below 1; all have `W_s=111/94`. The six rows are:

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

The other 18 preliminary long candidates do not have `o7` in `G_s`, so cannot output either target. There are two selected long candidates per receiver, but their `G_s` positions are `[10]` or `[3]`, never 0; they do not hit the receiver. Thus the R52-long target-hit count is exactly zero for both keys. This does not apply the `e>=30` lemma outside its domain: it is a direct finite inverse-slot exclusion.

The R52 short-C4 theorem also does not apply directly because the target C4 has zero core endpoints. The eight C4 rows above are instead disposed of by their exact empty positive-R25 pool set, not by pretending that the theorem's hypothesis holds.

## Scope and remaining capacity

For these two keys, all 14 selected legal inverse slots are accounted for: the four sealed R21-I sources contribute `4/1763`, and the ten non-720 selected slots contribute zero by the exact reasons above. The remaining `S_W` allowance after the known four-source increment is `271055/763092`, not `1-H` and not the component remainder `11467/16236`.

This is a finite, receiver-specific accounting of the 14 selected inverse slots. It does not prove a uniform bound for the other 80 columns, all external operation families outside this inverse construction, or the 16 local minimum-`S_W` columns. The 720-row `1440/43` unrecovered mass and the arbitrary-n theorem remain OPEN.

The computation was independently reproduced locally from the pinned receipt using the exact graph F-edge definition, 36-slot inverse construction, exact rational row metrics, R25 signature derivation, and R52 source gate. It was not run in GitHub Actions and is not Lean evidence.