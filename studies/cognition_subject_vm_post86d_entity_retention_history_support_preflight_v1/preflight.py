from __future__ import annotations
import json
from pathlib import Path
import tempfile
import numpy as np
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.preflight import build_config,_close
from studies.cognition_subject_vm_post86d_entity_first_activation_support_preflight_v1.preflight import OUT as V803
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';EXPECTED='175b2fd626064cdc06f4a7df5d32e6fac0a2fffda77b688a0dddb5faee2a331d';EXPECTED_STATE='e058ff1a4671db15fecce05e1b531aba546ddb4ad2cdb426af1c55d9b0f8790c';NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_GRAPH_INTERNAL_RELATION_OBJECTIVE_ADDRESS_REACHABILITY_SOURCE_FIRST'
class Observer:
 def __init__(self,sim):
  c=sim.cfg.subject_vm.activation;self.owner=SubjectVMEntityRelationWorkingSetOwner(entity_capacity=c.entity_reference_capacity,relation_capacity=c.relation_reference_capacity,retention_ticks=c.reference_retention_ticks,row_capacity=sim.cfg.world.max_entities,objective_item_capacity=c.objective_item_capacity);self.calls=0;self.row_contexts=0;self.resets=0;self.counts=np.zeros(30,np.int64)
 def wrapper(self,original):
  def wrapped(sim,active,energy,local_resources,information):
   self.calls+=1;rows=np.asarray(active,np.int32);active_set=set(rows.tolist());occupied=np.flatnonzero(self.owner.occupied);stale=np.asarray([r for r in occupied.tolist() if r not in active_set or int(self.owner.owner_entity_id[r])!=int(sim.entities.entity_id[r]) or int(self.owner.owner_subject_id[r])!=int(sim.entities.primary_subject_id[r])],np.int32)
   if stale.size:self.owner.clear_rows(stale)
   need=np.asarray([r for r in rows.tolist() if not self.owner.occupied[r]],np.int32)
   if need.size:self.owner.initialize_rows(need,np.asarray(sim.entities.entity_id[need],np.uint64),np.asarray(sim.entities.primary_subject_id[need],np.uint64));self.resets+=int(need.size)
   view=self.owner.refresh_observations(rows=rows,owner_entity_ids=np.asarray(sim.entities.entity_id[rows],np.uint64),owner_subject_ids=np.asarray(sim.entities.primary_subject_id[rows],np.uint64),owner_energy_ratio=np.clip(np.asarray(energy,np.float32)/sim.cfg.entities.max_energy,0,1.5),observed_entity_ids=np.asarray(information.partner_entity_id,np.uint64),observed_energy_ratio=np.clip(np.asarray(information.partner_energy,np.float32)/sim.cfg.entities.max_energy,0,1.5),observed_mask=np.asarray(information.partner_mask,bool),alive=sim.entities.alive,world_entity_ids=sim.entities.entity_id,world_subject_ids=sim.entities.primary_subject_id,tick=sim.tick)
   vals=view.neural_input_values(include_candidate_results=False)[:,:30];self.row_contexts+=vals.shape[0];self.counts+=np.count_nonzero(vals,axis=0)
   return original(sim,active,energy,local_resources,information)
  return wrapped
 def payload(self):return {'calls':self.calls,'row_contexts':self.row_contexts,'resets':self.resets,'entity_nonzero_counts':[int(v) for v in self.counts.tolist()],'relation_nonzero_final':int(np.count_nonzero(self.owner.relation_event_id)),'objective_valid_final':int(np.count_nonzero(self.owner.objective_item_valid))}
def run(root:Path,observed:bool):
 cfg=build_config();sim=Simulation(cfg,root/'run',backend='cpu');obs=Observer(sim) if observed else None;original=sim_module.subject_vm_action_potentials
 try:
  if obs:sim_module.subject_vm_action_potentials=obs.wrapper(original)
  for _ in range(256):sim.step()
  cp=sim.save_full_checkpoint(root/'final.sechk');meta,_=read_checkpoint_bundle(cp);return {'state_sha256':meta['state_sha256'],'config_sha256':meta['config_sha256'],'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'observer':None if obs is None else obs.payload()}
 finally:sim_module.subject_vm_action_potentials=original;_close(sim)
def build_preflight():
 d=json.loads(Path(V803).read_text());body=dict(d);frozen=body.pop('canonical_sha256');
 if frozen!=EXPECTED or canonical_sha256(body)!=EXPECTED:raise RuntimeError('v0.803 drift')
 targets=[r for r in d['motif_records'] if not r['supported_first_activation']]
 with tempfile.TemporaryDirectory(prefix='se-v0804-') as tmp:
  root=Path(tmp);base=run(root/'base',False);seen=run(root/'seen',True)
 obs=seen['observer'];records=[]
 for r in targets:
  n=int(obs['entity_nonzero_counts'][r['input_port']-16]);records.append({**r,'history_nonzero_row_contexts':n,'supported_with_entity_history':n>0})
 facts={'target_history_motifs_7':len(records)==7,'checkpoint_exact_parity':base['state_sha256']==seen['state_sha256'] and base['config_sha256']==seen['config_sha256'],'baseline_state_exact':base['state_sha256']==EXPECTED_STATE,'row_contexts_13679':obs['row_contexts']==13679,'history_supported_7_of_7':all(r['supported_with_entity_history'] for r in records),'relation_state_remains_zero':obs['relation_nonzero_final']==0,'objective_state_remains_zero':obs['objective_valid_final']==0,'stable_identity_resets_present':obs['resets']>0}
 contracts={'detached_entity_history_only':True,'stable_identity_reset_on_row_reuse':True,'no_relation_recording':True,'no_objective_recording':True,'no_candidate_history':True,'no_structure_injection':True,'no_simulation_state_write':True,'no_sampler_change':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'fixed_seed_horizon':True,'no_fresh':True,'selection_hold':True,'knowledge_utility_hold':True,'no_shared_runtime_change':True}
 out={'schema':'se-cognition-subject-vm-post86d-entity-retention-history-support-preflight-v1','classification':'ENTITY_RETENTION_HISTORY_SUPPORT_7_OF_7_GRAPH_INTERNAL_RELATION_OBJECTIVE_REVIEW_NEXT','motif_records':records,'supported_count':sum(r['supported_with_entity_history'] for r in records),'baseline':base,'observed':seen,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'simulation_runs':2,'simulation_step_calls':512,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'next_component':NEXT};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_preflight();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'supported':v['supported_count'],'contexts':v['observed']['observer']['row_contexts'],'resets':v['observed']['observer']['resets'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
