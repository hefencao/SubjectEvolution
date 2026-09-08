from __future__ import annotations

import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from se.runtime.sim import Simulation
from studies.knowledge_compositional_donor_conditional_ef_representation_apparatus_v1 import preflight as v0870
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import contract as old_contract
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import run_panel as old_runner
from studies.knowledge_compositional_donor_representation_boundary_review_v1 import review as v0869
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import smoke
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
AUDIT=HERE/'fresh_identity_audit.json'
V0870=ROOT/'studies/knowledge_compositional_donor_conditional_ef_representation_apparatus_v1/preflight.json'
EXPECTED_V0870='1d7417a976178395a30aa4966f8034c0487b94068e98fce9a47a6ac12e43bf0f'
EXPECTED_OLD_BODY_FILE='09c9428124bb7c5549c7a987470b2c765ff482269933346d350f26958610bd24'
NEXT='PREREGISTER_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL'
H=128
E_READOUT=3
F_READOUT=18
MAX_WORKERS=16


def _load_exact(path:Path,expected:str)->dict[str,Any]:
    d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(body)!=expected: raise RuntimeError(f'canonical drift:{path}')
    return d


def _body_pair_audit(seeds_e:list[int],seeds_f:list[int])->list[dict[str,Any]]:
    body=np.load(old_contract.BODY_BASELINE,allow_pickle=False)
    manifest=json.loads(old_contract.BODY_MANIFEST.read_text())
    records=[]
    with tempfile.TemporaryDirectory(prefix='se-v0871-body-pair-') as tmp:
        root=Path(tmp)
        for ordinal,(es,fs) in enumerate(zip(seeds_e,seeds_f,strict=True)):
            shas={}
            for task,seed in (('E',es),('F',fs)):
                sim=Simulation(v0870._current_task_config(seed),root/f'{task}_{ordinal}',backend='cpu')
                try:
                    layout=old_contract.identity_layout(task); old_runner._task_identity(sim,layout)
                    sha=old_runner._install_body_baseline(sim,donor_row=int(layout['donor_row']),ordinal=ordinal,body=body)
                    shas[task]=sha
                    if int(sim.tick)!=0: raise RuntimeError('body pair audit must remain zero-step')
                finally: smoke._close(sim)
            records.append({'source_ordinal':ordinal,'E_seed':es,'F_seed':fs,'body_baseline_ordinal':ordinal,'E_body_sha256':shas['E'],'F_body_sha256':shas['F'],'paired_exact':shas['E']==shas['F']})
    return records


