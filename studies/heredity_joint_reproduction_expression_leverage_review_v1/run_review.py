from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle
from se.policy import ParametricPolicy
from se.subject_vm.storage import SubjectVMStorage

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RAW_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "heredity_joint_reproduction_descendant_ancestry_fitness_v3"
)
TARGET = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/target.json"
RESULT = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/result_summary.json"
EXECUTION = RAW_ROOT / "execution.json"
ASSESSMENT = RAW_ROOT / "assessment.json"
MANIFEST = RAW_ROOT / "artifact_manifest.json"

EXPECTED = {
    "target_file": "b44d3df8a2d45342cd6af154a696d423b1e7c746f3189451f45c8e96fd06ba59",
    "target_canonical": "8fd01b8fa9771b1066be1a92aa8562448372c19b905d6e9186b2bb873798217a",
    "execution_file": "a6da699549abb91423ac9b5429a5c2ce84efa1ab3aebd737f50325314479eb98",
    "assessment_file": "c47d55cbe3da69607f44b6904dca44d0a283dd8e83a83dede842adebba0b21fc",
    "assessment_canonical": "2c471902cb927267cf3202f581ab2bac7ce7828993f28f7e53016253623da0c0",
    "manifest_file": "3a1157bb64df6dd1e658d4b10d20c36070fb748ce8666d1df0282689120bf51e",
    "manifest_canonical": "56bf5de17f98c817d97d251652e5474a382052b3d6e74c6ccab263558a274457",
    "result_file": "c409e52d18c24a408f00ada3fbb2f0d47ded588456a0e80147649aace9cbf3ae",
    "result_canonical": "1aa9c10922a75f71d0d7dd647fbbd4c9c92b12a56ca4fb4dfd50f0b4b476fa54",
    "formal_classification": "COMMON_EXPOSURE_SUPPORTED_POSITIVE_JOINT_PARENT_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED",
}

CLASSIFICATION = (
    "JOINT_TRANSACTION_EXPRESSION_SUFFICIENT_"
    "ACTING_PARENT_COUNT_NOT_DESCENDANT_THROUGHPUT_"
    "LANDMARK_HERITABLE_CONTRAST_STARVED_LEVERAGE_UNRESOLVED"
)
NEXT = "REVIEW_JOINT_REPRODUCTION_HERITABLE_CONTRAST_ACCESS_PAIRING_SEMANTICS_SOURCE_FIRST"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _sign(value: float) -> str:
    if value > 1.0e-12:
        return "positive"
    if value < -1.0e-12:
        return "negative"
    return "zero"


def _pearson(xs: list[float], ys: list[float]) -> float:
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx == 0.0 or vy == 0.0:
        return float("nan")
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / math.sqrt(vx * vy)


def _assert_source_contracts() -> None:
    transaction = (PROJECT / "src/se/runtime/reproduction_transaction.py").read_text()
    runner = (
        PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/run_panel.py"
    ).read_text()
    pairing = (PROJECT / "src/se/runtime/reproduction_pairing.py").read_text()
    required_transaction = [
        "Fold local candidate pairs into one-slot events and apply capacity.",
        "events.append((rank, (first, second), carrier))",
        "entities.energy[a] -= np.float32(0.5) * a_cost",
        "entities.fertility[a] -= np.float32(0.25)",
        "return indices, (0.5 * a_endowment + 0.5 * b_endowment).astype(np.float32)",
    ]
    for token in required_transaction:
        if token not in transaction:
            raise ValueError(f"joint transaction source contract drift: {token}")
    required_runner = [
        "credit=credits[parents[0]] if count==1 else 0.5*(credits[parents[0]]+credits[parents[1]])",
        "weighted_mass+=m",
        "return float(sum(credits[eid] for eid in ids if eid not in excluded))",
    ]
    for token in required_runner:
        if token not in runner:
            raise ValueError(f"ancestry accounting source contract drift: {token}")
    required_pairing = [
        "Default-off role-neutral local reciprocal genetic-parent pairing.",
        "semantic mate preference",
        "edges.append((_edge_key(run_seed, tick, lo, hi, namespace=namespace), lo, hi))",
        "for _, first, second in sorted(edges):",
    ]
    for token in required_pairing:
        if token not in pairing:
            raise ValueError(f"role-neutral local pairing source contract drift: {token}")


