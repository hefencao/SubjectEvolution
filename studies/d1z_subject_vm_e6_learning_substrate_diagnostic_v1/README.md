# Fresh E6 learning-substrate diagnostic

This study is the executable preregistration owned by v0.290. It does **not**
retry the v0.287 Learning gate. It uses 16 fresh pairs (`95301..95316`) only to
ask whether fixed, outcome-independent early observer predicates discriminate
pairs that later show a causal E6-binding trajectory divergence.

The first 64 ticks are the frozen early window, inherited as a pre-v0.287
natural-observer baseline rather than selected from v0.287 divergence times.
The full 1024 ticks supply the independent causal-divergence outcome. No panel
pass threshold exists and results are never pooled with v0.287.

Each seed is a single-use pair. A failed/partial pair is preserved under
`_partial_seed_<seed>` and stops the target; it is never silently resumed or
rerun. Panel assessment requires all 32 identity-valid raw reports and writes a
SHA-bound artifact manifest before the panel report.
