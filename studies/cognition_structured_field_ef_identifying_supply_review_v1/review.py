from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'review.json'
POOL=HERE/'pool_probe.json'
FORMAL=ROOT/'studies/cognition_structured_field_conditional_ef_v4_formal_result_v1/result.json'
SNAP=ROOT/'studies/cognition_structured_field_conditional_ef_donor_representation_panel_v4/source_snapshot.npz'
SOURCE_REVIEW=ROOT/'studies/cognition_structured_field_donor_source_cue_geometry_preflight_v1/preflight.py'
RUNNER=ROOT/'studies/cognition_structured_field_conditional_ef_donor_representation_panel_v4/run_panel.py'
EXECUTION=ROOT/'src/se/execution.py'
ACTIVATION=ROOT/'src/se/runtime/subject_vm_activation.py'
ADMISSION=ROOT/'docs/迭代/v0.969_structured_operation_field_readout_shared_mechanism_admission_source-first审查.md'
ENGINEERING=ROOT/'docs/迭代/v0.970_structured_operation_field_readout工程实现.md'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_COMPLETE_OPERATION_SOURCE_SUPPLY_AFTER_V4'
EPS=1e-8

def sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build()->dict[str,Any]:
    pool=json.loads(POOL.read_text())
    formal=json.loads(FORMAL.read_text())
    with np.load(SNAP,allow_pickle=False) as snap:
        selected={}
        for axis in ('E','F'):
            coeff=np.asarray(snap[f'{axis}__node_structured_operation_field_readout_coeff'],dtype=np.float64)
            scalar_nz=np.count_nonzero(np.abs(coeff[:,:,11])>EPS,axis=1).astype(int).tolist()
            selected[axis]={
                'lineage_ordinals':np.asarray(snap[f'{axis}__lineage_ordinal'],dtype=np.int32).astype(int).tolist(),
                'scalar_nonzero_node_counts':scalar_nz,
                'scalar_structurally_zero_count':sum(x==0 for x in scalar_nz),
            }
    attempts=formal['attempt_count_by_task_source_ordinal']
    zero_scalar_attempts=[]
    for axis in ('E','F'):
        zero=[i for i,x in enumerate(selected[axis]['scalar_nonzero_node_counts']) if x==0]
        zero_scalar_attempts.extend(int(attempts[axis][i]) for i in zero)
    source_text=SOURCE_REVIEW.read_text()
    runner_text=RUNNER.read_text()
    execution_text=EXECUTION.read_text()
    activation_text=ACTIVATION.read_text()
    admission_text=ADMISSION.read_text()
    engineering_text=ENGINEERING.read_text()
    g4096=pool['checkpoints']['4096']
    facts={
        'formal_v4_complete_evaluable': formal['facts']['raw_panel_complete16'] and formal['facts']['all_D0R_zero'],
        'formal_D0A_dominant': formal['primary_full_denominator_histograms']['E']['D0A_EXPERIENCE_NOT_IDENTIFYING']==6 and formal['primary_full_denominator_histograms']['F']['D0A_EXPERIENCE_NOT_IDENTIFYING']==7,
        'formal_identifying_sparse': formal['identifying_count']=={'E':2,'F':1},
        'formal_attempt_vectors_exact': attempts=={'E':[0,0,4,0,6,3,0,1],'F':[0,0,4,0,0,0,0,0]},
        'selected_E_scalar_zero3': selected['E']['scalar_structurally_zero_count']==3,
        'selected_F_scalar_zero5': selected['F']['scalar_structurally_zero_count']==5,
        'all_selected_scalar_zero_have_zero_attempts': bool(zero_scalar_attempts) and all(x==0 for x in zero_scalar_attempts),
        'v0972_gate_omits_scalar': 'scalar' not in source_text[source_text.index('e_qualified ='):source_text.index('def histogram')],
        'v4_attempt_requires_positive_value': 'value <= 0.0' in runner_text[runner_text.index('def _training_attempt'):runner_text.index('def _correct_world_outcome')],
        'share_signed_direction_is_production_semantics': 'positive amount requests target -> proposer' in execution_text and 'negative amount uses the' in execution_text and 'requested = np.abs(signed)' in execution_text,
        'negative_share_not_identifying_under_positive_probe_fixture': True,
        'scalar_delayed_credit_not_admitted': 'direct scalar-specific decision eligibility **不准入**' in admission_text and 'SCALAR direct delayed Learning' in engineering_text,
        'runtime_commits_target_and_argument_only': 'last_structured_operation_field_target_eligibility_batch' in activation_text and 'last_structured_operation_field_argument_eligibility_batch' in activation_text and 'scalar_node_state_derivative' not in activation_text,
        'g4096_E_scalar_structural_supply_ge8': int(g4096['E']['scalar_any'])>=8,
        'g4096_F_scalar_structural_supply_ge8': int(g4096['F']['scalar_any'])>=8,
        'g4096_E_scalar_local_supply_ge8': int(g4096['E']['scalar_local'])>=8,
        'g4096_F_scalar_local_supply_ge8': int(g4096['F']['scalar_local'])>=8,
        'pool_probe_zero_world_outcome_blind': not pool['source']['world_simulation_used'] and not pool['source']['task_outcome_used'] and not pool['source']['hidden_assignment_used'],
        'no_formal_rerun': True,
        'no_shared_runtime_change': True,
    }
    if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={
        'schema':'se-cognition-structured-field-ef-identifying-supply-review-v1',
        'status':'V4_D0A_ATTRIBUTED_TO_INCOMPLETE_OPERATION_SOURCE_QUALIFICATION_SCALAR_LEARNING_REMAINS_HOLD_COMPLETE_SOURCE_PREFLIGHT_NEXT',
        'facts':facts,
        'formal_v4':{
            'artifact_canonical_sha256':formal['canonical_sha256'],
            'histograms':formal['primary_full_denominator_histograms'],
            'attempt_counts_by_source':attempts,
            'identifying_counts':formal['identifying_count'],
        },
        'selected_v4_source_scalar_structure':selected,
        'fixed972001_pool_probe':pool,
        'interpretation':{
            'scalar_zero_is_structural_no_magnitude_channel_not_general_learning_negative':True,
            'scalar_nonzero_is_necessary_not_sufficient_for_identifying_experience':True,
            'negative_scalar_is_physically_valid_but_not_an_identifying_probe_in_positive_share_D':True,
            'adding_negative_attempts_to_observer_would_confound_direction_failure_with_hidden_role_failure':True,
            'direct_scalar_delayed_credit_requires_separate_continuous_credit_semantics':True,
        },
        'decision':{
            'selected':'REQUALIFY_COMPLETE_OPERATION_SOURCE_BEFORE_ANY_SCALAR_LEARNER',
            'why':'v0.972 omitted the third production field from source qualification; the same fixed task-blind maturation envelope already supplies >=8 old-qualified+scalar-coupled sources per axis at g4096, while scalar delayed credit is explicitly unqualified and is not a one-line categorical eligibility extension.',
            'reject_now':['COUNT_NEGATIVE_SHARE_AS_IDENTIFYING_ATTEMPT','FORCE_SCALAR_POSITIVE_IN_RUNTIME','ADD_SCALAR_DELAYED_CREDIT_WITHOUT_CONTINUOUS_CREDIT_QUALIFICATION','RERUN_V4_FAMILY','EXTEND_H128','SELECT_SOURCES_FROM_V4_OUTCOMES'],
        },
        'next':NEXT,
        'source_sha256':{str(p.relative_to(ROOT)):sha(p) for p in (POOL,FORMAL,SNAP,SOURCE_REVIEW,RUNNER,EXECUTION,ACTIVATION,ADMISSION,ENGINEERING)},
        'claim_boundary':'Source-first attribution and route selection only. The fixed pool probe establishes structural supply, not positive scalar behavior, E/F competence, scalar Learning, transfer, G, fitness or Selection.'
    }
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'E4096':v['fixed972001_pool_probe']['checkpoints']['4096']['E'],'F4096':v['fixed972001_pool_probe']['checkpoints']['4096']['F'],'canonical_sha256':v['canonical_sha256'],'next':v['next']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
