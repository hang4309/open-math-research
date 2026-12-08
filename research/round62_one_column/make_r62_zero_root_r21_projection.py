#!/usr/bin/env python3
"""Build a deterministic, SHA-pinned projection for the R21 zero-root route."""
import hashlib,json,sys
from pathlib import Path
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
def main(src,dst):
    raw=Path(src).read_bytes()
    got=hashlib.sha256(raw).hexdigest()
    if got!=FIXED_SHA:raise SystemExit(("fixed-point artifact SHA mismatch",got))
    x=json.loads(raw)
    source=next(r for r in x["source_rows"] if r["source_id"]==3240)
    zero=next(r for r in x["zero_ordinary_root_long_rows"]["rows"] if r["source_id"]==3240)
    shared_ids={3240,3264,4302,4806}
    proj={"schema":"r62-zero-root-r21-projection-v2","source":source,
      "zero_root_row":zero,
      "zero_ordinary_root_long_rows":{"rows":x["zero_ordinary_root_long_rows"]["rows"]},
      "source_rows":[r for r in x["source_rows"] if r["source_id"] in shared_ids],
      "pool_keys":[{"pool_id":p["pool_id"],"pool_key":p["pool_key"],
                    "h_t":p["h_t"],"rho_t":p["rho_t"]} for p in x["pool_keys"]],
      "actual_recovery_edges":[{"receiver_key":e["receiver_key"],
                                "per_exit_restore":e["per_exit_restore"]}
                               for e in x["actual_recovery_edges"]]}
    out=json.dumps(proj,sort_keys=True,separators=(",",":")).encode()
    Path(dst).write_bytes(out)
    print(json.dumps({"projection_bytes":len(out),
      "projection_sha256":hashlib.sha256(out).hexdigest(),
      "active_pool_count":len(proj["pool_keys"]),
      "existing_recovery_edges":len(proj["actual_recovery_edges"]),
      "source_id":3240},indent=2))
if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("usage: make_projection.py fixedpoint.json projection.json")
    main(*sys.argv[1:])
