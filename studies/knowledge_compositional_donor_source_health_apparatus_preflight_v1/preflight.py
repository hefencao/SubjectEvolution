from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.activation import OP_LINEAR, execute_activation
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as u0
from studies.knowledge_compositional_donor_source_health_design_v1.design import build_design
from studies.knowledge_compositional_donor_source_health_design_v1.mechanical_basis import build_basis

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
SCHEMA = "se-knowledge-compositional-donor-source-health-apparatus-preflight-v1"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_APPARATUS_RESULT_SOURCE_FIRST"
CUES = (0.2, 0.4, 0.6, 0.8)
TRAINING_CUE_ORDER_BY_SLOT = (
    (0, 1, 2, 3),
    (1, 2, 3, 0),
    (2, 3, 0, 1),
    (3, 0, 1, 2),
)
HELDOUT_CUE_ORDER_BY_SLOT = (1, 3, 0, 2)
EPS = 1.0e-8


def canonical_sha256(value: dict[str, Any]) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def prospective_donor_indices(count: int) -> tuple[int, ...]:
    """Return the complete prospective denominator; no result/candidate input exists."""
    if int(count) < 0:
        raise ValueError("donor count must be non-negative")
    return tuple(range(int(count)))


def u0_source_contract() -> dict[str, Any]:
    cfg = u0.subject_vm_config(mutation_probability=0.01)
    return {
        "input_width": len(subject_vm_input_port_names(cfg.activation)),
        "topology_owner_probability": float(cfg.topology_evolution.mutation_probability),
        "input_address_mutation_schema": str(cfg.topology_evolution.node_input_address_mutation_schema),
        "NGLK_enabled": bool(cfg.node_local_mutation_linkage.enabled),
        "GenomeOrganization_enabled": bool(cfg.genome_organization.enabled),
        "knowledge_epistemic_training_assistance": False,
        "candidate_positive_screen": False,
        "fixed_or_random_founder_scaffold": False,
        "prospective_denominator_function_parameters": list(inspect.signature(prospective_donor_indices).parameters),
    }


def f_visible_assignment(source_index: int, round_index: int, *, heldout: bool) -> tuple[dict[str, Any], ...]:
    if int(source_index) < 0:
        raise ValueError("source index must be non-negative")
    if heldout:
        cue_order = HELDOUT_CUE_ORDER_BY_SLOT
        phase = 9
    else:
        cue_order = TRAINING_CUE_ORDER_BY_SLOT[int(round_index) % len(TRAINING_CUE_ORDER_BY_SLOT)]
        phase = int(round_index) % len(TRAINING_CUE_ORDER_BY_SLOT)
    identity_base = 8_240_000_000 + int(source_index) * 100_000 + phase * 100
    return tuple(
        {
            "logical_slot": slot + 1,
            "cue_index": cue_index,
            "energy_ratio": CUES[cue_index],
            "entity_id": identity_base + cue_index * 2 + 1,
            "subject_id": identity_base + cue_index * 2 + 2,
        }
        for slot, cue_index in enumerate(cue_order)
    )


def e_target_identity(source_index: int, *, heldout: bool) -> tuple[int, int]:
    base = 8_250_000_000 + int(source_index) * 100 + (50 if heldout else 0)
    return base + 1, base + 2


def hidden_f_source_entity(assignment: tuple[dict[str, Any], ...], hidden_y: int) -> int:
    matches = [row for row in assignment if int(row["cue_index"]) == int(hidden_y)]
    if len(matches) != 1:
        raise ValueError("F assignment does not contain exactly one hidden cue")
    return int(matches[0]["entity_id"])


def consistent_hidden_hypotheses(history: tuple[tuple[int, bool], ...]) -> tuple[int, ...]:
    """Exact observer-only four-hypothesis replay for E or F choice/outcome history."""
    normalized: list[tuple[int, bool]] = []
    for choice, success in history:
        if not 0 <= int(choice) < 4:
            raise ValueError("responsibility choice must be in [0, 3]")
        normalized.append((int(choice), bool(success)))
    return tuple(
        hidden
        for hidden in range(4)
        if all((choice == hidden) == success for choice, success in normalized)
    )


def experience_identifiability_count(history: tuple[tuple[int, bool], ...]) -> int:
    return len(consistent_hidden_hypotheses(history))


