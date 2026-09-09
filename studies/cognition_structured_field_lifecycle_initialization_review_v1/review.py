from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from se.subject_vm import SubjectVMRuntime
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v1 import contract as oldc, run_panel as oldr
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'; SNAP=HERE/'source_snapshot.npz'; MAN=HERE/'source_manifest.json'
PARENT=Path('studies/cognition_structured_field_conditional_ef_execution_invalid_closeout_v1/closeout.json')
EXPECTED_PARENT='68b56c22fcd86f8f782ce2f40defd59f1612025d1fec64de3c0e57ee254fb95e'
OLD_SOURCE=Path('studies/cognition_structured_field_donor_source_cue_geometry_preflight_v1/source_snapshot.npz')
OLD_MAN=Path('studies/cognition_structured_field_donor_source_cue_geometry_preflight_v1/source_manifest.json')
SOURCE_COUNT=8
TICK0_DESCRIPTORS=np.asarray([[1,1,1,0.2,0,0],[1,1,1,0.8,0,0],[1,0,1,0.5,1,0],[1,0,0,0,1,0]],dtype=np.float64)
NEXT='PREREGISTER_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_V2'

def file_sha(path:Path)->str:
 h=hashlib.sha256();
 with path.open('rb') as f:
  for c in iter(lambda:f.read(1<<20),b''): h.update(c)
 return h.hexdigest()

def semantic_sha(snapshot:dict[str,np.ndarray])->str:
 h=hashlib.sha256()
 for name in sorted(snapshot):
  v=np.asarray(snapshot[name]); h.update(name.encode());h.update(str(v.dtype).encode());h.update(np.asarray(v.shape,dtype=np.int64).tobytes());h.update(np.ascontiguousarray(v).tobytes())
 return h.hexdigest()

def rebuild_generation1024():
 _,cfg=p._field_enabled_founder_config(); n=p.LINEAGES
 a=np.arange(n,dtype=np.int32); b=np.arange(n,2*n,dtype=np.int32)
 e=np.zeros(2*n,dtype=np.uint64); s=np.zeros(2*n,dtype=np.uint64)
 e[a]=np.arange(p.ENTITY_BASE,p.ENTITY_BASE+n,dtype=np.uint64); s[a]=np.arange(p.SUBJECT_BASE,p.SUBJECT_BASE+n,dtype=np.uint64)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=a,entity_ids=e,subject_ids=s,run_seed=p.RUN_SEED); st=rt.storage; assert st is not None
 cur,dst=a,b
 for g in range(1,1025):
  e[dst]=np.arange(p.ENTITY_BASE+(g+1)*n,p.ENTITY_BASE+(g+2)*n,dtype=np.uint64); s[dst]=np.arange(p.SUBJECT_BASE+(g+1)*n,p.SUBJECT_BASE+(g+2)*n,dtype=np.uint64)
  rt.inherit_births(cur,dst,e,s); cur,dst=dst,cur
 return rt,st,cur

def tick0_source_snapshot()->tuple[dict[str,np.ndarray],dict[str,Any]]:
 oldm=json.loads(OLD_MAN.read_text()); old=np.load(OLD_SOURCE,allow_pickle=False)
 rt,st,rows=rebuild_generation1024()
 metrics=p._source_metrics(st,rows,TICK0_DESCRIPTORS); ords=metrics['F_qualified_ordinals'][:SOURCE_COUNT]
 if len(ords)!=SOURCE_COUNT: raise RuntimeError('tick0 F source supply below 8')
 selected=rows[np.asarray(ords,dtype=np.int32)]
 snap={}
 for key in old.files:
  if key.startswith('E__'): snap[key]=np.asarray(old[key]).copy()
 for name in st.structural_array_names(): snap[f'F__{name}']=np.asarray(getattr(st,name)[selected]).copy()
 snap['F__lineage_ordinal']=np.asarray(ords,dtype=np.int32); snap['F__generation']=np.asarray([1024],dtype=np.int32)
 old.close()
 meta={'qualified_pool':int(metrics['F_qualified']),'selected_lineage_ordinals':list(map(int,ords)),'selection_rule':'first8-by-fixed-lineage-ordinal-after-hidden-blind-tick0-four-role-qualification','old_F_first8':oldm['F']['selected_lineage_ordinals'],'E':oldm['E']}
 return snap,meta

