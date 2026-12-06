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

For a fixed positive target with singleton root and generated C14, R21's inverse reconstruction chooses one actual adjacent 2-vertex block of C14 (the borrowed matching pair) and one of two directed orientations. The inverse is determined by that block and orientation, so the C14 supplies 14×2=28 long inverse slots. The updated fixed-core checker now constructs each selected-pool target cycle, canonicalizes its directed orientation up to rotation, records the residual matching, and checks uniqueness of (target, borrowed block, orientation) across the enumerated rows. Run #34 passed same-SHA execution and byte comparison. Across the six classes, the checker accepted 4,543,536 selected-pool `(target, borrowed block, direction)` assignments with no duplicate. R21's analytic inverse identity says the actual target, even component, adjacent block and orientation uniquely reconstruct one old source direction. The finite table uses inherited R50/R54 selector/allocation data; it does not independently regenerate the global selector.

The eight R52 short slots are instead the four adjacent blocks × two orientations of the retained actual C4. They are disjoint from the 28 C14 slots because the positive target retains C4 and the I move creates a separate C14; R21's inverse identity records which actual even-cycle component is newly created. Thus an R62 C14 repair cannot reuse a C4 short slot. This proves structural non-reuse of the two slot families, not a claim that they have independent capacity.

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
