from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json'
PREF=HERE.parent/'cognition_subjectvm_single_pass_founder_initialization_preflight_v1'/'preflight.json'
EXPECTED='ae09e3d992aa6fc14d2e0929d680eb3b14450ec402e8d95e3e052282091325c1'
NEXT='IMPLEMENT_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_STRUCTURAL_INITIALIZATION'

def _load():
 v=json.loads(PREF.read_text());b=dict(v);got=b.pop('canonical_sha256');
 if got!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0913 drift')
 return v

def build_review():
 v=_load(); surf=v['genesis_surface']; div=v['structural_diversity'];_,_,cfg=v0908.build_candidate();svm=cfg.subject_vm
 phys=svm.topology_evolution.physical_cost
 avg_units=surf['mean_expressed_nodes']*float(phys.active_node_cost_units)+surf['mean_expressed_edges']*float(phys.active_edge_cost_units)
 avg_energy=avg_units*float(phys.energy_per_cost_unit)
 cap_units=int(svm.topology_evolution.max_expressed_nodes)*int(phys.active_node_cost_units)+int(svm.topology_evolution.max_expressed_edges)*int(phys.active_edge_cost_units)
 cap_energy=cap_units*float(phys.energy_per_cost_unit)
 initial=float(cfg.entities.initial_energy)
 empty=v['founders']-surf['with_node']
 facts={
  'v0913_exact':True,'founders4096':v['founders']==4096,'nonempty_fraction_between_half_and_three_quarters':0.5<surf['with_node']/4096<0.75,
  'empty_founders_remain':empty>0,'largest_identical_group_is_empty_group':div['largest_identical_group']==empty,
  'structural_diversity_over_half':div['unique_fraction']>0.5,'mean_nodes_below1':surf['mean_expressed_nodes']<1.0,'mean_edges_below1':surf['mean_expressed_edges']<1.0,
  'zero_capacity_saturation':surf['node_capacity_saturated']==0 and surf['edge_capacity_saturated']==0,
  'average_topology_energy_below_1e4_initial':avg_energy/initial<1e-4,'capacity_bound_topology_energy_below_1e3_initial':cap_energy/initial<1e-3,
  'feedback_physical_cost_currently_off':not svm.feedback_ingress.physical_cost.enabled,'plasticity_physical_cost_currently_off':not svm.feedback_plasticity.physical_cost.enabled,
  'acquired_state_nonregression':v['source_facts']['dynamic_state_exact_across_genesis'] and v['source_facts']['heir_dynamic_state_fresh_default'],
  'U0_nonregression':v['source_facts']['u0_same_id_true_empty'],'ordinary_rates_nonregression':v['ordinary_outer_rates']==[0.01,0.01,0.01],
 }
 contracts={'zero_Simulation':True,'zero_world_steps':True,'zero_new_birth_panel':True,'no_inner_probability_tuning':True,'no_default_enable':True,'no_task_semantics':True,'U0_remains_empty':True,'founder_genesis_not_birth_mutation_accounting':True,'separate_founder_accounting_required':True,'run_seed_plus_stable_identity_required':True,'checkpoint_restore_must_not_rerun_genesis':True,'birth_inheritance_semantics_exact_when_disabled':True,'new_config_default_off':True,'shared_implementation_requires_FULL':True,'fitness_selection_hold':True}
 routes={
  'MORE_PARAMETER_TUNING':{'decision':'REJECT','reason':'Prior strength is already sparse, diverse and unsaturated; tuning from generic-joint counts would reintroduce result-conditioned parameter search.'},
  'SEPARATE_FOUNDER_DENSITY_OWNER_BEFORE_IMPLEMENTATION':{'decision':'DEFER','reason':'Current single pass leaves35% founders empty, mean graph size below1/1 and no saturation. There is no mechanical evidence that another density hyperparameter is needed before testing the minimal mechanism.'},
  'DEFAULT_ON_SHARED_IMPLEMENTATION':{'decision':'REJECT','reason':'Mechanical validity and low cost do not establish ecological value or natural prevalence. Any shared mechanism must ship default-off and U0 must force it off.'},
  'DEFAULT_OFF_SHARED_IMPLEMENTATION':{'decision':'ADMIT','reason':'The gap is architecture-general, the proposal reuses existing stable-locus structural genotype/proposal domains, U0 and acquired-state non-regression are mechanically closed, prior is sparse/diverse rather than a fixed motif, and current physical maintenance scale is small. Implement the lifecycle seam separately from ordinary birth mutation accounting, then FULL-validate before scientific activation.'},
 }
 impl={
  'config':'add explicit default-off SubjectVM founder-initialization config/schema; no task-specific fields and no independent inner proposal probabilities in v1',
  'runtime':'Simulation founder initialization only; checkpoint/clone/restore never rerun genesis; births never invoke founder owner',
  'seed':'run seed + stable entity/subject identity in isolated genesis namespace',
  'proposal_reuse':'refactor/reuse generic owner inner proposal bodies so genesis skips outer hit without pretending to be a birth mutation',
  'accounting':'new founder-initialization accounting; do not increment topology/feedback/plasticity inherited_births/mutated_births or birth mutation cost units for genesis',
  'state':'initialize only heritable structural arrays; all acquired/dynamic arrays remain fresh',
  'disabled':'byte/RNG/checkpoint behavior exact to current runtime',
  'validation':'focused genesis/U0/heredity/checkpoint tests plus bounded FULL because config/runtime/checkpoint semantics change',
  'activation':'scientific default-on/production profile requires a later independent preregistered activation; implementation alone does not change canonical default',
 }
 out={'schema':'se-subjectvm-founder-initialization-admission-review-v1','status':'DEFAULT_OFF_SHARED_FOUNDER_INITIALIZATION_IMPLEMENTATION_ADMITTED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'prior_strength':{'nonempty':surf['with_node'],'empty':empty,'nonempty_fraction':surf['with_node']/4096,'unique_structural_hashes':div['unique_hashes'],'mean_nodes':surf['mean_expressed_nodes'],'mean_edges':surf['mean_expressed_edges']},'physical_cost':{'average_topology_cost_units_per_activation':avg_units,'average_topology_energy_per_activation':avg_energy,'average_fraction_initial_energy':avg_energy/initial,'capacity_bound_energy_per_activation':cap_energy,'capacity_bound_fraction_initial_energy':cap_energy/initial,'feedback_cost_enabled':svm.feedback_ingress.physical_cost.enabled,'plasticity_cost_enabled':svm.feedback_plasticity.physical_cost.enabled},'routes':routes,'implementation_contract':impl,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'new_mechanism_admitted':True,'next_component':NEXT,'claim_boundary':'Admits only a default-off shared implementation of the generic founder lifecycle seam. It does not enable it in production/U0, promote mutation rates, qualify competence/fitness, or admit task-specific founder structure.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
 if v['routes']['DEFAULT_OFF_SHARED_IMPLEMENTATION']['decision']!='ADMIT':raise RuntimeError('admission drift')

def main():
 v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'prior':v['prior_strength'],'cost':v['physical_cost'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
