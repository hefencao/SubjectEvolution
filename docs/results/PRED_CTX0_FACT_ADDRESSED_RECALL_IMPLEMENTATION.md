# PRED-CTX0 — same-tick fact-addressed ThoughtEvent recall implementation

状态：**DESIGN_IMPLEMENTED_NOT_RUN**

## Implemented boundary

PRED-CTX0 adds one opt-in recall schema:

`single-fact-addressed-prior-thought-event-recall-v1`

The legacy `single-latest-prior-thought-event-recall-v1` remains unchanged and remains the default/authority unless the new schema is explicitly configured.

The new route is:

`current normalized pre-action input`
→ deterministic bounded address over strict-prior retained ThoughtEvents
→ selected historical graph-produced ThoughtEvent token
→ existing recall ingress
→ the same live Subject Graph activation together with the same current input.

No second Subject Graph execution, storage clone, raw-tick fact history, value/reward/Q owner, relation ontology, planner or topology owner is added.

## Memory representation delta

Each retained ThoughtEvent can now carry an optional 16-coordinate `address_key`. The key is the already existing normalized pre-action SubjectVM input vector aligned with the activation that emitted that ThoughtEvent token.

This is lookup metadata attached only to retained ThoughtEvents. It is not an additional per-tick history buffer. Historical ThoughtEvent content remains the graph-produced token.

Address similarity excludes input coordinate 0 (`constant-one`). All other current input coordinates remain role/value-neutral lookup evidence; similarity is not routed as value or Action strength.

## Selection contract

For each active subject row:

1. only events with `event_tick <= current_tick - min_age_ticks` are eligible;
2. current address and candidate address keys are finite 16D vectors;
3. coordinate 0 is zeroed before cosine similarity;
4. zero-norm query/candidate keys do not select;
5. highest cosine similarity wins;
6. exact similarity ties prefer newer prior tick, then larger event id;
7. the existing recall `content_mode` control is applied only after parent identity is selected.

## Checkpoint compatibility

ThoughtEvent arena snapshot schema advances from `...t1-v1` to `...t1-v2` because address metadata is persisted. `from_snapshot()` still accepts v1 arenas; absent legacy `address_key` restores as exact zero, so old checkpoints do not acquire invented historical lookup evidence.

## Focused validation before preregistration

Current focused regression:

- PRED-CTX0 direct address / strict-prior / snapshot / legacy-restore tests;
- T1 ThoughtEvent storage;
- T3 legacy latest-prior recall;
- T9 evolvable recall structure;
- T12 recall phenotype cost.

Result: **22/22 passed**.

A runtime contribution-trace test directly confirms that an older fact-matching memory can beat a newer distractor and that the selected event id plus the current input are present in the same live activation call.

## Remaining claim boundary

Implementation alone does not establish:

- improved long-horizon prediction;
- memory sufficiency;
- relational Objective-Fact semantics;
- general value semantics;
- selection/training sufficiency;
- whole-policy improvement;
- topology insufficiency.

A frozen PRED-CTX0 mechanism assay is required before promoting the route as a qualified capability.
