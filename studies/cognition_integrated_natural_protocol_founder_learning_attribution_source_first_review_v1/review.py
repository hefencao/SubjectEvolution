from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subjects.graph import CandidateSubjectGraph
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1.instrument import row_profile

HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"

V951 = Path("studies/cognition_hereditary_protocol_learning_joint_depth_accumulation_v1/result.json")
V951_SHA = "a46b7460fea5c5ec9693d78dc160e8a15a3d95a7faee3f7ddac06cb1daf5e8c6"
V953 = Path("studies/cognition_natural_protocol_carrier_native_learning_write_preflight_v1/preflight.json")
V953_SHA = "b74a054ffe1e31f4baf32da092692f8c87f8192b87beb8a09c2c8bc0a9759a5d"
V954 = Path("studies/cognition_natural_protocol_carrier_learned_only_trace_readback_v1/preflight.json")
V954_SHA = "f56a74bd107b3d824bc8f1d75dc6e4ea45a93973f25a9e57a83bde4089602b5a"
V957 = Path("studies/cognition_integrated_natural_protocol_learned_carrier_supply_panel_v1/result.json")
V957_SHA = "ba824b798c1917443a6ad2fe0c0cac55006b56a18456f21b51803c6cfcef4ec8"
V943 = Path("studies/cognition_packet_sender_receiver_hereditary_protocol_alignment_audit_v1/result.json")
V943_SHA = "f0b2c41a572aa8bbe59ce92b7dfbec8fb171a037a9b58af34538d07e49c401e5"

SOURCE_SEED = 996125
SOURCE_ENTITY_ID = 1
SOURCE_SUBJECT_ID = CandidateSubjectGraph._FIRST_SUBJECT_ID
SOURCE_GENERATION = 0
NEXT = "REVIEW_GENERIC_SUBJECT_VM_INTEGRATED_PROTOCOL_LEARNING_JOINT_SUPPLY_SCALE_SOURCE_FIRST"


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text())
    body = dict(value)
    got = body.pop("canonical_sha256")
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"artifact drift: {path}")
    return value


def _source_runtime() -> SubjectVMRuntime:
    cfg = integrated.build_config(SOURCE_SEED, founder_on=True).subject_vm
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([SOURCE_ENTITY_ID], dtype=np.uint64),
        subject_ids=np.asarray([SOURCE_SUBJECT_ID], dtype=np.uint64),
        run_seed=SOURCE_SEED,
    )


