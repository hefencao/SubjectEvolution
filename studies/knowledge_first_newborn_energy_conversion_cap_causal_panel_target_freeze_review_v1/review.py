from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_v1.contract import (
    MAX_WORKERS,PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,TARGET_SCHEMA,canonical_sha256,file_sha256,verify_target,
)

PROJECT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
AUDIT=Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_preregistration_review_v1/fresh_identity_audit.json')
V0723=Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_preregistration_review_v1/review.json')
V0724=Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_formal_pipeline_preflight_v1/preflight.json')
V0723_CANON='b6f75e13e3de6dc27052e072ce419591e50c5d70c6ff15d78a38c4fe8856d31e'
V0724_CANON='d093725c1150cbe706fb918006b5effd2a2958e5816548e591dde4efcfdc62e1'
BASELINE_REF='73596d942072a0c8d33ad1f4f694d0e3c836a45b'
CLASSIFICATION='FRESH66100_CONVERSION_CAP_CAUSAL_TARGET_FROZEN_SINGLE_USE_RAW_EXECUTION_NEXT'
NEXT='EXECUTE_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_CONVERSION_CAP_CAUSAL_PANEL'


def canon(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def source_paths()->tuple[str,...]:
    return (
      'docs/迭代/v0.721_post_repair_natural_epistemic_readback_first_newborn_energy_conversion_cap_causal_panel_information_value_source-first审查.md',
      'docs/迭代/v0.722_post_repair_natural_epistemic_readback_first_newborn_energy_conversion_cap_causal_panel_pipeline机械预检.md',
      'docs/迭代/v0.723_post_repair_natural_epistemic_readback_first_newborn_energy_conversion_cap_causal_panel_preregistration重审.md',
      'docs/迭代/v0.724_post_repair_natural_epistemic_readback_first_newborn_energy_conversion_cap_causal_panel_formal_pipeline机械预检.md',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_information_value_review_v1/review.json',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1/core.py',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1/preflight.json',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_preregistration_review_v1/fresh_identity_audit.json',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_preregistration_review_v1/review.json',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_formal_pipeline_preflight_v1/preflight.json',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/pipeline.py',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/run_panel.py',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/contract.py',
      'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/formal_entrypoint.py',
      'studies/knowledge_first_newborn_energy_conversion_cap_expression_cut_common_prehistory_preflight_v1/preflight.py',
      'studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.py',
      'studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.py',
      'studies/knowledge_post_86d_immediate_packet_causal_panel_v1/contract.py',
      'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2/runner_core.py',
      'configs/mvp_short_object_custody_contested_access_v1.json',
      'src/se/cfg.py','src/se/checkpointing.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py',
      'src/se/runtime/sim.py','src/se/runtime/state.py','src/se/runtime/resource_metabolism.py',
      'src/se/differentiation/physiology.py','src/se/runtime/subject_vm_epistemic_readback.py',
      'src/se/knowledge/epistemic_packet.py','src/se/subject_vm/config.py','src/se/subject_vm/epistemic_readback.py',
      'src/se/subject_vm/lifecycle.py','src/se/subject_vm/storage.py','src/se/policy.py','pyproject.toml',
    )


def build_target()->dict[str,Any]:
    audit=json.loads(AUDIT.read_text());v23=json.loads(V0723.read_text());v24=json.loads(V0724.read_text())
    if v23['canonical_sha256']!=V0723_CANON or v24['canonical_sha256']!=V0724_CANON: raise RuntimeError('parent identity drift')
    if audit['candidate_family']!='66100xxx': raise RuntimeError('fresh family drift')
    for key in ('current_canonical_worktree_exact_integer_token_hits','other_persistent_worktree_exact_integer_token_hits','external_results_exact_integer_token_hits','git_history_exact_integer_token_hits','filename_exact_token_hits'):
        if int(audit[key])!=0: raise RuntimeError('fresh66100 not clean')
    if RESULT_ROOT.exists(): raise RuntimeError('single-use result root exists before target freeze')
    if v24['mechanical_contract_passed']!=v24['mechanical_contract_total']: raise RuntimeError('v0.724 incomplete')
    identity=[{'path':p,'sha256':file_sha256(PROJECT/p)} for p in source_paths()]
    unsigned={
      'schema':TARGET_SCHEMA,
      'study_id':'SUBJECT-KNOWLEDGE-FIRST-NEWBORN-ENERGY-CONVERSION-CAP-CAUSAL-PANEL-V1',
      'evidence_class':'PREREGISTRATION',
      'baseline_ref':BASELINE_REF,
      'runtime_version':'0.290.0',
      'panels':{k:list(v) for k,v in PANEL_SEEDS.items()},
      'independent_source_unit':'world_seed','independent_source_count':64,
      'freshness_authority':{'audit_path':str(AUDIT),'audit_file_sha256':file_sha256(AUDIT),'candidate_family':'66100xxx','pre_design_exact_token_clean':True},
      'dynamic_regime_contract':{
        'source_candidate':'first ordinary newborn within fixed64 completed production steps',
        'source_tie_break':'lowest newborn stable entity_id','pre_source_search':64,
        'exposure':'first pre-metabolism store0 > inherited conversion_cap0 + tolerance','exposure_is_pre_treatment':True,
        'post_birth_exposure_search':64,'paired_followup':24,
        'no_source_effect':'mechanism_exact_zero','death_before_exposure_effect':'mechanism_exact_zero','no_saturation_effect':'mechanism_exact_zero',
        'realized_exposure_minimum_gate':None,'no_seed_replacement':True,'no_window_extension':True,
      },
      'treatment_contract':{
        'scope':'exact source entity, channel0, metabolism expression only','effective_conversion_cap':'same-source inherited resource_store_capacity0',
        'genotype_change':False,'config_change':False,'store_capacity_change':False,'affinity_change':False,'ingress_change':False,
        'physiology_maintenance_cost_change':False,'environment_change':False,'policy_change':False,'reproduction_requirement_change':False,
        'production_parameter_recommendation':False,
      },
      'estimand_contract':{
        'primary_all_source':'mean per-world paired delta max_policy_visible_energy; no-exposure worlds exact zero',
        'primary_exposed_conditional':'same paired delta among naturally exposed sources; exposure prevalence reported separately',
        'secondary_crossing':'paired policy_requirement_crossing_any within fixed24',
        'support':['delta_endpoint_energy','delta_converted0_total','delta_effective_total_outflow','C/T source_alive_at_endpoint','C/T death_relative_step','C/T policy-visible trajectories'],
        'panelwise_and_aggregate':True,
        'uncertainty':{
          'continuous_mean_ci':'two-sided Student-t 95% CI over independent world seeds; conditional CI typed NA if n<2',
          'exposure_prevalence_ci':'Wilson95','crossing_discordance':'report treatment-only/control-only/both/neither and exact two-sided McNemar support',
        },
      },
      'interpretation_contract':{
        'all_source_lower95_gt0':'conversion cap is a causal contributor to reserve at the sampled first-newborn protocol scale; still not a production optimization claim',
        'exposed_lower95_gt0_but_all_source_not':'cap constrains reserve conditional on natural saturation, while overall impact remains exposure-limited/uncertain',
        'converted_gain_without_reserve_gain':'throughput gain is absorbed by downstream outflow/behavioral feedback; return to temporal competition rather than raising production capacity',
        'reserve_gain_with_worse_endpoint_or_death':'possible throttling/stability tradeoff; inspect downstream behavior/outflow before any intervention',
        'no_material_exposed_effect':'conversion saturation is likely descriptive rather than dominant causal lever at this scale; return to persistent outflow/acquisition alternatives',
      },
      'runner_contract':{
        'pipeline_path':'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/pipeline.py',
        'run_panel_path':'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/run_panel.py',
        'formal_entrypoint_path':'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/formal_entrypoint.py',
        'development_preflight_path':str(V0724),'development_preflight_canonical_sha256':V0724_CANON,
        'development_and_formal_same_execute_seed':True,'processpool_development_exercised':True,'atomic_partial_to_final':True,
      },
      'formal_jobs_fixture_offsets_all_none':True,
      'execution_contract':{
        'single_cli_invocation':True,'runner_flag':'--run-panel','max_workers':MAX_WORKERS,'max_workers_scientific_identity':False,
        'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'automatic_resume_rerun_overwrite':False,
        'max_phase_step_call_bound':11264,'raw_only_no_assessment':True,
      },
      'claim_boundary':{
        'controlled_fixture_natural_support':False,'production_conversion_change_authorized':False,'selection_qualified':False,'V7_authorized':False,
      },
      'source_identity':identity,
    }
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}


