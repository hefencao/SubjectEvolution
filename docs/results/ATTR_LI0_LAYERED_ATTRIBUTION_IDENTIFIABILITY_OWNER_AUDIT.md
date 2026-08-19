# ATTR-LI0 layered attribution identifiability — owner/source audit

## Observation

ATTR-IE0 already connects deeper internal cognition to the existing distributed eligibility → delayed-feedback credit substrate. The post-ATTR-IE0 LA0/R1 review records a different residual problem: ordinary and internal processing depths are parallel causal paths inside one early/late stage, and requiring each subdepth coefficient to independently reverse sign is stronger than SG-44's distributed stage-attribution claim.

The new question is therefore **identifiability**, not a missing attribution owner.

## Existing owners are sufficient

No shared runtime mechanism is added. ATTR-LI0 reuses:

- SG-38 robbery physics and REST/SIGNAL recoding;
- SG-44 causal-world reversal and distributed sampled-policy eligibility semantics;
- LRQ0/QE0/MS0 for one same-tick internal recall;
- ATTR-IE0 internal eligibility participation;
- ordinary delayed feedback plasticity as the only learned-write owner.

## Study wiring correction discovered during diagnostic

A selector hit is not graph ingress. The first draft staged a carried LRQ0 request but failed to restore SG-38's `node_recall_port/gate` on the transient stage carrier after `_reset_episode()`; the root event was selected but its token never entered the graph, so no QE0 request was emitted. The fix reuses the existing SG-30/SG-38 `_set_stage_recall` fixture before `Simulation.step()` and clears it afterward.

Likewise, ordinary stage context must remain a **real causal input** through the internal activation. A plain `OP_LINEAR` context node is recomputed to zero on the microstep; ATTR-LI0 therefore uses the already-existing `OP_RETAINED_LINEAR` with retention 1.0. Episode reset clears node state, so this retention is same-episode only. This makes ordinary retained context and internal recall two genuine parallel inputs to the final sampled Action; no cross-activation policy Jacobian is fabricated.

## Why post-training ablation is observer-only

Training-time cuts allow the remaining path to compensate. ATTR-LI0 therefore trains one intact model and clones the same trained simulation state for post-training probes. It temporarily zeroes learned deltas on ordinary edges 0..3, internal edges 10..13, or both. Signed ablation effects are reported as functional depth observers; their signs are **not** qualification gates.

The qualification remains on early/late **combined** causal reweight, physical behavior, inherited SG-44 controls, internal participation, and exact microstep/ablation integrity.

## Execution engineering

Diagnostic runs exposed long-lived Python-process resource accumulation across repeated Simulation/clone records. Individual records remain ~7–10 seconds, while one long process progressively slows. Formal runner therefore uses subprocess-per-record isolation with explicit bounded `--max-workers`; this changes execution lifecycle only, not record semantics.

## Non-claims

ATTR-LI0 does not rehabilitate prior LA0/R1 negatives, require ordinary/internal same-sign credit, add a selected-locus attribution owner, or qualify arbitrary-depth correct attribution, learned microstep use/stop, value/Q/planner, new memory, world model, or topology change.
