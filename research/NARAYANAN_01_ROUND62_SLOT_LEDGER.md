# R62 physical inverse slots, selector completeness, and the two receiver ledgers

Date: 2026-12-06 (UTC+8). This is an R62 mathematical checkpoint for the actual ordinary `{C4,C14}` profile. It does not reopen the six-class certificate and does not prove the arbitrary-`n` conjecture.

## 1. Exact R21 inverse-slot identity

Fix one complete physical target column
`t=(v; O_t; M_t; E_t)`: singleton root (v), its retained directed odd cycles (O_t), residual matching (M_t), and the actual directed even components (E_t). An inverse of an actual even component (R=(r_0,ldots,r_{ell-1})) chooses:

- one actual adjacent two-vertex block (B_i={r_i,r_{i+1}}), with indices modulo (ell);
- one of the two orientations (arepsilonin{+,-}) of the reconstructed old odd cycle.

The inverse matching is exactly (M_tcup{B_i}); its even cover is exactly (E_t\setminus{R}); its retained odd cycles are exactly (O_t). Removing (B_i) from (R) leaves one path on (ell-2) vertices. Joining its two endpoints through (v), in the selected orientation, reconstructs the old directed odd cycle of length (ell-1). The inverse is legal precisely when the two required root-to-path-endpoint edges are actual (F)-edges.

**Lemma 1 (physical-slot uniqueness).** For fixed (t), the map from an actual legal R21 inverse direction to
[
\sigma=(R,i,\varepsilon)
]
is injective.

*Proof.* If two inverse directions have the same ((R,i,arepsilon)), they have the same actual borrowed block (B_i), the same reconstructed directed odd cycle, the same matching (M_t\cup\{B_i\}), the same remaining even components, and the same retained odd cycles. They are therefore the same old directed source row. Reversal is not identified: it is the distinct (arepsilon) coordinate. Conversely, every actual inverse direction arises by choosing its consumed component, its actual adjacent block, and one of the two orientations. Thus actual inverses are in bijection with the legal subset of these slots. (square)

There are at most (2|R|) formal slots on (R). For the ordinary-root actual target whose positive even components contain separate (C4) and generated (C14), this gives eight C4 slots and 28 C14 slots. The component (R) is part of the slot key, so a C4 slot cannot be reused as a C14 slot; equivalently, the reconstructed old main odd cycles have lengths three and thirteen. This is structural non-reuse for that two-even-component target, not a claim that the two components have independent capacity. It does not prove the R52 §11 core-root short-pool case, whose target is C5 + residual M4 + generated C14 + satellites and contains no separate C4. The short-pool 8/28 nonintersection remains OPEN.

The checker `check_r62_slot_selector_ledger.py` builds the actual 43-vertex witness target, constructs all 8+28 formal inverse records, checks their reconstructed source keys are distinct, and verifies that the original (Q_{13}), (M=D\cup\{1,p_0\}) source is exactly the inverse at its actual (C14) block. Formal slots which fail the root-edge test are still recorded as formal slots; they contribute to (S_0), not to (H).

## 2. Selector and allocation completeness on the fixed twelve-core

The original R50+x graph has the 21-edge core (F)-graph on vertices (0,ldots,11). Direct induced-subgraph classification gives exactly:

- six core (C5) supports (T,U,V,W,X1,X2);
- five core (C7) supports (C7_{56},C7_{58},C7_{78},C7_{9t},C7_{5x});
- no core induced (C9) or (C11).

An ordinary vertex cannot lie on an induced core odd support of length at least five, since it is (F)-adjacent to every other vertex of the main block and creates a chord. The four satellites are each single-bridge (C5)s and are retained whole. The original fixed order places all twelve core vertices before all satellite vertices, so the original selector chooses the unique core support whenever one is present.

The allocation table used by the fixed-core certificate is the original one, not a new policy:

- On old R50 (C5) supports (T,U,W), the per-new-direction root weights are (1/2,1/2); on (V), they are (3/8,3/8,1/4).
- On the four old R50 (C7) supports, roots (1,2,3) each receive (1/3) per new direction.
- On every additional actual support, R51 uses the uniform (1/|U|) allocation on each new direction. Thus the new (C5) supports have aggregate (h=2/5) per root, and the new (C7) support has aggregate (h=2/7) per root.

