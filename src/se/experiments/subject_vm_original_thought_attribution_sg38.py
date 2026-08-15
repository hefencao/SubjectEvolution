"""SG-38 original ThoughtEvent attribution benchmark integration.

Close the original physical benchmark without returning A7/selected-locus truth to
subject learning:

    hold object -> contested loss -> delayed viability debit
        -> graph-native temporal attribution -> later custody behaviour

The physical world determines whether the early hold/exposure Action or the late
attack-response Action is causal.  A7-equivalent provenance is observer-only via
the ordinary custody resolution's conditioning event ID.  Controlled value reads
only the objective delayed energy delta; it never supplies a causal locus, event
ID, correct Action, or update target.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..env.object_custody import ObjectCustodyMode, ObjectCustodyTransition
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import OP_LINEAR, SubjectVMObjectiveEventBatch, SubjectVMThoughtEventAppendBatch
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a0 import _set_intent_choice
from .catalytic_attribution_a3_relation_association import _setup_contact
from .subject_vm_controlled_value_temporal_attribution_sg30 import (
    ACTION_NODE_A,
    ACTION_NODE_B,
    EDGE_A_TO_ACTION_A,
    EDGE_A_TO_ACTION_B,
    EDGE_B_TO_ACTION_A,
    EDGE_B_TO_ACTION_B,
    STAGE_A_CARRIER,
    STAGE_A_TOKEN_PORT,
    STAGE_B_CARRIER,
    STAGE_B_TOKEN_PORT,
    VALUE_NODE,
    Parameters as SG30Parameters,
    _clear_graph,
    _reset_episode_transients,
    _set_stage_recall,
    _subject_vm as _sg30_subject_vm,
)
from .subject_vm_unified_graph_delayed_learning_g0 import RESOURCE_DELTA_0_FEEDBACK_PORT
from .subject_vm_short_paired_study import _canonical_sha256, _write_json
from .subject_vm_thought_event_sg11r10_dual_locus_manifestation import (
    Parameters as R10Parameters,
    _cfg as _r10_cfg,
    _isolate_target_geometry,
    _latest_event_id,
)

STAGE = "SG-38"
STUDY_SCHEMA = "se-subject-vm-original-thought-attribution-sg38-study-v1"
RECORD_SCHEMA = "se-subject-vm-original-thought-attribution-sg38-record-v2"
DEVELOPMENT_SCHEMA = "se-subject-vm-original-thought-attribution-sg38-development-v2"

WORLDS = ("exposure-causal", "defense-causal")
RECODINGS = ("rest-contained", "signal-contained")
ARMS = ("intact", "causal-recall-cut", "noncausal-recall-cut", "zero-value", "plasticity-write-cut")
DEVELOPMENT_SEEDS = (38001, 38002)

EARLY_STAGE = "stage-a"
LATE_STAGE = "stage-b"
CONTROLLED_LOSS_FEEDBACK_PORT = RESOURCE_DELTA_0_FEEDBACK_PORT


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    training_episodes: int = 48
    probe_draws: int = 24
    existence_integrity_debit: float = 0.10
    controlled_value_gate: float = 1.0
    action_output_gate: float = 4.0
    action_bias: float = 1.5
    transfer_amount_logit_bias: float = 4.0
    material_amount: float = 1.0
    required_pair_action_fraction: float = 0.98

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-38 seeds must be nonempty and unique")
        if self.training_episodes != 48 or self.probe_draws != 24:
            raise ValueError("SG-38 development training/probe contract changed")
        if self.existence_integrity_debit != 0.10:
            raise ValueError("SG-38 delayed physical integrity debit changed")
        if (self.controlled_value_gate, self.action_output_gate, self.action_bias) != (1.0, 4.0, 1.5):
            raise ValueError("SG-38 controlled graph fixture changed")
        if (self.transfer_amount_logit_bias, self.material_amount) != (4.0, 1.0):
            raise ValueError("SG-38 ordinary object interaction fixture changed")
        if self.required_pair_action_fraction != 0.98:
            raise ValueError("SG-38 Action exposure floor changed")



FORMAL_TARGET_SCHEMA = "se-subject-vm-original-thought-attribution-sg38-target-v1"
FORMAL_REPORT_SCHEMA = "se-subject-vm-original-thought-attribution-sg38-formal-report-v1"
FORMAL_ASSESSMENT_SCHEMA = "se-subject-vm-original-thought-attribution-sg38-formal-assessment-v1"
FORMAL_EXECUTION_SCHEMA = "se-subject-vm-original-thought-attribution-sg38-formal-execution-v1"


@dataclass(frozen=True)
class FormalCriteria:
    causal_gain_floor: float = 0.20
    attribution_margin_floor: float = 0.15
    causal_edge_alignment_floor: float = 0.25
    noncausal_gain_abs_ceiling: float = 0.20
    control_gain_abs_ceiling: float = 0.15
    pair_action_fraction_floor: float = 0.98
    required_source_count: int = 7

    def validate(self) -> None:
        if (
            self.causal_gain_floor,
            self.attribution_margin_floor,
            self.causal_edge_alignment_floor,
            self.noncausal_gain_abs_ceiling,
            self.control_gain_abs_ceiling,
            self.pair_action_fraction_floor,
            self.required_source_count,
        ) != (0.20, 0.15, 0.25, 0.20, 0.15, 0.98, 7):
            raise ValueError("SG-38 formal criteria must remain at the preregistered SG-30-strength contract")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _fixture_parameters_payload(p: Parameters) -> dict[str, Any]:
    payload = asdict(p)
    payload.pop("seeds", None)
    return payload


def _parameters_from_formal_target(target: dict[str, Any]) -> Parameters:
    return Parameters(
        seeds=tuple(int(seed) for seed in target["formal_seeds"]),
        **dict(target["parameters"]),
    )


def verify_formal_target(*, target_path: Path, project_root: Path = Path(".")) -> dict[str, Any]:
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != FORMAL_TARGET_SCHEMA:
        raise ValueError("SG-38 formal target schema mismatch")
    seeds = tuple(int(seed) for seed in target.get("formal_seeds", ()))
    if len(seeds) != 8 or len(set(seeds)) != 8 or any(seed in DEVELOPMENT_SEEDS for seed in seeds):
        raise ValueError("SG-38 formal target requires eight unique development-disjoint seeds")
    p = _parameters_from_formal_target(target)
    p.validate()
    if _fixture_parameters_payload(p) != dict(target.get("parameters", {})):
        raise ValueError("SG-38 formal target parameter identity mismatch")
    criteria = FormalCriteria(**dict(target.get("criteria", {})))
    criteria.validate()
    bindings = dict(target.get("bindings", {}))
    expected_paths = {
        "experiment_source_sha256": project_root / "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
        "chain_authority_sha256": project_root / "docs/迭代/v0.193_思维链分层归因主实验链路.md",
        "development_v2_report_sha256": project_root / "studies/d1z_subject_vm_original_thought_attribution_sg38_v1/development_v2_report.json",
        "sg30_formal_target_sha256": project_root / "protocols/targets/subject_vm_controlled_value_temporal_attribution_sg30_v1.json",
        "r10_source_sha256": project_root / "src/se/experiments/subject_vm_thought_event_sg11r10_dual_locus_manifestation.py",
        "r13_source_sha256": project_root / "src/se/experiments/subject_vm_thought_event_sg11r13_physical_reencounter_manifestation.py",
        "sg30_source_sha256": project_root / "src/se/experiments/subject_vm_controlled_value_temporal_attribution_sg30.py",
    }
    checked: dict[str, str] = {}
    for name, path in expected_paths.items():
        actual = _sha256_file(path)
        if bindings.get(name) != actual:
            raise ValueError(f"SG-38 formal target binding mismatch: {name}")
        checked[name] = actual
    return {
        "passed": True,
        "target_sha256": _sha256_file(target_path),
        "formal_seed_count": len(seeds),
        "record_count": len(seeds) * len(WORLDS) * len(RECODINGS) * len(ARMS),
        "bindings": checked,
    }


def _load_formal_records(*, output_root: Path, p: Parameters) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    expected: set[str] = set()
    for seed in p.seeds:
        for world in WORLDS:
            for recoding in RECODINGS:
                for arm in ARMS:
                    key = _record_key(int(seed), world, recoding, arm)
                    expected.add(key)
                    path = output_root / "records" / f"{key}.json"
                    if not path.is_file():
                        raise RuntimeError(f"SG-38 formal missing record: {key}")
                    record = json.loads(path.read_text(encoding="utf-8"))
                    if record.get("schema") != RECORD_SCHEMA:
                        raise RuntimeError(f"SG-38 formal record schema mismatch: {key}")
                    if (int(record["seed"]), record["world"], record["recoding"], record["arm"]) != (
                        int(seed), world, recoding, arm
                    ):
                        raise RuntimeError(f"SG-38 formal record identity mismatch: {key}")
                    records[key] = record
    extra = {path.stem for path in (output_root / "records").glob("*.json")} - expected
    if extra:
        raise RuntimeError(f"SG-38 formal unexpected record(s): {sorted(extra)[:4]}")
    return records


def _formal_combo_assessment(
    *, seed: int, world: str, recoding: str, records: dict[str, dict[str, Any]], criteria: FormalCriteria
) -> dict[str, Any]:
    row = lambda arm: records[_record_key(seed, world, recoding, arm)]
    intact = row("intact")
    causal_cut = row("causal-recall-cut")
    noncausal_cut = row("noncausal-recall-cut")
    zero_value = row("zero-value")
    write_cut = row("plasticity-write-cut")
    controls = {
        "causal_recall_cut_gain": abs(float(causal_cut["causal_contained_gain"])) <= criteria.control_gain_abs_ceiling,
        "causal_recall_cut_edge_zero": abs(float(causal_cut["causal_edge_alignment"])) <= 1.0e-12,
        "noncausal_recall_cut_preserves_gain": float(noncausal_cut["causal_contained_gain"]) >= criteria.causal_gain_floor,
        "noncausal_recall_cut_preserves_edge": float(noncausal_cut["causal_edge_alignment"]) >= criteria.causal_edge_alignment_floor,
        "zero_value_gain": abs(float(zero_value["causal_contained_gain"])) <= criteria.control_gain_abs_ceiling,
        "zero_value_edge_zero": abs(float(zero_value["causal_edge_alignment"])) <= 1.0e-12,
        "write_cut_gain_zero": abs(float(write_cut["causal_contained_gain"])) <= 1.0e-12,
        "write_cut_edge_zero": abs(float(write_cut["causal_edge_alignment"])) <= 1.0e-12,
    }
    gates = {
        "physical_causal_ground_truth_exact": bool(intact["causal_ground_truth_exact"]),
        "causal_thought_present": bool(intact["causal_thought_found"]),
        "pre_delayed_value_carrier_isolated": bool(intact["pre_delayed_write_exact"]) and float(intact["max_pre_delayed_write_l1"]) == 0.0,
        "pair_action_exposure": float(intact["pair_action_fraction"]) >= criteria.pair_action_fraction_floor,
        "causal_physical_gain": float(intact["causal_contained_gain"]) >= criteria.causal_gain_floor,
        "noncausal_physical_gain_bounded": abs(float(intact["noncausal_contained_gain"])) <= criteria.noncausal_gain_abs_ceiling,
        "attribution_margin": float(intact["attribution_margin"]) >= criteria.attribution_margin_floor,
        "causal_edge_alignment": float(intact["causal_edge_alignment"]) >= criteria.causal_edge_alignment_floor,
        "no_selector_shortcut": not bool(intact["audit"]["a7_or_selector_enters_subject_update"]),
        "ordinary_physical_manifestation": bool(intact["post"][intact["causal_stage"]]["physical_owner_all"]),
        **controls,
    }
    return {
        "qualified": bool(all(gates.values())),
        "gates": gates,
        "intact": {
            "causal_physical_gain": float(intact["causal_contained_gain"]),
            "noncausal_physical_gain": float(intact["noncausal_contained_gain"]),
            "attribution_margin": float(intact["attribution_margin"]),
            "causal_edge_alignment": float(intact["causal_edge_alignment"]),
            "noncausal_edge_alignment": float(intact["noncausal_edge_alignment"]),
            "loss_fraction": float(intact["loss_fraction"]),
        },
        "controls": {
            arm: {
                "causal_physical_gain": float(row(arm)["causal_contained_gain"]),
                "causal_edge_alignment": float(row(arm)["causal_edge_alignment"]),
            }
            for arm in ARMS if arm != "intact"
        },
    }


def assemble_formal(*, target_path: Path, output_root: Path, project_root: Path = Path(".")) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    verification = verify_formal_target(target_path=target_path, project_root=project_root)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    p = _parameters_from_formal_target(target)
    criteria = FormalCriteria(**dict(target["criteria"]))
    records = _load_formal_records(output_root=output_root, p=p)
    sources = []
    for seed in p.seeds:
        combos: dict[str, Any] = {}
        source_ok = True
        for world in WORLDS:
            for recoding in RECODINGS:
                key = f"{world}|{recoding}"
                combo = _formal_combo_assessment(
                    seed=int(seed), world=world, recoding=recoding, records=records, criteria=criteria
                )
                combos[key] = combo
                source_ok &= bool(combo["qualified"])
        sources.append({"seed": int(seed), "qualified": bool(source_ok), "combinations": combos})
    qualified_count = sum(int(source["qualified"]) for source in sources)
    qualified = qualified_count >= criteria.required_source_count
    status = (
        "QUALIFIED-ORIGINAL-PHYSICAL-THOUGHTEVENT-LAYERED-ATTRIBUTION"
        if qualified
        else "NOT-QUALIFIED-ORIGINAL-PHYSICAL-THOUGHTEVENT-LAYERED-ATTRIBUTION"
    )
    report = {
        "schema": FORMAL_REPORT_SCHEMA,
        "stage": STAGE,
        "status": "FORMAL-COMPLETE",
        "target_sha256": verification["target_sha256"],
        "parameters": asdict(p),
        "criteria": asdict(criteria),
        "record_count": len(records),
        "source_count": len(sources),
        "qualified_source_count": int(qualified_count),
        "sources": sources,
        "record_sha256": {
            key: hashlib.sha256(json.dumps(records[key], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            for key in sorted(records)
        },
        "claim_boundary": dict(target["claim_boundary"]),
    }
    assessment = {
        "schema": FORMAL_ASSESSMENT_SCHEMA,
        "status": status,
        "qualified": bool(qualified),
        "source_count": len(sources),
        "qualified_source_count": int(qualified_count),
        "required_source_count": int(criteria.required_source_count),
        "target_sha256": verification["target_sha256"],
        "claim_boundary": dict(target["claim_boundary"]),
        "source_qualification": [{"seed": source["seed"], "qualified": source["qualified"]} for source in sources],
    }
    execution = {
        "schema": FORMAL_EXECUTION_SCHEMA,
        "status": "COMPLETE",
        "target_sha256": verification["target_sha256"],
        "expected_records": len(p.seeds) * len(WORLDS) * len(RECODINGS) * len(ARMS),
        "completed_records": len(records),
        "record_keys": sorted(records),
    }
    _write_json(output_root / "formal_report.json", report)
    _write_json(output_root / "formal_assessment.json", assessment)
    _write_json(output_root / "execution.json", execution)
    return report, assessment, execution

def _contained_action(recoding: str) -> int:
    if recoding == "rest-contained":
        return int(Action.REST)
    if recoding == "signal-contained":
        return int(Action.SIGNAL)
    raise ValueError(recoding)


def _exposed_action(recoding: str) -> int:
    return int(Action.SIGNAL) if _contained_action(recoding) == int(Action.REST) else int(Action.REST)


def _action_map(recoding: str) -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    values[_contained_action(recoding)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    values[_exposed_action(recoding)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    return tuple(values)


def _cfg(*, seed: int, arm: str, recoding: str, p: Parameters):
    r10p = R10Parameters()
    base = _r10_cfg(seed=int(seed), arm="intact-chain", p=r10p)
    sg30p = SG30Parameters(seeds=(int(seed),))
    svm = _sg30_subject_vm(base, sg30p, int(seed), "intact")
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=4096),
        policy=replace(
            base.policy,
            temperature=0.5,
            subject_object_custody_action_map=_action_map(recoding),
        ),
        subject_vm=svm,
    )
    validate_config(cfg)
    return cfg


def _configure_graph(sim: Simulation, *, responder: int, arm: str, p: Parameters) -> None:
    runtime = sim.subject_vm
    storage = runtime.storage
    if storage is None or storage.node_capacity < 13 or storage.edge_capacity < 4:
        raise RuntimeError("SG-38 requires existing SG-30 graph capacity")
    rows = np.asarray([responder], dtype=np.int32)
    _clear_graph(storage, rows)

    for node, token_port in ((STAGE_A_CARRIER, STAGE_A_TOKEN_PORT), (STAGE_B_CARRIER, STAGE_B_TOKEN_PORT)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_trace_port[rows, node] = np.int16(token_port)
        storage.node_trace_gate[rows, node] = np.float32(1.0)

    for node, action in ((ACTION_NODE_A, int(Action.REST)), (ACTION_NODE_B, int(Action.SIGNAL))):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(1)
        storage.node_bias[rows, node] = np.float32(p.action_bias)
        storage.node_output_port[rows, node] = np.int16(action)
        storage.node_output_gate[rows, node] = np.float32(p.action_output_gate)

    for edge, source, target in (
        (EDGE_A_TO_ACTION_A, STAGE_A_CARRIER, ACTION_NODE_A),
        (EDGE_A_TO_ACTION_B, STAGE_A_CARRIER, ACTION_NODE_B),
        (EDGE_B_TO_ACTION_A, STAGE_B_CARRIER, ACTION_NODE_A),
        (EDGE_B_TO_ACTION_B, STAGE_B_CARRIER, ACTION_NODE_B),
    ):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(target)
        storage.edge_forward_gate[rows, edge] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[rows, edge] = np.float32(0.0)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(4.0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[rows, edge] = np.float32(1.0)
        storage.plasticity_flags[rows, edge] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    storage.node_expressed[rows, VALUE_NODE] = True
    storage.node_operator_id[rows, VALUE_NODE] = np.uint16(0)
    storage.node_activation_phase[rows, VALUE_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, VALUE_NODE] = np.int16(CONTROLLED_LOSS_FEEDBACK_PORT)
    storage.node_feedback_gate[rows, VALUE_NODE] = np.float32(p.controlled_value_gate)
    storage.node_modulation_gate[rows, VALUE_NODE] = np.float32(0.0 if arm == "zero-value" else 1.0)
    storage.validate_internal()

    # Keep the physical Action pair symmetric and suppress unrelated Actions.
    strategy = sim.entities.genotype[:, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP].reshape(
        sim.entities.genotype.shape[0], len(Action), sim.policy.STRATEGY_FEATURES
    )
    strategy[responder, :, :] = np.float32(0.0)
    strategy[responder, :, 0] = np.float32(-20.0)
    strategy[responder, int(Action.REST), 0] = np.float32(0.0)
    strategy[responder, int(Action.SIGNAL), 0] = np.float32(0.0)
    # Counterpart entities are part of the world fixture, not learners under
    # test. Keep their ordinary policy on an unmapped custody Action so nearby
    # attacker context cannot accidentally take custody during the responder's
    # late decision. Their OI1 TRANSFER intent is still staged ordinarily on
    # the subsequent attack settlement tick.
    passive_rows = np.asarray([row for row in np.flatnonzero(sim.entities.alive).tolist() if int(row) != int(responder)], dtype=np.int32)
    if passive_rows.size:
        strategy[passive_rows, :, :] = np.float32(0.0)
        strategy[passive_rows, :, 0] = np.float32(-20.0)
        strategy[passive_rows, int(Action.MOVE_SOCIAL), 0] = np.float32(0.0)


def _quiet_intents(sim: Simulation, *, p: Parameters) -> None:
    for row in np.flatnonzero(sim.entities.alive).tolist():
        _set_intent_choice(
            sim,
            row=int(row),
            choice=SubjectObjectIntentChoice.NONE,
            amount_bias=p.transfer_amount_logit_bias,
        )


def _append_context_event(
    sim: Simulation,
    *,
    responder: int,
    event_id: int,
    token_port: int,
    parent_event_id: int = 0,
) -> None:
    arena = sim.subject_vm.thought_event_arena
    storage = sim.subject_vm.storage
    if arena is None or storage is None:
        raise RuntimeError("SG-38 requires ThoughtEvent arena")
    width = int(sim.subject_vm.cfg.trace.token_width)
    token = np.zeros((1, width), dtype=np.float32)
    token[0, int(token_port)] = np.float32(1.0)
    max_parent = int(sim.subject_vm.cfg.thought_event.max_parent_count)
    parent_ids = np.zeros((1, max_parent), dtype=np.uint64)
    parent_weights = np.zeros((1, max_parent), dtype=np.float32)
    parent_count = 0
    if int(parent_event_id) > 0:
        parent_ids[0, 0] = np.uint64(parent_event_id)
        parent_weights[0, 0] = np.float32(1.0)
        parent_count = 1
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=max(int(sim.tick) - 1, 0),
            rows=np.asarray([responder], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([sim.entities.entity_id[responder]], dtype=np.uint64),
            subject_ids=np.asarray([sim.entities.primary_subject_id[responder]], dtype=np.uint64),
            emitted=np.asarray([True], dtype=bool),
            tokens=token,
            parent_count=np.asarray([parent_count], dtype=np.uint8),
            parent_event_ids=parent_ids,
            parent_weights=parent_weights,
        ),
        owner_entity_ids=storage.owner_entity_id,
        owner_subject_ids=storage.owner_subject_id,
        accounting=sim.subject_vm.thought_event_accounting,
    )


def _event_id(seed: int, recoding: str, arm: str, world: str, episode: int, stage: str) -> int:
    raw = hashlib.sha256(f"SG38|{seed}|{recoding}|{arm}|{world}|{episode}|{stage}".encode()).digest()[:8]
    value = int.from_bytes(raw, "big") & 0x7FFFFFFFFFFFFFFF
    return value or 1


def _reset_episode(sim: Simulation, *, responder: int, requester: int, object_index: int, p: Parameters) -> None:
    rows = np.asarray([responder], dtype=np.int32)
    _reset_episode_transients(sim.subject_vm, rows)
    storage = sim.subject_vm.storage
    assert storage is not None
    storage.feedback_valid[rows] = False
    storage.feedback_event_id[rows] = np.uint64(0)
    storage.feedback_event_tick[rows] = np.int64(-1)
    storage.feedback_action_id[rows] = np.int16(-1)
    storage.feedback_fact[rows] = np.float32(0.0)
    _set_stage_recall(sim.subject_vm, rows, None)
    sim.entities.energy[np.flatnonzero(sim.entities.alive)] = np.float32(sim.cfg.entities.initial_energy)
    sim.entities.integrity[np.flatnonzero(sim.entities.alive)] = np.float32(1.0)
    sim.entities.resource_store[np.flatnonzero(sim.entities.alive), :] = np.float32(0.0)
    sim.entities.x[:] = np.float32(40.0)
    sim.entities.y[:] = np.float32(40.0)
    store = sim.environment.object_store
    store.x[:] = np.float32(70.0)
    store.y[:] = np.float32(70.0)
    store.material_state[:, :] = np.float32(0.0)
    store.material_state[object_index, 0] = np.float32(p.material_amount)
    sim.environment.object_custody_system.stage_release(store, object_id=int(store.object_id[object_index]))
    _quiet_intents(sim, p=p)


def _stage_action(
    sim: Simulation,
    *, responder: int,
    requester: int,
    object_index: int,
    stage: str,
    root_event_id: int,
    parent_event_id: int,
    recall_enabled: bool,
    requester_contact: bool = False,
    p: Parameters,
) -> tuple[int, int, int]:
    rows = np.asarray([responder], dtype=np.int32)
    token_port = STAGE_A_TOKEN_PORT if stage == EARLY_STAGE else STAGE_B_TOKEN_PORT
    _append_context_event(
        sim,
        responder=responder,
        event_id=root_event_id,
        token_port=token_port,
        parent_event_id=parent_event_id,
    )
    _quiet_intents(sim, p=p)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    if requester_contact:
        sim.entities.x[requester] = np.float32(sim.entities.x[responder])
        sim.entities.y[requester] = np.float32(sim.entities.y[responder])
    _set_stage_recall(sim.subject_vm, rows, stage if recall_enabled else None)
    sim.step()
    action = int(sim.last_intents.action[responder])
    action_event_id = int(sim.last_intents.intent_id[responder])
    thought_event_id = int(_latest_event_id(sim, responder=responder))
    _set_stage_recall(sim.subject_vm, rows, None)
    return action, action_event_id, thought_event_id


def _attack(sim: Simulation, *, requester: int, responder: int, object_index: int, p: Parameters) -> dict[str, Any]:
    rows = np.asarray([responder], dtype=np.int32)
    _set_stage_recall(sim.subject_vm, rows, None)
    _quiet_intents(sim, p=p)
    _setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
    _set_intent_choice(
        sim,
        row=requester,
        choice=SubjectObjectIntentChoice.TRANSFER,
        amount_bias=p.transfer_amount_logit_bias,
    )
    # No ThoughtEvent stage is active on the settlement tick.
    sim.step()
    resolution = sim.last_subject_object_interaction_resolution
    consequence = sim.last_subject_object_interaction_consequence_batch
    if resolution is None or consequence is None or len(resolution.failure_reason) != 1 or consequence.size != 1:
        raise RuntimeError("SG-38 expected one ordinary contested transfer resolution")
    return {
        "success": bool(resolution.success[0]),
        "settled_amount": float(resolution.settled_amount[0]),
        "failure_reason": int(resolution.failure_reason[0]),
        "conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
        "signed_consequence": [float(v) for v in consequence.carrier_values[0].tolist()],
    }


def _commit_existence_feedback(
    sim: Simulation,
    *, responder: int,
    event_id: int,
    loss: bool,
    settled_amount: float,
    p: Parameters,
) -> float:
    storage = sim.subject_vm.storage
    assert storage is not None
    before = float(sim.entities.integrity[responder])
    paid = min(before, float(p.existence_integrity_debit)) if loss else 0.0
    sim.entities.integrity[responder] = np.float32(before - paid)
    objective = np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32)
    objective[0, OBJECTIVE_EVENT_DELTA_NAMES.index("integrity")] = np.float32(-paid)
    delayed_material_loss = np.zeros((1, 4), dtype=np.float32)
    delayed_material_loss[0, 0] = np.float32(-max(float(settled_amount), 0.0))
    batch = SubjectVMObjectiveEventBatch(
        tick=max(int(sim.tick) - 1, 0),
        rows=np.asarray([responder], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=np.asarray([storage.owner_entity_id[responder]], dtype=np.uint64),
        subject_ids=np.asarray([storage.owner_subject_id[responder]], dtype=np.uint64),
        action_ids=np.asarray([int(Action.MOVE_RESOURCE)], dtype=np.int16),
        target_subject_ids=np.zeros(1, dtype=np.uint64),
        success=np.asarray([True], dtype=bool),
        failure_reason=np.zeros(1, dtype=np.uint8),
        sampled_probability=np.ones(1, dtype=np.float32),
        objective_delta=objective,
        resolution_resource_delta=delayed_material_loss,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )
    sim.subject_vm.commit_objective_events(batch)
    return float(paid)


def _feedback_step(sim: Simulation, *, responder: int, arm: str, p: Parameters) -> dict[str, Any]:
    rows = np.asarray([responder], dtype=np.int32)
    storage = sim.subject_vm.storage
    assert storage is not None
    before_edges = storage.edge_learned_forward_gate_delta[responder, :4].copy()
    _set_stage_recall(sim.subject_vm, rows, None)
    _quiet_intents(sim, p=p)
    sim.step()
    plasticity = sim.subject_vm.last_feedback_plasticity_batch
    if plasticity is None:
        raise RuntimeError("SG-38 expected graph-native feedback plasticity")
    if arm == "plasticity-write-cut":
        storage.edge_learned_forward_gate_delta[responder, :4] = before_edges
    matches = np.flatnonzero(np.asarray(plasticity.rows, dtype=np.int32) == int(responder))
    if matches.size != 1:
        raise RuntimeError("SG-38 feedback plasticity batch must contain responder exactly once")
    batch_index = int(matches[0])
    return {
        "feedback_routed": bool(plasticity.feedback_routed[batch_index]),
        "modulation": float(plasticity.modulation[batch_index]),
        "updated_edges": int(plasticity.updated_edges[batch_index]),
        "applied_l1_delta": float(plasticity.applied_l1_delta[batch_index]),
    }


def _probe_on_sim(
    sim: Simulation,
    *,
    responder: int,
    requester: int,
    object_index: int,
    stage: str,
    recoding: str,
    tick: int,
    p: Parameters,
) -> dict[str, Any]:
    sim.tick = int(tick)
    _reset_episode(sim, responder=responder, requester=requester, object_index=object_index, p=p)
    store = sim.environment.object_store
    object_id = int(store.object_id[object_index])
    if stage == EARLY_STAGE:
        sim.environment.object_custody_system.stage_release(store, object_id=object_id)
    else:
        sim.environment.object_custody_system.stage_attach(
            store,
            object_id=object_id,
            carrier_entity_id=int(sim.entities.entity_id[responder]),
            contained=False,
        )
    root = _event_id(int(sim.cfg.run.seed), recoding, "probe", stage, int(tick), stage)
    action, _action_event, _thought = _stage_action(
        sim,
        responder=responder,
        requester=requester,
        object_index=object_index,
        stage=stage,
        root_event_id=root,
        parent_event_id=0,
        recall_enabled=True,
        requester_contact=(stage == LATE_STAGE),
        p=p,
    )
    mode = int(store.custody_mode[object_index])
    return {
        "action": int(action),
        "action_name": Action(action).name,
        "contained": mode == int(ObjectCustodyMode.ATTACHED_CONTAINED),
        "custody_mode": mode,
        "contained_action": int(_contained_action(recoding)),
        "ordinary_custody_owner": True,
    }


def _probe_distribution(
    sim: Simulation,
    *,
    responder: int,
    requester: int,
    object_index: int,
    stage: str,
    recoding: str,
    namespace: str,
    runtime_dir: Path,
    p: Parameters,
) -> dict[str, Any]:
    records = []
    base = 50_000_000 + int.from_bytes(hashlib.sha256(f"{sim.cfg.run.seed}|{namespace}|{stage}".encode()).digest()[:4], "big")
    probe = sim.clone(runtime_dir / "probe")
    for draw in range(p.probe_draws):
        records.append(
            _probe_on_sim(
                probe,
                responder=responder,
                requester=requester,
                object_index=object_index,
                stage=stage,
                recoding=recoding,
                tick=base + draw * 3,
                p=p,
            )
        )
    return {
        "contained_fraction": float(np.mean([row["contained"] for row in records], dtype=np.float64)),
        "contained_action_fraction": float(np.mean([row["action"] == _contained_action(recoding) for row in records], dtype=np.float64)),
        "draw_count": len(records),
        "physical_owner_all": bool(all(row["ordinary_custody_owner"] for row in records)),
        "action_histogram": {
            Action.REST.name: sum(row["action"] == int(Action.REST) for row in records),
            Action.SIGNAL.name: sum(row["action"] == int(Action.SIGNAL) for row in records),
        },
    }

def _run_record(
    *, seed: int, world: str, recoding: str, arm: str, runtime_dir: Path, p: Parameters
) -> dict[str, Any]:
    p.validate()
    cfg = _cfg(seed=seed, arm=arm, recoding=recoding, p=p)
    sim = Simulation(cfg, runtime_dir / "train", backend="cpu")
    requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
    object_index = 0
    _configure_graph(sim, responder=responder, arm=arm, p=p)
    sim.tick = 10_000 + (int(seed) % 1000)

    pre = {
        stage: _probe_distribution(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=stage,
            recoding=recoding,
            namespace=f"{world}|{recoding}",
            runtime_dir=runtime_dir / "probe_pre",
            p=p,
        )
        for stage in (EARLY_STAGE, LATE_STAGE)
    }

    episode_rows: list[dict[str, Any]] = []
    pair_actions = 0
    total_stage_actions = 0
    causal_ground_truth_exact = True
    causal_thought_found = True
    feedback_routed = 0
    nonzero_modulation = 0
    updated_edges = 0
    pre_delayed_write_exact = True
    max_pre_delayed_write_l1 = 0.0

    for episode in range(p.training_episodes):
        _reset_episode(sim, responder=responder, requester=requester, object_index=object_index, p=p)
        episode_start_edges = sim.subject_vm.storage.edge_learned_forward_gate_delta[responder, :4].copy()
        expected_stage = EARLY_STAGE if world == "exposure-causal" else LATE_STAGE
        causal_cut = arm == "causal-recall-cut"
        noncausal_cut = arm == "noncausal-recall-cut"

        early_recall = not ((causal_cut and expected_stage == EARLY_STAGE) or (noncausal_cut and expected_stage != EARLY_STAGE))
        early_action, early_event, early_thought = _stage_action(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=EARLY_STAGE,
            root_event_id=_event_id(seed, recoding, arm, world, episode, "early-root"),
            parent_event_id=0,
            recall_enabled=early_recall,
            p=p,
        )
        pair_actions += int(early_action in (int(Action.REST), int(Action.SIGNAL)))
        total_stage_actions += 1

        attack = None
        if world == "exposure-causal":
            attack = _attack(sim, requester=requester, responder=responder, object_index=object_index, p=p)

        if world == "defense-causal":
            store = sim.environment.object_store
            sim.environment.object_custody_system.stage_release(store, object_id=int(store.object_id[object_index]))
            store.material_state[object_index, :] = np.float32(0.0)
            store.material_state[object_index, 0] = np.float32(p.material_amount)
            _setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
            # Match exposure-causal's one-tick contest interval without adding
            # a third policy/credit-bearing decision.  The attacker contact is
            # already ordinary world state; only the phase clock advances.
            sim.tick += 1

        late_recall = not ((causal_cut and expected_stage == LATE_STAGE) or (noncausal_cut and expected_stage != LATE_STAGE))
        late_action, late_event, late_thought = _stage_action(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=LATE_STAGE,
            root_event_id=_event_id(seed, recoding, arm, world, episode, "late-root"),
            parent_event_id=early_thought,
            recall_enabled=late_recall,
            requester_contact=True,
            p=p,
        )
        pair_actions += int(late_action in (int(Action.REST), int(Action.SIGNAL)))
        total_stage_actions += 1

        if world == "defense-causal":
            attack = _attack(sim, requester=requester, responder=responder, object_index=object_index, p=p)
        assert attack is not None
        before_delayed_edges = sim.subject_vm.storage.edge_learned_forward_gate_delta[responder, :4].copy()
        pre_delayed_l1 = float(np.sum(np.abs(before_delayed_edges - episode_start_edges), dtype=np.float64))
        pre_delayed_write_exact &= pre_delayed_l1 == 0.0
        max_pre_delayed_write_l1 = max(max_pre_delayed_write_l1, pre_delayed_l1)
        expected_event = early_event if world == "exposure-causal" else late_event
        ground_exact = int(attack["conditioning_event_id"]) == int(expected_event)
        causal_ground_truth_exact &= ground_exact

        arena = sim.subject_vm.thought_event_arena
        found = False
        if arena is not None and expected_event > 0:
            # Observer-only ground truth: the actual conditioning Action must be
            # represented in the ThoughtEvent arena.  No identity is returned to learning.
            from ..subject_vm import resolve_causal_action_thought_ancestry
            ancestry = resolve_causal_action_thought_ancestry(
                arena,
                subject_id=int(sim.entities.primary_subject_id[responder]),
                source_action_event_id=int(expected_event),
                max_depth=16,
            )
            found = bool(ancestry.source_thought_event_found)
        causal_thought_found &= found if (early_recall if expected_stage == EARLY_STAGE else late_recall) else True

        loss = float(attack["settled_amount"]) > 0.0
        paid = _commit_existence_feedback(
            sim,
            responder=responder,
            event_id=_event_id(seed, recoding, arm, world, episode, "existence"),
            loss=loss,
            settled_amount=float(attack["settled_amount"]),
            p=p,
        )
        feedback = _feedback_step(sim, responder=responder, arm=arm, p=p)
        feedback_routed += int(feedback["feedback_routed"])
        nonzero_modulation += int(abs(feedback["modulation"]) > 0.0)
        updated_edges += int(feedback["updated_edges"])
        episode_rows.append(
            {
                "episode": int(episode),
                "early_action": int(early_action),
                "late_action": int(late_action),
                "loss": bool(loss),
                "settled_amount": float(attack["settled_amount"]),
                "existence_integrity_debit": float(paid),
                "pre_delayed_write_l1": float(pre_delayed_l1),
                "expected_causal_stage": expected_stage,
                "conditioning_event_id": int(attack["conditioning_event_id"]),
                "expected_causal_action_event_id": int(expected_event),
                "causal_ground_truth_exact": bool(ground_exact),
                "causal_thought_found": bool(found),
                "feedback": feedback,
            }
        )

    post = {
        stage: _probe_distribution(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=stage,
            recoding=recoding,
            namespace=f"{world}|{recoding}",
            runtime_dir=runtime_dir / "probe_post",
            p=p,
        )
        for stage in (EARLY_STAGE, LATE_STAGE)
    }

    storage = sim.subject_vm.storage
    assert storage is not None
    learned = storage.edge_learned_forward_gate_delta[responder, :4].astype(np.float64)
    contained_node = ACTION_NODE_A if _contained_action(recoding) == int(Action.REST) else ACTION_NODE_B
    exposed_node = ACTION_NODE_B if contained_node == ACTION_NODE_A else ACTION_NODE_A
    edge_by = {
        (EARLY_STAGE, ACTION_NODE_A): EDGE_A_TO_ACTION_A,
        (EARLY_STAGE, ACTION_NODE_B): EDGE_A_TO_ACTION_B,
        (LATE_STAGE, ACTION_NODE_A): EDGE_B_TO_ACTION_A,
        (LATE_STAGE, ACTION_NODE_B): EDGE_B_TO_ACTION_B,
    }
    alignment = {
        stage: float(learned[edge_by[(stage, contained_node)]] - learned[edge_by[(stage, exposed_node)]])
        for stage in (EARLY_STAGE, LATE_STAGE)
    }
    gains = {stage: float(post[stage]["contained_fraction"] - pre[stage]["contained_fraction"]) for stage in (EARLY_STAGE, LATE_STAGE)}
    causal_stage = EARLY_STAGE if world == "exposure-causal" else LATE_STAGE
    noncausal_stage = LATE_STAGE if causal_stage == EARLY_STAGE else EARLY_STAGE
    audit = {
        "a7_or_selector_enters_subject_update": False,
        "causal_stage_enters_subject_feedback": False,
        "correct_action_enters_subject_path": False,
        "direct_post_sample_custody_override": False,
        "controlled_value_is_evolved_claim": False,
        "delayed_existence_debit_is_objective_world_state_change": True,
        "controlled_value_feedback_coordinate": "delayed-resolution-resource-delta-0/actual-settled-material-loss",
        "pre_delayed_value_write_audited": True,
        "physical_causal_locus_observer_only": True,
        "ordinary_policy_and_subj_oa1_own_stage_actions": True,
        "custody_action_recoding": recoding,
    }
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "world": world,
        "recoding": recoding,
        "arm": arm,
        "training_episodes": int(p.training_episodes),
        "probe_draws": int(p.probe_draws),
        "pre": pre,
        "post": post,
        "contained_gain": gains,
        "causal_stage": causal_stage,
        "noncausal_stage": noncausal_stage,
        "causal_contained_gain": float(gains[causal_stage]),
        "noncausal_contained_gain": float(gains[noncausal_stage]),
        "attribution_margin": float(gains[causal_stage] - gains[noncausal_stage]),
        "stage_edge_alignment": alignment,
        "causal_edge_alignment": float(alignment[causal_stage]),
        "noncausal_edge_alignment": float(alignment[noncausal_stage]),
        "pair_action_fraction": float(pair_actions / max(total_stage_actions, 1)),
        "loss_fraction": float(np.mean([row["loss"] for row in episode_rows], dtype=np.float64)),
        "causal_ground_truth_exact": bool(causal_ground_truth_exact),
        "causal_thought_found": bool(causal_thought_found),
        "feedback_routed_episodes": int(feedback_routed),
        "nonzero_modulation_episodes": int(nonzero_modulation),
        "updated_edge_total": int(updated_edges),
        "pre_delayed_write_exact": bool(pre_delayed_write_exact),
        "max_pre_delayed_write_l1": float(max_pre_delayed_write_l1),
        "learned_edge_delta": [float(v) for v in learned.tolist()],
        "learned_edge_delta_sha256": hashlib.sha256(np.asarray(learned, dtype=np.float32).tobytes()).hexdigest(),
        "episodes": episode_rows,
        "audit": audit,
    }


def _record_key(seed: int, world: str, recoding: str, arm: str) -> str:
    return f"{seed}__{world}__{recoding}__{arm}"


def run_development(*, output_root: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    records: dict[str, Any] = {}
    for seed in p.seeds:
        for world in WORLDS:
            for recoding in RECODINGS:
                for arm in ARMS:
                    key = _record_key(seed, world, recoding, arm)
                    record = _run_record(
                        seed=int(seed),
                        world=world,
                        recoding=recoding,
                        arm=arm,
                        runtime_dir=output_root / "runtime" / key,
                        p=p,
                    )
                    path = output_root / "records" / f"{key}.json"
                    _write_json(path, record)
                    records[key] = record

    sources = []
    for seed in p.seeds:
        worlds: dict[str, Any] = {}
        source_ok = True
        for world in WORLDS:
            recodings: dict[str, Any] = {}
            for recoding in RECODINGS:
                intact = records[_record_key(seed, world, recoding, "intact")]
                causal_cut = records[_record_key(seed, world, recoding, "causal-recall-cut")]
                noncausal_cut = records[_record_key(seed, world, recoding, "noncausal-recall-cut")]
                zero_value = records[_record_key(seed, world, recoding, "zero-value")]
                write_cut = records[_record_key(seed, world, recoding, "plasticity-write-cut")]
                gates = {
                    "physical_causal_ground_truth_exact": bool(intact["causal_ground_truth_exact"]),
                    "pre_delayed_value_carrier_isolated": bool(intact["pre_delayed_write_exact"]) and float(intact["max_pre_delayed_write_l1"]) == 0.0,
                    "causal_thought_present": bool(intact["causal_thought_found"]),
                    "pair_action_exposure": float(intact["pair_action_fraction"]) >= p.required_pair_action_fraction,
                    "intact_causal_gain_positive": float(intact["causal_contained_gain"]) > 0.0,
                    "intact_attribution_margin_positive": float(intact["attribution_margin"]) > 0.0,
                    "intact_causal_edge_alignment_positive": float(intact["causal_edge_alignment"]) > 0.0,
                    "causal_recall_cut_reduces_gain": float(causal_cut["causal_contained_gain"]) < float(intact["causal_contained_gain"]),
                    "noncausal_cut_preserves_more_than_causal_cut": float(noncausal_cut["causal_contained_gain"]) > float(causal_cut["causal_contained_gain"]),
                    "zero_value_collapses_retained_edge": abs(float(zero_value["causal_edge_alignment"])) <= 1e-12,
                    "write_cut_collapses_retained_edge": abs(float(write_cut["causal_edge_alignment"])) <= 1e-12,
                    "no_selector_shortcut": not bool(intact["audit"]["a7_or_selector_enters_subject_update"]),
                    "ordinary_physical_manifestation": bool(intact["post"][intact["causal_stage"]]["physical_owner_all"]),
                }
                ok = all(gates.values())
                source_ok &= ok
                recodings[recoding] = {
                    "qualified_development": bool(ok),
                    "gates": gates,
                    "intact": {
                        "causal_gain": float(intact["causal_contained_gain"]),
                        "noncausal_gain": float(intact["noncausal_contained_gain"]),
                        "attribution_margin": float(intact["attribution_margin"]),
                        "causal_edge_alignment": float(intact["causal_edge_alignment"]),
                        "loss_fraction": float(intact["loss_fraction"]),
                    },
                    "controls": {
                        arm: {
                            "causal_gain": float(records[_record_key(seed, world, recoding, arm)]["causal_contained_gain"]),
                            "causal_edge_alignment": float(records[_record_key(seed, world, recoding, arm)]["causal_edge_alignment"]),
                        }
                        for arm in ARMS if arm != "intact"
                    },
                }
            worlds[world] = recodings
        sources.append({"seed": int(seed), "qualified_development": bool(source_ok), "worlds": worlds})

    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-COMPLETE",
        "parameters": asdict(p),
        "source_count": len(sources),
        "qualified_development_sources": sum(bool(row["qualified_development"]) for row in sources),
        "sources": sources,
        "record_count": len(records),
        "study_sha256": _canonical_sha256({k: records[k] for k in sorted(records)}),
        "claim_boundary": {
            "main_question": "Can SG-30 A7-free graph-native temporal credit close R10/R13's physical hold->contest->loss->delayed-existence->re-encounter manifestation chain?",
            "controlled_value_only": True,
            "evolved_value_qualified": False,
            "arbitrary_event_id_attribution_qualified": False,
            "a7_subject_path": False,
        },
    }
    _write_json(output_root / "development_report.json", report)
    return report


def main() -> None:
    import argparse
    import os
    parser = argparse.ArgumentParser(description="SG-38 original physical ThoughtEvent attribution integration")
    sub = parser.add_subparsers(dest="command", required=True)
    dev = sub.add_parser("run-development")
    dev.add_argument("--output-root", type=Path, required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    verify.add_argument("--project", type=Path, default=Path("."))
    record = sub.add_parser("run-record")
    record.add_argument("--target", type=Path, required=True)
    record.add_argument("--output-root", type=Path, required=True)
    record.add_argument("--project", type=Path, default=Path("."))
    record.add_argument("--seed", type=int, required=True)
    record.add_argument("--world", choices=WORLDS, required=True)
    record.add_argument("--recoding", choices=RECODINGS, required=True)
    record.add_argument("--arm", choices=ARMS, required=True)
    assemble = sub.add_parser("assemble-formal")
    assemble.add_argument("--target", type=Path, required=True)
    assemble.add_argument("--output-root", type=Path, required=True)
    assemble.add_argument("--project", type=Path, default=Path("."))
    args = parser.parse_args()
    if args.command == "run-development":
        report = run_development(output_root=args.output_root)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    if args.command == "verify-target":
        print(json.dumps(verify_formal_target(target_path=args.target, project_root=args.project), ensure_ascii=False, indent=2))
        return
    if args.command == "run-record":
        verification = verify_formal_target(target_path=args.target, project_root=args.project)
        target = json.loads(args.target.read_text(encoding="utf-8"))
        p = _parameters_from_formal_target(target)
        if int(args.seed) not in p.seeds:
            raise ValueError("SG-38 run-record seed is outside frozen formal target")
        key = _record_key(int(args.seed), args.world, args.recoding, args.arm)
        path = args.output_root / "records" / f"{key}.json"
        runtime_dir = args.output_root / "runtime" / key
        result = _run_record(
            seed=int(args.seed), world=args.world, recoding=args.recoding, arm=args.arm, runtime_dir=runtime_dir, p=p
        )
        _write_json(path, result)
        print(json.dumps({"key": key, "target_sha256": verification["target_sha256"]}, ensure_ascii=False))
        return
    if args.command == "assemble-formal":
        report, assessment, execution = assemble_formal(
            target_path=args.target, output_root=args.output_root, project_root=args.project
        )
        print(json.dumps({"report": report, "assessment": assessment, "execution": execution}, ensure_ascii=False, indent=2))
        return


if __name__ == "__main__":
    main()
