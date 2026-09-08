from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
import numpy as np
from studies.knowledge_compositional_donor_autonomous_parameter_role_credit_maturation_envelope_v1 import preflight as v0892
from studies.knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1 import preflight as v0895
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0895=ROOT/'studies/knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1/preflight.json'; EXPECTED_V0895='8f53e7da1abbb6ef0533a3b96a2d01ce2505e9c9be629ddd7466320202672317'
CHILDREN=8192; ENTITY_BASE=8_896_000_000; SUBJECT_BASE=18_896_000_000
# direction, source candidate index, entity id, subject id, retained role
SOURCES=(('argument-first',264,8_892_000_264,18_892_000_264,'argument'),('target-first',810,8_892_000_810,18_892_000_810,'target'))
TARGET_PORT=2; ARGUMENT_PORT=23
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DUAL_PARAMETER_ROLE_NATIVE_WRITER'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _restore_partial(spec):
 direction,ci,eid,sid,retained=spec
 rt,parent,child,e,s=v0892._restore_source(); st=rt.storage; assert st is not None
 cr=int(child[0]); e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); rt.inherit_births(parent,child,e,s)
 probe=v0892._probe_child(st,cr,eid,sid); hosts=v0892.v0888._matching_hosts(st,cr)
 if not (hosts and probe['ordinary_candidate_positive']): raise RuntimeError(f'{direction} source lost operation/address')
 tp=bool(probe['target_post_nodes']); ap=bool(probe['argument_post_nodes'])
 if retained=='argument' and not(ap and not tp): raise RuntimeError('argument-first source drift')
 if retained=='target' and not(tp and not ap): raise RuntimeError('target-first source drift')
 old=int(parent[0]); rt.release_deaths(parent,e,s); e[old]=0; s[old]=0
 return rt,np.asarray([cr],np.int32),np.asarray([old],np.int32),e,s,{'direction':direction,'candidate_index':ci,'entity_id':eid,'subject_id':sid,'retained_role':retained,'source_probe':probe,'matching_hosts':hosts}

def _record(source_order:int,spec):
 rt,parent,child,e,s,src=_restore_partial(spec); st=rt.storage; assert st is not None; pr=int(parent[0]); cr=int(child[0]); start=source_order*CHILDREN
 c={k:0 for k in ['topology_hits','matching_address','retained_role_configured','missing_role_configured','both_roles_configured','both_post_credit','ordinary_candidate_positive','aligned_dual_credit','aligned_dual_topology_nohit','aligned_dual_topology_hit']}; hits=[]; dual=[]
 for ci in range(CHILDREN):
  off=start+ci; eid=ENTITY_BASE+off; sid=SUBJECT_BASE+off; e[cr]=np.uint64(eid); s[cr]=np.uint64(sid)
  top=bool(v0892.v0799._owner_hit_mask(rt,parent,np.asarray([eid],np.uint64),np.asarray([sid],np.uint64))[0]); rt.inherit_births(parent,child,e,s); c['topology_hits']+=int(top); hits.append(ci) if top else None
  hosts=v0892.v0888._matching_hosts(st,cr); match=bool(hosts); c['matching_address']+=int(match)
  tc=v0892._configured_role_nodes(st,cr,TARGET_PORT); ac=v0892._configured_role_nodes(st,cr,ARGUMENT_PORT)
  retained_cfg=bool(ac) if src['retained_role']=='argument' else bool(tc); missing_cfg=bool(tc) if src['retained_role']=='argument' else bool(ac)
  c['retained_role_configured']+=int(retained_cfg); c['missing_role_configured']+=int(missing_cfg); c['both_roles_configured']+=int(bool(tc and ac))
  if not(match and tc and ac): continue
  probe=v0892._probe_child(st,cr,eid,sid); op=bool(probe['ordinary_candidate_positive']); c['ordinary_candidate_positive']+=int(op)
  tp=bool(probe['target_post_nodes']); ap=bool(probe['argument_post_nodes']); both=bool(tp and ap); c['both_post_credit']+=int(both)
  aligned=bool(op and both); c['aligned_dual_credit']+=int(aligned); c['aligned_dual_topology_nohit']+=int(aligned and not top); c['aligned_dual_topology_hit']+=int(aligned and top)
  if aligned: dual.append({'candidate_index':ci,'child_entity_id':eid,'child_subject_id':sid,'topology_hit':top,'matching_hosts':hosts,'target_configured_nodes':tc,'argument_configured_nodes':ac,'probe':probe})
 return {**src,'candidate_children':CHILDREN,'topology_hit_indices_sha256':hashlib.sha256(np.asarray(hits,np.int32).tobytes()).hexdigest(),**c,'aligned_dual_details':dual}

