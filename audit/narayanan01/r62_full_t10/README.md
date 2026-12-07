# R62 finite T10 closure: reproducible finite audit

Scope: finite 43-vertex R62 T10 pool/source/receiver network only. This does not prove the arbitrary-n Narayanan inequality.

## 1. Retrieve the immutable Run-49 input

Do not rerun Run 49, Run 74, R61, or the old 43-point generator.

```bash
mkdir -p /tmp/r62-t10/run49 /tmp/r62-t10/replay
gh run download 47759848167 \
  -R hang4309/open-math-research \
  -n narayanan-r62-one-column-inverse-audit \
  -D /tmp/r62-t10/run49
unzip -p /tmp/r62-t10/run49/*.zip all_pool_source_rows.json \
  > /tmp/r62-t10/all_pool_source_rows.json
printf '%s  %s\n' \
  f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3 \
  /tmp/r62-t10/all_pool_source_rows.json | sha256sum -c -
```

The expected sealed input is 1,572,427 bytes, SHA-256
`f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3`.

## 2. Determinism test

Run the finite closure twice from the same sealed input:

```bash
for seed in 1 777; do
  mkdir -p /tmp/r62-t10/seed-$seed
  PYTHONHASHSEED=$seed python3 -I \
    audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py \
    /tmp/r62-t10/all_pool_source_rows.json \
    --output-dir /tmp/r62-t10/seed-$seed
done
for f in receiver_targets.tsv pool_source_closure.json.gz \
         source_receiver_edges.jsonl.gz pool_closure_summary.json; do
  sha256sum /tmp/r62-t10/seed-1/$f /tmp/r62-t10/seed-777/$f
  cmp /tmp/r62-t10/seed-1/$f /tmp/r62-t10/seed-777/$f
done
```

Matching endpoint order is canonicalized on source-record serialization; the order of matching pairs is preserved. Directed even-cycle orientation remains distinct. Gzip uses `mtime=0`, an empty filename, and fixed compression level.

## 3. Exact-rational receiver check and independent certificate

```bash
g++ -O3 -std=c++20 \
  audit/narayanan01/r62_full_t10/check_all_receivers.cpp \
  -o /tmp/r62-t10/check_all_receivers
/tmp/r62-t10/check_all_receivers \
  /tmp/r62-t10/seed-1/receiver_targets.tsv \
  > /tmp/r62-t10/capacity_audit.txt
python3 -I \
  audit/narayanan01/r62_full_t10/verify_r62_full_t10_certificate.py \
  --closure /tmp/r62-t10/seed-1/pool_source_closure.json.gz \
  --edges /tmp/r62-t10/seed-1/source_receiver_edges.jsonl.gz \
  --receivers /tmp/r62-t10/seed-1/receiver_targets.tsv \
  --summary /tmp/r62-t10/seed-1/pool_closure_summary.json \
  --capacity /tmp/r62-t10/capacity_audit.txt \
  --audit-module audit/narayanan01/r62_full_t10/audit_r62_full_t10_pool_closure.py
```

The over-restoration negative control adds (1/2) to the tightest receiver and must produce negative remaining capacity. The independent verifier checks source conservation, complete physical-key aggregation, and all 44,640 receiver columns.

## 4. Source provenance

The earlier locally executed Python and C++ candidates are preserved in the accompanying replay evidence archive, with raw SHA-256 and byte lengths. They were not byte-identical to the older branch Python/C++ blobs. The independent verifier was byte-identical to the branch blob. Do not claim an exact-source execution unless the recorded source SHA-256 matches the fetched branch file.

Lean 4.36.0 is a separate gate. The arithmetic-only `ReceiverColumn.lean` does not formalize the graph selector or prove the arbitrary-n conjecture.