Each per-direction root allocation sums to one. The aggregate pool demand (h_t) is twice the per-direction weight and is at most one. Within a fixed complete physical target, candidate entries with the same (root,D) are one support allocation and are deduplicated before summing h_t; this is an accounting identity, not an independent proof that the global selector is injective. The executable audit checks the induced-support list, each root-deletion matching, root allocation sums, and consistency of repeated (root,D) values. The R21 analytic inverse identity, not this key equality, supplies physical inverse-slot injectivity.

## 3. Complete affected-old-row loss formula

For an originally qualified old directed source row (s), retain its complete original (W_s) and define
[
f_s=\frac{\beta_s}{W_s}.
]
Let (P_s) be the set of all actual positive-demand physical R25 pool targets reached by this one row, with each physical target counted once. At each pool,
[
\rho_t=
\begin{cases}
\max(0,H_t+h_t-1)/H_t,&H_t>0,\\
0,&H_t=0.
\end{cases}
]
The one actual combined row loss is
[
\ell_s=f_s\sum_{t\in P_s}\rho_t.
]
The pool identity gives (0\le\rho_t\le h_t\le1). The row is restored once, uniformly over the complete legal ordinary-root exit set (A_s):
[
f'_{st}=f_{st}-\mathbf 1_{t\in P_s}\rho_t f_s
       +\mathbf 1_{t\in A_s}\frac{\ell_s}{|A_s|}.
]
This preserves the complete old row sum and entrywise nonnegativity. It does not split the loss by support name, pool label, or direction.

The already sealed six-class certificate enumerates all possible affected (Q_{13}) rows on this profile: (m=3) with core counts (c=6,7,8), and (m=4) with (c=4,5,6). The support geometry forces these cases: a selected (C5) deletion matching uses four core endpoints, a selected (C7) deletion matching uses six, the total core has twelve vertices, and no (C9/C11) support exists. The checker enumerates all cyclic core orders and all weak compositions of the ordinary gaps, checks the original (K\ge1) gate and complete (W\ge1), materializes every actual selected pool pattern, and counts every legal ordinary-root exit. Rows with no actual selected pool edge have (ell_s=0) and need no restoration.

Run #34's fixed-core output is not rerun here. Its six verified maxima are (1/2,2/3,1/5,1/9,1/12,1/12), with 266 rows and 1,193,252 valid arrangements. It reports 4,543,536 selected-pool target-slot assignments with no duplicate. The row-wise conservative bound is
[
\frac{\ell_s}{|A_s|}\le\frac23 f_s.
]
This is an upper bound on the actual combined loss; it is not a claim that any (ho_t) or (ell_s) is positive.

## 4. The two different core-root ledgers

Put
[
A=\Phi(\{C4,C14\})=\frac{4}{2\cdot3}+\frac{14}{2\cdot13}
 =\frac{47}{39},
\quad
w_4=\frac1{12A}=\frac{13}{188},
\quad
w_{14}=\frac1{4\cdot13 A}=\frac3{188}.
]
The raw masses are
[
B_4=8w_4=\frac{26}{47},\qquad
B_{14}=28w_{14}=\frac{21}{47},\qquad B_4+B_{14}=1.
]

### 4.1 Active pool target: core singleton, ordinary C4

This is the actual R62 pool target. Its root is core, but its retained C4 is all ordinary. All eight short inverse directions are legal and pass the original gate. Both matching sizes m=3 and m=4 occur in the six sealed classes. For either m,

[
K=W=\frac{m+4}{3A},\qquad f_{short}=\frac{w_4}{W}=\frac1{4(m+4)},\qquad C_{pool}=8f_{short}=\frac2{m+4}.
]

Thus the literal 43-vertex m=3 target has C_pool=2/7, while an m=4 target has C_pool=1/4. Neither is 2/9.

For the long component let b_t be the number of its fourteen adjacent blocks for which the core singleton can legally join the two path endpoints. Let Q_14(t) be the set of originally K>=1-qualified directions among the 2b_t legal directions, and put
[
L_t=\sum_{s\in Q_{14}(t)}\frac{w_{14}}{W_s}.
]
The exact complete old load and its R21 decomposition are
[
H_t=\frac2{m+4}+L_t,
]
[
S_0(t)=2(14-b_t)w_{14},\
S_K(t)=(2b_t-|Q_{14}(t)|)w_{14},\
S_W(t)=\left(\frac{26}{47}-\frac2{m+4}\right)
 +\sum_{s\in Q_{14}(t)}w_{14}\left(1-\frac1{W_s}\right).
]
The short normalization slack is 88/329 for m=3 and 57/188 for m=4. Direct expansion gives 1-H_t=S_0+S_K+S_W. The pool's actual final load is exactly (1-rho_t)H_t+h_t=min(1,H_t+h_t)<=1. No restoration enters an R25 pool.

