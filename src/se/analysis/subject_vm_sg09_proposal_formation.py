"""SG-09 upstream proposal-formation assessment.

This compact read-only analysis consumes the SG-09 study report and its frozen
Stage-3C-42 target registry.  It verifies that the existing Subject VM trace
can reconstruct the complete temporary-write proposal chain without changing
runtime semantics, then describes how association alignment changes historical
fact contrast and the resulting edge-forward-gate delta.

The assessment does not introduce value, credit, retention, keep/revert,
fitness, or causal-selection semantics.  Event-level raw records remain in the
external study bundle; the assessment stores only checksum-bound summaries.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from .. import __version__
from ..experiments.subject_vm_sg09_proposal_formation import (
    SG09_PROPOSAL_FORMATION_STUDY_SCHEMA,
)
from ..experiments.subject_vm_short_paired_study import _canonical_sha256
from .subject_vm_component_reproducibility import OBJECTIVE_FACT_COORDINATE_NAMES

SG09_PROPOSAL_FORMATION_ASSESSMENT_SCHEMA = (
    "se-subject-vm-sg09-proposal-formation-assessment-v1"
)
_TOL = 1.0e-6
_CONDITIONS = ("horizon-control", "extended-exposure")
_MODES = ("aligned", "alignment-ablated")
_ROLES = ("read-only-control", "guarded-live")


def _load_json(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def _sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_checksum(payload: dict[str, Any], *, field: str, label: str) -> None:
    recorded = str(payload.get(field, ""))
    unsigned = dict(payload)
    unsigned.pop(field, None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _stats(values: Iterable[float | int]) -> dict[str, Any]:
    array = np.asarray(list(values), dtype=np.float64)
    if array.size == 0:
        return {
            "count": 0,
            "minimum": None,
            "median": None,
            "maximum": None,
            "mean": None,
        }
    return {
        "count": int(array.size),
        "minimum": float(np.min(array)),
        "median": float(np.median(array)),
        "maximum": float(np.max(array)),
        "mean": float(np.mean(array)),
    }


def _json_native(value: Any) -> Any:
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {str(key): _json_native(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_native(item) for item in value]
    if isinstance(value, tuple):
        return [_json_native(item) for item in value]
    return value


def _max_numeric_difference(left: Any, right: Any) -> tuple[float, list[str]]:
    maximum = 0.0
    mismatches: list[str] = []

    def walk(a: Any, b: Any, path: str) -> None:
        nonlocal maximum
        if isinstance(a, dict) and isinstance(b, dict):
            if set(a) != set(b):
                mismatches.append(f"{path}:keys")
                return
            for key in sorted(a):
                walk(a[key], b[key], f"{path}.{key}")
            return
        if isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                mismatches.append(f"{path}:length")
                return
            for index, (aa, bb) in enumerate(zip(a, b, strict=True)):
                walk(aa, bb, f"{path}[{index}]")
            return
        if (
            isinstance(a, (int, float))
            and isinstance(b, (int, float))
            and not isinstance(a, bool)
            and not isinstance(b, bool)
        ):
            difference = abs(float(a) - float(b))
            maximum = max(maximum, difference)
            if difference > _TOL:
                mismatches.append(f"{path}:numeric")
            return
        if a != b:
            mismatches.append(f"{path}:value")

    walk(left, right, "record")
    return maximum, mismatches


def _proposal_core(record: dict[str, Any]) -> dict[str, Any]:
    return {
        key: record[key]
        for key in (
            "event_id",
            "event_tick",
            "subject_id",
            "association",
            "historical_objective_facts",
            "fact_contrast",
            "modulation",
            "edge_forward_gate_chain",
        )
    }


def _active_write_identity(record: dict[str, Any]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for write in record.get("active_writes", []):
        families = sorted(
            (
                {
                    "family_name": str(family["family_name"]),
                    "target_kind": int(family["target_kind"]),
                    "target_index": int(family["target_index"]),
                    "target_id": int(family["target_id"]),
                    "pre_value": float(family["pre_value"]),
                    "post_value": float(family["post_value"]),
                }
                for family in write.get("families", [])
            ),
            key=lambda value: (
                value["family_name"],
                value["target_kind"],
                value["target_index"],
                value["target_id"],
            ),
        )
        result.append(
            {
                "source_event_id": int(write["event_id"]),
                "applied_tick": int(write["applied_tick"]),
                "rollback_due_tick": int(write["rollback_due_tick"]),
                "families": families,
            }
        )
    return sorted(result, key=lambda value: value["source_event_id"])


def _expected_active_write_identity(
    target: dict[str, Any], *, condition: str
) -> list[dict[str, Any]]:
    field = (
        "horizon_active_writes"
        if condition == "horizon-control"
        else "extended_active_writes"
    )
    result: list[dict[str, Any]] = []
    for write in target[field]:
        result.append(
            {
                "source_event_id": int(write["source_event_id"]),
                "applied_tick": int(write["applied_tick"]),
                "rollback_due_tick": int(write["rollback_due_tick"]),
                "families": [
                    {
                        "family_name": str(write["family_name"]),
                        "target_kind": int(write["target_kind"]),
                        "target_index": int(write["target_index"]),
                        "target_id": int(write["target_id"]),
                        "pre_value": float(write["pre_value"]),
                        "post_value": float(write["post_value"]),
                    }
                ],
            }
        )
    return sorted(result, key=lambda value: value["source_event_id"])


def assess_sg09_proposal_formation(
    study_report: str | Path,
    target_registry: str | Path,
) -> dict[str, Any]:
    study_path = Path(study_report).resolve()
    registry_path = Path(target_registry).resolve()
    study = _load_json(study_path)
    registry = _load_json(registry_path)
    if study.get("schema") != SG09_PROPOSAL_FORMATION_STUDY_SCHEMA:
        raise ValueError("unsupported SG-09 study report")
    if registry.get("schema") != "se-subject-vm-sg09-proposal-formation-targets-v1":
        raise ValueError("unsupported SG-09 target registry")
    _validate_checksum(study, field="study_sha256", label="SG-09 study")
    _validate_checksum(registry, field="registry_sha256", label="SG-09 registry")
    if str(study["target_registry_sha256"]) != str(registry["registry_sha256"]):
        raise ValueError("SG-09 study/registry identity mismatch")
    if int(study["source_count"]) != 4 or int(study["pair_count"]) != 16:
        raise ValueError("SG-09 source/pair contract changed")
    if int(study["branch_count"]) != 32:
        raise ValueError("SG-09 branch contract changed")
    if int(study["target_mode_event_count"]) != 40:
        raise ValueError("SG-09 target contract changed")

    pairs = {
        (int(pair["seed"]), str(pair["condition"]), str(pair["mode"])): pair
        for pair in study["pair_records"]
    }
    expected_pair_keys = {
        (int(seed), condition, mode)
        for seed in registry["source_seeds"]
        for condition in _CONDITIONS
        for mode in _MODES
    }
    pair_identity_exact = set(pairs) == expected_pair_keys

    targets_by_seed_mode: dict[tuple[int, str], list[dict[str, Any]]] = {}
    for target in registry["target_mode_events"]:
        targets_by_seed_mode.setdefault(
            (int(target["seed"]), str(target["mode"])), []
        ).append(target)

    event_indices: dict[tuple[int, str, str, str], dict[int, dict[str, Any]]] = {}
    target_capture_count = 0
    target_event_identity_exact = True
    active_write_identity_exact = True
    active_write_comparison_max_error = 0.0
    linked_source_ids: dict[tuple[int, str, str], set[int]] = {}

    for key, pair in pairs.items():
        seed, condition, mode = key
        expected_targets = targets_by_seed_mode[(seed, mode)]
        linked: set[int] = set()
        expected_field = (
            "horizon_active_writes"
            if condition == "horizon-control"
            else "extended_active_writes"
        )
        for target in expected_targets:
            linked.update(
                int(write["source_event_id"]) for write in target[expected_field]
            )
        linked_source_ids[key] = linked
        for role in _ROLES:
            branch = pair["branches"][role]
            index = {int(item["event_id"]): item for item in branch["event_records"]}
            if len(index) != len(branch["event_records"]):
                raise ValueError("SG-09 branch contains duplicate event identity")
            event_indices[(seed, condition, mode, role)] = index
            captures = {
                int(item["target_event_id"]): item
                for item in branch["target_captures"]
            }
            target_capture_count += len(captures)
            if set(captures) != {
                int(target["target_event_id"]) for target in expected_targets
            }:
                target_event_identity_exact = False
            for target in expected_targets:
                capture = captures.get(int(target["target_event_id"]))
                if capture is None:
                    active_write_identity_exact = False
                    continue
                actual = _active_write_identity(capture)
                expected = _expected_active_write_identity(
                    target, condition=condition
                )
                difference, mismatches = _max_numeric_difference(actual, expected)
                active_write_comparison_max_error = max(
                    active_write_comparison_max_error, difference
                )
                if mismatches:
                    active_write_identity_exact = False

    expected_target_capture_count = 40 * len(_CONDITIONS) * len(_ROLES)
    source_event_presence_exact = True
    for (seed, condition, mode), event_ids in linked_source_ids.items():
        for role in _ROLES:
            index = event_indices[(seed, condition, mode, role)]
            if any(event_id not in index for event_id in event_ids):
                source_event_presence_exact = False

    exposure_comparison_count = 0
    exposure_max_difference = 0.0
    exposure_formation_exact = True
    for seed in registry["source_seeds"]:
        for mode in _MODES:
            short_key = (int(seed), "horizon-control", mode)
            long_key = (int(seed), "extended-exposure", mode)
            common = linked_source_ids[short_key] & linked_source_ids[long_key]
            for role in _ROLES:
                short_index = event_indices[(*short_key, role)]
                long_index = event_indices[(*long_key, role)]
                for event_id in sorted(common):
                    exposure_comparison_count += 1
                    difference, mismatches = _max_numeric_difference(
                        _proposal_core(short_index[event_id]),
                        _proposal_core(long_index[event_id]),
                    )
                    exposure_max_difference = max(exposure_max_difference, difference)
                    if mismatches:
                        exposure_formation_exact = False

    role_comparison_count = 0
    role_max_difference = 0.0
    control_live_formation_exact = True
    for (seed, condition, mode), event_ids in linked_source_ids.items():
        control = event_indices[(seed, condition, mode, "read-only-control")]
        live = event_indices[(seed, condition, mode, "guarded-live")]
        for event_id in sorted(event_ids):
            role_comparison_count += 1
            difference, mismatches = _max_numeric_difference(
                _proposal_core(control[event_id]), _proposal_core(live[event_id])
            )
            role_max_difference = max(role_max_difference, difference)
            if mismatches:
                control_live_formation_exact = False

    linked_records: dict[tuple[int, str, int], dict[str, Any]] = {}
    for (seed, condition, mode), event_ids in linked_source_ids.items():
        index = event_indices[(seed, condition, mode, "guarded-live")]
        for event_id in event_ids:
            linked_records.setdefault((seed, mode, event_id), index[event_id])

    association_assigned_count = sum(
        bool(record["association"]["assigned"])
        for record in linked_records.values()
    )
    modulation_proposed_count = sum(
        bool(record["modulation"]["proposed"])
        for record in linked_records.values()
    )
    family_bound_count = sum(
        bool(record["edge_forward_gate_chain"]["family_bound"])
        for record in linked_records.values()
    )
    update_proposed_count = sum(
        bool(record["edge_forward_gate_chain"]["update_proposed"])
        for record in linked_records.values()
    )
    transaction_prepared_count = sum(
        bool(record["edge_forward_gate_chain"]["transaction_prepared"])
        for record in linked_records.values()
    )
    linked_count = len(linked_records)
    complete_chain_exact = all(
        count == linked_count
        for count in (
            association_assigned_count,
            modulation_proposed_count,
            family_bound_count,
            update_proposed_count,
            transaction_prepared_count,
        )
    )
    maximum_signal_reconstruction_error = max(
        (
            abs(
                float(record["modulation"]["signal"])
                - float(record["modulation"]["reconstructed_signal"])
            )
            for record in linked_records.values()
        ),
        default=0.0,
    )
    maximum_vector_reconstruction_error = max(
        (
            float(record["modulation"]["maximum_vector_reconstruction_error"])
            for record in linked_records.values()
        ),
        default=0.0,
    )
    maximum_raw_delta_reconstruction_error = max(
        (
            float(
                record["edge_forward_gate_chain"][
                    "maximum_raw_delta_reconstruction_error"
                ]
            )
            for record in linked_records.values()
        ),
        default=0.0,
    )
    reconstruction_exact = max(
        maximum_signal_reconstruction_error,
        maximum_vector_reconstruction_error,
        maximum_raw_delta_reconstruction_error,
    ) <= _TOL

    eligibility_counter = Counter(
        float(record["edge_forward_gate_chain"]["eligibility_value"])
        for record in linked_records.values()
    )
    eligibility_age_counter = Counter(
        int(record["edge_forward_gate_chain"]["eligibility_age"])
        for record in linked_records.values()
    )
    target_counter = Counter(
        (
            int(record["edge_forward_gate_chain"]["target_kind"]),
            int(record["edge_forward_gate_chain"]["target_index"]),
            int(record["edge_forward_gate_chain"]["target_id"]),
        )
        for record in linked_records.values()
    )
    event_budget_counter = Counter(
        float(record["edge_forward_gate_chain"]["event_budget_scale"])
        for record in linked_records.values()
    )
    family_clip_count = sum(
        bool(record["edge_forward_gate_chain"]["family_clip_applied"])
        for record in linked_records.values()
    )
    parameter_bound_count = sum(
        bool(record["edge_forward_gate_chain"]["parameter_bound_applied"])
        for record in linked_records.values()
    )

    mode_pairs: list[tuple[int, int, dict[str, Any], dict[str, Any]]] = []
    for seed in registry["source_seeds"]:
        aligned_key = (int(seed), "extended-exposure", "aligned")
        ablated_key = (int(seed), "extended-exposure", "alignment-ablated")
        common = linked_source_ids[aligned_key] & linked_source_ids[ablated_key]
        aligned = event_indices[(*aligned_key, "guarded-live")]
        ablated = event_indices[(*ablated_key, "guarded-live")]
        for event_id in sorted(common):
            mode_pairs.append((int(seed), event_id, aligned[event_id], ablated[event_id]))

    association_identity_changed_count = sum(
        left["association"]["selected_event_ids"]
        != right["association"]["selected_event_ids"]
        for _, _, left, right in mode_pairs
    )
    historical_fact_changed_count = sum(
        np.max(
            np.abs(
                np.asarray(left["historical_objective_facts"], dtype=np.float64)
                - np.asarray(right["historical_objective_facts"], dtype=np.float64)
            )
        )
        > _TOL
        for _, _, left, right in mode_pairs
    )
    fact_contrast_changed_count = sum(
        np.max(
            np.abs(
                np.asarray(left["fact_contrast"], dtype=np.float64)
                - np.asarray(right["fact_contrast"], dtype=np.float64)
            )
        )
        > _TOL
        for _, _, left, right in mode_pairs
    )
    modulation_signal_changed_count = sum(
        abs(
            float(left["modulation"]["signal"])
            - float(right["modulation"]["signal"])
        )
        > _TOL
        for _, _, left, right in mode_pairs
    )
    raw_delta_changed_count = sum(
        abs(
            float(left["edge_forward_gate_chain"]["raw_delta"])
            - float(right["edge_forward_gate_chain"]["raw_delta"])
        )
        > _TOL
        for _, _, left, right in mode_pairs
    )
    raw_delta_sign_flip_count = sum(
        np.sign(float(left["edge_forward_gate_chain"]["raw_delta"]))
        != np.sign(float(right["edge_forward_gate_chain"]["raw_delta"]))
        for _, _, left, right in mode_pairs
    )
    fact_weights_unchanged_count = sum(
        left["modulation"]["fact_weights"]
        == right["modulation"]["fact_weights"]
        for _, _, left, right in mode_pairs
    )
    target_weights_unchanged_count = sum(
        left["modulation"]["target_weights"]
        == right["modulation"]["target_weights"]
        for _, _, left, right in mode_pairs
    )
    eligibility_unchanged_count = sum(
        abs(
            float(left["edge_forward_gate_chain"]["eligibility_value"])
            - float(right["edge_forward_gate_chain"]["eligibility_value"])
        )
        <= _TOL
        for _, _, left, right in mode_pairs
    )

    dominant_counter: Counter[int] = Counter()
    component_absolute_sum = np.zeros(
        len(OBJECTIVE_FACT_COORDINATE_NAMES), dtype=np.float64
    )
    for record in linked_records.values():
        components = np.abs(
            np.asarray(
                record["modulation"]["signal_component_by_fact"], dtype=np.float64
            )
        )
        dominant_counter[int(np.argmax(components))] += 1
        component_absolute_sum += components
    component_mean = component_absolute_sum / max(1, linked_count)
    descriptive_component_ranking = [
        {
            "coordinate_index": int(index),
            "coordinate_name": OBJECTIVE_FACT_COORDINATE_NAMES[index],
            "mean_absolute_signal_contribution": float(component_mean[index]),
            "dominant_event_count": int(dominant_counter[index]),
        }
        for index in np.argsort(-component_mean).tolist()
        if component_mean[index] > 0.0
    ]

    integrity_contract = {
        "source_count": int(study["source_count"]),
        "pair_count": int(study["pair_count"]),
        "branch_count": int(study["branch_count"]),
        "target_mode_event_count": int(study["target_mode_event_count"]),
        "expected_target_capture_count": expected_target_capture_count,
        "actual_target_capture_count": target_capture_count,
        "pair_identity_exact": pair_identity_exact,
        "target_event_identity_exact": target_event_identity_exact,
        "active_write_source_identity_exact": active_write_identity_exact,
        "active_write_comparison_maximum_error": active_write_comparison_max_error,
        "linked_source_event_presence_exact": source_event_presence_exact,
        "exposure_comparison_count": exposure_comparison_count,
        "proposal_formation_exact_across_3_and_6_tick_exposure": exposure_formation_exact,
        "exposure_proposal_maximum_difference": exposure_max_difference,
        "control_live_comparison_count": role_comparison_count,
        "source_proposal_exact_between_control_and_live_before_commit": control_live_formation_exact,
        "control_live_proposal_maximum_difference": role_max_difference,
        "maximum_signal_reconstruction_error": maximum_signal_reconstruction_error,
        "maximum_modulation_vector_reconstruction_error": maximum_vector_reconstruction_error,
        "maximum_raw_delta_reconstruction_error": maximum_raw_delta_reconstruction_error,
        "proposal_chain_reconstruction_exact": reconstruction_exact,
        "observer_is_post_step_read_only": bool(study["observer_is_post_step_read_only"]),
        "runtime_hook_added": bool(study["runtime_hook_added"]),
        "runtime_semantics_changed": bool(study["runtime_semantics_changed"]),
        "proposal_or_write_rule_changed": bool(study["proposal_or_write_rule_changed"]),
        "random_stream_changed": bool(study["random_stream_changed"]),
    }
    passed = all(
        (
            pair_identity_exact,
            target_event_identity_exact,
            target_capture_count == expected_target_capture_count,
            active_write_identity_exact,
            source_event_presence_exact,
            exposure_formation_exact,
            control_live_formation_exact,
            complete_chain_exact,
            reconstruction_exact,
            bool(study["observer_is_post_step_read_only"]),
            not bool(study["runtime_hook_added"]),
            not bool(study["runtime_semantics_changed"]),
            not bool(study["proposal_or_write_rule_changed"]),
            not bool(study["random_stream_changed"]),
        )
    )
    status = (
        "qualified-sg09-fixed-bootstrap-proposal-chain-reconstruction-with-source-dependent-history-contrast"
        if passed
        else "sg09-proposal-chain-reconstruction-not-qualified"
    )

    assessment: dict[str, Any] = {
        "schema": SG09_PROPOSAL_FORMATION_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": bool(passed),
        "status": status,
        "study_report": study_path.name,
        "study_report_file_sha256": _sha256_file(study_path),
        "study_sha256": str(study["study_sha256"]),
        "target_registry": registry_path.name,
        "target_registry_file_sha256": _sha256_file(registry_path),
        "target_registry_sha256": str(registry["registry_sha256"]),
        "integrity_contract": integrity_contract,
        "linked_proposal_chain": {
            "unique_linked_source_event_count": linked_count,
            "association_assigned_count": association_assigned_count,
            "modulation_proposed_count": modulation_proposed_count,
            "edge_family_bound_count": family_bound_count,
            "safe_update_proposed_count": update_proposed_count,
            "transaction_prepared_count": transaction_prepared_count,
            "complete_chain_exact": complete_chain_exact,
            "eligibility_value_counts": [
                {"value": float(value), "count": int(count)}
                for value, count in sorted(eligibility_counter.items())
            ],
            "eligibility_age_counts": [
                {"value": int(value), "count": int(count)}
                for value, count in sorted(eligibility_age_counter.items())
            ],
            "target_identity_counts": [
                {
                    "target_kind": int(identity[0]),
                    "target_index": int(identity[1]),
                    "target_id": int(identity[2]),
                    "count": int(count),
                }
                for identity, count in sorted(target_counter.items())
            ],
            "event_budget_scale_counts": [
                {"value": float(value), "count": int(count)}
                for value, count in sorted(event_budget_counter.items())
            ],
            "family_clip_count": int(family_clip_count),
            "parameter_bound_count": int(parameter_bound_count),
        },
        "alignment_mode_comparison": {
            "common_linked_source_event_count": len(mode_pairs),
            "association_identity_changed_count": association_identity_changed_count,
            "historical_fact_changed_count": historical_fact_changed_count,
            "fact_contrast_changed_count": fact_contrast_changed_count,
            "modulation_signal_changed_count": modulation_signal_changed_count,
            "raw_delta_changed_count": raw_delta_changed_count,
            "raw_delta_sign_flip_count": raw_delta_sign_flip_count,
            "fact_weights_unchanged_count": fact_weights_unchanged_count,
            "target_weights_unchanged_count": target_weights_unchanged_count,
            "eligibility_value_unchanged_count": eligibility_unchanged_count,
            "association_alignment_changes_history_identity_not_control_weights": (
                len(mode_pairs) > 0
                and association_identity_changed_count == len(mode_pairs)
                and fact_weights_unchanged_count == len(mode_pairs)
                and target_weights_unchanged_count == len(mode_pairs)
                and eligibility_unchanged_count == len(mode_pairs)
            ),
            "mode_effect_is_source_dependent": raw_delta_sign_flip_count > 0,
        },
        "descriptive_fact_component_ranking": descriptive_component_ranking,
        "scientific_interpretation": {
            "sg09_fixed_bootstrap_upstream_chain_resolved": bool(passed),
            "association_winner_selects_historical_fact_reference": bool(passed),
            "objective_fact_contrast_and_fixed_weights_form_modulation_signal": bool(passed),
            "eligibility_carrier_scales_the_edge_forward_gate_delta": bool(passed),
            "exposure_duration_changes_proposal_formation": False,
            "control_vs_live_role_changes_source_proposal_before_commit": False,
            "alignment_mode_has_uniform_beneficial_direction": False,
            "component_ranking_is_descriptive_not_preregistered_qualification": True,
            "fixed_bootstrap_generalizes_to_evolved_addressing": False,
            "proposal_chain_justifies_keep_or_revert": False,
        },
        "authorized_claims": [
            "The fixed-bootstrap SG-09 observer reconstructs the registered delayed-association, fact-contrast, modulation, binding, bounded-update and transaction chain for every Stage-3C-42-linked source event.",
            "Three- versus six-tick exposure changes write lifetime at the target event but not the already-formed source proposal.",
            "Read-only-control and guarded-live arms form the same registered source proposal before commit.",
            "Changing association alignment changes the historical event identity and can change the fact contrast, modulation signal and edge delta while fixed control weights and the compared eligibility carrier remain unchanged.",
        ],
        "forbidden_claims": [
            "The association winner, fact coordinate or delta has engine-defined positive value.",
            "The fixed-bootstrap proposal chain proves causal credit quality, fitness, natural selection or cognition.",
            "The descriptive fact-component ranking authorizes retention, keep/revert or a scalar objective.",
            "The result generalizes to evolved addressing, multi-history recall, topology evolution or language.",
        ],
        "next_stage": (
            "No automatic retention or additional Stage-3C intervention is authorized. SG-09 is resolved only for the current fixed-bootstrap chain; future work must independently address bootstrap/addressing generalization or a value-free retention decision contract."
        ),
        "automatic_keep_or_revert_authorized": False,
        "permanent_retention_authorized": False,
        "value_or_fitness_claim_authorized": False,
    }
    assessment = _json_native(assessment)
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    return assessment


def _summary(assessment: dict[str, Any]) -> str:
    integrity = assessment["integrity_contract"]
    chain = assessment["linked_proposal_chain"]
    modes = assessment["alignment_mode_comparison"]
    ranking = assessment["descriptive_fact_component_ranking"][:3]
    lines = [
        "# SG-09 temporary-write proposal formation",
        "",
        f"- status: `{assessment['status']}`",
        f"- passed: `{str(assessment['passed']).lower()}`",
        f"- study SHA-256: `{assessment['study_sha256']}`",
        f"- assessment SHA-256: `{assessment['assessment_sha256']}`",
        "",
        "## Exact registered chain",
        "",
        f"- frozen target captures: `{integrity['actual_target_capture_count']}/{integrity['expected_target_capture_count']}`",
        f"- active-write source identity exact: `{str(integrity['active_write_source_identity_exact']).lower()}`",
        f"- unique linked source events: `{chain['unique_linked_source_event_count']}`",
        f"- complete association→modulation→binding→update→transaction chain: `{str(chain['complete_chain_exact']).lower()}`",
        f"- maximum signal reconstruction error: `{integrity['maximum_signal_reconstruction_error']}`",
        f"- 3/6-tick source proposal exact: `{str(integrity['proposal_formation_exact_across_3_and_6_tick_exposure']).lower()}`",
        f"- control/live source proposal exact: `{str(integrity['source_proposal_exact_between_control_and_live_before_commit']).lower()}`",
        "",
        "## Alignment comparison",
        "",
        f"- common linked source events: `{modes['common_linked_source_event_count']}`",
        f"- association identity changed: `{modes['association_identity_changed_count']}`",
        f"- modulation signal changed: `{modes['modulation_signal_changed_count']}`",
        f"- raw delta changed: `{modes['raw_delta_changed_count']}`",
        f"- raw delta sign flips: `{modes['raw_delta_sign_flip_count']}`",
        f"- fact/target weights and eligibility unchanged: `{modes['fact_weights_unchanged_count']}/{modes['target_weights_unchanged_count']}/{modes['eligibility_value_unchanged_count']}`",
        "",
        "## Descriptive fact coordinates",
        "",
    ]
    for item in ranking:
        lines.append(
            f"- `{item['coordinate_name']}`: mean absolute contribution "
            f"`{item['mean_absolute_signal_contribution']}`, dominant in "
            f"`{item['dominant_event_count']}` linked events"
        )
    lines.extend(
        [
            "",
            "This ranking is descriptive and was not a preregistered qualification gate. "
            "No value, fitness, retention or keep/revert claim is authorized.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--target-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    assessment = assess_sg09_proposal_formation(
        args.study_report, args.target_registry
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(assessment, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if args.summary_output:
        summary = Path(args.summary_output)
        summary.parent.mkdir(parents=True, exist_ok=True)
        summary.write_text(_summary(assessment), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": assessment["passed"],
                "status": assessment["status"],
                "assessment_sha256": assessment["assessment_sha256"],
            },
            ensure_ascii=False,
        )
    )


__all__ = [
    "SG09_PROPOSAL_FORMATION_ASSESSMENT_SCHEMA",
    "assess_sg09_proposal_formation",
]


if __name__ == "__main__":
    main()
