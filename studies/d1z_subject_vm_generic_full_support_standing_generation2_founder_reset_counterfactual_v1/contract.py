"""Frozen generation-2 inherited-vs-founder-reset structural counterfactual."""
from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path
from typing import Any

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-GENERIC-FULL-SUPPORT-STANDING-GENERATION2-FOUNDER-RESET-COUNTERFACTUAL-V1"
PREREG_EXPERIMENT_ID="PREREGISTER_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL"
EXECUTE_EXPERIMENT_ID="EXECUTE_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL"
TARGET_SCHEMA="se-subject-vm-standing-generation2-founder-reset-counterfactual-target-v1"
RESULT_SCHEMA="se-subject-vm-standing-generation2-founder-reset-counterfactual-result-v1"
FORMAL_RESULT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/result.json')
FORMAL_RESULT_CANONICAL="849bf2e58fa34d9ecffa4a0d7a539630fb850c2913b94adec263698ec414d5e5"
FORMAL_RESULT_FILE_SHA256="8a42de01e644387478127c89e5b7a6c780303c1e9fbdcb500a39e6b77d17fb3e"
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_standing_generation2_founder_reset_counterfactual_v1')


def _load(name:str,rel:str):
    path=PROJECT/rel; spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f'could not load {rel}')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

BASE=_load('v0438_three_generation_owner','studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/contract.py')


def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def formal_result()->dict[str,Any]:
    if not FORMAL_RESULT.is_file(): raise RuntimeError('formal v0.436 result missing')
    if file_sha256(FORMAL_RESULT)!=FORMAL_RESULT_FILE_SHA256: raise RuntimeError('formal v0.436 result file SHA drift')
    d=json.loads(FORMAL_RESULT.read_text())
    if d.get('canonical_sha256')!=FORMAL_RESULT_CANONICAL: raise RuntimeError('formal v0.436 result canonical drift')
    return d

def formal_lineage_map()->dict[tuple[int,int],dict[str,Any]]:
    d=formal_result(); out={}
    for pd in d['panels'].values():
        for row in pd['lineages']:
            key=(int(row['founder_seed']),int(row['founder_row']))
            if key in out: raise RuntimeError('duplicate formal lineage key')
            out[key]=row
    if len(out)!=BASE.LINEAGES: raise RuntimeError('formal lineage count drift')
    return out

def reset_generation2(source:Any,*,source_row:int,seed:int,founder_row:int)->dict[str,Any]:
    _st,_row,record=BASE.mutate_once(source,source_row=source_row,seed=seed,founder_row=founder_row,generation=2)
    return record

def inherited_generation2(lineage:dict[str,Any])->dict[str,Any]:
    return lineage['generations'][1]

def owner_mutated(record:dict[str,Any],owner:str)->bool:
    return bool(int(record[f'{owner}_accounting']['mutated_births']))

def audit_panel(panel:str)->dict[str,Any]:
    if panel not in BASE.PANEL_SEEDS: raise KeyError(panel)
    formal=formal_lineage_map()
    transitions={'inherited_joint_reset_joint':0,'inherited_joint_reset_nonjoint':0,'inherited_nonjoint_reset_joint':0,'inherited_nonjoint_reset_nonjoint':0}
    all_transitions={k:0 for k in transitions}
    formal_positive_records=[]; reset_positive_records=[]; owner_gate_violations=0; reset_hash_rows=[]; eligible=0
    for seed in BASE.PANEL_SEEDS[panel]:
        rt=BASE.V2.candidate_runtime(int(seed)); src=rt.storage
        if src is None: raise RuntimeError('candidate runtime lacks storage')
        for row in range(BASE.FOUNDER_ROWS):
            line=formal[(int(seed),int(row))]; faxes=line['founder_axes']; inherited=inherited_generation2(line); reset=reset_generation2(src,source_row=row,seed=int(seed),founder_row=row)
            ia=inherited['axes']; ra=reset['axes']
            ij=bool(ia['joint']); rj=bool(ra['joint'])
            key=('inherited_joint_' if ij else 'inherited_nonjoint_')+('reset_joint' if rj else 'reset_nonjoint')
            all_transitions[key]+=1
            is_eligible=bool(faxes['query'] and not faxes['downstream'])
            if is_eligible:
                eligible+=1; transitions[key]+=1
            for owner in ('topology','feedback_ingress','feedback_plasticity'):
                if owner_mutated(inherited,owner)!=owner_mutated(reset,owner): owner_gate_violations+=1
            rec={'panel':panel,'founder_seed':int(seed),'founder_row':int(row),'eligible':is_eligible,'founder_structural_sha256':line['founder_structural_sha256'],'generation2_entity_id':int(inherited['entity_id']),'generation2_subject_id':int(inherited['subject_id']),'inherited_structural_sha256':inherited['structural_sha256'],'reset_structural_sha256':reset['structural_sha256'],'inherited_axes':ia,'reset_axes':ra,'owner_mutation_match':{o:owner_mutated(inherited,o)==owner_mutated(reset,o) for o in ('topology','feedback_ingress','feedback_plasticity')}}
            if ij: formal_positive_records.append(rec)
            if rj: reset_positive_records.append(rec)
            reset_hash_rows.append((int(seed),int(row),rec['generation2_entity_id'],rec['generation2_subject_id'],rec['reset_structural_sha256'],is_eligible,ij,rj))
    return {'schema':RESULT_SCHEMA,'panel':panel,'lineages':len(BASE.PANEL_SEEDS[panel])*BASE.FOUNDER_ROWS,'eligible_founder_lineages':eligible,'eligible_transitions':transitions,'all_lineage_transitions':all_transitions,'formal_inherited_joint_records':formal_positive_records,'reset_joint_records':reset_positive_records,'owner_gate_match_violations':owner_gate_violations,'reset_structure_digest':canonical_sha256(reset_hash_rows),'all_lineages_executed':True,'formal_inherited_arm_resampled':False,'simulation_runs':0,'simulation_step_calls':0}

