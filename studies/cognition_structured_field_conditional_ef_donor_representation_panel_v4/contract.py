from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
from typing import Any

from se.subject_vm.config import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA,
    SubjectVMFounderInitializationConfig,
    SubjectVMStructuredOperationFieldReadoutConfig,
    validate_subject_vm_config,
)
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1.review import (
    candidate_current_full_support_config,
)
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import (
    compose_v11_u0_config,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
TARGET = HERE / "target.json"
SOURCE_SNAPSHOT = HERE / "source_snapshot.npz"
SOURCE_MANIFEST = HERE / "source_manifest.json"
BODY_BASELINE = HERE / "body_baseline.npz"
BODY_MANIFEST = HERE / "body_baseline_manifest.json"
FRESH_AUDIT = HERE / "fresh_identity_audit.json"
RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "cognition_structured_field_conditional_ef_donor_representation_v4"
)

SOURCE_COUNT = 8
H = 128
WARMUP_STEPS_PER_UNIT = 0
MAX_WORKERS = 16
INITIAL_ENTITIES = 64
MAX_ENTITIES = 64
LOCAL_BODY_SUBJECT_BASE = 1_000_000_000
STORE = 0.29

E_TASK_SEEDS = tuple(range(983_310_001, 983_310_009))
F_TASK_SEEDS = tuple(range(983_320_001, 983_320_009))
E_READOUT_PER_SOURCE = 3
F_READOUT_PER_SOURCE = 12
TRAINING_STEP_BUDGET = 2 * SOURCE_COUNT * H
READOUT_STEP_BUDGET = SOURCE_COUNT * (
    E_READOUT_PER_SOURCE + F_READOUT_PER_SOURCE
)
WARMUP_STEP_BUDGET = 2 * SOURCE_COUNT * WARMUP_STEPS_PER_UNIT
TOTAL_STEP_BUDGET = WARMUP_STEP_BUDGET + TRAINING_STEP_BUDGET + READOUT_STEP_BUDGET

E_LAYOUT = {"donor_row": 0, "training_rows": [2], "heldout_rows": [3]}
F_LAYOUT = {
    "donor_row": 1,
    "training_rows": [4, 5, 6, 7],
    "heldout_rows": [8, 9, 10, 11],
}

F_ROLE_NAMES = (
    "current-low-energy",
    "current-high-energy",
    "previously-observed-retained",
    "provenance-only-retained",
)
F_DESCRIPTOR_NAMES = (
    "present",
    "observed-current",
    "objective-fact-present",
    "energy-ratio",
    "retained-reference",
    "staleness-fraction",
)
# v0.975 tick0 qualification geometry. The formal runner recreates these roles at tick0 through the existing bounded
# working-set owner seams; current low/high energy is allowed to move through
# production metabolism before observation, while role structure/reachability
# remains the apparatus invariant. Stable identity is not a score feature.
F_ROLE_DESCRIPTORS = (
    (1.0, 1.0, 1.0, 0.20000000298023224, 0.0, 0.0),
    (1.0, 1.0, 1.0, 0.800000011920929, 0.0, 0.0),
    (1.0, 0.0, 1.0, 0.5, 1.0, 0.0),
    (1.0, 0.0, 0.0, 0.0, 1.0, 0.0),
)
# role_by_slot. Each identity visits every role across four successive episodes.
F_SLOT_PERMUTATIONS = (
    (0, 1, 2, 3),
    (1, 2, 3, 0),
    (2, 3, 0, 1),
    (3, 0, 1, 2),
)

OUTCOMES = (
    "D0R_HELDOUT_READOUT_NOT_EVALUABLE",
    "D0P_PREEXISTING_HELDOUT_COMPETENCE",
    "D0A_EXPERIENCE_NOT_IDENTIFYING",
    "D0B_IDENTIFYING_EXPERIENCE_NO_LEARNING_WRITE",
    "D0C_IDENTIFYING_WRITE_NO_CAUSAL_HELDOUT_COMPETENCE",
    "D1_COMPETENCE_WITHOUT_COMPETENCE_LINKED_CARRIER",
    "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T",
)