def _verify_frozen_identity() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    files = {
        "target_file": TARGET,
        "execution_file": EXECUTION,
        "assessment_file": ASSESSMENT,
        "manifest_file": MANIFEST,
        "result_file": RESULT,
    }
    for key, path in files.items():
        actual = sha(path)
        if actual != EXPECTED[key]:
            raise ValueError(f"frozen identity drift: {key}: {actual}")
    target = json.loads(TARGET.read_text())
    assessment = json.loads(ASSESSMENT.read_text())
    manifest = json.loads(MANIFEST.read_text())
    result = json.loads(RESULT.read_text())
    if target["canonical_sha256"] != EXPECTED["target_canonical"]:
        raise ValueError("target canonical drift")
    if assessment["assessment_sha256"] != EXPECTED["assessment_canonical"]:
        raise ValueError("assessment canonical drift")
    if manifest["manifest_sha256"] != EXPECTED["manifest_canonical"]:
        raise ValueError("manifest canonical drift")
    if result["summary_sha256"] != EXPECTED["result_canonical"]:
        raise ValueError("result canonical drift")
    if result["direction_status"] != EXPECTED["formal_classification"]:
        raise ValueError("formal classification drift")
    if assessment["direction_assessment"]["status"] != EXPECTED["formal_classification"]:
        raise ValueError("formal assessment classification drift")
    artifact_by_seed = {
        int(row["seed"]): row
        for row in manifest["artifacts"]
        if "seed" in row and row.get("path", "").endswith("seed_result.json")
    }
    if len(artifact_by_seed) != 32:
        raise ValueError("artifact manifest source count drift")
    for seed, row in artifact_by_seed.items():
        path = RAW_ROOT / row["path"]
        if sha(path) != row["sha256"]:
            raise ValueError(f"seed result file drift: {seed}")
        record = json.loads(path.read_text())
        if record["record_sha256"] != row["record_sha256"]:
            raise ValueError(f"seed result canonical drift: {seed}")
    _assert_source_contracts()
    return result, assessment, manifest


def _structural_arrays(payload: dict[str, Any]) -> dict[str, np.ndarray]:
    arrays = payload["arrays"]
    return {
        name: np.asarray(arrays[name])
        for name in SubjectVMStorage.structural_array_names()
    }


def _structural_diff(arrays: dict[str, np.ndarray], left: int, right: int) -> tuple[int, int]:
    diff = 0
    width = 0
    for value in arrays.values():
        a = np.asarray(value[left])
        b = np.asarray(value[right])
        diff += int(np.count_nonzero(a != b))
        width += int(a.size)
    return diff, width


