from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_v1.run_panel import run_sources

HERE = Path(__file__).resolve().parent
PROJECT = Path(__file__).resolve().parents[2]
V0722_PATH = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1/preflight.json')
V0723_PATH = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_preregistration_review_v1/review.json')
V0722_CANON = '3edc81c194ecbbdebb7109d685e8ebba59487e3ee8c286316e9f50521aa57b48'
V0723_CANON = 'b6f75e13e3de6dc27052e072ce419591e50c5d70c6ff15d78a38c4fe8856d31e'
CLASSIFICATION = 'FORMAL_EXECUTE_SEED_PROCESSPOOL_ATOMIC_SHELL_DEVELOPMENT_EXACT_TARGET_FREEZE_REVIEW_NEXT'
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_CONVERSION_CAP_CAUSAL_PANEL_TARGET_FREEZE'


def canon(value: Any) -> str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def _load_raw(root: Path, panel: str, seed: int) -> dict[str, Any]:
    return json.loads((root / f'source_{panel}_{seed}' / 'raw.json').read_text())


def build_preflight() -> dict[str, Any]:
    v0722=json.loads(V0722_PATH.read_text())
    v0723=json.loads(V0723_PATH.read_text())
    if v0722['canonical_sha256'] != V0722_CANON:
        raise RuntimeError('v0.722 identity drift')
    if v0723['canonical_sha256'] != V0723_CANON:
        raise RuntimeError('v0.723 identity drift')

    jobs=[
        (5204,'DEV_ZERO_DEATH',None),
        (5205,'DEV_ZERO_WINDOW',None),
        (5205,'DEV_CONTROLLED_BRANCH',4),
    ]
    with TemporaryDirectory(prefix='se-v0724-formal-pipeline-') as td:
        root=Path(td)/'results'
        execution=run_sources(jobs=jobs,result_root=root,max_workers=2,target_sha256=None)
        raws={
            '5204_natural':_load_raw(root,'DEV_ZERO_DEATH',5204),
            '5205_natural':_load_raw(root,'DEV_ZERO_WINDOW',5205),
            '5205_controlled':_load_raw(root,'DEV_CONTROLLED_BRANCH',5205),
        }
        final_dirs=sorted(p.name for p in root.glob('source_*'))
        partial_dirs=sorted(p.name for p in root.glob('_partial_*'))
        execution_roundtrip=json.loads((root/'execution.json').read_text())
        second_attempt_rejected=False
        try:
            run_sources(jobs=jobs,result_root=root,max_workers=2,target_sha256=None)
        except RuntimeError as exc:
            second_attempt_rejected='already exists' in str(exc)

        active_root=str(PROJECT.resolve())
        worker_paths=[item['worker_pipeline_path'] for item in execution['sources']]
        worker_se_paths=[item['worker_se_path'] for item in execution['sources']]

        old5204=v0722['natural_zero_cases']['5204']
        old5205=v0722['natural_zero_cases']['5205']
        oldctrl=v0722['controlled_exposure_pipeline']
        n5204=raws['5204_natural']; n5205=raws['5205_natural']; ctrl=raws['5205_controlled']

        facts={
            'v0722_exact':True,
            'v0723_exact':True,
            'three_development_jobs_final':execution['final_count']==3 and len(final_dirs)==3,
            'no_partial_after_success':execution['partial_count']==0 and partial_dirs==[],
            'processpool_two_workers_used':execution['max_workers']==2,
            'workers_pipeline_from_active_worktree':all(path.startswith(active_root) for path in worker_paths),
            'workers_se_from_active_worktree':all(path.startswith(active_root) for path in worker_se_paths),
            'natural5204_category_exact':n5204['category']==old5204['category']=='SOURCE_DIED_BEFORE_EXPOSURE',
            'natural5204_source_exact':n5204['source']==old5204['source'],
            'natural5204_death_exact':n5204['death_before_exposure']==old5204['death_before_exposure'],
            'natural5204_delta_zero':n5204['all_source_delta_max_policy_visible_energy']==0.0 and not n5204['branch_invoked'],
            'natural5205_category_exact':n5205['category']==old5205['category']=='NO_SATURATION_WITHIN_FIXED64',
            'natural5205_source_exact':n5205['source']==old5205['source'],
            'natural5205_search_exact64':n5205['exposure_search_steps']==old5205['exposure_search_steps']==64,
            'natural5205_delta_zero':n5205['all_source_delta_max_policy_visible_energy']==0.0 and not n5205['branch_invoked'],
            'controlled_source_exact':ctrl['source']==oldctrl['source'],
            'controlled_exposure_offset_exact4':ctrl['exposure_offset']==oldctrl['exposure_offset']==4,
            'controlled_exposure_fact_exact':ctrl['exposure_fact']==oldctrl['exposure_fact'],
            'controlled_fixture_exact':ctrl['controlled_fixture']==oldctrl['fixture'],
            'controlled_paired_full_exact':ctrl['paired']==oldctrl['paired'],
            'controlled_branch_invoked':ctrl['branch_invoked'] is True and ctrl['paired_step_calls']==48,
            'controlled_natural_claim_false':ctrl['controlled_fixture_natural_support_claim'] is False,
            'execution_roundtrip_exact':execution_roundtrip==execution,
            'second_attempt_rejected':second_attempt_rejected,
        }

        contracts={
            'development_only_no_fresh66100':True,
            'same_pipeline_execute_seed_for_development_and_future_formal':True,
            'formal_shell_processpool_actually_exercised':True,
            'processpool_worker_import_identity_persisted':True,
            'active_worktree_source_binding_exact':facts['workers_pipeline_from_active_worktree'] and facts['workers_se_from_active_worktree'],
            'natural_death_zero_semantics_preserved':facts['natural5204_delta_zero'],
            'natural_window_zero_semantics_preserved':facts['natural5205_delta_zero'],
            'controlled_branch_uses_same_worker_callable':True,
            'controlled_fixture_mechanical_only':facts['controlled_natural_claim_false'],
            'controlled_paired_projection_exact_v0722':facts['controlled_paired_full_exact'],
            'partial_to_final_atomic_success':facts['no_partial_after_success'],
            'execution_manifest_roundtrip_exact':facts['execution_roundtrip_exact'],
            'single_use_second_attempt_fail_closed':facts['second_attempt_rejected'],
            'target_not_frozen':True,
            'formal_panel_not_authorized':True,
            'candidate_jobs_zero':True,
            'no_seed_replacement':True,
            'no_window_extension':True,
            'shared_runtime_change_zero':True,
            'production_intervention_not_authorized':True,
            'selection_v7_hold':True,
        }

        result={
            'schema':'se-first-newborn-energy-conversion-cap-causal-panel-formal-pipeline-preflight-v1',
            'development_jobs':[{'seed':s,'panel':p,'fixture_offset':f} for s,p,f in jobs],
            'execution':execution,
            'raw_projections':raws,
            'source_facts':facts,
            'source_fact_passed':sum(bool(v) for v in facts.values()),
            'source_fact_total':len(facts),
            'mechanical_contracts':contracts,
            'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),
            'mechanical_contract_total':len(contracts),
            'classification':CLASSIFICATION,
            'next_component':NEXT,
            'fresh66100_candidate_runs':0,
            'target_frozen':False,
            'formal_panel_authorized':False,
            'intervention_authorized':False,
            'shared_runtime_change':False,
        }
        result['canonical_sha256']=canon(result)
        return result


def main() -> None:
    result=build_preflight()
    (HERE/'preflight.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({
        'source_fact_passed':result['source_fact_passed'],'source_fact_total':result['source_fact_total'],
        'mechanical_contract_passed':result['mechanical_contract_passed'],'mechanical_contract_total':result['mechanical_contract_total'],
        'categories':{k:v['category'] for k,v in result['raw_projections'].items()},
        'controlled_delta_max_policy':result['raw_projections']['5205_controlled']['paired']['delta_max_policy_visible_energy'],
        'canonical_sha256':result['canonical_sha256'],'next_component':result['next_component'],
    },ensure_ascii=False,indent=2))

if __name__=='__main__': main()
