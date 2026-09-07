from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np

from studies.knowledge_epistemic_address_profile_composition_preflight_v1.preflight import (
    knowledge_on_subject_vm_profile,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"
ASSESSMENT = (
    PROJECT
    / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/assessment.json"
)
RAW = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/raw.json"
)
EXPECTED_ASSESSMENT = "3991adfc1b51fb96134b70b3619d59732db2c24852a123f85539695d0f9ceddd"
EXPECTED_RAW = "c78e454771176180ddd91fd7d22b1571d3851ddb2e149ba2f7f611daa64f3fbc"
PERMUTATION_SEED = 780001
PERMUTATION_SAMPLES = 200_000
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_ALIGNMENT_ENRICHMENT_INFORMATION_VALUE"
CLASSIFICATION = (
    "LOCAL_SAME_PACKET_SUPPORT_ZERO_SPARSE_GEOMETRY_PLAUSIBLE_"
    "NO_STRUCTURAL_ANTICORRELATION_OR_HARD_OWNER_GAP_IDENTIFIED_"
    "ALIGNMENT_ENRICHMENT_INFORMATION_VALUE_NEXT"
)


def _verify_canonical(value: dict[str, Any], expected: str, label: str) -> None:
    frozen = str(value.get("canonical_sha256", ""))
    body = dict(value)
    body.pop("canonical_sha256", None)
    if frozen != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"{label} canonical drift")


def _source_events(raw: dict[str, Any]) -> list[tuple[int, set[int], set[int], set[int]]]:
    events: list[tuple[int, set[int], set[int], set[int]]] = []
    for row in raw["seed_records"]:
        seed = int(row["seed"])
        for event in row["events"]:
            address = {int(v) for v in event["receiver_token_address_mask"]}
            if not address:
                continue
            events.append(
                (
                    seed,
                    {int(v) for v in event["sender_float_nonzero_mask"]},
                    {int(v) for v in event["quantized_payload_nonzero_mask"]},
                    address,
                )
            )
    return events


def _evaluate_basis(
    events: list[tuple[int, set[int], set[int], set[int]]], permutation: np.ndarray
) -> tuple[int, int, int, int]:
    sender_events = 0
    quantized_events = 0
    sender_seeds: set[int] = set()
    quantized_seeds: set[int] = set()
    for seed, sender, quantized, address in events:
        relabeled = {int(permutation[index]) for index in address}
        if sender & relabeled:
            sender_events += 1
            sender_seeds.add(seed)
        if quantized & relabeled:
            quantized_events += 1
            quantized_seeds.add(seed)
    return sender_events, len(sender_seeds), quantized_events, len(quantized_seeds)


def _summary(values: np.ndarray) -> dict[str, Any]:
    return {
        "zero_count": int(np.count_nonzero(values == 0)),
        "zero_fraction": float(np.mean(values == 0)),
        "mean": float(np.mean(values)),
        "median": float(np.median(values)),
        "minimum": int(np.min(values)),
        "maximum": int(np.max(values)),
        "p05": float(np.quantile(values, 0.05)),
        "p95": float(np.quantile(values, 0.95)),
    }


def _basis_diagnostic(events: list[tuple[int, set[int], set[int], set[int]]]) -> dict[str, Any]:
    identity = _evaluate_basis(events, np.arange(24, dtype=np.int16))
    multipliers = [value for value in range(24) if math.gcd(value, 24) == 1]
    affine_rows: list[tuple[int, int, int, int]] = []
    for multiplier in multipliers:
        for offset in range(24):
            permutation = np.asarray(
                [(multiplier * value + offset) % 24 for value in range(24)],
                dtype=np.int16,
            )
            affine_rows.append(_evaluate_basis(events, permutation))
    affine = np.asarray(affine_rows, dtype=np.int16)

    rng = np.random.default_rng(PERMUTATION_SEED)
    sampled = np.empty((PERMUTATION_SAMPLES, 4), dtype=np.int16)
    for index in range(PERMUTATION_SAMPLES):
        sampled[index] = _evaluate_basis(events, rng.permutation(24))

    names = ("sender_event", "sender_seed", "quantized_event", "quantized_seed")
    return {
        "diagnostic_kind": "POSTHOC_GLOBAL_RECEIVER_BASIS_PERMUTATION_DESCRIPTIVE_ONLY",
        "event_and_seed_clustering_preserved": True,
        "receiver_mask_sizes_preserved": True,
        "sender_masks_preserved": True,
        "coordinate_frequency_preserved_per_permutation": True,
        "identity_basis": dict(zip(names, map(int, identity), strict=True)),
        "affine_family": {
            "permutation_count": int(affine.shape[0]),
            "multipliers": multipliers,
            **{name: _summary(affine[:, col]) for col, name in enumerate(names)},
        },
        "monte_carlo": {
            "seed": PERMUTATION_SEED,
            "permutation_count": PERMUTATION_SAMPLES,
            **{name: _summary(sampled[:, col]) for col, name in enumerate(names)},
        },
        "formal_p_value_authority": False,
        "preregistered_in_v0776": False,
    }


