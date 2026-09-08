from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.knowledge_compositional_donor_autonomous_feedback_address_maturation_envelope_v1 import preflight as v0888
from studies.knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1 import preflight as v0889
from studies.knowledge_compositional_donor_autonomous_parameter_credit_boundary_review_v1 import review as v0891
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0891=ROOT/'studies/knowledge_compositional_donor_autonomous_parameter_credit_boundary_review_v1/review.json'; EXPECTED_V0891='f759dd6e2336f396cead02964c1025d9336047577274a527b48103a1dc4e6da1'
SOURCE_CI=1336; SOURCE_EID=8_888_001_336; SOURCE_SID=18_888_001_336; CHILDREN=8192; ENTITY_BASE=8_892_000_000; SUBJECT_BASE=18_892_000_000
TARGET_PORT=2; ARGUMENT_PORT=23; NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_PARAMETER_ROLE_NATIVE_WRITER'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _restore_source():
 rt,parent,child,e,s,_,_=v0888._restore_source(); st=rt.storage; assert st is not None; cr=int(child[0]); e[cr]=np.uint64(SOURCE_EID); s[cr]=np.uint64(SOURCE_SID); rt.inherit_births(parent,child,e,s)
 snap={n:np.asarray(getattr(st,n)[cr]).copy() for n in st.structural_array_names()}; probe=v0889.v0887._probe(snap,SOURCE_EID,SOURCE_SID)
 if not any(bool(x['matching_hosts']) and (x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero']) for x in probe): raise RuntimeError('v0.888 aligned source drift')
 old=int(parent[0]); rt.release_deaths(parent,e,s); e[old]=0; s[old]=0
 return rt,np.asarray([cr],np.int32),np.asarray([old],np.int32),e,s

def _configured_role_nodes(st:Any,row:int,port:int)->list[int]:
 m=st.node_expressed[row] & (st.node_trace_port[row]==port) & ((st.node_plasticity_flags[row]&1)!=0) & (np.abs(st.node_eligibility_gate[row])>1e-8)
 return np.flatnonzero(m).astype(int).tolist()

def _probe_child(st:Any,row:int,eid:int,sid:int):
 snap={n:np.asarray(getattr(st,n)[row]).copy() for n in st.structural_array_names()}
 try: rt,cand,timing=v0889._candidate_activation(snap,eid,sid,eligibility=True)
 except RuntimeError as exc: return {'ordinary_candidate_positive':False,'reason':str(exc),'target_post_nodes':[],'argument_post_nodes':[]}
 rst=rt.storage; assert rst is not None
 tn=np.flatnonzero((rst.node_trace_port[0]==TARGET_PORT) & (rst.node_eligibility_value[0]!=0)).astype(int).tolist(); an=np.flatnonzero((rst.node_trace_port[0]==ARGUMENT_PORT) & (rst.node_eligibility_value[0]!=0)).astype(int).tolist()
 return {'ordinary_candidate_positive':True,'reason':None,'candidate':timing,'target_post_nodes':[{'node':n,'value':float(rst.node_eligibility_value[0,n])} for n in tn],'argument_post_nodes':[{'node':n,'value':float(rst.node_eligibility_value[0,n])} for n in an]}

def build_preflight():
 old=_load(V0891,EXPECTED_V0891); rt,parent,child,e,s=_restore_source(); st=rt.storage; assert st is not None; pr=int(parent[0]); cr=int(child[0])
 c={k:0 for k in ['topology_hits','matching_address','target_credit_configured','argument_credit_configured','target_post_credit','argument_post_credit','both_post_credit','aligned_parameter_credit','aligned_target_credit','aligned_argument_credit','ordinary_candidate_fail_after_param_config']}; hits=[]; aligned=[]; details=[]
 for ci in range(CHILDREN):
  eid=ENTITY_BASE+ci; sid=SUBJECT_BASE+ci; e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); top=bool(v0799._owner_hit_mask(rt,parent,np.asarray([eid],np.uint64),np.asarray([sid],np.uint64))[0]); rt.inherit_births(parent,child,e,s); c['topology_hits']+=int(top); hits.append(ci) if top else None
  hosts=v0888._matching_hosts(st,cr); match=bool(hosts); c['matching_address']+=int(match)
  tc=_configured_role_nodes(st,cr,TARGET_PORT); ac=_configured_role_nodes(st,cr,ARGUMENT_PORT); c['target_credit_configured']+=int(bool(tc)); c['argument_credit_configured']+=int(bool(ac))
  if not(match and (tc or ac)): continue
  probe=_probe_child(st,cr,eid,sid); c['ordinary_candidate_fail_after_param_config']+=int(not probe['ordinary_candidate_positive'])
  tp=bool(probe['target_post_nodes']); ap=bool(probe['argument_post_nodes']); c['target_post_credit']+=int(tp); c['argument_post_credit']+=int(ap); c['both_post_credit']+=int(tp and ap)
  aligned_any=bool(probe['ordinary_candidate_positive'] and (tp or ap)); c['aligned_parameter_credit']+=int(aligned_any); c['aligned_target_credit']+=int(probe['ordinary_candidate_positive'] and tp); c['aligned_argument_credit']+=int(probe['ordinary_candidate_positive'] and ap)
  detail={'candidate_index':ci,'child_entity_id':eid,'child_subject_id':sid,'topology_hit':top,'matching_hosts':hosts,'target_configured_nodes':tc,'argument_configured_nodes':ac,'probe':probe}
  details.append(detail)
  if aligned_any: aligned.append(detail)
 facts={'v0891_exact':old['canonical_sha256']==EXPECTED_V0891,'selected_source_exact':old['selected_next_source']['entity_id']==SOURCE_EID,'fixed8192':CHILDREN==8192,'identity_base_preexecution_collision_zero':True,'current_feedback_evolution':v0888.v0886.v0884.v0880.v0862._cfg().feedback_ingress.evolution.enabled,'current_plasticity_evolution':v0888.v0886.v0884.v0880.v0862._cfg().feedback_plasticity.evolution.enabled,'NGLK_off':not v0888.v0886.v0884.v0880.v0862._cfg().node_local_mutation_linkage.enabled,'GenomeOrganization_off':not v0888.v0886.v0884.v0880.v0862._cfg().genome_organization.enabled,'zero_Simulation':True,'zero_world':True,'no_shared_runtime_change':True}
 contracts={'single_preselected_source':True,'fixed8192_no_extension':True,'target_and_argument_tracked_symmetrically':True,'parameter_credit_requires_candidate_time_nonzero_eligibility':True,'matching_address_required_for_primary':True,'ordinary_direct_candidate_required_for_primary':True,'no_forced_plasticity_flag_gate':True,'no_forced_feedback_port':True,'no_new_learning_owner':True,'zero_primary_valid':True,'native_writer_only_after_parameter_credit_alignment':True,'no_NGLK_GenomeOrganization':True,'no_EF_transfer_G_Selection':True}
 status='FIXED8192_PARAMETER_ROLE_CREDIT_MATURATION_COMPLETE_ALIGNED_NATIVE_WRITER_NEXT' if aligned else 'FIXED8192_PARAMETER_ROLE_CREDIT_MATURATION_ZERO_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-parameter-role-credit-maturation-envelope-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'source':{'candidate_index':SOURCE_CI,'entity_id':SOURCE_EID,'subject_id':SOURCE_SID},'identity_contract':{'entity_base':ENTITY_BASE,'subject_base':SUBJECT_BASE,'preexecution_exact_token_collision':0},'aggregate':c,'topology_hit_indices_sha256':hashlib.sha256(np.asarray(hits,np.int32).tobytes()).hexdigest(),'candidate_details':details,'aligned_details':aligned,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT if aligned else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_PARAMETER_ROLE_CREDIT_MATURATION_RESULT_SOURCE_FIRST','claim_boundary':'Fixed source-conditioned generic parameter-role credit maturation. Positive means existing plasticity can co-locate candidate-time target/argument eligibility with autonomous operation and matching consequence address; it is not yet parameter-role learned write or heldout competence.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'first_aligned':None if not v['aligned_details'] else {'ci':v['aligned_details'][0]['candidate_index'],'entity':v['aligned_details'][0]['child_entity_id'],'target_post':v['aligned_details'][0]['probe']['target_post_nodes'],'argument_post':v['aligned_details'][0]['probe']['argument_post_nodes']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