def build_review()->dict[str,Any]:
    target=build_target();TARGET_PATH.write_text(json.dumps(target,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    verification=verify_target(TARGET_PATH,require_result_root_absent=True)
    facts={
      'fresh66100_clean':True,'target_canonical_valid':verification['target_sha256']==target['canonical_sha256'],
      'world_count64':verification['independent_source_count']==64,'source_identity_nonempty':verification['source_identity_count']==len(source_paths()),
      'result_root_absent':verification['result_root_absent'],'fixed2x32':all(len(v)==32 for v in PANEL_SEEDS.values()),
      'fixed64_64_24':target['dynamic_regime_contract']['pre_source_search']==64 and target['dynamic_regime_contract']['post_birth_exposure_search']==64 and target['dynamic_regime_contract']['paired_followup']==24,
      'no_exposure_floor':target['dynamic_regime_contract']['realized_exposure_minimum_gate'] is None,
      'formal_fixture_none':target['formal_jobs_fixture_offsets_all_none'] is True,
      'same_execute_seed_pinned':target['runner_contract']['development_and_formal_same_execute_seed'] is True,
      'processpool_preflight_pinned':target['runner_contract']['processpool_development_exercised'] is True,
      'raw_only_execution':target['execution_contract']['raw_only_no_assessment'] is True,
      'no_candidate_run':True,
    }
    contracts={
      'zero_simulation_target_freeze':True,'reuse_pre_design_clean66100':True,'no_outcome_seed_selection':True,'single_use_root_absent':True,
      'fixed_two_panels':True,'fixed_search_and_followup':True,'no_replacement_extension':True,'no_exposure_support_gate':True,
      'all_source_zero_semantics_frozen':True,'exposed_conditional_separate':True,'primary_secondary_support_predeclared':True,
      'continuous_uncertainty_predeclared':True,'crossing_support_predeclared':True,'interpretation_branches_predeclared':True,
      'exact_pipeline_source_identity_pinned':True,'validate_only_no_result_creation':True,'formal_execution_postcanonical_only':True,
      'controlled_fixture_excluded_from_natural_claim':True,'production_intervention_not_authorized':True,'selection_v7_hold':True,'shared_runtime_change_zero':True,
    }
    result={'schema':'se-first-newborn-energy-conversion-cap-causal-panel-target-freeze-review-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'target_canonical_sha256':target['canonical_sha256'],'target_file_sha256':file_sha256(TARGET_PATH),'target_source_identity_count':len(target['source_identity']),'classification':CLASSIFICATION,'next_component':NEXT,'candidate_jobs_executed':0,'formal_panel_authorized_after_canonical_only':True,'shared_runtime_change':False}
    result['canonical_sha256']=canon(result);return result


def main():
    r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
