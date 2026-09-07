from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

from se.cfg import load_config
from se.differentiation.physiology import PHYSIOLOGY_GENE_COUNT, physiology_phenotype
from se.execution import ActionResolutionSnapshot, DeterministicActionConflictResolver
from se.intents import ActionIntentBatch, empty_resolutions
from se.policy import Action, ParametricPolicy
from se.runtime.share_settlement import commit_shares, finalize_share_capacity
from se.runtime.subject_vm_activation import _stage_pre_mask_candidate_residuals
from se.subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
    derive_action_candidates,
    evaluate_action_candidates,
)
from se.subject_vm.ports import SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES, subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.recall_request import emit_graph_token_cognition_operation
from se.subject_vm.trace import SubjectVMThoughtTokenBatch

HERE = Path(__file__).resolve().parent
OUT = HERE / "mechanical_basis.json"
SCHEMA = "se-knowledge-compositional-donor-source-health-mechanical-basis-v1"
CFG_PATH = Path("studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json")
STORE = 0.29
REQUEST = 0.10
EPS = 1.0e-8


def canonical_sha256(value: dict[str, Any]) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def _cfg():
    base = load_config(CFG_PATH)
    return replace(base, social=replace(base.social, share_schema="energy-and-raw-resource-need-balanced-v1"))


def _genotype_and_capacity(hidden_y: int, hidden_x: int):
    cfg = _cfg()
    count = 5
    width = ParametricPolicy.genome_size_for_config(cfg)
    start = ParametricPolicy.physiology_gene_start(cfg)
    genotype = np.zeros((count, width), dtype=np.float32)
    low = np.ones(4, dtype=np.float32)
    low[int(hidden_x)] = np.float32(-1.0)
    storage_start = start + PHYSIOLOGY_GENE_COUNT
    genotype[1 + int(hidden_y), storage_start : storage_start + 4] = low
    phenotype = physiology_phenotype(genotype, cfg, gene_start=start)
    return cfg, genotype, np.asarray(phenotype.resource_store_capacity, dtype=np.float64)


def _state(hidden_y: int, hidden_x: int):
    cfg, genotype, capacities = _genotype_and_capacity(hidden_y, hidden_x)
    count = 5
    stores = np.full((count, 4), STORE, dtype=np.float32)
    stores[0] = np.float32(0.0)
    # Four role cues are physical energy facts; hidden capacity is never encoded in them.
    energy = np.asarray([9.0, 2.0, 4.0, 6.0, 8.0], dtype=np.float32)
    entities = SimpleNamespace(
        alive=np.ones(count, dtype=bool),
        energy=energy.copy(),
        shared_energy_received_total=np.zeros(count, dtype=np.float32),
        resource_store=stores.copy(),
        genotype=genotype.copy(),
    )
    snapshot = ActionResolutionSnapshot(
        active=np.arange(count, dtype=np.int32),
        cells=np.zeros(count, dtype=np.int32),
        entity_id=np.arange(823100, 823105, dtype=np.uint64),
        alive=np.ones(count, dtype=bool),
        energy=energy.copy(),
        fertility=np.ones(count, dtype=np.float32),
        primary_subject_id=np.arange(823200, 823205, dtype=np.uint64),
        free_slot_count=0,
        resource_store=stores.copy(),
        resource_store_capacity=capacities.astype(np.float32),
    )
    return cfg, entities, snapshot, capacities