def build_review() -> dict[str, Any]:
    v951 = _load(V951, V951_SHA)
    v953 = _load(V953, V953_SHA)
    v954 = _load(V954, V954_SHA)
    v957 = _load(V957, V957_SHA)
    v943 = _load(V943, V943_SHA)

    runtime = _source_runtime()
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("fixed source requires SubjectVM storage")
    profile = row_profile(storage, 0)
    protocol_nodes = np.flatnonzero(
        storage.node_expressed[0]
        & (storage.node_input_port[0] >= 87)
        & (storage.node_input_port[0] <= 110)
        & (storage.node_input_gate[0] != 0.0)
        & (storage.node_trace_port[0] >= 0)
        & (storage.node_trace_port[0] < 24)
        & (storage.node_trace_gate[0] != 0.0)
        & ((storage.node_input_port[0] - 87) == storage.node_trace_port[0])
    )
    if protocol_nodes.size != 1:
        raise RuntimeError(f"expected one source protocol node, got {protocol_nodes.tolist()}")
    node = int(protocol_nodes[0])
    coordinate = int(storage.node_trace_port[0, node])
    locality = {
        "node": node,
        "coordinate": coordinate,
        "input_port": int(storage.node_input_port[0, node]),
        "input_gate": float(storage.node_input_gate[0, node]),
        "trace_port": int(storage.node_trace_port[0, node]),
        "trace_gate": float(storage.node_trace_gate[0, node]),
        "feedback_port": int(storage.node_feedback_port[0, node]),
        "feedback_gate": float(storage.node_feedback_gate[0, node]),
        "plasticity_flags": int(storage.node_plasticity_flags[0, node]),
        "eligibility_gate": float(storage.node_eligibility_gate[0, node]),
        "modulation_gate": float(storage.node_modulation_gate[0, node]),
    }

    source_world = next(record for record in v957["records"] if int(record["seed"]) == SOURCE_SEED)
    v943_source = next(record for record in v943["per_seed_replay"] if int(record["seed"]) == SOURCE_SEED)
    g6 = next(record for record in v951["generations"] if int(record["generation"]) == 6)
    g8 = next(record for record in v951["generations"] if int(record["generation"]) == 8)

    facts = {
        "v0951_exact": True,
        "v0953_exact": True,
        "v0954_exact": True,
        "v0957_exact": True,
        "v0943_exact": True,
        "v0957_unique_source_fixed": (
            v957["summary"]["stage_unique_entities_summed_across_worlds"]["ACTIVE_PROTOCOL"] == 1
            and v957["summary"]["worlds_with_stage_support"]["ACTIVE_PROTOCOL"] == 1
            and source_world["observer"]["stage_counts"]["ACTIVE_PROTOCOL"] == 241
        ),
        "source_identity_exact": (
            int(storage.owner_entity_id[0]) == SOURCE_ENTITY_ID
            and int(storage.owner_subject_id[0]) == SOURCE_SUBJECT_ID
        ),
        "source_protocol_coord10_same_node": (
            profile["protocol_present"]
            and profile["same_node_protocol_present"]
            and profile["protocol_coordinates"] == [10]
            and node == 6
        ),
        "source_protocol_has_local_eligibility": profile["protocol_local_eligibility"],
        "source_fact_feedback_absent": not profile["fact_feedback"],
        "source_fact_learning_ready_absent": not profile["fact_learning_ready"],
        "source_protocol_learning_joint_absent": not profile["protocol_fact_learning_joint"],
        "v0957_source_pending_all_zero": (
            source_world["observer"]["stage_counts"]["PENDING_FROM_PROTOCOL"] == 241
            and source_world["observer"]["stage_counts"]["PENDING_NONZERO_FROM_PROTOCOL"] == 0
        ),
        "v0957_source_actual_learning_absent": (
            source_world["observer"]["stage_counts"]["ACTIVE_PROTOCOL_AND_ANY_LEARNED"] == 0
            and source_world["observer"]["stage_counts"]["ACTIVE_PROTOCOL_LEARNED_TRACE_CARRIER"] == 0
        ),
        "v0957_world_learning_present_elsewhere": source_world["learned_node_l1"] > 0.0,
        "v0943_source_world_packet_ecology_present": (
            v943_source["packet_senders"] == 28
            and v943_source["first_responses"] == 16
            and v943_source["replay_exact"]
        ),
        "v0951_joint_first_forms_g6": (
            g6["counts"]["protocol_fact_learning_joint"] == 1
            and all(
                record["counts"]["protocol_fact_learning_joint"] == 0
                for record in v951["generations"]
                if int(record["generation"]) < 6
            )
        ),
        "v0951_joint_retained_to_g8": g8["counts"]["protocol_fact_learning_joint"] == 1,
        "v0953_native_writer_positive_on_joint_source": (
            v953["status"]
            == "FIXED_LINEAGE287_G6_PROTOCOL_CARRIER_NATIVE_LEARNING_WRITE_POSITIVE_READBACK_NEXT"
        ),
        "v0954_future_trace_readback_positive": (
            v954["classification"]["learned_state_future_trace_causal"] == "POSITIVE"
        ),
    }

    contracts = {
        "zero_simulation": True,
        "zero_world_steps": True,
        "fixed_v0957_source_only": True,
        "no_source_search": True,
        "source_reconstructed_from_production_founder_owner": True,
        "no_injected_epistemic_input": True,
        "no_injected_feedback": True,
        "no_learning_write_probe": True,
        "actual_exposure_not_claimed_from_static_review": True,
        "fact_feedback_absence_precedes_writer_attribution": True,
        "existing_native_writer_readback_evidence_reused": True,
        "packet_ecology_not_rerun": True,
        "generation6_joint_used_as_scale_context_not_horizon_rescue": True,
        "no_seed_horizon_rate_schema_targeting_change": True,
        "no_nglk_genome_organization_two_parent_rescue": True,
        "no_new_mechanism": True,
        "production_default_unchanged": True,
    }

    decision = {
        "classification": "SOLE_NATURAL_PROTOCOL_SOURCE_LOCAL_ELIGIBILITY_PRESENT_FACT_FEEDBACK_ABSENT_JOINT_SUPPLY_SCALE_REVIEW_NEXT",
        "hard_learning_writer_gap": "NOT_SUPPORTED",
        "hard_protocol_readback_gap": "NOT_SUPPORTED",
        "global_packet_transport_gap": "NOT_SUPPORTED",
        "natural_epistemic_exposure_for_source": "UNRESOLVED_BY_ZERO_SIMULATION_REVIEW",
        "source_static_learning_readiness": "NEGATIVE_FACT_FEEDBACK_ABSENT",
        "next": NEXT,
        "reason": (
            "The sole integrated protocol source is already a real same-node coord10 input/trace protocol with local eligibility, "
            "but it lacks any fact-feedback path and therefore is not a fact-Learning-ready joint. Existing fixed lineage evidence "
            "shows that the unchanged generic heredity can form and retain such a joint by generation6, and v0.953/v0.954 already "
            "show actual native write plus future trace readback once that joint exists. The next useful question is therefore generic "
            "joint-supply/ecological depth and co-location scale, not a source-specific writer, packet, decoder, or tuning repair."
        ),
    }

    out = {
        "schema": "se-integrated-natural-protocol-founder-learning-attribution-source-first-review-v1",
        "status": decision["classification"],
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "source": {
            "seed": SOURCE_SEED,
            "entity_id": SOURCE_ENTITY_ID,
            "subject_id": SOURCE_SUBJECT_ID,
            "generation": SOURCE_GENERATION,
            "v0957_active_protocol_ticks": source_world["observer"]["stage_counts"]["ACTIVE_PROTOCOL"],
            "v0957_pending_protocol_ticks": source_world["observer"]["stage_counts"]["PENDING_FROM_PROTOCOL"],
            "v0957_pending_nonzero_ticks": source_world["observer"]["stage_counts"]["PENDING_NONZERO_FROM_PROTOCOL"],
            "v0957_actual_learned_ticks": source_world["observer"]["stage_counts"]["ACTIVE_PROTOCOL_AND_ANY_LEARNED"],
        },
        "source_profile": profile,
        "protocol_locality": locality,
        "scale_context": {
            "v0957_living_max_generation_range": [2, 4],
            "v0951_first_joint_generation": 6,
            "v0951_generation8_joint": g8["counts"]["protocol_fact_learning_joint"],
            "v0943_seed996125_packet_senders": v943_source["packet_senders"],
            "v0943_seed996125_first_responses": v943_source["first_responses"],
        },
        "decision": decision,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "next_component": NEXT,
        "claim_boundary": (
            "Zero-Simulation fixed-source structural attribution only. It establishes that the sole v0.957 natural protocol founder is "
            "not fact-Learning-ready despite local eligibility, and reuses existing generic joint/write/readback and packet-ecology evidence. "
            "It does not establish whether entity1 received epistemic ingress, does not rerun or expand the world, and does not qualify a "
            "rate/schema/targeting/NGLK/GenomeOrganization/two-parent/environment/default change, Knowledge utility, fitness or Selection."
        ),
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, ok in value["review_contracts"].items() if not ok])


def main() -> None:
    value = build_review()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "source_profile": value["source_profile"],
        "protocol_locality": value["protocol_locality"],
        "scale_context": value["scale_context"],
        "decision": value["decision"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
