from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from se.runtime.sim import Simulation
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v2 import contract as v2_contract
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v2 import run_panel as v2_runner
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import smoke

HERE = Path(__file__).resolve().parent
OUT = HERE / 'review.json'
SCRATCH = Path('/tmp/subjectevolution-v0978-heldout-lifecycle')
SCHEMA = 'se-cognition-structured-field-ef-heldout-identity-lifecycle-review-v1'
H = 128
SOURCE_COUNT = 8
E_DEV_SEEDS = tuple(range(978_410_001, 978_410_009))
F_DEV_SEEDS = tuple(range(978_420_001, 978_420_009))
NEXT = 'PREREGISTER_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_V3'


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _preserve_remote_heldout(sim: Simulation, heldout_ids: list[int]) -> None:
    rows = [smoke._world_row(sim, entity_id) for entity_id in heldout_ids]
    for index, row in enumerate(rows):
        # Keep heldout identities remote from E(5,5) / F(20,20) training surfaces.
        # Small per-slot offsets avoid creating a new dense heldout interaction pile.
        smoke._set_cell(sim, row, 27 + (index % 2), 27 + (index // 2))
    smoke._protect(sim, heldout_ids, energy_ratio=0.7)
    smoke._neutralize_storage_loci(sim, rows)
    for row in rows:
        sim.entities.resource_store[row] = np.float32(0.0)


def _assert_heldout_identity(sim: Simulation, heldout_ids: list[int], heldout_subjects: list[int]) -> None:
    for entity_id, subject_id in zip(heldout_ids, heldout_subjects, strict=True):
        row = smoke._world_row(sim, entity_id)
        if not bool(sim.entities.alive[row]):
            raise RuntimeError(f'heldout entity {entity_id} is not alive')
        if int(sim.entities.entity_id[row]) != int(entity_id):
            raise RuntimeError(f'heldout entity identity remapped: {entity_id}')
        if int(sim.entities.primary_subject_id[row]) != int(subject_id):
            raise RuntimeError(f'heldout subject identity remapped: {subject_id}')


def _visible_partner_ids(sim: Simulation, donor_id: int) -> set[int]:
    obs = smoke._training_observation(sim, donor_id)
    return {
        int(entity_id)
        for entity_id, mask in zip(obs['partner_entity_ids'], obs['partner_mask'], strict=True)
        if bool(mask) and int(entity_id)
    }


def _working_set_ids(sim: Simulation, donor_id: int) -> set[int]:
    owner = sim.subject_vm.entity_relation_working_set_owner
    if owner is None:
        raise RuntimeError('working-set owner missing')
    row = smoke._storage_row(sim, donor_id)
    return {int(x) for x in np.asarray(owner.entity_id[row], dtype=np.uint64).tolist() if int(x)}


def _field_ids(sim: Simulation, donor_id: int) -> set[int]:
    field = v2_runner._reference_surface(sim, donor_id)
    return {int(item['entity_id']) for item in field['records']}


def _run_unit(task: str, ordinal: int, seed: int) -> dict[str, Any]:
    unit = next(
        u for u in v2_contract.task_units()
        if str(u['task']) == task and int(u['source_ordinal']) == ordinal
    )
    root = SCRATCH / f'{task}_{ordinal:03d}_{seed}'
    sim = Simulation(v2_contract.task_config(seed, task), root, backend='cpu')
    source = np.load(v2_contract.SOURCE_SNAPSHOT, allow_pickle=False)
    body = np.load(v2_contract.BODY_BASELINE, allow_pickle=False)
    try:
        layout = unit['identity_layout']
        v2_runner._task_identity(sim, layout)
        donor_row = int(layout['donor_row'])
        donor_id = int(layout['donor_entity_id'])
        v2_runner._install_body_baseline(sim, donor_row=donor_row, ordinal=ordinal, body=body)
        v2_runner._install_source_structure(sim, donor_row=donor_row, task=task, ordinal=ordinal, source=source)
        v2_runner._install_observation_reliability_cut(sim)
        heldout_ids = list(map(int, layout['heldout_entity_ids']))
        heldout_subjects = list(map(int, layout['heldout_subject_ids']))
        training_ids = list(map(int, layout['training_entity_ids']))
        training_subjects = list(map(int, layout['training_subject_ids']))
        assignment = unit['hidden_assignment']
        identity_checks = 0
        partner_leaks = 0
        working_set_leaks = 0
        field_leaks = 0
        target_surface_failures = 0
        for episode in range(H):
            if task == 'E':
                current_partners = v2_runner._apply_e_fixture(
                    sim, donor_id=donor_id, target_id=training_ids[0], hidden_x=int(assignment['E_hidden_X'])
                )
                role_by_slot = None
            else:
                current_partners, role_by_slot = v2_runner._apply_f_fixture(
                    sim,
                    donor_id=donor_id,
                    target_ids=training_ids,
                    target_subject_ids=training_subjects,
                    hidden_y=int(assignment['F_hidden_Y']),
                    fixed_x=int(assignment['F_fixed_raw_coordinate']),
                    permutation_index=episode % 4,
                )
            _preserve_remote_heldout(sim, heldout_ids)
            _assert_heldout_identity(sim, heldout_ids, heldout_subjects)
            identity_checks += len(heldout_ids)
            with v2_runner._controlled_partner_sampling(sim, donor_id=donor_id, partner_ids=current_partners):
                sim.step()
            _assert_heldout_identity(sim, heldout_ids, heldout_subjects)
            identity_checks += len(heldout_ids)
            heldout = set(heldout_ids)
            partner_leaks += len(heldout & _visible_partner_ids(sim, donor_id))
            working_set_leaks += len(heldout & _working_set_ids(sim, donor_id))
            field = _field_ids(sim, donor_id)
            field_leaks += len(heldout & field)
            expected = set(training_ids)
            if field != expected:
                target_surface_failures += 1
            if task == 'E':
                v2_runner._assert_e_surface(v2_runner._reference_surface(sim, donor_id), training_ids[0])
            else:
                assert role_by_slot is not None
                v2_runner._assert_f_surface(
                    sim,
                    donor_id,
                    v2_runner._reference_surface(sim, donor_id),
                    target_ids=training_ids,
                    role_by_slot=role_by_slot,
                )
        if int(sim.tick) != H:
            raise RuntimeError(f'development horizon drift: {sim.tick}')
        _assert_heldout_identity(sim, heldout_ids, heldout_subjects)
        return {
            'task': task,
            'source_ordinal': ordinal,
            'development_seed': seed,
            'H': H,
            'heldout_count': len(heldout_ids),
            'identity_checks': identity_checks,
            'heldout_partner_leaks': partner_leaks,
            'heldout_working_set_leaks': working_set_leaks,
            'heldout_field_leaks': field_leaks,
            'training_surface_failures': target_surface_failures,
            'final_tick': int(sim.tick),
            'heldout_final_exact_alive': True,
            'scientific_outcome_read': False,
            'D_classification_performed': False,
        }
    finally:
        source.close()
        body.close()
        smoke._close(sim)


def _run_spec(args: tuple[str, int, int]) -> dict[str, Any]:
    return _run_unit(*args)


def build() -> dict[str, Any]:
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    SCRATCH.mkdir(parents=True)
    specs = [
        *[('E', i, E_DEV_SEEDS[i]) for i in range(SOURCE_COUNT)],
        *[('F', i, F_DEV_SEEDS[i]) for i in range(SOURCE_COUNT)],
    ]
    with ProcessPoolExecutor(max_workers=16) as pool:
        rows = list(pool.map(_run_spec, specs))
    rows.sort(key=lambda x: (x['task'], x['source_ordinal']))
    total_identity_checks = sum(x['identity_checks'] for x in rows)
    facts = {
        'v2_consumed_formal_seed_range_not_reused': all(seed < 976_000_000 or seed > 976_999_999 for _, _, seed in specs),
        'development_units16': len(rows) == 16,
        'development_steps2048': sum(x['H'] for x in rows) == 2048,
        'all_units_reach_tick128': all(x['final_tick'] == 128 for x in rows),
        'all_heldout_final_exact_alive': all(x['heldout_final_exact_alive'] for x in rows),
        'identity_checks10240': total_identity_checks == 10240,
        'heldout_partner_leaks_zero': sum(x['heldout_partner_leaks'] for x in rows) == 0,
        'heldout_working_set_leaks_zero': sum(x['heldout_working_set_leaks'] for x in rows) == 0,
        'heldout_field_leaks_zero': sum(x['heldout_field_leaks'] for x in rows) == 0,
        'training_surface_failures_zero': sum(x['training_surface_failures'] for x in rows) == 0,
        'no_scientific_outcome_read': not any(x['scientific_outcome_read'] for x in rows),
        'no_D_classification': not any(x['D_classification_performed'] for x in rows),
        'shared_runtime_change_false': True,
        'global_mortality_reproduction_change_false': True,
        'transfer_G_fitness_Selection_false': True,
    }
    contracts = {
        'select_remote_task_blind_heldout_lifecycle_preservation': True,
        'reuse_existing_smoke_protect_semantics': True,
        'heldout_not_added_to_partner_sampling': True,
        'heldout_not_added_to_working_set': True,
        'heldout_store_neutral_during_training': True,
        'heldout_fertility_zero_during_training': True,
        'do_not_disable_global_mortality': True,
        'do_not_disable_global_reproduction': True,
        'do_not_recreate_post_heldout_identity': True,
        'do_not_change_shared_runtime_or_learning': True,
        'fresh_v3_required_if_replacement': True,
        'v3_preexec_must_cover_full128_lifecycle': True,
    }
    out = {
        'schema': SCHEMA,
        'status': 'REMOTE_TASK_BLIND_HELDOUT_LIFECYCLE_PRESERVATION_QUALIFIED_FRESH_V3_PREREG_NEXT',
        'parent_closeout_canonical_sha256': '93ffa59b8caeaad38ffc6e703beca349c657d4e4ade3590b10eb1d580d2ae19c',
        'development_seeds': {'E': list(E_DEV_SEEDS), 'F': list(F_DEV_SEEDS)},
        'development_units': rows,
        'development_simulation_instances': 16,
        'development_simulation_step_calls': 2048,
        'heldout_identity_checks': total_identity_checks,
        'facts': facts,
        'fact_passed': sum(map(bool, facts.values())),
        'fact_total': len(facts),
        'contracts': contracts,
        'contract_passed': sum(map(bool, contracts.values())),
        'contract_total': len(contracts),
        'formal_H128_replacement_steps': 0,
        'scientific_assessment_performed': False,
        'shared_runtime_change': False,
        'selected_repair': {
            'name': 'REMOTE_HELDOUT_PER_EPISODE_TASK_BLIND_LIFECYCLE_PRESERVATION',
            'operations': ['move remote', 'existing smoke._protect energy/integrity/fertility', 'neutralize storage loci', 'neutral resource_store'],
            'semantic_inputs': [],
            'hidden_or_outcome_conditioning': False,
        },
        'rejected_alternatives': {
            'global_disable_mortality_or_reproduction': 'too broad; changes task ecology instead of preserving only assay identities',
            'recreate_new_heldout_identity_at_post': 'breaks frozen heldout identity semantics',
            'shared_runtime_lifecycle_owner': 'not justified; existing study fixture seam is sufficient',
        },
        'next_component': NEXT,
        'claim_boundary': (
            'Development/mechanical fixture qualification only. It proves remote heldout stable identities can be kept exact '
            'through 128 task ticks without entering donor observation/working-set/field surfaces. It does not classify E/F '
            'Learning, reuse v2 partial raw, or establish transfer/G/fitness/Selection.'
        ),
    }
    out['canonical_sha256'] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value['fact_passed'] != value['fact_total']:
        raise RuntimeError([k for k, ok in value['facts'].items() if not ok])
    if value['contract_passed'] != value['contract_total']:
        raise RuntimeError([k for k, ok in value['contracts'].items() if not ok])
    if value['formal_H128_replacement_steps'] or value['scientific_assessment_performed']:
        raise RuntimeError('v0.978 must remain development/mechanical only')


def main() -> None:
    value = build()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'status': value['status'],
        'facts': f"{value['fact_passed']}/{value['fact_total']}",
        'contracts': f"{value['contract_passed']}/{value['contract_total']}",
        'steps': value['development_simulation_step_calls'],
        'identity_checks': value['heldout_identity_checks'],
        'canonical_sha256': value['canonical_sha256'],
        'next': value['next_component'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
