# R62 checkpoint: corrected actual 43-vertex {C4,C14} source

Date: 2026-12-06 (UTC+8). This is a corrected executable checkpoint, not a seal of R62 and not a proof of the arbitrary-n conjecture.

## Fixed target

For every n >= 1 and every simple undirected graph G with symmetric 0/1 weights,
`per(I+Adj(G)) >= H(G)`, where H sums directed Hamilton vertex permutations, counts reversals separately, imposes no closing-edge condition, and F is the complement graph. The arbitrary-n conjecture remains OPEN.

## Literal source and three actual decompositions

Take core order
`Q_core=(0,8,3,x,7,2,10)`, with x=11, and gaps
`(0,1,1,1,1,1,1)`. Thus Q has length 13, with six ordinary vertices, and its only zero-gap core adjacency is 0--8, an actual F-edge.

Take
`M={{4,9},{5,6},{1,p0}}`,
where p0 is ordinary. Q's seven core vertices and the five core endpoints of M partition all twelve core vertices:
`{0,2,3,7,8,10,11} union {4,9,5,6,1} = {0,...,11}`.

**The source retains an ordinary C4 only. The C14 is not an additional retained component:** it is created by deleting root 10 from Q13 and borrowing B={1,p0}. The same 43-vertex set admits these actual decompositions:
- source: Q13 + M6 + retained C4 + four satellite C5s = 13+6+4+20=43;
- I-target: singleton + residual M4 + generated C14 + retained C4 + satellites = 1+4+14+4+20=43;
- short-pool target: C5 + residual M4 + generated C14 + satellites = 5+4+14+20=43.

Hence n=43 = 12 core + 20 satellite + 11 ordinary (six in Q, one in M, four in C4). The earlier n=57 construction incorrectly added a retained C14 and is withdrawn.

## Exact row arithmetic and selected root

Directly from the literal 21-edge core F graph and Q/M:
`r=23, J=7, D_I=78`, and
[
K=\frac{3(3\cdot13-23)}{47}=\frac{48}{47},\qquad
W=\frac{78}{4\cdot13}\frac{39}{47}=\frac{117}{94}.
]
Thus original K>=1 and complete W>=1 hold. With `beta=3/188`,
[
f=\frac{\beta}{W}=\frac1{78}.
]

For selected root 10, the deletion matching is `D={{4,9},{5,6}}`, and borrowed pair `B={1,p0}`. The checker recomputes root incidences from the actual F graph: d_D=2 and d_B=1. Both borrowed-pair attachment patterns and both source orientations are legal. The three actual ordinary paths are:
- `7-p0-1-2`;
- `2-1-p0-10`;
- `10-p0-1-0`.

Each has two directed orientations, hence six directed physical exits. The length-one I-splice does not require the old pair endpoints themselves to be F-adjacent; the zero-gap 0--8 edge is still checked.

## Loss classification: cap only

The graph checker does not reconstruct the inherited source allocation H/h, the pool occupancy rho, or the complete old-row withdrawal count. Therefore it does **not** claim actual positive loss. It records 4f only as a conservative cap for this selected pool's four potential directed outputs (each old occupation is at most f); it is not a complete old-row loss cap. Divided over six exits this selected-pool cap is
[
\frac{4f}{6}=\frac{2f}{3}=\frac1{117}.
]
This ratio is a loss-cap-per-exit bound, not a lower bound on actual loss divided by rho. Any actual-positive-loss claim must be independently derived from the complete original H/h/rho and direction ledger.

## Fixed-core gap checker

The previous checker used `product(range(3), repeat=c)`, omitting every gap length >=3. In particular, m=4,c=4,total gap 9 had no generated vectors, so its effective row count was zero. The repaired checker enumerates all weak compositions of the prescribed total. For each gap g>=2 it enumerates all g ordinary singleton roots and both matching-pair attachments and both directions. For each root and pair, the count-only rule tests both actual neighbor incidences, adding 2 for each legal orientation; an ordinary neighbor is automatically F-adjacent, while a core neighbor is checked against the literal core F graph. The physical key generator materializes exactly these same legal cases and asserts exact count agreement and uniqueness. No blanket 4*m*g estimate is used. The six requested classes are unchanged:
- m=3: c=6 all-core, c=7 mixed, c=8 ordinary;
- m=4: c=4 all-core, c=5 mixed, c=6 ordinary.