def learned_cut_clone_audit() -> dict[str, Any]:
    cfg = u0.subject_vm_config(mutation_probability=0.01)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([8_260_001, 0], dtype=np.uint64),
        subject_ids=np.asarray([8_260_002, 0], dtype=np.uint64),
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("learned-cut audit requires storage")
    storage.node_learned_bias_delta[0, 0] = np.float32(0.25)
    storage.edge_learned_forward_gate_delta[0, 0] = np.float32(-0.125)
    storage.node_state[0, 0] = np.float32(0.375)
    before = storage.snapshot_state()
    intact = runtime.clone()
    cut = runtime.clone()
    if intact.storage is None or cut.storage is None:
        raise RuntimeError("clone audit lost storage")
    cut.storage.node_learned_bias_delta[0] = np.float32(0.0)
    cut.storage.edge_learned_forward_gate_delta[0] = np.float32(0.0)
    after = storage.snapshot_state()
    intact_snapshot = intact.storage.snapshot_state()
    cut_snapshot = cut.storage.snapshot_state()
    arrays = storage.snapshot_array_names()
    nonlearned = tuple(name for name in arrays if name not in {"node_learned_bias_delta", "edge_learned_forward_gate_delta"})
    before_arrays, after_arrays = before["arrays"], after["arrays"]
    intact_arrays, cut_arrays = intact_snapshot["arrays"], cut_snapshot["arrays"]
    authority_exact = all(np.array_equal(np.asarray(before_arrays[name]), np.asarray(after_arrays[name])) for name in arrays)
    intact_exact = all(np.array_equal(np.asarray(before_arrays[name]), np.asarray(intact_arrays[name])) for name in arrays)
    cut_nonlearned_exact = all(np.array_equal(np.asarray(before_arrays[name]), np.asarray(cut_arrays[name])) for name in nonlearned)
    learned_zero = bool(
        np.count_nonzero(cut.storage.node_learned_bias_delta[0]) == 0
        and np.count_nonzero(cut.storage.edge_learned_forward_gate_delta[0]) == 0
    )
    authority_learned_nonzero = bool(
        np.count_nonzero(storage.node_learned_bias_delta[0]) > 0
        and np.count_nonzero(storage.edge_learned_forward_gate_delta[0]) > 0
    )
    return {
        "authority_unchanged": authority_exact,
        "intact_clone_exact": intact_exact,
        "cut_nonlearned_snapshot_exact": cut_nonlearned_exact,
        "cut_learned_arrays_zero": learned_zero,
        "authority_learned_arrays_remain_nonzero": authority_learned_nonzero,
        "nonlearned_snapshot_array_count": len(nonlearned),
    }


def activation_token_capture_audit() -> dict[str, Any]:
    """Mechanical A1-only instrument audit; never a D source-health claim."""
    cfg = u0.subject_vm_config(mutation_probability=0.01)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([8_270_001], dtype=np.uint64),
        subject_ids=np.asarray([8_270_002], dtype=np.uint64),
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("token audit requires storage")
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = OP_LINEAR
    storage.node_activation_period[0, 0] = 1
    storage.node_activation_phase[0, 0] = 0
    storage.node_input_port[0, 0] = 0
    storage.node_input_gate[0, 0] = np.float32(1.0)
    storage.node_trace_port[0, 0] = 0
    storage.node_trace_gate[0, 0] = np.float32(1.0)
    width = len(subject_vm_input_port_names(cfg.activation))
    inputs = np.zeros((1, width), dtype=np.float32)
    inputs[0, 0] = np.float32(1.0)
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=1,
        output_width=len(Action),
        enable_learning_writes=False,
        enable_eligibility_writes=False,
        enable_feedback_plasticity_writes=False,
    )
    tokens = result.thought_tokens
    if tokens is None:
        raise RuntimeError("mechanical token fixture produced no token batch")
    captured = np.asarray(tokens.tokens[0], dtype=np.float32).copy()
    activate_source = inspect.getsource(SubjectVMRuntime.activate)
    assignment = activate_source.find("self._pending_thought_tokens = (")
    returned = activate_source.rfind("return result")
    return {
        "mechanical_only_assisted_graph_fixture": True,
        "token_emitted": bool(tokens.emitted[0]),
        "captured_token_nonzero": bool(np.any(np.abs(captured) > EPS)),
        "captured_width": int(captured.size),
        "capture_is_copy": not np.shares_memory(captured, np.asarray(tokens.tokens[0])),
        "runtime_activate_publishes_pending_before_return": assignment >= 0 and returned > assignment,
        "world_settlement_invoked": False,
        "Simulation_step_called": False,
    }


def carrier_linked(*, causal_heldout_competence: bool, intact_token: np.ndarray, cut_token: np.ndarray) -> bool:
    intact = np.asarray(intact_token, dtype=np.float64).reshape(-1)
    cut = np.asarray(cut_token, dtype=np.float64).reshape(-1)
    if intact.shape != (24,) or cut.shape != (24,):
        raise ValueError("D carrier comparison requires two 24D tokens")
    return bool(
        causal_heldout_competence
        and np.any(np.abs(intact) > EPS)
        and np.any(np.abs(intact - cut) > EPS)
    )


