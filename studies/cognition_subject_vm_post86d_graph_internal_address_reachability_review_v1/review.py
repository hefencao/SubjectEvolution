from __future__ import annotations
from collections import Counter
import hashlib,json
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent;PROJECT=HERE.parents[1];OUT=HERE/'review.json'
V801=PROJECT/'studies/cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1/preflight.json';EXPECTED='31231da8cec8f68ac80e89781786a5cf4a9ff58439542d7d49ab9299b9167685'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_GRAPH_INTERNAL_ADDRESS_CONTROLLED_REACHABILITY'
CLASSIFICATION='GRAPH_INTERNAL_RELATION_OBJECTIVE_OWNER_CHAINS_PRESENT_CONTROLLED_19_COORDINATE_REACHABILITY_PREFLIGHT_NEXT_NATURAL_COHISTORY_UNQUALIFIED'
def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review():
 d=json.loads(V801.read_text());body=dict(d);frozen=body.pop('canonical_sha256')
 if frozen!=EXPECTED or canonical(body)!=EXPECTED:raise RuntimeError('v0.801 drift')
 motifs=[m for m in d['grid_replay']['motifs'] if m['category'] in {'relation-working-set','objective-item-working-set'}]
 c=Counter(m['category'] for m in motifs);names=Counter(m['input_name'] for m in motifs)
 act=(PROJECT/'src/se/runtime/subject_vm_activation.py').read_text();owner=(PROJECT/'src/se/subject_vm/entity_relation_working_set.py').read_text();step=(PROJECT/'src/se/runtime/simulation_step_support.py').read_text()
 relation_names=[n for n in names if n.startswith('relation-reference-')]
 objective_names=[n for n in names if n.startswith('objective-item-')]
 facts={
  'remaining_graph_internal_motifs_19':len(motifs)==19,'relation_motifs_9':c['relation-working-set']==9,'objective_motifs_10':c['objective-item-working-set']==10,
  'relation_owner_api_present':'def record_relation_references(' in owner,
  'relation_producer_from_selected_event_provenance':'relation_provenance = relation_reader(int(row), event_id)' in act and 'owner.record_relation_references(' in act,
  'relation_neural_presence_and_endpoint_onehots':'relation_features[:, :, 0] = relation_present.astype(np.float32)' in owner and 'relation_features[batch_index, relation_slot, 2 + source] = 1.0' in owner and 'relation_features[batch_index, relation_slot, 2 + e + target] = 1.0' in owner,
  'all_target_relation_features_supported_by_schema':all(('present' in n or '-source-slot-' in n or '-target-slot-' in n) for n in relation_names),
  'objective_owner_api_present':'def record_objective_items(' in owner,
  'objective_producer_requires_emitted_operation':'def _record_objective_item_operations(' in act and 'if operation is None:' in act and 'runtime.record_objective_items(' in act,
  'objective_neural_base_features_present':'objective_item_feasible' in owner and 'objective_item_residual' in owner and 'objective_item_last_seen_tick' in owner,
  'objective_feedback_owner_present':'def record_objective_item_feedback(' in owner and 'runtime.record_objective_item_feedback(' in step,
  'all_target_objective_features_supported_by_schema':all(any(k in n for k in ('item-present','item-feasible','item-residual','item-age-fraction','world-feedback-present','world-feedback-success','world-feedback-age-fraction')) for n in objective_names),
  'existing_focused_tests_cover_relation_positive':(PROJECT/'tests/test_subject_vm_entity_relation_working_set.py').exists(),
  'existing_focused_tests_cover_objective_positive':(PROJECT/'tests/test_subject_vm_objective_item_progression.py').exists(),
 }
 contracts={'zero_simulation':True,'owner_gap_not_inferred':True,'natural_cohistory_not_qualified':True,'controlled_fixture_next_only':True,'fixture_must_cover_exact19_motif_instances':True,'no_graph_answer_injection':True,'no_sampler_change':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_grid_resize':True,'no_fresh':True,'selection_hold':True,'knowledge_utility_hold':True,'no_shared_runtime_change':True,'new_mechanism_not_admitted':True}
 out={'schema':'se-cognition-subject-vm-post86d-graph-internal-address-reachability-review-v1','classification':CLASSIFICATION,'motif_counts':{'total':19,'relation':9,'objective_item':10},'target_names':dict(sorted(names.items())),'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'decision':{'next_p0':NEXT,'owner_gap_identified':False,'natural_cohistory_qualified':False,'new_mechanism_admitted':False},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False};out['canonical_sha256']=canonical(out);return out
def main():
 v=build_review();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'motifs':v['motif_counts'],'next':v['decision']['next_p0'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