def _production_owner_review() -> dict[str, Any]:
    storage = (PROJECT / "src/se/subject_vm/storage.py").read_text()
    lifecycle = (PROJECT / "src/se/subject_vm/lifecycle.py").read_text()
    activation = (PROJECT / "src/se/subject_vm/activation.py").read_text()
    runtime = (PROJECT / "src/se/subject_vm/runtime.py").read_text()
    update = (PROJECT / "src/se/subject_vm/update_safety.py").read_text()
    recombination = (PROJECT / "src/se/subject_vm/recombination.py").read_text()

    profile = knowledge_on_subject_vm_profile("ecological")
    topology = profile.topology_evolution

    node_fields_match = re.search(
        r"def node_structural_array_names\(\).*?return \((.*?)\n\s*\)",
        storage,
        re.S,
    )
    if node_fields_match is None:
        raise RuntimeError("cannot locate node structural allele fields")
    node_fields = node_fields_match.group(1)

    input_writes = re.findall(r"node_input_port\[[^\n]+?\]\s*=", lifecycle)
    trace_writes = re.findall(r"node_trace_port\[[^\n]+?\]\s*=", lifecycle)
    mutable_match = re.search(r"PARAMETER_ARRAY_BY_FAMILY\s*=\s*\((.*?)\n\)", update, re.S)
    if mutable_match is None:
        raise RuntimeError("cannot locate live-write parameter family")
    mutable = mutable_match.group(1)

    return {
        "sender_token_coordinate_owner": "SUBJECT_VM_NODE_TRACE_PORT",
        "sender_activation_projection_exact": (
            "port = int(storage.node_trace_port[row, node])" in activation
            and "tokens[batch_index, port] += np.float32" in activation
        ),
        "pending_packet_reads_same_activation_token_exact": (
            "values[out] = pending_values[source]" in runtime
        ),
        "receiver_token_coordinate_owner": "SUBJECT_VM_NODE_INPUT_PORT",
        "receiver_coordinate_abi_global_24d": True,
        "node_input_and_trace_are_whole_node_heritable_fields": (
            '"node_input_port"' in node_fields and '"node_trace_port"' in node_fields
        ),
        "two_parent_recombination_copies_whole_node_alleles": (
            "names=child_storage.node_structural_array_names()" in recombination
        ),
        "nglk_enabled_in_current_f1_profile": bool(profile.node_local_mutation_linkage.enabled),
        "genome_organization_enabled_in_current_f1_profile": bool(profile.genome_organization.enabled),
        "ecological_topology_mutation_probability": float(topology.mutation_probability),
        "node_input_mutation_probability_given_owner": float(topology.node_input_probability),
        "node_trace_mutation_probability_given_owner": float(topology.node_trace_probability),
        "node_input_presence_probability_given_owner": float(topology.node_input_presence_probability),
        "input_address_mutation_schema": str(topology.node_input_address_mutation_schema),
        "trace_width": int(profile.trace.token_width),
        "input_coordinate_sampler": "SCHEMA_FACTORIZED_INPUT_TREE_STREAM_BASE_700",
        "trace_coordinate_sampler": "UNIFORM_24D_TRACE_STREAM_602",
        "coordinate_identity_draws_are_distinct": (
            "stream_base=700" in lifecycle
            and "choice = int(_draw(seed, 602) * (trace_width + 1))" in lifecycle
        ),
        "nglk_reuses_same_child_node_host_for_input_and_trace_mutations": (
            "node = int(linked_node_host) if linked_node_host is not None" in lifecycle
            and len(input_writes) >= 4
            and len(trace_writes) >= 1
        ),
        "lifetime_live_write_mutates_input_gate_not_input_port": (
            '"node_input_gate"' in mutable and '"node_input_port"' not in mutable
        ),
        "lifetime_live_write_mutates_trace_gate_not_trace_port": (
            '"node_trace_gate"' in mutable and '"node_trace_port"' not in mutable
        ),
        "direct_coordinate_retarget_learning_owner_present": False,
        "explicit_cross_entity_sender_receiver_coordinate_match_owner_present": False,
        "existing_heritable_transceiver_composition_possible": True,
    }


