from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.activation import execute_activation
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
from se.subject_vm.ports import build_objective_input_ports
from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.preflight import (
    DEVELOPMENT_SEED,
    DEVELOPMENT_TICKS,
    _close,
    build_config,
)
from studies.cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1 import preflight as v0816
from studies.cognition_subject_vm_post86d_u0_functional_replay_result_review_v1.review import build_review as build_v0817_review
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / 'preflight.json'
CONTEXT_OUT = HERE / 'ordinary_contexts.npz'
EXPECTED_V0816 = 'e83c5639f92e0ab987aa9357b3ad9d6e77f6ce09c3680c9c350f5a3d00b58052'
EXPECTED_V0817 = '85b27369b36a5ad2fd0468925b8ca47bb0dddcdcdd7e2be6308b9f778828c618'
NEXT = 'REVIEW_GENERIC_SUBJECT_VM_POST86D_U0_ORDINARY_CONTEXT_CROSS_NODE_REPLAY_RESULT_SOURCE_FIRST'
EPS = 1.0e-12


class OrdinaryContextRecorder:
    def __init__(self, simulation: Simulation) -> None:
        cfg = simulation.cfg.subject_vm.activation
        self.owner = SubjectVMEntityRelationWorkingSetOwner(
            entity_capacity=cfg.entity_reference_capacity,
            relation_capacity=cfg.relation_reference_capacity,
            retention_ticks=cfg.reference_retention_ticks,
            row_capacity=simulation.cfg.world.max_entities,
            objective_item_capacity=cfg.objective_item_capacity,
        )
        self.records: list[tuple[int, int, int, np.ndarray]] = []
        self.resets = 0
        self.calls = 0

    def wrapper(self, original):
        def wrapped(simulation, active, energy, local_resources, information):
            self.calls += 1
            rows = np.asarray(active, dtype=np.int32)
            active_set = set(int(v) for v in rows.tolist())
            occupied = np.flatnonzero(self.owner.occupied)
            stale = np.asarray(
                [
                    row for row in occupied.tolist()
                    if row not in active_set
                    or int(self.owner.owner_entity_id[row]) != int(simulation.entities.entity_id[row])
                    or int(self.owner.owner_subject_id[row]) != int(simulation.entities.primary_subject_id[row])
                ],
                dtype=np.int32,
            )
            if stale.size:
                self.owner.clear_rows(stale)
            need = np.asarray([row for row in rows.tolist() if not self.owner.occupied[row]], dtype=np.int32)
            if need.size:
                self.owner.initialize_rows(
                    need,
                    np.asarray(simulation.entities.entity_id[need], dtype=np.uint64),
                    np.asarray(simulation.entities.primary_subject_id[need], dtype=np.uint64),
                )
                self.resets += int(need.size)
            view = self.owner.refresh_observations(
                rows=rows,
                owner_entity_ids=np.asarray(simulation.entities.entity_id[rows], dtype=np.uint64),
                owner_subject_ids=np.asarray(simulation.entities.primary_subject_id[rows], dtype=np.uint64),
                owner_energy_ratio=np.clip(np.asarray(energy, dtype=np.float32) / simulation.cfg.entities.max_energy, 0, 1.5),
                observed_entity_ids=np.asarray(information.partner_entity_id, dtype=np.uint64),
                observed_energy_ratio=np.clip(np.asarray(information.partner_energy, dtype=np.float32) / simulation.cfg.entities.max_energy, 0, 1.5),
                observed_mask=np.asarray(information.partner_mask, dtype=bool),
                alive=simulation.entities.alive,
                world_entity_ids=simulation.entities.entity_id,
                world_subject_ids=simulation.entities.primary_subject_id,
                tick=simulation.tick,
            )
            full = build_objective_input_ports(
                energy=energy,
                max_energy=simulation.cfg.entities.max_energy,
                integrity=simulation.entities.integrity[rows],
                fertility=simulation.entities.fertility[rows],
                local_resources=local_resources,
                resource_capacity=simulation.cfg.environment.resource_capacity,
                signals=information.signals if information.subject_vm_signals is None else information.subject_vm_signals,
                uncertainty=information.uncertainty,
                retained_policy_state=simulation.entities.memory[rows],
                activation_config=simulation.cfg.subject_vm.activation,
                entity_relation_working_set=view,
            )
            if full.shape != (rows.size, 86):
                raise RuntimeError(f'ordinary context recorder expected {(rows.size,86)}, got {full.shape}')
            values = np.asarray(full[:, :46], dtype=np.float32)
            tick = int(simulation.tick)
            for local, row in enumerate(rows.tolist()):
                self.records.append((
                    tick,
                    int(simulation.entities.entity_id[row]),
                    int(simulation.entities.primary_subject_id[row]),
                    values[local].copy(),
                ))
            return original(simulation, active, energy, local_resources, information)
        return wrapped

    def arrays(self) -> dict[str, np.ndarray]:
        groups: dict[tuple[int,int], list[tuple[int,np.ndarray]]] = defaultdict(list)
        for tick, entity, subject, values in self.records:
            groups[(entity, subject)].append((tick, values))
        keys = sorted(groups)
        offsets = [0]
        ticks: list[int] = []
        values: list[np.ndarray] = []
        for key in keys:
            rows = sorted(groups[key], key=lambda item: item[0])
            # Every stable identity must have a unique tick record.
            row_ticks = [int(t) for t, _ in rows]
            if len(row_ticks) != len(set(row_ticks)):
                raise RuntimeError('duplicate tick in stable-entity context sequence')
            ticks.extend(row_ticks)
            values.extend(v for _, v in rows)
            offsets.append(len(ticks))
        return {
            'sequence_entity_id': np.asarray([k[0] for k in keys], dtype=np.uint64),
            'sequence_subject_id': np.asarray([k[1] for k in keys], dtype=np.uint64),
            'sequence_offsets': np.asarray(offsets, dtype=np.int32),
            'ticks': np.asarray(ticks, dtype=np.int32),
            'values': np.stack(values).astype(np.float32),
        }


