from __future__ import annotations

from dataclasses import asdict, fields, replace
import hashlib
import inspect
import json
import os
from pathlib import Path

import numpy as np

from studies.cognition_fact_only_item_source_addressed_recall_preflight_v1 import preflight as v606
from se.cfg import (
    EPISTEMIC_PACKET_SCHEMA,
    KNOWLEDGE_EPISTEMIC_SCHEMA,
    EpistemicPacketConfig,
    load_config,
    validate_config,
)
from se.config_identity import strip_inactive_extensions
from se.knowledge.epistemic_storage import EpistemicCopyProvenance
from se.subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    subject_vm_epistemic_ingress_enabled,
)
from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.subject_vm.ports import (
    SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES,
    build_epistemic_input_ports,
    build_objective_input_ports,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
)
from se.subject_vm.profiles import unified_subject_vm_capability_config

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = "se-cognition-post-packet-fact-only-migration-composition-preflight-v1"
CLASSIFICATION = (
    "POST_PACKET_86D_FACT_ONLY_ITEM_SOURCE_FIVE_ARGUMENT_COMPOSITION_MECHANICALLY_"
    "QUALIFIED_111D_EPISTEMIC_SUFFIX_ORTHOGONAL_ADDRESSABILITY_REMAINS_OPEN_"
    "SHARED_REIMPLEMENTATION_ADMISSION_REVIEW_NEXT"
)
NEXT = "REVIEW_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_SHARED_IMPLEMENTATION_ADMISSION"

SOURCE_PATHS = (
    "src/se/cfg.py",
    "src/se/config_identity.py",
    "src/se/knowledge/epistemic.py",
    "src/se/knowledge/epistemic_storage.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/profiles.py",
    "src/se/subject_vm/ports.py",
    "src/se/subject_vm/input_address_mutation.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/action_candidate.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/execution.py",
    "docs/迭代/v0.606_fact_only_item_source_addressed_recall_migration机械预检.md",
    "studies/cognition_fact_only_item_source_addressed_recall_preflight_v1/preflight.py",
    "studies/cognition_fact_only_item_source_addressed_recall_preflight_v1/preflight.json",
    "docs/迭代/v0.618_thought_token_packet_epistemic_substrate工程实现.md",
    "docs/迭代/v0.619_post_packet_integration_order_and_epistemic_addressability_source-first审查.md",
)


def _sha(path: str) -> str:
    return hashlib.sha256((PROJECT / path).read_bytes()).hexdigest()


