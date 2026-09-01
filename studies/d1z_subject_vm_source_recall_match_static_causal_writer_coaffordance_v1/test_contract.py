from __future__ import annotations
import importlib.util,json
from pathlib import Path
import numpy as np
from se.subject_vm import validate_subject_vm_config
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG

STUDY=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('static_causal_contract',STUDY/'contract.py'); assert spec and spec.loader
c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)

def test_fresh_seed_audit_is_clean_and_fixed_before_supply_read() -> None:
    a=json.loads((STUDY/'fresh_seed_audit.json').read_text())
    assert a['audit_head']=='d9442b0bb6221ad399949fb033052437b1eabebf'
    assert a['selected_family']=='138xxx' and a['selected_seeds']==list(range(138101,138165))
    assert a['selected_family_git_exact_integer_token_hits']==a['selected_family_external_result_text_exact_integer_token_hits']==0
    assert a['all_selected_seeds_unused'] is a['result_root_absent_at_audit'] is True
    assert c.FRESH_SEEDS['P1']==tuple(range(138101,138133)) and c.FRESH_SEEDS['P2']==tuple(range(138133,138165))

def test_candidate_config_keeps_mutation_off_and_match_width_exact() -> None:
    rt=c.candidate_runtime(7); st=rt.storage; assert st is not None
    validate_subject_vm_config(st.cfg)
    assert st.cfg.topology_evolution.enabled is False
    assert st.cfg.feedback_ingress.evolution.enabled is False
    assert st.cfg.feedback_plasticity.evolution.enabled is False
    assert len(c.effective_match_port_indices(st.cfg.activation))==8

def _synthetic_runtime():
    rt=c.candidate_runtime(17); st=rt.storage; assert st is not None
    # clear first row into a tiny deterministic graph
    r=0
    for name in st.structural_array_names():
        arr=getattr(st,name)
        if arr.dtype==np.bool_: arr[r]=False
        else: arr[r]=0
    st.node_input_port[r]=-1; st.node_output_port[r]=-1; st.node_trace_port[r]=-1; st.node_signal_port[r]=-1; st.node_target_port[r]=-1; st.node_prediction_port[r]=-1; st.node_recall_port[r]=-1; st.node_feedback_port[r]=-1
    st.edge_source[r]=-1; st.edge_target[r]=-1
    st.node_expressed[r,:3]=True; st.node_activation_period[r,:3]=1; st.node_activation_phase[r,:3]=[0,1,2]
    return rt

def test_relation_reader_requires_causal_reachable_eligible_locus_not_merely_same_row() -> None:
    rt=_synthetic_runtime(); st=rt.storage; assert st is not None; r=0
    port=c.effective_match_port_indices(st.cfg.activation)[0]
    st.node_input_port[r,0]=port; st.node_input_gate[r,0]=1.0
    # eligible node exists but is disconnected from reader
    st.node_plasticity_flags[r,2]|=np.uint8(LOCAL_ELIGIBILITY_FLAG); st.node_eligibility_gate[r,2]=1.0
    rec=c.static_causal_writer_coaffordance_record(st,r)
    assert rec['match_reader_node_count']==1 and rec['relation_conditionable_locus_present'] is False
    # connect reader -> eligible node with valid same-tick edge
    st.edge_expressed[r,0]=True; st.edge_source[r,0]=0; st.edge_target[r,0]=2; st.edge_forward_gate[r,0]=1.0; st.edge_delay[r,0]=0; st.edge_bandwidth[r,0]=1.0; st.edge_phase_mask[r,0]=ACTIVATION_PHASE_MASK
    rec=c.static_causal_writer_coaffordance_record(st,r)
    assert rec['relation_conditionable_node_locus_count']==1

def test_primary_requires_fact_causal_modulation_and_policy_is_sidecar() -> None:
    rt=_synthetic_runtime(); st=rt.storage; assert st is not None; r=0
    port=c.effective_match_port_indices(st.cfg.activation)[0]
    st.node_input_port[r,0]=port; st.node_input_gate[r,0]=1.0
    st.node_plasticity_flags[r,0]|=np.uint8(LOCAL_ELIGIBILITY_FLAG); st.node_eligibility_gate[r,0]=1.0
    # no feedback/modulation: relation-conditionable yes, writer primary false
    rec=c.static_causal_writer_coaffordance_record(st,r); assert rec['relation_conditionable_locus_present'] is True and rec['static_causal_writer_coaffordance'] is False
    # ordinary feedback root + modulation owner on same node creates writer affordance
    st.node_feedback_port[r,0]=8; st.node_feedback_gate[r,0]=1.0; st.node_modulation_gate[r,0]=1.0
    rec=c.static_causal_writer_coaffordance_record(st,r); assert rec['static_causal_writer_coaffordance'] is True and rec['static_causal_policy_writer_coaffordance'] is False
    st.node_output_port[r,0]=0; st.node_output_gate[r,0]=1.0
    rec=c.static_causal_writer_coaffordance_record(st,r); assert rec['static_causal_policy_writer_coaffordance'] is True

def test_target_build_rebuild_and_verify_are_exact() -> None:
    target=STUDY/'target.json'
    if not target.exists(): return
    payload=json.loads(target.read_text())
    assert payload==c.build_target(project=c.PROJECT)
    assert c.verify_target(project=c.PROJECT,target=target)['target_sha256']==payload['canonical_sha256']
    assert payload['execution_contract']['simulation_runs']==payload['execution_contract']['simulation_step_calls']==0
    assert payload['assessment']['no_prevalence_threshold'] is True and payload['assessment']['no_pool_widening'] is True
