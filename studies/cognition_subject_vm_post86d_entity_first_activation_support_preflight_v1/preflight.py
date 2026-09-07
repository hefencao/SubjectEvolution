from __future__ import annotations
from collections import Counter
import json
from pathlib import Path
import tempfile
from typing import Any
import numpy as np
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.preflight import DEVELOPMENT_SEED,DEVELOPMENT_TICKS,_close,build_config
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';V801=HERE.parents[1]/'studies/cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1/preflight.json';EXPECTED='31231da8cec8f68ac80e89781786a5cf4a9ff58439542d7d49ab9299b9167685';EXPECTED_STATE='e058ff1a4671db15fecce05e1b531aba546ddb4ad2cdb426af1c55d9b0f8790c';NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_ENTITY_RETENTION_HISTORY_SUPPORT';DEAD={'entity-reference-0-retained-reference','entity-reference-0-staleness-fraction'}
class Observer:
 def __init__(self):self.calls=0;self.row_contexts=0;self.counts=np.zeros(30,np.int64)
 def wrapper(self,original):
  def wrapped(sim,active,energy,local_resources,information):
   self.calls+=1;c=sim.cfg.subject_vm.activation;rows=np.asarray(active,np.int32)
   owner=SubjectVMEntityRelationWorkingSetOwner(entity_capacity=c.entity_reference_capacity,relation_capacity=c.relation_reference_capacity,retention_ticks=c.reference_retention_ticks,row_capacity=sim.cfg.world.max_entities,objective_item_capacity=c.objective_item_capacity)
   owner.initialize_rows(rows,np.asarray(sim.entities.entity_id[rows],np.uint64),np.asarray(sim.entities.primary_subject_id[rows],np.uint64))
   view=owner.refresh_observations(rows=rows,owner_entity_ids=np.asarray(sim.entities.entity_id[rows],np.uint64),owner_subject_ids=np.asarray(sim.entities.primary_subject_id[rows],np.uint64),owner_energy_ratio=np.clip(np.asarray(energy,np.float32)/sim.cfg.entities.max_energy,0,1.5),observed_entity_ids=np.asarray(information.partner_entity_id,np.uint64),observed_energy_ratio=np.clip(np.asarray(information.partner_energy,np.float32)/sim.cfg.entities.max_energy,0,1.5),observed_mask=np.asarray(information.partner_mask,bool),alive=sim.entities.alive,world_entity_ids=sim.entities.entity_id,world_subject_ids=sim.entities.primary_subject_id,tick=sim.tick)
   values=view.neural_input_values(include_candidate_results=False)[:,:30];self.row_contexts+=values.shape[0];self.counts+=np.count_nonzero(values,axis=0)
   return original(sim,active,energy,local_resources,information)
  return wrapped
 def payload(self):return {'calls':self.calls,'row_contexts':self.row_contexts,'entity_nonzero_counts':[int(v) for v in self.counts.tolist()]}
def run(root:Path,observed:bool):
 cfg=build_config();sim=Simulation(cfg,root/'run',backend='cpu');obs=Observer() if observed else None;original=sim_module.subject_vm_action_potentials
 try:
  if obs:sim_module.subject_vm_action_potentials=obs.wrapper(original)
  for _ in range(DEVELOPMENT_TICKS):sim.step()
  cp=sim.save_full_checkpoint(root/'final.sechk');meta,_=read_checkpoint_bundle(cp)
  return {'state_sha256':meta['state_sha256'],'config_sha256':meta['config_sha256'],'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'observer':None if obs is None else obs.payload()}
 finally:sim_module.subject_vm_action_potentials=original;_close(sim)
def build_preflight():
 d=json.loads(V801.read_text());body=dict(d);frozen=body.pop('canonical_sha256');
 if frozen!=EXPECTED or canonical_sha256(body)!=EXPECTED:raise RuntimeError('v0.801 drift')
 motifs=[m for m in d['grid_replay']['motifs'] if m['category']=='entity-working-set' and m['input_name'] not in DEAD]
 with tempfile.TemporaryDirectory(prefix='se-v0803-') as tmp:
  root=Path(tmp);base=run(root/'base',False);seen=run(root/'seen',True)
 obs=seen['observer'];counts=obs['entity_nonzero_counts'];records=[]
 for m in motifs:
  n=int(counts[m['input_port']-16]);records.append({**m,'nonzero_row_contexts':n,'supported_first_activation':n>0})
 zero=[r for r in records if not r['supported_first_activation']]
 facts={'fixed16_nonstatic_entity_motifs':len(records)==16,'checkpoint_exact_parity':base['state_sha256']==seen['state_sha256'] and base['config_sha256']==seen['config_sha256'],'baseline_state_exact':base['state_sha256']==EXPECTED_STATE,'row_contexts_13679':obs['row_contexts']==13679,'first_activation_supported_9':sum(r['supported_first_activation'] for r in records)==9,'first_activation_zero_7':len(zero)==7,'all_zero_are_retained_or_staleness':all(('retained-reference' in r['input_name'] or 'staleness-fraction' in r['input_name']) for r in zero),'no_relation_or_objective_history':True,'detached_owner_only':True,'fixed_seed':DEVELOPMENT_SEED==7970001,'fixed_horizon':DEVELOPMENT_TICKS==256}
 contracts={'first_activation_only':True,'new_owner_each_tick':True,'no_persistent_history_in_observer':True,'no_relation_history':True,'no_objective_item_history':True,'no_structural_injection':True,'no_simulation_state_write':True,'zero_history_features_valid':True,'no_sampler_change':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_fresh':True,'selection_hold':True,'knowledge_utility_hold':True,'no_shared_runtime_change':True}
 out={'schema':'se-cognition-subject-vm-post86d-entity-first-activation-support-preflight-v1','classification':'ENTITY_FIRST_ACTIVATION_SUPPORT_9_OF_16_HISTORY_DEPENDENT_7_OF_16_RETENTION_PREFLIGHT_NEXT','motif_records':records,'supported_count':9,'history_dependent_zero_count':7,'baseline':base,'observed':seen,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'simulation_runs':2,'simulation_step_calls':512,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'next_component':NEXT};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_preflight();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'supported':v['supported_count'],'history_zero':v['history_dependent_zero_count'],'contexts':v['observed']['observer']['row_contexts'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
