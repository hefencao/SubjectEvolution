from __future__ import annotations

import copy
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v3 import contract, run_panel
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import smoke

HERE = Path(__file__).resolve().parent
OUT = HERE / 'preflight.json'
SCRATCH = Path('/tmp/subjectevolution-v0982-fresh-transient-readout')
E_DEV_SEEDS = tuple(range(982_410_001, 982_410_009))
F_DEV_SEEDS = tuple(range(982_420_001, 982_420_009))
NEXT = 'PREREGISTER_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_V4'


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _entity_state_hash(sim) -> str:
    h = hashlib.sha256()
    for name, value in sorted(vars(sim.entities).items()):
        if not isinstance(value, np.ndarray):
            continue
        arr = np.ascontiguousarray(value)
        h.update(name.encode())
        h.update(str(arr.dtype).encode())
        h.update(np.asarray(arr.shape, dtype=np.int64).tobytes())
        h.update(arr.tobytes())
    return h.hexdigest()


def _pending_state(vm) -> dict[str, bool]:
    return {
        'carried_recall': vm.carried_recall_request is not None,
        'staged_candidate_residuals': vm._staged_candidate_residuals is not None,
        'last_staged_candidate_residuals': vm.last_staged_candidate_residuals is not None,
        'staged_emission_carriers': vm._staged_emission_carriers is not None,
        'staged_emission_carrier_lifecycle': vm._staged_emission_carrier_lifecycle is not None,
    }


def _batch_sha(batch) -> str | None:
    if batch is None:
        return None
    normalized = batch.normalized()
    h = hashlib.sha256()
    for name in (
        'rows', 'present', 'feasible', 'residuals', 'identity_bound', 'action_ids',
        'entity_reference_slots', 'cognition_ordinals', 'entity_reference_entity_ids',
        'argument_coordinates', 'argument_values', 'objective_item_parent_ids',
        'relation_reference_slots', 'relation_reference_event_ids',
        'relation_source_entity_ids', 'relation_target_entity_ids',
        'relation_source_subject_ids', 'relation_target_subject_ids',
    ):
        arr = np.ascontiguousarray(getattr(normalized, name))
        h.update(name.encode())
        h.update(str(arr.dtype).encode())
        h.update(np.asarray(arr.shape, dtype=np.int64).tobytes())
        h.update(arr.tobytes())
    return h.hexdigest()


def _batch_other_rows_sha(batch, donor_row: int) -> str | None:
    if batch is None:
        return None
    normalized = batch.normalized()
    keep = np.asarray(normalized.rows, dtype=np.int32) != int(donor_row)
    h = hashlib.sha256()
    for name in (
        'rows', 'present', 'feasible', 'residuals', 'identity_bound', 'action_ids',
        'entity_reference_slots', 'cognition_ordinals', 'entity_reference_entity_ids',
        'argument_coordinates', 'argument_values', 'objective_item_parent_ids',
        'relation_reference_slots', 'relation_reference_event_ids',
        'relation_source_entity_ids', 'relation_target_entity_ids',
        'relation_source_subject_ids', 'relation_target_subject_ids',
    ):
        arr = np.ascontiguousarray(getattr(normalized, name)[keep])
        h.update(name.encode())
        h.update(str(arr.dtype).encode())
        h.update(np.asarray(arr.shape, dtype=np.int64).tobytes())
        h.update(arr.tobytes())
    return h.hexdigest()


