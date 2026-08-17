"""PRED-SV0 study-only selection-derived value -> candidate-local Action preference.

This component adds no shared runtime mechanism.  It composes three already
qualified owners:

* frozen SG-57 whole-population hereditary ``resource0`` modulation-gate signs;
* existing PRED-CI0 graph-owned read-only candidate interpretation; and
* existing ordinary candidate-local output ports + ParametricPolicy residual.

Every candidate interpretation is routed only to that candidate's own canonical
Action coordinate.  No sign->Action lookup, winner, comparator, utility/Q table
or correct-Action label enters the runtime.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from ..subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SubjectVMPredictionCandidateProjectionBatch,
)
from ..subject_vm.activation import execute_activation
from . import subject_vm_prediction_candidate_interpretation_pci0 as pci0
from . import subject_vm_prediction_relation_action_routing_par0 as par0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-SV0"
TARGET_SCHEMA = "se-subject-vm-pred-sv0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-sv0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-sv0-development-report-v1"
DEVELOPMENT_SEEDS = (68901, 68902, 68903, 68904, 68905, 68906, 68907, 68908)
RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
ACTION_A = int(Action.REST)
ACTION_B = int(Action.MOVE_RESOURCE)
OUTPUT_NODE_A = 8
OUTPUT_NODE_B = 9
INPUT_PORT_A = 2
INPUT_PORT_B = 3
CARRIER_FIXTURE = "studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/frozen/sg57_final_population_carriers.json"
BASE_CONFIG = par0.BASE_CONFIG


@dataclass(frozen=True)
class Parameters:
    output_gate: float = 6.0
    cut_abs_max: float = 1.0e-7
    logit_abs_error_max: float = 1.0e-6
    interpretation_abs_error_max: float = 1.0e-6
    source_preference_margin_min: float = 0.1
    supported_source_min: int = 8

    def validate(self) -> None:
        if self.output_gate != 6.0:
            raise ValueError("PRED-SV0 frozen output gate changed")
        if self.cut_abs_max != 1.0e-7 or self.logit_abs_error_max != 1.0e-6:
            raise ValueError("PRED-SV0 frozen routing tolerances changed")
        if self.interpretation_abs_error_max != 1.0e-6:
            raise ValueError("PRED-SV0 frozen interpretation tolerance changed")
        if self.source_preference_margin_min != 0.1:
            raise ValueError("PRED-SV0 frozen source preference margin changed")
        if self.supported_source_min != 8:
            raise ValueError("PRED-SV0 frozen source support count changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _fixture(project: Path) -> dict[str, Any]:
    doc = json.loads((project / CARRIER_FIXTURE).read_text(encoding="utf-8"))
    if doc.get("schema") != "se-sg57-frozen-final-population-carriers-v1":
        raise ValueError("PRED-SV0 SG-57 carrier fixture schema mismatch")
    if not bool(doc.get("source_sg57_formal_qualified")):
        raise ValueError("PRED-SV0 requires formally qualified SG-57 source fixture")
    sources = doc.get("sources", [])
    if len(sources) != 8:
        raise ValueError("PRED-SV0 requires all eight frozen SG-57 sources")
    for source in sources:
        population = source.get("final_population", [])
        if not population:
            raise ValueError("PRED-SV0 frozen SG-57 source has empty final population")
        indices = [int(x["population_index"]) for x in population]
        if indices != list(range(len(population))):
            raise ValueError("PRED-SV0 frozen SG-57 population indices are not canonical")
    return doc


def _source_manifest(project: Path) -> list[dict[str, Any]]:
    doc = _fixture(project)
    result: list[dict[str, Any]] = []
    for index, source in enumerate(doc["sources"]):
        gates = [float(x["resource0_hereditary_modulation_gate"]) for x in source["final_population"]]
        result.append(
            {
                "source_index": int(index),
                "selection_seed": int(source["selection_seed"]),
                "original_physical_seed": int(source["original_physical_seed"]),
                "population_count": len(gates),
                "positive_count": sum(x > 0.0 for x in gates),
                "negative_count": sum(x < 0.0 for x in gates),
                "zero_count": sum(x == 0.0 for x in gates),
                "gate_sum": float(sum(gates)),
                "sign_sum": int(sum(1 if x > 0.0 else -1 if x < 0.0 else 0 for x in gates)),
            }
        )
    return result


def target_payload(*, project: Path | None = None) -> dict[str, Any]:
    p = Parameters(); p.validate()
    source_manifest = None if project is None else _source_manifest(project)
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "source_assignment": "development seed index maps one-to-one to frozen SG-57 source index 0..7",
        "carrier_fixture": CARRIER_FIXTURE,
        "carrier_fixture_sha256": None if project is None else _sha256_file(project / CARRIER_FIXTURE),
        "source_manifest": source_manifest,
        "actions": {"candidate_a": ACTION_A, "candidate_b": ACTION_B},
        "candidate_recodings": {
            "a0_plus": {str(ACTION_A): 1.0, str(ACTION_B): -1.0},
            "a1_plus": {str(ACTION_A): -1.0, str(ACTION_B): 1.0},
        },
        "parameters": asdict(p),
        "protocol": {
            "population_rule": "use every final_population carrier from the assigned frozen SG-57 source exactly once and equal-weighted; no donor filtering or magnitude weighting",
            "value_owner": "only the frozen hereditary resource0 node_modulation_gate sign; single-node graph-owned readout normalization intentionally removes magnitude",
            "candidate_interpretation": "existing PRED-CI0 isolated candidate clone; candidate resource0 Objective-Fact only; ordinary context contribution cut to zero",
            "candidate_local_routing": "A0 interpretation routes only to canonical A0 output coordinate; A1 interpretation routes only to canonical A1 output coordinate",
            "policy": "existing ParametricPolicy with zero genetic strategy and no knowledge plan; SubjectVM residual only",
            "controls": ["reciprocal Action recoding", "carrier-sign-flip", "all-zero-carrier", "output-cut", "candidate-port-swap"],
            "observer_isolation": "correct/preferred Action is derived only offline from recoding and frozen carrier sign; no winner/correct label enters runtime",
            "sampling": "policy probabilities are primary; categorical sample may be recorded but is not a support gate",
            "read_only": "candidate interpretation/routing uses disposable clones and must leave the source runtime exact-equal",
        },
        "stop_conditions": [
            "Stop if a new shared SubjectVM/runtime/config/storage/checkpoint/policy owner is required.",
            "Stop if any SG-57 final carrier is dropped or selected by sign, magnitude, fitness, lineage or physical outcome.",
            "Stop if a correct-Action/winner/preference label, sign->Action lookup, comparator, argmax owner, utility/Q scalar or fitness observer enters runtime.",
            "Stop if reciprocal recoding fails to exchange the candidate-local policy preference for nonzero carriers.",
            "Stop if zero carrier or all-zero control produces unequal A0/A1 candidate-local residuals under the zero-genetic/no-knowledge policy control.",
            "Stop if carrier-sign-flip does not reverse source-level preference, output-cut is non-null, or candidate-port-swap fails to exchange Action coordinates.",
            "Stop if source fixture/live SubjectVM state changes or paired genetic/knowledge logits differ.",
            "Even if positive, do not infer a general value system, intrinsic reward, context-general preference, winner/Q/planning, new selection result, or TOPO-T0.",
        ],
        "support_conditions": [
            "All final-alive carriers from all eight frozen SG-57 sources are consumed exactly once per reciprocal recoding and carrier metadata/counts match the frozen fixture.",
            "For each nonzero carrier, graph-owned candidate interpretation sign equals carrier_sign * candidate_resource0; zero carrier is exact-neutral.",
            "Candidate-local routed SubjectVM residual equals interpretation*output_gate on the candidate's own Action coordinate and ParametricPolicy subject_vm_logits match routed potentials.",
            "Reciprocal Action recoding swaps the preferred candidate identity for every nonzero carrier; no fixed A0/A1 preference is permitted.",
            "Within every source, equal-weighted intact mean probability margin favors the +resource0 candidate under both reciprocal recodings by at least 0.1; carrier-sign-flip reverses both margins; all-zero is exact-neutral.",
            "Output-cut is exact-null and candidate-port-swap exchanges only A0/A1 routed coordinates while preserving candidate interpretations.",
            "Genetic/knowledge logits remain paired exact and source live state remains exact-equal.",
            "All 8/8 frozen SG-57 sources satisfy the gates; this is composition evidence only, not new selection evidence.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "no new selection/outcome exposure; uses frozen SG-57 selected carriers and controlled candidate facts",
            "B_owner_missing": "no missing owner assumed; SG-57 value carrier, PRED-CI0 interpretation and existing Action route are already qualified",
            "C_value_system_absent": "general value system remains absent; only bounded SG-57 resource0 sign semantics are admitted",
            "D_selection_pressure_insufficient": "no new selection; whole frozen SG-57 population is retained without cherry-pick",
            "E_task_not_identifiable": "reciprocal recoding, sign-flip, zero, output-cut, port-swap, whole-pop aggregation and raw-state equality separate semantic sign from Action label and route mechanics",
        },
        "claim_boundary": "bounded existing-mechanism composition only: frozen SG-57 selection-derived hereditary resource0 sign semantics can be read through existing candidate interpretation and candidate-local Action routing to produce selection-consistent ordinary Action probability preference under reciprocal recoding; no general value system, reward, winner/ranking/Q, autonomous optimal control, planning, new selection result or topology learning",
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/candidate_interpretation.py",
    "src/se/subject_vm/activation.py",
    "src/se/policy.py",
    "src/se/experiments/subject_vm_prediction_candidate_interpretation_pci0.py",
    "src/se/experiments/subject_vm_prediction_relation_action_routing_par0.py",
    "src/se/experiments/subject_vm_prediction_selection_value_action_psv0.py",
    "tests/test_subject_vm_prediction_selection_value_action_experiment.py",
    "studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/owner_audit.json",
    "docs/迭代/v0.193_PRED_SV0_选择来源价值到候选Action偏好.md",
    CARRIER_FIXTURE,
    BASE_CONFIG,
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload(project=project)
    payload["source_identity"] = [
        {"path": path, "sha256": _sha256_file(project / path)} for path in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    if doc.get("schema") != TARGET_SCHEMA:
        raise ValueError("PRED-SV0 target schema mismatch")
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-SV0 canonical SHA mismatch")
    expected = target_payload(project=project)
    for key in (
        "stage", "evidence_class", "development_seeds", "source_assignment", "carrier_fixture",
        "carrier_fixture_sha256", "source_manifest", "actions", "candidate_recodings", "parameters",
        "protocol", "stop_conditions", "support_conditions", "a_e_competing_explanations",
        "claim_boundary", "formal_evidence",
    ):
        if doc.get(key) != expected.get(key):
            raise ValueError(f"PRED-SV0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [x.get("path") for x in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-SV0 source identity path set changed")
    for item in identities:
        if _sha256_file(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-SV0 source identity changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def _candidate_batch(*, tick: int, a0_resource0: float, a1_resource0: float) -> SubjectVMPredictionCandidateProjectionBatch:
    feasible = np.zeros((1, SUBJECT_VM_FEEDBACK_ACTION_WIDTH), dtype=bool)
    feasible[0, ACTION_A] = True
    feasible[0, ACTION_B] = True
    values = np.zeros((1, SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
    values[0, ACTION_A, RESOURCE0_FACT] = np.float32(a0_resource0)
    values[0, ACTION_B, RESOURCE0_FACT] = np.float32(a1_resource0)
    active = np.zeros((1, SUBJECT_VM_FEEDBACK_ACTION_WIDTH), dtype=np.int16)
    active[0, ACTION_A] = np.int16(1)
    active[0, ACTION_B] = np.int16(1)
    return SubjectVMPredictionCandidateProjectionBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.arange(SUBJECT_VM_FEEDBACK_ACTION_WIDTH, dtype=np.int16),
        feasible=feasible,
        active_path_count=active,
        values=values,
    )


def _runtime_for_carrier(gate: float):
    runtime = pci0._runtime()
    pci0._configure_interpretation_scaffold(runtime, seed=1)
    assert runtime.storage is not None
    s = runtime.storage
    # PRED-SV0 admits only frozen resource0 semantics.  Remove the controlled
    # CI0 context term, keep ordinary fact routing, and overwrite only the
    # already-qualified graph-owned modulation carrier with the frozen value.
    s.edge_forward_gate[0, pci0.INTERP_CONTEXT_EDGE] = np.float32(0.0)
    s.edge_learned_forward_gate_delta[0, pci0.INTERP_CONTEXT_EDGE] = np.float32(0.0)
    s.node_modulation_gate[0, pci0.INTERP_READOUT_NODE] = np.float32(gate)
    s.validate_internal()
    return runtime


def _interpret(*, gate: float, a0_resource0: float, a1_resource0: float, tick: int) -> tuple[list[float], dict[str, Any], dict[str, Any]]:
    runtime = _runtime_for_carrier(gate)
    before = pci0._raw_live_snapshot(runtime)
    candidates = _candidate_batch(tick=tick, a0_resource0=a0_resource0, a1_resource0=a1_resource0)
    batch = runtime.interpret_prediction_candidates(
        np.asarray([0], dtype=np.int32),
        input_values=pci0._inputs((0.0, 0.0)),
        tick=int(tick),
        candidates=candidates,
    )
    after = pci0._raw_live_snapshot(runtime)
    return [float(x) for x in batch.values[0].tolist()], before, after


def _route_candidate_local(
    *, scores: list[float], tick: int, output_gate: float, cut: bool = False, swap_ports: bool = False
) -> tuple[list[float], dict[str, Any], dict[str, Any]]:
    runtime = _runtime_for_carrier(0.0)
    before = pci0._raw_live_snapshot(runtime)
    sandbox = runtime.clone()
    assert sandbox.storage is not None
    s = sandbox.storage
    nodes = (OUTPUT_NODE_A, OUTPUT_NODE_B)
    s.node_expressed[0, list(nodes)] = True
    s.node_operator_id[0, list(nodes)] = np.uint16(OP_LINEAR)
    s.node_activation_phase[0, list(nodes)] = np.uint16(0)
    s.node_input_port[0, OUTPUT_NODE_A] = np.int16(INPUT_PORT_A)
    s.node_input_port[0, OUTPUT_NODE_B] = np.int16(INPUT_PORT_B)
    s.node_input_gate[0, list(nodes)] = np.float32(1.0)
    ports = (ACTION_B, ACTION_A) if swap_ports else (ACTION_A, ACTION_B)
    s.node_output_port[0, OUTPUT_NODE_A] = np.int16(ports[0])
    s.node_output_port[0, OUTPUT_NODE_B] = np.int16(ports[1])
    s.node_output_gate[0, list(nodes)] = np.float32(0.0 if cut else output_gate)
    s.validate_internal()
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, INPUT_PORT_A] = np.float32(scores[ACTION_A])
    inputs[0, INPUT_PORT_B] = np.float32(scores[ACTION_B])
    activation = execute_activation(
        s,
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=int(tick),
        output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    )
    after = pci0._raw_live_snapshot(runtime)
    return [float(x) for x in activation.action_potentials[0].tolist()], before, after


def _policy_payload(potentials: list[float], *, seed: int, tick: int) -> dict[str, Any]:
    decision = par0._policy_decision(np.asarray([potentials], dtype=np.float32), seed=int(seed), tick=int(tick))
    return par0._decision_payload(decision)


def _expected_scores(gate: float, a0_resource0: float, a1_resource0: float) -> tuple[float, float]:
    sign = 1.0 if gate > 0.0 else -1.0 if gate < 0.0 else 0.0
    return sign * float(a0_resource0), sign * float(a1_resource0)


def _arm(*, gate: float, recoding: tuple[float, float], seed: int, tick: int, output_gate: float, cut: bool = False, swap_ports: bool = False) -> dict[str, Any]:
    scores, interp_before, interp_after = _interpret(
        gate=gate, a0_resource0=recoding[0], a1_resource0=recoding[1], tick=tick
    )
    potentials, route_before, route_after = _route_candidate_local(
        scores=scores, tick=tick + 1, output_gate=output_gate, cut=cut, swap_ports=swap_ports
    )
    policy = _policy_payload(potentials, seed=seed, tick=tick + 2)
    return {
        "carrier_gate": float(gate),
        "candidate_resource0": [float(recoding[0]), float(recoding[1])],
        "interpretation": scores,
        "action_potentials": potentials,
        "policy": policy,
        "interpretation_live_before": interp_before,
        "interpretation_live_after": interp_after,
        "route_live_before": route_before,
        "route_live_after": route_after,
    }


def _carrier_gates(arm: dict[str, Any], p: Parameters) -> dict[str, bool]:
    gate = float(arm["carrier_gate"])
    rec = [float(x) for x in arm["candidate_resource0"]]
    scores = [float(x) for x in arm["interpretation"]]
    potentials = np.asarray(arm["action_potentials"], dtype=np.float64)
    policy = arm["policy"]
    expected = _expected_scores(gate, rec[0], rec[1])
    expected_p = np.zeros(SUBJECT_VM_FEEDBACK_ACTION_WIDTH, dtype=np.float64)
    expected_p[ACTION_A] = expected[0] * p.output_gate
    expected_p[ACTION_B] = expected[1] * p.output_gate
    return {
        "interpretation_matches_carrier_sign": bool(
            abs(scores[ACTION_A] - expected[0]) <= p.interpretation_abs_error_max
            and abs(scores[ACTION_B] - expected[1]) <= p.interpretation_abs_error_max
        ),
        "candidate_local_residual": bool(np.max(np.abs(potentials - expected_p)) <= p.logit_abs_error_max),
        "subject_vm_logits_exact": bool(
            np.max(np.abs(np.asarray(policy["subject_vm_logits"], dtype=np.float64) - potentials)) <= p.logit_abs_error_max
        ),
        "genetic_logits_zero": bool(np.count_nonzero(np.asarray(policy["genetic_logits"], dtype=np.float64)) == 0),
        "knowledge_logits_zero": bool(np.count_nonzero(np.asarray(policy["knowledge_logits"], dtype=np.float64)) == 0),
        "live_state_exact": bool(
            arm["interpretation_live_before"] == arm["interpretation_live_after"]
            and arm["route_live_before"] == arm["route_live_after"]
        ),
    }


def _prob_margin(arm: dict[str, Any]) -> float:
    probs = arm["policy"]["categorical_probabilities"]
    return float(probs[ACTION_A]) - float(probs[ACTION_B])


def _build_record(*, project: Path, source_index: int, seed: int, target_sha256: str = "SMOKE") -> dict[str, Any]:
    p = Parameters(); p.validate()
    fixture = _fixture(project)
    source = fixture["sources"][int(source_index)]
    population = source["final_population"]
    recodings = {"a0_plus": (1.0, -1.0), "a1_plus": (-1.0, 1.0)}
    carriers: list[dict[str, Any]] = []
    base_tick = 2_000_000 + int(seed) * 1000
    for carrier_index, carrier in enumerate(population):
        gate = float(carrier["resource0_hereditary_modulation_gate"])
        entry: dict[str, Any] = {
            "population_index": int(carrier["population_index"]),
            "entity_id": int(carrier["entity_id"]),
            "subject_id": int(carrier["lineage_subject_id"]),
            "generation": int(carrier["generation"]),
            "hereditary_readout_vector_sha256": str(carrier["hereditary_readout_vector_sha256"]),
            "carrier_gate": gate,
            "recodings": {},
        }
        for rec_index, (name, recoding) in enumerate(recodings.items()):
            tick = base_tick + carrier_index * 100 + rec_index * 10
            intact = _arm(gate=gate, recoding=recoding, seed=seed, tick=tick, output_gate=p.output_gate)
            sign_flip = _arm(gate=-gate, recoding=recoding, seed=seed, tick=tick + 3, output_gate=p.output_gate)
            zero = _arm(gate=0.0, recoding=recoding, seed=seed, tick=tick + 6, output_gate=p.output_gate)
            cut = _arm(gate=gate, recoding=recoding, seed=seed, tick=tick + 9, output_gate=p.output_gate, cut=True)
            swap = _arm(gate=gate, recoding=recoding, seed=seed, tick=tick + 12, output_gate=p.output_gate, swap_ports=True)
            intact_gates = _carrier_gates(intact, p)
            entry["recodings"][name] = {
                "intact": intact,
                "carrier_sign_flip": sign_flip,
                "all_zero_carrier": zero,
                "output_cut": cut,
                "candidate_port_swap": swap,
                "intact_gates": intact_gates,
                "intact_margin": _prob_margin(intact),
                "sign_flip_margin": _prob_margin(sign_flip),
                "zero_margin": _prob_margin(zero),
            }
        carriers.append(entry)

    margins = {
        name: {
            "intact_mean": float(np.mean([c["recodings"][name]["intact_margin"] for c in carriers])),
            "sign_flip_mean": float(np.mean([c["recodings"][name]["sign_flip_margin"] for c in carriers])),
            "zero_mean": float(np.mean([c["recodings"][name]["zero_margin"] for c in carriers])),
        }
        for name in recodings
    }
    gates_raw = [float(c["carrier_gate"]) for c in carriers]
    fixture_exact = [int(c["population_index"]) for c in carriers] == list(range(len(population)))
    per_carrier_mechanism = all(
        all(all(rc["intact_gates"].values()) for rc in c["recodings"].values()) for c in carriers
    )
    reciprocal_per_nonzero = all(
        (
            abs(float(c["carrier_gate"])) <= p.cut_abs_max
            or (
                np.sign(c["recodings"]["a0_plus"]["intact_margin"]) == np.sign(c["carrier_gate"])
                and np.sign(c["recodings"]["a1_plus"]["intact_margin"]) == -np.sign(c["carrier_gate"])
            )
        )
        for c in carriers
    )
    signflip_carrier = all(
        all(
            abs(float(rc["carrier_sign_flip"]["policy"]["categorical_probabilities"][ACTION_A])
                - float(rc["intact"]["policy"]["categorical_probabilities"][ACTION_B])) <= p.logit_abs_error_max
            and abs(float(rc["carrier_sign_flip"]["policy"]["categorical_probabilities"][ACTION_B])
                - float(rc["intact"]["policy"]["categorical_probabilities"][ACTION_A])) <= p.logit_abs_error_max
            for rc in c["recodings"].values()
        )
        for c in carriers
    )
    controls = all(
        all(
            max(abs(float(x)) for x in rc["output_cut"]["action_potentials"]) <= p.cut_abs_max
            and abs(float(rc["zero_margin"])) <= p.cut_abs_max
            and abs(float(rc["candidate_port_swap"]["action_potentials"][ACTION_A]) - float(rc["intact"]["action_potentials"][ACTION_B])) <= p.logit_abs_error_max
            and abs(float(rc["candidate_port_swap"]["action_potentials"][ACTION_B]) - float(rc["intact"]["action_potentials"][ACTION_A])) <= p.logit_abs_error_max
            for rc in c["recodings"].values()
        )
        for c in carriers
    )
    source_pref = (
        margins["a0_plus"]["intact_mean"] >= p.source_preference_margin_min
        and margins["a1_plus"]["intact_mean"] <= -p.source_preference_margin_min
        and margins["a0_plus"]["sign_flip_mean"] <= -p.source_preference_margin_min
        and margins["a1_plus"]["sign_flip_mean"] >= p.source_preference_margin_min
        and abs(margins["a0_plus"]["zero_mean"]) <= p.cut_abs_max
        and abs(margins["a1_plus"]["zero_mean"]) <= p.cut_abs_max
    )
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "source_index": int(source_index),
        "selection_seed": int(source["selection_seed"]),
        "original_physical_seed": int(source["original_physical_seed"]),
        "population_count": len(carriers),
        "positive_count": sum(x > 0.0 for x in gates_raw),
        "negative_count": sum(x < 0.0 for x in gates_raw),
        "zero_count": sum(x == 0.0 for x in gates_raw),
        "gate_sum": float(sum(gates_raw)),
        "sign_sum": int(sum(1 if x > 0.0 else -1 if x < 0.0 else 0 for x in gates_raw)),
        "carriers": carriers,
        "source_margins": margins,
        "gates": {
            "fixture_population_exact": bool(fixture_exact),
            "whole_population_retained": bool(len(carriers) == len(population)),
            "per_carrier_existing_route": bool(per_carrier_mechanism),
            "reciprocal_recoding_nonzero": bool(reciprocal_per_nonzero),
            "carrier_sign_flip": bool(signflip_carrier),
            "zero_cut_port_controls": bool(controls),
            "source_population_preference": bool(source_pref),
        },
    }
    record["supported"] = bool(all(record["gates"].values()))
    record["record_sha256"] = _record_sha(record)
    return record


def run_record(*, project: Path, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS:
        raise ValueError("PRED-SV0 seed is not frozen")
    source_index = DEVELOPMENT_SEEDS.index(int(seed))
    if int(target["development_seeds"][source_index]) != int(seed):
        raise ValueError("PRED-SV0 target seed assignment mismatch")
    return _build_record(project=project, source_index=source_index, seed=int(seed), target_sha256=target["canonical_sha256"])


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8")); p = Parameters(**doc["parameters"]); p.validate()
    records = []
    for source_index, seed in enumerate(doc["development_seeds"]):
        rec = json.loads((input_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = rec.pop("record_sha256")
        if _record_sha(rec) != digest:
            raise ValueError(f"PRED-SV0 record SHA mismatch for seed {seed}")
        rec["record_sha256"] = digest
        if rec["target_sha256"] != doc["canonical_sha256"] or int(rec["source_index"]) != int(source_index):
            raise ValueError("PRED-SV0 record identity mismatch")
        records.append(rec)
    supported = sum(bool(r["supported"]) for r in records)
    report = {
        "schema": REPORT_SCHEMA,
        "target_sha256": doc["canonical_sha256"],
        "record_count": len(records),
        "supported_sources": supported,
        "required_sources": p.supported_source_min,
        "all_supported": bool(supported >= p.supported_source_min and all(bool(r["supported"]) for r in records)),
        "sources": [
            {
                "seed": int(r["seed"]), "source_index": int(r["source_index"]),
                "selection_seed": int(r["selection_seed"]), "population_count": int(r["population_count"]),
                "positive_count": int(r["positive_count"]), "negative_count": int(r["negative_count"]), "zero_count": int(r["zero_count"]),
                "a0_plus_margin": float(r["source_margins"]["a0_plus"]["intact_mean"]),
                "a1_plus_margin": float(r["source_margins"]["a1_plus"]["intact_mean"]),
                "supported": bool(r["supported"]), "record_sha256": r["record_sha256"],
            }
            for r in records
        ],
    }
    report["report_sha256"] = _record_sha(report)
    _write_json(output, report)
    return report


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write-target"); w.add_argument("--project", default="."); w.add_argument("--output", required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--project", default="."); v.add_argument("--target", required=True)
    args = parser.parse_args()
    if args.command == "write-target":
        result = write_target(project=Path(args.project).resolve(), output=Path(args.output).resolve())
    else:
        result = verify_target(project=Path(args.project).resolve(), target=Path(args.target).resolve())
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
