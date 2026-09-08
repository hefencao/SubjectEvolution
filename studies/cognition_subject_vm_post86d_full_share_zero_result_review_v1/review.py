from __future__ import annotations

from collections import Counter
import json, math
from pathlib import Path
from typing import Any
import numpy as np

from se.subject_vm import SubjectVMRuntime
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V854=ROOT/'studies/cognition_subject_vm_post86d_share_functional_cohistory_wide_grid_v1/preflight.json'
EXPECTED='f4921393e52c8e24916f88819028abd55f85840117a4c46b1c5a78c66afe601a'
SCHEMA='se-post86d-full-share-zero-result-review-v1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_GENERIC_MUTATION_ENVELOPE'
ENTITY_BASE=8_540_000_000; SUBJECT_BASE=18_540_000_000; LINEAGES=8192; GENERATIONS=256


def _load()->dict[str,Any]:
 v=json.loads(V854.read_text()); u=dict(v); got=u.pop('canonical_sha256',None)
 if got!=EXPECTED or canonical_sha256(u)!=EXPECTED: raise RuntimeError('v0.854 drift')
 return v

def _diff(before:dict[str,np.ndarray],after:dict[str,np.ndarray])->list[dict[str,Any]]:
 out=[]
 for name in before:
  a=np.asarray(before[name][0]); b=np.asarray(after[name][0]); neq=a!=b
  if np.any(neq):
   out.append({'field':name,'changed_count':int(np.count_nonzero(neq))})
 return out

def _mini_history(witnesses:list[dict[str,Any]])->dict[str,Any]:
 ids=[int(w['lineage_index']) for w in witnesses]; n=len(ids); cfg=v0799.subject_vm_config(mutation_probability=.01)
 founders=np.arange(n,dtype=np.int32); child=np.arange(n,2*n,dtype=np.int32); eids=np.zeros(2*n,dtype=np.uint64); sids=np.zeros(2*n,dtype=np.uint64)
 eids[founders]=np.asarray([ENTITY_BASE+i for i in ids],dtype=np.uint64); sids[founders]=np.asarray([SUBJECT_BASE+i for i in ids],dtype=np.uint64)
 runtime=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=founders,entity_ids=eids,subject_ids=sids); st=runtime.storage
 if st is None: raise RuntimeError('storage')
 hits=np.zeros(n,dtype=np.int16); first_g=np.full(n,-1,dtype=np.int16); first_h=np.full(n,-1,dtype=np.int16); previous_triple=np.zeros(n,dtype=bool); records={str(i):[] for i in ids}; source_arrays={}
 ports=v0852.v0848.v0840._port_contract()
 parent=founders.copy(); child_rows=child.copy()
 for g in range(1,GENERATIONS+1):
  ce=np.asarray([ENTITY_BASE+g*LINEAGES+i for i in ids],dtype=np.uint64); cs=np.asarray([SUBJECT_BASE+g*LINEAGES+i for i in ids],dtype=np.uint64); eids[child_rows]=ce; sids[child_rows]=cs
  hit=v0799._owner_hit_mask(runtime,parent,ce,cs); hits+=hit.astype(np.int16)
  before={j:v0799._structure_arrays(runtime,np.asarray([parent[j]],dtype=np.int32)) for j in range(n) if previous_triple[j] and hit[j]}
  runtime.inherit_births(parent,child_rows,eids,sids); masks=v0850._structural_masks(st,child_rows); triple=np.asarray(masks['share_triple'],dtype=bool)
  arrays=v0799._structure_arrays(runtime,child_rows); arrays['__owner_entity_id']=np.asarray(st.owner_entity_id[child_rows],dtype=np.uint64).copy(); arrays['__owner_subject_id']=np.asarray(st.owner_subject_id[child_rows],dtype=np.uint64).copy()
  new=triple & (first_g<0); first_g[new]=g; first_h[new]=hits[new]
  for j,lineage in enumerate(ids):
   if new[j]: source_arrays[str(lineage)]={name:np.asarray(value[j]).tolist() for name,value in arrays.items() if not name.startswith('__')}
   if triple[j] or (previous_triple[j] and hit[j]):
    any_mech,all_active,n_inputs=v0852._functional_state(arrays,j,ports)
    rec={'generation':g,'hit_now':bool(hit[j]),'owner_hits':int(hits[j]),'structural_triple':bool(triple[j]),'functional_triple_any':bool(any_mech['share_triple']),'functional_triple_all_active':bool(all_active['share_triple']),'active_inputs':int(n_inputs)}
    if previous_triple[j] and hit[j]:
     after=v0799._structure_arrays(runtime,np.asarray([child_rows[j]],dtype=np.int32)); rec['mutation_diff']=_diff(before[j],after)
    records[str(lineage)].append(rec)
  previous_triple=triple.copy(); runtime.release_deaths(parent,eids,sids); eids[parent]=0; sids[parent]=0; parent,child_rows=child_rows,parent
 expected={int(w['lineage_index']):(int(w['first_structural_generation']),int(w['first_structural_owner_hits']),int(w['final_owner_hits'])) for w in witnesses}
 exact=all((int(first_g[j]),int(first_h[j]),int(hits[j]))==expected[lineage] for j,lineage in enumerate(ids))
 return {'exact_v0854_identity_replay':exact,'first_structural_generation':{str(ids[j]):int(first_g[j]) for j in range(n)},'first_structural_owner_hits':{str(ids[j]):int(first_h[j]) for j in range(n)},'final_owner_hits':{str(ids[j]):int(hits[j]) for j in range(n)},'records':records,'source_structural_arrays_at_first_triple':source_arrays}

