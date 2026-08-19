# ATTR-IE0 internal cognitive eligibility participation — owner/source audit

## Observation

PRED-IT0 makes bounded same-world-tick internal cognition visible as ordered ThoughtEvent DAG nodes, but the existing distributed credit substrate only partially follows those depths.

The actual SG-38/SG-44 subject-side credit route is not a ThoughtEvent-DAG walker. It is:

`graph activity -> local eligibility -> later feedback modulation -> learned node/edge delta -> later Action/physical behavior`.

`thought_event_causal_ancestry_v2` is observer/provenance only and explicitly does not own policy consumption, credit magnitude/sign, modulation, or live writes. R11/R12 historical exact-write tooling is a separate selected-locus research route that requires ordinary trace-event proposal/eligibility provenance; it is not the general distributed attribution owner and internal ThoughtEvents deliberately do not fabricate ObjectiveEvents/trace settlements.

## Existing owner is sufficient

The distributed attribution owner already exists:

- `advance_local_eligibility`, `mark_node_eligibility`, and `mark_edge_eligibility` create short-lived local credit carriers;
- delayed feedback plasticity consumes still-live prior carriers without a new event selector;
- SG-38/SG-44 already qualify bounded physical manifestation of this route;
- IT0 now supplies ordered internal ThoughtEvent identity/provenance for the same cognitive depths.

No new attribution network, selector, reward/value owner, memory owner, or synthetic ObjectiveEvent is justified by the current observation.

## Concrete wiring gap

Before ATTR-IE0, `execute_activation(... enable_learning_writes=False)` disabled two semantically different operations together:

1. **eligibility marking/advance** — transient credit-carrier formation;
2. **feedback plasticity** — learned-parameter update from delayed external feedback.

MS0 correctly disabled the second operation during internal microsteps so one external feedback event was not multiplied by cognitive depth. However the same coarse flag also disabled the first operation.

This means the first materialized internal ThoughtEvent `I0` (which follows the initial ordinary activation) can already correspond to an activation that leaves eligibility, while later internal activations cannot create their own eligibility carriers:

```text
activation0 -> I0     # eligibility exists
activation1 -> I1     # prior implementation: no new eligibility
activation2 -> final
```

IT0 therefore restores the DAG representation for deeper cognition, but the existing SG-38/SG-44 distributed credit substrate cannot yet distinguish those later internal depths.

## Accepted bounded implementation

Split activation permissions without changing legacy callers:

- legacy `enable_learning_writes` remains the default for both sub-permissions;
- optional `enable_eligibility_writes` controls eligibility advance/marking;
- optional `enable_feedback_plasticity_writes` controls delayed feedback parameter updates.

Runtime semantics become:

```text
ordinary activation:
  eligibility writes          = on
  feedback plasticity writes  = on

internal microstep:
  eligibility writes          = on
  feedback plasticity writes  = off
```

Thus an internal activation may leave a transient local eligibility carrier for later physical feedback, while it still cannot repeatedly consume the same current external feedback or update learned parameters inside the microstep loop.

## Explicit non-claims

ATTR-IE0 does not establish:

- that ThoughtEvent ancestry directly assigns credit;
- correct learned credit magnitude/sign at arbitrary cognition depth;
- learned microstep use/stop;
- a semantic goal/failure/value coordinate;
- selected-locus historical write as the production attribution owner;
- a new attribution network, event selector, reward/Q/planner, memory, world model, or topology mechanism.

The next mechanism assay should only test whether a deeper internal activation can leave a distinct existing local eligibility carrier that a later delayed feedback update can consume, while an internal-eligibility cut removes only that deeper credit and internal feedback plasticity remains exactly zero.
