# ATTR-CI0 paired control observer — owner/source audit

## Observation

Frozen-negative ATTR-LI0 used `post contained_fraction - pre contained_fraction`, where each fraction came from a separate 24-draw probe clone at a different keyed tick namespace. Even when causal-recall-cut learned ordinary/internal/combined alignment was exact zero, 5/16 formal cut cells exceeded the inherited `|gain| <= 0.15` physical ceiling.

This is not a missing attribution owner. The learned path was already exactly cut.

## Statistical resolution audit

For two independent 24-draw Bernoulli samples with the same underlying `p=0.5`, the first representable gate failure is `|Δ| >= 4/24 = 0.1667`. Exact enumeration gives `P(|Δ| >= 4/24) = 0.3123268`; among 16 independent cells the expected failure count is about 5.0 and `P(at least 5 failures) = 0.5925`. A `7/24 = 0.2917` difference has per-cell probability about 0.0595 and appears at least once among 16 cells with probability about 0.625 under that worst-variance null.

The LI0 failed cells had pooled contained probabilities in the high-variance range (~0.33–0.60), so the independent-probe control is not statistically aligned with its 0.15 ceiling.

## Existing owner sufficient

SubjectEvolution randomness is keyed by `(run_seed, tick, phase, stream)`. A study-only paired observer can clone the same trained model twice, use the same probe tick for each pair, and zero only the learned ordinary+internal deltas in one clone. No shared runtime/random API change is needed.

If learned paths are already zero, both clones are identical and paired physical outputs must be exact-identical. If learned paths matter, common-random-number pairing exposes their causal behavioral effect without the independent pre/post sampling term.

## Diagnostic

73301 and 73302 are diagnostic-only. Across 8 cut cells / 192 paired draws, causal-recall-cut learned combined alignment is exact zero and paired Action/contained outcomes are 192/192 exact-identical; paired effect is exact zero. All 8 intact cells retain combined alignment >= 0.25 and positive paired learned-path effect.

## Boundary

ATTR-CI0 qualifies an observer, not layered attribution itself. ATTR-LI0 remains frozen negative 0/4 and is not reinterpreted post hoc.