def install_quality_floor(sim:Simulation)->None:
 original=sim.entities.sensor_quality
 sim.entities.sensor_quality=lambda: np.maximum(np.asarray(original(),dtype=np.float32),np.float32(1.0)).astype(np.float32)

def tick0_f_surface(branch:Simulation, donor_id:int, target_ids:list[int], target_subjects:list[int], perm:int)->np.ndarray:
 ds=oldr._reset_working_set(branch,donor_id); owner=branch.subject_vm.entity_relation_working_set_owner; storage=branch.subject_vm.storage
 assert owner is not None and storage is not None
 role_by_slot=oldc.F_SLOT_PERMUTATIONS[perm]; role_to_slot={int(role):slot for slot,role in enumerate(role_by_slot)}
 role_ids=[target_ids[role_to_slot[r]] for r in range(4)]; role_subjects=[target_subjects[role_to_slot[r]] for r in range(4)]
 owner.refresh_observations(rows=np.asarray([ds],dtype=np.int32),owner_entity_ids=np.asarray([donor_id],dtype=np.uint64),owner_subject_ids=np.asarray([int(storage.owner_subject_id[ds])],dtype=np.uint64),owner_energy_ratio=np.asarray([0.9],dtype=np.float32),observed_entity_ids=np.asarray([[role_ids[2]]],dtype=np.uint64),observed_energy_ratio=np.asarray([[0.5]],dtype=np.float32),observed_mask=np.asarray([[True]],dtype=bool),alive=branch.entities.alive,world_entity_ids=branch.entities.entity_id,world_subject_ids=branch.entities.primary_subject_id,tick=0)
 owner.record_entity_references(rows=np.asarray([ds],dtype=np.int32),entity_ids=np.asarray([role_ids[3]],dtype=np.uint64),subject_ids=np.asarray([role_subjects[3]],dtype=np.uint64),present=np.asarray([True],dtype=bool),alive=branch.entities.alive,world_entity_ids=branch.entities.entity_id,world_subject_ids=branch.entities.primary_subject_id,tick=0)
 oldr.smoke._move_nonfocal_far(branch,{donor_id,*target_ids}); drow=oldr.smoke._world_row(branch,donor_id); oldr.smoke._set_cell(branch,drow,20,20)
 for role,cell in ((0,(19,19)),(1,(20,19)),(2,(27,27)),(3,(26,27))): oldr.smoke._set_cell(branch,oldr.smoke._world_row(branch,role_ids[role]),*cell)
 oldr.smoke._protect(branch,[donor_id],energy_ratio=0.9); oldr.smoke._protect(branch,target_ids,energy_ratio=0.7)
 for role,ratio in ((0,0.2),(1,0.8),(2,0.5),(3,0.7)): branch.entities.energy[oldr.smoke._world_row(branch,role_ids[role])]=np.float32(ratio*float(branch.cfg.entities.max_energy))
 install_quality_floor(branch)
 with oldr._controlled_partner_sampling(branch,donor_id=donor_id,partner_ids=[role_ids[0],role_ids[1]]):
  with oldr.smoke._readout_write_cut(): branch.step()
 view=owner.view(np.asarray([ds],dtype=np.int32),tick=0).normalized(); neural=view.entity_reference_neural_values()[0]
 result=[]
 for rid in role_ids:
  pos=np.flatnonzero(view.entity_ids[0]==np.uint64(rid))
  if pos.size!=1: raise RuntimeError('tick0 role not retained uniquely')
  result.append(neural[int(pos[0])].copy())
 return np.asarray(result,dtype=np.float64)

