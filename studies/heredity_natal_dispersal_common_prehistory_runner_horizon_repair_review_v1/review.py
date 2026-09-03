from __future__ import annotations

import hashlib
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
HALT = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_execution_halt_v1/report.json'
TARGET = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/target.json'
RUNNER = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/run_panel.py'
PREEXEC = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/preexec_integration.py'
CHECKPOINTING = PROJECT / 'src/se/runtime/checkpointing.py'
GUI_RUNNER = PROJECT / 'src/se/gui/runner.py'
HALT_CANONICAL = 'adcd5d45608f3c218d0113242d117e39ee373ccdb8cea78c79394b6e40f10a24'
HALT_FILE_SHA = '86edba644f411ecdaa8e171593af3924d032ab59c581549030ce7a4cedc083ec'
TARGET_CANONICAL = '9f9d71b3f220dafcaf8b85cbb47365b834d80783a775d307d60c26a1b98c9bea'
TARGET_FILE_SHA = '0c70a634ca62f35b7025fe8abb5414ce685007e1cd5b1950c2aba574eacd3cb7'
RUNNER_FILE_SHA = '6402aa91ff5c64d800db017fbb75ce3fa12b5709211230e5383b79072a0e89b5'
SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-runner-horizon-repair-review-v1'
CLASSIFICATION = 'EXPECTED_REPLAY_CONFIG_EXACT_EQUALITY_REQUIRED_RAW_SOURCE_EQUALITY_INVALID_UNCONDITIONAL_TICKS_MASK_TOO_PERMISSIVE_NONFRESH_PREFLIGHT_NEXT'
NEXT = 'PREFLIGHT_NATAL_DISPERSAL_COMMON_PREHISTORY_RUNNER_HORIZON_REPAIR'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'cannot load {path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def expected_replay_config(source_cfg, *, until_tick: int):
    """Apply exactly the declared checkpoint replay horizon override."""
    target = int(until_tick)
    if target < 0:
        raise ValueError('until_tick must be non-negative')
    return replace(source_cfg, run=replace(source_cfg.run, ticks=target))


def exact_replay_config_match(candidate_cfg, source_cfg, *, until_tick: int) -> bool:
    return candidate_cfg == expected_replay_config(source_cfg, until_tick=until_tick)


def ticks_mask_match(left, right) -> bool:
    """Deliberately over-permissive comparator used only as a rejected negative control."""
    l = replace(left, run=replace(left.run, ticks=-1))
    r = replace(right, run=replace(right.run, ticks=-1))
    return l == r