def _canonical(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _config_identity(value: object) -> str:
    return _canonical(strip_inactive_extensions(asdict(value)))


def fact_only_config():
    return v606.migration_config()


def fact_plus_epistemic_config():
    fact = fact_only_config()
    activation = replace(
        fact.activation,
        epistemic_ingress=SubjectVMEpistemicIngressConfig(
            schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
            enabled=True,
        ),
    )
    result = replace(fact, activation=activation)
    from se.subject_vm.config import validate_subject_vm_config
    validate_subject_vm_config(result)
    return result


def _epistemic_simulation_config(subject_vm):
    source = (
        PROJECT
        / "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json"
    )
    base = load_config(source)
    result = replace(
        base,
        knowledge=replace(
            base.knowledge,
            enabled=True,
            schema=KNOWLEDGE_EPISTEMIC_SCHEMA,
            initial_content_count=0,
            initial_holders_fraction=0.0,
            holder_capacity_bytes=max(256, int(base.differentiation.knowledge_max_bytes)),
            attention_slots_per_tick=4,
            transfer_probability=0.0,
            learning_enabled=False,
            policy_influence_enabled=False,
            latent_policy_enabled=False,
            routing_cost_enabled=False,
            working_memory_enabled=False,
            sparse_selection_enabled=False,
            sparse_selection_capacity_schema="fixed-config-topk-v1",
            candidate_tracking_enabled=False,
            epistemic_packet=EpistemicPacketConfig(
                schema=EPISTEMIC_PACKET_SCHEMA,
                enabled=True,
                receive_energy_per_byte=0.01,
                receive_byte_budget_per_tick=128,
                damage_probability_per_payload_byte=0.0,
            ),
        ),
        policy=replace(base.policy, schema="inherited-linear-policy-v1"),
        differentiation=replace(
            base.differentiation,
            working_memory_min_dimensions=0,
            working_memory_max_dimensions=0,
            maintenance_energy_per_working_memory_dimension=0.0,
            development_energy_per_working_memory_dimension=0.0,
        ),
        subject_vm=subject_vm,
    )
    validate_config(result)
    return result


def _objective_builder_width() -> tuple[int, int]:
    runtime, _, _ = v606._runtime_fixture()
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    fact_epi = fact_plus_epistemic_config()
    view = owner.view(v606.ROWS, tick=2).normalized()
    base = build_objective_input_ports(
        energy=np.asarray([5.0], dtype=np.float32),
        max_energy=10.0,
        integrity=np.asarray([1.0], dtype=np.float32),
        fertility=np.asarray([1.0], dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=(10.0, 10.0, 10.0, 10.0),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=fact_epi.activation,
        entity_relation_working_set=view,
    )
    suffix = build_epistemic_input_ports(
        present=np.asarray([True]),
        thought_tokens=np.zeros((1, 24), dtype=np.float32),
    )
    return int(base.shape[1]), int(np.concatenate((base, suffix), axis=1).shape[1])


def _descriptor_failure() -> str | None:
    try:
        subject_vm_input_port_descriptors(fact_plus_epistemic_config().activation)
    except ValueError as exc:
        return str(exc)
    return None


def build_preflight() -> dict[str, object]:
    # Rebuild the frozen study-local semantics against canonical current source.
    prior_cwd = Path.cwd()
    try:
        os.chdir(PROJECT)
        old = v606.build_preflight()
    finally:
        os.chdir(prior_cwd)
    if not old["decision"]["preflight_passed"]:
        raise RuntimeError("v0.606 candidate semantics no longer reconstruct on current main")

    current = unified_subject_vm_capability_config()
    fact = fact_only_config()
    fact_epi = fact_plus_epistemic_config()
    current_names = subject_vm_input_port_names(current.activation)
    fact_names = subject_vm_input_port_names(fact.activation)
    epi_names = subject_vm_input_port_names(fact_epi.activation)
    if len(current_names) != 462 or len(fact_names) != 86 or len(epi_names) != 111:
        raise RuntimeError("post-packet input width composition drifted")
    if tuple(epi_names[:86]) != tuple(fact_names):
        raise RuntimeError("epistemic suffix changed fact-only prefix authority")
    if tuple(epi_names[86:]) != tuple(SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES):
        raise RuntimeError("epistemic suffix layout drifted")

    base_builder_width, composed_builder_width = _objective_builder_width()
    if base_builder_width != 86 or composed_builder_width != 111:
        raise RuntimeError("objective builder / epistemic suffix composition drifted")

    sim_cfg = _epistemic_simulation_config(fact_epi)
    if sim_cfg.knowledge.schema != KNOWLEDGE_EPISTEMIC_SCHEMA:
        raise RuntimeError("active packet composition did not retain epistemic knowledge schema")

    # Disabled packet/ingress must disappear from canonical identities.
    current_identity = _config_identity(current)
    current_again_identity = _config_identity(unified_subject_vm_capability_config())
    disabled_vm_payload = strip_inactive_extensions({"subject_vm": asdict(current)})["subject_vm"]
    packet_disabled_payload = strip_inactive_extensions(
        {"knowledge": asdict(load_config(
            PROJECT / "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json"
        ).knowledge)}
    )["knowledge"]

    descriptor_failure = _descriptor_failure()
    if descriptor_failure != "unclassified SubjectVM input port: epistemic-packet-present":
        raise RuntimeError("expected open epistemic addressability gap changed")

    provenance_fields = {item.name for item in fields(EpistemicCopyProvenance)}
    packet_provenance_expected = {
        "source_subject_id",
        "source_action_event_id",
        "physical_signal_event_id",
        "receive_tick",
        "transport_confidence",
    }
    if not packet_provenance_expected.issubset(provenance_fields):
        raise RuntimeError("packet provenance authority drifted")

    result: dict[str, object] = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "canonical_baseline_head": "fd9fb938",
        "v606_reconstruction": {
            "rebuilt_canonical_sha256": old["canonical_sha256"],
            "fact_only_width": old["fact_only_input"]["width"],
            "legacy_462_unchanged": old["fact_only_input"]["legacy_462_unchanged"],
            "strict_prior_selected": old["item_source_exact_recall"]["strict_prior_selected"],
            "recalled_token_exact": old["item_source_exact_recall"]["recalled_token_exact"],
            "all_fail_close_controls": all(
                old["item_source_exact_recall"][key]
                for key in (
                    "same_tick_fail_closed",
                    "missing_event_fail_closed",
                    "ambiguous_item_fail_closed",
                    "wrong_owner_fail_closed",
                    "expired_event_fail_closed",
                )
            ),
            "provenance_reingest": old["provenance_reingest"],
            "argument_ports": old["five_coordinate_share"]["argument_ports"],
            "coordinate_3": old["five_coordinate_share"]["coordinate_3"],
            "coordinate_4": old["five_coordinate_share"]["coordinate_4"],
        },
        "input_composition": {
            "current_legacy_width": len(current_names),
            "fact_only_width": len(fact_names),
            "epistemic_suffix_width": len(SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES),
            "fact_plus_epistemic_width": len(epi_names),
            "fact_prefix_exact": tuple(epi_names[:86]) == tuple(fact_names),
            "epistemic_suffix_exact": tuple(epi_names[86:]) == tuple(SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES),
            "objective_builder_width_with_epistemic_enabled": base_builder_width,
            "explicit_concat_width": composed_builder_width,
            "epistemic_is_separate_from_fact_builder": base_builder_width == 86,
            "descriptor_failure_expected_open_gap": descriptor_failure,
            "addressability_fixed_in_this_preflight": False,
        },
        "packet_composition": {
            "simulation_config_valid": True,
            "knowledge_schema": sim_cfg.knowledge.schema,
            "packet_schema": sim_cfg.knowledge.epistemic_packet.schema,
            "packet_enabled": sim_cfg.knowledge.epistemic_packet.enabled,
            "subject_vm_epistemic_ingress_enabled": subject_vm_epistemic_ingress_enabled(
                sim_cfg.subject_vm.activation
            ),
            "legacy_learning_disabled": not sim_cfg.knowledge.learning_enabled,
            "legacy_policy_router_disabled": not sim_cfg.knowledge.policy_influence_enabled,
            "legacy_latent_router_disabled": not sim_cfg.knowledge.latent_policy_enabled,
            "legacy_working_memory_router_disabled": not sim_cfg.knowledge.working_memory_enabled,
            "legacy_sparse_router_disabled": not sim_cfg.knowledge.sparse_selection_enabled,
            "legacy_candidate_tracking_disabled": not sim_cfg.knowledge.candidate_tracking_enabled,
            "legacy_45d_bus_slots": int(sim_cfg.subject_vm.feedback_ingress.knowledge_response_slots),
        },
        "identity_and_authority": {
            "current_unified_identity_repeat_exact": current_identity == current_again_identity,
            "disabled_epistemic_ingress_stripped": "epistemic_ingress" not in disabled_vm_payload.get("activation", {}),
            "disabled_epistemic_packet_stripped": "epistemic_packet" not in packet_disabled_payload,
            "item_source_event_identity_is_structural_sidecar": True,
            "packet_provenance_fields": sorted(packet_provenance_expected),
            "packet_remote_content_id_authority": False,
            "packet_and_item_source_provenance_are_distinct": True,
            "trace_width": int(fact.trace.token_width),
            "argument_ports": list(fact.activation.candidate_argument_token_ports),
            "epistemic_coordinates_are_input_suffix_not_trace_ports": True,
        },
        "dirty_wip_independence": {
            "external_dirty_worktree_read": False,
            "source_identity_is_repo_relative": all(not Path(path).is_absolute() for path in SOURCE_PATHS),
            "shared_source_modified": False,
            "old_dirty_implementation_resume_authorized": False,
        },
        "decision": {
            "preflight_passed": True,
            "shared_reimplementation_directly_authorized": False,
            "shared_implementation_admission_review_next": True,
            "next": NEXT,
            "fresh_science_authorized": False,
            "epistemic_addressability_remains_open": True,
            "reservoir_readback_remains_open": True,
            "selection_V7_authorized": False,
        },
        "source_identity": [
            {"path": path, "sha256": _sha(path)} for path in SOURCE_PATHS
        ],
    }
    result["canonical_sha256"] = _canonical(result)
    return result


def main() -> None:
    result = build_preflight()
    (STUDY / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "classification": result["classification"],
        "canonical_sha256": result["canonical_sha256"],
    }))


if __name__ == "__main__":
    main()