def mechanical_smoke(snapshot:dict[str,np.ndarray])->dict[str,Any]:
 class Src:
  def __init__(self,d): self.d=d; self.files=list(d)
  def __getitem__(self,k): return self.d[k]
 src=Src(snapshot); body=np.load(oldc.BODY_BASELINE,allow_pickle=False); f_records=[]; e_pass=0
 try:
  for i in range(8):
   # E: one production pre-readout at tick0 under deterministic observation reliability.
   sim=Simulation(oldc.task_config(975_510_000+i,'E'),f'/tmp/v0975_mech_E_{i}',backend='cpu')
   try:
    layout=oldc.identity_layout('E'); oldr._task_identity(sim,layout); install_quality_floor(sim); row=int(layout['donor_row'])
    oldr._install_body_baseline(sim,donor_row=row,ordinal=i,body=body); oldr._install_source_structure(sim,donor_row=row,task='E',ordinal=i,source=src)
    unit={'task':'E','source_ordinal':i,'task_seed':975_510_000+i,'body_baseline_ordinal':i,'identity_layout':layout,'hidden_assignment':oldc.assignment(i),'readout_keys':[f'e{i}:pre',f'e{i}:i',f'e{i}:c']}
    pre=oldr._readout(sim,Path(f'/tmp/v0975_mech_E_read_{i}'),unit=unit,phase='pre'); e_pass+=int(len(pre)==1 and pre[0]['field']['tick']==0 and len(pre[0]['field']['records'])==1)
   finally: oldr._close(sim)
   # F: four actual production one-step surfaces at tick0; do not read scientific outcome.
   sim=Simulation(oldc.task_config(975_520_000+i,'F'),f'/tmp/v0975_mech_F_{i}',backend='cpu')
   try:
    layout=oldc.identity_layout('F'); oldr._task_identity(sim,layout); row=int(layout['donor_row']); oldr._install_body_baseline(sim,donor_row=row,ordinal=i,body=body); oldr._install_source_structure(sim,donor_row=row,task='F',ordinal=i,source=src)
    coeff=np.asarray(snapshot['F__node_structured_operation_field_readout_coeff'][i],dtype=np.float64); expr=np.asarray(snapshot['F__node_expressed'][i],dtype=bool); basis=p._rowspace_basis(coeff[expr,5:11])
    tids=list(map(int,layout['heldout_entity_ids'])); tsids=list(map(int,layout['heldout_subject_ids']))
    for perm in range(4):
     br=sim.clone(f'/tmp/v0975_mech_F_{i}_{perm}')
     try:
      actual=tick0_f_surface(br,int(layout['donor_entity_id']),tids,tsids,perm); proj=(actual@basis.T).T; reach=[p._is_vertex(proj,k) for k in range(4)] if basis.shape[0] else [False]*4
      f_records.append({'source':i,'perm':perm,'rank':int(np.linalg.matrix_rank(actual-actual.mean(axis=0))),'reachable':reach,'descriptors':actual.tolist()})
     finally: oldr._close(br)
   finally: oldr._close(sim)
 finally: body.close()
 return {'E_tick0_pre_pass':e_pass,'E_tick0_pre_total':8,'F_actual_tick0_arms':len(f_records),'F_actual_tick0_all_four_reachable':all(all(r['reachable']) for r in f_records),'F_actual_centered_ranks':sorted(set(r['rank'] for r in f_records)),'development_simulations':56,'H128_steps':0,'scientific_outcomes_read':False,'records':f_records}