def _candidate_row_is_neutral(batch, donor_row: int) -> bool:
    if batch is None:
        return True
    normalized = batch.normalized()
    positions = np.flatnonzero(np.asarray(normalized.rows, dtype=np.int32) == int(donor_row))
    if positions.size == 0:
        return True
    if positions.size != 1:
        raise RuntimeError('candidate residual donor row is not unique')
    i = int(positions[0])
    return bool(
        not normalized.present[i]
        and not normalized.feasible[i]
        and float(normalized.residuals[i]) == 0.0
        and not normalized.identity_bound[i]
        and int(normalized.action_ids[i]) == 0
        and int(normalized.entity_reference_slots[i]) == -1
        and int(normalized.cognition_ordinals[i]) == 0
        and int(normalized.entity_reference_entity_ids[i]) == 0
        and np.all(np.asarray(normalized.argument_coordinates[i]) == -1)
        and np.all(np.asarray(normalized.argument_values[i]) == 0.0)
        and int(normalized.objective_item_parent_ids[i]) == 0
        and int(normalized.relation_reference_slots[i]) == -1
        and int(normalized.relation_reference_event_ids[i]) == 0
        and int(normalized.relation_source_entity_ids[i]) == 0
        and int(normalized.relation_target_entity_ids[i]) == 0
        and int(normalized.relation_source_subject_ids[i]) == 0
        and int(normalized.relation_target_subject_ids[i]) == 0
    )


def _neutralize_candidate_row(batch, donor_row: int):
    if batch is None:
        return None
    normalized = batch.normalized()
    positions = np.flatnonzero(np.asarray(normalized.rows, dtype=np.int32) == int(donor_row))
    if positions.size == 0:
        return normalized
    if positions.size != 1:
        raise RuntimeError('candidate residual donor row is not unique')
    i = int(positions[0])
    def copied(name):
        return np.asarray(getattr(normalized, name)).copy()
    present = copied('present'); present[i] = False
    feasible = copied('feasible'); feasible[i] = False
    residuals = copied('residuals'); residuals[i] = np.float32(0.0)
    identity_bound = copied('identity_bound'); identity_bound[i] = False
    action_ids = copied('action_ids'); action_ids[i] = np.int16(0)
    entity_slots = copied('entity_reference_slots'); entity_slots[i] = np.int16(-1)
    ordinals = copied('cognition_ordinals'); ordinals[i] = np.int32(0)
    entity_ids = copied('entity_reference_entity_ids'); entity_ids[i] = np.uint64(0)
    argument_coordinates = copied('argument_coordinates'); argument_coordinates[i] = np.int16(-1)
    argument_values = copied('argument_values'); argument_values[i] = np.float32(0.0)
    parents = copied('objective_item_parent_ids'); parents[i] = np.uint64(0)
    relation_slots = copied('relation_reference_slots'); relation_slots[i] = np.int16(-1)
    relation_event_ids = copied('relation_reference_event_ids'); relation_event_ids[i] = np.uint64(0)
    relation_sources = copied('relation_source_entity_ids'); relation_sources[i] = np.uint64(0)
    relation_targets = copied('relation_target_entity_ids'); relation_targets[i] = np.uint64(0)
    relation_source_subjects = copied('relation_source_subject_ids'); relation_source_subjects[i] = np.uint64(0)
    relation_target_subjects = copied('relation_target_subject_ids'); relation_target_subjects[i] = np.uint64(0)
    result = replace(
        normalized, present=present, feasible=feasible, residuals=residuals,
        identity_bound=identity_bound, action_ids=action_ids,
        entity_reference_slots=entity_slots, cognition_ordinals=ordinals,
        entity_reference_entity_ids=entity_ids, argument_coordinates=argument_coordinates,
        argument_values=argument_values, objective_item_parent_ids=parents,
        relation_reference_slots=relation_slots, relation_reference_event_ids=relation_event_ids,
        relation_source_entity_ids=relation_sources, relation_target_entity_ids=relation_targets,
        relation_source_subject_ids=relation_source_subjects,
        relation_target_subject_ids=relation_target_subjects,
    ).normalized()
    if not _candidate_row_is_neutral(result, donor_row):
        raise RuntimeError('candidate residual donor row neutralization failed')
    return result