TARGET_SCHEMA = "se-cognition-structured-field-conditional-ef-donor-target-v4"
RAW_UNIT_SCHEMA = "se-cognition-structured-field-conditional-ef-donor-raw-unit-v4"
PANEL_SCHEMA = "se-cognition-structured-field-conditional-ef-donor-raw-panel-v4"
ASSESSMENT_SCHEMA = "se-cognition-structured-field-conditional-ef-donor-assessment-v4"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def local_entity_id(row: int) -> int:
    return int(row) + 1


def local_subject_id(row: int) -> int:
    return LOCAL_BODY_SUBJECT_BASE + 2 * int(row)


def identity_layout(task: str) -> dict[str, Any]:
    layout = E_LAYOUT if task == "E" else F_LAYOUT
    return {
        **layout,
        "donor_entity_id": local_entity_id(layout["donor_row"]),
        "donor_subject_id": local_subject_id(layout["donor_row"]),
        "training_entity_ids": [local_entity_id(row) for row in layout["training_rows"]],
        "training_subject_ids": [local_subject_id(row) for row in layout["training_rows"]],
        "heldout_entity_ids": [local_entity_id(row) for row in layout["heldout_rows"]],
        "heldout_subject_ids": [local_subject_id(row) for row in layout["heldout_rows"]],
    }


def assignment(source_ordinal: int) -> dict[str, int]:
    block, within = divmod(int(source_ordinal), 4)
    return {
        "source_ordinal": int(source_ordinal),
        "E_hidden_X": within,
        "F_hidden_Y": (within + block) % 4,
        "F_fixed_raw_coordinate": (within + 2 * block + 1) % 4,
    }


def f_role_by_slot(episode: int) -> tuple[int, int, int, int]:
    return F_SLOT_PERMUTATIONS[int(episode) % len(F_SLOT_PERMUTATIONS)]


def readout_keys(source_ordinal: int, task: str) -> list[str]:
    seed = E_TASK_SEEDS[source_ordinal] if task == "E" else F_TASK_SEEDS[source_ordinal]
    prefix = f"{seed}:{task}:source{source_ordinal:03d}"
    if task == "E":
        return [
            f"{prefix}:pre",
            f"{prefix}:post:intact",
            f"{prefix}:post:cut",
        ]
    pre = [f"{prefix}:pre:p{p}" for p in range(4)]
    post = [
        f"{prefix}:post:p{p}:{arm}"
        for p in range(4)
        for arm in ("intact", "cut")
    ]
    return pre + post


def task_units() -> list[dict[str, Any]]:
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    result: list[dict[str, Any]] = []
    for source_ordinal in range(SOURCE_COUNT):
        for task, seeds in (("E", E_TASK_SEEDS), ("F", F_TASK_SEEDS)):
            axis = manifest[task]
            result.append(
                {
                    "source_ordinal": source_ordinal,
                    "source_axis": task,
                    "source_generation": int(axis["generation"]),
                    "source_lineage_ordinal": int(
                        axis["selected_lineage_ordinals"][source_ordinal]
                    ),
                    "task": task,
                    "task_seed": int(seeds[source_ordinal]),
                    "body_baseline_ordinal": source_ordinal,
                    "identity_namespace": f"task-seed:{int(seeds[source_ordinal])}",
                    "identity_layout": identity_layout(task),
                    "hidden_assignment": assignment(source_ordinal),
                    "readout_keys": readout_keys(source_ordinal, task),
                }
            )
    return result


