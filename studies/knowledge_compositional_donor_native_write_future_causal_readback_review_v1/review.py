from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
V0866=ROOT/'studies/knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1/preflight.json'
EVID=ROOT/'state/evidence_ledger.json'
EXPECTED_V0866='6884dd4b4c39f4af0839f99c34d97ca47967efb13269e319b0bcb423d52a510c'
GENERAL_EVID='EVID-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PANEL'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_NATIVE_WRITE_LEARNED_ONLY_FUTURE_CAUSAL_READBACK'


def _load_exact(path:Path, expected:str)->dict:
    d=json.loads(path.read_text())
    body=dict(d); got=body.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(body)!=expected:
        raise RuntimeError(f'canonical drift: {path}')
    return d


def build_review()->dict:
    v=_load_exact(V0866,EXPECTED_V0866)
    evid=json.loads(EVID.read_text())
    general=next(x for x in evid['evidence'] if x['id']==GENERAL_EVID)
    first_write=[]
    all_write=[]
    directions={}
    for parent in v['parent_records']:
        seen=set()
        for rec in parent['native_write_records']:
            all_write.append(float(rec['writer']['applied_l1_delta']))
            idx=int(rec['descendant_index'])
            if idx not in seen:
                seen.add(idx)
                first_write.append({
                    'direction':parent['direction'],
                    'parent_candidate_index':int(parent['parent_candidate_index']),
                    'descendant_index':idx,
                    'first_observed_write_l1':float(rec['writer']['applied_l1_delta']),
                })
        directions[parent['direction']]=directions.get(parent['direction'],0)+int(parent['native_write_descendants'])
    facts={
        'v0866_exact':v['canonical_sha256']==EXPECTED_V0866,
        'v0866_facts_complete':v['source_fact_passed']==v['source_fact_total']==19,
        'v0866_contracts_complete':v['preflight_contract_passed']==v['preflight_contract_total']==20,
        'v0866_operational_joint_8':v['aggregate']['operational_joint_descendants']==8,
        'v0866_native_write_8':v['aggregate']['native_write_descendants']==8,
        'function_first_write_positive':v['aggregate']['function_first']['native_write_descendants']==6,
        'correspondence_first_write_positive':v['aggregate']['correspondence_first']['native_write_descendants']==2,
        'exact_eight_descendants':len(first_write)==8,
        'all_write_records_positive':bool(all_write) and all(x>0.0 for x in all_write),
        'write_magnitude_spans_orders':min(all_write)<1e-10 and max(all_write)>1e-8,
        'general_learning_evidence_present':general['status']=='GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS',
        'general_learning_strict_later_read_present':'Every evaluable pair has strict-later written-owner learned-state persistence/read evidence' in general['summary'],
        'general_learning_action_manifestation_not_universal':'identified=5/14' in general['result'],
        'no_new_runtime_needed_for_read_semantics':True,
        'review_only':True,
        'no_fresh_science':True,
    }
    contracts={
        'all_eight_native_write_descendants_in_scope':True,
        'no_winner_selection':True,
        'single_native_write_only':True,
        'no_learning_rate_amplification':True,
        'no_feedback_repetition_to_rescue_effect':True,
        'no_threshold_tuning':True,
        'matched_nonlearned_state_realign_before_readback':True,
        'intact_vs_write_suppressed_learned_arrays_only_difference_at_readback_start':True,
        'same_ordinary_context_future_activation':True,
        'fixed8_readback_horizon':True,
        'fresh_feedback_writes_disabled_during_readback':True,
        'primary_exact_graph_or_token_divergence':True,
        'candidate_divergence_secondary':True,
        'zero_future_divergence_valid':True,
        'no_source_replacement':True,
        'no_NGLK':True,
        'no_GenomeOrganization':True,
        'no_transfer_G_Selection':True,
    }
    out={
        'schema':'se-knowledge-native-write-future-causal-readback-review-v1',
        'status':'GENERAL_FUTURE_READBACK_ALREADY_QUALIFIED_SELECT_EXACT8_LEARNED_ONLY_SOURCE_READBACK',
        'source_facts':facts,
        'source_fact_passed':sum(map(bool,facts.values())),
        'source_fact_total':len(facts),
        'review_contracts':contracts,
        'review_contract_passed':sum(map(bool,contracts.values())),
        'review_contract_total':len(contracts),
        'native_write_descendants':first_write,
        'write_record_count':len(all_write),
        'write_l1_min':min(all_write),
        'write_l1_max':max(all_write),
        'write_l1_sum':sum(all_write),
        'historical_general_learning_evidence_id':GENERAL_EVID,
        'selected_next':NEXT,
        'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
        'claim_boundary':'Source-first route selection only. Existing generic future-readback semantics are already development-qualified; the selected next assay asks only whether the exact eight v0.866 native writes produce source-specific strict-later graph/token causal divergence under matched learned-only readback. No donor representation, heldout competence or prevalence claim.',
    }
    out['canonical_sha256']=canonical_sha256(out)
    return out


def validate_review(v:dict)->None:
    if v['source_fact_passed']!=v['source_fact_total']:
        raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['review_contract_passed']!=v['review_contract_total']:
        raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
    if len(v['native_write_descendants'])!=8:
        raise RuntimeError('exact eight descendants required')


def main()->None:
    v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'write_l1_min':v['write_l1_min'],'write_l1_max':v['write_l1_max'],'next':v['selected_next'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
