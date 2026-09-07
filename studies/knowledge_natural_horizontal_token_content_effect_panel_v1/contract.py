from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
BASELINE_REF = "86473179832ff4b863d8b193cda1a652c31bfe10"
SEEDS = tuple(range(76900101, 76900133))
SOURCE_COUNT = 32
PHASE_STEPS_PER_SOURCE = 192
MAXIMUM_TOTAL_WORLD_STEPS = SOURCE_COUNT * PHASE_STEPS_PER_SOURCE
BREADTH_FLOOR = 8
MAX_WORKERS_ALLOWED = (0, 16)
RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_content_effect_panel_v1"
)
LOG_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_content_effect_panel_v1-logs"
)
TARGET_PATH = STUDY / "target.json"
TARGET_SCHEMA = "se-knowledge-natural-horizontal-token-content-effect-panel-target-v1"
SEED_RESULT_SCHEMA = "se-knowledge-natural-horizontal-token-content-effect-formal-seed-v1"
RAW_SCHEMA = "se-knowledge-natural-horizontal-token-content-effect-raw-v1"
EXECUTION_SCHEMA = "se-knowledge-natural-horizontal-token-content-effect-execution-v1"
AUDIT_PATH = PROJECT / (
    "studies/knowledge_natural_horizontal_token_content_effect_target_freeze_review_v1/"
    "fresh_identity_audit.json"
)
V0767_PATH = PROJECT / (
    "studies/knowledge_natural_horizontal_token_content_effect_panel_preregistration_review_v1/review.json"
)
V0768_PATH = PROJECT / (
    "studies/knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1/preflight.json"
)
V0767_CANON = "ed5051ec68ad8cc3f56cf0e1d1dee1e986a21b3b143774648f80a4a4a81eabe7"
V0768_CANON = "603694f1ab08f51ff4bcbd86271379c2bab6d2f5023a955d9402a6036ef7d5f6"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def source_paths() -> tuple[str, ...]:
    return (
        "studies/knowledge_natural_horizontal_token_content_effect_panel_v1/effect.py",
        "studies/knowledge_natural_horizontal_token_content_effect_panel_v1/contract.py",
        "studies/knowledge_natural_horizontal_token_content_effect_panel_v1/run_panel.py",
        "studies/knowledge_natural_horizontal_token_content_effect_target_freeze_review_v1/review.py",
        "studies/knowledge_natural_horizontal_token_content_effect_target_freeze_review_v1/fresh_identity_audit.json",
        "studies/knowledge_natural_horizontal_token_content_effect_panel_preregistration_review_v1/review.json",
        "studies/knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1/preflight.json",
        "studies/knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1/contract.py",
        "studies/knowledge_natural_horizontal_effect_trace_replay_preflight_v1/preflight.py",
        "studies/knowledge_natural_horizontal_token_content_effect_replay_preflight_v1/preflight.py",
        "studies/knowledge_epistemic_address_profile_composition_preflight_v1/preflight.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/runtime/sim.py",
        "src/se/runtime/signalling.py",
        "src/se/runtime/subject_vm_activation.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/runtime.py",
        "src/se/policy.py",
        "src/se/information.py",
        "src/se/knowledge/epistemic.py",
        "src/se/knowledge/epistemic_packet.py",
    )


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _verify_fresh_audit(audit: dict[str, Any]) -> None:
    if audit.get("candidate_family") != "76900xxx":
        raise RuntimeError("fresh76900 family drift")
    if audit.get("seed_range") != [SEEDS[0], SEEDS[-1]]:
        raise RuntimeError("fresh76900 range drift")
    for key in (
        "current_canonical_worktree_exact_integer_token_hits",
        "other_persistent_worktree_exact_integer_token_hits",
        "external_results_exact_integer_token_hits",
        "git_history_exact_integer_token_hits",
        "filename_exact_token_hits",
        "simulation_runs_during_audit",
        "simulation_step_calls_during_audit",
    ):
        if int(audit.get(key, -1)) != 0:
            raise RuntimeError(f"fresh76900 audit not clean: {key}")
    if not audit.get("result_root_absent") or not audit.get("log_root_absent"):
        raise RuntimeError("fresh76900 future roots were not absent during audit")
    if not audit.get("candidate_seed_config_construction_valid"):
        raise RuntimeError("fresh76900 seed config construction was not validated")


