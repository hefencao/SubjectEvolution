"""SG-12 minimal diagnostic: global mean modulation ownership coupling.

The current feedback-plasticity owner routes feedback when any expressed graph
feedback path receives a nonzero carrier, then uses mean(expressed node_state)
as the endogenous modulation scalar.  This diagnostic asks whether adding only
role-neutral own-Action feedback readers can therefore create learning from an
objective event whose fact deltas are exactly zero.

No runtime semantics are changed.  Both arms use identical policy/config/graph
capacity and the same ordinary sampled Action event.  The augmented arm adds
8 output-disconnected Action-one-hot reader nodes, one per Action.  Those nodes
have no output, no local plasticity and no edge path into the Action logits.
"""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..policy import Action
from ..subject_vm import OP_LINEAR, SubjectVMRuntime
from ..subject_vm.config import validate_subject_vm_config
from .subject_vm_short_paired_study import _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    _decide, _event_ids, _inputs, _objective_batch, _policy, _subject_vm_config,
    Parameters as G0Parameters,
)
from .subject_vm_value_action_context_generalization_g4 import BASE_CONFIG, _configure_graph

SCHEMA = "se-subject-vm-global-modulation-ownership-diagnostic-g12-v1"
SEED = 23001
SUBJECTS = 8
ACTION_READER_NODES = tuple(range(8))


def _config(base: Any) -> Any:
    svm = _subject_vm_config(base, G0Parameters(seeds=(SEED,)), "intact")
    svm = replace(svm, feedback_ingress=replace(svm.feedback_ingress, max_ingress_paths=9))
    validate_subject_vm_config(svm)
    return replace(base, run=replace(base.run, seed=SEED), policy=replace(base.policy, temperature=1.0), subject_vm=svm)


