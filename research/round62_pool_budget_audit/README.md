# R62 T10 pool budget audit

This audit is deliberately separate from the sealed fixed-point producer. It
reads the fixed-point artifact and the original four-pool seed artifact
read-only, independently reconstructs the inverse-slot ledger and R25
positive root/deletion signatures, and checks the physical target-key
partition.

## Pinned inputs

- fixed-point member SHA-256:
  21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78
- seed-batch member SHA-256:
  4bf5f6ddfd463889bcf497c59c954aefd2dc8cf710accd77b93b20a1ba684f40
- fixed-point source blob:
  8414f6f64cd8aa2edad910a9a8df6fc457db40c4
- R49 original definition blob:
  dee1b5068281992563b43b8ccf69fc18f84d2279
- R50 original definition blob:
  8b0b5c50e635966bdbd9cd9d5358545004218887

## Capacity distinction

The original R50 public definition gives an active physical pool the unit
column budget
`H_t(1-rho_t)+h_t <= 1`.
It separately requires each old row's actual exit set A_s to be disjoint from
every active pool with h_t>0. Ordinary receiving columns therefore have h_t=0;
their old load plus accepted incoming restoration is checked on their own
physical keys.

The independent audit verifies that the 1,440 active pool keys and 21,600
ordinary receiver keys are pairwise disjoint in the sealed artifact. It also
checks that all 46,080 actual recovery edges land in the ordinary receiver
set and none lands in an active pool.

The first seed pool is matched by complete physical key to pool_id 120 in the
fixed-point artifact. Its inverse ledger is
H=2501/6622, S0=12/47, SK=3/47, SW=94357/311234. Its two opposite R25
directions each assign 1/2 to this same pool key, so h=1. The substantive
R50 interval premise is 0<=h<=1; here it is attained at equality. The
signature table gives each per-direction root weight at most 1/2, so the
two-direction aggregate h cannot exceed 1. Only after this premise is
established does the definition give rho=max(0,H+h-1)/H and the algebraic
identity (1-rho)H+h=min(1,H+h)=1. The equality is not positive slack.

The arithmetic 1-S0-SK=32/47 and gap 15/47 are reported as a
counterfactual only. That is the stricter R21 receiver headroom diagnostic;
it is not the R50 capacity formula for an active pool. Applying it to pools
would mix two disjoint target classes and is not a valid overload test.

The report separately preserves the 720 zero-ordinary-root long sources and
their OPEN unrecovered mass 1440/43. This is not conflated with earlier
44-row/seed-only partial ledgers.

## Reproduction

The exact-SHA workflow downloads both sealed artifacts, verifies their
member hashes, runs the standalone verifier and seven real data mutations,
checks the checkout SHA at start/end, and uploads the full 1,440-pool receipt.