def target_source_paths()->tuple[str,...]:
    base='studies/d1z_subject_vm_generic_full_support_standing_generation2_founder_reset_counterfactual_v1'
    return (
      'docs/迭代/v0.438_frozen_170xxx_generation2_inherited_vs_founder_reset_counterfactual预注册.md',
      f'{base}/README.md',f'{base}/study.json',f'{base}/contract.py',f'{base}/run_static_counterfactual.py',f'{base}/test_contract.py',
      'docs/迭代/v0.437_three_generation_neutral_standing_first_joint_structural_accumulation_source-first审查.md',
      'studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/posthoc_first_joint_structural_attribution.json',
      'studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/result_summary.json',
      'studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/target.json',
      'studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/contract.py',
      'src/se/subject_vm/lifecycle.py','src/se/subject_vm/config.py','src/se/subject_vm/storage.py','tests/test_subject_vm_birth_mutation_stream_namespace.py','pyproject.toml',
    )

def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    fr=formal_result()
    unsigned={'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_THREE_GENERATION_NEUTRAL_STANDING_FIRST_JOINT_STRUCTURAL_ACCUMULATION_ATTRIBUTION','runtime_baseline_version':'0.269.0','runtime_schema':'se-subject-vm-runtime-v26','question':'For the frozen v0.436 generation-2 identities, did inheriting generation-1 structural state matter for the observed generation-2 joint, versus applying the same generation-2 mutation identity directly to the original founder?',
      'formal_inherited_result':{'path':str(FORMAL_RESULT),'canonical_sha256':fr['canonical_sha256'],'file_sha256':file_sha256(FORMAL_RESULT),'source_commit':'5aa95ead','lineage_count':fr['lineage_count'],'replacement_generations':fr['replacement_generations']},
      'panels':{k:list(v) for k,v in BASE.PANEL_SEEDS.items()},'founder_rows_per_seed':BASE.FOUNDER_ROWS,'lineage_count':BASE.LINEAGES,'eligible_founder_lineage_count':376,'counterfactual_reset_births':BASE.LINEAGES,
      'arm_contract':{'inherited_generation2':'read formal v0.436 generation2 descendant; do not resample','founder_reset_generation2':'apply standing-full-support generation2 child identity directly to original founder, skipping generation1 state','same_generation2_entity_subject_identity':True,'same_generation2_owner_random_key_expected':True,'all_1536_reset_births_execute_regardless_of_known_outcome':True},
      'primary_estimand':{'stratum':'formal founder query+ AND downstream- (376 frozen lineages)','transitions':['inherited_joint_reset_joint','inherited_joint_reset_nonjoint','inherited_nonjoint_reset_joint','inherited_nonjoint_reset_nonjoint'],'formal_positive_necessity_interpretation':'inherited+ reset- supports a necessary contribution of generation1 state for that formal positive; inherited+ reset+ refutes generation1 necessity for that positive','new_prevalence_claim':False},
      'execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'fresh_random_supply_runs':0,'counterfactual_reset_births':BASE.LINEAGES,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'run_only_after_clean_prereg_commit':True,'no_pool_widening':True,'no_horizon_extension':True},
      'claim_boundary':'Known-outcome posthoc mechanistic counterfactual on the full frozen panel. Identifies whether generation1 inherited state matters for the frozen generation2 outcomes under the same child identity; does not create a fresh prevalence estimate or Selection evidence.',
      'trace_retarget_mutation_admitted':False,'source_specific_mutation_admitted':False,'latent_ownership_admitted':False,'selection_qualification':False,'V7_authorized':False,
      'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()]}
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(*,project:Path=PROJECT,target:Path)->dict[str,Any]:
    d=json.loads(target.read_text()); can=d.get('canonical_sha256'); unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
    if canonical_sha256(unsigned)!=can: raise ValueError('target canonical drift')
    if d['formal_inherited_result']['canonical_sha256']!=FORMAL_RESULT_CANONICAL or d['formal_inherited_result']['file_sha256']!=FORMAL_RESULT_FILE_SHA256: raise ValueError('formal result identity drift')
    if file_sha256(FORMAL_RESULT)!=FORMAL_RESULT_FILE_SHA256: raise ValueError('formal result file drift')
    if d['lineage_count']!=BASE.LINEAGES or d['counterfactual_reset_births']!=BASE.LINEAGES: raise ValueError('lineage budget drift')
    for item in d['source_identity']:
        p=project/item['path']
        if not p.is_file() or file_sha256(p)!=item['sha256']: raise ValueError(f"source drift: {item['path']}")
    return {'target_sha256':can,'source_count':len(d['source_identity']),'lineage_count':BASE.LINEAGES,'counterfactual_reset_births':BASE.LINEAGES}