All assertions remain. Run #31 executed the all-gap checker successfully and generated the six-class JSON. The unmodified JSON was committed under `audit/narayanan01/round62/certificates/run31/`; Run #34 regenerated both outputs and passed same-SHA byte comparison on commit `1afe682acbe1f7ce3f84e12149d783cc17d1a756`. Artifact #34 is `15991663324`.

## R21 long-slot identity and R52 short-slot separation

For a fixed positive target with singleton root and generated directed C14, R21's inverse reconstruction chooses one actual adjacent 2-vertex block of C14 (the borrowed matching pair) and one of two directed orientations. Thus C14 has 14×2=28 formal long inverse slots. The finite checker records the directed C14 modulo rotation, residual matching, borrowed block and orientation. Its global `(target,block,orientation)` no-duplicate check is **not an independent physical-slot injectivity test**: by construction these fields reconstruct the source Q and matching M. The proof of injectivity is R21's analytic inverse identity, not the 4,543,536-row no-duplicate count. The finite table uses inherited R50/R54 selector/allocation data; it does not independently regenerate the global selector.

For an ordinary-root receiver whose positive target retains the actual C4 and separately creates C14, the component tag in R21 distinguishes the eight C4 slots (four adjacent blocks × two orientations) from the 28 C14 slots. This is the ordinary-target argument only. It does **not** apply to the R52 §11 core-root short-pool target: that target is C5 + residual M4 + generated C14 + satellites, and the C4 has been merged into the C5. A separate proof that its eight short-source slots cannot collide with the 28 C14 slots has not been established here. Therefore the 8/28 nonintersection claim for the short-pool target is **OPEN**; no short-slot disjointness or independent-capacity conclusion is claimed for that type.

## Exact all-class one-column receiver audit — Run 47734694279

The downloaded and independently inspected Run-12 artifact is tied to the actual checkout SHA `d8c1e3d3bde6a2939b1a9d2f9612b34a65803c33`. Its `receiver_column.json` is 172,097 bytes, SHA-256 `96f1eb5b2d994bfbd4e6d2d11c042a925c51c35c7415fbda18e45c7aa905b3c6`. The artifact archive is ID `16023551895`, 5,496 bytes, archive SHA-256 `1f2b7ef3868810e5566ac2d97207e1ce5dc88e390d8a79ee0902e2116665025c`.

