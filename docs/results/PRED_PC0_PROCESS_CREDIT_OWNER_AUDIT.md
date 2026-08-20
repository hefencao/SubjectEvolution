# PRED-PC0 multi-source process-credit owner audit

## Question

Can the current SubjectEvolution owners support process supervision of individual request/prediction/ThoughtEvent steps, and which smallest missing operation must be added before Goal-driven learning is experimentally meaningful?

## Source-first findings

### 1. Cognition identity already exists

`SubjectVMThoughtEventArena` stores immutable event ID, world tick, same-tick cognition ordinal and parent DAG metadata. PRED-IT0 has already qualified ordered internal ThoughtEvent materialization. A process assessor therefore does **not** need a second cognition-memory owner.

### 2. Objective/self-teacher evidence already exists

Prediction settlement retains predicted, realized and error vectors keyed by event identity. This can later support time-separated self-assessment without an answer supplied by a human teacher.

### 3. Other-entity/knowledge assessor provenance already exists

`KnowledgeVerificationCreditAudit` emits receiver identity, `source_subject_id`, signed predictive quality, evidence and delay after locally realized outcome checks a transferred copy. `commit_knowledge_verification_interest()` maps that evidence back to the current social relation and updates source reliability. This is evidence that “teacher reliability is itself learnable” already has an owner outside SubjectVM process credit.

### 4. Manual/task teacher is missing only as a generic cognition-assessment ABI

There is no generic record binding an external/task-specific score to one ThoughtEvent/request/prediction identity while preserving assessor provenance/evidence/horizon. Study-specific reward/observer code should not become the permanent interface.

### 5. Exact step-local learning carrier is the real missing operation

Current local eligibility is one node/edge carrier state per subject. Internal microsteps in current v0.197 can mark eligibility; same-tick later activations add to the same carrier and reset age. Ordinary feedback-plasticity writes are suppressed during an internal microstep, then later feedback consumes the aggregate prior carrier. This is correct for distributed delayed learning but cannot distinguish “score request #2 positively, prediction #3 negatively” after both touched overlapping graph paths.

This owner gap is **not** solved by extending eligibility lifetime, walking the full ThoughtEvent DAG with a terminal reward, or storing historical whole-network snapshots.

## Minimal admitted mechanism direction

Admit only a bounded, default-off **process-training eligibility snapshot/credit binding**:

- capture the step-local eligibility contribution, not a full graph state/path;
- bind it to an existing ThoughtEvent cognition identity and assessed aspect;
- permit training-only deterministic/external process supervision to apply a bounded signed assessment to that exact contribution;
- keep assessor source/provenance/evidence/confidence/horizon auditable;
- do not place assessor score in ThoughtEvent core or declare it subject truth;
- do not alter ordinary terminal feedback semantics when disabled.

Other-entity/knowledge/self assessor evidence may share the assessment record format, but it is not automatically authoritative direct reward. Learned source reliability / graph interpretation remains a later capability.

## Why this is admitted under the new-mechanism gate

**Mechanism kind:** training middleware / bounded credit carrier.

**Unexplained observation:** PRED-LS0 can learn only because the fixture directly makes request itself generate signed consequence; complex Goal learning needs different scores for several cognition steps. Existing aggregate eligibility cannot preserve which same-tick step earned a later score.

**Existing mechanisms inadequate:** ThoughtEvent identity is available, and internal eligibility exists, but eligibility contributions from successive cognition steps share one carrier. Delayed terminal feedback or a generic score therefore cannot be bound exactly to one request/prediction step without extra bounded step-local credit state.

## Forbidden expansions

Do not add a TeacherNetwork, semantic reward/Goal/Q owner, planner, second memory, full execution-history log, persistent graph snapshot, Desire owner or topology mutation. Do not treat a learned/self/social assessor as infallible.

## Next study boundary

The first qualification should compare correct process binding against terminal-only, shuffled-process and process-cut controls with reciprocal step/task recoding. Use a deterministic task-specific assessor first; Goal formation remains out of scope until this substrate is supported.