def _fresh_transient_donor_episode(sim, unit: dict[str, Any], source: Any) -> dict[str, Any]:
    vm = sim.subject_vm
    storage = vm.storage
    if storage is None:
        raise RuntimeError('fresh transient preflight requires storage')
    if vm.genome_organization is not None:
        raise RuntimeError('fresh transient preflight does not admit GenomeOrganization sidecar')
    if vm.interaction_event_reception_owner is not None or vm.prediction_owner is not None:
        raise RuntimeError('fresh transient preflight owner map drifted')
    if vm.live_write_ledger is not None or vm.evaluation_ledger is not None:
        raise RuntimeError('fresh transient preflight live/evaluation owner map drifted')
    pending_before = _pending_state(vm)
    if pending_before['carried_recall'] or pending_before['staged_emission_carriers'] or pending_before['staged_emission_carrier_lifecycle']:
        raise RuntimeError(f'unqualified cross-tick owner is nonempty at H128 boundary: {pending_before}')

    layout = unit['identity_layout']
    row = int(layout['donor_row'])
    donor_id = int(layout['donor_entity_id'])
    donor_subject = int(layout['donor_subject_id'])
    rows = np.asarray([row], dtype=np.int32)
    entity_ids = np.asarray([donor_id], dtype=np.uint64)
    subject_ids = np.asarray([donor_subject], dtype=np.uint64)

    before_world = _entity_state_hash(sim)
    learned_node = np.asarray(storage.node_learned_bias_delta[row], dtype=np.float32).copy()
    learned_edge = np.asarray(storage.edge_learned_forward_gate_delta[row], dtype=np.float32).copy()
    staged_other_before = _batch_other_rows_sha(vm._staged_candidate_residuals, row)
    last_staged_other_before = _batch_other_rows_sha(vm.last_staged_candidate_residuals, row)
    staged_present_before = vm._staged_candidate_residuals is not None
    last_staged_present_before = vm.last_staged_candidate_residuals is not None
    before = {
        'node_state_nonzero': int(np.count_nonzero(storage.node_state[row])),
        'node_eligibility_nonzero': int(np.count_nonzero(storage.node_eligibility_value[row])),
        'edge_eligibility_nonzero': int(np.count_nonzero(storage.eligibility_value[row])),
        'policy_node_eligibility_nonzero': int(np.count_nonzero(storage.node_policy_eligibility_value[row])),
        'policy_edge_eligibility_nonzero': int(np.count_nonzero(storage.edge_policy_eligibility_value[row])),
        'trace_valid': 0 if vm.trace_storage is None else int(np.count_nonzero(vm.trace_storage.event_valid[row])),
        'thought_event_valid': 0 if vm.thought_event_arena is None else int(np.count_nonzero(vm.thought_event_arena.event_valid[row])),
        'working_set_external': (
            [] if vm.entity_relation_working_set_owner is None
            else [int(x) for x in vm.entity_relation_working_set_owner.entity_id[row, 1:].tolist() if int(x)]
        ),
        'pending': _pending_state(vm),
    }

    # Candidate residual ingress is a complete active-row batch. Preserve the
    # batch and every foreign row byte-exact, but encode the donor row as the
    # existing neutral/absent residual for the new cognition episode.
    vm._staged_candidate_residuals = _neutralize_candidate_row(vm._staged_candidate_residuals, row)
    vm.last_staged_candidate_residuals = _neutralize_candidate_row(vm.last_staged_candidate_residuals, row)

    # Fresh neural/eligibility row through the existing storage lifecycle API,
    # then restore the exact hereditary source and only the two admitted lifetime learned deltas.
    storage.initialize_rows(rows, entity_ids, subject_ids)
    structural_sha = run_panel._install_source_structure(
        sim,
        donor_row=row,
        task=str(unit['task']),
        ordinal=int(unit['source_ordinal']),
        source=source,
    )
    storage.node_learned_bias_delta[row] = learned_node
    storage.edge_learned_forward_gate_delta[row] = learned_edge

    if vm.trace_storage is not None:
        vm.trace_storage.initialize_rows(rows)
    if vm.thought_event_arena is not None:
        vm.thought_event_arena.initialize_rows(rows)
    if vm.entity_relation_working_set_owner is not None:
        vm.entity_relation_working_set_owner.initialize_rows(rows, entity_ids, subject_ids)

    staged_other_after = _batch_other_rows_sha(vm._staged_candidate_residuals, row)
    last_staged_other_after = _batch_other_rows_sha(vm.last_staged_candidate_residuals, row)
    if staged_other_before != staged_other_after or last_staged_other_before != last_staged_other_after:
        raise RuntimeError('fresh transient candidate neutralization changed foreign rows')
    if staged_present_before != (vm._staged_candidate_residuals is not None):
        raise RuntimeError('fresh transient candidate neutralization changed staged batch presence')
    if last_staged_present_before != (vm.last_staged_candidate_residuals is not None):
        raise RuntimeError('fresh transient candidate neutralization changed last-staged batch presence')
    if not _candidate_row_is_neutral(vm._staged_candidate_residuals, row) or not _candidate_row_is_neutral(vm.last_staged_candidate_residuals, row):
        raise RuntimeError('fresh transient candidate residual donor row is not neutral')

    after_world = _entity_state_hash(sim)
    after = {
        'node_state_nonzero': int(np.count_nonzero(storage.node_state[row])),
        'node_eligibility_nonzero': int(np.count_nonzero(storage.node_eligibility_value[row])),
        'edge_eligibility_nonzero': int(np.count_nonzero(storage.eligibility_value[row])),
        'policy_node_eligibility_nonzero': int(np.count_nonzero(storage.node_policy_eligibility_value[row])),
        'policy_edge_eligibility_nonzero': int(np.count_nonzero(storage.edge_policy_eligibility_value[row])),
        'trace_valid': 0 if vm.trace_storage is None else int(np.count_nonzero(vm.trace_storage.event_valid[row])),
        'thought_event_valid': 0 if vm.thought_event_arena is None else int(np.count_nonzero(vm.thought_event_arena.event_valid[row])),
        'working_set_ids': (
            [] if vm.entity_relation_working_set_owner is None
            else [int(x) for x in vm.entity_relation_working_set_owner.entity_id[row].tolist()]
        ),
        'pending': _pending_state(vm),
    }
    if before_world != after_world:
        raise RuntimeError('fresh transient donor reset changed world/body entity state')
    if not np.array_equal(storage.node_learned_bias_delta[row], learned_node):
        raise RuntimeError('node lifetime learned delta changed during fresh transient reset')
    if not np.array_equal(storage.edge_learned_forward_gate_delta[row], learned_edge):
        raise RuntimeError('edge lifetime learned delta changed during fresh transient reset')
    if any((after['node_state_nonzero'], after['node_eligibility_nonzero'], after['edge_eligibility_nonzero'], after['policy_node_eligibility_nonzero'], after['policy_edge_eligibility_nonzero'], after['trace_valid'], after['thought_event_valid'])):
        raise RuntimeError(f'fresh transient row retained episodic neural state: {after}')
    if after['working_set_ids'] != [donor_id, 0, 0, 0, 0]:
        raise RuntimeError(f'fresh transient working set not owner-only: {after["working_set_ids"]}')
    return {
        'world_body_hash_unchanged': True,
        'structural_sha256': structural_sha,
        'learned_node_sha256': hashlib.sha256(learned_node.tobytes()).hexdigest(),
        'learned_edge_sha256': hashlib.sha256(learned_edge.tobytes()).hexdigest(),
        'learned_l1': float(np.sum(np.abs(learned_node), dtype=np.float64) + np.sum(np.abs(learned_edge), dtype=np.float64)),
        'candidate_residual': {
            'staged_present_before': staged_present_before,
            'last_staged_present_before': last_staged_present_before,
            'staged_other_rows_unchanged': staged_other_before == staged_other_after,
            'last_staged_other_rows_unchanged': last_staged_other_before == last_staged_other_after,
            'staged_donor_neutral_after': _candidate_row_is_neutral(vm._staged_candidate_residuals, row),
            'last_staged_donor_neutral_after': _candidate_row_is_neutral(vm.last_staged_candidate_residuals, row),
        },
        'before': before,
        'after': after,
    }


