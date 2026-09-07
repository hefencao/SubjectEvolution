from __future__ import annotations
from collections import Counter
import hashlib,json
from pathlib import Path
from typing import Any
from studies.cognition_subject_vm_post86d_natural_cohistory_panel_pipeline_preflight_v1.pipeline import canonical
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import subject_vm_config
from se.subject_vm.ports import subject_vm_input_port_names
PROJECT=Path(__file__).resolve().parents[2]
ROOT=Path('/home/unkloser/projects/SubjectEvolution-RESULT/post86d_natural_cohistory_v0809_panel')
CLOSE=PROJECT/'studies/cognition_subject_vm_post86d_natural_cohistory_development_raw_closeout_v1/closeout.json'
OUT=Path(__file__).resolve().parent/'assessment.json'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_NATURAL_COHISTORY_RESULT_ATTRIBUTION_SOURCE_FIRST'

def load_can(path:Path):
 d=json.loads(path.read_text()); b=dict(d); f=b.pop('canonical_sha256')
 if canonical(b)!=f:raise RuntimeError(f'canonical drift {path}')
 return d

def build_assessment():
 close=load_can(CLOSE); records=[load_can(ROOT/f'seed_{s}'/'result.json') for s in range(8090001,8090129)]
 h=hashlib.sha256()
 for s in range(8090001,8090129):
  p=ROOT/f'seed_{s}'/'result.json';h.update(p.name.encode());h.update(str(s).encode());h.update(p.read_bytes())
 if h.hexdigest()!=close['result_record_set_sha256']:raise RuntimeError('raw record set drift')
 names=subject_vm_input_port_names(subject_vm_config(mutation_probability=.01).activation)
 births=sum(r['total_births'] for r in records); mutated=sum(r['topology_evolution_accounting']['mutated_births'] for r in records)
 world_support={'mutated_births':sum(r['topology_evolution_accounting']['mutated_births']>0 for r in records)}
 fields=('formation_birth_count','candidate_activated_birth_count','input_edge_driven_birth_count','nonzero_trace_birth_count','reproduce_attempt_birth_count','accepted_parent_birth_count','transmission_events_from_formed_parents','transmission_events_preserving_affordance')
 pooled={f:sum(r['observer'][f] for r in records) for f in fields}
 for f in fields:world_support[f]=sum(r['observer'][f]>0 for r in records)
 formed=[]; all_keys=set()
 for r in records:
  for b in r['observer']['birth_records']:
   all_keys.add((int(b['parent_entity_id']),int(b['entity_id']),int(b['subject_id'])))
   if b['formation']['reachable_input_trace_nodes']>0:formed.append((r['seed'],b))
 formed_keys={(b['parent_entity_id'],b['entity_id'],b['subject_id']) for _,b in formed}
 by_port={}
 for seed,b in formed:
  aff=b['formation']['candidate_affordance_keys'][0]; port=int(aff['input_sources'][0][1]); x=by_port.setdefault(port,{'name':names[port],'formed':0,'world_support':0,'driven':0,'traced':0,'reproduce_attempt_births':0,'reproduce_attempts':0,'accepted_parent_births':0,'mutation_identity_keys':set(),'seeds':set()});x['formed']+=1;x['driven']+=int(b['input_edge_drive_count']>0);x['traced']+=int(b['nonzero_trace_count']>0);x['reproduce_attempt_births']+=int(b['reproduce_attempts']>0);x['reproduce_attempts']+=int(b['reproduce_attempts']);x['accepted_parent_births']+=int(b['accepted_parent_births']>0);x['mutation_identity_keys'].add((int(b['parent_entity_id']),int(b['entity_id']),int(b['subject_id'])));x['seeds'].add(int(seed))
 for x in by_port.values():x['world_support']=len(x.pop('seeds'));x['mutation_identity_key_count']=len(x.pop('mutation_identity_keys'))
 graph_internal_ports={54,59,62,74}; graph_internal=[(seed,b) for seed,b in formed if int(b['formation']['candidate_affordance_keys'][0]['input_sources'][0][1]) in graph_internal_ports]
 entity34=[(seed,b) for seed,b in formed if int(b['formation']['candidate_affordance_keys'][0]['input_sources'][0][1])==34]
 formed_stats={'total':len(formed),'world_support':len({s for s,_ in formed}),'unique_mutation_identity_keys':len(formed_keys),'all_direct':all(b['formation']['direct_input_trace_nodes']>0 for _,b in formed),'edge_mediated_only':sum(b['formation']['direct_input_trace_nodes']==0 for _,b in formed),'activated':sum(b['candidate_node_activation_count']>0 for _,b in formed),'driven':sum(b['input_edge_drive_count']>0 for _,b in formed),'nonzero_trace':sum(b['nonzero_trace_count']>0 for _,b in formed),'reproduce_attempt_births':sum(b['reproduce_attempts']>0 for _,b in formed),'reproduce_attempts_total':sum(b['reproduce_attempts'] for _,b in formed),'accepted_parent_births':sum(b['accepted_parent_births']>0 for _,b in formed),'accepted_parent_events':sum(b['accepted_parent_births'] for _,b in formed),'final_alive':sum(bool(b['final_alive']) for _,b in formed)}
 facts={'raw_record_set_exact':True,'worlds128':len(records)==128,'accepted_births5725':births==5725,'mutated_births55_in42worlds':mutated==55 and world_support['mutated_births']==42,'formation18_in18worlds':formed_stats['total']==18 and formed_stats['world_support']==18,'all18_activated':formed_stats['activated']==18,'drive5_trace5':formed_stats['driven']==5 and formed_stats['nonzero_trace']==5,'all_formation_direct_no_edge_mediated':formed_stats['all_direct'] and formed_stats['edge_mediated_only']==0,'formed_only5_mutation_identity_keys':formed_stats['unique_mutation_identity_keys']==5,'entity34_context_dependent_drive_5_of_7':len(entity34)==7 and sum(b['input_edge_drive_count']>0 for _,b in entity34)==5,'graph_internal_ports_11_drive_zero':len(graph_internal)==11 and sum(b['input_edge_drive_count']>0 for _,b in graph_internal)==0,'formed_reproduce_attempt_15_of18_203_attempts':formed_stats['reproduce_attempt_births']==15 and formed_stats['reproduce_attempts_total']==203,'formed_accepted_parent_zero':formed_stats['accepted_parent_births']==0 and formed_stats['accepted_parent_events']==0,'overall_accepted_parent_supply_positive':pooled['accepted_parent_birth_count']==1294 and world_support['accepted_parent_birth_count']==128,'transmission_unexposed_zero':pooled['transmission_events_from_formed_parents']==0 and pooled['transmission_events_preserving_affordance']==0,'mutation_identity_keys_repeat_across_worlds':len(all_keys)==1786 < births}
 contracts={'immutable_raw_only':True,'no_simulation':True,'world_support_primary_independent_context_unit':True,'pooled_births_correlated_support_only':True,'mutation_genotype_draws_not_assumed_world_independent':True,'formation_prevalence_not_qualified':True,'context_dependent_drive_supported_only_for_observed_patterns':True,'graph_internal_owner_gap_not_claimed':True,'accepted_parent_gap_not_called_selection_without_failure_reason':True,'transmission_not_called_inheritance_failure':True,'no_seed_replacement':True,'no_horizon_extension':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_rate_change':True,'no_selection_treatment':True,'no_knowledge_utility_claim':True,'no_new_mechanism':True,'source_first_attribution_next':True}
 out={'schema':'se-cognition-subject-vm-post86d-natural-cohistory-development-assessment-v1','classification':'NATURAL_BASIC_FORMATION_POSITIVE_CONTEXT_DEPENDENT_DRIVE_POSITIVE_GRAPH_INTERNAL_DRIVE_ZERO_FORMED_ACCEPTED_PARENT_ZERO_ATTRIBUTION_REQUIRED','raw_record_set_sha256':close['result_record_set_sha256'],'world_count':128,'accepted_births':births,'unique_birth_mutation_identity_keys':len(all_keys),'mutated_births':mutated,'world_support':world_support,'pooled_support':pooled,'formed_births':formed_stats,'by_input_port':{str(k):v for k,v in sorted(by_port.items())},'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'assessment_contracts':contracts,'assessment_contract_passed':sum(map(bool,contracts.values())),'assessment_contract_total':len(contracts),'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'selection_qualification':False,'knowledge_utility_qualification':False,'next_component':NEXT}
 out['canonical_sha256']=canonical(out);return out

def main():
 v=build_assessment();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['assessment_contract_passed']}/{v['assessment_contract_total']}",'births':v['accepted_births'],'mutated':[v['mutated_births'],v['world_support']['mutated_births']],'formed':v['formed_births'],'world_support':v['world_support'],'ports':v['by_input_port'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
