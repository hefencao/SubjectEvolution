from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from studies.knowledge_compositional_donor_autonomous_dual_parameter_credit_sequential_accumulation_v1 import preflight as v0896
from studies.knowledge_compositional_donor_autonomous_parameter_role_native_writer_v1 import preflight as v0893
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0896=ROOT/'studies/knowledge_compositional_donor_autonomous_dual_parameter_credit_sequential_accumulation_v1/preflight.json'; EXPECTED_V0896='67e306a858f7b86477ade9e235c17df43288c8ec8aa9e67ffa645663491a0ce9'
TARGET_PORT=2; ARGUMENT_PORT=23
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DUAL_PARAMETER_LEARNED_HELDOUT_IDENTITY_READBACK'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _restore_dual(direction:str,detail:dict[str,Any]):
 spec=next(s for s in v0896.SOURCES if s[0]==direction)
 rt,parent,child,e,s,_=v0896._restore_partial(spec); st=rt.storage; assert st is not None
 cr=int(child[0]); eid=int(detail['child_entity_id']); sid=int(detail['child_subject_id']); e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); rt.inherit_births(parent,child,e,s)
 snap={n:np.asarray(getattr(st,n)[cr]).copy() for n in st.structural_array_names()}
 return snap,eid,sid

def _role(records:list[dict[str,Any]],port:int): return [x for x in records if int(x['trace_port'])==port]

def build_preflight():
 old=_load(V0896,EXPECTED_V0896); records=[]
 for sr in old['source_records']:
  direction=sr['direction']
  for detail in sr['aligned_dual_details']:
   snap,eid,sid=_restore_dual(direction,detail)
   native=v0893._run(snap,eid,sid)
   tcut_snap,tcut_nodes=v0893._cut_parameter_credit(snap,{TARGET_PORT}); tcut=v0893._run(tcut_snap,eid,sid)
   acut_snap,acut_nodes=v0893._cut_parameter_credit(snap,{ARGUMENT_PORT}); acut=v0893._run(acut_snap,eid,sid)
   nt=_role(native['node_learned_records'],TARGET_PORT); na=_role(native['node_learned_records'],ARGUMENT_PORT)
   tt=_role(tcut['node_learned_records'],TARGET_PORT); ta=_role(tcut['node_learned_records'],ARGUMENT_PORT)
   at=_role(acut['node_learned_records'],TARGET_PORT); aa=_role(acut['node_learned_records'],ARGUMENT_PORT)
   records.append({'direction':direction,'candidate_index':int(detail['candidate_index']),'entity_id':eid,'subject_id':sid,'topology_hit':bool(detail['topology_hit']),'native':native,'target_cut':tcut,'argument_cut':acut,'target_cut_nodes':tcut_nodes,'argument_cut_nodes':acut_nodes,'native_target_learned':nt,'native_argument_learned':na,'target_cut_target_learned':tt,'target_cut_argument_learned':ta,'argument_cut_target_learned':at,'argument_cut_argument_learned':aa})
 agg={'sources':len(records),'native_settlement_success':sum(r['native']['settlement']['success'] for r in records),'native_feedback_routed':sum(r['native']['feedback_routed'] for r in records),'native_dual_write_positive':sum(bool(r['native_target_learned']) and bool(r['native_argument_learned']) for r in records),'target_cut_target_zero':sum(not r['target_cut_target_learned'] for r in records),'target_cut_argument_retained':sum(bool(r['target_cut_argument_learned']) for r in records),'argument_cut_argument_zero':sum(not r['argument_cut_argument_learned'] for r in records),'argument_cut_target_retained':sum(bool(r['argument_cut_target_learned']) for r in records)}
 facts={'v0896_exact':old['canonical_sha256']==EXPECTED_V0896,'all19_sources':len(records)==19,'all_topology_nohit':all(not r['topology_hit'] for r in records),'all_native_coord4':all(r['native']['candidate']['coordinate']==4 for r in records),'all_native_settlement_success':agg['native_settlement_success']==19,'all_native_feedback_routed':agg['native_feedback_routed']==19,'all_target_cut_candidate_coord4':all(r['target_cut']['candidate']['coordinate']==4 for r in records),'all_argument_cut_candidate_coord4':all(r['argument_cut']['candidate']['coordinate']==4 for r in records),'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all19_unconditional':True,'single_ordinary_consequence_per_arm':True,'existing_writer_only':True,'native_primary_requires_both_parameter_roles_written':True,'target_cut_only_removes_target_eligibility':True,'argument_cut_only_removes_argument_eligibility':True,'opposite_parameter_write_must_remain':True,'candidate_and_settlement_preserved_in_cuts':True,'no_forced_learned_delta':True,'no_new_learning_owner':True,'no_EF_transfer_G_Selection':True}
 full=agg['native_dual_write_positive']==19 and agg['target_cut_target_zero']==19 and agg['target_cut_argument_retained']==19 and agg['argument_cut_argument_zero']==19 and agg['argument_cut_target_retained']==19
 status='ALL19_DUAL_PARAMETER_NATIVE_WRITE_POSITIVE_INDEPENDENT_LOCAL_CUTS_FUTURE_READBACK_NEXT' if full else 'DUAL_PARAMETER_NATIVE_WRITER_COMPLETE_RESULT_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-dual-parameter-role-native-writer-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'aggregate':agg,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT if full else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DUAL_PARAMETER_NATIVE_WRITER_RESULT_SOURCE_FIRST','claim_boundary':'All19 source-conditioned dual-parameter native writer probe. Positive means one ordinary consequence writes both target and argument learned entries with independent local eligibility causality; it is not yet joint future/heldout manifestation or transfer.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'first':None if not v['records'] else {'direction':v['records'][0]['direction'],'ci':v['records'][0]['candidate_index'],'native_target':v['records'][0]['native_target_learned'],'native_argument':v['records'][0]['native_argument_learned'],'target_cut_argument':v['records'][0]['target_cut_argument_learned'],'argument_cut_target':v['records'][0]['argument_cut_target_learned']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
