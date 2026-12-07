# R62 finite T10 closure: source checkpoint

This checkpoint preserves the recovered Python pool/source closure generator and the exact-rational C++ receiver-ledger checker. It is a source-preservation checkpoint, not a verified certificate.

## Input

Use the immutable Run-49 artifact 16033692170 from workflow run 47759848167. The expected SHA-256 of all_pool_source_rows.json is:

`f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`

Do not rerun Run 49, Run 74, or R61.

## Minimal commands

```bash
mkdir -p /tmp/r62-t10
sha256sum -c <<'EOF'
f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3  /tmp/r62-t10/all_pool_source_rows.json
EOF
python3 -I audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py \
  /tmp/r62-t10/all_pool_source_rows.json --output-dir /tmp/r62-t10
g++ -O3 -std=c++20 audit/narayanan01/r62_full_t10/check_all_receivers.cpp \
  -o /tmp/r62-t10/check_all_receivers
/tmp/r62-t10/check_all_receivers /tmp/r62-t10/receiver_targets.tsv
```

The Python and C++ files are preserved from recovered Git blobs. Their claimed historical output counts and capacity extrema are NOT certified by this checkpoint. In particular, the C++ checker currently uses two distinct quantities:
- L = H + Delta
- R = 1 - S0 - SK - L

A follow-up must independently audit each physical column, the extremal physical keys, and the decomposition before any all-columns-pass claim is restored. The independent verifier and generated evidence will be added in a later checkpoint.
