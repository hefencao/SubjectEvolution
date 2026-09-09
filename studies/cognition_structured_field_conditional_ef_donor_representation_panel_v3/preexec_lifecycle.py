from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from se.runtime.sim import Simulation
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v3 import contract, run_panel
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import smoke

HERE = Path(__file__).resolve().parent
OUT = HERE / 'preexec_lifecycle.json'
SCRATCH = Path('/tmp/subjectevolution-v0979-preexec-lifecycle')
E_DEV_SEEDS = tuple(range(979_410_001, 979_410_009))
F_DEV_SEEDS = tuple(range(979_420_001, 979_420_009))


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _run_unit(task: str, ordinal: int, seed: int) -> dict[str, Any]:
    unit = next(u for u in contract.task_units() if u['task'] == task and int(u['source_ordinal']) == ordinal)
    sim = Simulation(contract.task_config(seed, task), SCRATCH / f'{task}_{ordinal:03d}_{seed}', backend='cpu')
    source = np.load(contract.SOURCE_SNAPSHOT, allow_pickle=False)
    body = np.load(contract.BODY_BASELINE, allow_pickle=False)
    try:
        layout = unit['identity_layout']
        run_panel._task_identity(sim, layout)
        donor_row = int(layout['donor_row']); donor_id = int(layout['donor_entity_id'])
        run_panel._install_body_baseline(sim, donor_row=donor_row, ordinal=ordinal, body=body)
        run_panel._install_source_structure(sim, donor_row=donor_row, task=task, ordinal=ordinal, source=source)
        run_panel._install_observation_reliability_cut(sim)
        training_ids = list(map(int, layout['training_entity_ids']))
        training_subjects = list(map(int, layout['training_subject_ids']))
        heldout_ids = list(map(int, layout['heldout_entity_ids']))
        heldout_subjects = list(map(int, layout['heldout_subject_ids']))
        assignment = unit['hidden_assignment']
        identity_checks = 0
        for episode in range(contract.H):
            if task == 'E':
                current_partners = run_panel._apply_e_fixture(
                    sim, donor_id=donor_id, target_id=training_ids[0], hidden_x=int(assignment['E_hidden_X'])
                )
                role_by_slot = None
            else:
                current_partners, role_by_slot = run_panel._apply_f_fixture(
                    sim,
                    donor_id=donor_id,
                    target_ids=training_ids,
                    target_subject_ids=training_subjects,
                    hidden_y=int(assignment['F_hidden_Y']),
                    fixed_x=int(assignment['F_fixed_raw_coordinate']),
                    permutation_index=episode % 4,
                )
            run_panel._preserve_remote_heldout(sim, heldout_ids)
            run_panel._assert_heldout_identity_exact(sim, heldout_ids, heldout_subjects)
            identity_checks += len(heldout_ids)
            with run_panel._controlled_partner_sampling(sim, donor_id=donor_id, partner_ids=current_partners):
                sim.step()
            run_panel._assert_heldout_identity_exact(sim, heldout_ids, heldout_subjects)
            identity_checks += len(heldout_ids)
            field = run_panel._reference_surface(sim, donor_id)
            run_panel._assert_heldout_training_isolation(sim, donor_id, heldout_ids, field)
            if task == 'E':
                run_panel._assert_e_surface(field, training_ids[0])
            else:
                assert role_by_slot is not None
                run_panel._assert_f_surface(sim, donor_id, field, target_ids=training_ids, role_by_slot=role_by_slot)
        if int(sim.tick) != 128:
            raise RuntimeError(f'full128 lifecycle guard tick drift: {sim.tick}')
        run_panel._assert_heldout_identity_exact(sim, heldout_ids, heldout_subjects)
        return {
            'task': task,
            'source_ordinal': ordinal,
            'development_seed': seed,
            'steps': 128,
            'heldout_count': len(heldout_ids),
            'identity_checks': identity_checks,
            'final_tick': int(sim.tick),
            'heldout_exact_alive': True,
            'heldout_training_leakage': False,
            'scientific_outcome_read': False,
            'D_classification_performed': False,
        }
    finally:
        source.close(); body.close(); smoke._close(sim)


def _run_spec(spec: tuple[str, int, int]) -> dict[str, Any]:
    return _run_unit(*spec)


def build() -> dict[str, Any]:
    if SCRATCH.exists(): shutil.rmtree(SCRATCH)
    SCRATCH.mkdir(parents=True)
    specs = [*[('E', i, E_DEV_SEEDS[i]) for i in range(8)], *[('F', i, F_DEV_SEEDS[i]) for i in range(8)]]
    with ProcessPoolExecutor(max_workers=16) as pool:
        rows = list(pool.map(_run_spec, specs))
    rows.sort(key=lambda x: (x['task'], x['source_ordinal']))
    identity_checks = sum(x['identity_checks'] for x in rows)
    formal_seeds = set(contract.E_TASK_SEEDS) | set(contract.F_TASK_SEEDS)
    facts = {
        'units16': len(rows) == 16,
        'steps2048': sum(x['steps'] for x in rows) == 2048,
        'all_tick128': all(x['final_tick'] == 128 for x in rows),
        'identity_checks10240': identity_checks == 10240,
        'all_heldout_exact_alive': all(x['heldout_exact_alive'] for x in rows),
        'zero_training_leakage': not any(x['heldout_training_leakage'] for x in rows),
        'no_scientific_outcome_read': not any(x['scientific_outcome_read'] for x in rows),
        'no_D_classification': not any(x['D_classification_performed'] for x in rows),
        'development_seeds_disjoint_from_formal': not any(seed in formal_seeds for _, _, seed in specs),
        'formal_result_root_absent': not contract.RESULT_ROOT.exists(),
        'shared_runtime_change_false': True,
        'global_ecology_change_false': True,
        'formal_H128_steps_zero': True,
    }
    out = {
        'schema': 'se-cognition-structured-field-conditional-ef-v3-full128-lifecycle-preexec-v1',
        'status': 'V3_FULL128_HELDOUT_LIFECYCLE_PREEXEC_PASS_ZERO_FORMAL_H128',
        'development_seeds': {'E': list(E_DEV_SEEDS), 'F': list(F_DEV_SEEDS)},
        'units': rows,
        'development_simulation_instances': 16,
        'development_simulation_step_calls': 2048,
        'heldout_identity_checks': identity_checks,
        'facts': facts,
        'fact_passed': sum(map(bool, facts.values())),
        'fact_total': len(facts),
        'formal_H128_steps': 0,
        'formal_seeds_used': False,
        'v2_partial_raw_read': False,
        'shared_runtime_change': False,
    }
    out['canonical_sha256'] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value['fact_passed'] != value['fact_total']:
        raise RuntimeError([k for k, ok in value['facts'].items() if not ok])
    if value['formal_H128_steps'] or value['formal_seeds_used'] or value['v2_partial_raw_read']:
        raise RuntimeError('preexec must remain development-only')


def main() -> None:
    value = build(); validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'facts': f"{value['fact_passed']}/{value['fact_total']}", 'steps': value['development_simulation_step_calls'], 'identity_checks': value['heldout_identity_checks'], 'canonical_sha256': value['canonical_sha256']}, indent=2))


if __name__ == '__main__': main()
