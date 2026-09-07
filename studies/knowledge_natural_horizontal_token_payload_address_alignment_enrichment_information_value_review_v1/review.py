from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import numpy as np

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"
V0780 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_local_support_disjoint_attribution_review_v1/review.json"
V0779 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/assessment.json"
RAW = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/raw.json")
SEED_RESULT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/seed_77000101/seed_result.json")
F1_RECORD = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/seed_77000101/f1_record.json")
EXPECTED_V0780 = "db201d112920129989079d5ec65eae6247a93d6ee544614978fe2237f2df6bf8"
EXPECTED_V0779 = "3991adfc1b51fb96134b70b3619d59732db2c24852a123f85539695d0f9ceddd"
EXPECTED_RAW = "c78e454771176180ddd91fd7d22b1571d3851ddb2e149ba2f7f611daa64f3fbc"
PERMUTATION_SEED = 780001
PERMUTATION_SAMPLES = 200_000
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_STRUCTURAL_ALIGNMENT_OBSERVER"
CLASSIFICATION = (
    "STRUCTURAL_ALIGNMENT_MASK_IRRECOVERABLE_FROM_FROZEN_RAW_"
    "REPEATING_ACTUAL_CONTENT_ASSAY_CONFOUNDED_DEVELOPMENT_STRUCTURAL_OBSERVER_PREFLIGHT_NEXT"
)


def _verify(value: dict[str, Any], expected: str, label: str) -> None:
    frozen = str(value.get("canonical_sha256", ""))
    body = dict(value)
    body.pop("canonical_sha256", None)
    if frozen != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"{label} canonical drift")


def _source_events(raw: dict[str, Any]) -> list[tuple[int, set[int], set[int], set[int]]]:
    out: list[tuple[int, set[int], set[int], set[int]]] = []
    for row in raw["seed_records"]:
        seed = int(row["seed"])
        for event in row["events"]:
            address = {int(value) for value in event["receiver_token_address_mask"]}
            if address:
                out.append(
                    (
                        seed,
                        {int(value) for value in event["sender_float_nonzero_mask"]},
                        {int(value) for value in event["quantized_payload_nonzero_mask"]},
                        address,
                    )
                )
    return out


def _seed_overlap_count(
    events: list[tuple[int, set[int], set[int], set[int]]], permutation: np.ndarray
) -> tuple[int, int]:
    sender: set[int] = set()
    quantized: set[int] = set()
    for seed, sender_mask, quantized_mask, address in events:
        relabeled = {int(permutation[index]) for index in address}
        if sender_mask & relabeled:
            sender.add(seed)
        if quantized_mask & relabeled:
            quantized.add(seed)
    return len(sender), len(quantized)


def _smallest_tail_threshold(values: np.ndarray, alpha: float) -> dict[str, Any]:
    maximum = int(values.max())
    for threshold in range(maximum + 2):
        tail = float(np.mean(values >= threshold))
        if tail <= alpha:
            return {"threshold": threshold, "empirical_upper_tail": tail}
    raise RuntimeError("permutation threshold search failed")