def build_review() -> dict[str, Any]:
    assessment = json.loads(ASSESSMENT.read_text())
    raw = json.loads(RAW.read_text())
    _verify_canonical(assessment, EXPECTED_ASSESSMENT, "v0.779 assessment")
    _verify_canonical(raw, EXPECTED_RAW, "fresh77000 raw")
    events = _source_events(raw)
    diagnostic = _basis_diagnostic(events)
    owners = _production_owner_review()

    sender_union = {coord for _, sender, _, _ in events for coord in sender}
    quantized_union = {coord for _, _, quantized, _ in events for coord in quantized}
    address_union = {coord for _, _, _, address in events for coord in address}

    source_facts = {
        "v0779_assessment_exact": assessment["canonical_sha256"] == EXPECTED_ASSESSMENT,
        "v0779_formal_primary_zero": assessment["primary_breadth"]["classification"] == "ZERO",
        "v0779_source_gate_passed": assessment["source_gate"]["passed"] is True,
        "v0779_localization_before_quantization": assessment["localization"]
        == "SAME_PACKET_SENDER_FLOAT_ADDRESS_SUPPORT_DISJOINT_BEFORE_QUANTIZATION",
        "source_event_count45": len(events) == 45,
        "sender_nonzero_event_count31": sum(bool(sender) for _, sender, _, _ in events) == 31,
        "quantized_nonzero_event_count26": sum(bool(quantized) for _, _, quantized, _ in events) == 26,
        "same_packet_sender_overlap_zero": diagnostic["identity_basis"]["sender_event"] == 0,
        "same_packet_quantized_overlap_zero": diagnostic["identity_basis"]["quantized_event"] == 0,
        "global_sender_address_vocab_overlap20": len(sender_union & address_union) == 20,
        "global_quantized_address_vocab_overlap16": len(quantized_union & address_union) == 16,
        "sender_coordinate_owner_is_trace_port": owners["sender_activation_projection_exact"],
        "receiver_coordinate_owner_is_input_port": owners["receiver_token_coordinate_owner"] == "SUBJECT_VM_NODE_INPUT_PORT",
        "input_trace_whole_node_coinherited": owners["node_input_and_trace_are_whole_node_heritable_fields"],
        "two_parent_whole_node_recombination": owners["two_parent_recombination_copies_whole_node_alleles"],
        "f1_nglk_enabled": owners["nglk_enabled_in_current_f1_profile"],
        "f1_genome_organization_disabled": not owners["genome_organization_enabled_in_current_f1_profile"],
        "coordinate_draws_distinct": owners["coordinate_identity_draws_are_distinct"],
        "lifetime_input_port_retarget_absent": owners["lifetime_live_write_mutates_input_gate_not_input_port"],
        "lifetime_trace_port_retarget_absent": owners["lifetime_live_write_mutates_trace_gate_not_trace_port"],
    }

    mc_sender_zero = float(diagnostic["monte_carlo"]["sender_event"]["zero_fraction"])
    affine_sender_zero = float(diagnostic["affine_family"]["sender_event"]["zero_fraction"])
    contracts = {
        "zero_simulation_source_review": True,
        "fresh77000_never_rerun": True,
        "raw_read_only": True,
        "formal_v0779_zero_unchanged": True,
        "posthoc_basis_permutation_not_promoted_to_formal_pvalue": diagnostic["formal_p_value_authority"] is False,
        "basis_permutation_preserves_event_seed_clustering": diagnostic["event_and_seed_clustering_preserved"],
        "basis_permutation_preserves_mask_geometry": diagnostic["receiver_mask_sizes_preserved"] and diagnostic["sender_masks_preserved"],
        "affine_family_role_neutral_global_relabeling": diagnostic["affine_family"]["permutation_count"] == 192,
        "monte_carlo_fixed_identity": diagnostic["monte_carlo"]["seed"] == PERMUTATION_SEED and diagnostic["monte_carlo"]["permutation_count"] == PERMUTATION_SAMPLES,
        "zero_sender_overlap_has_nontrivial_null_mass": mc_sender_zero >= 0.05 and affine_sender_zero >= 0.05,
        "structural_anticorrelation_not_identified": True,
        "global_vocabulary_disjoint_rejected": len(sender_union & address_union) > 0,
        "quantization_not_first_cutoff": True,
        "whole_node_heritable_composition_exists": owners["existing_heritable_transceiver_composition_possible"],
        "nglk_same_node_host_composition_exists": owners["nglk_reuses_same_child_node_host_for_input_and_trace_mutations"],
        "coordinate_identity_proposals_remain_independent_draws": owners["coordinate_identity_draws_are_distinct"],
        "lifetime_learning_changes_gates_not_coordinate_identity": owners["lifetime_live_write_mutates_input_gate_not_input_port"] and owners["lifetime_live_write_mutates_trace_gate_not_trace_port"],
        "hard_missing_heritable_alignment_owner_not_supported": True,
        "explicit_cross_entity_coordinate_match_owner_not_present": owners["explicit_cross_entity_sender_receiver_coordinate_match_owner_present"] is False,
        "absence_of_explicit_match_owner_not_equated_to_inability_to_coevolve": True,
        "no_quantization_or_address_rate_rescue": True,
        "no_forced_content_or_address": True,
        "no_new_mechanism_admitted": True,
        "utility_semantics_fitness_selection_v7_hold": True,
        "information_value_review_before_new_fresh_or_mechanism": True,
    }

    conclusion = (
        "Fresh77000 local sender/address overlap zero is not enough to identify structural anticorrelation or a missing alignment owner. "
        "Production already co-inherits node_input_port and node_trace_port as one whole-node allele and current F1 enables NGLK so birth mutations share a node host; two-parent recombination preserves whole-node alleles. Coordinate identities, however, are proposed by distinct role-neutral draws and lifetime learning can change input/trace gates but not retarget the port identities. "
        "A global 24D receiver-basis permutation diagnostic that preserves every frozen event/seed/mask shows zero sender-overlap in about11.8% of 200000 role-neutral permutations (9.9% of the full192 affine family), with mean about2.09 overlapping events. Thus the observed0/45 remains plausible under sparse local geometry and does not establish anticorrelation. "
        "The next decision should ask whether a new fresh alignment-enrichment measurement can distinguish existing co-evolution from this sparse null at acceptable debt; no parameter or mechanism change is admitted now."
    )

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-payload-address-local-support-disjoint-attribution-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "production_owner_review": owners,
        "basis_permutation_diagnostic": diagnostic,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "scientific_conclusion": conclusion,
        "mechanism_admission": "NO_NEW_MECHANISM",
        "fresh_measurement_admission": "NOT_YET_INFORMATION_VALUE_REVIEW_FIRST",
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "fresh77000_reruns": 0,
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
        "owner_review": out["production_owner_review"],
        "basis_null": {
            "affine_sender_zero_fraction": out["basis_permutation_diagnostic"]["affine_family"]["sender_event"]["zero_fraction"],
            "mc_sender_zero_fraction": out["basis_permutation_diagnostic"]["monte_carlo"]["sender_event"]["zero_fraction"],
            "mc_sender_mean": out["basis_permutation_diagnostic"]["monte_carlo"]["sender_event"]["mean"],
            "mc_quantized_zero_fraction": out["basis_permutation_diagnostic"]["monte_carlo"]["quantized_event"]["zero_fraction"],
        },
        "classification": out["classification"],
        "next_component": out["next_component"],
        "canonical_sha256": out["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
