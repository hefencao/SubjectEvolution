"""Study-local E6 support-mask causal mediation contract."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

import se.subject_vm.runtime as runtime_module

BASE_PATH = (
    PROJECT
    / "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/contract.py"
)
BASE_TARGET_PATH = (
    PROJECT
    / "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/target.json"
)
BASE_SPEC = importlib.util.spec_from_file_location(
    "e6_repeated_lifecycle_base", BASE_PATH
)
if BASE_SPEC is None or BASE_SPEC.loader is None:
    raise RuntimeError("cannot load the repeated E6 base contract")
BASE = importlib.util.module_from_spec(BASE_SPEC)
sys.modules[BASE_SPEC.name] = BASE
BASE_SPEC.loader.exec_module(BASE)

STUDY_ID = "SUBJECT-NN-E6-SUPPORT-CAUSAL-MEDIATION"
TARGET_SCHEMA = "se-subject-vm-e6-support-causal-mediation-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-support-causal-mediation-report-v1"
CONTRACT_SCHEMA = "se-subject-vm-e6-support-causal-mediation-contract-v1"
CONDITIONS = (
    "intact",
    "ordinary_feedback_cut",
    "emission_support_cut",
    "lifecycle_disabled",
)
SETTLEMENT_TICKS = (1, 2)
CONSUMPTION_TICKS = (2, 3)
FINAL_CONSUMPTION_TICK = 3


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.268_E6_support因果cut中介受控合同.md",
        "studies/d1z_subject_vm_e6_support_causal_mediation_v1/README.md",
        "studies/d1z_subject_vm_e6_support_causal_mediation_v1/contract.py",
        "studies/d1z_subject_vm_e6_support_causal_mediation_v1/run_controlled.py",
        "studies/d1z_subject_vm_e6_support_causal_mediation_v1/study.json",
        "studies/d1z_subject_vm_e6_support_causal_mediation_v1/test_contract.py",
        "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/target.json",
    )


def build_target(*, project: Path) -> dict[str, Any]:
    base_target = json.loads(BASE_TARGET_PATH.read_text(encoding="utf-8"))
    identities = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_CONTROLLED_MEDIATION_CONTRACT",
        "contract_schema": CONTRACT_SCHEMA,
        "conditions": list(CONDITIONS),
        "base_contract": {
            "target_path": str(BASE_TARGET_PATH.relative_to(project)),
            "target_sha256": str(base_target["canonical_sha256"]),
        },
        "source_identity": identities,
        "protocol": {
            "rounds": 2,
            "settlement_ticks": list(SETTLEMENT_TICKS),
            "consumption_ticks": list(CONSUMPTION_TICKS),
            "cognition_ordinal": 1,
            "wrapper_only_support_cut": True,
            "support_cut_value": 0.0,
            "result_root_policy": "project-external",
        },
        "configuration_contract": {
            "graph_operation_unchanged": True,
            "ordinary_feedback_payload_unchanged_in_support_cut": True,
            "ordinary_world_settlement_unchanged": True,
            "e4_exact_binding_unchanged": True,
            "e6_runtime_owned_staging_and_consumption": True,
            "support_cut_before_existing_plasticity": True,
            "support_cut_is_study_local": True,
            "observer_accounting_feed_back": False,
            "natural_lifetime_learning": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "study-local controlled structural support mediation only; no E6 causal "
            "learning, natural lifetime learning, lifecycle selection or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("support mediation target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("support mediation target canonical identity mismatch")
    if tuple(payload.get("conditions", ())) != CONDITIONS:
        raise ValueError("support mediation condition order mismatch")
    base_info = BASE.verify_target(project=project, target=BASE_TARGET_PATH)
    expected_base = payload.get("base_contract", {})
    if expected_base.get("target_sha256") != base_info["target_sha256"]:
        raise ValueError("support mediation base target identity mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("support mediation source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"support mediation source identity mismatch: {entry.get('path')}"
            )
    return {
        "target_sha256": canonical,
        "base_target_sha256": base_info["target_sha256"],
        "conditions": list(CONDITIONS),
    }


def _activate_round(
    runtime: Any, *, tick: int, support_cut: bool
) -> tuple[Any, dict[str, np.ndarray | None], Any]:
    """Capture support and cut only the study-local call boundary."""

    captured: dict[str, np.ndarray | None] = {}
    original_execute = runtime_module.execute_activation

    def wrapped_execute(*args: Any, **kwargs: Any) -> Any:
        pre_node = kwargs.get("emission_support_node")
        pre_edge = kwargs.get("emission_support_edge")
        captured["pre_node"] = (
            None if pre_node is None else np.asarray(pre_node).copy()
        )
        captured["pre_edge"] = (
            None if pre_edge is None else np.asarray(pre_edge).copy()
        )
        if support_cut:
            if pre_node is not None:
                kwargs["emission_support_node"] = np.zeros_like(
                    np.asarray(pre_node), dtype=np.float32
                )
            if pre_edge is not None:
                kwargs["emission_support_edge"] = np.zeros_like(
                    np.asarray(pre_edge), dtype=np.float32
                )
        passed_node = kwargs.get("emission_support_node")
        passed_edge = kwargs.get("emission_support_edge")
        captured["passed_node"] = (
            None if passed_node is None else np.asarray(passed_node).copy()
        )
        captured["passed_edge"] = (
            None if passed_edge is None else np.asarray(passed_edge).copy()
        )
        return original_execute(*args, **kwargs)

    runtime_module.execute_activation = wrapped_execute
    try:
        candidates = BASE.BASE._activate(runtime, tick=int(tick))
    finally:
        runtime_module.execute_activation = original_execute
    return candidates, captured, runtime.last_feedback_plasticity_batch


def _consume_record(
    runtime: Any,
    *,
    pending_identity: dict[str, Any],
    captured: dict[str, np.ndarray | None],
    before_accounting: dict[str, int],
    tick: int,
    support_cut: bool,
) -> dict[str, Any]:
    expected_node = np.asarray(
        pending_identity["expected_node_support"], dtype=np.float32
    )
    pre_node = captured.get("pre_node")
    if pre_node is None or not np.array_equal(pre_node, expected_node):
        raise AssertionError("support mediation pre-cut node support drifted")
    passed_node = captured.get("passed_node")
    expected_passed_node = (
        np.zeros_like(expected_node) if support_cut else expected_node
    )
    if passed_node is None or not np.array_equal(passed_node, expected_passed_node):
        raise AssertionError("support mediation passed node support is not exact")

    expected_edge_raw = pending_identity["expected_edge_support"]
    expected_edge = (
        None
        if expected_edge_raw is None
        else np.asarray(expected_edge_raw, dtype=np.float32)
    )
    pre_edge = captured.get("pre_edge")
    passed_edge = captured.get("passed_edge")
    if expected_edge is None:
        if pre_edge is not None or passed_edge is not None:
            raise AssertionError("support mediation exposed unexpected edge support")
    else:
        expected_passed_edge = (
            np.zeros_like(expected_edge) if support_cut else expected_edge
        )
        if pre_edge is None or not np.array_equal(pre_edge, expected_edge):
            raise AssertionError("support mediation pre-cut edge support drifted")
        if passed_edge is None or not np.array_equal(passed_edge, expected_passed_edge):
            raise AssertionError("support mediation passed edge support is not exact")

    after = runtime.emission_carrier_lifecycle_accounting
    if int(after["consumed_batches"]) - int(before_accounting["consumed_batches"]) != 1:
        raise AssertionError("support mediation carrier was not consumed exactly once")
    if int(after["consumed_rows"]) - int(before_accounting["consumed_rows"]) != 1:
        raise AssertionError("support mediation carrier row was not consumed exactly once")
    if runtime._staged_emission_carrier_lifecycle is not None:
        raise AssertionError("support mediation carrier remained pending")
    return {
        "tick": int(tick),
        "serial": int(pending_identity["serial"]),
        "staged_tick": int(pending_identity["staged_tick"]),
        "expected_consume_tick": int(pending_identity["staged_tick"]) + 1,
        "rows": pending_identity["rows"],
        "cognition_ordinals": pending_identity["cognition_ordinals"],
        "matched_indices": pending_identity["matched_indices"],
        "source_event_ids": pending_identity["source_event_ids"],
        "owner_entity_ids": pending_identity["owner_entity_ids"],
        "owner_subject_ids": pending_identity["owner_subject_ids"],
        "pre_cut_support_exact": True,
        "support_cut_applied": bool(support_cut),
        "passed_support_zero": bool(
            support_cut and not np.any(expected_passed_node)
        ),
    }


def _feedback_record(
    runtime: Any,
    batch: Any,
    *,
    before_node: np.ndarray,
    after_node: np.ndarray,
    before_edge: np.ndarray,
    after_edge: np.ndarray,
) -> dict[str, Any]:
    result = BASE._feedback_record(
        runtime,
        batch,
        before_bias=before_node,
        after_bias=after_node,
    )
    node_delta = np.asarray(after_node, dtype=np.float64) - np.asarray(
        before_node, dtype=np.float64
    )
    edge_delta = np.asarray(after_edge, dtype=np.float64) - np.asarray(
        before_edge, dtype=np.float64
    )
    result.update(
        {
            "node_bias_delta_l1": float(np.sum(np.abs(node_delta))),
            "edge_gate_delta_l1": float(np.sum(np.abs(edge_delta))),
            "total_delta_l1": float(
                np.sum(np.abs(node_delta)) + np.sum(np.abs(edge_delta))
            ),
            "changed_node_targets": np.argwhere(node_delta != 0.0).tolist(),
            "changed_edge_targets": np.argwhere(edge_delta != 0.0).tolist(),
        }
    )
    return result


def _run_case(condition: str) -> dict[str, Any]:
    if condition not in CONDITIONS:
        raise ValueError(f"unknown support mediation condition: {condition}")
    lifecycle_enabled = condition != "lifecycle_disabled"
    feedback_cut = condition == "ordinary_feedback_cut"
    support_cut = condition == "emission_support_cut"
    runtime = BASE.BASE._runtime(lifecycle_enabled=lifecycle_enabled)
    BASE.BASE._express_graph(runtime)
    entities = BASE.BASE._entities()
    pending_identity: dict[str, Any] | None = None
    rounds: list[dict[str, Any]] = []

    for tick in SETTLEMENT_TICKS:
        storage = runtime.storage
        if storage is None:
            raise AssertionError("support mediation requires SubjectVM storage")
        before_node = storage.node_learned_bias_delta.copy()
        before_edge = storage.edge_learned_forward_gate_delta.copy()
        before_accounting = dict(runtime.emission_carrier_lifecycle_accounting)
        candidates, captured, feedback_batch = _activate_round(
            runtime, tick=tick, support_cut=support_cut
        )
        after_node = storage.node_learned_bias_delta.copy()
        after_edge = storage.edge_learned_forward_gate_delta.copy()
        consumption = None
        if pending_identity is not None:
            consumption = _consume_record(
                runtime,
                pending_identity=pending_identity,
                captured=captured,
                before_accounting=before_accounting,
                tick=tick,
                support_cut=support_cut,
            )
        elif captured.get("pre_node") is not None:
            raise AssertionError("first support mediation activation exposed support")
        feedback = _feedback_record(
            runtime,
            feedback_batch,
            before_node=before_node,
            after_node=after_node,
            before_edge=before_edge,
            after_edge=after_edge,
        )
        settled = BASE._settle_round(
            runtime, entities, tick=tick, feedback_cut=feedback_cut
        )
        rounds.append(
            {
                "activation_tick": int(tick),
                "candidate_action": int(candidates.action_ids[0]),
                "candidate_argument_coordinate": int(
                    candidates.argument_coordinates[0, 0]
                ),
                "feedback": feedback,
                "consumption": consumption,
                "settlement": settled,
            }
        )
        pending_identity = settled["pending"]

    storage = runtime.storage
    if storage is None:
        raise AssertionError("support mediation requires SubjectVM storage")
    before_node = storage.node_learned_bias_delta.copy()
    before_edge = storage.edge_learned_forward_gate_delta.copy()
    before_accounting = dict(runtime.emission_carrier_lifecycle_accounting)
    candidates, captured, feedback_batch = _activate_round(
        runtime, tick=FINAL_CONSUMPTION_TICK, support_cut=support_cut
    )
    after_node = storage.node_learned_bias_delta.copy()
    after_edge = storage.edge_learned_forward_gate_delta.copy()
    final_consumption = None
    if pending_identity is not None:
        final_consumption = _consume_record(
            runtime,
            pending_identity=pending_identity,
            captured=captured,
            before_accounting=before_accounting,
            tick=FINAL_CONSUMPTION_TICK,
            support_cut=support_cut,
        )
    elif captured.get("pre_node") is not None:
        raise AssertionError("lifecycle-disabled final activation exposed support")
    final_feedback = _feedback_record(
        runtime,
        feedback_batch,
        before_node=before_node,
        after_node=after_node,
        before_edge=before_edge,
        after_edge=after_edge,
    )
    runtime.discard_pending_activation_metadata()
    lifecycle = dict(runtime.emission_carrier_lifecycle_accounting)
    if lifecycle_enabled:
        if lifecycle["staged_batches"] != 2 or lifecycle["staged_rows"] != 2:
            raise AssertionError("support mediation did not stage two carrier rows")
        if lifecycle["consumed_batches"] != 2 or lifecycle["consumed_rows"] != 2:
            raise AssertionError("support mediation did not consume two carrier rows")
        if runtime.emission_carrier_lifecycle_serial != 2:
            raise AssertionError("support mediation lifecycle serial did not advance twice")
    elif any(lifecycle.values()):
        raise AssertionError("lifecycle-disabled support mediation changed accounting")
    return {
        "condition": condition,
        "round_count": len(rounds),
        "rounds": rounds,
        "final_consumption": final_consumption,
        "final_feedback": final_feedback,
        "lifecycle": lifecycle,
        "legacy_scheduling": dict(runtime.emission_credit_scheduling_accounting),
        "support_cut": bool(support_cut),
        "ordinary_feedback_cut": bool(feedback_cut),
        "ordinary_feedback_and_e6_support_separate": True,
        "natural_lifetime_learning": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
    }


def _consumption_feedback(case: dict[str, Any]) -> list[dict[str, Any]]:
    records = [
        round_result["feedback"]
        for round_result in case["rounds"]
        if round_result["consumption"] is not None
    ]
    if case["final_consumption"] is not None:
        records.append(case["final_feedback"])
    return records


def evaluate_contract() -> dict[str, Any]:
    cases = [_run_case(condition) for condition in CONDITIONS]
    by_condition = {case["condition"]: case for case in cases}
    intact = by_condition["intact"]
    feedback_cut = by_condition["ordinary_feedback_cut"]
    support_cut = by_condition["emission_support_cut"]
    disabled = by_condition["lifecycle_disabled"]

    for case in (intact, feedback_cut, support_cut):
        if case["lifecycle"]["staged_rows"] != 2 or case["lifecycle"]["consumed_rows"] != 2:
            raise AssertionError("enabled support mediation arm lost lifecycle rows")
    if disabled["lifecycle"]["staged_rows"] != 0 or disabled["lifecycle"]["consumed_rows"] != 0:
        raise AssertionError("lifecycle-disabled support mediation arm was not zero")

    support_consumptions = [
        record["consumption"]
        for record in support_cut["rounds"]
        if record["consumption"] is not None
    ]
    if support_cut["final_consumption"] is not None:
        support_consumptions.append(support_cut["final_consumption"])
    if [item["serial"] for item in support_consumptions] != [1, 2]:
        raise AssertionError("support-cut serial order is not 1->2")
    if not all(item["support_cut_applied"] and item["passed_support_zero"] for item in support_consumptions):
        raise AssertionError("support-cut did not pass exact zero support")

    intact_consumptions = _consumption_feedback(intact)
    support_consumption_feedback = _consumption_feedback(support_cut)
    if len(intact_consumptions) != len(support_consumption_feedback) != 2:
        raise AssertionError("support mediation consumption feedback rows are incomplete")
    support_cut_zero_plasticity = all(
        int(record["ordinary_feedback_updated_targets"]) == 0
        and float(record["total_delta_l1"]) == 0.0
        for record in support_consumption_feedback
    )
    intact_has_update = any(
        int(record["ordinary_feedback_updated_targets"]) > 0
        or float(record["total_delta_l1"]) > 0.0
        for record in intact_consumptions
    )
    support_mediation_identified = bool(support_cut_zero_plasticity and intact_has_update)
    return {
        "schema": CONTRACT_SCHEMA,
        "study_id": STUDY_ID,
        "controlled_only": True,
        "conditions": cases,
        "support_cut_zero_plasticity_on_consumption": support_cut_zero_plasticity,
        "intact_has_plasticity_on_consumption": intact_has_update,
        "support_mediation_identified": support_mediation_identified,
        "support_mediation_status": (
            "IDENTIFIED_STRUCTURAL_MEDIATION"
            if support_mediation_identified
            else "NOT_IDENTIFIED"
        ),
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "natural_capability_qualification": False,
        "natural_lifetime_learning": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "interpretation_boundary": (
            "This study only tests whether the existing emission support mask is a "
            "structural mediator of the existing plasticity route under supplied "
            "context. It does not establish E6 causal learning, natural lifetime "
            "learning, lifecycle selection, or catalytic qualification."
        ),
    }


__all__ = [
    "CONDITIONS",
    "CONTRACT_SCHEMA",
    "REPORT_SCHEMA",
    "STUDY_ID",
    "build_target",
    "canonical_sha256",
    "evaluate_contract",
    "verify_target",
]
