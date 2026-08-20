# Goal-driven cognition alignment

> **LINE-SCOPED ALIGNMENT AUTHORITY.** Required for PRED / deep-cognition work after PRED-LS0. This document refines the meaning of request/stop and Goal without adding a semantic Goal owner. Desire is recorded here only as a parked hypothesis.

状态：**PRED-GOAL-R0 ARCHITECTURE REVIEW ACTIVE / NO SUCCESSOR EXPERIMENT AUTHORIZED**。

## 1. Why PRED-LS0 is not a cognition-control qualification

PRED-LS0 remains valid evidence for a narrow carrier fact: an existing graph-token request coordinate can be changed by existing local eligibility + delayed feedback plasticity. Its training fixture, however, makes the consequence conditional on the request itself: request in one visible context receives `+1 Resource0`, request in the reciprocal context receives `-1 Resource0`, and no-request receives zero. This directly teaches a binary gate. It does **not** establish that another cognitive step advances a task, serves a persistent Goal, or should stop because a Goal is satisfied.

Therefore:

- keep the frozen LS0 target/raw/result unchanged;
- keep its carrier-plasticity result as bounded mechanism evidence;
- do not use LS0 as evidence that useful cognitive continue/stop has been learned;
- do not proceed directly from LS0 to a natural-task microstep-benefit study until Goal-driven cognition is specified.

## 2. Request is a low-level cognitive-operation ABI, not a semantic continue bit

The existing QE0 request adapter remains useful. A graph-produced token supplies:

- a request-control carrier;
- a latent query token and coordinate mask;
- provenance-only `request_source`.

The threshold is an execution boundary only. `requested=false` means **no next Shared Recall operation is currently emitted**. It must not be interpreted as a qualified semantic statement such as “the subject has decided thinking is complete.”

MS0 may still operationally stop its bounded scheduler when no request is present. That is a runtime termination condition, not a learned cognitive-stop claim.

## 3. Goal is not a new owner, but it is not merely an arbitrary token either

Do not add `GoalNetwork`, a fixed goal coordinate, a goal bit, a planner/Q owner, or a second memory owner.

A candidate Goal is instead a graph-produced latent cognitive state that acquires all of the following **dynamical properties**:

1. **persistence / addressability** — it survives as an ordinary ThoughtEvent or related latent state in the existing arena;
2. **recurrent causal re-entry** — later cognition repeatedly retrieves or reconstructs it through Shared Recall/query rather than only retaining it passively;
3. **constraint on solving** — its re-entry changes solver/predictor state or later Action toward a delayed task consequence;
4. **completion sensitivity** — once the task state makes the latent objective satisfied, invalid, or obsolete, recurrent Goal-driven re-entry/request should fall away without a study-supplied `goal_satisfied` label;
5. **counterfactual necessity** — cutting the candidate Goal memory/re-entry route should selectively impair tasks that require its persistence while preserving matched immediate-reactive controls.

The label “Goal” is therefore an observer interpretation of a learned causal role, not a token schema field.

## 4. Goal and request/stop should be learned together

The intended causal shape is:

```text
transient observation / task cue
        -> graph-produced latent Goal candidate
        -> ordinary ThoughtEvent persistence
        -> later Shared Recall / reconstruction
        -> solver / predictor transformation
        -> content-bearing next request when more cognition is useful
        -> bounded microstep / later cognition
        -> Action / world consequence
        -> process assessment of the request/prediction/intermediate cognition
        -> step-local credit to the routes that earned that assessment
        -> terminal/world outcome calibrates the trajectory and assessor reliability
```

A meaningful stop is then not trained with `stop = reward` or `request = punishment`. It emerges when the current latent/task state no longer produces a useful Goal-conditioned next operation. Operational no-request may be the final scheduler signal, but its learning cause should come from assessed downstream cognition/task evidence rather than direct request-contingent shaping.

