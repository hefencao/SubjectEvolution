from __future__ import annotations
import copy, hashlib, inspect, json, shutil
from pathlib import Path
import numpy as np
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v3 import contract, run_panel
from studies.cognition_structured_field_conditional_ef_v3_execution_invalid_closeout_v1 import closeout as v0980
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
import se.runtime.subject_vm_activation as activation_module
import se.subject_vm.entity_relation_working_set as working_set_module
import se.subject_vm.feedback_plasticity as feedback_module

HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
DEV_SEED=981_420_005

def canon(v): return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def build():
    unit=copy.deepcopy([u for u in contract.task_units() if u['task']=='F' and u['source_ordinal']==4][0])
    formal_seed=int(unit['task_seed'])
    unit['task_seed']=DEV_SEED
    unit['readout_keys']=[f'{DEV_SEED}_F_source004_dev_{i:02d}' for i in range(12)]
    root=Path('/tmp/se-v0981-f4-capacity-review')
    shutil.rmtree(root,ignore_errors=True)
    writes=[]; drifts=[]
    original_record=SubjectVMEntityRelationWorkingSetOwner.record_entity_references
    original_assert=run_panel._assert_f_surface
    def wrapped_record(self, **kwargs):
        tick=int(kwargs.get('tick',-1)); ids=np.asarray(kwargs.get('entity_ids',[]),dtype=np.uint64).reshape(-1)
        if tick>=128: writes.extend({'tick':tick,'entity_id':int(x)} for x in ids.tolist())
        return original_record(self, **kwargs)
    def capture_assert(sim, donor_id, surface, *, target_ids, role_by_slot):
        ids=[int(x['entity_id']) for x in surface['records']]
        expected=list(map(int,target_ids))
        if set(ids)!=set(expected) or len(set(ids))!=4:
            drifts.append({'tick':int(surface['tick']),'ids':ids,'expected':expected,'reference_option_count':int(surface['reference_option_count'])})
            return
        return original_assert(sim,donor_id,surface,target_ids=target_ids,role_by_slot=role_by_slot)
    SubjectVMEntityRelationWorkingSetOwner.record_entity_references=wrapped_record
    run_panel._assert_f_surface=capture_assert
    try:
        raw=run_panel.execute_unit(unit,str(root))
    finally:
        SubjectVMEntityRelationWorkingSetOwner.record_entity_references=original_record
        run_panel._assert_f_surface=original_assert
        shutil.rmtree(root,ignore_errors=True)
    layout=unit['identity_layout']; heldout=set(map(int,layout['heldout_entity_ids'])); training=set(map(int,layout['training_entity_ids'])); donor=int(layout['donor_entity_id'])
    extras=sorted({x for d in drifts for x in d['ids'] if x not in heldout})
    missing=sorted({x for d in drifts for x in heldout-set(d['ids'])})
    late_written=sorted({w['entity_id'] for w in writes})
    activation_src=inspect.getsource(activation_module)
    ws_src=inspect.getsource(working_set_module)
    fb_src=inspect.getsource(feedback_module)
    formal=v0980.build()
    facts={
      'formal_v3_invalid_is_same_F4_surface_class':formal['formal_result']['invalid_unit']['source_ordinal']==4 and formal['formal_result']['invalid_unit']['error']=='F controlled reference identity surface drifted',
      'development_seed_not_formal':DEV_SEED!=formal_seed and DEV_SEED not in set(contract.E_TASK_SEEDS+contract.F_TASK_SEEDS),
      'development_full_H128':len(raw['training_records'])==128,
      'development_full_readout_completed_when_assert_observer_only':len(raw['posttraining_readout'])==8,
      'development_learned_delta_zero':float(raw['learned_state_post']['l1'])==0.0,
      'entity_reference_capacity5':contract.task_config(1,'F').subject_vm.activation.entity_reference_capacity==5,
      'external_reference_capacity4':contract.task_config(1,'F').subject_vm.activation.entity_reference_capacity-1==4,
      'F_fixture_requires4_heldout_refs':heldout=={9,10,11,12},
      'all8_post_arms_surface_drift':len(drifts)==8,
      'all_drift_surfaces_remain_four_options':all(d['reference_option_count']==4 and len(d['ids'])==4 for d in drifts),
      'extra_reference_is_training_entity6':extras==[6] and 6 in training,
      'missing_heldout_rotates_across_all4':missing==[9,10,11,12],
      'tick128_provenance_rewrites_training6':6 in late_written,
      'owner_reference_write_is_production_path':'owner.record_entity_references' in activation_src,
      'owner_full_capacity_eviction_is_oldest_slot':'np.argmin(ages)' in ws_src and 'evicted_references' in ws_src,
      'lifetime_learning_writes_node_delta':'storage.node_learned_bias_delta[row, node] =' in fb_src,
      'lifetime_learning_writes_edge_delta':'storage.edge_learned_forward_gate_delta[row, edge] =' in fb_src,
      'formal_partial_raw_not_assessed':not formal['formal_result']['scientific_assessment_performed'],
    }
    if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={
      'schema':'se-cognition-structured-field-ef-post-h128-reference-capacity-contention-review-v1',
      'status':'POST_H128_TRANSIENT_PROVENANCE_CAPACITY_CONTENTION_CONFIRMED_FRESH_TRANSIENT_LEARNED_DELTA_READOUT_PREFLIGHT_NEXT',
      'facts':facts,
      'development':{
        'seed':DEV_SEED,'formal_seeds_used':False,'source_ordinal':4,'authoritative_steps':128,
        'learned_delta_l1':float(raw['learned_state_post']['l1']),'post_readout_arms':8,
        'surface_drift_arms':len(drifts),'heldout_ids':sorted(heldout),'training_ids':sorted(training),
        'extra_external_ids':extras,'missing_heldout_union':missing,'tick128_written_entity_ids':late_written,
        'surface_examples':drifts[:4],
      },
      'architecture':{
        'entity_reference_capacity_total':5,'owner_slots':1,'external_reference_slots':4,
        'F_simultaneous_heldout_references':4,
        'selected_event_provenance_can_write_entity_references':True,
        'full_capacity_policy':'evict-oldest-external-reference',
        'feedback_plasticity_lifetime_parameter_destinations':['node_learned_bias_delta','edge_learned_forward_gate_delta'],
      },
      'option_review':{
        'increase_shared_reference_capacity':'REJECT_changes_network/input ABI and source responsibility to fit assay',
        'suppress_selected_event_provenance':'REJECT_disables ordinary cognition owner to fit assay',
        'relax_exact_four_reference_assert':'REJECT_missing heldout option makes F estimand unidentified',
        'reduce_F_to_pairwise_roles':'HOLD_changes four-way estimand and should be fallback only',
        'fresh_transient_learned_delta_readout':'SELECT_MECHANICAL_PREFLIGHT separates task-episodic provenance from the already-explicit lifetime-parameter D claim while preserving ordinary provenance in the new readout episode',
      },
      'claim_boundary':'Development/source-first attribution only. It does not classify v3 partial raw or claim that transient memory is globally unnecessary. The selected next step applies only to the existing learned-delta-causal donor-representation assay.',
      'next':'PREFLIGHT_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_FRESH_TRANSIENT_LEARNED_DELTA_READOUT',
    }
    return {**unsigned,'canonical_sha256':canon(unsigned)}
def main():
    v=build(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'drift_arms':v['development']['surface_drift_arms'],'extra':v['development']['extra_external_ids'],'learned_l1':v['development']['learned_delta_l1'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__': main()