For the fixed receiver key specified above, the all-class inverse audit reports:
- 28/28 formal inverse slots pass the original K and complete W gates;
- 24 of the 28 slots have an actual directed exit into this receiver;
- 18 actual selected directed old source rows enter it: m4/c4 = 2, m4/c5 = 4, m4/c6 = 12;
- 40 distinct full pool-target keys occur across the 80 row-target incidences (the per-row target sets are deduplicated before calculating each row's withdrawal);
- the row restoration denominators are the complete actual exit counts: c4 rows 106 each, c5 rows 96 or 94, c6 rows 86.

Exact old-row withdrawal and this-column contribution:
- two c4 rows: each ell = `13069258205502412/4930712716763394855`, each contribution = `6534629102751206/261327773988459927315`;
- two c5 rows at block 1: each ell = `727760323/600330174507`, 96 exits, contribution = `727760323/57631696752672`;
- two c5 rows at block 6: each ell = `217065354122/158035160834367`, 94 exits, contribution = `108532677061/7427652559215249`;
- twelve c6 rows: each ell = `4717/4277664`, 86 exits, contribution = `4717/367879104`.

The receiver baseline is (C_p=1/6), (L_t=154030007/700348320), (H_t=270754727/700348320). All 14 long blocks are legal and all 28 directed long slots pass the original K/W gates. The combined restoration is
[
\frac{31545500083852666498689307769478809410102855441}
{122100779418518558210810883413064813622458807796620}.
]
The exact final receiver load is
[
\frac{377885747319967835969525410167689235289099359011009}
{976806235348148465686487067304518508979670462372960}
\approx 0.38685845119045914<1,
]
with remaining capacity
[
\frac{598920488028180629716961657136829273690571103361951}
{976806235348148465686487067304518508979670462372960}.
]

This is a finite, exact result for this one fixed receiver and the pinned R50/R51 12-core selector classes. It is not a global receiver-family theorem, and the finite selector table does not itself prove arbitrary-n selector completeness.

The one-column checker preserves directed C14 modulo rotation but not reversal. This is mathematically intentional: a directed Hamilton cycle is a vertex permutation in the permanent expansion; reversing a 14-cycle changes the successor map and gives a distinct permutation term. The two directions therefore have separate directed pool-capacity terms. The checker now also computes an undirected equivalence class for diagnostic comparison and asserts that a cycle and its reversal have distinct directed keys but the same undirected class. The directed key, not the undirected class, is the physical capacity key.

## Conditional shared-column ledger, not a theorem

For e=14, the inherited R52 ordinary receiver ledger has
[
B_{short}=\frac{26}{47},\quad B_{long}=\frac{21}{47},\quad
B_{short}+B_{long}=1.
]
The unchanged eight all-ordinary short inverse directions contribute C=2/9, leaving short residual 140/423. The long baseline is L<=21/47. If all six classes establish alpha<=2/3, all exits inject into distinct actual physical slots, R21 same-C14 borrow/old-direction uniqueness holds, and R52 short-slot spend is reconciled in the same complete physical column, then
[
C+(1+\alpha)L\le\frac29+\frac53\frac{21}{47}
=\frac{409}{423}<1.
]
The scalar margin at alpha=2/3 is 14/423. This is conditional arithmetic only. The strict scalar threshold is alpha<20/27; therefore a ratio slightly above 2/3 would invalidate the stronger finite claim alpha<=2/3 but would not by itself invalidate the scalar inequality unless it reached 20/27. The finite checker proves the six enumerated loss-cap classes and selected-pool slot uniqueness; it does not independently regenerate the global selector or the entire source-union flow.

## Evidence status and next obligations

Analytic inherited material: R20/R21 source-direction and inverse accounting; R52 §§10–12 short/long receiver and shared-column ledger. R21 gives at most 2|R| inverse identities per actual even circle R: choose the actual adjacent 2-vertex block and one of two directions. Thus C4 contributes 8 slots and C14 contributes 28; the component tag makes the two slot families disjoint. R52 §11's core-root short-source repairs enter core-root C4 receivers containing the borrowed core pair and two ordinary vertices, using one four-missing-slot reserve. R52 §12's ordinary-root receiver is the one with C=2/9 unchanged short load and the shared C4/C14 column. Do not transplant C=2/9 into a core-root pool target.

Finite computation: `audit/narayanan01/round62/check_r62_c4_c14_witness.py` and `check_r62_fixed_core.py`. The witness JSON SHA256 is `7aadae80ca5a930d22abd0ff148223e7d0a455f09b925181368d327ef4a335d2`; the fixed-core JSON SHA256 is `1fab189c68f550000696a315452a544c617b25e57cc949ad326391e7770d612b`. Both are committed under `audit/narayanan01/round62/certificates/run31/` and were byte-compared on the same SHA by Run #34. The six classes contain 266 rows and 1,193,252 valid arrangements in total; all classes have positive counts. Their maxima are respectively 1/2, 2/3, 1/5, 1/9, 1/12, 1/12. All weak compositions are enumerated; m4/c4 has 86 rows, 49,824 valid arrangements, and gap lengths 0–9. The largest conservative loss-cap/exit ratio is 2/3. The finite checker uses inherited R50/R54 allocation tables and does not compute actual rho or claim actual positive loss.

Still required:
1. Independently audit the inherited global selector/allocation and ensure every original K>=1 direction and complete W is represented in the full source-union ledger.
2. Reconcile all pool withdrawals, core-root short repairs, ordinary-root long repairs, and every actual receiving column in one complete source-union account; keep selected-pool finite slot validation distinct from global source-flow reconstruction.
3. Preserve the distinction between analytic R21/R52 arguments, finite fixed-core computation, and conditional scalar arithmetic.


No Lean theorem, arbitrary-n theorem, or completed full source-union column proof is claimed here. The finite six-class conservative loss-cap bound and selected-pool physical-slot uniqueness are verified only within the stated fixed-core domain. No R63, main, CRIM, Draft PR #5, issue reply, or issue closure.


## Run #31 / Run #34 evidence seal and audit clarifications — 2026-12-06

- Run #31: [47653588749](https://github.com/hang4309/open-math-research/actions/runs/47653588749), job `146094855031`, source SHA `10701d8df34ad069f2fd8a6394bdbe878c5dd9a8`. Both isolated checker executions succeeded. Artifact `15989158713` was 7,500 B and its two JSON hashes match the values above.
- Canonical JSON commit: `2460db95d460adc34ab9c605976fc1eb71ca7bf4`. Run #33's first same-SHA attempt stopped before `cmp` because `py_compile` left untracked `__pycache__`; the JSON files themselves were already committed unchanged. This was an execution hygiene failure, not a JSON mismatch.
- Run #34: [47659074201](https://github.com/hang4309/open-math-research/actions/runs/47659074201), job `146112196794`, exact compare SHA `1afe682acbe1f7ce3f84e12149d783cc17d1a756`. Both checkers executed again, both expected SHA256 checks passed, both `cmp` operations passed, the `__pycache__` cleanup and clean-worktree assertion passed, and Artifact `15991663324` (15,450 B) uploaded successfully.
- The exact 43-vertex witness remains a conservative selected-pool cap only: `4f/6=1/117` is not an actual positive-loss or `rho` calculation. The fixed-core JSON likewise reports only conservative caps.
- Scalar clarification: `2/3` is the maximum of the six finite classes, but the shared scalar only requires `alpha<20/27`. At `alpha=2/3`, the scalar has positive margin `14/423`; do not describe that scalar as zero-slack.
- Receiver-type clarification: the core-root short-source repair of R52 §11 and the ordinary-root shared C4/C14 receiver of R52 §12 are different column types. The short baseline `C=2/9` belongs to the ordinary-root receiver only.


## 2026-12-06 continuation: exact physical inverse slots and selector audit

See the separate mathematical checkpoint [NARAYANAN_01_ROUND62_SLOT_LEDGER.md](NARAYANAN_01_ROUND62_SLOT_LEDGER.md). It proves the R21 inverse-slot injection for a fixed physical target and records the actual C4/C14 slot families as 8 and 28, with component tags preventing cross-circle reuse. It also fixes the short baselines by physical column type:
- core-root active pool, all-ordinary C4: (C_{pool}=2/7);
- ordinary-root receiving column, all-ordinary C4: (C_{receiver}=2/9);
- R52 §11 core-root short receiver with a wholly-core adjacent block: one shared (4w_4) missing-slot reserve, with (Delta\le2w_4).

The independent executable audit is `audit/narayanan01/round62/check_r62_slot_selector_ledger.py`. It checks the exact 12-core induced C5/C7 list, absence of C9/C11, R50/R51 root-allocation sums, support uniqueness from (root, deletion matching), the literal 43-vertex target's 8+28 inverse slots, and exact rational column identities. It reads the sealed Run-34 fixed-core JSON by SHA and does not rerun the six finite classes.

Execution history: Run #37 (`47663025259`) failed at the original-witness roundtrip assertion because the first implementation mishandled cyclic path extraction for blocks crossing the chosen rotation cut. The cyclic indexing was corrected in commit `906dabcf74a2da15713e65f26e6940a97c254325`. Run #39 (`47663391453`) is the validation attempt for that corrected code; read its final status before claiming the audit passes.

The first remaining obligation is exact pool occupancy, not another finite cap: for each distinct physical pool target, sum every originally qualified long inverse (L_t=\sum w_{14}/W_s), obtain (H_t=2/7+L_t) and the actual (ho_t), then compute each deduplicated old-row loss (ell_s=\sum_{t\in P_s}\rho_t f_s) and its exact ordinary-root receiver increments. The (2/3) bound remains conservative only; the (409/423) scalar remains conditional. The complete source-union theorem is not claimed.

