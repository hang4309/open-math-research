# R62 one-column inverse audit — exact checkpoint

Base source: branch `narayanan-01-20261201`, input
`audit/narayanan01/round62/certificates/run34/m4c4_candidate_groups.json`,
whose expected raw SHA-256 is
`9e555081e5a5bb25b82f32f985b01ea1cd96d7aaa603cd902039147772d3de5d`.
The audit reads all 86 candidate groups and does not rerun the sealed four-high-group flow or the six-class Run-34 certificate.

## 1. Full physical key and de-duplication rule

A physical target is keyed by
`(root, directed C14 modulo cyclic rotation, complete residual matching)`.
Reversal is not quotiented. A selected allocation is keyed separately by
`(root,D)`. Therefore, for a fixed full target (t),

[
h_t=sum_{(v,D)in S(t)}h(v,D),
]

where (S(t)) is a set, not a multiset of candidate-array entries. For each directed old row (s), its affected target family is likewise a set (P_s) of full target keys, and

[
ho_t=\frac{\max(0,H_t+h_t-1)}{H_t},\qquad
\ell_s=f_s\sum_{t\in P_s}\rho_t.
]

The restoration to a receiving column (R) is
[
\Delta_R=\sum_{s:R\in A_s}\frac{\ell_s}{|A_s|}.
]
These definitions distinguish candidate support labels, actual physical targets, directed old rows, and actual exits.

## 2. Cross-group full-key collision (not a partial-key collision)

The checker reconstructs two actual source arrangements:
- group 0: (S=(0,6,7,8)), gaps ((0,1,0,8)), root (0), borrowed pair ((10,9));
- group 3: (S=(0,7,8,9)), gaps ((0,1,0,8)), root (0), borrowed pair ((10,6)).

Both produce the same full target key:
- root (0);
- directed C14, modulo rotation:
  `(6,o1.0,7,8,o3.0,o3.1,o3.2,o3.3,o3.4,o3.5,o3.6,o3.7,9,10)`;
- residual matching ({(1,2),(3,4),(5,11)}).

Both entries have the same selector support ((root,D)=(0,{1,2,3,4,5,11})), support (C7_{5x}), and (h=2/7). They are one allocation on this physical target, not (4/7). The borrowed pairs differ, so the source inverse slots remain distinct. The checker asserts the two full keys agree and the allocation is counted once.

## 3. One complete ordinary-root C14 receiving column

The selected receiver is generated from group 29,
(S=(2,5,6,11)), (M={01,9,10,34,78}), core order
((2,5,6,11)), gaps ((1,0,0,8)). Its full key is:
- root (o_{3,0});
- directed C14 modulo rotation:
  `(2,o0.0,5,6,11,10,9,o3.1,o3.2,o3.3,o3.4,o3.5,o3.6,o3.7)`;
- residual matching ({(0,1),(3,4),(7,8)}).

All 28 formal inverse slots (14 adjacent blocks × 2 orientations) are searched against all 86 group ((S,M)) keys. Six formal sources pass the original (K\ge1,W\ge1) gate: two each from groups 46, 30, and 29. Four fail the actual old-row exit condition and are not counted as withdrawals. Exactly two directed old rows from group 29 are actual legal sources for this receiver. This distinction is essential: a formal inverse reconstruction is not automatically an actual source-to-receiver incidence.

For each of the two actual directed rows:
- (r=22, J=7, D_I=134);
- (K=90/47, W=201/94, f_s=1/134);
- eight distinct pool targets after full-key de-duplication;
- (sum_{t\in P_s}\rho_t=26138516411004824/73592727115871565);
- actual complete row withdrawal
  [
  \ell_s=13069258205502412/4930712716763394855;
  ]
- 106 actual ordinary-root exits, so the contribution to this receiver is
  [
  \ell_s/106=6534629102751206/261327773988459927315.
  ]

Both directed rows restore into the same receiving column. Their combined restoration is
[
\Delta_R=13069258205502412/261327773988459927315.
]

The receiver's complete base load is
[
C_p=1/6,\quad L_t=154030007/700348320,\quad
H_t=270754727/700348320.
]
All 28 long inverse slots are legal and qualified. Thus
[
H_t+\Delta_R=
28176398175903610638131/72873116403639111159840<1,
]
with exact remaining capacity
[
44696718227735500521709/72873116403639111159840.
]

## 4. Evidence and limits

- `check_one_receiver_column.py` reconstructs the 28 inverse slots, checks the six formal (K,W)-qualified candidates, filters actual exits, computes both old rows' complete pool withdrawals, and computes the exact receiver load using rational arithmetic.
- `ReceiverColumn.lean` proves the slot count and the exact rational restoration, final-load, and positive-margin identities. It does not formalize the graph enumeration or the inverse-source filtering.
- The dedicated workflow runs only this small checker and Lean file. It does not invoke the sealed four-high-group flow or Run-34 six-class computation.

This is one exact receiving column plus one exact cross-group pool-key collision. It is not yet the global 86-group source-union/receiver-capacity theorem. The remaining obligation is to aggregate every full target key and every directed old row over all 86 groups, then reconcile all actual receiver columns, including the separate R52 §11 short-source receiver type. The arbitrary-(n) conjecture remains OPEN. No R63, main, CRIM, or Draft PR #5 changes.