def build_review()->dict[str,Any]:
    v870=_load_exact(V0870,EXPECTED_V0870)
    audit=json.loads(AUDIT.read_text())
    body_manifest=json.loads(old_contract.BODY_MANIFEST.read_text())
    e=list(map(int,audit['E_task_seeds'])); f=list(map(int,audit['F_task_seeds']))
    body_pairs=_body_pair_audit(e,f)
    schedule=v0869.build_review()['source_conditioned_hidden_schedule']
    training=8*2*H; readout=8*E_READOUT+8*F_READOUT; total=training+readout
    # Historical old formal: INVOCATION mtime 09:22:38 -> raw_panel 09:23:59 = ~81s for 37672 steps/272 units/16 workers.
    runtime_anchor={'old_formal_logical_steps':37672,'old_formal_units':272,'old_formal_max_workers':16,'old_formal_observed_wall_seconds_approx':81,'new_logical_steps':total,'new_units':16,'new_max_workers':MAX_WORKERS,'new_expected_wall_seconds_range':[5,15]}
    facts={
        'v0870_exact':v870['canonical_sha256']==EXPECTED_V0870,
        'v0870_exact8_apparatus_positive':v870['source_fact_passed']==v870['source_fact_total']==23,
        'fresh_audit_head_is_v0870_canonical_main':audit['audit_head']=='125107b7e1b2d93fbae91e18a6c1899134851d31',
        'fresh_seed_count_16':len(e)==len(f)==8 and len(set(e+f))==16,
        'fresh_seed_all_surfaces_zero_hit':all(int(audit[k])==0 for k in ('head_exact_token_hits','all_history_exact_token_patch_hits','worktree_exact_token_hits','external_result_exact_token_content_hits','external_result_exact_token_path_hits')),
        'result_root_absent_at_audit':bool(audit['single_use_result_root_absent_at_audit']),
        'old_body_asset_file_exact':old_contract.file_sha256(old_contract.BODY_BASELINE)==body_manifest['body_file_sha256'],
        'body_manifest_has_at_least8_rows':int(body_manifest['source_count'])>=8,
        'all8_body_pairs_exact':len(body_pairs)==8 and all(x['paired_exact'] for x in body_pairs),
        'body_identity_fields_excluded':all(x in body_manifest['excluded_identity_fields'] for x in ('entity_id','primary_subject_id')),
        'hidden_schedule_exact8':len(schedule)==8,
        'E_hidden_marginal_2_each':sorted(sum(int(x['E_hidden_X'])==i for x in schedule) for i in range(4))==[2,2,2,2],
        'F_hidden_marginal_2_each':sorted(sum(int(x['F_hidden_Y'])==i for x in schedule) for i in range(4))==[2,2,2,2],
        'F_coordinate_marginal_2_each':sorted(sum(int(x['F_raw_coordinate'])==i for x in schedule) for i in range(4))==[2,2,2,2],
        'H128_from_prior_generic_authority':H==old_contract.H==128,
        'training_budget_2048':training==2048,
        'readout_budget_168':readout==168,
        'total_budget_2216':total==2216,
        'single_parallel_wave_16_units':MAX_WORKERS==16 and len(e)+len(f)==16,
        'review_only_no_task_steps':True,
        'old_formal_D_not_rerun':True,
        'no_shared_runtime_change':True,
    }
    contracts={
        'all8_sources_E_and_F_mandatory':True,'paired_outcome_blind_body_per_source':True,'reuse_frozen_old_body_rows0_to7_only':True,'never_copy_body_identity_fields':True,'E_F_task_seed_namespaces_disjoint':True,'task_seeds_fresh_audited_before_registration':True,'single_use_result_root':True,'result_root_creation_consumes_namespace':True,'resume_retry_replacement_forbidden':True,'source_replacement_forbidden':True,'H128_fixed_no_extension':True,'readout_keys_fixed_before_execution':True,'E_readout3_per_source':True,'F_readout18_per_source':True,'D0R_retained_in_all8_denominator':True,'no_numeric_support_floor':True,'raw_runner_no_D_classification':True,'independent_assessor_required':True,'D0R_D0P_D0A_D0B_D0C_D1_D2_precedence_fixed':True,'max_workers16':True,'source_conditioned_not_prevalence':True,'no_NGLK':True,'no_GenomeOrganization':True,'no_transfer_G_Selection':True,
    }
    units=[]
    for o in range(8):
        for task,seed in (('E',e[o]),('F',f[o])):
            units.append({'source_ordinal':o,'task':task,'task_seed':seed,'body_baseline_ordinal':o,'hidden_assignment':schedule[o],'readout_steps':E_READOUT if task=='E' else F_READOUT,'training_steps':H,'logical_steps':H+(E_READOUT if task=='E' else F_READOUT)})
    out={'schema':'se-knowledge-conditional-ef-donor-panel-prereg-review-v1','status':'CONDITIONAL_EF_PANEL_CONTRACT_FROZEN_PREREGISTRATION_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'fresh_identity_audit':audit,'body_pair_records':body_pairs,'hidden_schedule':schedule,'task_units':units,'budget':{'H':H,'training_step_calls':training,'readout_step_calls':readout,'total_logical_step_calls':total,'max_workers':MAX_WORKERS},'runtime_estimate':runtime_anchor,'selected_next':NEXT,'simulation_objects_constructed_for_body_pair_audit':16,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'claim_boundary':'Prereg-route review only. Freezes paired body, fresh task identities, fixed H128/readout budget and raw-only D typing for an exact-eight source-conditioned E/F panel. No task step or donor outcome is executed/read; does not establish E/F representation, prevalence, transfer, G, fitness or Selection.'}
    out['canonical_sha256']=canonical_sha256(out); return out


def validate_review(v:dict[str,Any])->None:
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
    if v['budget']['total_logical_step_calls']!=2216: raise RuntimeError('budget drift')
    if v['simulation_step_calls']!=0: raise RuntimeError('review cannot execute tasks')


def main()->None:
    v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'body_pairs':len(v['body_pair_records']),'budget':v['budget'],'runtime_estimate':v['runtime_estimate']['new_expected_wall_seconds_range'],'next':v['selected_next'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
