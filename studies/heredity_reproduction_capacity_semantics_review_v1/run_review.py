from __future__ import annotations
import hashlib, json, glob
from pathlib import Path
from typing import Any

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
RAW_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1')
RESULT=PROJECT/'studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/result_summary.json'
TARGET=PROJECT/'studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/target.json'
ASSESS=RAW_ROOT/'assessment.json'; EXEC=RAW_ROOT/'execution.json'
EXPECTED={
 'target_file':'64a01a3e73aeeed23ce0377d5a51689cd7498f0ff95ce0759f1a6b2107f6ddf6',
 'result_file':'66a43ddd02afccd060257bead11064dbf69c440c021521474ebdcbe340b9dd09',
 'execution_file':'9ec37a43dff5a343d34ff82354add0bd5391d469f5bb437e5d2c4b232da802aa',
 'assessment_file':'3ecf051f8e783db26a26ef76b7c0f0742fe8f659b03abd154bf1bcb3808235f1',
 'assessment_canonical':'dc960b7b72e288d0dc6c3dd3e8afe8237534fb875b4b5de2fd5ac234b06bc0ec',
 'result_canonical':'9a00754017a7e899af2f6042fb84888191fcfc1ba77385ef79b86dcdd7893b72',
}
NEXT='REVIEW_RECIPROCAL_ONE_SLOT_VS_DEFERRED_TWO_SLOT_TRANSACTION_SEMANTICS'
CLASS='CROSS_PAIR_TWO_SLOT_AVAILABILITY_ZERO_CURRENT_TWO_CHILD_RECIPROCAL_SEMANTICS_CAPACITY_CARDINALITY_INCOMPATIBLE'