def build_target() -> dict[str, Any]:
    audit = _load_json(AUDIT_PATH)
    _verify_fresh_audit(audit)
    v0767 = _load_json(V0767_PATH)
    v0768 = _load_json(V0768_PATH)
    if v0767.get("canonical_sha256") != V0767_CANON:
        raise RuntimeError("v0.767 identity drift")
    if v0768.get("canonical_sha256") != V0768_CANON:
        raise RuntimeError("v0.768 identity drift")
    if v0768.get("contract_passed") != v0768.get("contract_total"):
        raise RuntimeError("v0.768 pipeline preflight incomplete")
    if RESULT_ROOT.exists() or LOG_ROOT.exists():
        raise FileExistsError("formal token-content result/log root exists before target freeze")
    source_identity = [
        {"path": path, "sha256": file_sha256(PROJECT / path)} for path in source_paths()
    ]
    unsigned: dict[str, Any] = {
        "schema": TARGET_SCHEMA,
        "study_id": "SUBJECT-KNOWLEDGE-NATURAL-HORIZONTAL-TOKEN-CONTENT-EFFECT-PANEL-V1",
        "evidence_class": "PREREGISTRATION",
        "baseline_ref": BASELINE_REF,
        "seeds": list(SEEDS),
        "source_count": SOURCE_COUNT,
        "phase_steps_per_source": PHASE_STEPS_PER_SOURCE,
        "maximum_total_world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
        "independent_source_unit": "FULL_EXACT_F1_WORLD_SEED_TRAJECTORY",
        "all_source_unconditional_denominator": SOURCE_COUNT,
        "breadth_floor": BREADTH_FLOOR,
        "freshness_authority": {
            "audit_path": str(AUDIT_PATH.relative_to(PROJECT)),
            "audit_file_sha256": file_sha256(AUDIT_PATH),
            "candidate_family": "76900xxx",
            "pre_design_exact_token_clean": True,
            "candidate_outcome_reads": 0,
        },
        "source_contract": {
            "natural_token_source": (
                "before effect readout: immediate epistemic ingress present on an active receiver with at least one expressed nonzero-gated token-coordinate input address on ports87..110"
            ),
            "source_admission_uses_effect": False,
            "source_admission_requires_nonzero_content": False,
            "content_active_is_diagnostic_only": True,
            "presence_only_l7_excluded": True,
        },
        "followup_contract": {
            "identity": "same stable receiver entity immediate next world activation",
            "inside_fixed_horizon_only": True,
            "right_censor_is_not_negative": True,
            "replacement_on_censor": False,
            "horizon_extension_on_censor": False,
        },
        "primary_estimand": {
            "cut": "preserve port86 packet presence; zero only source-world ports87..110 token content",
            "same_boundary_internal_cognition": "carry token-cut node state and continue cutting ports87..110 on same-world internal activations",
            "next_world": "carry only counterfactual prior node state; keep all actual next-world exogenous inputs unchanged",
            "event_effect": "exact nonzero next-world node-state delta after excluding source graph nodes directly addressed to token ports87..110",
            "seed_source_support": "at least one natural token source event",
            "seed_evaluable_support": "at least one uncensored natural token source event",
            "seed_effect_support": "at least one evaluable event with positive primary event effect",
        },
        "support_estimands": [
            "same-world non-direct token-content delta",
            "source/followup Action-potential delta",
            "direct token input contribution count",
            "content-active diagnostic",
            "all-ingress replay under same LIVE capture as diagnostic only",
            "per-seed evaluable/positive event intensity",
        ],
        "classification_contract": {
            "source_regression": "seed_source_support <8/32 => TOKEN_SOURCE_BREADTH_REGRESSION; withhold effect breadth",
            "followup_opportunity": "seed_evaluable_support <8/32 => TOKEN_EFFECT_FOLLOWUP_OPPORTUNITY_INSUFFICIENT; withhold effect breadth",
            "effect_zero": "after both gates, seed_effect_support ==0/32",
            "effect_sparse": "after both gates, seed_effect_support in1..7/32",
            "effect_broad": "after both gates, seed_effect_support >=8/32",
            "event_counts_are_not_independent_n": True,
            "classification_owned_by_independent_assessment_not_raw_runner": True,
        },
        "runner_contract": {
            "one_fresh_python_process_per_seed": True,
            "single_top_level_raw_invocation": True,
            "single_use_result_root": True,
            "single_use_log_root": True,
            "partial_to_final_atomic_seed_closeout": True,
            "raw_execution_does_not_classify_zero_sparse_broad": True,
            "assessment_separate_after_raw_canonical": True,
            "max_workers_allowed": list(MAX_WORKERS_ALLOWED),
            "worker_count_scientific_identity": False,
        },
        "no_rescue": [
            "no seed replacement",
            "no source-pool extension",
            "no run-until-positive",
            "no horizon extension beyond exact192",
            "no packet/address/mutation-rate tuning",
            "no forced SIGNAL/receiver/target",
            "no preplanted token address",
            "no utility/fitness/Selection/V7 gate",
        ],
        "result_root": str(RESULT_ROOT),
        "log_root": str(LOG_ROOT),
        "result_root_absent_at_freeze": True,
        "log_root_absent_at_freeze": True,
        "fresh_execution_before_canonical_target": 0,
        "parent_contracts": {
            "v0767_canonical_sha256": V0767_CANON,
            "v0768_canonical_sha256": V0768_CANON,
        },
        "source_identity": source_identity,
        "claim_boundary": {
            "natural_token_content_effect_not_yet_observed": True,
            "all_ingress_not_primary": True,
            "action_not_primary": True,
            "utility_qualified": False,
            "fitness_effect_qualified": False,
            "selection_qualified": False,
            "V7_authorized": False,
        },
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def load_target(path: Path = TARGET_PATH) -> dict[str, Any]:
    return _load_json(path)


def verify_target(
    path: Path = TARGET_PATH,
    *,
    require_result_roots_absent: bool = True,
) -> dict[str, Any]:
    target = load_target(path)
    if target.get("schema") != TARGET_SCHEMA:
        raise RuntimeError("token-content target schema drift")
    frozen = str(target.get("canonical_sha256", ""))
    unsigned = dict(target)
    unsigned.pop("canonical_sha256", None)
    if canonical_sha256(unsigned) != frozen:
        raise RuntimeError("token-content target canonical drift")
    if tuple(target["seeds"]) != SEEDS or int(target["source_count"]) != SOURCE_COUNT:
        raise RuntimeError("token-content target seed identity drift")
    if int(target["phase_steps_per_source"]) != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("token-content target horizon drift")
    if int(target["maximum_total_world_steps"]) != MAXIMUM_TOTAL_WORLD_STEPS:
        raise RuntimeError("token-content target budget drift")
    if int(target["breadth_floor"]) != BREADTH_FLOOR:
        raise RuntimeError("token-content target breadth floor drift")
    if Path(target["result_root"]).resolve() != RESULT_ROOT.resolve():
        raise RuntimeError("token-content result root drift")
    if Path(target["log_root"]).resolve() != LOG_ROOT.resolve():
        raise RuntimeError("token-content log root drift")
    if target["freshness_authority"]["audit_file_sha256"] != file_sha256(AUDIT_PATH):
        raise RuntimeError("token-content freshness authority drift")
    _verify_fresh_audit(_load_json(AUDIT_PATH))
    for entry in target["source_identity"]:
        if file_sha256(PROJECT / entry["path"]) != entry["sha256"]:
            raise RuntimeError(f"token-content frozen source drift: {entry['path']}")
    if require_result_roots_absent and (RESULT_ROOT.exists() or LOG_ROOT.exists()):
        raise FileExistsError("token-content single-use result/log root already exists")
    return {
        "target_sha256": frozen,
        "source_identity_count": len(target["source_identity"]),
        "independent_source_count": len(target["seeds"]),
        "result_root_absent": not RESULT_ROOT.exists(),
        "log_root_absent": not LOG_ROOT.exists(),
    }