### 4.2 Ordinary-root receiving column: ordinary C4

This is the R62 long-row restoration receiver. Its singleton root is ordinary, so every formal inverse block on both actual even components is structurally legal. All eight short inverses are all-ordinary triangles. For m=3,4,
[
K=W=\frac mA,\qquad f_{short}=\frac1{12m},\qquad C=\frac2{3m}.
]
Thus C=2/9 for m=3 and C=1/6 for m=4; the corresponding short slacks are 140/423 and 109/282.

The exact complete ledger for the long component is
[
L=\sum_{s\in Q_{14}}\frac{w_{14}}{W_s},\quad
S_0=0,\quad
S_K=(28-|Q_{14}|)w_{14},\quad
S_W=\left(\frac{26}{47}-\frac2{3m}\right)
 +\sum_{s\in Q_{14}}w_{14}\left(1-\frac1{W_s}\right),
]
and 1-H=S_0+S_K+S_W, with H=2/(3m)+L.

By Lemma 1, every long inverse direction contributing to this physical column occupies one distinct C14 slot. Combining this with the sealed row-wise bound gives the candidate inequality Delta_long<=2L/3. If the complete source-to-receiver incidence is closed for every old row, the resulting scalar is
[
H+\Delta_{long}\le\frac2{3m}+\frac53L
\le\frac2{3m}+\frac53\frac{21}{47}.
]
This is 409/423 for m=3 and 257/282 for m=4; m=3 is the worst case. Both remain conditional scalar bounds, not a completed source-union theorem. The remaining proof obligation is to materialize and reconcile actual H_t, rho_t, ell_s, and receiver incidences for every selected physical pool/exit identity, including R52 §11 short-source rows, rather than relying only on rho<=h and the conservative 2/3 cap.

### 4.3 Separate R52 §11 core-root short receiver

A core-root receiving C4 with one wholly-core adjacent block and two ordinary vertices is a third physical column type. R52 §11 identifies one such removable core block, at most two arriving old directions, a single S0_short=4w4 reserve, and Delta_short<=2c<=2w4, where c=1/[4(m+4)] for m=3,4. It retains every other qualified direction, including the complete long baseline. This is not the all-ordinary core-root pool in §4.1 and not the ordinary-root receiver in §4.2.

## 5. Executable audit and first remaining obligation

`audit/narayanan01/round62/check_r62_slot_selector_ledger.py` independently checks the core support list, the inherited R50/R51 allocation table, repeated (root,D) allocation consistency within fixed target contexts, the 43-vertex ordinary-root target's 8+28 formal slots, the distinct reconstructed source keys, and exact rational constants/ledger identities. The (root,D) check is deduplication consistency, not an independent selector-injectivity theorem; R21 supplies the analytic inverse injectivity. This ordinary-root target check does not settle the R52 §11 short-pool C5 receiver's 8/28 nonintersection. It consumes the sealed Run-34 fixed-core JSON by hash; it does not rerun the six finite classes.

The first substantive remaining obligation is now an exact source-to-pool/receiver incidence ledger: for each distinct physical pool target, aggregate all qualified long inverse weights into (L_t), compute (H_t) and the actual (ho_t), then aggregate the exact (ell_s) of each old row over its deduplicated (P_s), and finally push each restored contribution to its actual ordinary-root receiver slot. This must include all R52 §11 short-source rows and all R52 §12 ordinary-root long receivers in the same source-union accounting. Until that ledger is executed and checked, neither the (409/423) scalar nor the full R62 source union is promoted to a theorem.

The arbitrary-(n) Narayanan conjecture remains OPEN. No R63, main, CRIM, Draft PR #5, issue reply, or issue closure.


## Run #39 execution seal — 2026-12-06

The corrected independent audit ran successfully on exact source SHA `906dabcf74a2da15713e65f26e6940a97c254325`:

