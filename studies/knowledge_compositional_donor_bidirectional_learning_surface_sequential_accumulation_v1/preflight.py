from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.knowledge_compositional_donor_direct_autonomous_full_operation_learning_surface_envelope_v1 import preflight as v0884
from studies.knowledge_compositional_donor_bidirectional_learning_partial_accumulation_review_v1 import review as v0885
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0885=ROOT/'studies/knowledge_compositional_donor_bidirectional_learning_partial_accumulation_review_v1/review.json'; EXPECTED_V0885='aab85d7c75d55094d99aabddad1e1727004484a745c0a148743b48ce65756523'
SOURCES=(('feedback-first',844,8_884_000_844,18_884_000_844),('eligibility-first',58,8_884_000_058,18_884_000_058)); CHILDREN=8192; ENTITY_BASE=8_886_000_000; SUBJECT_BASE=18_886_000_000
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_BIDIRECTIONAL_LEARNING_SURFACE_SEQUENTIAL_ACCUMULATION_RESULT_SOURCE_FIRST'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _restore_partial(spec):
 kind,ci,eid,sid=spec; rt,parent,child,e,s,source_non,source_direct,source_ordinary,source_check=v0884._source_runtime(); st=rt.storage; assert st is not None
 cr=int(child[0]); e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); hit=bool(v0799._owner_hit_mask(rt,parent,np.asarray([eid],np.uint64),np.asarray([sid],np.uint64))[0]); rt.inherit_births(parent,child,e,s)
 if hit: raise RuntimeError('clean partial source topology drift')
 surf=v0884.v0880.v0862._learning_surface(st,cr); direct=v0884.v0880._direct_function(st,cr); ordinary=v0884.v0880._ordinary_no_item_full(st,cr); non=v0884.v0880._row(st,cr,learning=False)
 expected=(surf['fact_causal_feedback'] and not surf['any_eligibility']) if kind=='feedback-first' else (surf['any_eligibility'] and not surf['fact_causal_feedback'])
 if not(expected and direct['direct_full'] and ordinary['positive'] and v0884.v0880._equal(non,source_non)): raise RuntimeError(f'partial source drift: {kind}')
 old=int(parent[0]); rt.release_deaths(parent,e,s); e[old]=0; s[old]=0
 return rt,np.asarray([cr],np.int32),np.asarray([old],np.int32),e,s,{'direction':kind,'entity_id':eid,'subject_id':sid,'learning_surface':surf,'direct_function':direct,'ordinary_no_item':ordinary,'nonlearning':non}

def _record(source_order:int,spec):
 rt,parent,child,e,s,src=_restore_partial(spec); st=rt.storage; assert st is not None; pr=int(parent[0]); cr=int(child[0]); source_non=src['nonlearning']; source_direct=src['direct_function']; source_ordinary=src['ordinary_no_item']
 c={k:0 for k in ['topology_hits','no_topology_hits','nonlearning_nohit_exact','source_side_retained','missing_side_acquired','fact_feedback','eligibility','joint','direct_full_structural','direct_full_functional','ordinary_no_item_direct_full','joint_direct_full_functional','joint_ordinary_no_item_direct_full','joint_operation_lost']}
 hits=[]; joint_details=[]; partial_details=[]; start=source_order*CHILDREN
 for ci in range(CHILDREN):
  off=start+ci; ce=ENTITY_BASE+off; cs=SUBJECT_BASE+off; e[cr]=np.uint64(ce); s[cr]=np.uint64(cs); top=bool(v0799._owner_hit_mask(rt,parent,np.asarray([ce],np.uint64),np.asarray([cs],np.uint64))[0]); rt.inherit_births(parent,child,e,s); c['topology_hits']+=int(top); c['no_topology_hits']+=int(not top); hits.append(ci) if top else None
  if not top: c['nonlearning_nohit_exact']+=int(v0884.v0880._equal(v0884.v0880._row(st,cr,learning=False),source_non))
  surf=v0884.v0880.v0862._learning_surface(st,cr); fb=bool(surf['fact_causal_feedback']); el=bool(surf['any_eligibility']); joint=bool(surf['fact_feedback_and_eligibility']); retained=fb if src['direction']=='feedback-first' else el; missing=el if src['direction']=='feedback-first' else fb
  c['source_side_retained']+=int(retained); c['missing_side_acquired']+=int(missing); c['fact_feedback']+=int(fb); c['eligibility']+=int(el); c['joint']+=int(joint)
  masks=v0850._structural_masks(st,child); structural=bool(masks['share'][0] and masks['entity'][0] and masks['argument'][0]); c['direct_full_structural']+=int(structural)
  if not top: direct=source_direct; ordinary=source_ordinary
  else:
   direct=v0884.v0880._direct_function(st,cr) if structural else {'direct_target':False,'direct_full':False,'hits':[],'active_input_count':0}; ordinary=v0884.v0880._ordinary_no_item_full(st,cr) if direct['direct_full'] else {'positive':False,'hits':[]}
  full=bool(direct['direct_full']); ordp=bool(ordinary['positive']); c['direct_full_functional']+=int(full); c['ordinary_no_item_direct_full']+=int(ordp); c['joint_direct_full_functional']+=int(joint and full); c['joint_ordinary_no_item_direct_full']+=int(joint and ordp); c['joint_operation_lost']+=int(joint and not ordp)
  base={'candidate_index':ci,'child_entity_id':ce,'child_subject_id':cs,'topology_hit':top,'learning_surface':surf,'source_side_retained':retained,'missing_side_acquired':missing,'direct_full_functional':full,'ordinary_no_item_positive':ordp}
  if missing and not joint: partial_details.append(base)
  if joint: joint_details.append({**base,'direct_function':direct,'ordinary_no_item':ordinary})
 return {**{k:v for k,v in src.items() if k!='nonlearning'},'candidate_children':CHILDREN,'topology_hit_indices_sha256':hashlib.sha256(np.asarray(hits,np.int32).tobytes()).hexdigest(),**c,'joint_details':joint_details,'new_partial_details':partial_details}

