# PRED/GEN/TOPO P0 ownership design

This study directory is a design authority, not a scientific positive result and not a runtime implementation.

SG-51 established that the existing SG-38/44 retained causal state is directly bound to concrete Action-output edges.  P0 therefore defines the ownership split required before shared-runtime prediction work begins: neutral consequence prediction must be separable from action-effect binding, both remain inside the unified Subject Graph, Objective-Fact is not reward, and topology evolution stays disabled until a fixed-topology component is independently qualified.

The next implementation must first close storage/lifecycle/checkpoint/birth semantics for prediction state and prediction error.  It must not import the historical SG-11R5 read-only scorer as an automatic policy owner.

## P0 storage/lifecycle closure

Post-SG-57 source audit closes the P0 storage question without adding shared runtime. The current SubjectVM already has reusable retained phenotype storage (`node_state`) and lifetime learned parameter deltas (`node_learned_bias_delta`, `edge_learned_forward_gate_delta`): all are checkpoint/clone identity, while birth inheritance copies only structural arrays, so acquired state/content resets.

The missing substrate is ownership, not another parameter store: the unified graph has no neutral prediction readout identity, no pre-consequence prediction commitment owner, and no coordinate-preserving prediction-error settlement owner. `node_output_port` remains Action-owned, `node_target_port` remains communication-target-owned, and realized `feedback_fact` is not a prediction buffer. Legacy `knowledge/working_memory.py::prediction_error_q` belongs to the historical knowledge owner and is not authorized as the SubjectVM prediction owner.

P0 is therefore **closed as an ownership/storage contract**. The next stage is P1 only: a default-disabled, value-free, fixed-topology prediction projection + commitment/error lifecycle inside the unified Subject Graph. P1 may reuse ordinary lifetime phenotype deltas for learned content, must reset acquired content at birth, must checkpoint any pending commitment that can affect future learning, and must keep action-effect binding/topology evolution parked.
