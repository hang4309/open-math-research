# R62 tight-16 expansion

This is a local, reproducible expansion after the exact-SHA first-tight-column CI acceptance.

## Inputs

- fixed point member SHA-256: 21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78
- accepted independent first-tight report SHA-256: d90ddaf63d94614b501d9e282f44808ae46bf61179a1be0e9f57a024d0258e87
- accepted R21 repair member SHA-256: 73c59e447a06672dbdf93c7377d7975839a5c24e100124032395d3dc6689bd02
- accepted 76/77 backward receipt member SHA-256: 75e55bf7306a423a168ac508a8fbd8d47d429472aaf6580f361c3b09437acf1d

Run:

```bash
python -I verify_tight16.py fixed-point.json first-tight-independent-report.json r21-repair.json receiver-backward-intersection.json tight16.json
```

The checker imports only the independently authored primitives in
research/round62_first_tight_column/verify_first_tight_column.py. It does not
import the R21 production producer or any audited production module.

## Exact result

- First family: 80 keys from sources 3264/4806; 8 attain minimum S_W.
- Second family: 80 keys from sources 3240/4302; 8 attain minimum S_W.
- The two families share only receivers 76 and 77; after removing those keys,
  the 16 minimum physical keys are distinct.
- Minimum S_W for all 16: 3271/20210.
- Every tight column has 36 formal inverse slots, 22 endpoint-legal slots,
  and 10 selected legal slots.
- The selected source pair is 3264/4806 in the first family and 3240/4302
  in the second. Each source has loss 2/43, 82 distinct external exits,
  and per-exit contribution 1/1763.
- Each column therefore receives the exact known R50 increment 2/1763.
  Old Delta and old incoming recovery-edge count are zero.
- Conditional selected-slot remainder is 3097/19270; conditional component
  remainder is 118/205.
- Per column, the other eight selected legal inverse sources have Q length 3,
  are absent from the 5,760-row internal source-key universe, and have no
  positive R25 root/deleted-matching signature among the independently
  reconstructed 19 signatures. Their R25 P_s is empty and their R25
  withdrawal is zero.
- R52 short and long hypotheses do not hold for these columns. The R52
  upper is NOT_ESTABLISHED, not zero. Other external operation families remain
  open.

The checker writes the complete 16-column JSON, including every full physical
key, all 36 complete directed inverse source keys per column, exact rational
column components, the eight R25-excluded short source keys, and source-pair
contributions. This expansion was run locally and is not an exact-SHA CI
acceptance. The first selected column alone has the dedicated accepted CI
receipt documented in HANDOFF §30.