def _run_unit(task: str, ordinal: int, seed: int) -> dict[str, Any]:
    unit = copy.deepcopy(next(u for u in contract.task_units() if u['task'] == task and int(u['source_ordinal']) == ordinal))
    unit['task_seed'] = int(seed)
    unit['readout_keys'] = [f'{seed}_{task}_source{ordinal:03d}_dev_{i:02d}' for i in range(3 if task == 'E' else 12)]
    root = SCRATCH / f'{task}_{ordinal:03d}_{seed}'
    source = np.load(contract.SOURCE_SNAPSHOT, allow_pickle=False)
    original_readout = run_panel._readout
    reset_record: dict[str, Any] = {}

    def hooked_readout(base, output_root, *, unit, phase):
        if phase == 'pre':
            return original_readout(base, output_root, unit=unit, phase=phase)
        if reset_record:
            raise RuntimeError('fresh transient reset executed more than once per unit')
        reset_record.update(_fresh_transient_donor_episode(base, unit, source))
        return original_readout(base, output_root, unit=unit, phase=phase)

    run_panel._readout = hooked_readout
    try:
        raw = run_panel.execute_unit(unit, str(root))
    finally:
        run_panel._readout = original_readout
        source.close()
        shutil.rmtree(root, ignore_errors=True)
    if not reset_record:
        raise RuntimeError('fresh transient post-H128 reset was not reached')
    return {
        'task': task,
        'source_ordinal': ordinal,
        'development_seed': seed,
        'logical_steps': int(raw['logical_task_step_calls']),
        'training_steps': len(raw['training_records']),
        'post_readouts': len(raw['posttraining_readout']),
        'heldout_training_leakage_detected': bool(raw['heldout_training_leakage_detected']),
        'reset': reset_record,
        'raw_learned_post': raw['learned_state_post'],
        'D_classification_performed': False,
    }