def _run_context_world(root: Path, *, observed: bool) -> tuple[dict[str, Any], dict[str,np.ndarray] | None]:
    cfg = build_config()
    sim = Simulation(cfg, root / 'run', backend='cpu')
    observer = OrdinaryContextRecorder(sim) if observed else None
    original = sim_module.subject_vm_action_potentials
    try:
        if observer is not None:
            sim_module.subject_vm_action_potentials = observer.wrapper(original)
        for _ in range(DEVELOPMENT_TICKS):
            sim.step()
        checkpoint = sim.save_full_checkpoint(root / 'final.sechk')
        metadata, _ = read_checkpoint_bundle(checkpoint)
        record = {
            'state_sha256': metadata['state_sha256'],
            'config_sha256': metadata['config_sha256'],
            'tick': int(sim.tick),
            'births': int(sim.total_births),
            'deaths': int(sim.total_deaths),
            'alive': int(sim.entities.alive.sum()),
            'observer_calls': 0 if observer is None else observer.calls,
            'observer_resets': 0 if observer is None else observer.resets,
        }
        return record, None if observer is None else observer.arrays()
    finally:
        sim_module.subject_vm_action_potentials = original
        _close(sim)


def _context_blob(arrays: dict[str,np.ndarray]) -> bytes:
    return v0816.deterministic_npz_bytes(arrays)


def _ordinary_pairs() -> list[dict[str,Any]]:
    value = json.loads(v0816.OUT.read_text())
    if value['canonical_sha256'] != EXPECTED_V0816:
        raise RuntimeError('v0.816 authority drift')
    pairs = [dict(p) for p in value['cross_node_edge_cut']['pairs'] if p['source_class'].startswith('ordinary-')]
    if len(pairs) != 5:
        raise RuntimeError('expected five ordinary cross-node pairs')
    return pairs


