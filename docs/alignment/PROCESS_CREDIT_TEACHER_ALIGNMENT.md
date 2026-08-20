# Multi-source process assessment and cognition credit alignment

> **LINE-SCOPED ALIGNMENT AUTHORITY.** Required for PRED / Goal-driven cognition work after PRED-GOAL-R0. This document governs how request, prediction, Goal/subgoal updates and other ThoughtEvents may receive training credit. It does not introduce a permanent Teacher owner or semantic reward port.

状态：**PRED-PC0 PROCESS-CREDIT ARCHITECTURE REVIEW ACTIVE / NO QUALIFICATION RESULT YET**。

## 1. Why terminal-only credit is insufficient for complex cognition

PRED-LS0 proved only that an existing request carrier is plastic under a study fixture that directly made `request -> +Resource0/-Resource0` by visible context. That is useful mechanism evidence but a poor model of complex learning: the study itself already knows whether the request should be reinforced.

For a multi-step cognitive trajectory, a distant terminal consequence alone leaves request choice, prediction quality, intermediate constraint updates, Goal maintenance and branch selection entangled. Do not solve this primarily by lengthening one eligibility trace or by walking the ThoughtEvent DAG with one terminal scalar. The preferred learning boundary is **process assessment**: score the cognitive steps that actually earned evidence, while terminal outcome calibrates the overall assessor/trajectory rather than serving as the only teaching signal.

## 2. Teacher is a role/protocol, not one permanent network

No `TeacherNetwork`, permanent centralized critic, semantic reward owner or fixed Goal/Q owner is admitted.

A process assessment may originate from multiple sources:

1. **objective/world evidence** — realized physical facts, prediction settlement, constraint satisfaction or other directly checkable evidence;
2. **other entities / propagated knowledge** — social or transferred process knowledge whose source identity and later verification remain visible;
3. **self-assessment** — the subject's own graph, preferably separated from the producing step by later evidence, another branch/path, or another time point;
4. **manual / task-specific teacher middleware** — training-only scaffold used to establish the substrate and provide deterministic or external-model process supervision.

The manual teacher is not the intended final source of intelligence. It should progressively become an evaluation/transport scaffold while objective evidence, other entities/knowledge and self-assessment supply process evidence.

## 3. Preserve provenance, confidence and horizon; do not collapse all teachers into one authoritative scalar

A process-assessment record must be able to identify at least:

- target subject / entity;
- target cognition identity — normally a ThoughtEvent identity plus cognition ordinal; request or prediction assessments additionally state the assessed aspect;
- assessor source kind and, when applicable, assessor subject/source identity;
- bounded score vector or task-specific assessment payload;
- evidence/confidence weight as evidence, not guaranteed truth;
- assessment tick and evaluation horizon/delay;
- optional evidence/provenance event identity.

Different assessor sources must remain distinguishable. A social/knowledge source with confidence `0.8` is not silently converted into the same authority as a deterministic physical check. Source reliability may itself be learned from later evidence.

## 4. Existing reusable substrate found by source audit

Current code already supplies important pieces:

- `SubjectVMThoughtEventArena` gives immutable event IDs, tick, cognition ordinal and parent DAG metadata;
- PRED-IT0 gives same-tick internal ThoughtEvent identity/order so individual cognition steps are addressable;
- prediction settlement stores predicted / realized / error evidence keyed by trace event identity, providing a natural time-separated self-supervision source;
- `KnowledgeVerificationCreditAudit` already records `source_subject_id`, signed prediction quality, evidence/confidence and delay after a transferred knowledge copy is checked against later local outcome;
- social interest currently consumes that knowledge-verification audit, demonstrating that assessor/source reliability can be updated from later evidence;
- existing feedback plasticity can change graph parameters from local eligibility and routed feedback without a Q/planner owner.

These pieces should be reused rather than replaced by a new teacher memory, critic or reward network.

## 5. The remaining credit-addressability gap

Current local eligibility is one bounded node/edge carrier state per subject. Repeated activations or microsteps add/refresh the same carrier and reset its age. Current v0.197 runtime permits internal microsteps to mark local eligibility but suppresses ordinary feedback-plasticity writes during the internal step; later feedback can therefore see a mixture of contributions from several cognition steps.

That is adequate for distributed delayed learning, but it is not an exact process-supervision address: a later assessor saying “request step #2 was useful, prediction step #3 was wrong” cannot, from the aggregate carrier alone, identify which per-step eligibility contribution earned each score.

Do not reinterpret this as a need to store a full historical network execution path in ThoughtEvent memory. The smallest admissible direction is a **bounded ephemeral/process-training credit carrier** that preserves only the step-local eligibility contribution long enough to bind an assessment to its cognition identity. Persistent full-network snapshots remain forbidden.

## 6. Direct teacher supervision versus endogenous evidence

Training-time manual/task-specific teacher middleware may directly supervise a step-local carrier because its purpose is analogous to process distillation. This must be explicit and default-off.

Other-entity, knowledge and self-assessment signals are not automatically trusted scalar rewards. They enter with provenance/evidence/confidence and should eventually be interpreted by learned graph routes or source-reliability mechanisms. In particular, a subject must not be allowed to generate a prediction and immediately self-certify the same state without independent/time-separated evidence.

Preferred self-teacher patterns include:

- prior prediction -> later realized world fact -> prediction-quality assessment;
- solver candidate -> separately evaluated prediction/constraint path -> process assessment;
- present candidate -> historical/frozen evidence or alternate branch -> assessment.

## 7. Process credit should target cognitive aspects, not semantic Goal labels

Initial assessable aspects may include:

- ThoughtEvent / solver-step usefulness;
- Shared Recall request usefulness or information gain;
- prediction correctness;
- prediction relevance to the current solving trajectory;
- intermediate constraint/subgoal progress.

Do not require or inject a `goal=true`, `correct_subgoal`, `correct_query`, semantic reward or fixed Goal coordinate. Goal remains an observer interpretation of persistent/recurrent causal latent state. A Goal candidate should become learnable because it repeatedly produces useful assessed cognition, not because middleware labels that token as Goal.

## 8. Relationship to terminal outcome

Terminal objective outcome remains important, but its primary long-horizon roles are:

- trajectory-level success/failure evidence;
- calibration of teacher/source reliability;
- detection of systematically misleading process assessors;
- residual credit for consequences not locally assessable.

Do not require terminal outcome to be the only source that propagates all the way back to Goal formation. Conversely, do not let a process assessor become self-sealing: if high process scores systematically predict poor terminal/world outcomes, assessor reliability must be revisable.

## 9. Required first qualification before Goal experiments

Before a Goal qualification, establish a bounded process-credit component with at least these controls:

- **process-credit arm** — correct step-local assessor scores bind to the step that earned them;
- **terminal-only arm** — matched terminal information without step-local binding;
- **shuffled-process arm** — same score distribution bound to the wrong cognition identity;
- **process-cut arm** — assessment records remain observable but cannot change learned graph parameters.

A useful result must show that correct identity binding matters; merely exposing the same score magnitudes is insufficient. Reciprocal task/step recoding should rule out fixed edge/step semantics.

This first qualification may use a deterministic task-specific scorer so a negative result is not confounded with an unreliable learned assessor. Learned external teachers and self-teachers come only after the process-credit carrier itself is identifiable.

## 10. Desire remains parked

Desire stays `PARKED_HYPOTHESIS_ONLY`. No Desire owner, semantic port, memory or experiment is admitted by process-credit work. Revisit only after Goal-driven complex-task learning exposes a persistent cross-task preference/Goal-selection residual.