def subject_vm_task_config():
    """Current full-support donor profile plus accepted typed-field Learning seam.

    Founder genesis stays OFF: v0.975 source structure is installed byte-exact at
    task entry. The only Learning-source composition change is selecting the
    already-qualified sampled-policy eligibility consumer used by v0.968.
    """
    _, _, base = candidate_current_full_support_config()
    cfg = replace(
        base,
        eligibility=replace(
            base.eligibility,
            policy_decision_schema=(
                SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA
            ),
        ),
        feedback_plasticity=replace(
            base.feedback_plasticity,
            eligibility_source_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA
            ),
        ),
        founder_initialization=SubjectVMFounderInitializationConfig(),
        structured_operation_field_readout=(
            SubjectVMStructuredOperationFieldReadoutConfig(
                schema=SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA,
                enabled=True,
                scalar_clip=1.0,
            )
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def task_config(seed: int, task: str):
    base = compose_v11_u0_config()
    cfg = replace(
        base,
        world=replace(
            base.world,
            initial_entities=INITIAL_ENTITIES,
            max_entities=MAX_ENTITIES,
        ),
        # The assay freezes the neutral 6D reference facts themselves. Sensor
        # corruption is not the estimand and would confound descriptor identity.
        policy=replace(
            base.policy,
            partner_samples=(1 if task == "E" else 2),
        ),
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=0.0,
        ),
        run=replace(
            base.run,
            seed=int(seed),
            ticks=H + 64,
            metrics_period=H + 65,
            checkpoint_period=H + 65,
        ),
        subject_vm=subject_vm_task_config(),
    )
    return cfg


def source_paths() -> tuple[str, ...]:
    base = "studies/cognition_structured_field_conditional_ef_donor_representation_panel_v4"
    return (
        f"{base}/contract.py",
        f"{base}/run_panel.py",
        f"{base}/fresh_episode.py",
        f"{base}/assessor.py",
        f"{base}/preexec.py",
        f"{base}/preexec_full.json",
        f"{base}/preexec_full.py",
        f"{base}/source_snapshot.npz",
        f"{base}/source_manifest.json",
        f"{base}/body_baseline.npz",
        f"{base}/body_baseline_manifest.json",
        f"{base}/fresh_identity_audit.json",
        f"{base}/fresh_identity_audit.py",
        "studies/cognition_structured_field_ef_fresh_transient_learned_delta_readout_preflight_v1/preflight.json",
        "studies/cognition_structured_field_ef_fresh_transient_learned_delta_readout_preflight_v1/preflight.py",
        "studies/cognition_structured_field_donor_source_cue_geometry_preflight_v1/preflight.json",
        "src/se/runtime/subject_vm_activation.py",
        "src/se/subject_vm/structured_operation_field_readout.py",
        "src/se/subject_vm/entity_relation_working_set.py",
        "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/runtime.py",
        "src/se/runtime/share_settlement.py",
        "studies/cognition_structured_field_lifecycle_initialization_review_v1/review.json",
        "studies/cognition_structured_field_ef_heldout_identity_lifecycle_review_v1/review.json",
    )