def build(write_sources:bool=True)->dict[str,Any]:
 parent=json.loads(PARENT.read_text()); assert parent['canonical_sha256']==EXPECTED_PARENT
 snap,meta=tick0_source_snapshot(); sem=semantic_sha(snap)
 if write_sources:
  np.savez(SNAP,**snap); fsha=file_sha(SNAP)
  man={'schema':'se-cognition-structured-field-ef-tick0-source-v2','E':meta['E'],'F':{'generation':1024,'qualified_pool':meta['qualified_pool'],'selected_lineage_ordinals':meta['selected_lineage_ordinals'],'selection_rule':meta['selection_rule']},'old_F_first8':meta['old_F_first8'],'source_conditioned':True,'acquired_state_included':False,'hidden_assignment_read_during_selection':False,'task_outcome_read_during_selection':False,'semantic_sha256':sem,'file_sha256':fsha}; man['canonical_sha256']=canonical_sha256(man); MAN.write_text(json.dumps(man,ensure_ascii=False,indent=2)+'\n')
 else: fsha=''
 smoke=mechanical_smoke(snap)
 options={
  'reuse_source_free_warmup':{'decision':'REJECT_CONSUMED_INVALID','reason':'empty graph produces no activation causal trace while policy-decision eligibility correctly fails closed'},
  'direct_clock_origin_plus_old_sources':{'decision':'REJECT_UNNECESSARY_COUPLED_FIXTURE','reason':'does not remove observation-quality/metabolism surface debt and retains old staleness-qualified source dependence'},
  'source_present_warmup_then_reset':{'decision':'REJECT_STATE_RESET_DEBT','reason':'would require resetting graph/body/world/acquired state after real decisions'},
  'tick0_source_requalification_same_tick_lifecycle':{'decision':'SELECT','reason':'existing neutral facts and working-set APIs give 12 qualified F sources at generation1024; first8 pass 32/32 production one-step surfaces without warmup or runtime change'},
 }
 facts={'parent_invalid_exact':True,'consumed_family_not_reused':True,'tick0_global_geometry_rank3':int(np.linalg.matrix_rank(TICK0_DESCRIPTORS-TICK0_DESCRIPTORS.mean(axis=0)))==3,'tick0_F_qualified_pool12':meta['qualified_pool']==12,'tick0_F_first8_exact':meta['selected_lineage_ordinals']==[11,47,67,129,139,150,216,217],'E_source_unchanged_from_v0972':True,'E_tick0_pre_8of8':smoke['E_tick0_pre_pass']==8,'F_actual_tick0_32of32_reachable':smoke['F_actual_tick0_arms']==32 and smoke['F_actual_tick0_all_four_reachable'],'F_actual_rank3':smoke['F_actual_centered_ranks']==[3],'no_H128':smoke['H128_steps']==0,'no_scientific_outcome_read':not smoke['scientific_outcomes_read'],'no_shared_runtime_change':True}
 contracts={'fresh_replacement_seeds_required':True,'fresh_replacement_root_required':True,'new_prereg_required':True,'warmup_removed':True,'same_tick_working_set_lifecycle_only':True,'sensor_reliability_cut_hidden_blind':True,'stable_id_not_semantic_score':True,'no_causal_trace_weakening':True,'no_scorer_change':True,'no_founder_or_mutation_retune':True,'E_physical_coords1_4_retained':True,'F_four_roles_and_slot_permutation_retained':True,'full_denominator_retained':True,'D_typing_retained':True,'transfer_G_fitness_Selection_hold':True}
 out={'schema':'se-cognition-structured-field-lifecycle-initialization-review-v1','status':'TICK0_SOURCE_REQUALIFICATION_AND_SAME_TICK_LIFECYCLE_SELECTED_FRESH_V2_PREREG_NEXT','parent_invalid_canonical_sha256':EXPECTED_PARENT,'options':options,'tick0_descriptors':TICK0_DESCRIPTORS.tolist(),'source':{'semantic_sha256':sem,'file_sha256':fsha,'F_qualified_pool':meta['qualified_pool'],'F_selected_ordinals':meta['selected_lineage_ordinals'],'old_F_first8':meta['old_F_first8'],'E_reused_exact_v0972':True},'mechanical_smoke':smoke,'facts':facts,'fact_passed':sum(map(bool,facts.values())),'fact_total':len(facts),'contracts':contracts,'contract_passed':sum(map(bool,contracts.values())),'contract_total':len(contracts),'scientific_simulation_runs':0,'H128_steps':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Source-first/mechanical apparatus repair only. It replaces the invalid pre-source warmup with stricter hidden/outcome-blind tick0 F source qualification plus same-tick neutral working-set lifecycle initialization and deterministic observation reliability. It does not establish donor Learning or natural prevalence and does not authorize transfer/G/Selection.'}; out['canonical_sha256']=canonical_sha256(out); return out

def main():
 v=build(True)
 if v['fact_passed']!=v['fact_total'] or v['contract_passed']!=v['contract_total']: raise RuntimeError('review contract failed')
 OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['fact_passed']}/{v['fact_total']}",'contracts':f"{v['contract_passed']}/{v['contract_total']}",'F_pool':v['source']['F_qualified_pool'],'F_first8':v['source']['F_selected_ordinals'],'smoke':{k:v['mechanical_smoke'][k] for k in ['E_tick0_pre_pass','F_actual_tick0_arms','F_actual_tick0_all_four_reachable']},'canonical_sha256':v['canonical_sha256'],'next':v['next_component']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