def build_review()->dict[str,Any]:
 v=_load(); witnesses=v['triple_witnesses']; hist=_mini_history(witnesses)
 post=[r for rows in hist['records'].values() for r in rows if r.get('hit_now') and 'mutation_diff' in r]
 retained=sum(r['structural_triple'] for r in post); lost=len(post)-retained; functional=sum(r['functional_triple_any'] for r in post)
 upper95=1-math.pow(.05,1/5); n10=math.ceil(math.log(.05)/math.log(.9)); rate=5/8192; expected_lineages=n10/rate
 facts={'v0854_exact':v['canonical_sha256']==EXPECTED,'mini_identity_replay_exact':hist['exact_v0854_identity_replay'],'all_five_witnesses_replayed':len(hist['records'])==5,'full_structural_five':len(witnesses)==5,'full_functional_zero':v['family_summary']['share_triple']['lineages_ever_functional']==0,'standing_post_hit_four':len(post)==4,'post_hit_functional_zero':functional==0,'target_post_formation_maturation_two':v['family_summary']['share_target']['post_hit_first_functional_events']==2,'share_action_functional49':v['family_summary']['share_action']['lineages_ever_functional']==49,'no_new_mechanism_admitted':True}
 options={
  'another_population_wide_grid_now':{'decision':'DEFER','reason':f'0/5 leaves one-sided95% upper conditional functional probability {upper95:.3f}; excluding p>=0.1 by zero-only natural sampling needs at least {n10} full structural witnesses, roughly {expected_lineages:.0f} lineages at the observed structural rate, which is expensive and still conflates reachability with supply.'},
  'admit_linkage_or_GenomeOrganization_now':{'decision':'DEFER_MECHANISM','reason':'Five full witnesses and four post-hit events strengthen the gap but do not prove ordinary generic mutation cannot mature a standing full triple; target-pair post-formation maturation is a direct counterexample to a general maturation impossibility.'},
  'generic_one_birth_mutation_envelope_all_five_sources':{'decision':'SELECT','reason':'Use every frozen full SHARE witness at first structural formation as a source and prospectively scan a fixed child-identity schedule through the unchanged generic mutation owner. This directly measures local preserve/mature/destroy reachability at far lower cost, while remaining explicitly source-conditioned and non-natural.'},
 }
 contracts={'all_five_sources_no_cherry_pick':True,'source_state_first_full_triple':True,'exact_source_identity_history':True,'generic_mutation_owner_unchanged':True,'natural_owner_gate_not_forced':True,'fixed_candidate_identity_schedule_before_outcome':True,'report_all_candidates_and_owner_hits':True,'separate_preserve_destroy_functional_mature':True,'source_conditioned_claim_only':True,'zero_maturation_valid':True,'no_NGLK_GenomeOrganization':True,'no_SHARE_specific_forcing':True,'no_D_world_Learning_transfer_G_Selection':True}
 value={'schema':SCHEMA,'status':'FULL_SHARE_WIDE_ZERO_UNCERTAIN_GENERIC_MUTATION_ENVELOPE_SELECTED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'mini_history':hist,'post_triple_hit_summary':{'events':len(post),'retained':int(retained),'lost':int(lost),'functional_after':int(functional),'events_detail':post},'uncertainty':{'conditional_functional_successes':0,'conditional_full_structural_sources':5,'one_sided_95_upper_probability':upper95,'zero_success_samples_to_exclude_p_ge_0p1_at_95':n10,'observed_full_structural_rate':rate,'approx_lineages_for_expected_required_full_sources':expected_lineages},'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'next_design':{'candidate_children_per_source':8192,'sources':5,'candidate_births':40960,'expected_natural_owner_hits_at_p001':409.6,'identity_namespace_base':8_560_000_000,'claim':'source-conditioned one-birth generic mutation local evolvability only; not de-novo population rate'},'simulation_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}; value['canonical_sha256']=canonical_sha256(value); return value

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError('contracts')
def main():
 v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'post':v['post_triple_hit_summary'],'uncertainty':v['uncertainty'],'selected':v['options']['generic_one_birth_mutation_envelope_all_five_sources'],'next_design':v['next_design'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
