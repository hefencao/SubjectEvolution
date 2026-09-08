from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
SOURCES={
 'v0854':(ROOT/'studies/cognition_subject_vm_post86d_share_functional_cohistory_wide_grid_v1/preflight.json','f4921393e52c8e24916f88819028abd55f85840117a4c46b1c5a78c66afe601a'),
 'v0856':(ROOT/'studies/cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1/preflight.json','a998988db8ee04d8a9029254a37033ebe8783aac28906da5983b202193753061'),
 'v0858':(ROOT/'studies/cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1/preflight.json','35461e2b6f9bc52f56b932466d376794626ecd8dc08bada37ad96649c73b57ea'),
 'v0860':(ROOT/'studies/knowledge_compositional_donor_current_full_support_learning_substrate_composition_v1/preflight.json','dbab66d704cfb759ce4bd087040954562e7373d5b36e413eb86c5427a745f948'),
}
SCHEMA='se-knowledge-compositional-donor-operation-learning-colocation-review-v1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_LEARNING_SUBSTRATE_COLOCATION_ENVELOPE'

def _load(path:Path, expected:str)->dict[str,Any]:
 d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
 if got!=expected or canonical_sha256(body)!=expected: raise RuntimeError(f'canonical drift: {path}')
 return d

def build_review()->dict[str,Any]:
 d={k:_load(*v) for k,v in SOURCES.items()}
 wide=d['v0854']; env=d['v0856']; route=d['v0858']; learn=d['v0860']
 triple=wide['family_summary']['share_triple']
 records=env['source_records']
 functional_details=[x for r in records for x in r['functional_details']]
 functional_sources=[r['source_lineage'] for r in records if r['hit_functional_any']]
 facts={
  'v0854_exact':wide['canonical_sha256']==SOURCES['v0854'][1],
  'wide_fixed_8192x256':wide['config_contract']['lineages']==8192 and wide['config_contract']['generations']==256,
  'wide_full_share_structural_all5':triple['lineages_ever_structural']==5 and len(wide['triple_witnesses'])==5,
  'wide_full_share_functional_zero':triple['lineages_ever_functional']==0,
  'all5_witnesses_have_fixed_first_generation':all(int(x['first_structural_generation'])>0 for x in wide['triple_witnesses']),
  'v0856_exact':env['canonical_sha256']==SOURCES['v0856'][1],
  'envelope_all5_fixed':len(records)==5 and all(r['candidate_children']==8192 for r in records),
  'envelope_candidate_births_40960':sum(r['candidate_children'] for r in records)==40960,
  'envelope_owner_hits_427':sum(r['owner_hits'] for r in records)==427,
  'envelope_retained_239':sum(r['hit_triple_retained'] for r in records)==239,
  'envelope_functional_three':len(functional_details)==3,
  'envelope_functional_sources_two':len(functional_sources)==2,
  'v0858_all3_ordinary_route_positive':route['status'].startswith('ALL3_EXACT_CHILDREN_ORDINARY_CONTEXT_PRODUCTION_SHARE_CANDIDATE_ROUTE_POSITIVE'),
  'v0860_exact':learn['canonical_sha256']==SOURCES['v0860'][1],
  'v0860_topology_nonregression':bool(learn['source_facts']['topology_trace_exact_all_generations']),
  'v0860_fact_learning_joint_nonzero':learn['joint_supply']['lineages_ever_fact_feedback_and_eligibility']>0,
  'same_source_operation_learning_colocation_not_yet_measured':True,
 }
 options={
  'C0_rerun_old_formal_D':{'decision':'REJECT','reason':'Consumed historical D has an immutable topology-only denominator and cannot be repaired by replay/replacement.'},
  'C1_more_operation_scale':{'decision':'REJECT','reason':'Local operation reachability and ordinary-context candidate routing are already positive; more width buys prevalence precision rather than the next missing functional arrow.'},
  'C2_direct_three_functional_children_to_world_learning':{'decision':'REJECT_AS_PRIMARY','reason':'The three children are result-conditioned topology positives and carry no prospectively reconstructed Learning-owner history; using them directly would conflate actuator compatibility with same-source Learning-substrate qualification.'},
  'C3_full_8192x256_current_full_support_replay_first':{'decision':'DEFER','reason':'Broadest joint-supply estimate but substantially higher cost; the wide topology history has zero functional full-SHARE states before the one-birth maturation seam, so it cannot alone close functional+Learning co-location.'},
  'C4_all5_orthogonal_learning_history_plus_fixed_envelope':{'decision':'SELECT','reason':'Replay only the five pre-existing topology-selected first-full-triple lineages under current-full-support to recover previously unobserved generic Learning fields, then execute all five fixed8192-child schedules from v0.856 regardless of parent Learning status. This directly tests compatibility/co-location at low cost while preserving explicit source conditioning.'},
 }
 contracts={
  'source_first_only':True,
  'all_five_prior_topology_witnesses_retained':True,
  'learning_owner_draws_not_used_in_prior_topology_selection':True,
  'reuse_exact_v0854_lineage_identity_sequences':True,
  'reuse_exact_v0856_child_identity_schedule':True,
  'execute_all_8192_children_per_source_unconditionally':True,
  'current_full_support_only':True,
  'topology_nonregression_against_v0854_v0856_required':True,
  'primary_child_colocation_requires_functional_full_share':True,
  'primary_child_colocation_requires_fact_causal_feedback':True,
  'primary_child_colocation_requires_local_eligibility':True,
  'zero_colocation_valid':True,
  'no_Simulation':True,
  'no_Learning_activation':True,
  'no_fresh_science':True,
  'no_new_identity_schedule':True,
  'no_NGLK_or_GenomeOrganization':True,
  'no_old_D_reentry':True,
  'do_not_claim_natural_prevalence':True,
 }
 out={
  'schema':SCHEMA,
  'status':'FUNCTIONAL_VALUE_REVIEW_SELECT_ALL5_ORTHOGONAL_LEARNING_HISTORY_FIXED_COLOCATION_ENVELOPE',
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'observed_boundary':{
   'wide_full_share_structural_lineages':triple['lineages_ever_structural'],
   'wide_full_share_functional_lineages':triple['lineages_ever_functional'],
   'witness_lineages':[int(x['lineage_index']) for x in wide['triple_witnesses']],
   'witness_first_generations':[int(x['first_structural_generation']) for x in wide['triple_witnesses']],
   'fixed_envelope_births':sum(r['candidate_children'] for r in records),
   'fixed_envelope_owner_hits':sum(r['owner_hits'] for r in records),
   'fixed_envelope_functional_children':len(functional_details),
   'fixed_envelope_functional_sources':functional_sources,
   'learning_fact_joint_ever_on_v0860_reference_history':learn['joint_supply']['lineages_ever_fact_feedback_and_eligibility'],
  },
  'options':options,
  'selected_next':NEXT,
  'claim_boundary':'Information-value/source-first route selection only. It does not establish same-source co-location, Learning write, donor knowledge, transfer, composition or prevalence.',
  'simulation_runs':0,'learning_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
 }
 out['canonical_sha256']=canonical_sha256(out); return out

def validate_review(v:dict[str,Any])->None:
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError('contracts incomplete')
 if v['options']['C4_all5_orthogonal_learning_history_plus_fixed_envelope']['decision']!='SELECT': raise RuntimeError('selected route drift')

def main()->None:
 v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');
 print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'boundary':v['observed_boundary'],'selected':v['selected_next'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