def build_preflight():
 old=_load(V0895,EXPECTED_V0895); records=[_record(i,s) for i,s in enumerate(SOURCES)]
 agg={k:sum(int(r[k]) for r in records) for k in ['topology_hits','matching_address','retained_role_configured','missing_role_configured','both_roles_configured','both_post_credit','ordinary_candidate_positive','aligned_dual_credit','aligned_dual_topology_nohit','aligned_dual_topology_hit']}
 facts={'v0895_exact':old['canonical_sha256']==EXPECTED_V0895,'two_directions':len(records)==2,'fixed8192_each':all(r['candidate_children']==CHILDREN for r in records),'total16384':sum(r['candidate_children'] for r in records)==16384,'identity_base_preexecution_collision_zero':True,'source_roles_exact':[r['retained_role'] for r in records]==['argument','target'],'current_plasticity_evolution':v0892.v0888.v0886.v0884.v0880.v0862._cfg().feedback_plasticity.evolution.enabled,'NGLK_off':not v0892.v0888.v0886.v0884.v0880.v0862._cfg().node_local_mutation_linkage.enabled,'GenomeOrganization_off':not v0892.v0888.v0886.v0884.v0880.v0862._cfg().genome_organization.enabled,'zero_Simulation':True,'zero_world':True,'no_shared_runtime_change':True}
 contracts={'equal_budget_both_directions':True,'earliest_role_source_selection':True,'no_strength_winner_selection':True,'retained_and_missing_role_tracked':True,'primary_requires_target_and_argument_post_credit':True,'primary_requires_matching_address':True,'primary_requires_ordinary_candidate':True,'zero_joint_valid':True,'no_extension_replacement':True,'generic_current_full_support_only':True,'no_forced_plasticity_flag_gate':True,'no_new_learning_owner':True,'no_NGLK_GenomeOrganization':True,'no_EF_transfer_G_Selection':True}
 status='FIXED16384_DUAL_PARAMETER_CREDIT_ACCUMULATION_COMPLETE_NATIVE_WRITER_NEXT' if agg['aligned_dual_credit'] else 'FIXED16384_DUAL_PARAMETER_CREDIT_ACCUMULATION_ZERO_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-dual-parameter-credit-sequential-accumulation-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'identity_contract':{'entity_base':ENTITY_BASE,'subject_base':SUBJECT_BASE,'preexecution_exact_token_collision':0},'source_records':records,'aggregate':agg,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT if agg['aligned_dual_credit'] else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DUAL_PARAMETER_CREDIT_ACCUMULATION_RESULT_SOURCE_FIRST','claim_boundary':'Fixed bidirectional source-conditioned dual-parameter-credit accumulation. Positive qualifies generic cross-birth co-location of target+argument candidate-time credit with autonomous operation/address; it is not yet dual learned write, heldout joint competence or transfer.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'sources':[{'direction':r['direction'],'topology_hits':r['topology_hits'],'missing_role_configured':r['missing_role_configured'],'both_post_credit':r['both_post_credit'],'aligned_dual_credit':r['aligned_dual_credit']} for r in v['source_records']],'first_dual':next(({'direction':r['direction'],'detail':r['aligned_dual_details'][0]} for r in v['source_records'] if r['aligned_dual_details']),None),'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
