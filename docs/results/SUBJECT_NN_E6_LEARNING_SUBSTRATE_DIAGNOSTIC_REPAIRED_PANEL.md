# SUBJECT-NN E6 Learning substrate repaired diagnostic panel

## Frozen identity

- target: `0e8d7704c509419974ac282bf551324e869cdd52d9a3e8a40b4cfcf9fa3ceee0`
- seeds: `95401..95416`
- conditions: `intact`, `e6_binding_cut`
- ticks/arm: 1024
- early window: first 64 intact ticks
- artifact manifest SHA-256: `cf86ba22eb92661348aa6edad065b47c249726a3872bc8ee3c738ddf3c9a633c`
- panel SHA-256: `36d4163273ef761d643c297b170e35a04c0e1cc5eb9a00f4e0a9ce92038f1ee1`
- completeness: 16/16 pairs, 32/32 arm reports, 0 partial

## Canonical panel result

| quantity | result |
|---|---:|
| causal-divergence pairs | 4/16 |
| behavior-manifestation pairs | 3/16 |
| divergent `EARLY_LIFECYCLE_READY` | 1 |
| divergent `NO_EARLY_EXPOSURE` | 3 |
| non-divergent `EARLY_LIFECYCLE_READY` | 3 |
| A-ready necessary compatible | false |
| A-ready discriminating support | false |
| B-ready necessary compatible | false |
| B-ready discriminating support | false |

Divergent seeds: `95403@122` (ready, behavior), `95407@93` (no-early-exposure, behavior), `95411@674` (no-early-exposure, no behavior manifestation), `95414@205` (no-early-exposure, behavior). Ready/non-divergent seeds: `95404`, `95408`, `95409`.

All pairs passed frozen initial-graph identity and cut-channel isolation checks. No v0.287 Learning threshold was applied.

## Interpretation

The frozen diagnostic rejects first-64 A/B readiness as a necessary explanation of later causal divergence: three of four divergent pairs are not A-ready or B-ready in the frozen first-64 window. Three ready/non-divergent pairs also show that readiness is not sufficient.

This does **not** reject exposure or lifecycle prerequisites at later times: the three no-early-exposure divergences occur after tick 64. A new source-first temporal-identifiability review is required before any new target/window is proposed.

No Learning gate qualification/negative, Goal/value, Selection, fitness, or catalytic claim is made.
