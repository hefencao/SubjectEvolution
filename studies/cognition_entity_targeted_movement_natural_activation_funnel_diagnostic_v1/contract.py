from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
OLD_TARGET=PROJECT/'studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/target.json'
STUDY_ID='COGNITION_ENTITY_TARGETED_MOVEMENT_NATURAL_ACTIVATION_FUNNEL_DIAGNOSTIC_V1'
TARGET_SCHEMA='subjectevolution-entity-targeted-movement-natural-activation-funnel-target-v1'
SEED_RESULT_SCHEMA='subjectevolution-entity-targeted-movement-natural-activation-funnel-seed-result-v1'
EXECUTION_SCHEMA='subjectevolution-entity-targeted-movement-natural-activation-funnel-execution-v1'
ASSESSMENT_SCHEMA='subjectevolution-entity-targeted-movement-natural-activation-funnel-assessment-v1'
ARTIFACT_MANIFEST_SCHEMA='subjectevolution-entity-targeted-movement-natural-activation-funnel-artifact-manifest-v1'
SEEDS=tuple(range(420101,420133))
EXPOSURE_WINDOW_STEPS=1024
MAXIMUM_TOTAL_WORLD_STEPS=32768
STAGE_ORDER=('requested','current_observed','valid_target','would_be_applied','steering_changed')
ALL_STAGE_ORDER=('all_sources',)+STAGE_ORDER
TRANSACTION_SCHEMA='local-reciprocal-joint-birth-v1'
ENABLED_NATAL_SCHEMA='inherited-energy-costed-isotropic-natal-dispersal-v1'
NATAL_MAX_DISTANCE=4.0
NATAL_ENERGY_PER_DISTANCE=0.01/0.35
ENABLED_MOVEMENT_SCHEMA='current-observed-entity-targeted-move-social-v1'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1')
LOG_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1_logs')

def canonical_sha256(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()

def _new_paths()->tuple[str,...]:
    f='studies/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1'
    return (
      'docs/迭代/v0.532_current-observed_entity_targeted_move_social_natural_activation_contact_attribution_source-first审查.md',
      'docs/迭代/v0.533_current-observed_entity_targeted_move_social_natural_activation_funnel_recorder机械预检.md',
      'docs/迭代/v0.534_current-observed_entity_targeted_move_social_natural_activation_funnel_diagnostic预注册.md',
      'studies/cognition_entity_targeted_movement_natural_activation_funnel_recorder_preflight_v1/preflight.json',
      f'{f}/README.md',f'{f}/LOCAL_RUN_COMMANDS.md',f'{f}/study.json',f'{f}/fresh_seed_audit.json',f'{f}/design_contract.json',
      f'{f}/recorder.py',f'{f}/contract.py',f'{f}/run_panel.py',f'{f}/independent_assessment.py',f'{f}/test_contract.py',
    )

def source_paths()->tuple[str,...]:
    old=json.loads(OLD_TARGET.read_text())
    paths=[str(x['path']) for x in old['source_identity']]
    paths.extend(_new_paths())
    return tuple(sorted(set(paths)))

def _unsigned_target()->dict[str,Any]:
    identities=[{'path':p,'sha256':file_sha256(PROJECT/p)} for p in source_paths()]
    return {
      'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'seeds':list(SEEDS),'source_count':len(SEEDS),
      'exposure_window_steps':EXPOSURE_WINDOW_STEPS,'world_steps_per_source':EXPOSURE_WINDOW_STEPS,
      'maximum_total_world_steps':MAXIMUM_TOTAL_WORLD_STEPS,'stage_order':list(ALL_STAGE_ORDER),
      'dominant_source_loss_rule':'largest adjacent source-with-any-hit count drop including all_sources->requested; earliest transition wins ties',
      'recording_only':True,'same_bearing_cut_common_world_as_419':True,
      'historical_419_steering_source_count_descriptive_only':8,
      'result_root':str(RESULT_ROOT),'log_root':str(LOG_ROOT),
      'source_replacement':False,'window_extension':False,'run_until_hit':False,'parameter_changes':False,
      'structural_strata_observer_only':True,'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False,
      'source_identity':identities,
    }

def write_target(path:Path)->dict[str,Any]:
    if path.exists(): raise FileExistsError('target is immutable; existing target cannot be overwritten')
    unsigned=_unsigned_target(); target={**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
    path.write_text(json.dumps(target,ensure_ascii=False,indent=2)+'\n'); return target

def verify_target(path:Path)->dict[str,Any]:
    data=json.loads(path.read_text()); digest=data.get('canonical_sha256'); unsigned={k:v for k,v in data.items() if k!='canonical_sha256'}
    if data.get('schema')!=TARGET_SCHEMA or canonical_sha256(unsigned)!=digest: raise ValueError('target canonical drift')
    if data.get('seeds')!=list(SEEDS) or data.get('exposure_window_steps')!=1024 or data.get('maximum_total_world_steps')!=32768: raise ValueError('target science drift')
    if data.get('result_root')!=str(RESULT_ROOT) or data.get('log_root')!=str(LOG_ROOT): raise ValueError('target root drift')
    if data.get('stage_order')!=list(ALL_STAGE_ORDER) or data.get('recording_only') is not True: raise ValueError('target diagnostic drift')
    for row in data['source_identity']:
        if file_sha256(PROJECT/row['path'])!=row['sha256']: raise ValueError(f"source identity drift: {row['path']}")
    return {'target_sha256':str(digest),'target_file_sha256':file_sha256(path),'source_identity_count':len(data['source_identity'])}

def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); w=sub.add_parser('write-target'); w.add_argument('--target',type=Path,required=True); v=sub.add_parser('verify-target'); v.add_argument('--target',type=Path,required=True); a=ap.parse_args()
    print(json.dumps(write_target(a.target) if a.cmd=='write-target' else verify_target(a.target),ensure_ascii=False))
if __name__=='__main__': main()
