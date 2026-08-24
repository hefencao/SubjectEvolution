# SUBJECT-NN E6 natural producer audit

## Frozen identity

- study: `SUBJECT-NN-E6-NATURAL-PRODUCER-AUDIT`
- target: `d589427bef44eb2a9901566c0c32fe0daccb6efef67827d6a9a7990b1377fff2`
- panel: sources `91001..91008`, 64 ticks per source, 8 independent sources
- result root: project-external

## Result

The recording-only runner observed the runtime-owned emitted operation and
reconciled every candidate key against the same tick's operation keys.

| observation | total |
|---|---:|
| operation rows seen / emitted | 15,861 / 15,861 |
| rows with a bound stable entity sidecar | 2,097 |
| rows with bound entity + at least one argument port | 597 |
| rows with bound entity + exactly-one Action + zero/one argument | 471 |
| rows with exactly-one Action + exactly-one argument, regardless of entity | 1,462 |
| rows with bound entity + exactly-one Action + exactly-one argument | **0** |
| candidate rows | 5,770 |
| candidate rows with bound entity + argument | 0 |
| candidate-key reconciliation failures | 0 |

The row-local structural histogram explains the boundary.  The 471 bound rows
with exactly-one Action have zero arguments; the 1,462 exact Action+argument
rows have no bound entity.  The 597 bound-entity+argument rows are distributed
among missing or multi-positive Action/argument structures; none is the exact
joint shape.  No row from different operation, activation, tick, or candidate
was combined.

Per-source totals were:

| seed | operation rows | bound entity | bound entity+argument | exact Action+argument | exact joint | candidates |
|---:|---:|---:|---:|---:|---:|---:|
| 91001 | 2,032 | 247 | 246 | 199 | 0 | 920 |
| 91002 | 2,004 | 59 | 56 | 326 | 0 | 548 |
| 91003 | 2,121 | 189 | 101 | 150 | 0 | 532 |
| 91004 | 1,980 | 332 | 68 | 287 | 0 | 985 |
| 91005 | 2,036 | 375 | 76 | 59 | 0 | 888 |
| 91006 | 1,838 | 248 | 0 | 228 | 0 | 587 |
| 91007 | 1,916 | 199 | 50 | 149 | 0 | 745 |
| 91008 | 1,934 | 448 | 0 | 64 | 0 | 565 |

All eight reports have `recording_only=true`, observer accounting feed-back
disabled, candidate selection/ranking disabled, and no natural capability or
catalytic qualification claim.

## Interpretation boundary

This result supports a natural operation-level producer/co-exposure gap in the
frozen random substrate, not loss in the existing world transport owner.  The
candidate keys reconcile exactly, and v0.263 independently validates the
supplied-context transport route.  The result does not admit a new shared-runtime
producer, does not relax the E4 exact join, and does not establish E6 consumption,
emission learning, lifecycle selection, or catalytic qualification.

The next legal step is a separately frozen natural/controlled E6 exposure and
consumption contract.  Catalytic screening remains `HOLD` until exposure,
lifetime learning, and ordinary-consequence cross-generation selection are each
independently closed.
