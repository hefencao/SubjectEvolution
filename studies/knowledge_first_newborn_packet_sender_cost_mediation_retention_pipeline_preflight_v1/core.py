from __future__ import annotations

import contextlib
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

import numpy as np

from se.runtime import signalling
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1 import core as cap_core
from studies.knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1.core import load_source, packet_identity, source_dir

PACKET_BYTES = 64
FOLLOWUP = 24


@dataclass
class FirstRefundState:
    consumed: bool = False

    def select(self, present: np.ndarray, entity_ids: np.ndarray, source_entity_id: int) -> np.ndarray:
        mask = np.zeros(np.asarray(present).shape, dtype=bool)
        if self.consumed:
            return mask
        candidates = np.flatnonzero(np.asarray(present, dtype=bool) & (np.asarray(entity_ids, dtype=np.uint64) == np.uint64(source_entity_id)))
        if candidates.size:
            mask[int(candidates[0])] = True
            self.consumed = True
        return mask


@contextlib.contextmanager
def first_packet_refund_audit(source_entity_id: int, *, refund: bool) -> Iterator[list[dict[str, Any]]]:
    original = signalling._freeze_epistemic_signal_packets
    audit: list[dict[str, Any]] = []
    state = FirstRefundState()

    def wrapped(simulation, *, actors, valid_target, intents, intent_positions, signal_energy):
        actor_rows = np.asarray(actors, dtype=np.int32)
        entity_ids = np.asarray(simulation.entities.entity_id[actor_rows], dtype=np.uint64)
        output = original(
            simulation, actors=actors, valid_target=valid_target, intents=intents,
            intent_positions=intent_positions, signal_energy=signal_energy,
        )
        if output is None:
            return output
        present = np.asarray(output.present, dtype=bool)
        source_present = present & (entity_ids == np.uint64(source_entity_id))
        energy_charged = np.asarray(simulation.entities.energy[actor_rows], dtype=np.float64).copy()
        signal_charged = np.asarray(signal_energy, dtype=np.float64).copy()
        cost = float(simulation.cfg.knowledge.epistemic_packet.send_base_energy_cost) + PACKET_BYTES * float(simulation.cfg.knowledge.epistemic_packet.send_energy_per_byte)
        refund_mask = state.select(present, entity_ids, source_entity_id) if refund else np.zeros(present.shape, dtype=bool)
        refund_total = float(cost * np.count_nonzero(refund_mask))
        if refund_total:
            rows = actor_rows[refund_mask]
            simulation.entities.energy[rows] = (np.asarray(simulation.entities.energy[rows], dtype=np.float64) + cost).astype(np.float32)
            signal_energy[refund_mask] -= cost
            simulation.knowledge.last_epistemic_sender_energy = float(simulation.knowledge.last_epistemic_sender_energy - refund_total)
        if np.any(present):
            audit.append({
                'tick': int(simulation.tick),
                'all_packet_count': int(np.count_nonzero(present)),
                'source_packet_count': int(np.count_nonzero(source_present)),
                'source_packets': [packet_identity(output, int(i), int(entity_ids[i])) for i in np.flatnonzero(source_present)],
                'refund_count': int(np.count_nonzero(refund_mask)),
                'refund_total': refund_total,
                'refund_consumed_after': bool(state.consumed),
                'source_post_charge_energy': [float(energy_charged[i]) for i in np.flatnonzero(entity_ids == np.uint64(source_entity_id))],
                'source_post_refund_energy': [float(simulation.entities.energy[actor_rows[i]]) for i in np.flatnonzero(entity_ids == np.uint64(source_entity_id))],
                'source_signal_energy_post_charge': [float(signal_charged[i]) for i in np.flatnonzero(entity_ids == np.uint64(source_entity_id))],
                'source_signal_energy_post_refund': [float(signal_energy[i]) for i in np.flatnonzero(entity_ids == np.uint64(source_entity_id))],
            })
        return output

    signalling._freeze_epistemic_signal_packets = wrapped
    try:
        yield audit
    finally:
        signalling._freeze_epistemic_signal_packets = original


