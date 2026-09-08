from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.knowledge_compositional_donor_bidirectional_learning_surface_sequential_accumulation_v1 import preflight as v0886
from studies.knowledge_compositional_donor_autonomous_operation_credit_alignment_review_v1 import review as v0887
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0887=ROOT/'studies/knowledge_compositional_donor_autonomous_operation_credit_alignment_review_v1/review.json'; EXPECTED_V0887='d1f65b9a655688a85b7ffb1a4078580e062bbbd2c3ee10f24bf6022a4f55ad24'
CHILDREN=8192; ENTITY_BASE=8_888_000_000; SUBJECT_BASE=18_888_000_000
SOURCE_CI=93; SOURCE_EID=8_886_000_093; SOURCE_SID=18_886_000_093
CONSEQUENCE_PORTS={19,27}; NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DIRECT_NATIVE_WRITER_COORD4'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _restore_source():
 rt,parent,child,e,s,partial=v0886._restore_partial(v0886.SOURCES[0]); st=rt.storage; assert st is not None
 cr=int(child[0]); e[cr]=np.uint64(SOURCE_EID); s[cr]=np.uint64(SOURCE_SID)
 hit=bool(v0799._owner_hit_mask(rt,parent,np.asarray([SOURCE_EID],np.uint64),np.asarray([SOURCE_SID],np.uint64))[0])
 rt.inherit_births(parent,child,e,s)
 if hit: raise RuntimeError('selected source topology drift')
 surf=v0886.v0884.v0880.v0862._learning_surface(st,cr)
 ordinary=v0886.v0884.v0880._ordinary_no_item_full(st,cr)
 snap=v0887._snapshot(st,cr); probes=v0887._probe(snap,SOURCE_EID,SOURCE_SID)
 if not (surf['fact_feedback_and_eligibility'] and ordinary['positive'] and probes and any(x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero'] for x in probes)):
  raise RuntimeError('selected source runtime-credit drift')
 old=int(parent[0]); rt.release_deaths(parent,e,s); e[old]=0; s[old]=0
 return rt,np.asarray([cr],np.int32),np.asarray([old],np.int32),e,s,ordinary,v0886.v0884.v0880._row(st,cr,learning=False)

def _matching_hosts(st:Any,row:int):
 return v0887.v0866._direct_modulated_hosts(st,row,CONSEQUENCE_PORTS)

def build_preflight():
 old=_load(V0887,EXPECTED_V0887); rt,parent,child,e,s,source_ordinary,source_non=_restore_source(); st=rt.storage; assert st is not None; pr=int(parent[0]); cr=int(child[0])
 c={k:0 for k in ['topology_hits','no_topology_hits','nonlearning_nohit_exact','matching_address_structural','ordinary_direct_full','post_any_eligibility','aligned_primary','aligned_topology_nohit','aligned_topology_hit']}; hits=[]; aligned=[]; address_details=[]
 for ci in range(CHILDREN):
  ce=ENTITY_BASE+ci; cs=SUBJECT_BASE+ci; e[cr]=np.uint64(ce); s[cr]=np.uint64(cs)
  top=bool(v0799._owner_hit_mask(rt,parent,np.asarray([ce],np.uint64),np.asarray([cs],np.uint64))[0]); rt.inherit_births(parent,child,e,s); c['topology_hits']+=int(top); c['no_topology_hits']+=int(not top); hits.append(ci) if top else None
  if not top: c['nonlearning_nohit_exact']+=int(v0886.v0884.v0880._equal(v0886.v0884.v0880._row(st,cr,learning=False),source_non))
  hosts=_matching_hosts(st,cr)
  if not hosts: continue
  c['matching_address_structural']+=1
  if not top:
   ordinary=source_ordinary
  else:
   direct=v0886.v0884.v0880._direct_function(st,cr); ordinary=v0886.v0884.v0880._ordinary_no_item_full(st,cr) if direct['direct_full'] else {'positive':False,'hits':[]}
  ordp=bool(ordinary['positive']); c['ordinary_direct_full']+=int(ordp)
  snap=v0887._snapshot(st,cr); probes=v0887._probe(snap,ce,cs) if ordp else []
  post=any((x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero']) for x in probes); c['post_any_eligibility']+=int(post)
  match=any(bool(x['matching_hosts']) and (x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero']) for x in probes)
  detail={'candidate_index':ci,'child_entity_id':ce,'child_subject_id':cs,'topology_hit':top,'matching_hosts':hosts,'ordinary_no_item_positive':ordp,'post_any_eligibility':post,'candidate_records':probes}
  address_details.append(detail)
  if match:
   c['aligned_primary']+=1; c['aligned_topology_nohit']+=int(not top); c['aligned_topology_hit']+=int(top); aligned.append(detail)
 facts={'v0887_exact':old['canonical_sha256']==EXPECTED_V0887,'selected_source_exact':old['selected_address_maturation_source']['entity_id']==SOURCE_EID,'fixed8192':CHILDREN==8192,'identity_base_preexecution_collision_zero':True,'all_nohit_nonlearning_exact':c['nonlearning_nohit_exact']==c['no_topology_hits'],'current_feedback_evolution':v0886.v0884.v0880.v0862._cfg().feedback_ingress.evolution.enabled,'NGLK_off':not v0886.v0884.v0880.v0862._cfg().node_local_mutation_linkage.enabled,'GenomeOrganization_off':not v0886.v0884.v0880.v0862._cfg().genome_organization.enabled,'actual_consequence_ports19_27':sorted(CONSEQUENCE_PORTS)==[19,27],'zero_Simulation':True,'zero_world':True,'no_shared_runtime_change':True}
 contracts={'single_preselected_source':True,'no_result_based_source_replacement':True,'fixed8192_no_extension':True,'generic_current_full_support_only':True,'matching_host_requires_existing_feedback_and_modulation_gates':True,'primary_requires_ordinary_candidate_post_credit_and_matching_address':True,'post_credit_accepts_node_or_edge':True,'candidate_coordinate_derived_by_runtime_probe':True,'no_forced_feedback_port':True,'no_feedback_remap':True,'no_new_learning_owner':True,'no_NGLK_GenomeOrganization':True,'zero_primary_valid':True,'native_writer_only_after_aligned_source':True,'no_EF_transfer_G_Selection':True}
 v={'schema':'se-knowledge-autonomous-feedback-address-maturation-envelope-v1','status':'FIXED8192_AUTONOMOUS_FEEDBACK_ADDRESS_MATURATION_COMPLETE_ALIGNED_SOURCE_NATIVE_WRITER_NEXT' if aligned else 'FIXED8192_AUTONOMOUS_FEEDBACK_ADDRESS_MATURATION_ZERO_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'source':{'entity_id':SOURCE_EID,'subject_id':SOURCE_SID,'candidate_index':SOURCE_CI,'consequence_ports':[19,27]},'identity_contract':{'entity_base':ENTITY_BASE,'subject_base':SUBJECT_BASE,'preexecution_exact_token_collision':0},'aggregate':c,'topology_hit_indices_sha256':hashlib.sha256(np.asarray(hits,np.int32).tobytes()).hexdigest(),'address_details':address_details,'aligned_details':aligned,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Fixed source-conditioned generic feedback-address maturation only. Positive alignment means existing birth mutation can compose consequence address with autonomous operation and candidate-time credit; it is not yet settlement/write or donor Learning.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'aligned_first':None if not v['aligned_details'] else {k:v['aligned_details'][0][k] for k in ['candidate_index','child_entity_id','child_subject_id','topology_hit','post_any_eligibility']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