def build_review() -> dict[str, Any]:
    result, assessment, manifest = _verify_frozen_identity()
    exposed_rows: list[dict[str, Any]] = []
    for path in sorted(RAW_ROOT.glob("seed_*/seed_result.json")):
        row = json.loads(path.read_text())
        if not row["effective_joint_exposure"]:
            continue
        if int(row["landmark_acting_parent_count"]) != 2:
            raise ValueError(f"unexpected landmark parent count: {row['seed']}")
        independent = row["arms"]["independent-birth-v1"]
        joint = row["arms"]["local-reciprocal-joint-birth-v1"]
        physical_birth_delta = int(
            round(
                24.0
                * (
                    float(joint["cumulative_births_per_initial"])
                    - float(independent["cumulative_births_per_initial"])
                )
            )
        )
        participant_delta = int(
            joint["successful_reproduce_participant_count_from_landmark"]
            - independent["successful_reproduce_participant_count_from_landmark"]
        )
        two_parent_delta = int(
            joint["two_parent_birth_count_from_landmark"]
            - independent["two_parent_birth_count_from_landmark"]
        )
        if participant_delta != physical_birth_delta + two_parent_delta:
            raise ValueError(f"participant/birth/two-parent accounting drift: {row['seed']}")
        primary = float(row["primary_delta"])
        weighted_birth = float(row["secondary_mediation_delta"])
        p256 = (
            float(joint["descendant_ancestry_mass_per_parent_at_post_landmark_steps"]["256"])
            - float(independent["descendant_ancestry_mass_per_parent_at_post_landmark_steps"]["256"])
        )
        p512 = (
            float(joint["descendant_ancestry_mass_per_parent_at_post_landmark_steps"]["512"])
            - float(independent["descendant_ancestry_mass_per_parent_at_post_landmark_steps"]["512"])
        )
        p1024 = (
            float(joint["descendant_ancestry_mass_per_parent_at_post_landmark_steps"]["1024"])
            - float(independent["descendant_ancestry_mass_per_parent_at_post_landmark_steps"]["1024"])
        )
        checkpoint = path.parent / "tick_start.sechk"
        _, bundle = read_checkpoint_bundle(checkpoint)
        entities = bundle["simulation"]["entities"]
        active = np.flatnonzero(entities.alive).astype(np.int32)
        id_to_row = {int(entities.entity_id[i]): int(i) for i in active.tolist()}
        parent_ids = [int(v) for v in row["landmark_acting_parent_entity_ids"]]
        try:
            left, right = [id_to_row[v] for v in parent_ids]
        except KeyError as exc:
            raise ValueError(f"landmark parent missing from checkpoint: {row['seed']}") from exc
        genotype = np.asarray(entities.genotype)
        body_diff_coords = np.flatnonzero(genotype[left] != genotype[right]).astype(int).tolist()
        body_width = int(genotype[left].size)
        outside_strategy = [
            value
            for value in body_diff_coords
            if not (ParametricPolicy.STRATEGY_START <= value < ParametricPolicy.STRATEGY_STOP)
        ]
        svm_arrays = _structural_arrays(bundle["simulation"]["subject_vm"]["storage"])
        svm_diff, svm_width = _structural_diff(svm_arrays, left, right)
        exposed_rows.append(
            {
                "seed": int(row["seed"]),
                "primary_delta": primary,
                "weighted_birth_mass_delta": weighted_birth,
                "physical_birth_delta": physical_birth_delta,
                "participant_delta": participant_delta,
                "two_parent_birth_delta": two_parent_delta,
                "ordinary_death_delta": int(
                    joint["ordinary_deaths_from_landmark"] - independent["ordinary_deaths_from_landmark"]
                ),
                "final_alive_delta": int(joint["final_alive"] - independent["final_alive"]),
                "p256_delta": p256,
                "p512_delta": p512,
                "p1024_delta": p1024,
                "same_legacy_lineage_descriptive": bool(
                    int(entities.lineage_id[left]) == int(entities.lineage_id[right])
                ),
                "body_differing_locus_count": len(body_diff_coords),
                "body_genome_width": body_width,
                "body_differing_loci": body_diff_coords,
                "body_differences_outside_policy_strategy": outside_strategy,
                "subject_vm_structural_differing_element_count": svm_diff,
                "subject_vm_structural_width": svm_width,
                "checkpoint_file_sha256": sha(checkpoint),
            }
        )
    if len(exposed_rows) != 26:
        raise ValueError(f"effective exposure count drift: {len(exposed_rows)}")

    birthmass_exact = sum(
        abs(row["primary_delta"] - row["weighted_birth_mass_delta"]) <= 1.0e-12
        for row in exposed_rows
    )
    birthmass_sign_agree = sum(
        _sign(row["primary_delta"]) == _sign(row["weighted_birth_mass_delta"])
        for row in exposed_rows
    )
    direct_reversal = [
        row["seed"]
        for row in exposed_rows
        if {
            _sign(row["p256_delta"]),
            _sign(row["p512_delta"]),
            _sign(row["p1024_delta"]),
        }
        >= {"positive", "negative"}
    ]
    body_diffs = [int(row["body_differing_locus_count"]) for row in exposed_rows]
    svm_diffs = [int(row["subject_vm_structural_differing_element_count"]) for row in exposed_rows]
    strategy_difference_count = sum(
        sum(ParametricPolicy.STRATEGY_START <= locus < ParametricPolicy.STRATEGY_STOP for locus in row["body_differing_loci"])
        for row in exposed_rows
    )
    morphology_difference_count = sum(
        sum(locus < ParametricPolicy.STRATEGY_START for locus in row["body_differing_loci"])
        for row in exposed_rows
    )
    other_difference_count = sum(
        sum(locus >= ParametricPolicy.STRATEGY_STOP for locus in row["body_differing_loci"])
        for row in exposed_rows
    )

    participant_sum = sum(int(row["participant_delta"]) for row in exposed_rows)
    physical_birth_sum = sum(int(row["physical_birth_delta"]) for row in exposed_rows)
    two_parent_sum = sum(int(row["two_parent_birth_delta"]) for row in exposed_rows)
    if participant_sum != physical_birth_sum + two_parent_sum:
        raise ValueError("aggregate transaction accounting drift")

    unsigned = {
        "schema": "subjectevolution-heredity-joint-reproduction-expression-leverage-review-v1",
        "evidence_class": "SOURCE_FIRST_RESULT_REVIEW",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_sources_executed": 0,
        "result_root_writes": 0,
        "formal_reassessment_performed": False,
        "frozen_identity": {
            "target_canonical_sha256": EXPECTED["target_canonical"],
            "target_file_sha256": EXPECTED["target_file"],
            "execution_file_sha256": EXPECTED["execution_file"],
            "assessment_canonical_sha256": EXPECTED["assessment_canonical"],
            "assessment_file_sha256": EXPECTED["assessment_file"],
            "artifact_manifest_canonical_sha256": EXPECTED["manifest_canonical"],
            "artifact_manifest_file_sha256": EXPECTED["manifest_file"],
            "result_summary_canonical_sha256": EXPECTED["result_canonical"],
            "result_summary_file_sha256": EXPECTED["result_file"],
            "manifest_seed_result_count": len(
                [row for row in manifest["artifacts"] if "seed" in row]
            ),
            "formal_classification_preserved": result["direction_status"],
            "formal_assessment_preserved": assessment["direction_assessment"]["status"],
        },
        "event_expression_funnel": {
            "effective_exposure_source_count": len(exposed_rows),
            "participant_delta_sum": participant_sum,
            "physical_birth_delta_sum": physical_birth_sum,
            "two_parent_birth_delta_sum": two_parent_sum,
            "participant_identity_holds_per_source": True,
            "participant_identity": (
                "successful_reproduce_participant_delta = physical_birth_delta + two_parent_birth_delta"
            ),
            "interpretation": (
                "The extra successful acting-parent count is primarily second-parent participation on one physical child, "
                "not extra descendant throughput. One-slot joint reproduction therefore converts slot capacity into "
                "parentage breadth while preserving one physical child per event."
            ),
        },
        "ancestry_credit_leverage": {
            "weighted_descendant_birth_mass_primary_exact_source_count": birthmass_exact,
            "weighted_descendant_birth_mass_primary_sign_agreement_source_count": birthmass_sign_agree,
            "weighted_descendant_birth_mass_primary_descriptive_pearson_r": _pearson(
                [float(row["weighted_birth_mass_delta"]) for row in exposed_rows],
                [float(row["primary_delta"]) for row in exposed_rows],
            ),
            "physical_birth_primary_descriptive_pearson_r": _pearson(
                [float(row["physical_birth_delta"]) for row in exposed_rows],
                [float(row["primary_delta"]) for row in exposed_rows],
            ),
            "participant_primary_descriptive_pearson_r": _pearson(
                [float(row["participant_delta"]) for row in exposed_rows],
                [float(row["primary_delta"]) for row in exposed_rows],
            ),
            "two_parent_birth_primary_descriptive_pearson_r": _pearson(
                [float(row["two_parent_birth_delta"]) for row in exposed_rows],
                [float(row["primary_delta"]) for row in exposed_rows],
            ),
            "claim_boundary": (
                "These are descriptive frozen-raw associations, not a fitted mediator or new causal estimand. They show "
                "that event/participant counts do not substitute for ancestry-weighted genetic credit."
            ),
        },
        "temporal_leverage": {
            "direct_positive_to_negative_or_negative_to_positive_reversal_source_count": len(direct_reversal),
            "direct_reversal_seeds": direct_reversal,
            "interpretation": (
                "No exposed source shows a direct positive-to-negative or negative-to-positive sign reversal across "
                "the frozen +256/+512/+1024 ancestry checkpoints. Downstream survival/reproduction can amplify or "
                "attenuate ancestry, but the panel does not support a common story in which a positive upstream ancestry "
                "advantage is later systematically erased."
            ),
        },
        "landmark_parent_heritable_contrast": {
            "source_count": len(exposed_rows),
            "same_legacy_lineage_descriptive_source_count": sum(
                bool(row["same_legacy_lineage_descriptive"]) for row in exposed_rows
            ),
            "legacy_lineage_used_as_selector": False,
            "body_genome_width": sorted({int(row["body_genome_width"]) for row in exposed_rows}),
            "body_differing_locus_min": min(body_diffs),
            "body_differing_locus_median": statistics.median(body_diffs),
            "body_differing_locus_max": max(body_diffs),
            "body_differing_locus_mean": sum(body_diffs) / len(body_diffs),
            "body_differing_locus_total_across_pairs": sum(body_diffs),
            "body_policy_strategy_difference_count": strategy_difference_count,
            "body_morphology_difference_count": morphology_difference_count,
            "body_other_difference_count": other_difference_count,
            "body_policy_strategy_fraction_of_differences": strategy_difference_count / sum(body_diffs),
            "policy_strategy_start": ParametricPolicy.STRATEGY_START,
            "policy_strategy_stop": ParametricPolicy.STRATEGY_STOP,
            "subject_vm_structural_width": sorted(
                {int(row["subject_vm_structural_width"]) for row in exposed_rows}
            ),
            "subject_vm_structural_differing_element_min": min(svm_diffs),
            "subject_vm_structural_differing_element_max": max(svm_diffs),
            "subject_vm_structural_difference_zero_all_sources": all(v == 0 for v in svm_diffs),
            "interpretation": (
                "The actual first effective joint events in the fresh panel are genetically near-clonal at the landmark: "
                "BODY differences are sparse and almost entirely policy-strategy (with one observed morphology-locus difference), while inherited SubjectVM structure is identical. "
                "This is a direct heritable-contrast measurement; legacy lineage is descriptive only."
            ),
        },
        "source_contract": {
            "one_slot_one_physical_child_joint_event": True,
            "two_acting_parents_receive_success": True,
            "each_parent_energy_and_child_endowment_share": 0.5,
            "each_parent_fertility_debit": 0.25,
            "two_parent_child_ancestry_credit_rule": "0.5 * (parent_a_credit + parent_b_credit)",
            "pairing_role_neutral": True,
            "lineage_genotype_fitness_oracle_selector": False,
        },
        "explanation_comparison": {
            "joint_transaction_not_expressed": {
                "status": "REJECT_AS_PRIMARY",
                "reason": "Fresh formal exposure and two-parent participation are abundant enough to evaluate direction.",
            },
            "more_successful_participants_imply_more_descendant_throughput": {
                "status": "REJECT",
                "reason": (
                    "The exact per-source accounting identity shows the participant gain is mainly second-parent credit "
                    "on one physical child, not additional physical births."
                ),
            },
            "positive_ancestry_birth_advantage_systematically_erased_late": {
                "status": "NOT_SUPPORTED_AS_PRIMARY",
                "reason": (
                    "Weighted descendant birth mass already tracks final living ancestry closely and no direct +/− sign "
                    "reversal occurs across frozen follow-up checkpoints."
                ),
            },
            "downstream_survival_reproduction_or_capacity_leverage": {
                "status": "SECONDARY_UNRESOLVED",
                "reason": (
                    "It can change magnitude in individual sources, but the current panel does not isolate it as the main "
                    "source of the mixed sign once upstream genetic credit is accounted for."
                ),
            },
            "actual_joint_event_heritable_contrast_access": {
                "status": "PRIMARY_SUPPORTED_BOTTLENECK",
                "reason": (
                    "All actual landmark pairs have identical SubjectVM heritable structure and only sparse BODY "
                    "differences, overwhelmingly in policy strategy. The transaction can express two-parent ancestry without necessarily "
                    "combining materially distinct hereditary structures."
                ),
            },
            "lineage_or_genotype_distance_mate_oracle": {
                "status": "REJECT_AS_RESULT_FIRST_SELECTOR",
                "reason": (
                    "legacy lineage and direct genotype distance are observer diagnostics, not admitted mating semantics; "
                    "using them now would select the desired treatment by construction."
                ),
            },
            "cost_fertility_capacity_population_horizon_or_effect_gate_retuning": {
                "status": "HOLD_FORBIDDEN_RESCUE",
                "reason": "The frozen result does not authorize parameter rescue or a different scientific estimand.",
            },
        },
        "decision": {
            "classification": CLASSIFICATION,
            "next_component": NEXT,
            "next_component_kind": "SOURCE_FIRST_SEMANTICS_REVIEW",
            "new_mechanism_admitted": False,
            "runtime_change_authorized": False,
            "new_scientific_execution_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "claim_boundary": (
                "The review qualifies transaction expression but not a positive fitness effect. It identifies low heritable "
                "contrast at the actual role-neutral joint landmarks as the primary supported upstream bottleneck and keeps "
                "downstream leverage unresolved. The next review may compare pairing/choice semantics only; it may not "
                "install an oracle genetic selector, rerun 412xxx, or tune ecology/cost/horizon/gates."
            ),
        },
        "per_exposed_source": exposed_rows,
    }
    return {**unsigned, "review_canonical_sha256": canonical(unsigned)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    review = build_review()
    args.output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "classification": review["decision"]["classification"],
                "next_component": review["decision"]["next_component"],
                "review_canonical_sha256": review["review_canonical_sha256"],
                "file_sha256": sha(args.output),
                "simulation_step_calls": review["simulation_step_calls"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