def _intent(target: int, channel: int) -> ActionIntentBatch:
    return ActionIntentBatch(
        intent_id=np.asarray([1], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([823100], dtype=np.uint64),
        action=np.asarray([int(Action.SHARE)], dtype=np.int16),
        target_index=np.asarray([1 + int(target)], dtype=np.int32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        sampled_probability=np.ones(1, dtype=np.float32),
        submit_tick=1,
        argument_coordinates=np.asarray([[1 + int(channel)]], dtype=np.int16),
        argument_values=np.asarray([[REQUEST]], dtype=np.float32),
    )


def _candidate(target: int, channel: int) -> SubjectVMActionCandidateBatch:
    return SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([int(Action.SHARE)], dtype=np.int16),
        entity_reference_slots=np.asarray([1 + int(target)], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([823101 + int(target)], dtype=np.uint64),
        argument_coordinates=np.asarray([[1 + int(channel)]], dtype=np.int16),
        argument_values=np.asarray([[REQUEST]], dtype=np.float32),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    ).normalized()


class _ResidualRuntime:
    def __init__(self, candidate: SubjectVMActionCandidateBatch) -> None:
        self.cfg = unified_subject_vm_capability_config()
        self.last_emitted_action_candidates = candidate
        self.last_emitted_cognition_operation = None
        self.entity_relation_working_set_enabled = False

    def evaluate_action_candidates(self, candidates, *, supply, demand):
        return evaluate_action_candidates(candidates, supply=supply, demand=demand)

    def record_candidate_results(self, **_kwargs) -> None:
        return None

    def stage_candidate_residuals_for_rows(self, *_args) -> None:
        return None


def _residual(hidden_y: int, hidden_x: int, target: int, channel: int) -> tuple[bool, float]:
    cfg, entities, snapshot, _ = _state(hidden_y, hidden_x)
    candidate = _candidate(target, channel)
    runtime = _ResidualRuntime(candidate)
    simulation = SimpleNamespace(
        subject_vm=runtime,
        entities=SimpleNamespace(
            entity_id=snapshot.entity_id,
            primary_subject_id=snapshot.primary_subject_id,
            alive=snapshot.alive,
            energy=entities.energy,
            resource_store=entities.resource_store,
            genotype=entities.genotype,
        ),
        cfg=cfg,
        tick=1,
    )
    evaluated = _stage_pre_mask_candidate_residuals(
        simulation,
        active_rows=np.arange(5, dtype=np.int32),
        energy=entities.energy,
        candidates=candidate,
        operation=None,
    )
    if evaluated is None:
        raise RuntimeError("positive SHARE residual fixture produced no evaluation")
    return bool(evaluated.feasible[0]), float(evaluated.residuals[0])


def _direction_fact() -> bool:
    cfg, _, snapshot, _ = _state(0, 0)
    intents = _intent(0, 0)
    resolutions = empty_resolutions(intents)
    proposal = DeterministicActionConflictResolver(cfg)._resolve_shares(snapshot, intents, resolutions)
    return bool(
        proposal.source_indices is not None
        and proposal.receiver_indices is not None
        and int(proposal.source_indices[0]) == 1
        and int(proposal.receiver_indices[0]) == 0
        and float(proposal.requested_amounts[0]) > 0.0
    )


def _commit(hidden_y: int, hidden_x: int, target: int, channel: int) -> float:
    cfg, entities, snapshot, _ = _state(hidden_y, hidden_x)
    intents = _intent(target, channel)
    resolutions = empty_resolutions(intents)
    proposal = DeterministicActionConflictResolver(cfg)._resolve_shares(snapshot, intents, resolutions)
    final = finalize_share_capacity(
        cfg=cfg,
        entities=entities,
        physiology_gene_start=ParametricPolicy.physiology_gene_start(cfg),
        neutralize_store_allocation=False,
        tick=1,
        share=proposal,
        resolutions=resolutions,
    )
    _, raw = commit_shares(
        entities=entities,
        social=None,
        social_connections_enabled=False,
        share=final,
    )
    return float(np.asarray(raw, dtype=np.float64).sum())


def _positive_token_candidate() -> dict[str, Any]:
    vm = unified_subject_vm_capability_config()
    token = np.zeros((1, 24), dtype=np.float32)
    token[0, vm.activation.candidate_action_token_ports[int(Action.SHARE)]] = np.float32(1.0)
    token[0, vm.activation.candidate_argument_token_ports[2]] = np.float32(REQUEST)
    token[0, vm.activation.entity_reference_token_ports[3]] = np.float32(1.0)
    batch = SubjectVMThoughtTokenBatch(
        tick=1,
        rows=np.asarray([0], dtype=np.int32),
        emitted=np.asarray([True]),
        tokens=token,
        action_potentials=np.zeros((1, len(Action)), dtype=np.float32),
    )
    operation = emit_graph_token_cognition_operation(
        batch, cfg=vm.thought_event.recall.request_emission, cognition_ordinal=1
    )
    if operation is None:
        raise RuntimeError("positive token did not form ordered cognition operation")
    operation = replace(
        operation,
        entity_reference_slots=np.asarray([3], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([823103], dtype=np.uint64),
    )
    candidate, accounting = derive_action_candidates(
        operation_tokens=operation.operation_tokens,
        emitted=operation.emitted,
        action_ports=vm.activation.candidate_action_token_ports,
        argument_ports=vm.activation.candidate_argument_token_ports,
        rows=operation.rows,
        cognition_ordinals=operation.cognition_ordinals,
        entity_reference_slots=operation.entity_reference_slots,
        entity_reference_entity_ids=operation.entity_reference_entity_ids,
        objective_item_parent_ids=operation.objective_item_reference_ids,
        objective_item_target_entity_ids=operation.objective_item_target_entity_ids,
        objective_item_reference_invalid=operation.objective_item_reference_invalid,
        relation_reference_slots=operation.relation_reference_slots,
        relation_reference_event_ids=operation.relation_reference_event_ids,
        relation_source_entity_ids=operation.relation_source_entity_ids,
        relation_target_entity_ids=operation.relation_target_entity_ids,
        relation_source_subject_ids=operation.relation_source_subject_ids,
        relation_target_subject_ids=operation.relation_target_subject_ids,
    )
    if candidate is None:
        raise RuntimeError("positive token did not produce candidate")
    return {
        "emitted_candidates": int(accounting.emitted_candidates),
        "action": int(candidate.action_ids[0]),
        "target_slot": int(candidate.entity_reference_slots[0]),
        "argument_coordinate": int(candidate.argument_coordinates[0, 0]),
        "argument_value": float(candidate.argument_values[0, 0]),
    }


def build_basis() -> dict[str, Any]:
    hidden_results: dict[str, Any] = {}
    residual_reference: tuple[bool, float] | None = None
    all_residual_alias = True
    all_unique_positive = True
    all_component_zero = True
    min_positive = float("inf")
    for hidden_y in range(4):
        for hidden_x in range(4):
            residuals = [
                _residual(hidden_y, hidden_x, target, channel)
                for target in range(4)
                for channel in range(4)
            ]
            if residual_reference is None:
                residual_reference = residuals[0]
            all_residual_alias &= len(set(residuals)) == 1 and residuals[0] == residual_reference
            progress = [
                _commit(hidden_y, hidden_x, target, channel)
                for target in range(4)
                for channel in range(4)
            ]
            positive = [i for i, value in enumerate(progress) if value > EPS]
            expected = hidden_y * 4 + hidden_x
            all_unique_positive &= positive == [expected]
            min_positive = min(min_positive, progress[expected])
            target_cut = progress[((hidden_y + 1) % 4) * 4 + hidden_x]
            argument_cut = progress[hidden_y * 4 + ((hidden_x + 1) % 4)]
            both_cut = progress[((hidden_y + 1) % 4) * 4 + ((hidden_x + 1) % 4)]
            all_component_zero &= target_cut == 0.0 and argument_cut == 0.0 and both_cut == 0.0
            hidden_results[f"Y{hidden_y}_X{hidden_x}"] = {
                "positive_indices": positive,
                "expected_index": expected,
                "intact_progress": progress[expected],
                "target_cut_progress": target_cut,
                "argument_cut_progress": argument_cut,
                "both_cut_progress": both_cut,
            }
    cfg, _, _, capacities = _state(0, 0)
    reserve = float(cfg.social.resource_share_reserve_fraction)
    neutral_capacity = float(capacities[2, 0])
    hidden_low_capacity = float(capacities[1, 0])
    token = _positive_token_candidate()
    names = subject_vm_input_port_names(unified_subject_vm_capability_config().activation)
    facts = {
        "positive_argument_candidate_reachable": (
            token["action"] == int(Action.SHARE)
            and token["argument_coordinate"] == 2
            and token["argument_value"] > 0.0
        ),
        "positive_SHARE_means_target_to_proposer": _direction_fact(),
        "all_16_hidden_assignments_pre_mask_residual_alias": all_residual_alias,
        "all_16_hidden_assignments_unique_positive_commit": all_unique_positive,
        "all_16_hidden_assignments_component_cuts_exact_zero": all_component_zero,
        "common_store_below_neutral_reserve": STORE < reserve * neutral_capacity,
        "common_store_above_hidden_low_reserve": STORE > reserve * hidden_low_capacity,
        "hidden_capacity_absent_from_entity_reference_float_features": (
            "capacity" not in " ".join(SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES)
        ),
        "hidden_capacity_absent_from_ordinary86D_port_names": not any(
            "capacity" in name for name in names
        ),
        "entity_energy_ratio_is_visible_neutral_role_cue": "energy-ratio" in SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES,
        "stable_entity_identity_absent_from_float_feature_names": not any(
            "entity-id" in name or "subject-id" in name for name in names
        ),
    }
    return {
        "schema": SCHEMA,
        "status": "POSITIVE_SHARE_U0_COMPATIBLE_DONOR_FIXTURE_MECHANICALLY_IDENTIFIED",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "hidden_assignments": hidden_results,
        "common_target_raw_store": STORE,
        "request": REQUEST,
        "reserve_fraction": reserve,
        "neutral_channel_capacity": neutral_capacity,
        "hidden_low_channel_capacity": hidden_low_capacity,
        "minimum_intact_progress": min_positive,
        "positive_token_candidate": token,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "claim_boundary": (
            "Zero-Simulation mechanical basis only. Proves current positive graph-token candidate ABI can reach the "
            "existing parameterized SHARE conjunction and that private storage capacity can hide a unique E/F/G "
            "responsibility behind aliased pre-mask facts. It does not prove U0 donor candidate supply, learning, "
            "competence, token formation, transfer or composition."
        ),
    }


def validate_basis(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise ValueError("D mechanical basis facts failed")
    if value["source_fact_total"] != 11:
        raise ValueError("D mechanical basis fact count drifted")
    if value["minimum_intact_progress"] <= EPS:
        raise ValueError("D mechanical basis lacks positive margin")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise ValueError("D mechanical basis must be zero-run")


def main() -> None:
    value = build_basis()
    validate_basis(value)
    value["canonical_sha256"] = canonical_sha256(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"facts": f"{value['source_fact_passed']}/{value['source_fact_total']}", "min_progress": value["minimum_intact_progress"], "canonical_sha256": value["canonical_sha256"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