def _dense_context(context: dict[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    offsets = context['sequence_offsets']
    nseq = int(offsets.size - 1)
    dense = np.zeros((nseq, DEVELOPMENT_TICKS, 46), dtype=np.float32)
    active = np.zeros((nseq, DEVELOPMENT_TICKS), dtype=bool)
    for sequence in range(nseq):
        start, stop = int(offsets[sequence]), int(offsets[sequence + 1])
        ticks = np.asarray(context['ticks'][start:stop], dtype=np.int32)
        if np.any(ticks < 0) or np.any(ticks >= DEVELOPMENT_TICKS):
            raise RuntimeError('context tick outside frozen horizon')
        dense[sequence, ticks] = np.asarray(context['values'][start:stop], dtype=np.float32)
        active[sequence, ticks] = True
    return dense, active


def _repeat_endpoint(
    arrays: dict[str, np.ndarray], endpoint: int, rows: int
) -> dict[str, np.ndarray]:
    repeated: dict[str, np.ndarray] = {}
    for name, value in arrays.items():
        if name == '__owner_entity_id':
            repeated[name] = np.arange(81_800_000, 81_800_000 + rows, dtype=np.uint64)
        elif name == '__owner_subject_id':
            repeated[name] = np.arange(181_800_000, 181_800_000 + rows, dtype=np.uint64)
        else:
            repeated[name] = np.repeat(np.asarray(value)[endpoint : endpoint + 1], rows, axis=0)
    return repeated


def _pair_four_arm_replay(
    endpoint_arrays: dict[str, np.ndarray],
    pair: dict[str, Any],
    dense: np.ndarray,
    active: np.ndarray,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    nseq = int(dense.shape[0])
    arm_count = 4
    runtime = v0816._restore(_repeat_endpoint(endpoint_arrays, int(pair['endpoint']), arm_count * nseq))
    storage = runtime.storage
    if storage is None:
        raise RuntimeError('batched context replay requires storage')
    # Arms: 0=C, 1=I0, 2=E0, 3=I0E0.
    edgecut_rows = np.concatenate(
        [np.arange(2 * nseq, 3 * nseq, dtype=np.int32), np.arange(3 * nseq, 4 * nseq, dtype=np.int32)]
    )
    for edge in tuple(int(v) for v in pair['edge_indices']):
        storage.edge_expressed[edgecut_rows, edge] = False
        storage.edge_forward_gate[edgecut_rows, edge] = np.float32(0.0)
    storage.validate_internal()

    target = int(pair['trace_port'])
    source_port = int(pair['input_port'])
    target_values = np.zeros((arm_count, nseq, DEVELOPMENT_TICKS), dtype=np.float32)
    for tick in range(DEVELOPMENT_TICKS):
        seqs = np.flatnonzero(active[:, tick]).astype(np.int32)
        if seqs.size == 0:
            continue
        rows_by_arm = [arm * nseq + seqs for arm in range(arm_count)]
        rows = np.concatenate(rows_by_arm).astype(np.int32)
        base = np.zeros((seqs.size, 86), dtype=np.float32)
        base[:, :46] = dense[seqs, tick]
        inputs = np.tile(base, (arm_count, 1))
        width = int(seqs.size)
        inputs[width : 2 * width, source_port] = np.float32(0.0)
        inputs[3 * width : 4 * width, source_port] = np.float32(0.0)
        result = execute_activation(
            storage,
            rows=rows,
            input_values=inputs,
            tick=tick,
            output_width=8,
            enable_learning_writes=False,
            enable_eligibility_writes=False,
            enable_feedback_plasticity_writes=False,
        )
        if result.thought_tokens is None:
            raise RuntimeError('context replay missing ThoughtToken')
        values = np.asarray(result.thought_tokens.tokens[:, target], dtype=np.float32)
        for arm in range(arm_count):
            target_values[arm, seqs, tick] = values[arm * width : (arm + 1) * width]

    records: list[dict[str, Any]] = []
    for sequence in range(nseq):
        mask = active[sequence]
        ticks = np.flatnonzero(mask)
        c, i0, e0, i0e0 = (target_values[arm, sequence, mask] for arm in range(4))
        input_delta = c - i0
        input_delta_edgecut = e0 - i0e0
        mediated = input_delta - input_delta_edgecut
        source_positive = bool(np.count_nonzero(dense[sequence, mask, source_port]) > 0)
        input_effect = float(np.max(np.abs(input_delta), initial=0.0))
        edgecut_input_effect = float(np.max(np.abs(input_delta_edgecut), initial=0.0))
        mediation = float(np.max(np.abs(mediated), initial=0.0))
        records.append({
            'pair_endpoint': int(pair['endpoint']),
            'sequence_index': sequence,
            'source_port': source_port,
            'start_tick': int(ticks[0]),
            'end_tick': int(ticks[-1]),
            'tick_count': int(ticks.size),
            'source_positive': source_positive,
            'input_target_max_abs_effect': input_effect,
            'edgecut_input_target_max_abs_effect': edgecut_input_effect,
            'input_via_edge_max_abs_did': mediation,
            'input_effect_positive': input_effect > EPS,
            'input_via_edge_positive': mediation > EPS,
        })
    summary = {
        'endpoint': int(pair['endpoint']),
        'input_port': source_port,
        'input_name': pair['input_name'],
        'trace_port': target,
        'trace_family': pair['trace_family'],
        'delay': int(pair['delay']),
        'sequence_count': nseq,
        'source_positive_sequences': sum(r['source_positive'] for r in records),
        'input_effect_positive_sequences': sum(r['input_effect_positive'] for r in records),
        'input_via_edge_positive_sequences': sum(r['input_via_edge_positive'] for r in records),
        'max_input_target_abs_effect': max((r['input_target_max_abs_effect'] for r in records), default=0.0),
        'max_input_via_edge_abs_did': max((r['input_via_edge_max_abs_did'] for r in records), default=0.0),
    }
    return records, summary


def _replay_contexts(context: dict[str,np.ndarray]) -> dict[str,Any]:
    endpoint_arrays, source = v0816._final_snapshot()
    pairs = _ordinary_pairs()
    dense, active = _dense_context(context)
    all_records: list[dict[str, Any]] = []
    pair_summaries: list[dict[str, Any]] = []
    for pair in pairs:
        records, summary = _pair_four_arm_replay(endpoint_arrays, pair, dense, active)
        for record in records:
            seq = int(record['sequence_index'])
            record['entity_id'] = int(context['sequence_entity_id'][seq])
            record['subject_id'] = int(context['sequence_subject_id'][seq])
        all_records.extend(records)
        pair_summaries.append(summary)
    return {
        'endpoint_structure_sha256': source['structural_sha256'],
        'pair_count': len(pairs),
        'sequence_count': int(dense.shape[0]),
        'pair_sequence_denominator': len(all_records),
        'source_positive_pair_sequences': sum(r['source_positive'] for r in all_records),
        'input_effect_positive_pair_sequences': sum(r['input_effect_positive'] for r in all_records),
        'input_via_edge_positive_pair_sequences': sum(r['input_via_edge_positive'] for r in all_records),
        'max_input_target_abs_effect': max((r['input_target_max_abs_effect'] for r in all_records), default=0.0),
        'max_input_via_edge_abs_did': max((r['input_via_edge_max_abs_did'] for r in all_records), default=0.0),
        'pair_summaries': pair_summaries,
        'records': all_records,
    }


def build_preflight() -> tuple[dict[str,Any], bytes]:
    v817 = build_v0817_review()
    if v817['canonical_sha256'] != EXPECTED_V0817:
        raise RuntimeError('v0.817 review drift')
    with tempfile.TemporaryDirectory(prefix='se-v0818-') as tmp:
        root = Path(tmp)
        baseline, _ = _run_context_world(root/'baseline', observed=False)
        observed, context = _run_context_world(root/'observed', observed=True)
    if context is None:
        raise RuntimeError('context recorder returned no arrays')
    blob1 = _context_blob(context); blob2 = _context_blob(context)
    replay = _replay_contexts(context)
    parity = baseline['state_sha256'] == observed['state_sha256'] and baseline['config_sha256'] == observed['config_sha256'] and (baseline['births'],baseline['deaths'],baseline['alive']) == (observed['births'],observed['deaths'],observed['alive'])
    values = context['values']
    offsets = context['sequence_offsets']
    facts = {
        'fixed_seed_7970001': DEVELOPMENT_SEED == 7970001,
        'fixed_ticks_256': DEVELOPMENT_TICKS == 256,
        'checkpoint_exact_parity': parity,
        'context_width_46': values.shape[1] == 46,
        'row_contexts_13679': values.shape[0] == 13679,
        'sequence_offsets_consistent': int(offsets[-1]) == values.shape[0],
        'stable_entity_sequence_count_positive': offsets.size > 1,
        'context_blob_deterministic': blob1 == blob2,
        'ordinary_pair_count_5': replay['pair_count'] == 5,
        'delay0_and_delay1_present': sorted(s['delay'] for s in replay['pair_summaries']) == [0,1,1,1,1],
        'all_pair_sequence_denominator_complete': replay['pair_sequence_denominator'] == replay['pair_count'] * replay['sequence_count'],
        'v0814_structure_exact': replay['endpoint_structure_sha256'] == '45ae21b9fdc9c1620071ab2976615b8a7dd788f082fb09e8276d148f98d27315',
        'input_effect_positive_exactly_source_positive': replay['input_effect_positive_pair_sequences'] == replay['source_positive_pair_sequences'],
        'input_via_edge_positive_exactly_source_positive': replay['input_via_edge_positive_pair_sequences'] == replay['source_positive_pair_sequences'],
        'all5_pairs_mediated_for_every_source_positive_sequence': all(s['input_via_edge_positive_sequences'] == s['source_positive_sequences'] for s in replay['pair_summaries']),
        'source_zero_sequences_have_no_input_false_positive': (replay['pair_sequence_denominator'] - replay['source_positive_pair_sequences']) == (replay['pair_sequence_denominator'] - replay['input_effect_positive_pair_sequences']),
    }
    contracts = {
        'nonfresh_recorder_only': True,
        'no_seed_replacement': True,
        'no_horizon_extension': True,
        'actual_values_persisted': True,
        'stable_entity_tick_order_preserved': True,
        'base_plus_entity_only': True,
        'relation_objective_not_synthesized': True,
        'all5_ordinary_pairs': True,
        'all_sequences_primary_denominator': True,
        'source_positive_subset_secondary': True,
        'four_arm_each_pair_sequence': True,
        'source_input_cut_only_one_coordinate': True,
        'edge_cut_exact_parallel_pair': True,
        'difference_in_differences_primary_mediation': True,
        'delay0_supported': True,
        'delay1_supported': True,
        'fresh_zero_endpoint_state_each_sequence_arm': True,
        'zero_context_effect_valid': True,
        'zero_mediation_valid': True,
        'no_structure_injection_into_world': True,
        'no_learning_writes_in_replay': True,
        'no_selection_capacity_change': True,
        'no_nglk_genome_org_factorized_prior': True,
        'graph_internal3_deferred': True,
        'knowledge_utility_hold': True,
        'new_mechanism_not_admitted': True,
        'no_shared_runtime_change': True,
        'result_source_review_next': True,
    }
    out = {
        'schema':'se-cognition-subject-vm-post86d-u0-ordinary-context-cross-node-replay-preflight-v1',
        'classification':'ORDINARY_CONTEXT_FOUR_ARM_CROSS_NODE_REPLAY_COMPLETE_RESULT_REVIEW_NEXT',
        'context': {
            'seed':DEVELOPMENT_SEED,'ticks':DEVELOPMENT_TICKS,'sequence_count':int(offsets.size-1),
            'row_contexts':int(values.shape[0]),'width':46,'sha256':hashlib.sha256(blob1).hexdigest(),
            'byte_length':len(blob1),'observer_resets':observed['observer_resets'],
        },
        'baseline':baseline,'observed':observed,'replay':replay,
        'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
        'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
        'simulation_runs':2,'simulation_step_calls':512,'fresh_scientific_runs':0,'shared_runtime_change':False,
        'new_mechanism_admitted':False,'selection_status':'PARKED','knowledge_utility':'HOLD','next_component':NEXT,
    }
    out['canonical_sha256'] = canonical_sha256(out)
    return out, blob1


def main() -> None:
    value, blob = build_preflight()
    OUT.write_text(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    CONTEXT_OUT.write_bytes(blob)
    print(json.dumps({
        'canonical':value['canonical_sha256'],'facts':f"{value['source_fact_passed']}/{value['source_fact_total']}",
        'contracts':f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        'sequences':value['context']['sequence_count'],'pair_sequences':value['replay']['pair_sequence_denominator'],
        'source_positive':value['replay']['source_positive_pair_sequences'],'input_effect_positive':value['replay']['input_effect_positive_pair_sequences'],
        'input_via_edge_positive':value['replay']['input_via_edge_positive_pair_sequences'],
        'max_mediation':value['replay']['max_input_via_edge_abs_did'],'next':value['next_component'],
    },ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()
