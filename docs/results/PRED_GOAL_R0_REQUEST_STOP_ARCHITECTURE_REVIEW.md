# PRED-GOAL-R0 request/stop architecture review

## Review trigger

PRED-LS0 froze an 8/8 development result for a bounded request/stop carrier. Subsequent architecture review rejects using that result as useful cognition-control evidence. The issue is not statistical instability: the fixture itself teaches the binary request gate directly through request-contingent signed consequences.

## Source finding

`subject_vm_prediction_learned_request_stop.py` defines the learning consequence as:

- if no request: `0`;
- if request in the recoded beneficial context: `+1 Resource0`;
- if request in the reciprocal harmful context: `-1 Resource0`.

The existing delayed feedback/plasticity owner then updates the two context->request edges. This is a valid carrier-plasticity assay, but it does not make the extra cognitive step causally necessary for the reward. The learner can solve the fixture by learning the request bit itself.

QE0/MS0 are different layers and remain valid bounded substrate:

- QE0 emits a normal Shared Recall Request from graph-produced token state;
- MS0 consumes an active request through existing Shared Recall + Subject Graph and uses no-request as a bounded scheduler termination condition;
- neither substrate assigns semantic Goal or semantic stop meaning.

## Reclassification

Frozen PRED-LS0 target/raw/result are not changed or rescored.

The accepted interpretation becomes:

> existing local eligibility and delayed feedback plasticity can change an existing graph-token request carrier under direct request-contingent instrumental consequences.

It is **not** accepted as evidence for:

- useful learned cognitive continue/stop;
- Goal satisfaction detection;
- learned cognitive depth;
- natural-task benefit;
- planner/Q/value ownership.

## Goal-driven replacement question

The next architecture question is not “can a request bit be reinforced?” It is:

> Can a graph-produced latent state become a persistent, addressable, recurrently re-entered task constraint whose continued use improves delayed task outcome and whose re-entry/request naturally falls away when the task state makes that constraint satisfied or obsolete?

A future assay must not reward/punish request directly and must not supply `goal`, `satisfied`, correct recall event, correct query, or correct Action labels.

## Request/stop semantics after review

- `request`: low-level ABI indicating that the current graph has emitted a next Shared Recall cognitive operation with content-bearing query state.
- `requested=false`: operational absence of such a request at that moment.
- scheduler stop: runtime termination when no request remains or budget is exhausted.
- learned cognitive stop: **unqualified** until no-request is shown to arise from Goal/task state under downstream objective consequences rather than direct request shaping or threshold saturation.

## Prediction / solver boundary

Prediction remains a directed condition->consequence transformation; the General Solver remains iterative latent-state transformation / recall / diffusion / constraint propagation. They should share Subject Graph, ThoughtEvent and Shared Recall state rather than own separate memories. Goal-like latent state can causally coordinate both.

## Desire

Desire is parked as hypothesis only. Current working interpretation is a distributed long-lived attractor / activation bias that affects Goal formation across contexts. No Desire owner, port, memory or experiment is authorized because it does not currently unlock a comparably important neural capability gap.

## Decision

Reopen the active PRED line as `PRED-GOAL-R0` architecture review. Do not authorize a successor experiment yet. First complete task-identifiability and delayed-credit owner review for Goal persistence/re-entry/completion-sensitive cessation using existing owners.

## Existing-owner delayed-credit audit

Source review distinguishes representation/re-entry from learning credit:

- ThoughtEvent token retention is already bounded but configurable, and recalled/causal parents are stored in the existing ThoughtEvent DAG;
- a recalled historical event can become a parent of a later ThoughtEvent, so recurrent causal re-entry has an existing representational owner;
- local eligibility horizons are configurable and sampled-policy ancestry can mark graph parameters that causally influence the current policy decision;
- `apply_distributed_feedback_plasticity()` explicitly consumes prior local/policy eligibility and does not consult historical event identity, target identity or the ThoughtEvent DAG.

Therefore an end-of-task consequence does not automatically walk backward through historical ThoughtEvent ancestry to the original cue->Goal formation parameters. Goal learning may still be possible without a new owner if useful Goal re-entry repeatedly refreshes the relevant recall/solver/Action routes within the eligibility horizon. The earliest Goal formation route may remain outside that horizon.

This is now the most important unresolved owner question. Do **not** add a DAG credit walker, long-horizon selector or dedicated Goal learner yet. A future task should first measure whether recurrent Goal re-entry plus existing local eligibility is sufficient. Only a concrete failure after that composition can admit a new credit mechanism.
