from __future__ import annotations
import hashlib, json, sys
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np
PROJECT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(PROJECT/'src'))
from se.cfg import load_config, validate_config
from se.runtime.reproduction import reproduction_energy_cost,reproduction_energy_requirement,offspring_energy_endowment

PRIOR=PROJECT/'studies/heredity_reproduction_capacity_semantics_review_v1/review.json'
RESULT=PROJECT/'studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/result_summary.json'
RAW_ASSESS=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/assessment.json')
EXPECTED={'prior_file':'ad81e6994c47770760d3fcfa72baeac0a03cebdb133cd295daf8dd6c2f1e8525','prior_canonical':'8cca8c4f6b21fce999fc7498a547312d479a35534cd7d1e6ee26146ea7fe34aa','result_file':'66a43ddd02afccd060257bead11064dbf69c440c021521474ebdcbe340b9dd09','assessment_file':'3ecf051f8e783db26a26ef76b7c0f0742fe8f659b03abd154bf1bcb3808235f1'}
NEXT='ENGINEER_DEFAULT_OFF_LOCAL_RECIPROCAL_JOINT_REPRODUCTION_TRANSACTION'
CLASS='ONE_SLOT_JOINT_RECIPROCAL_TRANSACTION_SOURCE_DERIVED_CONSERVATION_ADMITTED_DEFERRED_TWO_SLOT_HIGHER_STATE_DEBT'

def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def token(path:str,text:str)->None:
 if text not in (PROJECT/path).read_text(): raise ValueError(f'source token drift: {path}: {text}')

def _two_parent_audit(cfg, ga:np.ndarray, gb:np.ndarray)->dict[str,Any]:
 g=np.stack([ga,gb]).astype(np.float32)
 costs=np.asarray(reproduction_energy_cost(g,cfg),dtype=np.float64)
 req=np.asarray(reproduction_energy_requirement(g,cfg),dtype=np.float64)
 end=np.asarray(offspring_energy_endowment(g,cfg),dtype=np.float64)
 weights=np.asarray([0.5,0.5])
 debit=costs*weights; child=float(np.dot(end,weights)); fert=np.asarray([0.25,0.25])
 return {'ordinary_costs':costs.tolist(),'ordinary_requirements':req.tolist(),'ordinary_endowments':end.tolist(),
         'joint_parent_energy_debits':debit.tolist(),'joint_total_energy_debit':float(debit.sum()),
         'joint_parent_fertility_debits':fert.tolist(),'joint_total_fertility_debit':float(fert.sum()),
         'joint_child_endowment':child,'genetic_credit_per_parent':[0.5,0.5],
         'cost_per_genetic_credit':[float(debit[i]/0.5) for i in range(2)],
         'ordinary_cost_per_genetic_credit':costs.tolist()}

