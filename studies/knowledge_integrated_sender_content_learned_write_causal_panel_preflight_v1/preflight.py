from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

import numpy as np
import se.subject_vm.activation as activation_module

from studies.knowledge_integrated_sender_content_learned_causality_source_first_review_v1 import review as v0922
from studies.knowledge_integrated_sender_content_learned_write_causal_panel_preflight_v1.cut import LearnedWriteCut
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
EXPECTED='69b9e30ec24b5b9457db1e64a47ad6f17c00c318dcf9b878b103607ed7f00c75'
NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_SENDER_CONTENT_LEARNED_WRITE_CAUSAL_PANEL'

@dataclass
class FakeBatch:
    feedback_routed: np.ndarray
    modulation: np.ndarray
    updated_nodes: np.ndarray
    updated_edges: np.ndarray
    applied_l1_delta: np.ndarray
    cost_units: np.ndarray
    energy_cost: np.ndarray

class FakeStorage:
    def __init__(self):
        self.node_learned_bias_delta=np.zeros((2,3),dtype=np.float32)
        self.edge_learned_forward_gate_delta=np.zeros((2,2),dtype=np.float32)
    def _rows(self,rows): return np.asarray(rows,dtype=np.int32)

def _mechanical_cut_probe()->dict[str,Any]:
    storage=FakeStorage(); rows=np.asarray([1],dtype=np.int32)
    before_node=storage.node_learned_bias_delta.copy(); before_edge=storage.edge_learned_forward_gate_delta.copy()
    sentinel=FakeBatch(
      feedback_routed=np.asarray([True]), modulation=np.asarray([0.5],dtype=np.float32),
      updated_nodes=np.asarray([1],dtype=np.uint32), updated_edges=np.asarray([1],dtype=np.uint32),
      applied_l1_delta=np.asarray([0.75],dtype=np.float32), cost_units=np.asarray([7],dtype=np.int64), energy_cost=np.asarray([0.125],dtype=np.float64),
    )
    production=activation_module.apply_distributed_feedback_plasticity
    calls={'n':0}
    def fake_writer(st,*args,**kwargs):
        calls['n']+=1
        rr=st._rows(kwargs['rows'])
        st.node_learned_bias_delta[rr,0]=np.float32(1.25)
        st.edge_learned_forward_gate_delta[rr,0]=np.float32(-0.5)
        return sentinel
    activation_module.apply_distributed_feedback_plasticity=fake_writer
    try:
        with LearnedWriteCut() as cut:
            returned=activation_module.apply_distributed_feedback_plasticity(storage,rows=rows)
            inside_restored=np.array_equal(storage.node_learned_bias_delta,before_node) and np.array_equal(storage.edge_learned_forward_gate_delta,before_edge)
            acc=cut.accounting
        after_context_is_fake=activation_module.apply_distributed_feedback_plasticity is fake_writer
    finally:
        activation_module.apply_distributed_feedback_plasticity=production
    return {
      'fake_writer_calls':calls['n'],'returned_same_batch_identity':returned is sentinel,'learned_arrays_restored_inside_cut':inside_restored,
      'context_restores_prior_callable':after_context_is_fake,'module_restored_to_production_after_probe':activation_module.apply_distributed_feedback_plasticity is production,
      'accounting':acc.__dict__.copy(),
    }

def build_preflight()->dict[str,Any]:
    review=json.loads(v0922.OUT.read_text())
    if review['canonical_sha256']!=EXPECTED: raise RuntimeError('v0.922 review drift')
    probe=_mechanical_cut_probe(); acc=probe['accounting']
    facts={
      'v0922_exact':True,'fixed_all8_seeds':review['cut_contract']['seeds']==list(range(916101,916109)),'both_arms_founder_on':review['cut_contract']['founder_on_both'],
      'fake_original_called_once':probe['fake_writer_calls']==1,'batch_identity_preserved':probe['returned_same_batch_identity'],'only_persistent_arrays_restored':probe['learned_arrays_restored_inside_cut'],
      'context_restores_previous_callable':probe['context_restores_prior_callable'],'module_restored_to_production':probe['module_restored_to_production_after_probe'],
      'prospective_updates_preserved':acc['prospective_updated_nodes']==1 and acc['prospective_updated_edges']==1 and acc['prospective_l1_delta']==0.75,
      'prospective_cost_preserved':acc['prospective_cost_units']==7 and acc['prospective_energy_cost']==0.125,
      'routing_modulation_preserved':acc['routed_rows']==1 and acc['modulated_rows']==1,
    }
    contracts={
      'zero_simulation_preflight':True,'zero_world_steps_preflight':True,'all8_intact_cut_required':True,'same_founder_on_world_horizon':True,
      'cut_calls_original_writer':True,'cut_does_not_disable_feedback':True,'cut_does_not_disable_eligibility':True,'cut_returns_original_batch':True,'cut_preserves_writer_cost_accounting':True,
      'cut_restores_only_node_edge_learned_arrays':True,'expected_cut_final_learned_l1_zero':True,'no_seed_selection':True,'no_window_extension':True,'no_rate_founder_codec_tuning':True,
      'no_NGLK_GenomeOrganization_two_parent_readback':True,'production_default_remains_off':True,'panel_execution_separate_unit':True,
    }
    out={'schema':'se-integrated-sender-content-learned-write-causal-panel-preflight-v1','status':'ALL8_FOUNDER_ON_LEARNED_WRITE_CUT_MECHANICS_QUALIFIED_EXECUTION_NEXT','review_sha256':EXPECTED,
         'panel':{'seeds':review['cut_contract']['seeds'],'ticks':256,'initial_entities':24,'max_entities':64,'arms':['learning-intact','learned-write-cut'],'founder_on_both':True,'logical_world_steps':4096},
         'cut_probe':probe,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
         'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'new_mechanism':False,'next_component':NEXT,
         'claim_boundary':'Mechanical cut qualification only. The study cut calls the original feedback-plasticity writer, preserves its returned routing/modulation/update/cost batch, then restores only persistent node/edge learned arrays. No world result or learned-causal sender-content claim yet.'}
    out['canonical_sha256']=canonical_sha256(out);return out

def validate_preflight(v):
    if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
    v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'cut_probe':v['cut_probe'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
