# PRED-ERR-I0 neutral prediction-error consumption — development result

## Authority

- frozen target: `69e90472f53a86d27e9bc72b8817d8b1d6743d0558b2023e398443951d34edb8`
- preregistration commit: `da918daee6978a4018bd56eb0054aa45836a145b`
- evidence class: `DEVELOPMENT`
- frozen seeds: `67101..67108`
- arms: `positive-error`, `negative-error`, `zero-error`, `error-ingress-cut`, `feedback-port-cut`, `stale-error`

## Result

PRED-ERR-I0 is **DEVELOPMENT-SUPPORTED 8/8** under the frozen target. The experiment-side assembler reports `8/8`, and the independently implemented raw-record assessor also reports `8/8`, `all_gates=true`, with no failed seed.

Each seed sampled exactly one Action from a symmetric `A0/A1` mask before arm execution; the realized Objective-Fact remained `resolution_resource_delta.0=+1`. Across the frozen panel, A0 was sampled in 5 seeds and A1 in 3 seeds.

With the same realized consequence:

- committed prediction `0` produced matching error `+1`; the sampled Action learned-bias update was at least `+0.03125` and the other eligible Action moved in the opposite direction;
- committed prediction `2` produced matching error `-1`; the update was the exact sign reverse, with sampled Action at most `-0.03125`;
- committed prediction `1` produced matching error `0` and exact-zero policy acquired update;
- `error-ingress-cut`, `feedback-port-cut`, and `stale-error` all produced exact-zero policy acquired update.

The raw-only independent assessor additionally confirms:

- stale retained prediction error is not selected for a newer ObjectiveEvent;
- no assay node reads the raw Objective-Fact feedback coordinates, so the sign reversal cannot be explained by raw consequence ingress;
- prediction readout remains terminal/Action-isolated;
- non-policy node learned deltas and all edge learned deltas remain exact-zero;
- decision-time Action potentials are identical across all six arms before error consumption.

## Interpretation

This closes only the bounded owner/wiring question: runtime-owned neutral prediction error can be exposed through the **existing** feedback ingress, interpreted by the **existing graph-owned** modulation route, and applied through **prior sampled-policy eligibility + existing feedback plasticity** to later policy parameters. Prediction owner itself still does not own Action selection or policy writes.

The result does **not** qualify prediction error as reward/utility/value, candidate-future Action evaluation, prediction-driven Action selection, planning, general value learning, topology learning, or selection/evolution. `TOPO-T0` remains blocked.

## Frozen artifacts

- `studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/target.json`
- `studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/frozen/development_report.json`
- `studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/frozen/independent_assessment.json`
- `studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/frozen/raw/seed_*.json`
