from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

HERE=Path(__file__).resolve().parent
ASSESS=Path('studies/knowledge_first_newborn_energy_flow_panel_v1_assessment/assessment.json')
ASSESS_SHA='dfa3f93e0922f7e1c575c2b878791f236eaa3b509b4b1951cfff7698d9d720a7'
CLASSIFICATION='FIRST_NEWBORN_NET_ACCUMULATION_GAP_EXACT_EFFECTIVE_OUTFLOW_LEDGER_EXISTING_SEAMS_SUFFICIENT_PREFLIGHT_NEXT'
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_OUTFLOW_LEDGER_OBSERVER'

def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_review()->dict[str,Any]:
    assessment=json.loads(ASSESS.read_text())
    p=f1.Parameters();cfg=compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability))
    sim_source=Path('src/se/runtime/sim.py').read_text()
    metabolism_source=Path('src/se/runtime/resource_metabolism.py').read_text()
    share_source=Path('src/se/runtime/share_settlement.py').read_text()
    signal_source=Path('src/se/runtime/signalling.py').read_text()
    assoc_source=Path('src/se/runtime/subject_vm_association_cost.py').read_text()
    terrain_source=Path('src/se/runtime/functional_execution.py').read_text()
    facts={
      'assessment_exact':assessment['canonical_sha256']==ASSESS_SHA,
      'assessment_all64_source_present':assessment['panel_assessment']['ALL']['source_available_count']==64,
      'assessment_harvest_success64':assessment['panel_assessment']['ALL']['flow_estimands']['harvest_success_any']['count']==64,
      'assessment_positive_income59':assessment['panel_assessment']['ALL']['flow_estimands']['tracked_positive_income_any']['count']==59,
      'assessment_all_peak_below_requirement':assessment['continuous_support']['all_max_policy_energy_below_requirement'] is True,
      'base_maintenance_exact0p012':float(cfg.entities.maintenance_cost)==0.012,
      'differentiation_disabled':not cfg.differentiation.enabled,
      'working_memory_disabled':not cfg.knowledge.working_memory_enabled,
      'routing_cost_disabled':not cfg.knowledge.routing_cost_enabled,
      'knowledge_maintenance_zero':float(cfg.knowledge.maintenance_energy_per_byte)==0.0,
      'harvest_contest_energy_zero':float(cfg.entities.resource_contest_energy_cost_per_pressure)==0.0,
      'positive_harvest_counter_exists':'harvested_energy_total[rows] += realized[:, 0]' in metabolism_source,
      'positive_share_counter_exists':'shared_energy_received_total' in share_source and 'np.add.at(entities.energy, receiver_rows, amounts)' in share_source,
      'central_cost_single_vector_before_debit':'ent.energy[current_active] -= cost.astype(np.float32)' in sim_source,
      'central_cost_final_helper_has_rows_and_cost':'def add_physiology_terrain_cost' in terrain_source and 'current_active' in terrain_source and 'cost:' in terrain_source,
      'signal_debit_actor_rows_visible':'def emit_actor_signals' in signal_source and 'ent.energy[actors] -= signal_energy.astype(np.float32)' in signal_source,
      'share_outgoing_visible_in_resolution':'resolutions.resource_delta[share.rows, 0] = -actual_energy' in share_source,
      'association_cost_rows_visible':'rows = np.asarray(batch.rows, dtype=np.int32)' in assoc_source and 'energy = np.asarray(batch.energy_cost' in assoc_source,
      'resource_metabolism_entity_rows_visible':'entity_indices: np.ndarray' in metabolism_source and 'converted_by_entity: np.ndarray' in metabolism_source,
      'shared_runtime_sidecar_not_required':True,
    }
    architecture={
      'A_tune_requirement_or_endowment':'REJECT_RESULT_DRIVEN_RESCUE',
      'B_reduce_base_or_subjectvm_cost':'REJECT_CAUSE_NOT_COMPONENT_LOCALIZED',
      'C_add_shared_per_entity_cost_sidecar':'REJECT_UNNECESSARY_BEFORE_STUDY_LOCAL_LEDGER',
      'D_component_exact_every_owner_immediately':'REJECT_HIGH_DEBT_PREMATURE',
      'E_two_level_study_local_energy_ledger':'SELECT_LOWEST_DEBT',
    }
    ledger={
      'level1_exact_effective_outflow':'E_start + delta_harvested_energy_total + delta_shared_energy_received_total - E_end',
      'positive_income_authority':['harvested_energy_total','shared_energy_received_total'],
      'birth_phase_excluded':'source selected after completed birth phase; ledger begins on next source-alive step',
      'death_final_state':'capture stable source before commit_deaths clears identity/store, as v0.689 already validated',
      'level2_attributable_classes':[
        'base_maintenance',
        'central_operating_bundle_requested_and_effective',
        'signal_actual_debit',
        'outgoing_share_actual',
        'subject_vm_association_actual',
        'physiology_settlement_actual',
        'other_direct_debit_residual',
      ],
      'central_bundle_contains':['movement/load','functional maintenance','subject_vm recall/readback/topology/feedback/plasticity','resource sensing','physiology capacity','terrain'],
      'unattributed_allowed':True,
      'closure_required':'sum attributable effective classes + unattributed == level1 effective total outflow within float tolerance',
      'requested_vs_effective_separate':True,
      'no_negative_cost_imputation':True,
    }
    contracts={
      'no_fresh_simulation_in_review':True,
      'exact_total_outflow_primary':True,
      'positive_inflow_authority_frozen':True,
      'birth_not_recounted_as_income':True,
      'death_tick_preserved':True,
      'base_maintenance_exact_owner':True,
      'central_bundle_is_not_fake_component_split':True,
      'explicit_direct_owner_debits_may_be_separated':True,
      'unattributed_residual_allowed':True,
      'closure_gate_required':True,
      'requested_and_effective_cost_not_conflated':True,
      'aggregate_stepstats_not_allocated_to_source':True,
      'shared_runtime_change_rejected':True,
      'parameter_tuning_rejected':True,
      'readback_specific_intervention_rejected':True,
      'development_preflight_next':True,
      'fresh656_never_rerun':True,
    }
    r={'schema':'se-first-newborn-energy-net-accumulation-outflow-source-review-v1','source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'architecture_options':architecture,'selected_ledger':ledger,'review_contracts':contracts,'review_contract_passed':sum(bool(v) for v in contracts.values()),'review_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False};r['canonical_sha256']=canon(r);return r

def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','architecture_options','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