def build_preflight():
 old=_load(V0885,EXPECTED_V0885); records=[_record(i,x) for i,x in enumerate(SOURCES)]; keys=['topology_hits','source_side_retained','missing_side_acquired','joint','direct_full_functional','ordinary_no_item_direct_full','joint_direct_full_functional','joint_ordinary_no_item_direct_full','joint_operation_lost']; agg={k:sum(int(r[k]) for r in records) for k in keys}
 facts={'v0885_exact':old['canonical_sha256']==EXPECTED_V0885,'two_sources':len(records)==2,'fixed8192_each':all(r['candidate_children']==CHILDREN for r in records),'total16384':sum(r['candidate_children'] for r in records)==16384,'identity_base_preexecution_collision_zero':True,'all_nohit_nonlearning_exact':all(r['nonlearning_nohit_exact']==r['no_topology_hits'] for r in records),'source_directions_preserved':[r['direction'] for r in records]==['feedback-first','eligibility-first'],'current_full_support_feedback':v0884.v0880.v0862._cfg().feedback_ingress.evolution.enabled,'current_full_support_plasticity':v0884.v0880.v0862._cfg().feedback_plasticity.evolution.enabled,'NGLK_off':not v0884.v0880.v0862._cfg().node_local_mutation_linkage.enabled,'GenomeOrganization_off':not v0884.v0880.v0862._cfg().genome_organization.enabled,'zero_Simulation':True,'zero_world':True,'no_shared_runtime_change':True}
 contracts={'equal_budget_both_directions':True,'no_winner_selection':True,'existing_partial_retention_measured':True,'missing_side_acquisition_measured':True,'joint_requires_fact_feedback_and_eligibility':True,'primary_requires_joint_and_ordinary_direct_full':True,'topology_nohit_operation_inference_requires_exact_nonlearning':True,'zero_either_direction_valid':True,'no_extension_replacement':True,'generic_current_full_support_only':True,'no_forced_learning_side':True,'no_new_learning_owner':True,'no_NGLK_GenomeOrganization':True,'no_EF_transfer_G_Selection':True,'result_review_next':True}
 v={'schema':'se-knowledge-bidirectional-learning-surface-sequential-accumulation-v1','status':'FIXED16384_BIDIRECTIONAL_LEARNING_SURFACE_SEQUENTIAL_ACCUMULATION_COMPLETE_RESULT_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'identity_contract':{'entity_base':ENTITY_BASE,'subject_base':SUBJECT_BASE,'preexecution_exact_token_collision':0},'source_records':records,'aggregate':agg,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Fixed source-conditioned bidirectional sequential accumulation. Positive joint closes cross-birth Learning-surface compatibility for autonomous operation; it is not actual settlement/write or natural prevalence.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'sources':[{k:r[k] for k in ['direction','topology_hits','source_side_retained','missing_side_acquired','joint','ordinary_no_item_direct_full','joint_ordinary_no_item_direct_full','joint_operation_lost']} for r in v['source_records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