def _arm(*, action_readers: bool) -> dict[str, Any]:
    base=load_config(BASE_CONFIG); cfg=_config(base); svm=cfg.subject_vm
    rows=np.arange(SUBJECTS,dtype=np.int32)
    entity_ids=np.arange(SEED*100_000+1,SEED*100_000+1+SUBJECTS,dtype=np.uint64)
    subject_ids=np.arange(SEED*1_000_000+1,SEED*1_000_000+1+SUBJECTS,dtype=np.uint64)
    runtime=SubjectVMRuntime.initialize(svm,entity_capacity=SUBJECTS,active_rows=rows,entity_ids=entity_ids,subject_ids=subject_ids)
    _configure_graph(runtime,rows,action_a=int(Action.MOVE_RESOURCE),action_b=int(Action.MOVE_SOCIAL))
    storage=runtime.storage; assert storage is not None
    if action_readers:
        for node, action in zip(ACTION_READER_NODES, range(len(Action)), strict=True):
            storage.node_expressed[rows,node]=True
            storage.node_operator_id[rows,node]=np.uint16(OP_LINEAR)
            storage.node_activation_phase[rows,node]=np.uint16(0)
            storage.node_feedback_port[rows,node]=np.int16(action)
            storage.node_feedback_gate[rows,node]=np.float32(1.0)
    storage.validate_internal()

    policy=_policy(cfg); tick=10
    storage.node_state[rows]=np.float32(0.0)
    activation=runtime.activate(rows=rows,input_values=_inputs(np.ones(SUBJECTS,dtype=np.float32),SUBJECTS),tick=tick,output_width=len(Action),contribution_trace_rows=rows)
    decision=_decide(policy,cfg,runtime,rows,entity_ids,tick=tick,seed=SEED,potentials=activation.action_potentials)
    eligibility=runtime.commit_policy_decision_eligibility(rows=rows,sampled_actions=np.asarray(decision.action,dtype=np.int16),logits=np.asarray(decision.logits,dtype=np.float32),action_mask=np.asarray(decision.action_mask,dtype=bool),temperature=float(cfg.policy.temperature),tick=tick)
    if eligibility is None: raise AssertionError("G12 requires sampled-policy eligibility")
    before=storage.edge_learned_forward_gate_delta[rows,:2].astype(np.float64).copy()
    zero=np.zeros(SUBJECTS,dtype=np.float32)
    runtime.commit_objective_events(_objective_batch(runtime,tick=tick,event_ids=_event_ids(SEED,"g12-zero-objective",1,SUBJECTS),actions=np.asarray(decision.action,dtype=np.int16),probabilities=np.asarray(decision.probability,dtype=np.float32),outcome=zero))

    storage.node_state[rows]=np.float32(0.0); tick+=1
    feedback_activation=runtime.activate(rows=rows,input_values=_inputs(None,SUBJECTS),tick=tick,output_width=len(Action),contribution_trace_rows=rows)
    batch=feedback_activation.feedback_plasticity
    if batch is None: raise AssertionError("G12 expected feedback-plasticity batch")
    after=storage.edge_learned_forward_gate_delta[rows,:2].astype(np.float64).copy()
    delta=after-before
    selected=np.asarray(decision.action,dtype=np.int16)
    return {
        "arm":"eight-action-feedback-readers" if action_readers else "value-feedback-only-control",
        "sampled_actions":[int(v) for v in selected.tolist()],
        "initial_logits":np.asarray(decision.logits,dtype=np.float64).tolist(),
        "objective_fact_delta_is_exact_zero":True,
        "feedback_routed_rows":int(np.count_nonzero(batch.feedback_routed)),
        "modulation":np.asarray(batch.modulation,dtype=np.float64).tolist(),
        "modulation_abs_mean":float(np.mean(np.abs(batch.modulation),dtype=np.float64)),
        "expressed_node_count":int(np.count_nonzero(storage.node_expressed[rows[0]])),
        "feedback_tick_expressed_state_sum_first_row":float(np.sum(storage.node_state[rows[0],storage.node_expressed[rows[0]],0],dtype=np.float64)),
        "feedback_tick_expressed_states_first_row":storage.node_state[rows[0],storage.node_expressed[rows[0]],0].astype(np.float64).tolist(),
        "updated_edges":int(np.sum(batch.updated_edges,dtype=np.uint64)),
        "learned_edge_delta_abs_sum":float(np.sum(np.abs(delta),dtype=np.float64)),
        "action_reader_nodes_have_no_output_ports":bool(np.all(storage.node_output_port[rows[:,None],np.asarray(ACTION_READER_NODES)[None,:]]<0)) if action_readers else True,
    }


def run(output: str|Path|None=None) -> dict[str,Any]:
    control=_arm(action_readers=False); augmented=_arm(action_readers=True)
    # Readers do not exist at the decision tick as active feedback (no prior event),
    # so the ordinary sampled decision must remain exactly matched.
    logits_match=bool(np.array_equal(np.asarray(control['initial_logits']),np.asarray(augmented['initial_logits'])))
    actions_match=control['sampled_actions']==augmented['sampled_actions']
    qualified=bool(logits_match and actions_match and control['modulation_abs_mean']==0.0 and control['learned_edge_delta_abs_sum']==0.0 and augmented['modulation_abs_mean']>0.0 and augmented['learned_edge_delta_abs_sum']>0.0)
    report={"schema":SCHEMA,"status":"QUALIFIED-GLOBAL-MEAN-MODULATION-OWNERSHIP-COUPLING" if qualified else "NOT-QUALIFIED","shared_runtime_changed":False,"same_initial_policy_decision":bool(logits_match and actions_match),"control":control,"augmented":augmented,"diagnostic_claim":"A non-value own-Action feedback reader can route zero-objective feedback and contribute to mean(expressed node_state), producing lifetime parameter updates despite exact-zero objective fact deltas." if qualified else None}
    if output is not None: _write_json(Path(output).resolve(),report)
    return report


def main()->None:
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--overwrite',action='store_true');a=p.parse_args();out=Path(a.output).resolve()
    if out.exists() and not a.overwrite: raise FileExistsError(out)
    print(json.dumps(run(out),indent=2))
if __name__=='__main__':main()
