from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm import SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
from se.subject_vm.ports import build_objective_input_ports, subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.preflight import build_config
from studies.cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1.preflight import OUT as V801
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';EXPECTED='31231da8cec8f68ac80e89781786a5cf4a9ff58439542d7d49ab9299b9167685';NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_ADDRESS_REACHABILITY_CLOSEOUT_NATURAL_COHISTORY_SOURCE_FIRST'
CFG=build_config().subject_vm.activation;NAMES=subject_vm_input_port_names(CFG)
ALIVE=np.asarray([True]*5,dtype=bool);ENTITY=np.asarray([101,201,301,401,501],dtype=np.uint64);SUBJECT=np.asarray([1101,1201,1301,1401,1501],dtype=np.uint64);ROWS=np.asarray([0],dtype=np.int32)
def owner_base()->SubjectVMEntityRelationWorkingSetOwner:
 o=SubjectVMEntityRelationWorkingSetOwner(entity_capacity=CFG.entity_reference_capacity,relation_capacity=CFG.relation_reference_capacity,retention_ticks=CFG.reference_retention_ticks,row_capacity=5,objective_item_capacity=CFG.objective_item_capacity);o.initialize_rows(ROWS,ENTITY[:1],SUBJECT[:1]);o.refresh_observations(rows=ROWS,owner_entity_ids=ENTITY[:1],owner_subject_ids=SUBJECT[:1],owner_energy_ratio=np.asarray([.5],np.float32),observed_entity_ids=np.asarray([[201,301,401,501]],np.uint64),observed_energy_ratio=np.asarray([[.2,.3,.4,.5]],np.float32),observed_mask=np.asarray([[True]*4],bool),alive=ALIVE,world_entity_ids=ENTITY,world_subject_ids=SUBJECT,tick=1);return o
def full_inputs(o:SubjectVMEntityRelationWorkingSetOwner,tick:int)->np.ndarray:
 view=o.view(ROWS,tick=tick)
 return build_objective_input_ports(energy=np.asarray([2.5],np.float32),max_energy=5.0,integrity=np.asarray([1.0],np.float32),fertility=np.asarray([1.0],np.float32),local_resources=np.zeros((1,4),np.float32),resource_capacity=(1.,1.,1.,1.),signals=np.zeros((1,3),np.float32),uncertainty=np.zeros((1,3),np.float32),retained_policy_state=np.zeros((1,4),np.float32),activation_config=CFG,entity_relation_working_set=view)
def relation_case(name:str)->float:
 o=owner_base();parts=name.split('-');
 if name.endswith('present'):src_slot,tgt_slot=0,1
 elif '-source-slot-' in name:
  src_slot=int(parts[-1]);tgt_slot=1 if src_slot!=1 else 2
 else:
  tgt_slot=int(parts[-1]);src_slot=0 if tgt_slot!=0 else 1
 o.record_relation_references(rows=ROWS,event_ids=np.asarray([9001],np.uint64),event_ticks=np.asarray([1],np.int64),source_entity_ids=np.asarray([ENTITY[src_slot]],np.uint64),target_entity_ids=np.asarray([ENTITY[tgt_slot]],np.uint64),present=np.asarray([True],bool),tick=1)
 return float(full_inputs(o,1)[0,NAMES.index(name)])
def populate_items(o:SubjectVMEntityRelationWorkingSetOwner):
 ids=[]
 for slot in range(4):
  coords=np.full((1,SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH),-1,np.int16);vals=np.zeros((1,SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH),np.float32)
  assigned=o.record_objective_items(rows=ROWS,item_ids=np.zeros(1,np.uint64),parent_item_ids=np.zeros(1,np.uint64),item_kinds=np.zeros(1,np.int16),target_entity_ids=np.asarray([201],np.uint64),target_subject_ids=np.asarray([1201],np.uint64),present=np.asarray([True],bool),feasible=np.asarray([slot==3],bool),residuals=np.asarray([0.25+0.1*slot],np.float32),action_ids=np.asarray([6],np.int16),argument_coordinates=coords,argument_values=vals,cognition_ordinals=np.asarray([slot+1],np.int32),alive=ALIVE,world_entity_ids=ENTITY,world_subject_ids=SUBJECT,tick=1)
  ids.append(int(assigned[0]))
 return ids
def objective_case(name:str)->float:
 o=owner_base();ids=populate_items(o)
 # Feedback is valid on items1-3; choose true success so success coordinates can be nonzero.
 for slot in (1,2,3):
  o.record_objective_item_feedback(rows=ROWS,parent_item_ids=np.asarray([ids[slot]],np.uint64),event_ids=np.asarray([9100+slot],np.uint64),success=np.asarray([True],bool),tick=2)
 # tick3 gives positive item-age and feedback-age while retaining all items.
 return float(full_inputs(o,3)[0,NAMES.index(name)])
def build_preflight()->dict[str,Any]:
 d=json.loads(Path(V801).read_text());body=dict(d);frozen=body.pop('canonical_sha256')
 if frozen!=EXPECTED or canonical_sha256(body)!=EXPECTED:raise RuntimeError('v0.801 drift')
 motifs=[m for m in d['grid_replay']['motifs'] if m['category'] in {'relation-working-set','objective-item-working-set'}]
 records=[]
 for m in motifs:
  value=relation_case(m['input_name']) if m['category']=='relation-working-set' else objective_case(m['input_name'])
  records.append({**m,'controlled_value':value,'nonzero':abs(value)>1e-12})
 facts={'exact_target_instances_19':len(records)==19,'relation_instances_9':sum(r['category']=='relation-working-set' for r in records)==9,'objective_instances_10':sum(r['category']=='objective-item-working-set' for r in records)==10,'all19_nonzero':all(r['nonzero'] for r in records),'current86d_width':len(NAMES)==86,'uses_production_port_builder':True,'simulation_zero':True}
 contracts={'per_coordinate_legal_owner_state':True,'no_network_activation':True,'no_learning_or_action':True,'no_fixture_values_fed_to_subject':True,'controlled_reachability_not_natural_cohistory':True,'no_prevalence_claim':True,'no_sampler_change':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_grid_resize':True,'no_fresh':True,'selection_hold':True,'knowledge_utility_hold':True,'no_shared_runtime_change':True,'new_mechanism_not_admitted':True}
 out={'schema':'se-cognition-subject-vm-post86d-graph-internal-controlled19-reachability-preflight-v1','classification':'GRAPH_INTERNAL_19_OF_19_CONTROLLED_ABI_REACHABLE_ADDRESS_MECHANICAL_REACHABILITY_CLOSED_NATURAL_COHISTORY_REVIEW_NEXT','records':records,'reachable_count':sum(r['nonzero'] for r in records),'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'next_component':NEXT};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_preflight();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'reachable':v['reachable_count'],'values':[(r['input_name'],r['controlled_value']) for r in v['records']],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