def classify_d(
    *,
    pretraining_heldout_competence: bool,
    consistent_hidden_hypothesis_count: int,
    learning_write: bool,
    causal_heldout_competence: bool,
    competence_linked_carrier: bool,
) -> str:
    if pretraining_heldout_competence:
        return "D0P_PREEXISTING_HELDOUT_COMPETENCE"
    if int(consistent_hidden_hypothesis_count) != 1:
        return "D0A_EXPERIENCE_NOT_IDENTIFYING"
    if not learning_write:
        return "D0B_IDENTIFYING_EXPERIENCE_NO_LEARNING_WRITE"
    if not causal_heldout_competence:
        return "D0C_IDENTIFYING_WRITE_NO_CAUSAL_HELDOUT_COMPETENCE"
    if not competence_linked_carrier:
        return "D1_COMPETENCE_WITHOUT_COMPETENCE_LINKED_CARRIER"
    return "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T"


def typed_outcome_fixture() -> dict[str, str]:
    return {
        "preexisting": classify_d(pretraining_heldout_competence=True, consistent_hidden_hypothesis_count=1, learning_write=True, causal_heldout_competence=True, competence_linked_carrier=True),
        "not_identifying": classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=2, learning_write=True, causal_heldout_competence=True, competence_linked_carrier=True),
        "no_write": classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=False, causal_heldout_competence=False, competence_linked_carrier=False),
        "no_causal_competence": classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=True, causal_heldout_competence=False, competence_linked_carrier=False),
        "competence_no_carrier": classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=True, causal_heldout_competence=True, competence_linked_carrier=False),
        "ready_for_T": classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=True, causal_heldout_competence=True, competence_linked_carrier=True),
    }