- Run [#39 / 47663391453](https://github.com/hang4309/open-math-research/actions/runs/47663391453), job `146125796008`: success.
- Artifact `15993299803`, 9,395 B.
- Deterministic selector/slot ledger JSON SHA256: `c1c426e161bd68fe87069b19ab13fc2809270830679a5c9777c64d322cde34c6`.
- The artifact was downloaded and independently parsed. Its witness JSON SHA256 remained `7aadae80ca5a930d22abd0ff148223e7d0a455f09b925181368d327ef4a335d2`; its fixed-core JSON SHA256 remained `1fab189c68f550000696a315452a544c617b25e57cc949ad326391e7770d612b`.
- The audit found exactly six induced core C5 supports and five induced core C7 supports, no C9/C11; 38 distinct (root, deletion-matching) selector keys; all per-direction allocation sums equal one and aggregate pool demands are at most one.
- The literal 43-vertex target produced 8 C4 and 28 C14 formal slots, 36 distinct reconstructed inverse-source keys, and a successful original C14 witness roundtrip.
- The six-class Run-34 certificate was read by its sealed SHA only; it was not rerun.

This seals selector-support classification, inherited root allocation, the general inverse-slot interpretation on the literal target, and the exact rational ledger identities. It does **not** compute per-pool numerical (L_t,H_t,\rho_t), per-row numerical (ell_s), or per-receiver numerical (Delta_t). Those exact actual-flow aggregates remain the next task. The (2/3) cap and (409/423) scalar retain their stated conservative/conditional status.


### Matching-size correction

The six sealed classes contain both m=3 and m=4. The 2/7 pool baseline and 2/9 ordinary-root baseline are m=3 values, not universal constants. The m=4 values are 1/4 and 1/6. The 409/423 scalar is the worst of the two conditional ordinary-root bounds; the m=4 bound is 257/282. The executable selector/slot audit checks both matching sizes' rational formulas, while its literal 43-vertex inverse witness is m=3.


## R62 exact 43-vertex four-target actual-flow checkpoint — 2026-12-07 (UTC+8)

The earlier one-target arithmetic is superseded: the actual support U/root 10 has **four distinct physical C14 targets**, from both attachment orders and both directed orientations. The two opposite old Q13 rows reach the same four targets but own opposite inverse slots in each target. Therefore each physical target has one inherited allocation \(h_t=1\), not \(h_t=2\), while each old directed row has four distinct targets in \(P_s\). Never collapse the four targets into one, and never count the two source rows as two pool allocations.

The executable checker now reconstructs all four targets, all 28 long inverse slots in each target (112 pool slots), and all six full ordinary-root receiver columns with their own 28 long inverse slots each (168 receiver slots), for **280 long-slot records**.

**Four pool targets:**
- Two targets: 8 endpoint-legal slots, 2 qualified slots, \(L_t=1/39\), \(H_t=85/273\), \(h_t=1\), \(\rho_t=1\), \(S_0=15/47\), \(S_K=9/94\), \(S_W=7025/25662\), post-withdrawal load \(1\).
- Two targets: 12 endpoint-legal slots, 6 qualified slots, \(L_t=4559/59163\), \(H_t=150239/414141\), \(h_t=1\), \(\rho_t=1\), \(S_0=12/47\), \(S_K=9/94\), \(S_W=11140135/38929254\), post-withdrawal load \(1\).
- Each target has two source-slot owners, one from each old direction, on distinct inverse slots. The pool load is exactly 1 after withdrawal; no target exceeds capacity.

**Old directed row and six receiving columns:**
- The source row has \(K=48/47\), complete \(W=117/94\), \(\beta=3/188\), and \(f_s=\beta/W=1/78\).
- Its four deduplicated physical pool targets all have \(\rho_t=1\), hence the cumulative actual withdrawal is \(\ell_s=4f_s=2/39\), not \(1/78\).
- It has six actual ordinary-root exits, so each directed old row restores \(1/117\) per exit. The two opposite old rows contribute to the same six full physical receiver columns, giving \(\Delta_t=2/117\) per column.
- Four receiver columns: \(L_t=121/1599\), \(H_t=1429/4797\), \(S_0=0\), \(S_K=33/94\), \(S_W=158291/450918\), final load \(1511/4797\).
- Two receiver columns: \(L_t=56/559\), \(H_t=1622/5031\), \(S_0=0\), \(S_K=15/47\), \(S_W=84758/236457\), final load \(1708/5031\).
- Maximum final receiver load \(1708/5031\), strict remaining margin \(3323/5031\).

The generating checker run 47678200758, job 146172824489, on SHA c59b71709574643efd4fc4138b8ef2b2f415dd9c, completed the four-target Python calculation and uploaded artifact 15999252380 (archive digest sha256:d702862f80f18a86e0f75fb4cd45b9752bd8de152d83831b7d501cc86de17686). Its byte comparison failed only because the repository still held the superseded one-target JSON. The exact 128,727-byte JSON has now been committed at audit/narayanan01/round62/certificates/run32/actual_pool_flow.json, SHA-256 0a38fff6b8246eb88e892ee632f49cd06b1b7dd1c85538b659fafa400aea1b33; the workflow's same-SHA gate performs byte-for-byte cmp and sha256sum -c against this file. The checkpoint commit itself triggers that verification.

**Scope boundary:** this closes the literal 43-vertex witness's four pool targets and six receiver columns only. It does not close the six-class source union. In particular, the fixed-core summary's m4_c4_all_core max_h_sum_per_row=4/3 is a sum over candidate root entries, not yet a physical-target h_t ledger. The next obligation is to group those candidates by the complete target key (root, directed C14, residual matching), sum target loads without merging distinct slots, and compute each target's L_t,H_t,h_t,rho_t plus the cumulative ell_s for each old directed row. Preserve any over-capacity witness exactly. Arbitrary-n conjecture remains OPEN. No R63, main, CRIM, Draft PR #5, issue reply, or issue closure.


## R62 targeted m4/c4 max-h-sum physical-target checkpoint — 2026-12-07 (UTC+8)

The fixed-core Run #34 summary reports a maximum candidate-root sum \(h_{\mathrm{sum}}=4/3\) in m4_c4_all_core. This targeted audit isolates one exact group attaining that value:
- \(S=(2,5,6,11)\), \(M=\{(0,1),(9,10),(3,4),(7,8)\}\).
- The two distinct candidates are C7_78 at root 2 with borrowed pair (9,10), and C7_9t at root 2 with borrowed pair (7,8), each carrying \(h=2/3\).
- The borrowed pairs differ, so the two candidate supports generate disjoint physical target keys. The sum 4/3 is across two targets, not one target. Each candidate generates four directed targets; total eight. Each target is reached by both old directions on opposite inverse slots, but its physical allocation remains \(h_t=2/3\), not \(4/3\).

For the concrete \(Q_{13}\) order (2,5,6,11) and gaps (1,0,0,8), the source row has \(K=90/47\), complete \(W=201/94\), \(\beta=3/188\), and \(f_s=1/134\). All eight physical pool targets have eight qualified short C4 slots, 12 endpoint-legal and qualified long slots out of 28, and positive \(\rho_t\):
- Two targets: \(L_t=11915/120466\), \(H_t=84063/240932\), \(\rho_t=11257/252189\).
- Two targets: \(L_t=12013/122543\), \(H_t=170595/490172\), \(\rho_t=21613/511785\).
- Four targets: \(L_t=364379/3674213\), \(H_t=5131729/14696852\), \(\rho_t=698335/15395187\).
All have \(C_p=1/4\), \(h_t=2/3\), \(S_0=12/47\), \(S_K=0\), and the complete \(S_W\) is recorded per target in the JSON.

The eight-target sum is \(\sum_t\rho_t=26138516411004824/73592727115871565\), so the actual old-row withdrawal is \(\ell_s=13069258205502412/4930712716763394855\). Each old direction has 106 physical ordinary-root exits. The reverse old row reaches the same 106 full receiver targets; each column receives the combined restoration \(\Delta_t=13069258205502412/261327773988459927315\). All 106 receiver columns have their own eight short and 28 long inverse slots recorded, and all remain strictly below one. The maximum final receiver load is \(24773607190864765793310769/59775185856701698138735980\), with margin \(35001578665836932345425211/59775185856701698138735980\); overloaded columns: zero.

This is **one arrangement** of one max-h-sum group, not the full m4/c4 class. It shows why the 4/3 candidate sum cannot be interpreted as one physical target's \(h_t\), but it does not yet close all groups, all arrangements/gap vectors, or the six-class source union.

Checker: audit/narayanan01/round62/check_r62_m4c4_max_hsum_profile.py.
Certificate: audit/narayanan01/round62/certificates/run33/m4c4_max_hsum_profile.json (1,698,158 bytes; SHA-256 d0e4775d751bb1dc0944e3cac1ac470d6a9caa40a86148ec67251bd42564f217).
Generating run 47679283280, job 146176303532, on source SHA 24f087164fd96a4e7bfe825c6a30b85db6914d0a; Python calculation and artifact upload succeeded. The checkpoint commit now requires same-SHA byte-for-byte cmp and SHA-256 verification for this JSON as well as the 43-point certificate.
Continue R62 with the remaining m4/c4 target groups and then the other five fixed-core classes. No R63.


## R62 selector/slot ledger repair and exact-SHA seal — 2026-12-07 (UTC+8)

The failed selector run at base SHA e46c63e4b3ce14a47b929a5451d273f82bedaca8 was a genuine source-code syntax error: line 275 contained a literal backslash+n between the expected_bound assignment and its assertion. The first minimal repair committed as e90b8d7a3d62b9a13b3868e97b5230c34b96adee; its new exact-SHA run then exposed a second genuine bug, NameError: column_bound is not defined at output line 363. The report now emits the m=3 and m=4 complete-column bounds separately, rather than inventing a single scalar. The final selector checker SHA is d2ea77524883b2f13454f7e7c37a651e3a582c9a at commit a9f876b64d2a9e7856a0f569791e8e69088a8698.

Run 47681754461, job 146184175532, completed successfully on that exact SHA. The six sealed Run-34 source/certificate hashes passed; the independent selector/R21 inverse-slot/ledger checker passed; Run #34's six classes were not rerun. It records 4,543,536 selected pool-slot assignments, with class row counts and conservative ratios:
- m3/c6: 10 rows, 1/2;
- m3/c7: 40 rows, 2/3;
- m3/c8: 16 rows, 1/5;
- m4/c4: 86 rows, 1/9;
- m4/c5: 95 rows, 1/12;
- m4/c6: 19 rows, 1/12.

The exact output is committed at audit/narayanan01/round62/certificates/run33/slot_selector_ledger.json, 4,626 bytes, SHA-256 0fcc64d5e527ad781e1b646ff9186cf98d674f226f116e6a68d5830990877c60. The workflow now regenerates it and requires same-SHA byte-for-byte cmp plus SHA-256 verification. The scalar bounds are recorded separately: m=3 gives 409/423 with margin 14/423; m=4 gives 257/282 with margin 25/282. Alpha=2/3 remains a conservative fixed-core loss/exit cap, not an actual loss ratio.

Correction to earlier R62 m4/c4 interpretation: R50's allocation table states root weights on EACH new direction and aggregate physical-pool demand separately. For C7 roots 1,2,3, each direction receives 1/3, so the physical aggregate is h_t=2/3. The fixed-core H7 table's 2/3 is the aggregate h_t, not an additional 2/3 to be charged once per old direction. The prior targeted max-h-sum script used h_t=2/3 per physical target; this is consistent with the R50 aggregate convention. Distinct candidate supports can sum to 4/3 at the row/candidate level while producing different complete physical target keys. The one targeted arrangement already checked eight distinct targets and 106 receiver columns, but this is not a coverage proof for all groups or arrangements.

The earlier single-target 43-point arithmetic remains superseded by the four-target 43-point certificate at certificates/run32/actual_pool_flow.json; do not reuse its one-target loss/restore values. The four-target exact-flow artifact and the m4/c4 first max-h-sum arrangement remain named-instance results, not a theorem.

Next R62 obligation: enumerate the remaining m4/c4 candidate groups and all actual Q13 order/gap arrangements, canonicalize every pool by (root, directed C14, residual matching), aggregate the R50 per-direction allocations into one physical h_t, and detect cross-support collisions before computing each complete pool H_t, rho_t, and each old row's deduplicated ell_s. For each arrangement, aggregate restoration into the same full physical ordinary-root receiver key and verify its original C4+C14 column ledger. Preserve any overloaded target or receiver as an explicit counterexample to the proposed allocation. Then extend the same method to the other five fixed-core classes. No R63.


## R62 complete m4/c4 candidate-group reconstruction — 2026-12-07 (UTC+8)

A targeted independent reconstruction of the entire m4/c4 fixed-core candidate-group layer is now executable. It rebuilds only the m4/c4 support/root/matching candidates from the frozen R50+x 12-core and exact C7 root table; it does not rerun Run #34's six-class arrangement enumeration.

Same-SHA Run 47682335102, job 146186042452, passed both the selector/slot ledger and this m4/c4 candidate-group reconstruction. It confirms exactly 86 candidate groups and 92 candidate-root entries, matching the sealed Run-34 m4_c4_all_core summary without rerunning that six-class checker. Candidate h-sum histogram:
- 47 groups at 2/3;
- 33 groups at 2/7;
- 2 groups at 20/21;
- 4 groups at 4/3.

All four 4/3 groups contain exactly two candidates with aggregate physical h_t=2/3 each, and their borrowed pairs and complete root-deletion matchings are distinct. They are:
1. S=(2,5,6,11), M={(0,1),(9,10),(3,4),(7,8)}: C7_78 with B=(9,10), and C7_9t with B=(7,8).
2. S=(2,6,7,11), M={(0,1),(9,10),(3,4),(5,8)}: C7_58 with B=(9,10), and C7_9t with B=(5,8).
3. S=(2,7,8,11), M={(0,1),(9,10),(3,4),(5,6)}: C7_56 with B=(9,10), and C7_9t with B=(5,6).
4. S=(2,9,10,11), M={(0,1),(3,4),(5,6),(7,8)}: C7_56 with B=(7,8), and C7_78 with B=(5,6).

For each group, the two candidates map to distinct physical root-deletion keys (root,D), so the 4/3 is a sum across two pools, not one overloaded pool. The candidate-level reconstruction verifies no duplicate (root,D) allocation inside any group and that support labels are not counted as separate copies when the physical root/deletion key is identical.

Certificate: audit/narayanan01/round62/certificates/run34/m4c4_candidate_groups.json, 60,676 bytes, SHA-256 9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d. The fixed-core workflow now regenerates this JSON and requires same-SHA cmp and SHA-256 verification.

**Boundary:** this closes the m4/c4 candidate group inventory and root/deletion physical-key deduplication only. It does not yet sweep all 1,320 order/gap arrangements per group, reconstruct the directed C14 pool targets, compute actual H_t/rho_t/ell_s, or aggregate complete receiver columns across old rows. Next enumerate the four 4/3 groups over every cyclic core order and weak composition of nine ordinary vertices, merge targets by (root,directed C14,residual matching), and compute the full pool/receiver flow. Then include lower-h groups and the other five fixed-core classes. No R63.


## R62 all-arrangement physical-target sweep for the four m4/c4 h=4/3 groups — 2026-12-07

The targeted sweep covers all four groups attaining candidate h-sum 4/3, with all six cyclic orders of the four core vertices and all 220 weak compositions of the nine ordinary vertices. All 5,280 possible configurations passed the original source-row K>=1 and complete W>=1 gates.

For each valid configuration, the checker generated the old Q13 row and its reversal separately, constructed every actual pool target from both attachment orders and both directions, and canonicalized the full physical target key (root, directed C14 up to rotation but not reversal, residual matching). The opposite old direction was required to reach the same physical target set, with inverse-slot directions {0,1}. Across all four groups and all configurations:
- 31,400 physical target occurrences;
- 31,400 unique target keys;
- zero cross-support collisions;
- zero targets reused by different Q13 arrangements.

Per group:
- S=(2,5,6,11), M={(0,1),(9,10),(3,4),(7,8)}: 1,320 valid arrangements, 7,600 target occurrences.
- S=(2,6,7,11), M={(0,1),(9,10),(3,4),(5,8)}: 1,320 valid arrangements, 8,880 target occurrences.
- S=(2,7,8,11), M={(0,1),(9,10),(3,4),(5,6)}: 1,320 valid arrangements, 8,040 target occurrences.
- S=(2,9,10,11), M={(0,1),(3,4),(5,6),(7,8)}: 1,320 valid arrangements, 6,880 target occurrences.

This is a complete target-key coverage/anti-collision sweep for the four high-h groups. It is not a global pool-load or receiver-capacity proof. Historical high-group flow runs #69–#75 completed successfully (including #71 run 47690643892 and #74 run 47708902141), but the workflow at that time advanced to the moving branch tip; those results are not evidence for the trigger SHA. The workflow has since been changed to require `git rev-parse HEAD == GITHUB_SHA`; its next run must be inspected before claiming exact-SHA validation. The flow checker computes target short/long inverse ledgers, H_t, h_t, rho_t, old-row ell_s and receiver columns only for the selected maximum-restoration arrangement of each of the four groups. It does not combine all four groups into one shared global source-union column.

The sweep also found 80 valid arrangements with no physical pool targets: 40 in group 0 and 40 in group 3. For these, the selected-target sum is empty and the checker sets `ell_s=0`. This proves only that this selected-pool withdrawal formula makes no withdrawal for those rows. It does **not** yet supply the missing full-source inequality/bookkeeping showing where their originally qualified `f_s>0` contributions remain in the complete permanent/source-union account. Treat those 80 rows as an OPEN obligation, not as a completed capacity argument.

Certificate: audit/narayanan01/round62/certificates/run34/m4c4_high_group_target_sweep.json, 4,248 bytes, SHA-256 4be165d16478a97a7a7e7b57aed88fa57c91f325e0fda7cd656ca0e4df0f734d. Generating run 47682844431, job 146187625501, completed successfully on source SHA 6a7a2c431bbdae12dd276c3498b5e72b5e734098. The fixed-core workflow now regenerates the JSON and requires same-SHA byte-for-byte cmp and SHA-256 verification.

No R63. Main, CRIM, Draft PR #5, and Claude issue #41 remain untouched.


## R62 Run-71 artifact custody checkpoint — 2026-12-07

The completed GitHub Actions run #71 is recorded as run `47690643892`, job `146212092665`, triggered by push head `f7cb5e6731f08ff7ad518fc030caa434b8d9aa25`. Its artifact record is artifact `16005950824`, archive digest `sha256:accf85e3691b97a4b86a35ae0370da6995f5cb439537243f55072d53ff14c62a`. The run/job and artifact metadata were independently re-read from GitHub. The user independently downloaded and inspected the archive and reports the complete `m4c4_high_group_flow.json` as 55,969,132 bytes, SHA-256 `cb7021913dd6c9eead717ba6067aac0102d52aac099e135cfdf8062d946ad917`, containing 5,280 configurations, 80 empty-pool arrangements, 31,400 pool records, and four worst-arrangement receiver audits. The largest of the four group maximum final receiver loads is group 4: (14590617991/32422790400).

**Provenance limitation:** the trigger head is not proof of the checkout SHA used by the job. The job has a step named “Advance to current research branch tip”; the actual runtime checkout SHA has not been recovered from a bounded log excerpt or embedded artifact metadata. Do not label `f7cb5e6` or the current handoff HEAD as the executed source SHA. The complete JSON is presently an inspected workflow artifact, not a committed same-SHA regenerated certificate. This entry is a custody/summary record only; it does not claim byte-for-byte regeneration or CI verification of that JSON.

The artifact's mathematical scope is exactly the four m4/c4 candidate groups with candidate h-sum 4/3, all 5,280 arrangements, per-target short/long ledgers and rho, old-row withdrawal within each arrangement, and full receiver-column audits for the selected worst-final-load arrangement of each group. It is not the remaining 82 m4/c4 groups, not all six fixed-core classes, and not cross-group/cross-class source-union aggregation. The 31,400 unique target keys and zero collisions are not a global shared-column theorem. The 80 empty-pool cases have no per-target H_t/h_t/rho_t; only the empty sum and selected-allocation withdrawal are zero.

Next: preserve the full artifact with a reproducible exact-checkout manifest and same-SHA regeneration/cmp; then aggregate the remaining 82 m4/c4 groups by complete physical pool and receiver keys, including every old directed source row and actual loss/restoration. Do not infer global capacity from four separate maxima. No R63.


## R62 cross-group partial-key collision audit — 2026-12-07

A direct reconstruction from the committed Run-34 candidate-group JSON (`m4c4_candidate_groups.json`, 86 groups, 92 physical-root/deletion entries) groups all entries by the *partial* key `(root,D)`. The 92 entries collapse to only 19 partial keys. Their multiplicity histogram is: six keys occur in 4 candidate groups, ten in 5 groups, and three in 6 groups. Support-entry totals are C7_5x:35, C7_9t:18, C7_78:15, C7_58:12, C7_56:12.

This is an explicit reason not to aggregate across different full-target contexts by `(root,D)` or by candidate-group maxima. First group by the complete physical key T=(root, directed C14 modulo cyclic rotation, residual matching), keeping reversal distinct. Only *within a fixed T* deduplicate repeated support allocations by `(root,D)`; across different T, the same partial key may represent distinct physical pool allocations. The 19 partial-key repetitions are **not** asserted to be 19 complete physical-target collisions. They are only an index for the full-key join. Summing h_t over partial-key repetitions before grouping by T is invalid and can overcount one physical allocation many times.

The next executable audit must join all 92 candidate entries against every valid Q13 order/gap arrangement, generate the full physical key `(root, directed C14, residual matching)`, and then merge all original source rows and both orientations before calculating H_t, h_t, rho_t, deduplicated ell_s, and complete receiver-column restoration. Keep the four high-group artifact as a separately scoped result; do not combine its maxima with the remaining 82 groups as if they were one column proof.