def build_review()->dict[str,Any]:
 if sha(PRIOR)!=EXPECTED['prior_file'] or sha(RESULT)!=EXPECTED['result_file'] or sha(RAW_ASSESS)!=EXPECTED['assessment_file']: raise ValueError('frozen parent identity drift')
 prior=json.loads(PRIOR.read_text())
 if prior['review_canonical_sha256']!=EXPECTED['prior_canonical']: raise ValueError('prior canonical drift')
 token('src/se/runtime/reproduction.py','return investment + float(cfg.entities.reproduction_cost)')
 token('src/se/runtime/reproduction.py','return investment')
 token('src/se/runtime/sim.py','ent.fertility[accepted_parents] -= 0.5')
 token('src/se/runtime/state.py','self.x[slots] = self.x[parents] + normal(ctx, ids, 0.0, 0.35, 0)')
 token('src/se/runtime/state.py','self.lineage_id[slots] = self.lineage_id[parents]')
 token('src/se/evolution/progress.py','accepted_parent_indices: np.ndarray')
 token('src/se/evolution/lifecycle.py','Optional sparse two-parent overrides for accepted birth-request rows.')
 token('docs/迭代/v0.470_natural_coparent_acquisition_cost_ancestry_gradient_source-first审查.md','每个 parent 在两份 paired birth 上合计仍是 `1.0` credit')
 base=load_config(PROJECT/'configs/mvp_small.json'); z=np.zeros(136,dtype=np.float32); o=np.ones(136,dtype=np.float32)
 legacy=_two_parent_audit(base,z,o)
 fixed=replace(base,entities=replace(base.entities,reproduction_schema='fixed-conservative-offspring-investment-v3',reproduction_threshold=1.8,reproduction_cost=0.1,reproduction_parent_reserve=0.8,reproduction_investment_levels=(0.9,)))
 validate_config(fixed); fixed_audit=_two_parent_audit(fixed,z,o)
 inherited=replace(base,entities=replace(base.entities,reproduction_schema='inherited-conservative-offspring-investment-v2',reproduction_threshold=2.8,reproduction_cost=0.1,reproduction_parent_reserve=0.8,reproduction_investment_levels=(0.5,0.9,1.3,)))
 validate_config(inherited); a=np.zeros(136,dtype=np.float32); b=np.zeros(136,dtype=np.float32); a[6]=-1.0; b[6]=1.0
 inherited_audit=_two_parent_audit(inherited,a,b)
 unsigned={
  'schema':'subjectevolution-heredity-joint-reproduction-transaction-admission-v1','evidence_class':'SOURCE_FIRST_MECHANISM_ADMISSION_REVIEW',
  'simulation_runs':0,'simulation_step_calls':0,'fresh_sources_executed':0,'result_root_writes':0,
  'frozen_identity':{'prior_review_file_sha256':EXPECTED['prior_file'],'prior_review_canonical_sha256':EXPECTED['prior_canonical'],'409_result_summary_file_sha256':EXPECTED['result_file'],'409_assessment_file_sha256':EXPECTED['assessment_file']},
  'problem':{'cross_both_valid_candidate_pairs':1319,'cross_pairs_with_two_or_more_free_slots':0,'current_reciprocal_children_per_pair':2,'rank_only_repair_sufficient':False},
  'contribution_weighted_conservation':{
    'weights':[0.5,0.5],'eligibility_rule':'Both acting parents must independently satisfy the full ordinary reproduction energy requirement and fertility >=0.5 before pairing.',
    'energy_debit_rule':'Each acting parent pays contribution_weight * its own ordinary reproduction_energy_cost.',
    'fertility_debit_rule':'Each acting parent pays contribution_weight * ordinary 0.5 fertility debit, hence 0.25 each.',
    'child_endowment_rule':'Contribution-weighted sum of each acting parent ordinary offspring_energy_endowment.',
    'legacy_baseline':legacy,'fixed_conservative':fixed_audit,'inherited_conservative_distinct_investment':inherited_audit,
    'conserves_one_birth_total_fertility_debit':True,'preserves_each_parent_cost_per_genetic_credit':True,
    'conservative_total_debit_equals_one_event_overhead_plus_weighted_investment':True,'passive_or_free_donor':False,
  },
  'joint_transaction_contract':{
    'config_owner':'entities.reproduction_transaction_schema','default_schema':'independent-birth-v1','enabled_schema':'local-reciprocal-joint-birth-v1','default_off_exact_required':True,
    'pairing_stage':'after ordinary resource/fertility eligibility and before capacity acceptance','pairing_input':'valid final REPRODUCE candidates','locality':'existing periodic radius-1 cell geometry','pairing':'role-neutral stateless one-to-one hash-greedy','lineage_or_genotype_affects_pairing':False,
    'capacity_unit':'birth event','singleton_event_slots':1,'joint_event_slots':1,
    'capacity_order':'Order-preserving contraction of ordinary stateless-random actor priority: singleton keeps its ordinary priority; a joint event uses the better/minimum ordinary priority of its two participants, removing only the later duplicate actor from the event list.',
    'capacity_fairness_reason':'At low acceptance probability, a pair gets approximately two actor lottery chances but each participant receives only 0.5 genetic credit, preserving per-actor expected credit scale while each accepted event still consumes one physical slot.',
    'accepted_joint_action_semantics':'Both acting REPRODUCE intents succeed together; rejected joint event marks both insufficient-capacity. No one-sided fallback/retry in the same tick.',
    'genetic_parentage':'one birth request receives canonical 0.5/0.5 two-parent genetic parentage','transaction_sidecar_required':True,
    'transaction_sidecar_role':'Separately binds acting intent rows/participants/contribution weights so explicit genetic parentage is never silently reinterpreted as cost participation.',
    'compatibility_carrier':'Choose one participant by an independent role-neutral stateless pair hash; carrier owns only legacy single-parent compatibility fields.',
    'placement':'Reuse exact existing parent-local offspring jitter from the compatibility carrier; no midpoint/new dispersal rule.',
    'legacy_lineage_and_generation':'Follow compatibility carrier exactly; remain compatibility/descriptive, not complete ancestry.',
    'child_endowment':'0.5/0.5 weighted ordinary parental endowment, independent of compatibility carrier.',
    'commit_debit':'both acting participants contribution-weighted at successful birth commit','resolution_energy_cost':'record the same contribution-weighted debit on both successful intent rows for truthful feedback.',
    'progress_accounting':'Keep births/legacy physical-carrier metrics distinct from accepted acting-parent participants; add/derive participant count rather than silently redefining lineage/physical-parent Selection metrics.',
    'old_post_acceptance_exchange_compatibility':'Existing reproduction_genetic_exchange_schema semantics remain unchanged. Joint transaction enabled mode requires old post-acceptance exchange disabled to avoid double pairing.',
  },
  'deferred_two_slot_comparison':{
    'status':'HOLD_HIGHER_STATE_DEBT','preserves_old_two_child_two_debit_contract':True,
    'required_new_owners':['cross-tick pending pair state','future slot reservation/priority','parent movement/death/eligibility staleness','debit timing/refund','checkpoint/clone/replay','single-parent fairness while slots are reserved'],
    'reason_not_preferred':'The one-slot joint contract closes the observed hard-cap cardinality mismatch without cross-tick state and admits a source-derived cost/credit conservation rule; deferred reservation adds lifecycle/state debt without evidence that two-child semantics are required.'
  },
  'mechanism_admission':{
    'new_mechanism':True,'mechanism_kind':'owner','unexplained_observation_evidence_ids':['EVID-SUBJECT-HEREDITY-LOCAL-REPRODUCTION-ACCEPTANCE-COOCCURRENCE-FUNNEL-RESULT','EVID-SUBJECT-HEREDITY-REPRODUCTION-CAPACITY-TRANSACTION-SEMANTICS-REVIEW'],
    'existing_mechanisms_inadequate_reason':'The existing local reciprocal genetic-exchange producer runs only after independently accepted births and therefore structurally requires two same-tick physical slots. Fresh 409 actor-level evidence observes 1,319 cross local both-valid-candidate pairs but zero with >=2 free slots; rank-only capacity changes cannot create a second slot. No existing owner represents one-slot/two-acting-parent reproduction while conserving ordinary per-child cost/endowment/fertility and separating action participation from genetic parentage.',
  },
  'decision':{'classification':CLASS,'admit_default_off_joint_transaction_engineering':True,'admit_deferred_queue_now':False,'admit_population_or_proposal_retuning':False,'admit_active_search':False,'scientific_activation_authorized':False,'selection_qualification':False,'V7_authorized':False,'engineering_version_planned':'0.277.0','full_validation_required':True,'next_component':NEXT,
    'claim_boundary':'Admission is architectural and default-off only. It does not prove joint reproduction improves fitness, does not activate it scientifically, and does not authorize Selection/V7.'}
 }
 return {**unsigned,'review_canonical_sha256':canonical(unsigned)}

def main():
 import argparse
 ap=argparse.ArgumentParser(); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args(); r=build_review(); a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'classification':r['decision']['classification'],'review_canonical_sha256':r['review_canonical_sha256'],'file_sha256':sha(a.output),'next_component':r['decision']['next_component']},ensure_ascii=False))
if __name__=='__main__': main()
