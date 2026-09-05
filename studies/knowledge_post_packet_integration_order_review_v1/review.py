"""Source-first post-packet integration-order review."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
import hashlib
import json
from pathlib import Path

from se.subject_vm.config import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    validate_subject_vm_config,
)
from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.subject_vm.ports import subject_vm_input_port_names, subject_vm_input_port_width
from se.subject_vm.profiles import unified_subject_vm_capability_config

SCHEMA = "se-knowledge-post-packet-integration-order-review-v1"
CLASSIFICATION = (
    "PACKET_SUBSTRATE_ACCEPTED_86D_POST_PACKET_COMPOSITION_PREFLIGHT_FIRST_"
    "THEN_FACT_ONLY_MIGRATION_THEN_EPISTEMIC_HERITABLE_ADDRESSABILITY_"
    "THEN_IMMEDIATE_CAUSAL_QUALIFICATION_AND_RESERVOIR_READBACK_"
    "KNOWLEDGE_OFF_GENETIC_BASELINE_PARALLEL_AFTER_86D"
)
NEXT = "PREFLIGHT_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_COMPOSITION"


def _root() -> Path:
    return Path(__file__).resolve().parents[2]


def _read(path: str) -> str:
    return (_root() / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((_root() / path).read_bytes()).hexdigest()


def _activation_variants():
    base = unified_subject_vm_capability_config()
    epi = SubjectVMEpistemicIngressConfig(
        schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
        enabled=True,
    )
    act462 = base.activation
    act86 = replace(
        act462,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    )
    act462_epi = replace(act462, epistemic_ingress=epi)
    act86_epi = replace(act86, epistemic_ingress=epi)
    for activation in (act86, act462_epi, act86_epi):
        validate_subject_vm_config(replace(base, activation=activation))
    return act462, act86, act462_epi, act86_epi


def _descriptor_geometry(activation) -> dict[str, object]:
    descriptors = subject_vm_input_port_descriptors(activation)
    root_coordinate_counts = Counter(item.path[0] for item in descriptors)
    root_children: dict[str, set[str]] = {}
    for item in descriptors:
        root_children.setdefault(item.path[0], set()).add(
            item.path[1] if len(item.path) > 1 else "<leaf>"
        )
    return {
        "width": subject_vm_input_port_width(activation),
        "root_coordinate_counts": dict(sorted(root_coordinate_counts.items())),
        "root_child_counts": {
            key: len(value) for key, value in sorted(root_children.items())
        },
    }


def _descriptor_error(activation) -> str | None:
    try:
        subject_vm_input_port_descriptors(activation)
    except ValueError as exc:
        return str(exc)
    return None


def _has_epistemic_payload_readback_call() -> bool:
    marker = "epistemic_payload_store.payload("
    for path in (_root() / "src" / "se").rglob("*.py"):
        if marker in path.read_text(encoding="utf-8"):
            return True
    return False


def build_review() -> dict[str, object]:
    act462, act86, act462_epi, act86_epi = _activation_variants()
    geometry462 = _descriptor_geometry(act462)
    geometry86 = _descriptor_geometry(act86)
    err462_epi = _descriptor_error(act462_epi)
    err86_epi = _descriptor_error(act86_epi)

    lifecycle = _read("src/se/subject_vm/lifecycle.py")
    address = _read("src/se/subject_vm/input_address_mutation.py")
    epistemic = _read("src/se/knowledge/epistemic.py")
    activation = _read("src/se/runtime/subject_vm_activation.py")
    v605 = _read(
        "docs/迭代/v0.605_unified_information_boundary_migration_and_independent_evolution_baseline_source-first审查.md"
    )
    v606 = _read("docs/迭代/v0.606_fact_only_item_source_addressed_recall_migration机械预检.md")
    v615 = _read("docs/迭代/v0.615_knowledge_thought_token_packet_storage_epistemic_ingress_source-first设计.md")
    v618 = _read("docs/迭代/v0.618_thought_token_packet_epistemic_substrate工程实现.md")
    manifest = json.loads(_read("state/governance_manifest.json"))
    paused = {
        item["id"]: item
        for item in manifest.get("experiment_tree_navigation", {}).get("paused_nodes", [])
    }

    source_facts = {
        "packet_shared_substrate_is_full_accepted": (
            "DEFAULT_OFF SHARED SUBSTRATE FULL VALIDATED AND ACCEPTED" in v618
            and "63/63 batches" in v618
        ),
        "current_unified_base_is_462": geometry462["width"] == 462,
        "existing_fact_only_candidate_is_86_and_config_valid": geometry86["width"] == 86,
        "epistemic_suffix_is_25_coordinates_on_both_bases": (
            subject_vm_input_port_width(act462_epi) == 487
            and subject_vm_input_port_width(act86_epi) == 111
            and len(subject_vm_input_port_names(act462_epi)) - len(subject_vm_input_port_names(act462)) == 25
            and len(subject_vm_input_port_names(act86_epi)) - len(subject_vm_input_port_names(act86)) == 25
        ),
        "462_and_86_keep_same_factorized_root_families": (
            geometry462["root_child_counts"] == geometry86["root_child_counts"]
            and set(geometry462["root_child_counts"])
            == {"base", "entity-reference", "objective-item", "relation-reference"}
        ),
        "epistemic_ports_are_not_classified_by_factorized_descriptor": (
            err462_epi == "unclassified SubjectVM input port: epistemic-packet-present"
            and err86_epi == "unclassified SubjectVM input port: epistemic-packet-present"
            and "if not name.startswith(\"objective-item-\")" in address
        ),
        "operations_mutation_uses_factorized_descriptor": (
            "SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA" in lifecycle
            and "port = sample_schema_factorized_input_port(" in lifecycle
            and "stream_base=700" in lifecycle
        ),
        "packet_ingress_is_separate_suffix_after_fact_builder": (
            "inputs = build_objective_input_ports(" in activation
            and "if subject_vm_epistemic_ingress_enabled(activation_config):" in activation
            and "inputs = np.concatenate(" in activation
        ),
        "epistemic_storage_persists_more_than_immediate_ingress": (
            "copy_id = self.arena.append(" in epistemic
            and "store.record_copy(" in epistemic
            and "if world_row not in immediate_seen:" in epistemic
            and "self.epistemic_ingress = EpistemicIngressBatch(" in epistemic
        ),
        "stored_epistemic_copy_has_no_current_payload_readback_call": (
            not _has_epistemic_payload_readback_call()
        ),
        "slice_b_long_term_reservoir_was_explicitly_deferred": (
            "Slice B" in v615
            and "held copy 的 long-term content-addressed recall" in v615
            and "长期reservoir如何被主体查询" in v615
        ),
        "pre_packet_86d_mechanics_were_already_qualified": (
            "86D FACT-ONLY EXACT" in v606
            and "ITEM→SOURCE THOUGHTEVENT STRICT-PRIOR EXACT RECALL PASS" in v606
            and "SHARE ARGUMENT 3&4 WORLD ROUND-TRIP PASS" in v606
        ),
        "knowledge_off_baseline_is_not_blocked_by_knowledge_on": (
            "knowledge OFF：仍应能产生非中性的长期遗传响应" in v605
            and "knowledge 是加速/横向复用轴，不是 baseline genetic selection existence 的必要条件" in v605
        ),
        "old_86d_work_is_still_hard_paused_for_post_packet_review": (
            paused.get("IMPLEMENT_SUBJECT_VM_FACT_ONLY_ITEM_SOURCE_ADDRESSED_RECALL_MIGRATION", {}).get(
                "status"
            )
            == "SUPERSEDED_BY_POST_PACKET_REIMPLEMENTATION_PATH_DO_NOT_RESUME_DIRTY_WIP"
            and paused.get("IMPLEMENT_SUBJECT_VM_FACT_ONLY_ITEM_SOURCE_ADDRESSED_RECALL_MIGRATION", {}).get(
                "resume_gate"
            )
            == "NEVER_RESUME_DIRTY_WIP_USE_POST_PACKET_REIMPLEMENTATION_PATH"
            and "IMPLEMENT_SUBJECT_VM_FACT_ONLY_ITEM_SOURCE_ADDRESSED_RECALL_MIGRATION"
            in manifest.get("hard_blocks", [])
        ),
    }

    return {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "source_facts": source_facts,
        "source_fact_passed": sum(bool(value) for value in source_facts.values()),
        "source_fact_total": len(source_facts),
        "input_geometry": {
            "current_462": geometry462,
            "fact_only_86": geometry86,
            "current_plus_epistemic_width": subject_vm_input_port_width(act462_epi),
            "fact_only_plus_epistemic_width": subject_vm_input_port_width(act86_epi),
            "current_plus_epistemic_descriptor_error": err462_epi,
            "fact_only_plus_epistemic_descriptor_error": err86_epi,
            "interpretation": (
                "86D removes coordinate-heavy derived joins without changing the four top-level "
                "factorized families; epistemic addressability is therefore orthogonal but should "
                "be designed against the stable post-migration ABI."
            ),
        },
        "dependency_decision": {
            "common_precondition": [
                "reconstruct the qualified 86D fact/item-source/5-argument candidate from canonical 0.285.0 main in a study-local post-packet composition preflight",
                "prove default-off packet identity and active 111D fact+epistemic composition without merging the old dirty WIP",
                "only then implement the 86D migration as a fresh shared epoch with bounded FULL",
            ],
            "knowledge_off_lane_after_86d": [
                "source-first long-horizon genetic selection trend baseline",
                "knowledge remains OFF for this baseline; it is not blocked on reservoir work",
            ],
            "knowledge_on_lane_after_86d": [
                "design and mechanically preflight epistemic as a role-neutral heritable input-address family",
                "shared implementation/acceptance of epistemic addressability",
                "small immediate packet causal qualification with transport/content/ingress cuts",
                "design and qualify stored-copy content-addressed reservoir readback into the same 25D ingress",
                "integrated Knowledge-ON evolution and OFF/ON acceleration/reuse comparison",
            ],
            "do_not_do_next": [
                "do not resume or merge the old dirty 86D branch wholesale",
                "do not spend fresh Knowledge-ON ecological budget while packet input is not heritably addressable",
                "do not implement epistemic descriptor geometry on the temporary 462D production ABI first",
                "do not treat persistent payload storage as an already queryable long-term reservoir",
            ],
            "epistemic_descriptor_future_constraint": (
                "Prefer one independent top-level epistemic family so its family-level proposal mass "
                "does not depend on 462D versus 86D coordinate count; separately preflight the "
                "presence-versus-token internal sibling geometry instead of assigning semantic weights."
            ),
        },
        "next_p0": NEXT,
        "source_sha256": {
            path: _sha(path)
            for path in (
                "src/se/subject_vm/profiles.py",
                "src/se/subject_vm/ports.py",
                "src/se/subject_vm/input_address_mutation.py",
                "src/se/subject_vm/lifecycle.py",
                "src/se/runtime/subject_vm_activation.py",
                "src/se/knowledge/epistemic.py",
                "src/se/knowledge/epistemic_storage.py",
                "docs/迭代/v0.605_unified_information_boundary_migration_and_independent_evolution_baseline_source-first审查.md",
                "docs/迭代/v0.606_fact_only_item_source_addressed_recall_migration机械预检.md",
                "docs/迭代/v0.615_knowledge_thought_token_packet_storage_epistemic_ingress_source-first设计.md",
                "docs/迭代/v0.618_thought_token_packet_epistemic_substrate工程实现.md",
            )
        },
    }


def main() -> None:
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