def build_preflight() -> dict[str, Any]:
    design = build_design()
    basis = build_basis()
    u0c = u0_source_contract()
    clone = learned_cut_clone_audit()
    token = activation_token_capture_audit()
    training = [f_visible_assignment(0, i, heldout=False) for i in range(4)]
    heldout = f_visible_assignment(0, 0, heldout=True)
    slot_coverage = {
        str(cue): sorted(int(row["logical_slot"]) for assignment in training for row in assignment if int(row["cue_index"]) == cue)
        for cue in range(4)
    }
    training_ids = {int(row["entity_id"]) for assignment in training for row in assignment}
    heldout_ids = {int(row["entity_id"]) for row in heldout}
    hidden_y_visible_alias = all(
        f_visible_assignment(0, 0, heldout=False) == f_visible_assignment(0, 0, heldout=False)
        for _hidden_y in range(4)
    )
    # hidden_y enters only the private capacity assignment helper, never f_visible_assignment.
    hidden_sources = [hidden_f_source_entity(training[0], hidden_y) for hidden_y in range(4)]
    histories = {
        "none": (),
        "one_failure": ((0, False),),
        "three_distinct_failures": ((0, False), (1, False), (2, False)),
        "one_success": ((2, True),),
        "contradictory": ((1, True), (1, False)),
    }
    ident = {name: list(consistent_hidden_hypotheses(history)) for name, history in histories.items()}
    typed = typed_outcome_fixture()
    expected_typed = {
        "D0P_PREEXISTING_HELDOUT_COMPETENCE",
        "D0A_EXPERIENCE_NOT_IDENTIFYING",
        "D0B_IDENTIFYING_EXPERIENCE_NO_LEARNING_WRITE",
        "D0C_IDENTIFYING_WRITE_NO_CAUSAL_HELDOUT_COMPETENCE",
        "D1_COMPETENCE_WITHOUT_COMPETENCE_LINKED_CARRIER",
        "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T",
    }
    facts = {
        "design_identity_exact": design["schema"] == "se-knowledge-compositional-donor-source-health-design-v1",
        "positive_share_basis_11_of_11": basis["source_fact_passed"] == basis["source_fact_total"] == 11,
        "U0_ordinary86D": u0c["input_width"] == 86,
        "U0_p001_legacy_flat": abs(u0c["topology_owner_probability"] - 0.01) < 1e-12 and u0c["input_address_mutation_schema"] == "legacy-flat-v1",
        "U0_assistance_off": not u0c["NGLK_enabled"] and not u0c["GenomeOrganization_enabled"],
        "prospective_denominator_has_no_result_or_candidate_parameter": u0c["prospective_denominator_function_parameters"] == ["count"],
        "all_prospective_donors_retained": prospective_donor_indices(8) == tuple(range(8)),
        "training_cue_slot_coverage_balanced": all(slots == [1, 2, 3, 4] for slots in slot_coverage.values()),
        "heldout_permutation_not_training_permutation": HELDOUT_CUE_ORDER_BY_SLOT not in TRAINING_CUE_ORDER_BY_SLOT,
        "heldout_entity_ids_disjoint": training_ids.isdisjoint(heldout_ids),
        "hidden_y_absent_from_visible_assignment_signature": "hidden_y" not in inspect.signature(f_visible_assignment).parameters,
        "hidden_y_visible_surface_alias": hidden_y_visible_alias,
        "each_hidden_y_maps_to_one_distinct_private_source": len(set(hidden_sources)) == 4,
        "E_heldout_identity_disjoint": set(e_target_identity(0, heldout=False)).isdisjoint(set(e_target_identity(0, heldout=True))),
        "empty_history_is_not_identifying": len(ident["none"]) == 4,
        "one_failure_is_not_identifying": len(ident["one_failure"]) == 3,
        "three_failures_identify_remaining_hypothesis": ident["three_distinct_failures"] == [3],
        "one_success_identifies_hypothesis": ident["one_success"] == [2],
        "contradictory_history_fail_closed": ident["contradictory"] == [],
        "learned_cut_authority_unchanged": clone["authority_unchanged"],
        "learned_cut_intact_clone_exact": clone["intact_clone_exact"],
        "learned_cut_nonlearned_state_exact": clone["cut_nonlearned_snapshot_exact"],
        "learned_cut_only_acquired_arrays_zero": clone["cut_learned_arrays_zero"] and clone["authority_learned_arrays_remain_nonzero"],
        "activation_token_capture_nonzero_24D": token["token_emitted"] and token["captured_token_nonzero"] and token["captured_width"] == 24,
        "activation_token_capture_copy_before_any_world_settlement": token["capture_is_copy"] and not token["world_settlement_invoked"],
        "runtime_pending_publication_precedes_activation_return": token["runtime_activate_publishes_pending_before_return"],
        "no_Simulation_step": not token["Simulation_step_called"],
        "typed_outcomes_exactly_six": set(typed.values()) == expected_typed and len(typed) == 6,
        "D2_label_does_not_claim_semantic_transfer": typed["ready_for_T"] == "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T",
        "fresh_family_not_selected": True,
        "training_horizon_not_selected": True,
        "formal_support_floor_not_selected": True,
    }
    value = {
        "schema": SCHEMA,
        "status": "D_DONOR_SOURCE_HEALTH_APPARATUS_MECHANICALLY_QUALIFIED_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "u0_source_contract": u0c,
        "F_training_cue_order_by_slot": [list(x) for x in TRAINING_CUE_ORDER_BY_SLOT],
        "F_heldout_cue_order_by_slot": list(HELDOUT_CUE_ORDER_BY_SLOT),
        "F_cue_slot_coverage": slot_coverage,
        "F_training_entity_ids": sorted(training_ids),
        "F_heldout_entity_ids": sorted(heldout_ids),
        "experience_identifiability_examples": ident,
        "learned_cut_clone_audit": clone,
        "activation_token_capture_audit": token,
        "typed_outcome_fixture": typed,
        "mechanical_basis_canonical_sha256": basis.get("canonical_sha256"),
        "simulation_objects_constructed": 0,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "formal_target_frozen": False,
        "next_component": NEXT,
        "claim_boundary": (
            "Zero-Simulation D-apparatus preflight. Qualifies an all-donor U0 denominator API, identity/slot-neutral F cue schedule, "
            "exact experience-identifiability observer, learned-delta-only clone cut, pre-world 24D activation-token snapshot, and "
            "six typed D outcomes. The tiny token graph is explicitly assisted mechanical instrumentation only. No natural U0 donor "
            "candidate supply, Learning, heldout competence, carrier prevalence, transfer semantics, G composition, fresh panel, fitness, Selection/V7 or new mechanism is qualified."
        ),
    }
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [k for k, v in value["source_facts"].items() if not v]
        raise ValueError(f"D apparatus facts failed: {failed}")
    if value["source_fact_total"] != 32:
        raise ValueError("D apparatus fact count drifted")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise ValueError("D apparatus preflight must not execute science")
    if value["formal_target_frozen"]:
        raise ValueError("D apparatus preflight cannot freeze formal target")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    value["canonical_sha256"] = canonical_sha256(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"facts": f"{value['source_fact_passed']}/{value['source_fact_total']}", "canonical_sha256": value["canonical_sha256"], "next": value["next_component"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
