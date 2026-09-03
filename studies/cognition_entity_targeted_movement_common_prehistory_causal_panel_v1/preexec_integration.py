from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import Any, Iterator

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RUNNER = STUDY / 'run_panel.py'
MECHANICAL_SEED = 5290001
SCHEMA = 'subjectevolution-entity-targeted-movement-common-prehistory-full-runner-preexec-v1'
for p in (PROJECT / 'src', STUDY): sys.path.insert(0, str(p))

from se.checkpointing import read_checkpoint_bundle
from se.policy import Action, ParametricPolicy, PolicyDecision
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.action_candidate import SUBJECT_VM_ACTION_CANDIDATE_SCHEMA, SubjectVMActionCandidateBatch


def sha(path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(value: Any) -> str: return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None: raise RuntimeError(f'cannot load {path}')
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module

def _close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def _set_geometry(sim: Simulation) -> tuple[int, int, int, int]:
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if active.size < 2: raise AssertionError('mechanical fixture needs >=2 active entities')
    carrier, target = int(active[0]), int(active[1])
    sim.entities.x[carrier] = np.float32(10.0); sim.entities.y[carrier] = np.float32(10.0)
    sim.entities.x[target] = np.float32(11.0); sim.entities.y[target] = np.float32(10.0)
    sim.entities.energy[carrier] = np.float32(10.0); sim.entities.energy[target] = np.float32(10.0)
    return carrier, target, int(sim.entities.entity_id[carrier]), int(sim.entities.entity_id[target])


@contextmanager
def _fixture(sim: Simulation, *, target_row: int, target_id: int) -> Iterator[None]:
    original_observe = sim.information.observe
    original_potentials = sim_module.subject_vm_action_potentials
    original_decide = sim.policy.decide
    def observe_current_target(**kwargs):
        info = original_observe(**kwargs)
        mask = np.zeros_like(info.partner_mask, dtype=bool); ids = np.zeros_like(info.partner_entity_id, dtype=np.uint64)
        mask[0, 0] = True; ids[0, 0] = np.uint64(target_id)
        return replace(info, partner_mask=mask, partner_entity_id=ids)
    def emit_target_candidate(simulation, active_rows, owner_energy, local_resources, information):
        del owner_energy, local_resources, information
        simulation.subject_vm.last_emitted_action_candidates = SubjectVMActionCandidateBatch(
            schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
            rows=np.asarray([active_rows[0]], dtype=np.int32), action_ids=np.asarray([int(Action.MOVE_SOCIAL)], dtype=np.int16),
            entity_reference_slots=np.asarray([0], dtype=np.int16), argument_coordinates=np.asarray([[-1]], dtype=np.int16),
            cognition_ordinals=np.asarray([1], dtype=np.int32), entity_reference_entity_ids=np.asarray([target_id], dtype=np.uint64),
        )
        return None
    def decide_move_social(**kwargs):
        active_rows = np.asarray(kwargs['active'], dtype=np.int32); n = int(active_rows.size)
        action = np.full(n, int(Action.REST), dtype=np.int16); action[0] = int(Action.MOVE_SOCIAL)
        dx = np.zeros(n, dtype=np.float32); dy = np.zeros(n, dtype=np.float32); dy[0] = np.float32(1.0)
        selected = np.full(n, -1, dtype=np.int32); selected[0] = int(target_row)
        logits = np.zeros((n, len(Action)), dtype=np.float32); mask = np.ones_like(logits, dtype=bool)
        return PolicyDecision(
            action=action, probability=np.ones(n, dtype=np.float32), entropy=np.zeros(n, dtype=np.float32),
            direction_x=dx, direction_y=dy, selected_partner=selected, logits=logits,
            features=np.zeros((n, ParametricPolicy.STRATEGY_FEATURES), dtype=np.float32), action_mask=mask,
            genetic_logits=logits.copy(), knowledge_logits=logits.copy(),
        )
    sim.information.observe = observe_current_target; sim_module.subject_vm_action_potentials = emit_target_candidate; sim.policy.decide = decide_move_social
    try: yield
    finally:
        sim.information.observe = original_observe; sim_module.subject_vm_action_potentials = original_potentials; sim.policy.decide = original_decide


def build_report() -> dict[str, Any]:
    formal = _load('movement_preexec_runner', RUNNER)
    if MECHANICAL_SEED in formal.SEEDS or formal.SEEDS != tuple(range(419101, 419133)):
        raise AssertionError('mechanical/fresh seed identity drift')
    source_ticks = int(formal.EXPOSURE_WINDOW_STEPS + formal.POST_LANDMARK_FOLLOWUP_STEPS + 1)
    cfg = formal.build_config(MECHANICAL_SEED, ticks=source_ticks)
    with tempfile.TemporaryDirectory(prefix='se-movement-preexec-') as td:
        root = Path(td)
        source = Simulation(cfg, root / 'source', backend='cpu'); formal.RC.assert_builtin_resolver(source)
        carrier, target, carrier_id, target_id = _set_geometry(source)
        checkpoint = root / 'tick_start.sechk'; source.save_full_checkpoint(checkpoint)
        with _fixture(source, target_row=target, target_id=target_id):
            with formal.CUT.bearing_expression_cut() as scout_audit: source.step()
        scout_state = copy.deepcopy(source._full_checkpoint_state()); scout_identity = formal._audit_identity(scout_audit)
        if scout_audit.steering_changed_rows != 1: raise AssertionError('mechanical scout lacks exactly one steering change')
        _close(source)

        meta, record = read_checkpoint_bundle(checkpoint); source_cfg = record['config']
        if int(meta['tick']) != 0 or source_cfg != cfg: raise AssertionError('mechanical checkpoint/source config drift')
        final_tick = 1 + int(formal.POST_LANDMARK_FOLLOWUP_STEPS)
        expected = formal.expected_replay_config(source_cfg, final_tick=final_tick)
        t = Simulation.from_checkpoint(checkpoint, root / 'T', backend='cpu', until_tick=final_tick)
        c = Simulation.from_checkpoint(checkpoint, root / 'C', backend='cpu', until_tick=final_tick)
        wrong = Simulation.from_checkpoint(checkpoint, root / 'wrong', backend='cpu', until_tick=final_tick + 1)
        try:
            formal.RC.assert_builtin_resolver(t); formal.RC.assert_builtin_resolver(c); formal.RC.assert_builtin_resolver(wrong)
            if not (t.cfg == c.cfg == expected and wrong.cfg != expected and t.cfg != source_cfg):
                raise AssertionError('expected replay config gate failed')
            semantic_drift = replace(expected, policy=replace(expected.policy, subject_entity_targeted_movement_mediation_schema='disabled'))
            if t.cfg == semantic_drift: raise AssertionError('model semantic drift was not rejected')
            pre = formal.RC.semantic_leaf_exact_report(t._full_checkpoint_state(), c._full_checkpoint_state())
            if pre.get('passed') is not True: raise AssertionError(f'branch prestate drift: {pre}')
            t_before = (float(t.entities.x[carrier]), float(t.entities.y[carrier]), float(t.entities.energy[carrier]))
            c_before = (float(c.entities.x[carrier]), float(c.entities.y[carrier]), float(c.entities.energy[carrier]))
            with _fixture(t, target_row=target, target_id=target_id): t_stats, t_audit, t_two, t_cross = formal._step(t, treatment=True)
            with _fixture(c, target_row=target, target_id=target_id): c_stats, c_audit, c_two, c_cross = formal._step(c, treatment=False)
            if formal._audit_identity(t_audit) != scout_identity or formal._audit_identity(c_audit) != scout_identity:
                raise AssertionError('source/T/C mechanical anchor audit drift')
            if formal._landmark_pairs(t_audit) != ((carrier_id, target_id),) or formal._landmark_pairs(c_audit) != ((carrier_id, target_id),):
                raise AssertionError('mechanical stable target-pair drift')
            scout = formal.RC.semantic_leaf_exact_report(scout_state, c._full_checkpoint_state())
            if scout.get('passed') is not True: raise AssertionError(f'control scout replay drift: {scout}')
            res = formal.RC.semantic_leaf_exact_report(t.last_resolutions, c.last_resolutions)
            intents = formal._intent_non_direction_exact(t.last_intents, c.last_intents)
            if res.get('passed') is not True or intents.get('passed') is not True:
                raise AssertionError('landmark resolution/non-direction intent drift')
            if t_two != c_two or t_cross != c_cross or int(t_stats.births) != int(c_stats.births):
                raise AssertionError('landmark reproduction drift')
            t_row = int(np.flatnonzero(np.asarray(t.last_intents.carrier_index) == carrier)[0]); c_row = int(np.flatnonzero(np.asarray(c.last_intents.carrier_index) == carrier)[0])
            tdirection = [float(t.last_intents.direction_x[t_row]), float(t.last_intents.direction_y[t_row])]
            cdirection = [float(c.last_intents.direction_x[c_row]), float(c.last_intents.direction_y[c_row])]
            tdelta = [float(t.entities.x[carrier]) - t_before[0], float(t.entities.y[carrier]) - t_before[1]]
            cdelta = [float(c.entities.x[carrier]) - c_before[0], float(c.entities.y[carrier]) - c_before[1]]
            if not (np.allclose(tdirection, [1.0, 0.0]) and np.allclose(cdirection, [0.0, 1.0])):
                raise AssertionError('mechanical T/C direction separation failed')
            if not (tdelta[0] > 0 and abs(tdelta[1]) < 1e-6 and cdelta[1] > 0 and abs(cdelta[0]) < 1e-6):
                raise AssertionError('mechanical world displacement separation failed')
            if abs((t_before[2]-float(t.entities.energy[carrier])) - (c_before[2]-float(c.entities.energy[carrier]))) > 1e-6:
                raise AssertionError('mechanical movement energy debit drift')
            unsigned = {
                'schema': SCHEMA, 'status': 'PASS', 'mechanical_seed': MECHANICAL_SEED,
                'mechanical_seed_is_panel_seed': False, 'fresh_seed_family': '419xxx',
                'source_config_ticks': int(source_cfg.run.ticks), 'declared_final_tick': int(final_tick),
                'checkpoint_state_sha256': meta['state_sha256'],
                'same_enabled_config_both_branches': t.cfg == c.cfg,
                'T_equals_expected_replay_config': t.cfg == expected, 'C_equals_expected_replay_config': c.cfg == expected,
                'wrong_horizon_rejected': wrong.cfg != expected, 'model_semantic_drift_rejected': t.cfg != semantic_drift,
                'branch_prestate_semantic_exact': True, 'branch_prestate_semantic_leaf_count': int(pre.get('semantic_leaf_count',0)),
                'source_T_C_anchor_audit_exact': True, 'control_exact_common_scout_replay': True,
                'landmark_resolutions_exact': True, 'landmark_non_direction_intents_exact': True,
                'treatment_direction': tdirection, 'control_direction': cdirection,
                'treatment_world_displacement': tdelta, 'control_world_displacement': cdelta,
                'movement_energy_debit_exact': True,
                'mechanical_simulation_instances': 4, 'mechanical_world_step_calls': 3,
                'fresh_scientific_runs': 0, 'fresh_scientific_panel_steps': 0,
                'future_panel_seed_read': False, 'primary_computed': False, 'scientific_assessment_performed': False,
                'formal_runner_file_sha256': sha(RUNNER),
                'claim_boundary': 'Non-panel mechanical full-runner integration only. It validates formal config/replay/cut/landmark wiring without reading 419xxx natural supply or computing the scientific contact-persistence endpoint.',
            }
            return {**unsigned, 'canonical_sha256': canonical(unsigned)}
        finally:
            _close(t); _close(c); _close(wrong)


def main() -> None:
    report = build_report(); out = STUDY / 'preexec_integration.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'canonical_sha256': report['canonical_sha256'], 'wrong_horizon_rejected': report['wrong_horizon_rejected'], 'control_scout_exact': report['control_exact_common_scout_replay'], 'mechanical_world_steps': report['mechanical_world_step_calls']}))


if __name__ == '__main__': main()
