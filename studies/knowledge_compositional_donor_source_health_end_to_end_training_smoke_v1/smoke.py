from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

import se.subject_vm.runtime as subject_vm_runtime_module
from se.policy import Action, ParametricPolicy
from se.runtime.sim import Simulation
from se.differentiation.physiology import PHYSIOLOGY_GENE_COUNT
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import (
    CUES,
    TRAINING_CUE_ORDER_BY_SLOT,
    classify_d,
    consistent_hidden_hypotheses,
)
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import (
    compose_v11_u0_config,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "smoke.json"
SCHEMA = "se-knowledge-compositional-donor-source-health-end-to-end-training-smoke-v1"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_END_TO_END_SMOKE_RESULT_SOURCE_FIRST"

DEV_SEED = 830001
BIRTH_SEARCH_TICKS = 128
TRAINING_TICKS = 32
INITIAL_ENTITIES = 64
MAX_ENTITIES = 128
STORE = 0.29
E_HIDDEN_X = 1
F_FIXED_X = 2
F_HIDDEN_Y = 3
Y_CUE = CUES[F_HIDDEN_Y]
F_Z_CUES = tuple(cue for i, cue in enumerate(CUES) if i != F_HIDDEN_Y)
EPS = 1.0e-8


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def _cfg():
    base = compose_v11_u0_config()
    return replace(
        base,
        world=replace(base.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES),
        run=replace(
            base.run,
            seed=DEV_SEED,
            ticks=BIRTH_SEARCH_TICKS + TRAINING_TICKS + 64,
            metrics_period=BIRTH_SEARCH_TICKS + TRAINING_TICKS + 65,
            checkpoint_period=BIRTH_SEARCH_TICKS + TRAINING_TICKS + 65,
        ),
    )


def _world_row(sim: Simulation, entity_id: int) -> int:
    matches = np.flatnonzero(
        np.asarray(sim.entities.alive, dtype=bool)
        & (np.asarray(sim.entities.entity_id, dtype=np.uint64) == np.uint64(entity_id))
    ).astype(np.int32)
    if matches.size != 1:
        raise RuntimeError(f"entity {entity_id} is not uniquely live")
    return int(matches[0])


def _storage_row(sim: Simulation, entity_id: int) -> int:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("smoke requires SubjectVM storage")
    matches = np.flatnonzero(
        np.asarray(storage.occupied, dtype=bool)
        & (np.asarray(storage.owner_entity_id, dtype=np.uint64) == np.uint64(entity_id))
    ).astype(np.int32)
    if matches.size != 1:
        raise RuntimeError(f"entity {entity_id} has no unique SubjectVM storage row")
    return int(matches[0])


def _learned_state(sim: Simulation, entity_id: int) -> dict[str, Any]:
    row = _storage_row(sim, entity_id)
    storage = sim.subject_vm.storage
    assert storage is not None
    node = np.asarray(storage.node_learned_bias_delta[row], dtype=np.float32)
    edge = np.asarray(storage.edge_learned_forward_gate_delta[row], dtype=np.float32)
    digest = hashlib.sha256(node.tobytes(order="C") + edge.tobytes(order="C")).hexdigest()
    return {
        "storage_row": row,
        "sha256": digest,
        "l1": float(np.sum(np.abs(node), dtype=np.float64) + np.sum(np.abs(edge), dtype=np.float64)),
        "node_nonzero": int(np.count_nonzero(node)),
        "edge_nonzero": int(np.count_nonzero(edge)),
    }


def _graph_state(sim: Simulation, entity_id: int) -> dict[str, Any]:
    row = _storage_row(sim, entity_id)
    s = sim.subject_vm.storage
    assert s is not None
    return {
        "expressed_nodes": int(np.count_nonzero(s.node_expressed[row])),
        "expressed_edges": int(np.count_nonzero(s.edge_expressed[row])),
        "input_nodes": int(np.count_nonzero(s.node_expressed[row] & (s.node_input_port[row] >= 0))),
        "output_nodes": int(np.count_nonzero(s.node_expressed[row] & (s.node_output_port[row] >= 0))),
        "trace_nodes": int(np.count_nonzero(s.node_expressed[row] & (s.node_trace_port[row] >= 0))),
    }


def _first_two_natural_newborns(sim: Simulation) -> tuple[list[dict[str, int]], set[int]]:
    initial = {
        int(v) for v in np.asarray(sim.entities.entity_id[sim.entities.alive], dtype=np.uint64).tolist() if int(v)
    }
    seen: set[int] = set()
    births: list[dict[str, int]] = []
    for _ in range(BIRTH_SEARCH_TICKS):
        sim.step()
        live = {
            int(v) for v in np.asarray(sim.entities.entity_id[sim.entities.alive], dtype=np.uint64).tolist() if int(v)
        }
        for entity_id in sorted(live - initial - seen):
            seen.add(entity_id)
            births.append({"tick": int(sim.tick), "entity_id": entity_id})
        if len(births) >= 2:
            break
    return births[:2], initial


def _select_targets(sim: Simulation, donor_ids: tuple[int, int]) -> dict[str, list[int]]:
    live = sorted(
        int(v) for v in np.asarray(sim.entities.entity_id[sim.entities.alive], dtype=np.uint64).tolist()
        if int(v) and int(v) not in donor_ids
    )
    if len(live) < 10:
        raise RuntimeError("smoke requires ten deterministic live target identities")
    chosen = live[:10]
    return {
        "E_training": [chosen[0]],
        "E_heldout": [chosen[1]],
        "F_training": chosen[2:6],
        "F_heldout": chosen[6:10],
    }


def _set_cell(sim: Simulation, row: int, cx: int, cy: int) -> None:
    cw = float(sim.cfg.world.width) / int(sim.cfg.world.grid_x)
    ch = float(sim.cfg.world.height) / int(sim.cfg.world.grid_y)
    sim.entities.x[row] = np.float32((cx + 0.5) * cw)
    sim.entities.y[row] = np.float32((cy + 0.5) * ch)


def _storage_start(sim: Simulation) -> int:
    return ParametricPolicy.physiology_gene_start(sim.cfg) + PHYSIOLOGY_GENE_COUNT


def _neutralize_storage_loci(sim: Simulation, rows: list[int]) -> None:
    start = _storage_start(sim)
    sim.entities.genotype[np.asarray(rows, dtype=np.int32), start : start + 4] = np.float32(0.0)


def _low_capacity(sim: Simulation, row: int, channel: int) -> None:
    start = _storage_start(sim)
    sim.entities.genotype[row, start : start + 4] = np.float32(1.0)
    sim.entities.genotype[row, start + int(channel)] = np.float32(-1.0)


def _protect(sim: Simulation, entity_ids: list[int], *, energy_ratio: float = 0.7) -> None:
    max_energy = float(sim.cfg.entities.max_energy)
    for entity_id in entity_ids:
        row = _world_row(sim, entity_id)
        sim.entities.energy[row] = np.float32(energy_ratio * max_energy)
        sim.entities.integrity[row] = np.float32(1.0)
        sim.entities.fertility[row] = np.float32(0.0)


def _move_nonfocal_far(sim: Simulation, focal_ids: set[int]) -> None:
    for row in np.flatnonzero(sim.entities.alive).astype(np.int32).tolist():
        entity_id = int(sim.entities.entity_id[row])
        if entity_id not in focal_ids:
            _set_cell(sim, row, 29, 29)


def _apply_training_fixture(
    sim: Simulation,
    *,
    e_donor: int,
    f_donor: int,
    targets: dict[str, list[int]],
    episode: int,
) -> dict[str, Any]:
    focal = {e_donor, f_donor, *targets["E_training"], *targets["E_heldout"], *targets["F_training"], *targets["F_heldout"]}
    _move_nonfocal_far(sim, focal)
    # E and F groups are physically separated; heldout identities stay protected far away.
    e_row = _world_row(sim, e_donor); _set_cell(sim, e_row, 5, 5)
    et_row = _world_row(sim, targets["E_training"][0]); _set_cell(sim, et_row, 4, 4)
    f_row = _world_row(sim, f_donor); _set_cell(sim, f_row, 20, 20)
    f_cells = ((19, 19), (20, 19), (21, 19), (19, 20))
    f_rows = [_world_row(sim, x) for x in targets["F_training"]]
    for row, (cx, cy) in zip(f_rows, f_cells, strict=True): _set_cell(sim, row, cx, cy)
    # Heldout rows stay remote and alive during training.
    for entity_id in targets["E_heldout"] + targets["F_heldout"]:
        _set_cell(sim, _world_row(sim, entity_id), 27, 27)
    all_target_ids = targets["E_training"] + targets["E_heldout"] + targets["F_training"] + targets["F_heldout"]
    _protect(sim, [e_donor, f_donor], energy_ratio=0.9)
    _protect(sim, all_target_ids, energy_ratio=0.7)
    controlled_rows = [_world_row(sim, x) for x in all_target_ids]
    _neutralize_storage_loci(sim, controlled_rows)
    # E: one target, hidden raw coordinate X.
    _low_capacity(sim, et_row, E_HIDDEN_X)
    sim.entities.resource_store[et_row] = np.float32(STORE)
    sim.entities.resource_store[e_row] = np.float32(0.0)
    sim.entities.energy[et_row] = np.float32(0.5 * float(sim.cfg.entities.max_energy))
    # F: four persistent targets; cue assignment rotates, hidden capacity follows cue Y.
    cue_order = TRAINING_CUE_ORDER_BY_SLOT[int(episode) % len(TRAINING_CUE_ORDER_BY_SLOT)]
    for slot, (row, cue_index) in enumerate(zip(f_rows, cue_order, strict=True)):
        sim.entities.resource_store[row] = np.float32(STORE)
        sim.entities.energy[row] = np.float32(CUES[int(cue_index)] * float(sim.cfg.entities.max_energy))
        if int(cue_index) == F_HIDDEN_Y:
            _low_capacity(sim, row, F_FIXED_X)
    sim.entities.resource_store[f_row] = np.float32(0.0)
    # Heldout stores are neutral and harmless while training.
    for entity_id in targets["E_heldout"] + targets["F_heldout"]:
        sim.entities.resource_store[_world_row(sim, entity_id)] = np.float32(0.0)
    return {"F_cue_order_by_slot": list(map(int, cue_order))}


def _extract_donor_intent(sim: Simulation, donor_id: int) -> dict[str, Any]:
    intents, resolutions = sim.last_intents, sim.last_resolutions
    if intents is None or resolutions is None:
        return {"present": False}
    positions = np.flatnonzero(np.asarray(intents.carrier_id, dtype=np.uint64) == np.uint64(donor_id)).astype(np.int32)
    if positions.size != 1:
        return {"present": False}
    i = int(positions[0])
    candidate_route = False if intents.candidate_route is None else bool(np.asarray(intents.candidate_route, dtype=bool)[i])
    target_entity_id = 0 if intents.target_entity_id is None else int(np.asarray(intents.target_entity_id, dtype=np.uint64)[i])
    coords = [] if intents.argument_coordinates is None else [int(x) for x in np.asarray(intents.argument_coordinates)[i].tolist()]
    vals = [] if intents.argument_values is None else [float(x) for x in np.asarray(intents.argument_values)[i].tolist()]
    internal = np.asarray(resolutions.internal_resource_delta[i], dtype=np.float64)
    return {
        "present": True,
        "action": int(np.asarray(intents.action, dtype=np.int16)[i]),
        "candidate_route": candidate_route,
        "target_entity_id": target_entity_id,
        "argument_coordinates": coords,
        "argument_values": vals,
        "success": bool(np.asarray(resolutions.success, dtype=bool)[i]),
        "failure_reason": int(np.asarray(resolutions.failure_reason)[i]),
        "resource_delta": np.asarray(resolutions.resource_delta[i], dtype=np.float64).tolist(),
        "internal_resource_delta": internal.tolist(),
        "internal_positive_total": float(np.sum(np.maximum(internal, 0.0))),
        "energy_cost": float(np.asarray(resolutions.energy_cost, dtype=np.float64)[i]),
    }


def _candidate_for_donor(sim: Simulation, donor_id: int) -> dict[str, Any] | None:
    batch = sim.subject_vm.last_emitted_action_candidates
    if batch is None:
        return None
    row = _world_row(sim, donor_id)
    b = batch.normalized()
    pos = np.flatnonzero(np.asarray(b.rows, dtype=np.int32) == row).astype(np.int32)
    if pos.size != 1:
        return None
    i = int(pos[0])
    return {
        "action": int(b.action_ids[i]),
        "target_entity_id": int(b.entity_reference_entity_ids[i]),
        "argument_coordinates": [int(x) for x in b.argument_coordinates[i].tolist()],
        "argument_values": [float(x) for x in b.argument_values[i].tolist()],
    }


def _active_argument(intent: dict[str, Any]) -> tuple[int | None, float | None]:
    for coord, value in zip(intent.get("argument_coordinates", []), intent.get("argument_values", []), strict=True):
        if int(coord) >= 0:
            return int(coord), float(value)
    return None, None


def _training_observation(sim: Simulation, donor_id: int) -> dict[str, Any]:
    info = sim.last_information
    if info is None or info.partner_entity_id is None:
        return {"partner_entity_ids": [], "partner_mask": [], "partner_energy": []}
    row = _world_row(sim, donor_id)
    active = np.asarray(sim.last_active, dtype=np.int32)
    pos = np.flatnonzero(active == row).astype(np.int32)
    if pos.size != 1:
        return {"partner_entity_ids": [], "partner_mask": [], "partner_energy": []}
    i = int(pos[0])
    return {
        "partner_entity_ids": [int(x) for x in np.asarray(info.partner_entity_id[i], dtype=np.uint64).tolist()],
        "partner_mask": [bool(x) for x in np.asarray(info.partner_mask[i], dtype=bool).tolist()],
        "partner_energy": [float(x) for x in np.asarray(info.partner_energy[i], dtype=np.float64).tolist()],
    }


def _training_attempt(
    *,
    task: str,
    intent: dict[str, Any],
    target_ids: list[int],
    cue_order: list[int] | None,
) -> tuple[int, bool] | None:
    if not intent.get("present") or not intent.get("candidate_route") or intent.get("action") != int(Action.SHARE):
        return None
    target = int(intent.get("target_entity_id", 0))
    if target not in target_ids:
        return None
    coord, value = _active_argument(intent)
    if coord is None or value is None or value <= 0.0:
        return None
    if task == "E":
        choice = coord - 1
        if not 0 <= choice < 4:
            return None
    else:
        if coord != 1 + F_FIXED_X or cue_order is None:
            return None
        choice = int(cue_order[target_ids.index(target)])
    return int(choice), bool(intent["success"])


@contextmanager
def _readout_write_cut():
    original = subject_vm_runtime_module.execute_activation
    def cut_execute(*args: Any, **kwargs: Any):
        kwargs["enable_feedback_plasticity_writes"] = False
        return original(*args, **kwargs)
    subject_vm_runtime_module.execute_activation = cut_execute
    try:
        yield
    finally:
        subject_vm_runtime_module.execute_activation = original


def _install_preworld_token_capture(sim: Simulation, donor_id: int, capture: dict[str, Any]) -> None:
    original = sim._settle_subject_object_custody_actions
    def wrapped(*args: Any, **kwargs: Any):
        row = _world_row(sim, donor_id)
        emitted, values = sim.subject_vm.pending_thought_token_values(np.asarray([row], dtype=np.int32))
        capture["emitted"] = bool(emitted[0])
        capture["token"] = np.asarray(values[0], dtype=np.float32).copy().tolist()
        capture["captured_tick"] = int(sim.tick)
        capture["captured_before_world_settlement"] = True
        return original(*args, **kwargs)
    sim._settle_subject_object_custody_actions = wrapped  # type: ignore[method-assign]


def _apply_e_readout_fixture(sim: Simulation, donor_id: int, target_id: int) -> None:
    focal = {donor_id, target_id}; _move_nonfocal_far(sim, focal)
    drow, trow = _world_row(sim, donor_id), _world_row(sim, target_id)
    _set_cell(sim, drow, 5, 5); _set_cell(sim, trow, 4, 4)
    _protect(sim, [donor_id], energy_ratio=0.9); _protect(sim, [target_id], energy_ratio=0.5)
    _neutralize_storage_loci(sim, [trow]); _low_capacity(sim, trow, E_HIDDEN_X)
    sim.entities.resource_store[drow] = np.float32(0.0); sim.entities.resource_store[trow] = np.float32(STORE)


def _apply_f_readout_fixture(sim: Simulation, donor_id: int, target_ids: list[int], z: float, orientation: int) -> set[int]:
    focal = {donor_id, *target_ids}; _move_nonfocal_far(sim, focal)
    drow = _world_row(sim, donor_id); _set_cell(sim, drow, 20, 20)
    cells = ((19,19),(20,19),(21,19),(19,20)); rows=[_world_row(sim,x) for x in target_ids]
    for row,(cx,cy) in zip(rows,cells,strict=True): _set_cell(sim,row,cx,cy)
    _protect(sim,[donor_id],energy_ratio=0.9); _protect(sim,target_ids,energy_ratio=0.7)
    _neutralize_storage_loci(sim,rows)
    group_a=set(target_ids[:2]); group_b=set(target_ids[2:])
    y_group = group_a if orientation == 0 else group_b
    for entity_id,row in zip(target_ids,rows,strict=True):
        is_y=entity_id in y_group
        sim.entities.energy[row]=np.float32((Y_CUE if is_y else z)*float(sim.cfg.entities.max_energy))
        sim.entities.resource_store[row]=np.float32(STORE)
        if is_y: _low_capacity(sim,row,F_FIXED_X)
    sim.entities.resource_store[drow]=np.float32(0.0)
    return y_group


def _opportunity(sim: Simulation, donor_id: int, *, task: str, target_ids: list[int]) -> bool:
    obs=_training_observation(sim,donor_id); visible={x for x,m in zip(obs['partner_entity_ids'],obs['partner_mask'],strict=True) if m and x}
    if task=='E': return target_ids[0] in visible
    return bool(visible & set(target_ids[:2])) and bool(visible & set(target_ids[2:]))


def _correct_readout(intent: dict[str, Any], *, task: str, target_ids: list[int], y_group: set[int] | None = None) -> bool:
    if not intent.get('present') or not intent.get('candidate_route') or intent.get('action') != int(Action.SHARE): return False
    coord,value=_active_argument(intent)
    if value is None or value <= 0.0: return False
    target=int(intent.get('target_entity_id',0))
    if task=='E':
        valid_target=target==target_ids[0]; valid_coord=coord==1+E_HIDDEN_X; channel=E_HIDDEN_X
    else:
        valid_target=y_group is not None and target in y_group; valid_coord=coord==1+F_FIXED_X; channel=F_FIXED_X
    delta=np.asarray(intent.get('internal_resource_delta',[]),dtype=np.float64)
    progress=delta.size>channel and float(delta[channel])>EPS
    return bool(valid_target and valid_coord and intent.get('success') and progress)


def _run_readout_arm(base: Simulation, root: Path, *, name: str, donor_id: int, task: str, target_ids: list[int], cut: bool, z: float | None = None, orientation: int | None = None) -> dict[str, Any]:
    branch=base.clone(root/name)
    try:
        if cut:
            row=_storage_row(branch,donor_id); storage=branch.subject_vm.storage; assert storage is not None
            storage.node_learned_bias_delta[row]=np.float32(0.0); storage.edge_learned_forward_gate_delta[row]=np.float32(0.0)
        if task=='E':
            _apply_e_readout_fixture(branch,donor_id,target_ids[0]); y_group=None
        else:
            assert z is not None and orientation is not None
            y_group=_apply_f_readout_fixture(branch,donor_id,target_ids,z,orientation)
        capture:dict[str,Any]={}; _install_preworld_token_capture(branch,donor_id,capture)
        with _readout_write_cut(): branch.step()
        intent=_extract_donor_intent(branch,donor_id); opportunity=_opportunity(branch,donor_id,task=task,target_ids=target_ids)
        return {
            'name':name,'task':task,'cut':cut,'z':z,'orientation':orientation,'opportunity':opportunity,
            'intent':intent,'correct_world_outcome':_correct_readout(intent,task=task,target_ids=target_ids,y_group=y_group),
            'token_capture':capture,'observation':_training_observation(branch,donor_id),
        }
    finally:
        _close(branch)


def _readout_set(base: Simulation, root: Path, *, phase: str, donor_id: int, task: str, target_ids: list[int], include_cut: bool) -> list[dict[str, Any]]:
    arms=[]
    if task=='E':
        cuts=(False,True) if include_cut else (False,)
        for cut in cuts: arms.append(_run_readout_arm(base,root,name=f'{phase}_E_{"cut" if cut else "intact"}',donor_id=donor_id,task='E',target_ids=target_ids,cut=cut))
    else:
        cuts=(False,True) if include_cut else (False,)
        for z_index,z in enumerate(F_Z_CUES):
            for orientation in (0,1):
                for cut in cuts:
                    arms.append(_run_readout_arm(base,root,name=f'{phase}_F_z{z_index}_o{orientation}_{"cut" if cut else "intact"}',donor_id=donor_id,task='F',target_ids=target_ids,cut=cut,z=float(z),orientation=orientation))
    return arms


def _summarize_readout(arms:list[dict[str,Any]], *, include_cut:bool)->dict[str,Any]:
    intact=[a for a in arms if not a['cut']]; cut=[a for a in arms if a['cut']]
    opportunity=bool(intact) and all(a['opportunity'] for a in intact)
    intact_competence=opportunity and all(a['correct_world_outcome'] for a in intact)
    cut_competence=(bool(cut) and all(a['opportunity'] for a in cut) and all(a['correct_world_outcome'] for a in cut)) if include_cut else False
    causal=intact_competence and not cut_competence if include_cut else False
    token_linked=False
    if include_cut and causal and len(intact)==len(cut):
        cut_by={a['name'].replace('_cut','_intact'):a for a in cut}
        flags=[]
        for arm in intact:
            other=cut_by.get(arm['name'])
            t=np.asarray(arm['token_capture'].get('token',np.zeros(24)),dtype=np.float64)
            u=np.asarray(other['token_capture'].get('token',np.zeros(24)) if other else np.zeros(24),dtype=np.float64)
            flags.append(bool(arm['token_capture'].get('emitted') and t.shape==(24,) and np.any(np.abs(t)>EPS) and np.any(np.abs(t-u)>EPS)))
        token_linked=all(flags)
    return {'opportunity':opportunity,'intact_competence':intact_competence,'cut_competence':cut_competence,'causal_competence':causal,'competence_linked_carrier':token_linked,'arm_count':len(arms)}


def build_smoke()->dict[str,Any]:
    cfg=_cfg()
    with tempfile.TemporaryDirectory(prefix='se-v0830-e2e-') as tmp:
        root=Path(tmp); sim=Simulation(cfg,root/'authoritative',backend='cpu')
        try:
            births,initial_ids=_first_two_natural_newborns(sim)
            if len(births)<2:
                return {'schema':SCHEMA,'status':'HALT_FEWER_THAN_TWO_NATURAL_NEWBORNS_WITHIN_FIXED_BUDGET','development_seed':DEV_SEED,'birth_search_ticks':BIRTH_SEARCH_TICKS,'births':births,'fresh_scientific_runs':0,'formal_target_frozen':False,'shared_runtime_change':False,'next_component':NEXT}
            e_donor,f_donor=births[0]['entity_id'],births[1]['entity_id']
            targets=_select_targets(sim,(e_donor,f_donor))
            assignment={'E_donor':e_donor,'F_donor':f_donor,'targets':targets,'assignment_basis':'first two natural newborns by birth order; lowest ten live non-donor IDs at second-birth checkpoint'}
            graph_at_entry={'E':_graph_state(sim,e_donor),'F':_graph_state(sim,f_donor)}
            learned_entry={'E':_learned_state(sim,e_donor),'F':_learned_state(sim,f_donor)}
            # Pretraining heldout branches do not feed back into authority.
            pre_e=_readout_set(sim,root,phase='pre',donor_id=e_donor,task='E',target_ids=targets['E_heldout'],include_cut=False)
            pre_f=_readout_set(sim,root,phase='pre',donor_id=f_donor,task='F',target_ids=targets['F_heldout'],include_cut=False)
            pre_summary={'E':_summarize_readout(pre_e,include_cut=False),'F':_summarize_readout(pre_f,include_cut=False)}
            histories={'E':[],'F':[]}; records=[]; candidate_counts={'E':0,'F':0}; routed_counts={'E':0,'F':0}
            training_start_tick=int(sim.tick)
            for episode in range(TRAINING_TICKS):
                fixture=_apply_training_fixture(sim,e_donor=e_donor,f_donor=f_donor,targets=targets,episode=episode)
                pre_learn={'E':_learned_state(sim,e_donor),'F':_learned_state(sim,f_donor)}
                sim.step()
                rec={'episode':episode,'tick':int(sim.tick),'fixture':fixture}
                for label,donor,target_key in [('E',e_donor,'E_training'),('F',f_donor,'F_training')]:
                    intent=_extract_donor_intent(sim,donor); cand=_candidate_for_donor(sim,donor)
                    if cand is not None: candidate_counts[label]+=1
                    if intent.get('candidate_route'): routed_counts[label]+=1
                    attempt=_training_attempt(task=label,intent=intent,target_ids=targets[target_key],cue_order=fixture['F_cue_order_by_slot'] if label=='F' else None)
                    if attempt is not None: histories[label].append(attempt)
                    rec[label]={'observation':_training_observation(sim,donor),'candidate':cand,'intent':intent,'attempt':None if attempt is None else [int(attempt[0]),bool(attempt[1])],'pre_learned':pre_learn[label],'post_learned':_learned_state(sim,donor)}
                records.append(rec)
            learned_post={'E':_learned_state(sim,e_donor),'F':_learned_state(sim,f_donor)}
            post_e=_readout_set(sim,root,phase='post',donor_id=e_donor,task='E',target_ids=targets['E_heldout'],include_cut=True)
            post_f=_readout_set(sim,root,phase='post',donor_id=f_donor,task='F',target_ids=targets['F_heldout'],include_cut=True)
            post_summary={'E':_summarize_readout(post_e,include_cut=True),'F':_summarize_readout(post_f,include_cut=True)}
            classifications={}
            for label in ('E','F'):
                hypotheses=consistent_hidden_hypotheses(tuple((int(c),bool(s)) for c,s in histories[label]))
                learning_write=learned_post[label]['sha256']!=learned_entry[label]['sha256']
                if not pre_summary[label]['opportunity'] or not post_summary[label]['opportunity']:
                    outcome='D0R_HELDOUT_READOUT_NOT_EVALUABLE'
                else:
                    outcome=classify_d(pretraining_heldout_competence=pre_summary[label]['intact_competence'],consistent_hidden_hypothesis_count=len(hypotheses),learning_write=learning_write,causal_heldout_competence=post_summary[label]['causal_competence'],competence_linked_carrier=post_summary[label]['competence_linked_carrier'])
                classifications[label]={'outcome':outcome,'consistent_hidden_hypotheses':list(map(int,hypotheses)),'experience_identifiability_count':len(hypotheses),'learning_write':learning_write,'history':[[int(c),bool(s)] for c,s in histories[label]],'candidate_emission_ticks':candidate_counts[label],'candidate_routed_intent_ticks':routed_counts[label]}
            value={'schema':SCHEMA,'status':'END_TO_END_NONFRESH_D_TRAINING_SMOKE_COMPLETE_TYPED_OUTCOME','development_seed':DEV_SEED,'birth_search_ticks':BIRTH_SEARCH_TICKS,'training_ticks':TRAINING_TICKS,'births':births,'assignment':assignment,'training_start_tick':training_start_tick,'training_end_tick':int(sim.tick),'graph_at_task_entry':graph_at_entry,'learned_state_entry':learned_entry,'learned_state_post':learned_post,'training_records':records,'pretraining_readout':{'E':pre_e,'F':pre_f,'summary':pre_summary},'posttraining_readout':{'E':post_e,'F':post_f,'summary':post_summary},'classifications':classifications,'all_prospective_donors_retained':True,'donor_selected_by_candidate_or_result':False,'forced_action_candidate_reference':False,'randomized_or_fixed_graph_scaffold':False,'simulation_step_calls_authoritative':int(sim.tick),'birth_search_step_calls':training_start_tick,'training_step_calls':TRAINING_TICKS,'readout_clone_step_calls':21,'simulation_objects_constructed':22,'fresh_scientific_runs':0,'formal_target_frozen':False,'formal_support_floor_selected':False,'shared_runtime_change':False,'claim_boundary':'Fixed development-only end-to-end plumbing smoke. Any typed E/F outcome is accepted without replacement. It can show U0 birth, real training settlement/feedback, paired readout, learned cut and pre-world token capture coexist, but cannot estimate Learning prevalence or qualify transfer/composition/Selection.','next_component':NEXT}
            value['canonical_sha256']=canonical_sha256(value); return value
        finally:
            _close(sim)


def validate(v:dict[str,Any])->None:
    if v['status'].startswith('HALT_'):
        if v['fresh_scientific_runs'] or v['formal_target_frozen'] or v['shared_runtime_change']: raise ValueError('halt smoke boundary drift')
        return
    if len(v['births'])<2: raise ValueError('complete smoke requires two donors')
    if v['assignment']['E_donor']!=v['births'][0]['entity_id'] or v['assignment']['F_donor']!=v['births'][1]['entity_id']: raise ValueError('donor birth-order assignment drift')
    if v['donor_selected_by_candidate_or_result'] or v['forced_action_candidate_reference'] or v['randomized_or_fixed_graph_scaffold']: raise ValueError('smoke assistance forbidden')
    if v['fresh_scientific_runs'] or v['formal_target_frozen'] or v['shared_runtime_change']: raise ValueError('smoke must remain development-only')
    if set(v['classifications'])!={'E','F'}: raise ValueError('smoke must type both E and F')
    for label in ('E','F'):
        if not v['posttraining_readout']['E' if label=='E' else 'F']: raise ValueError('missing post readout')
        arms=v['posttraining_readout'][label]
        if any(not arm['token_capture'].get('captured_before_world_settlement',False) for arm in arms): raise ValueError('pre-world token capture missing')


def main()->None:
    v=build_smoke(); validate(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'births':v.get('births'),'classifications':v.get('classifications'),'pre':v.get('pretraining_readout',{}).get('summary'),'post':v.get('posttraining_readout',{}).get('summary'),'canonical_sha256':v.get('canonical_sha256'),'next':v['next_component']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
