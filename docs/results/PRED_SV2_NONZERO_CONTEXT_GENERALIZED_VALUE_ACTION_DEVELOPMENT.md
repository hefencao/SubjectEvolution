# PRED-SV2 — nonzero held-out context generalized consequence → selection-derived value → Action preference

## Frozen development result

Canonical target: `d2e4473fbd0bd193bebb0bf4859ce049647233f173ce35158f4e31ab8935c502`

Formal seeds `69101..69108` map one-to-one to the 8 frozen SG-57 whole-population sources; held-out fold is `source_index mod 4`, so the four nonzero corners are each represented twice. Both Actions receive zero direct outcome samples at the assigned held-out corner.

Assembler: **8/8 supported**. Independent raw assessor: **all_gates=true**, 0 failed sources, **165/165 frozen final-alive carriers retained**.

## What was learned

A single existing terminal prediction node receives four ordinary feature carriers: `(x1,x2)` tagged to A0 and `(x1,x2)` tagged to A1 using the already existing Action-conditioned source identity filter. No shared runtime owner changed.

Frozen reciprocal relations:

- `a0_basis`: A0=`0.75*x1+0.25*x2`, A1=`-0.75*x1-0.25*x2`
- `a1_basis`: A0=`-0.75*x1-0.25*x2`, A1=`0.75*x1+0.25*x2`

Across all records the maximum learned-weight error, held-out candidate error and mirror-context candidate error are all `0.0` in the frozen float32 assay.

The held-out base values are `-1,-0.5,+0.5,+1`. Under fixed `a0_basis`, whole-population mean `P(A0)-P(A1)` is negative on the two negative-base folds and positive on the two positive-base folds; `a1_basis` reverses each sign. Representative source margins:

- fold `(-1,-1)`, base `-1`: `-0.2931 / +0.2931`
- fold `(-1,+1)`, base `-0.5`: `-0.5628 / +0.5628`
- fold `(1,-1)`, base `+0.5`: `+0.2765 / -0.2765`
- fold `(1,1)`, base `+1`: `+0.3147 / -0.3147`

The second source assigned to each fold shows the same sign pattern despite different frozen SG-57 population composition.

## Causal / identifiability controls

- The same trained model projected at `-heldout_context` reverses candidate difference and whole-population preference sign.
- Cutting all four learned Action-feature prediction edges makes held-out candidate values exact-zero and downstream preference exact-neutral.
- Carrier-sign-flip reverses preference; zero carriers remain ties.
- Whole-population all-zero and output-cut are exact-neutral.
- Candidate-port-swap exchanges only the A0/A1 routed coordinates.
- SubjectVM logits equal routed potentials; genetic/knowledge logits remain zero/paired.
- Candidate projection leaves the trained source snapshot exact-equal.

## Qualified boundary

Supported only:

> bounded fixed-topology Action-specific linear feature generalization can produce zero-sample nonzero-context candidate `resource0` consequences which, through frozen SG-57 selection-derived `resource0` sign semantics and candidate-own existing Action routing, generate context-dependent ordinary Action probability preference.

Not qualified: nonlinear/open-ended generalization, general context-value semantics, general behavioral correctness, intrinsic reward, winner/ranking/Q, new selection/evolution, planning, or topology mutation/evolution.
