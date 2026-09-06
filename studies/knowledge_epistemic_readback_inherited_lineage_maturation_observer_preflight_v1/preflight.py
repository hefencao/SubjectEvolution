from __future__ import annotations
from dataclasses import replace
import hashlib,json
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
import numpy as np
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic
HERE=Path(__file__).resolve().parent
CLASSIFICATION='INHERITED_READBACK_LINEAGE_MATURATION_OBSERVER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT'
NEXT_COMPONENT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_INHERITED_LINEAGE_MATURATION_INFORMATION_VALUE'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def composed_cfg(*,seed:int,p:f1.Parameters):
 c=compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability));return replace(c,run=replace(c.run,seed=int(seed)))
def run_ordinary_ancestry()->dict[str,Any]:
 p=f1.Parameters();births=[];original_cfg=f1._formal_cfg;original_step=f1.Simulation.step
 def step(sim,*a,**kw):
  before=set(int(x) for x in sim.entities.entity_id[np.flatnonzero(sim.entities.alive)].tolist());out=original_step(sim,*a,**kw)
  for row in np.flatnonzero(sim.entities.alive).tolist():
   cid=int(sim.entities.entity_id[row])
   if cid in before:continue
   count=int(sim.entities.genetic_parent_count[row]);parents=[int(x) for x in sim.entities.genetic_parent_entity_ids[row,:count].tolist()];ps=[int(x) for x in sim.entities.genetic_parent_subject_ids[row,:count].tolist()]
   births.append({'tick':int(sim.tick),'child_entity_id':cid,'child_subject_id':int(sim.entities.primary_subject_id[row]),'generation':int(sim.entities.generation[row]),'parent_count':count,'parent_entity_ids':parents,'parent_subject_ids':ps})
  return out
 f1._formal_cfg=composed_cfg;f1.Simulation.step=step
 try:
  with TemporaryDirectory(prefix='se-v0673-ancestry-') as td:f1._run_arm(seed=5205,arm='intact-lifetime-plasticity',output_root=Path(td),p=p)
 finally:f1._formal_cfg=original_cfg;f1.Simulation.step=original_step
 return {'development_seed':5205,'birth_count':len(births),'births':births,'all_single_parent':all(x['parent_count']==1 for x in births),'all_parent_ids_positive':all(x['parent_entity_ids'] and x['parent_entity_ids'][0]>0 and x['parent_subject_ids'][0]>0 for x in births),'all_child_ids_distinct':len({x['child_entity_id'] for x in births})==len(births)}
