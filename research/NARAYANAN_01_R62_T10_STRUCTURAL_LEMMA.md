# R62: finite T10 connected-component structural lemma

Date: 2026-12-07. This note concerns only the finite 43-vertex R62 graph and the connected R21/R25 pool/source component reached from the 16 T10 seed pools. It is not a theorem about every original R25 source on the graph, and it is not an arbitrary-n proof.

## 1. Source-family normal form observed in the closed component

For each of the 5,760 qualified directed old rows in the closed component, the complete source has:
- operated odd cycle Q of length 3 or 13;
- canonical rotation with root 10 first;
- matching M = {(0,8),(7,9),p}, where p is a pair of ordinary vertices;
- exactly one retained even cycle, of length 14 when |Q|=3 and length 4 when |Q|=13;
- the two cyclic neighbours of root 10 lie in O union {6,11}, with at least one ordinary vertex.

The exact distributions are:
- 2,880 rows with |Q|=3 and retained C14;
- 2,880 rows with |Q|=13 and retained C4;
- 5,760 rows with three matching pairs;
- the ordinary pair p is one of six pairs from {o0,o1,o2,o3} in the Q3 class, or one of ten pairs from {o5,o6,o7,o8,o9} in the Q13 class.

The graph has F-edges from every ordinary vertex to every core vertex and between ordinary vertices. In particular, both Q-neighbours of root 10 are F-adjacent to both endpoints of p.

## 2. Selector signature lemma

The original R25 selector in this finite profile has six selected core C5 supports:
T=(0,8,7,9,10), U=(4,5,6,10,9), V=(5,6,10,9,7), W=(6,8,7,9,10), X1=(4,5,11,10,9), X2=(5,7,9,10,11).
Their root/deletion-matching table has 19 distinct signatures. The four original selected C7 supports are also part of the R49 selector, but a source here has three matching pairs and one I operation borrows one pair, leaving two; a C7 target requires three residual matching pairs and is therefore impossible for this source class.

For M={(0,8),(7,9),p}:
- deleting p leaves D={(0,8),(7,9)}, which is a selected signature only at root 10, where it is exactly T10;
- deleting (0,8) or (7,9) leaves p among the two residual pairs, so the residual signature contains ordinary endpoints and cannot equal any of the 19 all-core C5 signatures;
- at every other root in Q, D={(0,8),(7,9)} is not a selected root/deletion signature.

Thus each source in this component has exactly one selected root/deletion incidence: root 10, borrow p, retained matching {(0,8),(7,9)}, selected support T.

This is a restricted source-family lemma. It does not assert that every possible original R25 source on the graph has this matching normal form.

## 3. Exactly four physical T10 pool outputs per source

Let x,y be the two cyclic neighbours of root 10 and p={a,b}. Since x,y each see both a,b in F, both cross-connection patterns are legal:
- x-a and b-y;
- x-b and a-y.

Each resulting even cycle has two directed orientations, and reversal is kept distinct under the R21 convention. The four outputs have distinct complete physical keys. They retain the same old even skeleton and matching {(0,8),(7,9)} and have singleton root 10 and all four satellite C5s. Therefore the complete positive-pool target set P_s has exactly four keys, all T10.

Because every one of the four physical T10 pools has rho_t=1 in this component, the source withdrawal is ell_s=4 f_s. The row balance is one loss per actual directed source row, not four independent row balances.

## 4. The finite connected incidence component

The 1,440 pool keys factor as:
- six directed C4s on {o0,o1,o2,o3}, each paired with every C14 in the component;
- 240 distinct directed C14 tours on {o4,...,o10,1,2,3,4,5,6,11}, each paired with all six C4s.

Every pool has 36 formal inverse slots (2|C4|+2|C14|), of which 16 pass the original K/W gates: eight inverse rows from C4 and eight from C14. Thus every pool has 16 incoming qualified source rows. Every source has four outgoing pool keys. The bipartite pool/source incidence graph is connected and has:
- 1,440 pool vertices;
- 5,760 source vertices;
- 23,040 incidences;
- pool degree 16 and source degree 4.

The connectedness result is a finite graph traversal over complete canonical physical keys, not a general theorem that all possible R25 pools on the graph have this form.

## 5. External competition remains a separate obligation

The complete receiver ledger has 44,640 physical columns. Its original H,S0,SK,SW decomposition includes every qualified inverse slot. The T10 closure contributes the currently recorded restoration increments. However, a qualified inverse row at a receiver can belong to another pool family and therefore create additional restoration traffic even if its old edge at that receiver is not itself withdrawn.

The full scan of all 1,607,040 formal inverse slots across the 44,640 receiver keys completed. It found 809,280 qualified inverse incidences and 249,660 distinct qualified inverse source rows. Of these, 17,280 distinct source rows have a nonempty selected-pool set: the 5,760 rows in this T10 component plus 11,520 external rows. The external inverse incidences number 25,920. Across all pool-hit incidences, the selected support types are T (472,320) and V (46,080), always at root 10. Per receiver column, the number of pool-affected inverse rows is 2 (31,680 columns), 4 (7,200), 6 (4,320), or 8 (1,440). No seed-component source was missing from the receiver scan. The complete P_s, row loss, recovery exit sets, and receiver increments of the 11,520 external rows have not yet been assembled. Therefore the previous 44,640-column capacity PASS only accounts for the 5,760 T10-component rows and is NOT a global receiver-capacity proof; it is withdrawn as a global claim.

The finite source normal form and four-pool lemma above are proved only for the connected component reached from the 16 seeds. The arbitrary-n Narayanan inequality remains OPEN.