def build_review() -> dict[str, Any]:
    if sha(HALT) != HALT_FILE_SHA or sha(TARGET) != TARGET_FILE_SHA or sha(RUNNER) != RUNNER_FILE_SHA:
        raise ValueError('frozen failure/target/runner identity drift')
    halt = json.loads(HALT.read_text())
    target = json.loads(TARGET.read_text())
    if halt.get('audit_canonical_sha256') != HALT_CANONICAL or target.get('canonical_sha256') != TARGET_CANONICAL:
        raise ValueError('frozen canonical identity drift')
    if halt['scientific_boundary']['414xxx_rerun_authorized'] is not False or halt['scientific_boundary']['scientific_assessment_performed'] is not False:
        raise ValueError('414 halt boundary drift')

    runner_text = RUNNER.read_text()
    checkpoint_text = CHECKPOINTING.read_text()
    gui_text = GUI_RUNNER.read_text()
    preexec_text = PREEXEC.read_text()
    required_runner = (
        "Simulation.from_checkpoint(rolling, partial / 'T', backend='cpu', until_tick=final_tick)",
        "Simulation.from_checkpoint(rolling, partial / 'C', backend='cpu', until_tick=final_tick)",
        "if t.cfg != c.cfg or t.cfg != cfg:",
        "raise RuntimeError('same-enabled branch config drift')",
    )
    if any(token not in runner_text for token in required_runner):
        raise ValueError('frozen runner failure surface drift')
    required_restore = (
        'if until_tick is not None:',
        'run_overrides["ticks"] = target',
        'cfg = replace(cfg, run=replace(cfg.run, **run_overrides))',
    )
    if any(token not in checkpoint_text for token in required_restore):
        raise ValueError('checkpoint replay horizon owner drift')
    if 'overrides["ticks"] = int(until_tick)' not in gui_text:
        raise ValueError('GUI replay horizon precedent drift')
    if "'same_enabled_config_both_branches':t.cfg==c.cfg" not in preexec_text.replace(' ', ''):
        # Retain a tolerant source check below for formatting; this branch is normally not used.
        if 'same_enabled_config_both_branches' not in preexec_text or 't.cfg==c.cfg' not in preexec_text.replace(' ', ''):
            raise ValueError('preexec branch-only equality contract drift')

    run_panel = _load_module('natal_horizon_review_runner', RUNNER)
    source_ticks = int(run_panel.EXPOSURE_WINDOW_STEPS + run_panel.POST_LANDMARK_FOLLOWUP_STEPS + 1)
    source_cfg = run_panel.build_config(17, ticks=source_ticks)
    declared_final_tick = 11 + 1 + int(run_panel.POST_LANDMARK_FOLLOWUP_STEPS)
    replay_cfg = expected_replay_config(source_cfg, until_tick=declared_final_tick)
    wrong_horizon_cfg = expected_replay_config(source_cfg, until_tick=declared_final_tick + 1)
    semantic_drift_cfg = replace(
        replay_cfg,
        entities=replace(
            replay_cfg.entities,
            natal_dispersal_max_distance=float(replay_cfg.entities.natal_dispersal_max_distance) + 0.25,
        ),
    )

    from se.checkpointing import config_sha256
    source_sha = config_sha256(source_cfg)
    replay_sha = config_sha256(replay_cfg)
    if source_sha == replay_sha:
        raise AssertionError('run.ticks unexpectedly absent from ordinary config identity')

    facts = {
        'source_config_ticks': int(source_cfg.run.ticks),
        'declared_replay_until_tick': declared_final_tick,
        'expected_replay_config_ticks': int(replay_cfg.run.ticks),
        'ordinary_config_sha_changes_when_ticks_changes': source_sha != replay_sha,
        'raw_replay_equals_source_config': replay_cfg == source_cfg,
        'T_and_C_same_expected_replay_config_can_be_exact': replay_cfg == expected_replay_config(source_cfg, until_tick=declared_final_tick),
        'exact_expected_replay_match_passes_declared_horizon': exact_replay_config_match(replay_cfg, source_cfg, until_tick=declared_final_tick),
        'exact_expected_replay_match_rejects_wrong_horizon': not exact_replay_config_match(wrong_horizon_cfg, source_cfg, until_tick=declared_final_tick),
        'exact_expected_replay_match_rejects_model_semantic_drift': not exact_replay_config_match(semantic_drift_cfg, source_cfg, until_tick=declared_final_tick),
        'unconditional_ticks_mask_would_accept_wrong_horizon': ticks_mask_match(replay_cfg, wrong_horizon_cfg),
    }
    if facts != {
        'source_config_ticks': 2049,
        'declared_replay_until_tick': 1036,
        'expected_replay_config_ticks': 1036,
        'ordinary_config_sha_changes_when_ticks_changes': True,
        'raw_replay_equals_source_config': False,
        'T_and_C_same_expected_replay_config_can_be_exact': True,
        'exact_expected_replay_match_passes_declared_horizon': True,
        'exact_expected_replay_match_rejects_wrong_horizon': True,
        'exact_expected_replay_match_rejects_model_semantic_drift': True,
        'unconditional_ticks_mask_would_accept_wrong_horizon': True,
    }:
        raise AssertionError(f'unexpected repair comparison facts: {facts}')

    unsigned = {
        'schema': SCHEMA,
        'classification': CLASSIFICATION,
        'frozen_failure_identity': {
            'halt_audit_canonical_sha256': HALT_CANONICAL,
            'halt_audit_file_sha256': HALT_FILE_SHA,
            'target_canonical_sha256': TARGET_CANONICAL,
            'target_file_sha256': TARGET_FILE_SHA,
            'frozen_runner_file_sha256': RUNNER_FILE_SHA,
            'failure_seed': 414114,
            '414xxx_consumed_no_rerun': True,
        },
        'execution_boundary': {
            'simulation_runs': 0,
            'simulation_step_calls': 0,
            'fresh_scientific_runs': 0,
            'formal_source_reruns': 0,
            'scientific_assessment_performed': False,
            'D_mix_values_read': False,
        },
        'source_contract': {
            'files': [
                {'path': str(p.relative_to(PROJECT)), 'sha256': sha(p)}
                for p in (RUNNER, PREEXEC, CHECKPOINTING, GUI_RUNNER)
            ],
            'from_checkpoint_declared_override': 'until_tick changes only cfg.run.ticks in this panel call; no gpu_semantics_mode/checkpoint_ticks override is passed',
            'ordinary_config_identity_retains_run_ticks': True,
        },
        'candidate_comparison_review': {
            'raw_branch_equals_original_source_config': {'admitted': False, 'reason': 'contradicts explicit from_checkpoint until_tick override'},
            'unconditional_mask_run_ticks': {'admitted': False, 'reason': 'would accept an incorrect replay horizon and is therefore too permissive'},
            'restore_without_declared_until_tick': {'admitted': False, 'reason': 'avoids the symptom by weakening replay provenance/run-manifest horizon ownership rather than validating the declared replay contract'},
            'exact_expected_replay_config': {'admitted': True, 'rule': 'derive expected config from checkpoint source config plus exactly the declared replay overrides, then require full dataclass equality for T and C'},
        },
        'mechanical_facts': facts,
        'repair_contract': {
            'comparison_1': 'T.cfg == C.cfg',
            'comparison_2': 'T.cfg == expected_replay_config(checkpoint_source_cfg, until_tick=final_tick)',
            'comparison_3': 'C.cfg == expected_replay_config(checkpoint_source_cfg, until_tick=final_tick)',
            'allowed_override_set_for_this_panel': ['run.ticks <- final_tick'],
            'all_other_config_fields_exact': True,
            'wrong_horizon_must_fail': True,
            'model_semantic_drift_must_fail': True,
            'shared_runtime_change_required': False,
            'frozen_v0_514_runner_mutation_allowed': False,
        },
        'science_contract_unchanged': {
            'D_mix': True,
            'max_distance_world_units': 4.0,
            'energy_per_distance': 0.028571428571428574,
            'exposure_window_steps': 1024,
            'followup_steps': 1024,
            'required_positive_all_source_count': 24,
            'positive_median_required': True,
            'effect_size_floor': None,
            'seed_family_reuse': False,
            'Selection_authorized': False,
            'V7_authorized': False,
        },
        'next_component': NEXT,
        'claim_boundary': 'This review diagnoses and constrains replay-config validation only. It does not repair the frozen v0.514 runner, does not authorize 414xxx reuse, and does not establish any natal-dispersal scientific effect. A separate nonfresh full-runner mechanical preflight must qualify a repaired runner before any fresh replacement preregistration.',
    }
    return {**unsigned, 'review_canonical_sha256': canonical(unsigned)}


def main() -> None:
    report = build_review()
    out = STUDY / 'review.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'classification': report['classification'],
        'canonical_sha256': report['review_canonical_sha256'],
        'simulation_runs': report['execution_boundary']['simulation_runs'],
        'next_component': report['next_component'],
    }))


if __name__ == '__main__':
    main()
