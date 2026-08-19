# PRED-IT0 intermediate microstep ThoughtEvent — owner/source audit

## Observation

MS0/MR0 retain Subject Graph node state across bounded internal activations, but `SubjectVMPendingActivationMetadata` for an activation that continues into another microstep is transient. Before PRED-IT0 the scheduler detached/discarded that activation's graph-produced ThoughtEvent token and recall lineage. The final ordinary ThoughtEvent therefore exposed only the last activation's direct parent(s), even when retained graph state carried earlier microstep influence into the final Action.

This truncates the existing ThoughtEvent DAG exactly where bounded microsteps added new cognitive depth. It is an attribution/persistence gap, not evidence for a second memory owner.

## Existing owners that are sufficient

- `SubjectVMThoughtEventArena` already owns the graph-produced token, immutable event identity, parent IDs/weights, bounded retention and recall.
- `SubjectVMPendingActivationMetadata` already owns the transient token/recall metadata for each activation.
- MR0 already identifies exactly which rows continue into another internal activation.
- `resolve_causal_action_thought_ancestry()` already walks immutable ThoughtEvent parent IDs.

The arena itself does not require an `ObjectiveEvent`. The coupling existed only because ordinary `commit_objective_events()` used physical event IDs when appending the final ordinary ThoughtEvent.

## Missing wiring / existing contract gaps

1. Internal activation tokens were never appended to the existing arena.
2. Parent validity used world tick alone, rejecting a legitimate same-world-tick `internal -> internal/final` edge.
3. Latest-event tie-break used event ID after tick, which is wrong once internal and final events coexist at one world tick.
4. Selector identity alone is not sufficient causal provenance. Historical-error evidence can enter the graph even when no recall-token path is active, so that existing event identity must be carried separately into pending attribution metadata.

## Accepted bounded implementation

- ThoughtEvent arena schema advances to v3 with `cognition_ordinal:uint8`.
- Event time/order becomes lexicographic `(world_tick, cognition_ordinal)`.
- internal ordinals are bounded `1..15`; ordinary final ThoughtEvents use ordinal `255`.
- v1/v2 snapshots restore all valid historical events as final ordinal `255`.
- internal event IDs use a deterministic reserved high-bit domain with explicit bounded packing of entity ID, tick and ordinal; overflow fails closed.
- only MR0 rows that actually continue cognition materialize an internal ThoughtEvent.
- intermediate event parents are the unique union of previous internal event and actual current causal event ingress (recall-token lineage and/or recalled historical-error evidence).
- final ordinary ThoughtEvent keeps its ordinary physical event ID and adds the last internal event as first parent, plus any actual final activation causal event ingress.
- internal ThoughtEvents do not create ObjectiveEvents, trace settlements, world mutation, policy eligibility, value writes or learning writes.

## Explicit non-claims

This route does not establish learned attribution, correct credit magnitude/sign, learned microstep use/stop, semantic goal/failure dimensions, planner/Q/value/world model, new memory ownership, or topology insufficiency. It only restores the existing ThoughtEvent representation/DAG across already-qualified bounded microsteps.

## Observer versioning compatibility

TA-01 historically freezes `src/se/subject_vm/thought_event_causal_ancestry.py` byte-for-byte. IT0 therefore keeps that v1 observer byte-exact and exposes the cognition-ordinal-aware current resolver from `thought_event_causal_ancestry_v2.py`. This preserves historical observer verification without weakening target integrity or rewriting old targets.
