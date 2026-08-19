# PRED-MS0 bounded cognitive microstep — owner/source audit

状态：**NEW-MECHANISM ADMISSION JUSTIFIED / IMPLEMENTED_NOT_RUN**。

## Observation

QE0 produces a valid Shared Recall Request at activation end. QC0 can transport that request to the next ordinary world tick, but ordinary production has no same-world-tick consumer. The user clarified that this post-world delay is not itself a failure: environment change during unfinished thought is normal. The engineering question is whether a bounded internal cycle is cheap enough to implement relative to a separate timescale-sufficiency audit.

## Existing owners

Already present:

- LRQ0 Shared ThoughtEvent Recall request/selector;
- RBW0 multi-coordinate recall ingress;
- FEI0 historical prediction-error ingress;
- QE0 graph-token request emission;
- QC0 next-tick fallback carry;
- fixed-topology Subject Graph activation + retained `node_state`;
- ordinary Simulation policy/world commit after SubjectVM action-potential computation.

Missing only:

> a bounded scheduler that consumes QE0-emitted request and invokes existing Shared Recall + existing Subject Graph again before returning action potentials to policy.

No second memory/query network is required.

## Minimal implementation

`SubjectVMCognitiveMicrostepConfig` is nested under existing ThoughtEvent recall config and default-disabled. Enabled route requires graph-token request emission, latent-token Shared Recall, bounded `max_microsteps in [1,4]`, and previous-recalled-event exclusion.

The Simulation SubjectVM adapter runs ordinary activation once. If it emits a requested LRQ0 request, it may perform up to the configured number of internal activations at the same `simulation.tick`. Intermediate activations:

- reuse identical current physical input values;
- may read different recalled ThoughtEvent content;
- preserve graph node/retained state;
- suppress eligibility marking + feedback plasticity writes;
- do not stage legacy physical-cost batches;
- discard pending transient activation metadata before another internal step;
- do not commit ObjectiveEvent/ThoughtEvent or world state.

Only final activation metadata remains pending for normal policy/ObjectiveEvent commit. Runtime keeps an ephemeral `last_cognitive_microstep_trace` with executed step count, requested/selected row counts, stop reason, budget exhaustion and wall time. This trace is diagnostics, not memory.

## Why a separate cognitive-timescale audit is not required first

The new scheduler is a small adapter over existing owners and is cheaper than constructing a broad environment/tick-sufficiency study merely to decide whether to implement it. MS0 therefore tests the implementation directly and reports computational overhead observationally. Later experiments can decide when/how much to use it.

## Non-goals

No claim or owner is added for planner/Q/value, semantic goal/failure state, persistent intermediate ThoughtEvent memory, learned stop/depth controller, candidate target/argument representation, relation network, new world model or topology evolution. `TOPO-T0` remains blocked.

## Diagnostic source finding

Diagnostic `71701..71704` (excluded from formal evidence) consistently exercises the admitted owner composition: initial QE0/LRQ0 failure selection, one same-world-tick internal Shared Recall selection to the frozen target, no repeated eligibility/plasticity writes, early stop when the target emits no further request, and explicit budget exhaustion when a controlled target is given another historical-error sidecar. No new owner or scheduler semantic was needed after admission.

Observed wall-clock overhead is approximately linear with the one additional activation in this small fixture and remains a reporting field rather than a scientific gate. This supports freezing the direct implementation for formal development instead of constructing a broader timing-sufficiency audit first.
