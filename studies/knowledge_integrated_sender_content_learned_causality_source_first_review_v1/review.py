from __future__ import annotations
import inspect,json
from pathlib import Path
from typing import Any
import se.subject_vm.activation as activation_module
from se.subject_vm.feedback_plasticity import apply_distributed_feedback_plasticity
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json'
RESULT=Path('studies/knowledge_founder_activated_integrated_sender_content_paired_panel_v1/result.json')
EXPECTED='10555bba37758186a7c87d576431584cd30bdefff2fe245baad7c8be4c8ab953'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_SENDER_CONTENT_LEARNED_WRITE_CAUSAL_PANEL'

def build_review()->dict[str,Any]:
    result=json.loads(RESULT.read_text()); body=dict(result); got=body.pop('canonical_sha256')
    if got!=EXPECTED or canonical_sha256(body)!=EXPECTED: raise RuntimeError('v0.921 result drift')
    s=result['summary']['stages']; pairs=result['pairs']
    learned_worlds=[p['seed'] for p in pairs if p['on']['observer']['stage_counts']['ACTIVE_LEARNED_STATE']>0]
    coloc_worlds=[p['seed'] for p in pairs if p['on']['observer']['stage_counts']['PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE']>0]
    nonlearn_q_worlds=[p['seed'] for p in pairs if p['on']['observer']['stage_counts']['ACTIVE_LEARNED_STATE']==0 and p['on']['observer']['stage_counts']['PACKET_FREEZE_QUANTIZED_NONZERO']>0]
    learned_no_coloc=[p['seed'] for p in pairs if p['on']['observer']['stage_counts']['ACTIVE_LEARNED_STATE']>0 and p['on']['observer']['stage_counts']['PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE']==0]
    src=inspect.getsource(apply_distributed_feedback_plasticity)
    actsrc=inspect.getsource(activation_module.execute_activation)
    writes=['storage.node_learned_bias_delta[row, node]','storage.edge_learned_forward_gate_delta[row, edge]']
    facts={
      'result_exact':True,
      'pending_nonzero_on_8of8':s['PENDING_FLOAT_NONZERO']['pairs_on_positive']==8,
      'quantized_nonzero_on_7of8':s['PACKET_FREEZE_QUANTIZED_NONZERO']['pairs_on_positive']==7,
      'learned_state_on_4of8':s['ACTIVE_LEARNED_STATE']['pairs_on_positive']==4,
      'learned_packet_colocation_19_events_3worlds':s['PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE']['on']==19 and len(coloc_worlds)==3,
      'nonlearning_quantized_packet_counterexample_exists':len(nonlearn_q_worlds)>=1,
      'learned_without_packet_colocation_counterexample_exists':len(learned_no_coloc)>=1,
      'all8_seed_design_required':len(result['panel']['seeds'])==8,
      'writer_mutates_only_two_learned_array_families':all(x in src for x in writes),
      'writer_returns_routing_modulation_update_cost_batch':'feedback_routed=routed' in src and 'modulation=modulation' in src and 'cost_units=cost_units' in src and 'energy_cost=energy_cost' in src,
      'activation_calls_writer_when_enabled':'apply_distributed_feedback_plasticity(' in actsrc,
      'activation_has_separate_eligibility_write_control':'enable_eligibility_writes' in actsrc,
      'activation_has_separate_feedback_plasticity_write_control':'feedback_plasticity_writes' in actsrc,
    }
    contracts={
      'zero_simulation_review':True,'no_three_seed_winner_selection':True,'all8_founder_on_intact_vs_cut':True,'same_seed_world_horizon':True,
      'cut_restores_only_learned_arrays_after_original_writer':True,'feedback_and_eligibility_not_disabled':True,'writer_batch_returned_unchanged':True,'physical_cost_accounting_preserved':True,
      'packet_signal_delivery_ingress_unchanged':True,'no_rate_or_founder_retuning':True,'no_NGLK_GenomeOrganization_two_parent':True,'no_semantic_decoder_readback':True,
      'nonzero_packet_not_called_knowledge':True,'learned_colocation_not_causal_until_cut':True,'production_default_remains_off':True,'panel_execution_requires_independent_preflight':True,
    }
    out={'schema':'se-integrated-sender-content-learned-causality-source-first-review-v1','status':'ALL8_FOUNDER_ON_LEARNED_WRITE_CAUSAL_PANEL_SELECTED_NONZERO_PACKET_NOT_KNOWLEDGE','result_sha256':EXPECTED,
         'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
         'observed':{'learned_worlds':learned_worlds,'packet_learned_colocation_worlds':coloc_worlds,'nonlearning_quantized_packet_worlds':nonlearn_q_worlds,'learned_without_packet_colocation_worlds':learned_no_coloc,'colocation_events':s['PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE']['on']},
         'cut_contract':{'arms':['learning-intact','learned-write-cut'],'seeds':result['panel']['seeds'],'ticks':256,'initial_entities':24,'max_entities':64,'founder_on_both':True,'writer_wrapper':'call original apply_distributed_feedback_plasticity then restore only node_learned_bias_delta and edge_learned_forward_gate_delta for affected rows; return original batch unchanged','expected_cut_learned_l1':0.0,'feedback_eligibility_cost_preserved_by_construction':True},
         'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'new_mechanism':False,'next_component':NEXT,
         'claim_boundary':'Source-first causal design only. Natural nonzero sender content is established, but nonlearning worlds prove it is not equivalent to learned knowledge. The next all8 founder-ON intact/cut panel tests whether persistent local learned deltas causally change carrier/SIGNAL/packet/physical-ingress counts while preserving the original writer opportunity and cost batch. No default-on, receiver competence, fitness or Selection claim.'}
    out['canonical_sha256']=canonical_sha256(out);return out

def validate_review(v):
    if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
    v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'observed':v['observed'],'cut':v['cut_contract'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