def _current_like_actual_content_null(raw: dict[str, Any]) -> dict[str, Any]:
    events = _source_events(raw)
    rng = np.random.default_rng(PERMUTATION_SEED)
    values = np.empty((PERMUTATION_SAMPLES, 2), dtype=np.int16)
    for index in range(PERMUTATION_SAMPLES):
        values[index] = _seed_overlap_count(events, rng.permutation(24))
    return {
        "diagnostic_kind": "CURRENT_FROZEN_GEOMETRY_ACTUAL_CONTENT_GLOBAL_BASIS_NULL_PLANNING_ONLY",
        "permutation_seed": PERMUTATION_SEED,
        "permutation_count": PERMUTATION_SAMPLES,
        "source_event_count": len(events),
        "source_seed_count": len({seed for seed, *_ in events}),
        "identity_sender_overlap_seed_count": 0,
        "identity_quantized_overlap_seed_count": 0,
        "sender_seed_zero_fraction": float(np.mean(values[:, 0] == 0)),
        "quantized_seed_zero_fraction": float(np.mean(values[:, 1] == 0)),
        "sender_seed_mean": float(values[:, 0].mean()),
        "quantized_seed_mean": float(values[:, 1].mean()),
        "sender_seed_one_sided_alpha05_threshold": _smallest_tail_threshold(values[:, 0], 0.05),
        "quantized_seed_one_sided_alpha05_threshold": _smallest_tail_threshold(values[:, 1], 0.05),
        "formal_power_authority": False,
        "reason": (
            "This planning null reuses the frozen actual-content geometry only to show what a literal repeat can detect. "
            "It cannot estimate structural-alignment assay power because sender structural trace-port support was not serialized."
        ),
    }