def build_target() -> dict[str, Any]:
    source_manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    body_manifest = json.loads(BODY_MANIFEST.read_text(encoding="utf-8"))
    fresh = json.loads(FRESH_AUDIT.read_text(encoding="utf-8"))
    units = task_units()
    unsigned: dict[str, Any] = {
        "schema": TARGET_SCHEMA,
        "evidence_class": "SOURCE_CONDITIONED_PREREGISTRATION",
        "question": (
            "Can fixed hidden-blind v0.975 tick0-qualified typed-field donor structures learn "
            "E raw-coordinate responsibility and F four-way identity-independent "
            "lifecycle target-role responsibility over H128, with heldout competence read from a fresh "
            "donor cognition episode, causally dependent on lifetime learned deltas and linked to an ordinary 24D carrier?"
        ),
        "source": {
            "count_per_axis": SOURCE_COUNT,
            "source_conditioned": True,
            "natural_prevalence_claim": False,
            "snapshot_file_sha256": file_sha256(SOURCE_SNAPSHOT),
            "snapshot_semantic_sha256": source_manifest["semantic_sha256"],
            "source_manifest_canonical_sha256": source_manifest["canonical_sha256"],
            "E": source_manifest["E"],
            "F": source_manifest["F"],
            "acquired_state_included": False,
            "source_replacement_forbidden": True,
            "hidden_or_outcome_screening_forbidden": True,
        },
        "body_baseline": {
            "file_sha256": file_sha256(BODY_BASELINE),
            "canonical_sha256": body_manifest["canonical_sha256"],
            "paired_rows": list(range(SOURCE_COUNT)),
            "E_F_same_body_per_ordinal": True,
            "identity_fields_excluded": body_manifest["excluded_identity_fields"],
        },
        "fresh_identity_audit": fresh,
        "task_contract": {
            "units": 2 * SOURCE_COUNT,
            "E_task_seeds": list(E_TASK_SEEDS),
            "F_task_seeds": list(F_TASK_SEEDS),
            "task_units_sha256": canonical_sha256(units),
            "H": H,
            "task_independent_warmup_steps_per_unit": WARMUP_STEPS_PER_UNIT,
            "E_physical_raw_coordinates": [1, 2, 3, 4],
            "E_hidden_X_balanced": [assignment(i)["E_hidden_X"] for i in range(SOURCE_COUNT)],
            "F_hidden_Y_balanced": [assignment(i)["F_hidden_Y"] for i in range(SOURCE_COUNT)],
            "F_fixed_raw_coordinate_balanced": [
                assignment(i)["F_fixed_raw_coordinate"] for i in range(SOURCE_COUNT)
            ],
            "F_role_names": list(F_ROLE_NAMES),
            "F_descriptor_names": list(F_DESCRIPTOR_NAMES),
            "F_role_descriptors": [list(row) for row in F_ROLE_DESCRIPTORS],
            "F_slot_permutations": [list(row) for row in F_SLOT_PERMUTATIONS],
            "F_identity_visits_every_role_each_four_episodes": True,
            "controlled_working_set_fixture_uses_existing_owner_API_only": True,
            "same_tick_lifecycle_initialization": True,
            "observation_reliability_cut": "instance-local sensor_quality floor1 hidden-blind nuisance control",
            "post_observation_current_energy_literal_not_identity": True,
            "no_direct_field_batch_or_score_write": True,
            "ordinary_parameterized_SHARE_only": True,
            "ordinary_feedback_plasticity_only": True,
            "no_correct_choice_teacher": True,
            "sensor_noise_zero_only_to_freeze_neutral_descriptor_surface": True,
            "partner_detection_reliability_cut_instance_local": True,
            "remote_heldout_task_blind_lifecycle_preservation": True,
            "heldout_training_partner_working_set_field_leakage_forbidden": True,
            "post_H128_fresh_donor_cognition_episode": True,
            "fresh_episode_world_body_unchanged": True,
            "fresh_episode_exact_hereditary_source_reinstalled": True,
            "fresh_episode_transient_storage_trace_thought_workingset_reinitialized": True,
            "fresh_episode_candidate_residual_donor_neutral_foreign_rows_preserved": True,
            "pre_source_world_steps": 0,
            "study_partner_samples": {"E": 1, "F": 2},
            "entity_reference_capacity_unchanged": 5,
            "birth_capacity_frozen_at_initial_entities": True,
        },
        "learning_contract": {
            "founder_initialization_enabled": False,
            "structured_field_readout_enabled": True,
            "policy_decision_eligibility_schema": (
                SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA
            ),
            "feedback_plasticity_eligibility_source": (
                SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA
            ),
            "v0968_existing_field_credit_consumer_reused": True,
            "v0975_tick0_lifecycle_repair_reused": True,
            "v0982_fresh_transient_learned_delta_readout_reused": True,
            "fresh_episode_lifetime_parameter_destinations": [
                "node_learned_bias_delta",
                "edge_learned_forward_gate_delta",
            ],
            "new_learner_or_runtime_owner": False,
        },
        "readout": {
            "E_steps_per_source": E_READOUT_PER_SOURCE,
            "F_steps_per_source": F_READOUT_PER_SOURCE,
            "readout_keys_sha256": canonical_sha256(
                [unit["readout_keys"] for unit in units]
            ),
            "F_pre_permutations": 4,
            "F_post_permutation_intact_cut_pairs": 4,
            "post_intact_cut_common_random_context": True,
            "paired_intact_cut_neutral_6d_surface_exact_required": True,
            "literal_pre_metabolism_energy_descriptor_not_required": True,
            "actual_surface_role_structure_and_source_reachability_required": True,
            "paired_world_observation_surface_exact_required": True,
            "readout_feedback_writes": False,
            "post_intact_cut_common_fresh_transient_base": True,
            "fresh_episode_restores_lifetime_learned_deltas_before_clone": True,
            "learned_delta_cut_only": True,
        },
        "typed_outcomes_in_precedence_order": list(OUTCOMES),
        "primary_estimand": {
            "E": "full 8-source seven-way typed histogram",
            "F": "full 8-source seven-way typed histogram",
            "D0R_retained": True,
            "numeric_support_floor": None,
            "conditional_counts_descriptive_only": True,
        },
        "budget": {
            "warmup_step_calls": WARMUP_STEP_BUDGET,
            "training_step_calls": TRAINING_STEP_BUDGET,
            "readout_step_calls": READOUT_STEP_BUDGET,
            "total_logical_task_step_calls": TOTAL_STEP_BUDGET,
            "max_workers": MAX_WORKERS,
        },
        "execution_contract": {
            "single_use_external_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
            "root_creation_consumes_namespace": True,
            "resume_forbidden": True,
            "retry_forbidden": True,
            "seed_replacement_forbidden": True,
            "source_replacement_forbidden": True,
            "horizon_extension_forbidden": True,
            "raw_runner_no_D_classification": True,
            "independent_assessor_required": True,
            "run_only_after_clean_prereg_commit": True,
            "full128_fresh_episode_preexec_required_before_freeze": True,
            "v1_v2_v3_consumed_namespace_reuse_forbidden": True,
            "preexec_full128_plus_all_readout_integration_required": True,
            "preexec_scientific_outcome_read_forbidden": True,
        },
        "mechanism_boundary": {
            "ordinary86D": True,
            "ordinary24D_carrier": True,
            "typed_field_owner": True,
            "NGLK": False,
            "GenomeOrganization": False,
            "founder_genesis_during_task": False,
            "legacy_Knowledge_assistance": False,
            "shared_reference_capacity_change": False,
            "production_provenance_suppression": False,
            "transfer_G_fitness_Selection": False,
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(PROJECT / path)}
            for path in source_paths()
        ],
        "claim_boundary": (
            "Fresh v4 source-conditioned donor representation only. D2 would qualify "
            "bounded learned E/F responsibility under frozen controlled task cues; "
            "it would not establish natural source prevalence, horizontal transfer, "
            "G composition, fitness benefit or Selection."
        ),
    }
    unsigned["runner_sha256"] = next(
        item["sha256"]
        for item in unsigned["source_identity"]
        if item["path"].endswith("/run_panel.py")
    )
    unsigned["assessor_sha256"] = next(
        item["sha256"]
        for item in unsigned["source_identity"]
        if item["path"].endswith("/assessor.py")
    )
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, require_result_root_absent: bool = True) -> dict[str, Any]:
    value = json.loads(TARGET.read_text(encoding="utf-8"))
    unsigned = {key: item for key, item in value.items() if key != "canonical_sha256"}
    if canonical_sha256(unsigned) != value.get("canonical_sha256"):
        raise ValueError("target canonical hash drift")
    if value["source"]["snapshot_file_sha256"] != file_sha256(SOURCE_SNAPSHOT):
        raise ValueError("source snapshot drift")
    if value["body_baseline"]["file_sha256"] != file_sha256(BODY_BASELINE):
        raise ValueError("body baseline drift")
    for item in value["source_identity"]:
        path = PROJECT / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"source identity drift: {item['path']}")
    if value["budget"]["total_logical_task_step_calls"] != TOTAL_STEP_BUDGET:
        raise ValueError("step budget drift")
    if require_result_root_absent and RESULT_ROOT.exists():
        raise ValueError("single-use result root already exists/consumed")
    return {
        "canonical_sha256": value["canonical_sha256"],
        "source_count_per_axis": SOURCE_COUNT,
        "task_units": 2 * SOURCE_COUNT,
        "readout_steps": READOUT_STEP_BUDGET,
        "total_step_budget": TOTAL_STEP_BUDGET,
        "result_root_absent": not RESULT_ROOT.exists(),
    }