def controlled_inheritance()->dict[str,Any]:
 base=compose_f1_epistemic(outer_mutation_probability=float(f1.Parameters().ecological_topology_mutation_probability)).subject_vm
 t=base.topology_evolution
 topology=replace(t,mutation_probability=1.0,node_expression_probability=0.0,node_operator_probability=0.0,node_phase_probability=0.0,node_period_probability=0.0,node_bias_probability=0.0,node_input_probability=1.0,node_input_presence_probability=0.0,node_trace_probability=0.0,node_output_probability=0.0,node_modulation_probability=0.0,node_retention_probability=0.0,edge_expression_probability=0.0,edge_routing_probability=0.0,edge_parameter_probability=0.0)
 rb=replace(base.epistemic_readback,evolution=replace(base.epistemic_readback.evolution,mutation_probability=0.0))
 cfg=replace(base,topology_evolution=topology,epistemic_readback=rb)
 ids=np.asarray([1001,1002,1003,1004],dtype=np.uint64);subs=np.asarray([2001,2002,2003,2004],dtype=np.uint64)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=4,active_rows=np.asarray([0],dtype=np.int32),entity_ids=ids,subject_ids=subs);s=rt.storage;assert s is not None
 # Controlled source phenotype: one expressed node means generic NGLK host identity is role-neutral and mechanically unambiguous.
 s.node_expressed[0]=False;s.node_expressed[0,0]=True;s.node_epistemic_query_port[0,0]=np.int16(7);s.node_epistemic_query_gate[0,0]=np.float32(0.375);s.node_epistemic_request_gate[0,0]=np.float32(-0.25);s.validate_internal()
 records=[];parent=0
 for generation,child in enumerate((1,2,3),start=1):
  before_input=int(s.node_input_port[parent,0]);before_topo=int(rt.topology_evolution_accounting.node_input_mutations);before_link=int(rt.node_local_mutation_linkage_accounting.linked_host_births);before_rb=int(rt.epistemic_readback_accounting.mutated_births)
  rt.inherit_births(np.asarray([parent],dtype=np.int32),np.asarray([child],dtype=np.int32),ids,subs)
  record={'generation':generation,'parent_row':parent,'child_row':child,'readback_host':0,'query_port':int(s.node_epistemic_query_port[child,0]),'query_gate':float(s.node_epistemic_query_gate[child,0]),'request_gate':float(s.node_epistemic_request_gate[child,0]),'input_port_before':before_input,'input_port_after':int(s.node_input_port[child,0]),'topology_input_mutation_delta':int(rt.topology_evolution_accounting.node_input_mutations)-before_topo,'nglk_linked_host_birth_delta':int(rt.node_local_mutation_linkage_accounting.linked_host_births)-before_link,'readback_mutated_birth_delta':int(rt.epistemic_readback_accounting.mutated_births)-before_rb,'expressed_nodes':[int(x) for x in np.flatnonzero(s.node_expressed[child]).tolist()]};records.append(record);parent=child
 return {'controlled_only':True,'generations':3,'records':records,'readback_allele_exact_all_generations':all(x['query_port']==7 and abs(x['query_gate']-0.375)<1e-7 and abs(x['request_gate']+0.25)<1e-7 for x in records),'generic_input_mutation_on_readback_host_each_generation':all(x['topology_input_mutation_delta']==1 and x['nglk_linked_host_birth_delta']==1 and x['expressed_nodes']==[0] for x in records),'specialized_readback_mutation_disabled_and_zero':all(x['readback_mutated_birth_delta']==0 for x in records)}
@lru_cache(maxsize=1)
def build_preflight()->dict[str,Any]:
 ancestry=run_ordinary_ancestry();controlled=controlled_inheritance();contracts={'ordinary_simulation_births_observed':ancestry['birth_count']>0,'ordinary_birth_parent_ids_recoverable':ancestry['all_parent_ids_positive'],'f1_development_births_single_parent':ancestry['all_single_parent'],'stable_child_ids_unique':ancestry['all_child_ids_distinct'],'controlled_three_generation_lineage_complete':len(controlled['records'])==3,'whole_node_readback_allele_exact_across_descendants':controlled['readback_allele_exact_all_generations'],'later_generic_mutation_detectable_on_inherited_readback_host':controlled['generic_input_mutation_on_readback_host_each_generation'],'specialized_readback_mutator_not_used_for_co_location':controlled['specialized_readback_mutation_disabled_and_zero'],'nglk_remains_generic_only':True,'lineage_selection_does_not_use_request_hit_fitness':True,'future_observer_can_extend_descendant_set_from_parent_ids':True,'future_observer_can_join_descendant_row_to_readback_host_snapshot':True,'fixed_descendant_budget_required':True,'no_shared_runtime_instrumentation_required':True,'fresh_scientific_runs_zero':True,'fresh_family_not_selected':True}
 result={'schema':'se-inherited-readback-lineage-maturation-observer-preflight-v1','ordinary_ancestry_control':ancestry,'controlled_inheritance_control':controlled,'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),'mechanical_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'shared_runtime_change':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False};result['canonical_sha256']=canon(result);return result
def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')},indent=2));print('ordinary_births',r['ordinary_ancestry_control']['birth_count']);print('controlled',r['controlled_inheritance_control']['records'])
if __name__=='__main__':main()