def sha(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def _assert_source_token(path:str, token:str)->None:
 t=(PROJECT/path).read_text()
 if token not in t: raise ValueError(f'source token drift: {path}: {token}')

def build_review()->dict[str,Any]:
 if sha(TARGET)!=EXPECTED['target_file'] or sha(RESULT)!=EXPECTED['result_file'] or sha(EXEC)!=EXPECTED['execution_file'] or sha(ASSESS)!=EXPECTED['assessment_file']:
  raise ValueError('frozen 409 identity drift')
 result=json.loads(RESULT.read_text()); assess=json.loads(ASSESS.read_text())
 if result['summary_sha256']!=EXPECTED['result_canonical'] or assess['assessment_sha256']!=EXPECTED['assessment_canonical']:
  raise ValueError('frozen 409 canonical drift')
 if result['classification']!='CROSS_LINEAGE_BOTH_VALID_CAPACITY_CANDIDATE_PRESENT_NO_BOTH_ACCEPTED_AFTER_CAPACITY':
  raise ValueError('parent classification drift')
 _assert_source_token('src/se/execution.py','accepted_reproduce_rows = candidates[: snapshot.free_slot_count]')
 _assert_source_token('src/se/runtime/sim.py','ent.fertility[accepted_parents] -= 0.5')
 _assert_source_token('src/se/runtime/birth_runtime.py','It owns no reproduction eligibility, capacity, cost, or mate semantics.')
 _assert_source_token('src/se/evolution/lifecycle.py','Optional sparse two-parent overrides for accepted birth-request rows.')
 _assert_source_token('docs/迭代/v0.470_natural_coparent_acquisition_cost_ancestry_gradient_source-first审查.md','reciprocal pair产生两份 child')
 cross=[]; same=[]
 for p in sorted(RAW_ROOT.glob('seed_*/seed_result.json')):
  d=json.loads(p.read_text())
  for x in d['both_final_intent_pair_details']:
   rec={'free_slots':int(x['free_slot_count']),'candidate_count':int(x['candidate_count']),
        'ranks':[int(v) for v in x['production_capacity_ranks_zero_based']],
        'accepted':[bool(v) for v in x['accepted_flags']],
        'body_diff':int(x['body_differing_locus_count']),'svm_diff':int(x['subject_vm_structural_differing_element_count'])}
   (same if x['same_legacy_lineage_descriptive'] else cross).append(rec)
 if len(cross)!=1319 or len(same)!=20295: raise ValueError('pair detail count drift')
 def slot_counts(rows):
  return {'zero':sum(r['free_slots']==0 for r in rows),'one':sum(r['free_slots']==1 for r in rows),
          'two_or_more':sum(r['free_slots']>=2 for r in rows), 'max':max(r['free_slots'] for r in rows)}
 cross_slots=slot_counts(cross); all_slots=slot_counts(cross+same)
 unsigned={
  'schema':'subjectevolution-heredity-reproduction-capacity-semantics-review-v1',
  'evidence_class':'SOURCE_FIRST_RESULT_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_sources_executed':0,'result_root_writes':0,
  'frozen_identity':{'target_file_sha256':EXPECTED['target_file'],'result_summary_file_sha256':EXPECTED['result_file'],
    'result_summary_canonical_sha256':EXPECTED['result_canonical'],'execution_file_sha256':EXPECTED['execution_file'],
    'assessment_file_sha256':EXPECTED['assessment_file'],'assessment_canonical_sha256':EXPECTED['assessment_canonical']},
  'fresh_409_actor_level_fact':{
    'cross_local_pair_count':81783,'cross_both_eligible_pair_count':55619,'cross_both_final_intent_pair_count':1319,
    'cross_both_valid_capacity_candidate_pair_count':1319,'cross_both_accepted_pair_count':0,'cross_canonical_pair_count':0,
    'cross_acceptance_pattern':{'neither':1314,'one':5,'both':0},
    'cross_body_differing_locus_count_per_pair':136,
    'cross_subject_vm_structural_differing_element_median':184,
  },
  'slot_cardinality':{
    'cross_both_candidate_pairs':len(cross),'cross_pair_free_slot_counts':cross_slots,
    'cross_pairs_with_two_slots_available':cross_slots['two_or_more'],
    'same_lineage_both_candidate_pairs':len(same),'all_pair_free_slot_counts':all_slots,
    'all_pairs_with_two_or_more_slots':all_slots['two_or_more'],
    'all_pairs_with_both_accepted':9,
    'inference':'Current reciprocal bridge requires two independently accepted birth requests and therefore two physical slots in the same tick. Fresh cross candidate pairs never observe two slots, so rank-aware reordering alone cannot make any of the 1319 cross pairs jointly accepted without changing slot/time semantics.'
  },
  'current_semantics':{
    'one_accepted_actor_one_birth_slot_one_physical_child':True,
    'accepted_parent_pays_ordinary_energy_cost':True,'accepted_parent_fertility_debit':0.5,
    'reciprocal_pair_preserves_two_births':True,'reciprocal_pair_preserves_two_ordinary_parent_debits':True,
    'reciprocal_pair_total_genetic_credit_per_parent':1.0,
    'genetic_parentage_sidecar_can_cover_single_birth_request':True,
  },
  'option_review':{
    'pair_aware_two_slot_ranking':{'status':'REJECT_INSUFFICIENT','reason':'0/1319 cross both-candidate pairs have >=2 free slots; ordering cannot allocate nonexistent second slot while preserving hard cap and two-child semantics.'},
    'population_cap_density_or_proposal_pressure_retuning':{'status':'HOLD_RESULT_FIRST_ECOLOGY_OR_POLICY_CHANGE','reason':'May change transient saturation/slot accumulation but does not define a durable reciprocal transaction and changes unrelated ecology/action pressure.'},
    'active_mate_synchronization_or_search':{'status':'HOLD_WRONG_STAGE','reason':'409 already observes 1319 local pairs with both endpoints issuing valid final REPRODUCE intents in the same tick.'},
    'deferred_two_slot_reservation_queue':{'status':'CANDIDATE_NOT_ADMITTED','preserves_two_child_credit_cost_contract':True,'new_owners':['cross-tick pending transaction','slot reservation/priority','parent death/movement/staleness','debit timing','checkpoint/clone','population occupancy while reserved']},
    'one_slot_two_parent_joint_birth':{'status':'CANDIDATE_NOT_ADMITTED','uses_existing_sparse_genetic_parentage_abi':True,'solves_same_tick_two_slot_requirement':True,
      'unresolved_owners':['joint parent energy/fertility debit','genetic credit conservation','physical parent/carrier identity','child placement','offspring endowment','legacy lineage compatibility','successful-parent/progress accounting']},
    'temporary_overcap_or_two_children_one_slot':{'status':'REJECT_PHYSICAL_CAPACITY_VIOLATION'},
  },
  'decision':{
    'classification':CLASS,'pair_aware_capacity_ranking_admitted':False,'one_child_two_parent_implementation_admitted':False,
    'deferred_queue_implementation_admitted':False,'population_or_proposal_retuning_admitted':False,'active_search_admitted':False,
    'next_component':NEXT,'next_runtime_or_ecology_change':False,'selection_qualification':False,'V7_authorized':False,
    'claim_boundary':'409 proves a same-tick physical slot-cardinality conflict for observed cross pairs under the current two-child reciprocal bridge. It does not by itself choose one-child joint reproduction or delayed reservation semantics.'
  }
 }
 return {**unsigned,'review_canonical_sha256':canonical(unsigned)}

def main():
 import argparse
 ap=argparse.ArgumentParser(); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args()
 r=build_review(); a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'classification':r['decision']['classification'],'review_canonical_sha256':r['review_canonical_sha256'],'file_sha256':sha(a.output),'cross_slot_counts':r['slot_cardinality']['cross_pair_free_slot_counts'],'next_component':r['decision']['next_component']},ensure_ascii=False))
if __name__=='__main__': main()
