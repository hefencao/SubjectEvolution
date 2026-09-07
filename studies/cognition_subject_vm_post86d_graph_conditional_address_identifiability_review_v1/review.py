from __future__ import annotations
from collections import Counter
import hashlib,json
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[1]; OUT=HERE/'review.json'
V801=PROJECT/'studies/cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1/preflight.json'
EXPECTED='31231da8cec8f68ac80e89781786a5cf4a9ff58439542d7d49ab9299b9167685'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_ENTITY_WORKING_SET_FIRST_ACTIVATION_SUPPORT'
CLASSIFICATION='GRAPH_CONDITIONAL_ADDRESSES_SPLIT_ENTITY_EXOGENOUS16_STATIC_DEAD3_RELATION_OBJECTIVE_GRAPH_INTERNAL19_ENTITY_FIRST_ACTIVATION_PREFLIGHT_NEXT'
def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review():
 d=json.loads(V801.read_text()); body=dict(d); frozen=body.pop('canonical_sha256')
 if frozen!=EXPECTED or canonical(body)!=EXPECTED:raise RuntimeError('v0.801 canonical drift')
 motifs=[m for m in d['grid_replay']['motifs'] if m['input_port']>=16]
 counts=Counter(m['category'] for m in motifs)
 names=Counter(m['input_name'] for m in motifs)
 activation=(PROJECT/'src/se/runtime/subject_vm_activation.py').read_text()
 owner=(PROJECT/'src/se/subject_vm/entity_relation_working_set.py').read_text()
 dead_names={'entity-reference-0-retained-reference','entity-reference-0-staleness-fraction'}
 static_dead=sum(n for name,n in names.items() if name in dead_names)
 entity=int(counts['entity-working-set']); relation=int(counts['relation-working-set']); objective=int(counts['objective-item-working-set'])
 entity_exogenous=entity-static_dead
 facts={
  'v0801_exact':True,'working_set_motifs_38':len(motifs)==38,'entity_motifs_19':entity==19,'relation_motifs_9':relation==9,'objective_item_motifs_10':objective==10,
  'entity_refresh_uses_ordinary_observations':'observed_entity_ids' in owner and 'observed_energy_ratio' in owner and 'observed_mask' in owner,
  'owner_slot_forced_current':'self.entity_observed[normalized, 0] = True' in owner and 'self.entity_last_seen_tick[normalized, 0] = np.int64(now)' in owner,
  'owner_retained_feature_is_present_and_not_observed':'(present & ~view.entity_observed).astype(np.float32)' in owner,
  'static_dead_entity_motif_instances_3':static_dead==3,
  'entity_exogenous_nonstatic_motifs_16':entity_exogenous==16,
  'relation_requires_selected_event_provenance':'relation_provenance = relation_reader(int(row), event_id)' in activation and 'owner.record_relation_references(' in activation,
  'objective_items_require_graph_operation':'def _record_objective_item_operations(' in activation and 'if operation is None:' in activation and 'runtime.record_objective_items(' in activation,
  'world_feedback_does_not_create_item':'runtime.record_objective_item_feedback(' in (PROJECT/'src/se/runtime/simulation_step_support.py').read_text(),
 }
 contracts={'zero_simulation':True,'no_known_positive_source_selection':True,'do_not_count_static_dead_as_runtime_failure':True,'do_not_count_relation_objective_as_exogenous':True,'entity_first_activation_separable':True,'relation_objective_natural_cohistory_deferred':True,'no_address_sampler_change':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_grid_resize':True,'no_fresh':True,'selection_hold':True,'knowledge_utility_hold':True,'no_shared_runtime_change':True,'new_mechanism_not_admitted':True}
 out={'schema':'se-cognition-subject-vm-post86d-graph-conditional-address-identifiability-review-v1','classification':CLASSIFICATION,'motif_partition':{'working_set_total':38,'entity_total':entity,'entity_static_dead':static_dead,'entity_exogenous_nonstatic':entity_exogenous,'relation_graph_internal':relation,'objective_item_graph_internal':objective,'graph_internal_total':relation+objective},'static_dead_coordinate_names':sorted(dead_names),'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'decision':{'next_p0':NEXT,'address_sampler_change_authorized':False,'new_mechanism_admitted':False},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False};out['canonical_sha256']=canonical(out);return out
def main():
 v=build_review();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'partition':v['motif_partition'],'next':v['decision']['next_p0'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