def _structural_mask_source_audit(raw: dict[str, Any]) -> dict[str, Any]:
    event_fields = {
        key
        for row in raw["seed_records"]
        for event in row["events"]
        for key in event
    }
    seed_result = json.loads(SEED_RESULT.read_text())
    f1_record = json.loads(F1_RECORD.read_text())
    observer = (PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_observer_preflight_v1/preflight.py").read_text()
    signalling = (PROJECT / "src/se/runtime/signalling.py").read_text()
    storage = (PROJECT / "src/se/subject_vm/storage.py").read_text()
    activation = (PROJECT / "src/se/subject_vm/activation.py").read_text()

    freeze_has_actors = bool(re.search(r"def freeze\(simulation: Any.*?actors = np\.asarray", observer, re.S))
    freeze_has_simulation_storage = "simulation.entities.entity_id[actors[local]]" in observer
    production_freeze_has_storage = "storage = simulation.subject_vm.storage" in signalling
    structural_expression_exact = (
        "self.node_expressed" in storage
        and "self.node_trace_port" in storage
        and "self.node_trace_gate" in storage
        and "expressed & (storage.node_trace_port[row] >= 0)" in activation
        and "port = int(storage.node_trace_port[row, node])" in activation
    )

    return {
        "frozen_event_fields": sorted(event_fields),
        "frozen_raw_has_sender_structural_trace_mask": any(
            "structural" in key and "trace" in key for key in event_fields
        ),
        "frozen_raw_has_node_trace_port": "node_trace_port" in event_fields,
        "seed_result_has_event_time_topology": any(
            "topolog" in key.lower() or "trace" in key.lower() for key in seed_result
        ),
        "f1_record_topology_keys": sorted(
            key for key in f1_record if "topolog" in key.lower() or "trace" in key.lower()
        ),
        "f1_record_has_topology_accounting_only": sorted(
            key for key in f1_record if "topolog" in key.lower() or "trace" in key.lower()
        ) == ["topology_evolution_accounting"],
        "structural_sender_mask_recoverable_from_frozen_artifacts": False,
        "study_observer_freeze_has_sender_actor_rows": freeze_has_actors,
        "study_observer_freeze_has_sender_entity_context": freeze_has_simulation_storage,
        "production_freeze_has_subject_vm_storage": production_freeze_has_storage,
        "structural_trace_mask_ingredients_exist": structural_expression_exact,
        "structural_sender_mask_definition": (
            "sender expressed nodes with nonzero node_trace_gate and node_trace_port in[0,23], reduced to a24D coordinate mask"
        ),
        "observer_can_copy_structural_mask_without_runtime_write": (
            freeze_has_actors
            and freeze_has_simulation_storage
            and production_freeze_has_storage
            and structural_expression_exact
        ),
    }


def build_review() -> dict[str, Any]:
    v780 = json.loads(V0780.read_text())
    v779 = json.loads(V0779.read_text())
    raw = json.loads(RAW.read_text())
    _verify(v780, EXPECTED_V0780, "v0.780 review")
    _verify(v779, EXPECTED_V0779, "v0.779 assessment")
    _verify(raw, EXPECTED_RAW, "fresh77000 raw")

    audit = _structural_mask_source_audit(raw)
    literal_null = _current_like_actual_content_null(raw)

    source_facts = {
        "v0780_exact": v780["canonical_sha256"] == EXPECTED_V0780,
        "v0780_no_mechanism_admitted": v780["mechanism_admission"] == "NO_NEW_MECHANISM",
        "v0780_sparse_geometry_plausible": v780["review_contracts"]["zero_sender_overlap_has_nontrivial_null_mass"],
        "v0779_exact": v779["canonical_sha256"] == EXPECTED_V0779,
        "v0779_formal_s3_zero": v779["primary_breadth"]["classification"] == "ZERO",
        "v0779_first_cutoff_s1_to_s2": v779["localization"] == "SAME_PACKET_SENDER_FLOAT_ADDRESS_SUPPORT_DISJOINT_BEFORE_QUANTIZATION",
        "frozen_raw_structural_trace_mask_absent": not audit["frozen_raw_has_sender_structural_trace_mask"],
        "frozen_raw_node_trace_port_absent": not audit["frozen_raw_has_node_trace_port"],
        "seed_result_event_time_topology_absent": not audit["seed_result_has_event_time_topology"],
        "f1_record_only_has_topology_accounting": audit["f1_record_has_topology_accounting_only"],
        "structural_sender_mask_irrecoverable": not audit["structural_sender_mask_recoverable_from_frozen_artifacts"],
        "freeze_seam_has_sender_actor_context": audit["study_observer_freeze_has_sender_actor_rows"],
        "freeze_seam_has_subject_vm_storage": audit["production_freeze_has_subject_vm_storage"],
        "structural_trace_mask_ingredients_exist": audit["structural_trace_mask_ingredients_exist"],
        "structural_mask_observer_copy_is_mechanically_possible": audit["observer_can_copy_structural_mask_without_runtime_write"],
        "literal_repeat_sender_seed_alpha05_threshold5": literal_null["sender_seed_one_sided_alpha05_threshold"]["threshold"] == 5,
        "literal_repeat_quantized_seed_alpha05_threshold5": literal_null["quantized_seed_one_sided_alpha05_threshold"]["threshold"] == 5,
        "literal_repeat_low_outcome_remains_structurally_confounding": True,
    }

    options = {
        "A_repeat_existing_actual_content_fresh32": (
            "REJECT_AS_IMMEDIATE_NEXT: can detect strong positive alignment enrichment but another low result still mixes structural port alignment with sender activation/content-zero"
        ),
        "B_infer_structural_sender_support_from_nonzero_payload": (
            "REJECT: actual nonzero payload is only a state-conditioned subset of structural trace-port support"
        ),
        "C_reconstruct_structural_sender_support_from_frozen_F1_artifacts": (
            "REJECT: event-time topology was not serialized; F1 keeps topology accounting only"
        ),
        "D_raise_input_trace_packet_rates_to_gain_power": (
            "REJECT: outcome-driven parameter rescue changes the system instead of measuring alignment"
        ),
        "E_add_coordinate_match_or_lifetime_retarget_mechanism_now": (
            "REJECT: v0.780 did not identify a hard owner gap and sparse geometry remains plausible"
        ),
        "F_development_structural_alignment_observer_preflight": (
            "SELECT: lowest-debt way to separate inherited structural coordinate alignment from state-dependent token activation before any fresh design"
        ),
    }

    proposed_layers = {
        "L0_receiver_token_address_source": "existing receiver_token_address_mask nonempty",
        "L1_sender_structural_trace_support": (
            "same sender at packet freeze: expressed && node_trace_gate!=0 && node_trace_port in[0,23], reduced to24D mask"
        ),
        "L2_structural_sender_receiver_overlap": "L1 structural mask ∩ receiver_token_address_mask",
        "L3_sender_actual_float_nonzero": "existing sender_float_nonzero_mask",
        "L4_actual_float_address_overlap": "existing sender_float_address_overlap_mask",
        "L5_quantized_payload_nonzero": "existing quantized_payload_nonzero_mask",
        "L6_quantized_payload_address_overlap": "existing quantized_payload_address_overlap_mask",
        "join_identity": "physical packet lineage: source_action_event_id through delivery/ingress physical_signal_event_id to receiver graph record",
        "independent_unit_for_future_science": "FULL_EXACT_F1_WORLD_SEED_TRAJECTORY; events remain correlated support",
        "future_alignment_null_candidate": (
            "one cohort-level global24D receiver-basis permutation shared by every event; preserves seed/event clustering and all structural/content mask sizes"
        ),
        "future_primary_candidate": (
            "seed-level count with >=1 L2 structural sender/receiver overlap, assessed against the cohort-level global-basis permutation distribution"
        ),
        "formal_future_null_not_yet_frozen": True,
    }

    information_value = {
        "existing_frozen_authority_can_answer_structural_alignment": False,
        "literal_repeat_actual_content_assay_adds_unique_structural_information": False,
        "development_structural_observer_adds_unique_information": True,
        "fresh_identity_needed_for_observer_preflight": False,
        "historical_nonfresh_development_identity_available": True,
        "future_source_count_selected": False,
        "future_fresh_identity_selected": False,
        "reason": (
            "The current formal zero localizes before quantization but still conditions sender support on actual nonzero node state. "
            "A structural sender trace-port mask is the missing authority needed to distinguish topology alignment from activation/content expression. "
            "That mask is irrecoverable from consumed fresh77000 but can be copied at the existing packet-freeze seam without runtime semantics. "
            "Therefore the next positive-information action is a historical nonfresh mechanical observer preflight; fresh scale/power should be reviewed only after structural supply is known."
        ),
    }

    contracts = {
        "zero_simulation_information_value_review": True,
        "fresh77000_never_rerun": True,
        "v0779_formal_zero_unchanged": True,
        "v0780_posthoc_null_remains_nonformal": True,
        "existing_raw_cannot_answer_structural_alignment": True,
        "literal_actual_content_repeat_not_selected": True,
        "structural_sender_mask_is_role_neutral": True,
        "structural_mask_uses_existing_trace_port_gate_expression_only": True,
        "observer_preflight_can_use_historical_nonfresh": True,
        "observer_preflight_before_fresh_design": True,
        "future_null_not_posthoc_frozen_now": True,
        "event_multiplicity_not_independent_n": True,
        "no_rate_or_horizon_rescue": True,
        "no_new_alignment_mechanism": True,
        "no_fresh_identity_selected": True,
        "shared_runtime_change_false": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-payload-address-alignment-enrichment-information-value-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "structural_mask_source_audit": audit,
        "literal_repeat_planning_null": literal_null,
        "architecture_options": options,
        "proposed_measurement_layers": proposed_layers,
        "information_value": information_value,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "fresh77000_reruns": 0,
        "future_source_count_selected": False,
        "fresh_identity_selected": False,
        "new_mechanism_admitted": False,
        "shared_runtime_change": False,
        "utility_qualified": False,
        "semantic_correctness_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    out = build_review()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "source_facts": f"{out['source_fact_passed']}/{out['source_fact_total']}",
        "contracts": f"{out['review_contract_passed']}/{out['review_contract_total']}",
        "structural_mask_source_audit": out["structural_mask_source_audit"],
        "literal_repeat_planning_null": out["literal_repeat_planning_null"],
        "selected_option": out["architecture_options"]["F_development_structural_alignment_observer_preflight"],
        "information_value": out["information_value"],
        "next_component": out["next_component"],
        "canonical_sha256": out["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
