# PRED-CF0 target 22a9cf7c — frozen NOT-QUALIFIED development result

## Frozen result

Target `22a9cf7c01aaa4f4230bb9fc42fbc3bc75e6835c9937dfbd5a1306fafea8321e` produced 8/8 complete raw records but **0/8 supported** under the preregistered gates. The independent raw-record assessor also returned `all_gates=false`, failed seeds 68101–68108.

The numeric representation gates were strong in every seed:

- maximum trained semantic-weight absolute error: `5.960464477539063e-08`;
- maximum held-out candidate absolute error: `1.7881393432617188e-07`;
- maximum Action-aligned physical node-slot permutation difference: `0.0`;
- mask exactness, read-only snapshot, Action isolation and candidate-disabled cut: 8/8 pass.

The sole failing gate in every seed was `no_commit_or_error`.

## Gate-semantic diagnosis

The failure is retained as a frozen preregistered gate failure; it is not rewritten to 8/8 after observing the panel.

Source inspection shows the gate does not measure its intended property. Ordinary BIND training settles a prediction by setting `commitment_valid=False` while intentionally retaining the most recently settled error as `error_valid=True` plus its event/tick/value lifecycle state. PRED-CF0 candidate projection is read-only: the frozen per-seed storage+prediction-owner snapshot digest is byte-identical before and after projection. Thus the observed `error_valid=True` pre-exists candidate projection and is not a pending commitment or a new error created by it.

The target support text intended to require “projection creates no pending commitment/error,” but the executable gate incorrectly required the post-projection retained historical `error_valid` flag itself to be false. That conflates no-new-state with absence of pre-existing lifecycle state.

## Decision boundary

This target remains `NOT_QUALIFIED_GATE_SEMANTIC_MISMATCH`. It is neither promoted as positive evidence nor interpreted as a candidate-projection capability failure.

A replacement is admissible only after a fresh A–E / identifiability review. If pursued, the gate may measure before/after exact no-new prediction state instead of demanding absence of retained historical error. Because seeds 68101–68108 have now been observed, a replacement qualification panel must use fresh seeds. Relation, training budget, held-out zero outcome exposure, numeric thresholds, feasible-mask control, slot-permutation control and candidate-disabled cut must remain unchanged. `TOPO-T0`, value/comparison and Action routing remain blocked.