def run_retention_arm(seed: int, *, refund_first: bool, output_root: Path) -> dict[str, Any]:
    directory, raw = load_source(seed)
    checkpoint = directory / 'world' / 'exposure.sechk'
    source = int(raw['source']['source_entity_id'])
    sim = cap_core.Simulation.from_checkpoint(checkpoint, output_root, backend='cpu')
    driver = cap_core.PhaseDriver.from_snapshot(raw['driver_sidecar'])
    records: list[dict[str, Any]] = []
    policy_values: list[float] = []
    converted_total = income_total = outflow_total = 0.0
    death_relative = death_cause = None
    try:
        with first_packet_refund_audit(source, refund=refund_first) as audit:
            for relative in range(1, FOLLOWUP + 1):
                if relative > 1:
                    driver.stage(sim, seed=int(seed), p=cap_core.f1.Parameters())
                row_before = cap_core.row_for_source(sim, source)
                start_energy = float(sim.entities.energy[row_before]) if row_before is not None else 0.0
                record = cap_core.run_branch_step(sim, source_entity_id=source, treatment=True)
                if record['death'] is not None:
                    end_energy = float(record['death']['final_energy'])
                else:
                    row_after = cap_core.row_for_source(sim, source)
                    end_energy = float(sim.entities.energy[row_after]) if row_after is not None else 0.0
                record['relative_step'] = relative
                record['world_tick_after_step'] = int(sim.tick)
                record['start_energy'] = start_energy
                record['post_step_end_energy'] = end_energy
                record['energy_closure_error'] = float(start_energy + float(record['income']) - float(record['effective_outflow']) - end_energy)
                if record['policy_visible_energy'] is not None:
                    policy_values.append(float(record['policy_visible_energy']))
                converted_total += float(record['converted0']); income_total += float(record['income']); outflow_total += float(record['effective_outflow'])
                if record['death'] is not None and death_relative is None:
                    death_relative = relative; death_cause = int(record['death']['cause'])
                records.append(record)
        row = cap_core.row_for_source(sim, source)
        endpoint_alive = row is not None
        endpoint_energy = float(sim.entities.energy[row]) if row is not None else 0.0
        for item in audit:
            item['relative_step'] = int(item['tick'] - int(raw['exposure_tick']) + 1)
        return {
            'treatment': True, 'followup_steps': FOLLOWUP, 'final_tick': int(sim.tick),
            'source_alive_at_endpoint': bool(endpoint_alive), 'endpoint_energy': endpoint_energy,
            'death_relative_step': death_relative, 'death_cause': death_cause,
            'max_policy_visible_energy': max(policy_values) if policy_values else 0.0,
            'policy_requirement_crossing_any': any(v + cap_core.TOL >= float(sim.cfg.entities.reproduction_threshold) for v in policy_values),
            'policy_visible_tick_count': len(policy_values), 'converted0_total': float(converted_total),
            'tracked_positive_energy_income': float(income_total), 'effective_total_outflow': float(outflow_total),
            'post_step_energy_mean24': float(sum(float(x['post_step_end_energy']) for x in records) / FOLLOWUP),
            'max_energy_closure_error': float(max(abs(float(x['energy_closure_error'])) for x in records)),
            'records': records, 'driver_sidecar_final': driver.snapshot(), 'packet_audit': audit,
        }
    finally:
        cap_core.close_sim(sim)


def legacy_projection(result: dict[str, Any]) -> dict[str, Any]:
    top = {k: v for k, v in result.items() if k not in {'post_step_energy_mean24', 'max_energy_closure_error', 'packet_audit'}}
    top['records'] = [
        {k: v for k, v in row.items() if k not in {'start_energy', 'post_step_end_energy', 'energy_closure_error'}}
        for row in result['records']
    ]
    return top


def summarize_pair(seed: int, root: Path) -> dict[str, Any]:
    directory, raw = load_source(seed)
    t = run_retention_arm(seed, refund_first=False, output_root=root / 'T')
    m1 = run_retention_arm(seed, refund_first=True, output_root=root / 'M1')
    t_source = [a for a in t['packet_audit'] if a['source_packet_count']]
    m_source = [a for a in m1['packet_audit'] if a['source_packet_count']]
    first_identity_exact = None
    if t_source and m_source:
        first_identity_exact = (
            t_source[0]['relative_step'] == m_source[0]['relative_step']
            and t_source[0]['source_packets'] == m_source[0]['source_packets']
            and t_source[0]['source_post_charge_energy'] == m_source[0]['source_post_charge_energy']
        )
    return {
        'seed': seed,
        'frozen_T_exact': legacy_projection(t) == raw['paired']['T'],
        'T_source_packet_count': sum(a['source_packet_count'] for a in t_source),
        'M1_source_packet_count': sum(a['source_packet_count'] for a in m_source),
        'M1_refund_count': sum(a['refund_count'] for a in m_source),
        'M1_refund_total': float(sum(a['refund_total'] for a in m_source)),
        'first_source_packet_identity_exact': first_identity_exact,
        'T_max_closure_error': t['max_energy_closure_error'], 'M1_max_closure_error': m1['max_energy_closure_error'],
        'T_post_step_mean24': t['post_step_energy_mean24'], 'M1_post_step_mean24': m1['post_step_energy_mean24'],
        'M1_minus_T_post_step_mean24': float(m1['post_step_energy_mean24'] - t['post_step_energy_mean24']),
        'T_endpoint_energy': t['endpoint_energy'], 'M1_endpoint_energy': m1['endpoint_energy'],
        'T_death_relative_step': t['death_relative_step'], 'M1_death_relative_step': m1['death_relative_step'],
        'T_last_post_step_energy': float(t['records'][-1]['post_step_end_energy']),
        'M1_last_post_step_energy': float(m1['records'][-1]['post_step_end_energy']),
    }


def one_shot_state_machine_probe() -> dict[str, Any]:
    state = FirstRefundState()
    present = np.asarray([True, True], dtype=bool)
    ids = np.asarray([65, 99], dtype=np.uint64)
    first = state.select(present, ids, 65).tolist()
    second = state.select(present, ids, 65).tolist()
    third = state.select(np.asarray([False, True]), np.asarray([65, 99], dtype=np.uint64), 65).tolist()
    return {'first_call': first, 'second_call': second, 'later_non_source_call': third, 'consumed': state.consumed}
