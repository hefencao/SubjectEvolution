"""SG-04 one-proposal multi-history aggregation contract audit.

The audit consumes the frozen SG-04 read-only study and reconstructs five
aggregation profiles without changing runtime state:

* authoritative top-1 primary history;
* duplicate-primary equal-fact control;
* zero-contrast-secondary equal-fact control;
* current runtime top-2 equal-fact aggregation;
* equal-proposal aggregation, where each history forms a normalized proposal
  before the two proposal vectors are averaged into one event proposal.

Similarity remains address evidence only.  Every profile emits at most one
proposal vector and shares the existing event L1 budget.  Operation counts are
reported as count-only instrumentation; they are not energy debits and do not
authorize a runtime multi-history selector.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..experiments.subject_vm_short_paired_study import _canonical_sha256
from ..subject_vm.association import SubjectVMDelayedAssociationCandidate
from ..subject_vm.config import SUBJECT_VM_MODULATION_FACT_WIDTH
from ..subject_vm.modulation import propose_modulation

SG04_MULTI_HISTORY_AGGREGATION_SCHEMA = (
    "se-subject-vm-sg04-multi-history-aggregation-assessment-v1"
)
_TOL = 1.0e-7
_EDGE_FAMILY = 4


def _load_json(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_canonical(payload: dict[str, Any], field: str, label: str) -> None:
    recorded = str(payload.get(field, ""))
    unsigned = dict(payload)
    unsigned.pop(field, None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _association(event_ids: Iterable[int]) -> SubjectVMDelayedAssociationCandidate:
    ids = tuple(int(value) for value in event_ids)
    if not ids:
        raise ValueError("aggregation audit requires at least one history")
    return SubjectVMDelayedAssociationCandidate(
        requested=True,
        assigned=True,
        associated_event_id=ids[0],
        associated_event_tick=0,
        delay_ticks=1,
        similarity=1.0,
        reason="assigned",
        selected_event_ids=ids,
        selected_event_ticks=tuple(0 for _ in ids),
        selected_delay_ticks=tuple(1 for _ in ids),
        selected_similarities=tuple(1.0 for _ in ids),
        evaluated_candidate_count=len(ids),
        above_threshold_candidate_count=len(ids),
    )


def _modulation_profile(
    *,
    cfg: Any,
    token: np.ndarray,
    current_facts: np.ndarray,
    historical_facts: np.ndarray,
    selected_ids: tuple[int, ...],
) -> dict[str, Any]:
    proposal = propose_modulation(
        cfg=cfg,
        current_token=np.asarray(token, dtype=np.float32),
        association=_association(selected_ids),
        current_facts=np.asarray(current_facts, dtype=np.float64),
        historical_facts=np.asarray(historical_facts, dtype=np.float64),
    )
    return {
        "requested": bool(proposal.requested),
        "proposed": bool(proposal.proposed),
        "reason": str(proposal.reason),
        "signal": float(proposal.signal),
        "vector": [float(value) for value in np.asarray(proposal.vector).tolist()],
    }


def _equal_proposal_profile(
    *,
    cfg: Any,
    token: np.ndarray,
    current_facts: np.ndarray,
    primary_facts: np.ndarray,
    secondary_facts: np.ndarray,
    selected_ids: tuple[int, int],
) -> dict[str, Any]:
    primary = _modulation_profile(
        cfg=cfg,
        token=token,
        current_facts=current_facts,
        historical_facts=primary_facts,
        selected_ids=(selected_ids[0],),
    )
    secondary = _modulation_profile(
        cfg=cfg,
        token=token,
        current_facts=current_facts,
        historical_facts=secondary_facts,
        selected_ids=(selected_ids[1],),
    )
    vector = np.clip(
        (
            np.asarray(primary["vector"], dtype=np.float64)
            + np.asarray(secondary["vector"], dtype=np.float64)
        )
        / 2.0,
        -float(cfg.proposal_clip),
        float(cfg.proposal_clip),
    ).astype(np.float32)
    signal = (float(primary["signal"]) + float(secondary["signal"])) / 2.0
    proposed = bool(np.any(vector != 0.0))
    return {
        "requested": True,
        "proposed": proposed,
        "reason": "proposed" if proposed else "zero-aggregate-proposal",
        "signal": float(signal),
        "vector": [float(value) for value in vector.tolist()],
        "per_history": [primary, secondary],
    }


def _candidate_from_runtime(events: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates: list[dict[str, Any]] = []
    for event in events:
        chain = event["edge_forward_gate_chain"]
        if bool(chain["family_bound"]):
            candidates.append(
                {
                    "target_kind": int(chain["target_kind"]),
                    "target_index": int(chain["target_index"]),
                    "target_id": int(chain["target_id"]),
                    "eligibility_value": float(chain["eligibility_value"]),
                    "eligibility_age": int(chain["eligibility_age"]),
                    "expected_parameter_value": float(
                        chain["expected_parameter_value"]
                    ),
                }
            )
    if not candidates:
        return None
    first = candidates[0]
    if any(candidate != first for candidate in candidates[1:]):
        raise ValueError("physical-neutral profiles disagree on target candidate")
    return first


def _float32_bits(value: float | np.float32) -> int:
    return int(np.asarray(np.float32(value)).view(np.uint32))


def _edge_chain(
    *,
    vector: list[float],
    proposed: bool,
    candidate: dict[str, Any] | None,
    update_cfg: Any,
    transaction_cfg: Any,
) -> dict[str, Any]:
    family_proposal = float(np.float32(vector[_EDGE_FAMILY]))
    if not proposed or family_proposal == 0.0:
        return {
            "family_proposal": family_proposal,
            "family_bound": False,
            "binding_reason": (
                "modulation-not-proposed" if not proposed else "zero-family-proposal"
            ),
            "raw_delta": 0.0,
            "bounded_delta": 0.0,
            "update_reason": "binding-not-requested" if not proposed else "family-not-bound",
            "event_budget_scale": 1.0,
            "transaction_prepared": False,
            "transaction_reason": "update-not-requested" if not proposed else "family-not-proposed",
            "transaction_cost_units": 0,
            "target_identity": None,
        }
    if candidate is None:
        return {
            "family_proposal": family_proposal,
            "family_bound": False,
            "binding_reason": "no-observed-valid-local-carrier",
            "raw_delta": 0.0,
            "bounded_delta": 0.0,
            "update_reason": "family-not-bound",
            "event_budget_scale": 1.0,
            "transaction_prepared": False,
            "transaction_reason": "family-not-proposed",
            "transaction_cost_units": 0,
            "target_identity": None,
        }

    eligibility = float(np.float32(candidate["eligibility_value"]))
    raw_value = family_proposal * eligibility * float(update_cfg.step_scale)
    raw = float(np.float32(raw_value))
    identity = {
        "target_kind": int(candidate["target_kind"]),
        "target_index": int(candidate["target_index"]),
        "target_id": int(candidate["target_id"]),
        "eligibility_value": eligibility,
        "eligibility_age": int(candidate["eligibility_age"]),
    }
    if abs(raw_value) < float(update_cfg.min_abs_delta):
        return {
            "family_proposal": family_proposal,
            "family_bound": True,
            "binding_reason": "bound",
            "raw_delta": raw,
            "bounded_delta": 0.0,
            "update_reason": "candidate-below-minimum",
            "event_budget_scale": 1.0,
            "transaction_prepared": False,
            "transaction_reason": "family-not-proposed",
            "transaction_cost_units": 0,
            "target_identity": identity,
        }

    clip = float(update_cfg.family_delta_clip[_EDGE_FAMILY])
    clipped = float(np.clip(raw_value, -clip, clip))
    budget_scale = (
        1.0
        if abs(clipped) <= float(update_cfg.event_l1_budget)
        else float(update_cfg.event_l1_budget) / abs(clipped)
    )
    candidate_delta = clipped * budget_scale
    current = float(np.float32(candidate["expected_parameter_value"]))
    low = float(update_cfg.parameter_lower_bounds[_EDGE_FAMILY])
    high = float(update_cfg.parameter_upper_bounds[_EDGE_FAMILY])
    next_value = float(np.clip(current + candidate_delta, low, high))
    final_delta = next_value - current
    if abs(final_delta) < float(update_cfg.min_abs_delta):
        return {
            "family_proposal": family_proposal,
            "family_bound": True,
            "binding_reason": "bound",
            "raw_delta": raw,
            "bounded_delta": 0.0,
            "update_reason": "parameter-bound-no-room",
            "event_budget_scale": float(budget_scale),
            "transaction_prepared": False,
            "transaction_reason": "family-not-proposed",
            "transaction_cost_units": 0,
            "target_identity": identity,
        }

    bounded = np.float32(final_delta)
    projected = np.float32(next_value)
    recomputed = np.float32(np.float32(current) + bounded)
    prepared = _float32_bits(recomputed) == _float32_bits(projected)
    transaction_reason = "prepared" if prepared else "projected-value-mismatch"
    return {
        "family_proposal": family_proposal,
        "family_bound": True,
        "binding_reason": "bound",
        "raw_delta": raw,
        "bounded_delta": float(bounded),
        "update_reason": "proposed",
        "event_budget_scale": float(budget_scale),
        "transaction_prepared": bool(prepared),
        "transaction_reason": transaction_reason,
        "transaction_cost_units": (
            int(transaction_cfg.base_cost_units)
            + int(transaction_cfg.per_target_cost_units)
            if prepared
            else 0
        ),
        "target_identity": identity,
    }


def _vector_error(left: list[float], right: list[float]) -> float:
    return float(
        np.max(
            np.abs(
                np.asarray(left, dtype=np.float64)
                - np.asarray(right, dtype=np.float64)
            ),
            initial=0.0,
        )
    )


def _chain_matches_runtime(
    reconstructed: dict[str, Any], runtime: dict[str, Any]
) -> bool:
    return bool(
        abs(float(reconstructed["family_proposal"]) - float(runtime["family_proposal"]))
        <= _TOL
        and abs(float(reconstructed["raw_delta"]) - float(runtime["raw_delta"]))
        <= _TOL
        and abs(
            float(reconstructed["bounded_delta"])
            - float(runtime["bounded_delta"])
        )
        <= _TOL
        and bool(reconstructed["transaction_prepared"])
        == bool(runtime["transaction_prepared"])
        and str(reconstructed["transaction_reason"])
        == str(runtime["transaction_reason"])
    )


def _operation_contract(fact_width: int) -> dict[str, dict[str, int]]:
    return {
        "top1-primary": {
            "selected_reference_count": 1,
            "distinct_reference_count": 1,
            "objective_fact_vector_reads": 1,
            "objective_fact_coordinate_reads": fact_width,
            "fact_aggregation_additions": 0,
            "fact_aggregation_divisions": 0,
            "modulation_evaluations": 1,
            "proposal_vector_aggregation_additions": 0,
            "proposal_vector_aggregation_divisions": 0,
            "proposal_output_count": 1,
            "event_budget_count": 1,
        },
        "duplicate-primary-control": {
            "selected_reference_count": 2,
            "distinct_reference_count": 1,
            "objective_fact_vector_reads": 1,
            "objective_fact_coordinate_reads": fact_width,
            "fact_aggregation_additions": fact_width,
            "fact_aggregation_divisions": fact_width,
            "modulation_evaluations": 1,
            "proposal_vector_aggregation_additions": 0,
            "proposal_vector_aggregation_divisions": 0,
            "proposal_output_count": 1,
            "event_budget_count": 1,
        },
        "zero-contrast-secondary-control": {
            "selected_reference_count": 2,
            "distinct_reference_count": 1,
            "objective_fact_vector_reads": 1,
            "objective_fact_coordinate_reads": fact_width,
            "fact_aggregation_additions": fact_width,
            "fact_aggregation_divisions": fact_width,
            "modulation_evaluations": 1,
            "proposal_vector_aggregation_additions": 0,
            "proposal_vector_aggregation_divisions": 0,
            "proposal_output_count": 1,
            "event_budget_count": 1,
        },
        "equal-fact-mean": {
            "selected_reference_count": 2,
            "distinct_reference_count": 2,
            "objective_fact_vector_reads": 2,
            "objective_fact_coordinate_reads": fact_width * 2,
            "fact_aggregation_additions": fact_width,
            "fact_aggregation_divisions": fact_width,
            "modulation_evaluations": 1,
            "proposal_vector_aggregation_additions": 0,
            "proposal_vector_aggregation_divisions": 0,
            "proposal_output_count": 1,
            "event_budget_count": 1,
        },
        "equal-proposal-mean": {
            "selected_reference_count": 2,
            "distinct_reference_count": 2,
            "objective_fact_vector_reads": 2,
            "objective_fact_coordinate_reads": fact_width * 2,
            "fact_aggregation_additions": 0,
            "fact_aggregation_divisions": 0,
            "modulation_evaluations": 2,
            "proposal_vector_aggregation_additions": 6,
            "proposal_vector_aggregation_divisions": 6,
            "proposal_output_count": 1,
            "event_budget_count": 1,
        },
    }


def assess_sg04_multi_history_aggregation(
    *,
    sg04_study_report: str | Path,
    sg04_assessment: str | Path,
    aggregation_registry: str | Path,
    source_registry: str | Path,
) -> dict[str, Any]:
    study_path = Path(sg04_study_report).resolve()
    assessment_path = Path(sg04_assessment).resolve()
    registry_path = Path(aggregation_registry).resolve()
    source_registry_path = Path(source_registry).resolve()
    study = _load_json(study_path)
    prior = _load_json(assessment_path)
    registry = _load_json(registry_path)
    source = _load_json(source_registry_path)

    if study.get("schema") != "se-subject-vm-sg04-addressing-sensitivity-study-v1":
        raise ValueError("unsupported SG-04 source study")
    if prior.get("schema") != "se-subject-vm-sg04-addressing-sensitivity-assessment-v1":
        raise ValueError("unsupported SG-04 source assessment")
    if registry.get("schema") != "se-subject-vm-sg04-multi-history-aggregation-registry-v1":
        raise ValueError("unsupported aggregation registry")
    _validate_canonical(study, "study_sha256", "SG-04 source study")
    _validate_canonical(prior, "assessment_sha256", "SG-04 source assessment")
    _validate_canonical(registry, "registry_sha256", "aggregation registry")
    _validate_canonical(source, "registry_sha256", "SG-09 source registry")
    if str(registry["source_study_sha256"]) != str(study["study_sha256"]):
        raise ValueError("aggregation registry source study mismatch")
    if str(registry["source_assessment_sha256"]) != str(prior["assessment_sha256"]):
        raise ValueError("aggregation registry source assessment mismatch")
    if str(registry["source_registry_sha256"]) != str(source["registry_sha256"]):
        raise ValueError("aggregation registry source registry mismatch")

    expected_profiles = [
        "top1-primary",
        "duplicate-primary-control",
        "zero-contrast-secondary-control",
        "equal-fact-mean",
        "equal-proposal-mean",
    ]
    if [item["name"] for item in registry["profiles"]] != expected_profiles:
        raise ValueError("aggregation profile panel changed")
    if bool(registry["forbidden"]["similarity_weighted_proposal_strength"]) is not True:
        raise ValueError("aggregation registry must forbid similarity-weighted strength")
    if bool(registry["forbidden"]["choose_profile_from_outcomes"]) is not True:
        raise ValueError("aggregation registry must forbid outcome-selected profiles")

    config_path = Path(source["source_generation"]["config"])
    cfg = load_config(config_path).subject_vm
    branches = {
        (int(branch["seed"]), str(branch["profile"])): branch
        for branch in study["branches"]
    }
    target_ids: dict[int, list[int]] = defaultdict(list)
    for item in source["target_mode_events"]:
        if str(item["mode"]) == "aligned":
            target_ids[int(item["seed"])].append(int(item["target_event_id"]))
    if sum(len(values) for values in target_ids.values()) != 20:
        raise ValueError("aggregation audit requires twenty frozen target events")

    counters: Counter[str] = Counter()
    per_source: list[dict[str, Any]] = []
    all_details: list[dict[str, Any]] = []
    maximum_errors = {
        "duplicate_primary_control_vector": 0.0,
        "zero_contrast_secondary_control_vector": 0.0,
        "equal_fact_runtime_vector": 0.0,
    }

    for seed in sorted(target_ids):
        latest_top1 = branches[(seed, "latest-top1")]
        latest_top2 = branches[(seed, "latest-top2")]
        top1_index = {int(event["event_id"]): event for event in latest_top1["event_records"]}
        top2_index = {int(event["event_id"]): event for event in latest_top2["event_records"]}
        runtime_profiles = [
            branches[(seed, name)]
            for name in ("latest-top1", "oldest-top1", "latest-top2", "oldest-top2")
        ]
        runtime_indexes = [
            {int(event["event_id"]): event for event in branch["event_records"]}
            for branch in runtime_profiles
        ]
        source_counts: Counter[str] = Counter()
        source_details: list[dict[str, Any]] = []

        for target_event_id in target_ids[seed]:
            top1 = top1_index[target_event_id]
            top2 = top2_index[target_event_id]
            selected = tuple(int(value) for value in top2["association"]["selected_event_ids"])
            if len(selected) != 2:
                raise ValueError("frozen top-2 target lacks two selected histories")
            if selected[0] != int(top1["association"]["selected_event_ids"][0]):
                raise ValueError("top-2 primary history differs from top-1")
            if any(value not in top2_index for value in selected):
                raise ValueError("selected history is absent from frozen trace")

            current = np.asarray(top1["current_objective_facts"], dtype=np.float64)
            primary = np.asarray(
                top2_index[selected[0]]["current_objective_facts"], dtype=np.float64
            )
            secondary = np.asarray(
                top2_index[selected[1]]["current_objective_facts"], dtype=np.float64
            )
            token = np.asarray(top1["thought_token"], dtype=np.float32)
            profiles = {
                "top1-primary": _modulation_profile(
                    cfg=cfg.modulation,
                    token=token,
                    current_facts=current,
                    historical_facts=primary,
                    selected_ids=(selected[0],),
                ),
                "duplicate-primary-control": _modulation_profile(
                    cfg=cfg.modulation,
                    token=token,
                    current_facts=current,
                    historical_facts=(primary + primary) / 2.0,
                    selected_ids=selected,
                ),
                "zero-contrast-secondary-control": _modulation_profile(
                    cfg=cfg.modulation,
                    token=token,
                    current_facts=current,
                    historical_facts=(primary + current) / 2.0,
                    selected_ids=selected,
                ),
                "equal-fact-mean": _modulation_profile(
                    cfg=cfg.modulation,
                    token=token,
                    current_facts=current,
                    historical_facts=(primary + secondary) / 2.0,
                    selected_ids=selected,
                ),
                "equal-proposal-mean": _equal_proposal_profile(
                    cfg=cfg.modulation,
                    token=token,
                    current_facts=current,
                    primary_facts=primary,
                    secondary_facts=secondary,
                    selected_ids=(selected[0], selected[1]),
                ),
            }
            candidate = _candidate_from_runtime(
                [index[target_event_id] for index in runtime_indexes]
            )
            chains = {
                name: _edge_chain(
                    vector=profile["vector"],
                    proposed=bool(profile["proposed"]),
                    candidate=candidate,
                    update_cfg=cfg.update_safety,
                    transaction_cfg=cfg.transaction,
                )
                for name, profile in profiles.items()
            }

            duplicate_error = _vector_error(
                profiles["duplicate-primary-control"]["vector"],
                profiles["top1-primary"]["vector"],
            )
            zero_error = _vector_error(
                profiles["zero-contrast-secondary-control"]["vector"],
                profiles["top1-primary"]["vector"],
            )
            equal_fact_runtime_error = _vector_error(
                profiles["equal-fact-mean"]["vector"],
                top2["modulation"]["vector"],
            )
            maximum_errors["duplicate_primary_control_vector"] = max(
                maximum_errors["duplicate_primary_control_vector"], duplicate_error
            )
            maximum_errors["zero_contrast_secondary_control_vector"] = max(
                maximum_errors["zero_contrast_secondary_control_vector"], zero_error
            )
            maximum_errors["equal_fact_runtime_vector"] = max(
                maximum_errors["equal_fact_runtime_vector"], equal_fact_runtime_error
            )
            duplicate_exact = duplicate_error <= _TOL
            zero_exact = zero_error <= _TOL
            equal_fact_runtime_exact = (
                equal_fact_runtime_error <= _TOL
                and _chain_matches_runtime(
                    chains["equal-fact-mean"], top2["edge_forward_gate_chain"]
                )
            )
            top1_runtime_exact = _chain_matches_runtime(
                chains["top1-primary"], top1["edge_forward_gate_chain"]
            )
            proposal_vs_fact_vector_changed = bool(
                _vector_error(
                    profiles["equal-proposal-mean"]["vector"],
                    profiles["equal-fact-mean"]["vector"],
                )
                > _TOL
            )
            proposal_vs_fact_sign_changed = bool(
                np.sign(chains["equal-proposal-mean"]["bounded_delta"])
                != np.sign(chains["equal-fact-mean"]["bounded_delta"])
            )
            proposal_vs_fact_transaction_changed = bool(
                bool(chains["equal-proposal-mean"]["transaction_prepared"])
                != bool(chains["equal-fact-mean"]["transaction_prepared"])
            )
            proposal_vs_fact_target_changed = bool(
                chains["equal-proposal-mean"]["target_identity"]
                != chains["equal-fact-mean"]["target_identity"]
            )
            top1_vs_proposal_sign_changed = bool(
                np.sign(chains["equal-proposal-mean"]["bounded_delta"])
                != np.sign(chains["top1-primary"]["bounded_delta"])
            )

            flags = {
                "duplicate_primary_exact": duplicate_exact,
                "zero_contrast_secondary_exact": zero_exact,
                "top1_runtime_reconstructed": top1_runtime_exact,
                "equal_fact_runtime_reconstructed": equal_fact_runtime_exact,
                "equal_proposal_vs_equal_fact_vector_changed": proposal_vs_fact_vector_changed,
                "equal_proposal_vs_equal_fact_bounded_delta_sign_changed": proposal_vs_fact_sign_changed,
                "equal_proposal_vs_equal_fact_transaction_changed": proposal_vs_fact_transaction_changed,
                "equal_proposal_vs_equal_fact_target_changed": proposal_vs_fact_target_changed,
                "equal_proposal_vs_top1_bounded_delta_sign_changed": top1_vs_proposal_sign_changed,
            }
            for key, value in flags.items():
                counters[key] += int(value)
                source_counts[key] += int(value)
            if candidate is None and any(
                profile["proposed"] for profile in profiles.values()
            ):
                counters["nonzero_profile_without_observed_candidate"] += 1
                source_counts["nonzero_profile_without_observed_candidate"] += 1

            detail = {
                "seed": seed,
                "target_event_id": target_event_id,
                "selected_event_ids": list(selected),
                "profiles": {
                    name: {
                        "signal": float(profile["signal"]),
                        "vector": profile["vector"],
                        "proposed": bool(profile["proposed"]),
                        "edge_chain": chains[name],
                    }
                    for name, profile in profiles.items()
                },
                "flags": flags,
            }
            source_details.append(detail)
            all_details.append(detail)

        per_source.append(
            {
                "seed": seed,
                "target_event_count": len(source_details),
                "duplicate_primary_exact": (
                    source_counts["duplicate_primary_exact"] == len(source_details)
                ),
                "zero_contrast_secondary_exact": (
                    source_counts["zero_contrast_secondary_exact"]
                    == len(source_details)
                ),
                "top1_runtime_reconstructed": (
                    source_counts["top1_runtime_reconstructed"] == len(source_details)
                ),
                "equal_fact_runtime_reconstructed": (
                    source_counts["equal_fact_runtime_reconstructed"]
                    == len(source_details)
                ),
                "normalization_placement_structurally_robust": not any(
                    source_counts[key]
                    for key in (
                        "equal_proposal_vs_equal_fact_bounded_delta_sign_changed",
                        "equal_proposal_vs_equal_fact_transaction_changed",
                        "equal_proposal_vs_equal_fact_target_changed",
                    )
                ),
                "equal_proposal_vs_equal_fact_vector_changed_target_count": source_counts[
                    "equal_proposal_vs_equal_fact_vector_changed"
                ],
                "equal_proposal_vs_equal_fact_sign_changed_target_count": source_counts[
                    "equal_proposal_vs_equal_fact_bounded_delta_sign_changed"
                ],
                "equal_proposal_vs_equal_fact_transaction_changed_target_count": source_counts[
                    "equal_proposal_vs_equal_fact_transaction_changed"
                ],
                "details_sha256": _canonical_sha256({"details": source_details}),
            }
        )

    target_count = len(all_details)
    operation_contract = _operation_contract(SUBJECT_VM_MODULATION_FACT_WIDTH)
    additional_distinct_reference_reads = (
        operation_contract["equal-fact-mean"]["distinct_reference_count"]
        - operation_contract["top1-primary"]["distinct_reference_count"]
    )
    additional_fact_coordinate_reads = (
        operation_contract["equal-fact-mean"]["objective_fact_coordinate_reads"]
        - operation_contract["top1-primary"]["objective_fact_coordinate_reads"]
    )
    control_exact = bool(
        counters["duplicate_primary_exact"] == target_count
        and counters["zero_contrast_secondary_exact"] == target_count
    )
    runtime_reconstruction_exact = bool(
        counters["top1_runtime_reconstructed"] == target_count
        and counters["equal_fact_runtime_reconstructed"] == target_count
        and counters["nonzero_profile_without_observed_candidate"] == 0
    )
    one_proposal_budget_exact = all(
        item["proposal_output_count"] == 1 and item["event_budget_count"] == 1
        for item in operation_contract.values()
    )
    aggregation_contract_qualified = bool(
        control_exact
        and runtime_reconstruction_exact
        and one_proposal_budget_exact
        and additional_distinct_reference_reads == 1
        and additional_fact_coordinate_reads == SUBJECT_VM_MODULATION_FACT_WIDTH
    )
    normalization_placement_robust_source_count = sum(
        int(item["normalization_placement_structurally_robust"])
        for item in per_source
    )
    normalization_placement_qualified = (
        normalization_placement_robust_source_count == len(per_source)
    )
    status = (
        "sg04-one-proposal-contract-qualified-normalization-placement-sensitive-runtime-cost-debit-missing"
        if aggregation_contract_qualified and not normalization_placement_qualified
        else "sg04-one-proposal-aggregation-contract-not-qualified"
    )

    payload: dict[str, Any] = {
        "schema": SG04_MULTI_HISTORY_AGGREGATION_SCHEMA,
        "project_version": __version__,
        "passed": bool(aggregation_contract_qualified),
        "status": status,
        "source_study": study_path.name,
        "source_study_file_sha256": _sha256_file(study_path),
        "source_study_sha256": study["study_sha256"],
        "source_assessment": assessment_path.name,
        "source_assessment_file_sha256": _sha256_file(assessment_path),
        "source_assessment_sha256": prior["assessment_sha256"],
        "aggregation_registry": registry_path.name,
        "aggregation_registry_file_sha256": _sha256_file(registry_path),
        "aggregation_registry_sha256": registry["registry_sha256"],
        "source_registry": source_registry_path.name,
        "source_registry_file_sha256": _sha256_file(source_registry_path),
        "source_registry_sha256": source["registry_sha256"],
        "source_count": len(per_source),
        "target_event_count": target_count,
        "integrity_contract": {
            "duplicate_primary_exact_target_count": counters[
                "duplicate_primary_exact"
            ],
            "zero_contrast_secondary_exact_target_count": counters[
                "zero_contrast_secondary_exact"
            ],
            "top1_runtime_reconstructed_target_count": counters[
                "top1_runtime_reconstructed"
            ],
            "equal_fact_runtime_reconstructed_target_count": counters[
                "equal_fact_runtime_reconstructed"
            ],
            "maximum_reconstruction_errors": maximum_errors,
            "nonzero_profile_without_observed_candidate_count": counters[
                "nonzero_profile_without_observed_candidate"
            ],
            "one_proposal_output_per_event": one_proposal_budget_exact,
            "one_event_budget_per_event": one_proposal_budget_exact,
            "similarity_used_as_proposal_strength": False,
            "profile_selected_from_outcomes": False,
            "runtime_state_changed": False,
        },
        "operation_count_contract": {
            "profiles": operation_contract,
            "additional_distinct_reference_reads_top2_over_top1": additional_distinct_reference_reads,
            "additional_fact_coordinate_reads_top2_over_top1": additional_fact_coordinate_reads,
            "count_only_not_energy_debit": True,
            "runtime_physical_cost_debit_present": False,
        },
        "aggregation_contract": {
            "one_proposal_contract_qualified": aggregation_contract_qualified,
            "normalization_placement_robust_source_count": normalization_placement_robust_source_count,
            "required_normalization_placement_robust_source_count": len(per_source),
            "normalization_placement_qualified": normalization_placement_qualified,
            "equal_proposal_vs_equal_fact_vector_changed_target_count": counters[
                "equal_proposal_vs_equal_fact_vector_changed"
            ],
            "equal_proposal_vs_equal_fact_bounded_delta_sign_changed_target_count": counters[
                "equal_proposal_vs_equal_fact_bounded_delta_sign_changed"
            ],
            "equal_proposal_vs_equal_fact_transaction_changed_target_count": counters[
                "equal_proposal_vs_equal_fact_transaction_changed"
            ],
            "equal_proposal_vs_equal_fact_target_changed_target_count": counters[
                "equal_proposal_vs_equal_fact_target_changed"
            ],
            "equal_proposal_vs_top1_bounded_delta_sign_changed_target_count": counters[
                "equal_proposal_vs_top1_bounded_delta_sign_changed"
            ],
        },
        "per_source": per_source,
        "target_detail_digest_sha256": _canonical_sha256({"details": all_details}),
        "scientific_interpretation": {
            "candidate_count_alone_changes_top1_proposal": False,
            "zero_contrast_secondary_changes_top1_proposal": False,
            "normalization_placement_changes_multi_history_proposal": not normalization_placement_qualified,
            "equal_fact_or_equal_proposal_selected_as_runtime_policy": False,
            "one_proposal_budget_can_be_stated_without_value_weights": aggregation_contract_qualified,
            "physical_cost_and_source_health_qualified": False,
        },
        "authorized_claims": [
            "Duplicate-primary and zero-contrast-secondary controls preserve the authoritative top-1 proposal on the frozen panel.",
            "The existing runtime top-2 equal-fact aggregation is exactly reconstructed from the frozen trace.",
            "A multi-history event can retain one proposal vector and one event budget while explicitly counting the additional reference and fact-coordinate reads.",
            "Equal-fact and equal-proposal normalization placements are not structurally interchangeable on the frozen panel.",
        ],
        "forbidden_claims": [
            "Equal-fact or equal-proposal aggregation is better, more valuable, fitter, or authorized for runtime use.",
            "Similarity may scale proposal strength.",
            "Count-only operation units are an entity-energy debit or a source-health qualification.",
            "The result authorizes top-2, multi-head, retention, or permanent graph writes.",
        ],
        "next_stage": (
            "Do not implement runtime multi-history aggregation from this panel. A new independent contract must choose an aggregation placement without outcome selection, assign a physical debit for the additional reference/fact reads, and pass source-health plus top-1/duplicate/zero-content controls."
        ),
        "runtime_multi_history_authorized": False,
        "runtime_cost_debit_authorized": False,
        "retention_authorized": False,
    }
    payload["assessment_sha256"] = _canonical_sha256(payload)
    return payload


def _summary(payload: dict[str, Any]) -> str:
    integrity = payload["integrity_contract"]
    contract = payload["aggregation_contract"]
    costs = payload["operation_count_contract"]
    return "\n".join(
        [
            "# SG-04 one-proposal multi-history aggregation",
            "",
            f"- status: `{payload['status']}`",
            f"- passed: `{str(payload['passed']).lower()}`",
            f"- assessment SHA-256: `{payload['assessment_sha256']}`",
            "",
            "## Controls and reconstruction",
            "",
            f"- duplicate-primary exact: `{integrity['duplicate_primary_exact_target_count']}/{payload['target_event_count']}`",
            f"- zero-contrast-secondary exact: `{integrity['zero_contrast_secondary_exact_target_count']}/{payload['target_event_count']}`",
            f"- top-1 runtime reconstruction: `{integrity['top1_runtime_reconstructed_target_count']}/{payload['target_event_count']}`",
            f"- equal-fact runtime reconstruction: `{integrity['equal_fact_runtime_reconstructed_target_count']}/{payload['target_event_count']}`",
            "",
            "## Normalization placement",
            "",
            f"- robust sources: `{contract['normalization_placement_robust_source_count']}/{contract['required_normalization_placement_robust_source_count']}`",
            f"- vector changes: `{contract['equal_proposal_vs_equal_fact_vector_changed_target_count']}/{payload['target_event_count']}`",
            f"- bounded-delta sign changes: `{contract['equal_proposal_vs_equal_fact_bounded_delta_sign_changed_target_count']}/{payload['target_event_count']}`",
            f"- transaction changes: `{contract['equal_proposal_vs_equal_fact_transaction_changed_target_count']}/{payload['target_event_count']}`",
            "",
            "## Count-only operation contract",
            "",
            f"- additional distinct history reads: `{costs['additional_distinct_reference_reads_top2_over_top1']}`",
            f"- additional Objective-Fact coordinate reads: `{costs['additional_fact_coordinate_reads_top2_over_top1']}`",
            "- one proposal output and one event budget are preserved.",
            "- no physical energy debit or source-health qualification is authorized.",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sg04-study-report", required=True)
    parser.add_argument("--sg04-assessment", required=True)
    parser.add_argument("--aggregation-registry", required=True)
    parser.add_argument("--source-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess_sg04_multi_history_aggregation(
        sg04_study_report=args.sg04_study_report,
        sg04_assessment=args.sg04_assessment,
        aggregation_registry=args.aggregation_registry,
        source_registry=args.source_registry,
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.summary_output:
        summary = Path(args.summary_output)
        summary.parent.mkdir(parents=True, exist_ok=True)
        summary.write_text(_summary(result), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": result["passed"],
                "status": result["status"],
                "assessment_sha256": result["assessment_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
