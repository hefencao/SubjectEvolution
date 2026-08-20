"""PRED-LS0: context-dependent learned graph-token request / stop.

This is a bounded component assay.  It does not create a cognitive controller.
Two ordinary context paths feed the already-existing graph-token Shared Recall
request coordinate.  The two request edges are ordinary local-eligibility
carriers.  A request-contingent objective Resource0 consequence is committed as
an ordinary ObjectiveEvent and, one tick later, the existing graph-owned
feedback-plasticity readout updates those prior carriers.

The assay asks whether one subject can learn to keep requesting in the context
where a request has a positive objective consequence and stop requesting in the
context where the same request has a negative consequence.  It deliberately does
not consume the request into an extra microstep; PRED-MS0/MR0 already own request
consumption/scheduling.  Therefore a positive result qualifies the learned
request/stop control carrier only, not useful cognition or natural-task benefit.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..policy import Action
from ..subject_vm import (
    OP_LINEAR,
    OBJECTIVE_EVENT_DELTA_NAMES,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-LS0"
TARGET_SCHEMA = "se-subject-vm-pred-ls0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-ls0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-ls0-development-report-v1"
DEVELOPMENT_SEEDS = (73901, 73902, 73903, 73904, 73905, 73906, 73907, 73908)
CONTEXTS = ("context-a", "context-b")
RECODINGS = ("benefit-a", "benefit-b")
ARMS = ("intact", "eligibility-cut", "consequence-zero")

CONTEXT_A_NODE = 0
CONTEXT_B_NODE = 1
REQUEST_NODE = 2
FEEDBACK_NODE = 3
QUERY_NODE = 4
REQUEST_EDGE_A = 0
REQUEST_EDGE_B = 1
RESOURCE0_RESOLUTION_FACT_INDEX = len(OBJECTIVE_EVENT_DELTA_NAMES)
RESOURCE0_FEEDBACK_PORT = SUBJECT_VM_FEEDBACK_ACTION_WIDTH + RESOURCE0_RESOLUTION_FACT_INDEX


@dataclass(frozen=True)
class Parameters:
    training_episodes: int = 64
    token_width: int = 4
    request_control_coordinate: int = 3
    query_coordinate: int = 0
    request_threshold: float = 0.5
    initial_request_gate: float = 0.6
    plasticity_step_scale: float = 0.25
    edge_delta_clip: float = 0.5
    edge_bound: float = 2.0
    minimum_benefit_token: float = 0.75
    maximum_harm_token: float = 0.49
    minimum_benefit_delta: float = 0.20
    minimum_stop_margin: float = 0.01
    final_window: int = 8

    def validate(self) -> None:
        expected = (64, 4, 3, 0, 0.5, 0.6, 0.25, 0.5, 2.0, 0.75, 0.49, 0.20, 0.01, 8)
        actual = (
            self.training_episodes, self.token_width, self.request_control_coordinate,
            self.query_coordinate, self.request_threshold, self.initial_request_gate,
            self.plasticity_step_scale, self.edge_delta_clip, self.edge_bound,
            self.minimum_benefit_token, self.maximum_harm_token,
            self.minimum_benefit_delta, self.minimum_stop_margin, self.final_window,
        )
        if actual != expected:
            raise ValueError("PRED-LS0 frozen parameters changed")


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(p: Parameters) -> SubjectVMConfig:
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=p.token_width,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=16,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=16,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=2,
                query_similarity_threshold=0.8,
                request_emission=SubjectVMRecallRequestEmissionConfig(
                    schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
                    enabled=True,
                    request_token_port=p.request_control_coordinate,
                    request_threshold=p.request_threshold,
                    query_token_ports=(p.query_coordinate,),
                ),
            ),
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=4.0,
            max_age_ticks=1,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=1,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=2.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            step_scale=p.plasticity_step_scale,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=p.edge_delta_clip,
            node_bias_bound=2.0,
            edge_forward_gate_bound=p.edge_bound,
            max_l1_delta_per_tick=1.0,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(p: Parameters, *, arm: str) -> SubjectVMRuntime:
    rt = SubjectVMRuntime.initialize(
        _config(p),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([93001], dtype=np.uint64),
        subject_ids=np.asarray([94001], dtype=np.uint64),
    )
    s = rt.storage
    assert s is not None
    s.node_expressed[0, :5] = True
    s.node_operator_id[0, :5] = OP_LINEAR
    s.node_activation_period[0, :5] = 1
    s.node_activation_phase[0, CONTEXT_A_NODE] = 0
    s.node_activation_phase[0, CONTEXT_B_NODE] = 0
    s.node_activation_phase[0, FEEDBACK_NODE] = 0
    s.node_activation_phase[0, QUERY_NODE] = 0
    s.node_activation_phase[0, REQUEST_NODE] = 1
    s.node_input_port[0, CONTEXT_A_NODE] = 0
    s.node_input_port[0, CONTEXT_B_NODE] = 1
    s.node_input_gate[0, CONTEXT_A_NODE] = 1.0
    s.node_input_gate[0, CONTEXT_B_NODE] = 1.0
    s.node_bias[0, QUERY_NODE] = 1.0
    s.node_trace_port[0, QUERY_NODE] = np.int16(p.query_coordinate)
    s.node_trace_gate[0, QUERY_NODE] = 1.0
    s.node_trace_port[0, REQUEST_NODE] = np.int16(p.request_control_coordinate)
    s.node_trace_gate[0, REQUEST_NODE] = 1.0
    s.node_feedback_port[0, FEEDBACK_NODE] = np.int16(RESOURCE0_FEEDBACK_PORT)
    s.node_feedback_gate[0, FEEDBACK_NODE] = 1.0
    s.node_modulation_gate[0, FEEDBACK_NODE] = 1.0
    for edge, source in ((REQUEST_EDGE_A, CONTEXT_A_NODE), (REQUEST_EDGE_B, CONTEXT_B_NODE)):
        s.edge_expressed[0, edge] = True
        s.edge_source[0, edge] = np.int32(source)
        s.edge_target[0, edge] = np.int32(REQUEST_NODE)
        s.edge_forward_gate[0, edge] = np.float32(p.initial_request_gate)
        s.edge_bandwidth[0, edge] = np.float32(4.0)
        s.edge_phase_mask[0, edge] = np.uint8(1)
        if arm != "eligibility-cut":
            s.plasticity_flags[0, edge] = LOCAL_ELIGIBILITY_FLAG
            s.edge_eligibility_gate[0, edge] = 1.0
    s.validate_internal()
    return rt


def _input(context: str) -> np.ndarray:
    values = np.zeros((1, 16), dtype=np.float32)
    values[0, 0 if context == "context-a" else 1] = 1.0
    return values


def _event(rt: SubjectVMRuntime, *, tick: int, event_id: int, resource0_delta: float) -> SubjectVMObjectiveEventBatch:
    s = rt.storage
    assert s is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(resource0_delta)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=s.owner_entity_id[[0]].copy(),
        subject_ids=s.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([int(Action.REST)], dtype=np.int16),
        target_subject_ids=np.zeros(1, dtype=np.uint64),
        success=np.asarray([resource0_delta > 0.0], dtype=bool),
        failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([1.0], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _context_order(seed: int, episodes: int) -> list[str]:
    rng = np.random.default_rng(int(seed))
    blocks: list[str] = []
    for _ in range(episodes // 2):
        pair = ["context-a", "context-b"]
        rng.shuffle(pair)
        blocks.extend(pair)
    if len(blocks) != episodes:
        raise ValueError("PRED-LS0 requires even training_episodes")
    return blocks


def _request_payload(result: Any, p: Parameters) -> tuple[bool, float]:
    request = result.emitted_recall_request
    if request is None:
        raise RuntimeError("PRED-LS0 requires graph-token request emission")
    normalized = request.normalized(row_count=1, token_width=p.token_width)
    requested = bool(normalized.requested[0])
    tokens = result.thought_tokens
    if tokens is None:
        raise RuntimeError("PRED-LS0 requires emitted thought token")
    value = float(np.asarray(tokens.tokens, dtype=np.float32)[0, p.request_control_coordinate])
    return requested, value


def _consequence(*, recoding: str, context: str, requested: bool, arm: str) -> float:
    if arm == "consequence-zero" or not requested:
        return 0.0
    benefit = "context-a" if recoding == "benefit-a" else "context-b"
    return 1.0 if context == benefit else -1.0


def _train(*, seed: int, recoding: str, arm: str, p: Parameters) -> dict[str, Any]:
    rt = _runtime(p, arm=arm)
    order = _context_order(seed, p.training_episodes)
    history: list[dict[str, Any]] = []
    for tick, context in enumerate(order):
        result = rt.activate(rows=np.asarray([0], dtype=np.int32), input_values=_input(context), tick=tick, output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
        requested, token = _request_payload(result, p)
        consequence = _consequence(recoding=recoding, context=context, requested=requested, arm=arm)
        plasticity = rt.last_feedback_plasticity_batch
        history.append({
            "tick": int(tick), "context": context, "requested": requested,
            "request_token": token, "objective_resource0_delta": float(consequence),
            "feedback_modulation": 0.0 if plasticity is None else float(plasticity.modulation[0]),
            "updated_edges": 0 if plasticity is None else int(plasticity.updated_edges[0]),
        })
        rt.commit_objective_events(_event(rt, tick=tick, event_id=10_000_000 + seed * 100 + tick + 1, resource0_delta=consequence))
    # Consume the final delayed feedback with no context activity, then commit a
    # neutral event so probe clones have no pending activation metadata.
    flush_tick = p.training_episodes
    flush = rt.activate(rows=np.asarray([0], dtype=np.int32), input_values=np.zeros((1, 16), dtype=np.float32), tick=flush_tick, output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    flush_plasticity = rt.last_feedback_plasticity_batch
    rt.commit_objective_events(_event(rt, tick=flush_tick, event_id=20_000_000 + seed, resource0_delta=0.0))

    s = rt.storage
    assert s is not None
    learned = [float(s.edge_learned_forward_gate_delta[0, REQUEST_EDGE_A]), float(s.edge_learned_forward_gate_delta[0, REQUEST_EDGE_B])]
    all_edge_learned = s.edge_learned_forward_gate_delta[0].astype(float).tolist()
    all_node_learned = s.node_learned_bias_delta[0].astype(float).tolist()

    probes: dict[str, Any] = {}
    for probe_index, context in enumerate(CONTEXTS):
        probe = rt.clone()
        probe_result = probe.activate(
            rows=np.asarray([0], dtype=np.int32), input_values=_input(context),
            tick=flush_tick + 1 + probe_index, output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
        )
        requested, token = _request_payload(probe_result, p)
        probes[context] = {"requested": requested, "request_token": token}

    tail = history[-p.final_window:]
    tail_by_context = {
        context: {
            "count": sum(item["context"] == context for item in tail),
            "request_count": sum(item["context"] == context and item["requested"] for item in tail),
        }
        for context in CONTEXTS
    }
    return {
        "recoding": recoding,
        "arm": arm,
        "context_order": order,
        "history": history,
        "final_window": tail_by_context,
        "learned_request_edge_delta": learned,
        "all_edge_learned_delta": all_edge_learned,
        "all_node_learned_delta": all_node_learned,
        "flush_feedback_modulation": 0.0 if flush_plasticity is None else float(flush_plasticity.modulation[0]),
        "flush_updated_edges": 0 if flush_plasticity is None else int(flush_plasticity.updated_edges[0]),
        "probes": probes,
    }


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    p = Parameters(); p.validate()
    recodings = record["recodings"]
    gates: dict[str, bool] = {}
    for recoding in RECODINGS:
        intact = recodings[recoding]["intact"]
        cut = recodings[recoding]["eligibility-cut"]
        zero = recodings[recoding]["consequence-zero"]
        benefit = "context-a" if recoding == "benefit-a" else "context-b"
        harm = "context-b" if benefit == "context-a" else "context-a"
        bidx = 0 if benefit == "context-a" else 1
        hidx = 1 - bidx
        gates[f"{recoding}:benefit_requests"] = bool(intact["probes"][benefit]["requested"])
        gates[f"{recoding}:harm_stops"] = not bool(intact["probes"][harm]["requested"])
        gates[f"{recoding}:token_margin"] = (
            float(intact["probes"][benefit]["request_token"]) >= p.minimum_benefit_token
            and float(intact["probes"][harm]["request_token"]) <= p.maximum_harm_token
        )
        learned = np.asarray(intact["learned_request_edge_delta"], dtype=np.float64)
        required_stop_delta = p.request_threshold - p.initial_request_gate - p.minimum_stop_margin
        gates[f"{recoding}:signed_learning"] = bool(
            learned[bidx] >= p.minimum_benefit_delta and learned[hidx] <= required_stop_delta
        )
        gates[f"{recoding}:cuts_no_learning"] = bool(
            np.allclose(np.asarray(cut["learned_request_edge_delta"], dtype=float), 0.0, rtol=0.0, atol=1e-8)
            and np.allclose(np.asarray(zero["learned_request_edge_delta"], dtype=float), 0.0, rtol=0.0, atol=1e-8)
        )
        gates[f"{recoding}:cuts_keep_initial_request"] = bool(
            all(bool(cut["probes"][ctx]["requested"]) for ctx in CONTEXTS)
            and all(bool(zero["probes"][ctx]["requested"]) for ctx in CONTEXTS)
        )
        other_edges = np.asarray(intact["all_edge_learned_delta"], dtype=float)[2:]
        nodes = np.asarray(intact["all_node_learned_delta"], dtype=float)
        gates[f"{recoding}:only_request_edges_learn"] = bool(
            np.allclose(other_edges, 0.0, rtol=0.0, atol=1e-8)
            and np.allclose(nodes, 0.0, rtol=0.0, atol=1e-8)
        )
        gates[f"{recoding}:late_behavior_separated"] = bool(
            int(intact["final_window"][benefit]["request_count"]) == int(intact["final_window"][benefit]["count"])
            and int(intact["final_window"][harm]["request_count"]) == 0
        )
    a = np.asarray(recodings["benefit-a"]["intact"]["learned_request_edge_delta"], dtype=np.float64)
    b = np.asarray(recodings["benefit-b"]["intact"]["learned_request_edge_delta"], dtype=np.float64)
    gates["recoding_reverses_learning"] = bool(a[0] > 0 > a[1] and b[1] > 0 > b[0])
    supported = bool(all(gates.values()))
    return {"gates": gates, "supported": supported, "status": "SUPPORTED" if supported else "NOT_SUPPORTED"}


def run_record(*, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS or int(seed) not in target["development_seeds"]:
        raise ValueError("PRED-LS0 seed outside frozen development panel")
    p = Parameters(); p.validate()
    recodings = {
        recoding: {arm: _train(seed=int(seed), recoding=recoding, arm=arm, p=p) for arm in ARMS}
        for recoding in RECODINGS
    }
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": target["canonical_sha256"],
        "seed": int(seed),
        "parameters": asdict(p),
        "recodings": recodings,
    }
    record["assessment"] = assess_record(record)
    record["record_sha256"] = _canonical_sha256({k: v for k, v in record.items() if k != "record_sha256"})
    return record


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "parameters": asdict(p),
        "contexts": list(CONTEXTS),
        "recodings": list(RECODINGS),
        "arms": list(ARMS),
        "protocol": {
            "owner": "existing graph-token request coordinate + local eligibility + delayed graph-owned feedback plasticity",
            "training": "one subject; balanced randomized context order; request starts above threshold in both contexts",
            "objective_consequence": "only an emitted request produces a signed ordinary Resource0 Objective-Fact; beneficial context +1, harmful context -1; no request is zero consequence",
            "recoding": "benefit-a / benefit-b swaps which visible context receives +1 versus -1 request consequence",
            "controls": "eligibility-cut and consequence-zero preserve identical request graph/threshold but block the only learning cause",
            "scope": "request is not consumed into a microstep in LS0; MS0/MR0 already qualify consumption/scheduling separately",
        },
        "stop_conditions": [
            "Stop if a new controller, Q/action-value, planner, semantic goal/failure label, branch-local memory owner or topology mechanism is required.",
            "Stop if request/stop requires direct study-side writes to the request token or learned parameter instead of existing feedback plasticity.",
            "Stop if context identity or beneficial/harmful label is supplied to the feedback updater; only objective Resource0 consequence may enter feedback.",
            "Stop if context recoding does not reverse learned request-edge polarity.",
            "Do not infer useful cognition, natural-task benefit, optimal depth, cognitive physical cost or open-ended stopping from this component assay.",
        ],
        "support_conditions": [
            "In each recoding the beneficial context remains above request threshold while the harmful context learns below threshold in one subject.",
            "The beneficial context->request edge learns by >=+0.20; the harmful edge crosses at least 0.01 below the request threshold from its +0.60 initial gate, and the learned polarity reverses under benefit-context recoding.",
            "The final eight training episodes have all beneficial-context requests and zero harmful-context requests.",
            "Eligibility-cut and consequence-zero have exact-zero request-edge learning and retain the initial request in both contexts.",
            "No node bias or unrelated edge learned delta changes.",
            "All 8 fresh development seeds satisfy every gate and an independent raw-only assessor reproduces the result.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "64 balanced episodes expose each context 32 times; final window directly audits separated behavior",
            "B_owner_missing": "request emission and local feedback-plasticity owners already exist; no new controller is admitted",
            "C_value_system_absent": "bounded component uses a graph-owned signed Resource0 feedback scaffold only; this is not a general value claim",
            "D_selection_pressure_insufficient": "not an evolutionary assay; repeated request-contingent objective consequences train lifetime plasticity",
            "E_task_not_identifiable": "reciprocal context recoding plus eligibility/consequence cuts isolate learned request polarity from context name and threshold baseline",
        },
        "claim_boundary": "bounded context-dependent lifetime learning of an existing graph-token microstep request/stop carrier; request consumption and intermediate cognition are already separate MS0/MR0/IT0 capabilities; no useful-cognition, natural-task, general-value, planner/Q, optimal-depth, cognitive-cost or topology claim",
        "formal_evidence": False,
    }


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/eligibility.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/subject_vm/runtime.py",
    "src/se/experiments/subject_vm_prediction_learned_request_stop.py",
    "tests/test_subject_vm_pred_ls0_learned_request_stop.py",
    "studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/owner_audit.json",
    "studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/迭代/v0.196_PRED_LS0_上下文依赖学习微步请求停止.md",
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [{"path": path, "sha256": _sha(project / path)} for path in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    if _canonical_sha256({k: v for k, v in doc.items() if k != "canonical_sha256"}) != canonical:
        raise ValueError("PRED-LS0 canonical SHA mismatch")
    expected = target_payload()
    for key, value in expected.items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-LS0 frozen target field changed: {key}")
    ids = doc.get("source_identity", [])
    if [x.get("path") for x in ids] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-LS0 source identity path set changed")
    for item in ids:
        if _sha(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-LS0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(ids)}


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    records = []
    for seed in target_doc["development_seeds"]:
        path = input_root / f"seed_{int(seed)}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        digest = str(record.get("record_sha256", ""))
        if _canonical_sha256({k: v for k, v in record.items() if k != "record_sha256"}) != digest:
            raise ValueError(f"PRED-LS0 record SHA mismatch: {seed}")
        if record.get("target_sha256") != target_doc["canonical_sha256"] or int(record.get("seed", -1)) != int(seed):
            raise ValueError("PRED-LS0 record identity mismatch")
        records.append(record)
    supported = [int(record["seed"]) for record in records if bool(record["assessment"]["supported"])]
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": target_doc["canonical_sha256"],
        "record_count": len(records),
        "supported_seed_count": len(supported),
        "supported_seeds": supported,
        "development_supported": len(supported) == len(records),
        "record_sha256": {str(record["seed"]): record["record_sha256"] for record in records},
    }
    _write_json(output, report)
    return report


__all__ = [
    "ARMS", "CONTEXTS", "DEVELOPMENT_SEEDS", "Parameters", "RECODINGS", "STAGE",
    "assemble", "assess_record", "run_record", "target_payload", "verify_target", "write_target",
]