def _run_spec(spec: tuple[str, int, int]) -> dict[str, Any]:
    return _run_unit(*spec)


def build() -> dict[str, Any]:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    specs = [
        *[('E', i, E_DEV_SEEDS[i]) for i in range(8)],
        *[('F', i, F_DEV_SEEDS[i]) for i in range(8)],
    ]
    with ProcessPoolExecutor(max_workers=16) as pool:
        units = list(pool.map(_run_spec, specs))
    units.sort(key=lambda x: (x['task'], x['source_ordinal']))
    shutil.rmtree(SCRATCH, ignore_errors=True)
    learned_positive = sum(float(x['reset']['learned_l1']) > 0.0 for x in units)
    learned_positive_E = sum(x['task'] == 'E' and float(x['reset']['learned_l1']) > 0.0 for x in units)
    learned_positive_F = sum(x['task'] == 'F' and float(x['reset']['learned_l1']) > 0.0 for x in units)
    candidate_batch_exercised = sum(
        x['reset']['candidate_residual']['staged_present_before']
        or x['reset']['candidate_residual']['last_staged_present_before']
        for x in units
    )
    before_nonempty = sum(
        bool(x['reset']['before']['trace_valid'] or x['reset']['before']['thought_event_valid'] or x['reset']['before']['working_set_external'] or x['reset']['before']['node_state_nonzero'])
        for x in units
    )
    facts = {
        'development_units16': len(units) == 16,
        'formal_seed_ranges_unused': all(seed not in set(contract.E_TASK_SEEDS + contract.F_TASK_SEEDS) for _, _, seed in specs),
        'all_units_H128_complete': all(x['training_steps'] == 128 for x in units),
        'all_units_full_readout_complete': all(x['post_readouts'] == (2 if x['task'] == 'E' else 8) for x in units),
        'all_units_world_body_unchanged_by_reset': all(x['reset']['world_body_hash_unchanged'] for x in units),
        'all_units_storage_dynamic_zero_after_reset': all(
            not any((x['reset']['after']['node_state_nonzero'], x['reset']['after']['node_eligibility_nonzero'], x['reset']['after']['edge_eligibility_nonzero'], x['reset']['after']['policy_node_eligibility_nonzero'], x['reset']['after']['policy_edge_eligibility_nonzero'])) for x in units
        ),
        'all_units_trace_zero_after_reset': all(x['reset']['after']['trace_valid'] == 0 for x in units),
        'all_units_thought_event_zero_after_reset': all(x['reset']['after']['thought_event_valid'] == 0 for x in units),
        'all_units_working_set_owner_only_after_reset': all(x['reset']['after']['working_set_ids'][1:] == [0, 0, 0, 0] for x in units),
        'all_units_unqualified_pending_cross_tick_empty_before_and_after': all(
            not any(x['reset']['before']['pending'][k] for k in ('carried_recall','staged_emission_carriers','staged_emission_carrier_lifecycle'))
            and not any(x['reset']['after']['pending'][k] for k in ('carried_recall','staged_emission_carriers','staged_emission_carrier_lifecycle'))
            for x in units
        ),
        'candidate_residual_foreign_rows_preserved': all(
            x['reset']['candidate_residual']['staged_other_rows_unchanged']
            and x['reset']['candidate_residual']['last_staged_other_rows_unchanged']
            for x in units
        ),
        'candidate_residual_donor_neutral_after_reset': all(
            x['reset']['candidate_residual']['staged_donor_neutral_after']
            and x['reset']['candidate_residual']['last_staged_donor_neutral_after']
            for x in units
        ),
        'candidate_residual_nonempty_path_exercised': candidate_batch_exercised > 0,
        'all_units_no_heldout_training_leakage': all(not x['heldout_training_leakage_detected'] for x in units),
        'pre_reset_transient_state_actually_present': before_nonempty == 16,
        'learned_positive_supply_present': learned_positive > 0,
        'learned_positive_E_supply_present': learned_positive_E > 0,
        'learned_positive_F_supply_present': learned_positive_F > 0,
        'no_D_classification': not any(x['D_classification_performed'] for x in units),
        'no_shared_runtime_change': True,
        'no_capacity_or_provenance_change': True,
    }
    if not all(facts.values()):
        raise RuntimeError([k for k, ok in facts.items() if not ok])
    unsigned = {
        'schema': 'se-cognition-structured-field-ef-fresh-transient-learned-delta-readout-preflight-v1',
        'status': 'FRESH_TRANSIENT_LIFETIME_LEARNED_DELTA_READOUT_MECHANICALLY_QUALIFIED_REPLACEMENT_PREREG_REVIEW_NEXT',
        'facts': facts,
        'development': {
            'E_seeds': list(E_DEV_SEEDS),
            'F_seeds': list(F_DEV_SEEDS),
            'units': units,
            'simulation_units': 16,
            'logical_steps': sum(x['logical_steps'] for x in units),
            'learned_positive_units': learned_positive,
            'learned_positive_E_units': learned_positive_E,
            'learned_positive_F_units': learned_positive_F,
            'candidate_residual_batch_exercised_units': candidate_batch_exercised,
            'pre_reset_transient_nonempty_units': before_nonempty,
            'formal_H128_steps': 0,
        },
        'reset_contract': {
            'world_body_state': 'byte-exact unchanged across reset',
            'storage_row': 'existing initialize_rows -> exact frozen source structure -> restore node/edge lifetime learned deltas only',
            'trace_row': 'existing initialize_rows',
            'thought_event_row': 'existing initialize_rows',
            'working_set_row': 'existing initialize_rows(owner identity only)',
            'global_pending_cross_tick_owners': 'must already be empty at H128 boundary; preflight fails rather than clearing them',
            'capacity_change': False,
            'production_provenance_suppression': False,
        },
        'claim_boundary': 'Development/mechanical episode-boundary qualification only. It proves the current E/F source family can start heldout readout from fresh transient donor state while retaining exact hereditary structure, world/body state, and existing lifetime learned deltas. It does not classify donor competence or imply transient cognition is globally dispensable.',
        'next': NEXT,
    }
    return {**unsigned, 'canonical_sha256': canonical_sha256(unsigned)}


def main() -> None:
    value = build()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'status': value['status'],
        'facts': f"{sum(value['facts'].values())}/{len(value['facts'])}",
        'units': value['development']['simulation_units'],
        'logical_steps': value['development']['logical_steps'],
        'learned_positive_units': value['development']['learned_positive_units'],
        'canonical_sha256': value['canonical_sha256'],
        'next': value['next'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