**Process-credit correction:** do not make distant terminal consequence the primary teacher for every prior Goal/request step. Process assessment should score the individual request, prediction and intermediate ThoughtEvent that earned evidence; terminal outcome remains trajectory calibration/residual evidence. The authoritative teacher/credit boundary is `PROCESS_CREDIT_TEACHER_ALIGNMENT.md`.

## 5. Prediction and General Solver should couple through shared latent state, not collapse into one owner

Preserve a functional distinction:

- **Prediction**: directed conditional/consequence transformation — candidate condition/state/action -> possible result / residual / failure evidence.
- **General Solver**: iterative latent-state transformation — recall, diffusion, constraint propagation, recombination and intermediate-solution formation.

They should be deeply coupled through the same Subject Graph / ThoughtEvent / Shared Recall substrate:

```text
Goal / current latent state
        -> General Solver
        -> candidate condition/query
        -> Prediction
        -> predicted consequence/residual
        -> General Solver
        -> next latent state / query / Action
```

Do not create predictor-local or solver-local memory networks. `request_source` remains provenance-only and cannot alter Shared Recall semantics.

## 6. Goal formation must be selected by task structure, not semantic bias

A future Goal qualification should use tasks where success structurally requires latent persistence and re-entry, for example:

- an early target/cue disappears before the required later Action;
- one or more distractor/intermediate states intervene;
- a useful intermediate operation depends on the remembered target/constraint;
- the final objective consequence is delayed enough that a purely current-observation mapping cannot solve the task;
- target/context identities are reciprocally recoded so an observer cannot identify a fixed semantic goal coordinate;
- request/no-request itself has no direct reward or punishment;
- no `goal`, `subgoal`, `satisfied`, correct query, correct ThoughtEvent id, or correct Action label is supplied to the learner.

The first useful evidence should discriminate:

- mere memory availability from recurrent Goal use;
- Goal-driven cognition from fixed reactive mapping;
- useful request from arbitrary extra compute;
- completion-conditioned cessation from threshold saturation or budget exhaustion.

## 7. Goal may require multiple ThoughtEvents before it requires a wider token

The current fixed-width ThoughtEvent token may eventually be a bandwidth bottleneck when final Goal, current subgoal, constraint, prediction and unresolved intermediate state must coexist. Do not immediately solve that by widening token width or creating semantic slots.

Existing IT0 already permits multiple ordered same-tick ThoughtEvents. Prefer testing whether multiple addressable ThoughtEvents / DAG nodes can carry distinct task-relevant latent items. Admit multi-item parallel output or wider token semantics only after a concrete capacity failure remains under the existing arena.

## 8. Desire is recorded but parked

Desire is **not** an active implementation or experiment target.

Working hypothesis only: Desire may be better modeled as a long-lived distributed attractor / learned activation bias in the General Solver or unified graph — a pattern with high cross-context activation probability and broad causal reach that biases which Goals form. A ThoughtEvent can expose that bias, but Desire need not be a persistent explicit memory item in the same way a task Goal is.

Do not add a Desire owner, semantic Desire port, dedicated Desire memory, or Desire qualification panel now. Revisit only if Goal-driven complex-task competence leaves an unexplained cross-task preference / goal-selection gap.

## 9. Current admission boundary

No new runtime mechanism is admitted by this alignment review. Existing owners remain:

- Shared ThoughtEvent arena and latent tokens;
- LRQ0/RBW0 Shared Recall query/read;
- QE0 graph-token request emission ABI;
- MS0/MR0 bounded/selective cognition execution;
- IT0 intermediate ThoughtEvent persistence;
- existing eligibility / delayed feedback plasticity.

The next implementation, if any, must first close the process-credit addressability gap described in `PROCESS_CREDIT_TEACHER_ALIGNMENT.md`: existing aggregate local eligibility is not an exact identity-bound carrier for separately scored cognition steps. Until that bounded training substrate is qualified, do not run a Goal qualification and do not add Goal/stop/controller/Q/planner/value/topology owners.
