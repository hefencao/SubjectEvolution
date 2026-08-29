# SUBJECT-NN E6 Learning-substrate diagnostic — halted

## Frozen contract

- Target: `b5a4518ecd070065b457ef8b2e5cf9424076e44b8e7e0f5dcfeb2be67857604f`
- Planned panel: `95301..95316 × {intact,e6_binding_cut} × 1024 ticks`
- Frozen stop rule: preserve any `_partial_seed_<seed>` and stop; no resume/rerun; no panel assessment before all 32 arm reports are identity-valid.

## Execution record

The single-shot execution stopped at seed `95312`, intact arm, when shared runtime raised:

`ValueError: subject_vm ThoughtEvent IDs must be unique and non-zero`

At the stop boundary:

- `95301..95311`: 11 completed pairs / 22 complete arm reports.
- `95312`: partial intact-arm run preserved under `_partial_seed_95312`; cut arm not started.
- `95313..95316`: not started.
- `artifact_manifest.json`: not written.
- `panel_report.json`: not written.
- panel assessor: not run.

No completed raw outcome was interpreted to decide continuation, and this halted record does not publish A1/A2/B1/B2 categories, causal-divergence counts, ordinary-success differences, or any other scientific panel statistic.

## Result boundary

**HALTED / UNASSESSED.** The target cannot produce a Learning-substrate diagnostic conclusion because E2 raw completeness failed before the frozen all-32-arm assessment precondition. This is an execution/runtime blocker, not a Learning negative, not evidence for or against exposure/lifecycle explanations, and not permission to rescue the panel.

`95301..95312` are consumed for this lineage and must not be rerun. `95313..95316` were never executed, but may not be appended to this already fail-closed target. Any future diagnostic requires a separately frozen fresh target after independent engineering repair of the ThoughtEvent ID uniqueness defect.
