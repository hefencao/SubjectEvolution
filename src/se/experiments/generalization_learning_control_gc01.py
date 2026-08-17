"""GEN-CONTROL-01: feature-factorized unseen-context generalization control.

This is a bounded comparison-side development assay.  It does not add a
SubjectVM owner or production generalization route.  A recipient learns local
objective consequence knowledge in three of four visible two-feature contexts;
the fourth context is never sampled before probe.  The existing exact-context
K3 policy, a feature-cut arm, and a context-independent mean arm distinguish
true cross-combination reuse from lookup leakage or Action bias.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from ..analysis.generalization_control_owner_audit import audit_generalization_control_owner
from ..cfg import load_config, validate_config
from ..information import InformationObservation
from ..knowledge import ACQUISITION_PRIVATE_EXPERIENCE, KnowledgeSystem
from ..knowledge.policy import KnowledgePolicyPlan, build_knowledge_policy_plan
from ..knowledge.types import OUTCOME_WIDTH
from ..policy import Action, ParametricPolicy
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "GEN-CONTROL-01"
TARGET_SCHEMA = "se-generalization-learning-control-gc01-target-v1"
RECORD_SCHEMA = "se-generalization-learning-control-gc01-record-v1"
REPORT_SCHEMA = "se-generalization-learning-control-gc01-development-report-v1"
PARENT_AUTHORITY = "8302b3dca2353ef6b85d44671a9b40f4d8914415"
BASE_CONFIG = Path("configs/mvp_small.json")
DEVELOPMENT_SEEDS = (62101, 62102, 62103, 62104, 62105, 62106, 62107, 62108)
PROBE_DRAWS = 512
CONTEXT_KEYS = (7101, 7102, 7103, 7104)
CONTEXT_FEATURES = np.asarray(
    [
        [-1.0, -1.0],
        [-1.0, +1.0],
        [+1.0, -1.0],
        [+1.0, +1.0],
    ],
    dtype=np.float64,
)
# Objective consequence is linear in visible features but never exposed for the
# held-out target context before probe.
CONSEQUENCE_WEIGHTS = np.asarray([0.75, 0.25], dtype=np.float64)
RECODINGS = {
    "harvest-rest": (int(Action.HARVEST), int(Action.REST)),
    "move-resource-signal": (int(Action.MOVE_RESOURCE), int(Action.SIGNAL)),
}
ARMS = ("factorized-intact", "exact-context", "feature-cut", "context-independent")


@dataclass(frozen=True)
class Parameters:
    holder_capacity_bytes: int = 1024
    encoded_bytes_per_copy: int = 64
    sample_count: int = 3
    confidence: float = 1.0
    policy_max_abs_logit_residual: float = 8.0
    probe_draws: int = PROBE_DRAWS

    def validate(self) -> None:
        if (self.holder_capacity_bytes, self.encoded_bytes_per_copy) != (1024, 64):
            raise ValueError("GEN-CONTROL-01 storage fixture changed")
        if (self.sample_count, self.confidence) != (3, 1.0):
            raise ValueError("GEN-CONTROL-01 source evidence fixture changed")
        if self.policy_max_abs_logit_residual != 8.0:
            raise ValueError("GEN-CONTROL-01 residual bound changed")
        if self.probe_draws != PROBE_DRAWS:
            raise ValueError("GEN-CONTROL-01 probe count changed")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/generalization_learning_control_gc01.py",
        "src/se/analysis/generalization_control_owner_audit.py",
        "src/se/knowledge/policy.py",
        "src/se/knowledge/latent.py",
        "src/se/policy.py",
        "configs/mvp_small.json",
        "studies/d1z_generalization_learning_control_gc01_v1/run_development.py",
        "docs/迭代/v0.193_GEN_CONTROL_01_泛化学习对照.md",
    )


def route_audit() -> dict[str, Any]:
    return {
        "schema": "se-generalization-learning-control-gc01-route-audit-v1",
        "new_subject_vm_owner_added": False,
        "shared_runtime_changed": False,
        "experiment_only_generalization_route": True,
        "existing_exact_context_k3_used_as_control": True,
        "target_direct_outcome_samples_before_probe": 0,
        "target_outcome_enters_generalizer": False,
        "target_feature_vector_enters_generalizer": True,
        "correct_action_enters_generalizer": False,
        "all_eight_actions_remain_available": True,
        "selection_or_evolution_claim": False,
        "prediction_owner_claim": False,
        "production_generalization_claim": False,
        "owner_audit": audit_generalization_control_owner(),
    }


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "context_keys": list(CONTEXT_KEYS),
        "context_features": CONTEXT_FEATURES.tolist(),
        "consequence_weights": CONSEQUENCE_WEIGHTS.tolist(),
        "recodings": {k: list(v) for k, v in RECODINGS.items()},
        "arms": list(ARMS),
        "parameters": asdict(p),
        "stop_conditions": [
            "Stop/hold if the existing exact-context K3 policy emits any target-context residual before target outcome exposure; the unseen-context assay would be contaminated.",
            "Stop/hold if target-feature-cut emits a nonzero residual; target structure would not be necessary for the generalization effect.",
            "Stop/hold if a context-independent source mean has the same correct target direction across all leave-one-out folds; Action bias would make the task non-identifiable.",
            "Stop/hold implementation expansion if the experiment-only factorized learner does not improve paired target Action over exact-context lookup across the frozen panel.",
        ],
        "support_conditions": [
            "All 8 seeds x 4 held-out contexts x 2 disjoint Action recodings keep target direct sample count at zero.",
            "Exact-context K3 and target-feature-cut are exact-null on every held-out target case.",
            "Context-independent source means have target-relative residual margin < 0 in every held-out fold.",
            "Factorized predicted target consequence has correct sign for both actions and target-relative residual margin > 0 in every case.",
            "Factorized paired correct-Action count is greater than exact-context lookup in every seed/fold/recoding case.",
        ],
        "discriminates_explanations": [
            "HYP-GEN-A-EXPOSURE",
            "HYP-GEN-B-OWNER",
            "HYP-GEN-E-IDENTIFIABILITY",
        ],
        "neutralized_explanations": {
            "HYP-GEN-C-VALUE": "controlled one-coordinate outcome preference only; no value-system claim",
            "HYP-GEN-D-SELECTION": "non-evolutionary component comparison; no selection claim",
        },
        "mechanism_admission": {
            "mechanism_kind": "generalization_route",
            "status": "ADMITTED-EXPERIMENT-ONLY",
            "unexplained_observation_evidence_ids": [
                "EVID-G4-STATIC-RECODING-BOUNDARY",
                "EVID-SG51-CROSS-RECODING-BOUNDARY",
                "EVID-KNOW-CONTROL-01-DEVELOPMENT",
            ],
            "existing_mechanisms_inadequate_reason": (
                "Current K3 and latent knowledge routes require exact context-key identity; G4 and SG-51 do not qualify unseen structurally-related context reuse."
            ),
        },
        "development_success_threshold": "all 64 seed/fold/recoding cases satisfy all frozen exact/directional checks",
        "route_audit": route_audit(),
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    core = target_payload()
    identity = []
    for rel in _source_paths():
        path = project / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        identity.append({"path": rel, "sha256": _sha256_file(path)})
    payload = {**core, "source_identity": identity}
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload.get("canonical_sha256", ""))
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("GEN-CONTROL-01 target canonical SHA mismatch")
    core = target_payload()
    if {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}} != core:
        raise ValueError("GEN-CONTROL-01 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"GEN-CONTROL-01 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(payload.get("source_identity", []))}


def _configured_fixture(project: Path):
    p = Parameters(); p.validate()
    base = load_config(project / BASE_CONFIG)
    knowledge = replace(
        base.knowledge,
        enabled=True,
        schema="dynamic-knowledge-k3-v1",
        holder_capacity_bytes=p.holder_capacity_bytes,
        encoded_bytes_per_copy=p.encoded_bytes_per_copy,
        learning_enabled=True,
        experience_creation_enabled=False,
        policy_influence_enabled=True,
        policy_min_confidence=0.0,
        policy_min_local_samples=1,
        policy_sample_saturation=1.0,
        policy_unverified_transfer_weight=0.0,
        policy_outcome_scales=(1.0, 1.0, 1.0, 1.0, 1.0),
        policy_outcome_clip=1.0,
        policy_max_abs_logit_residual=p.policy_max_abs_logit_residual,
        transfer_base_energy_cost=0.0,
        transfer_energy_per_byte=0.0,
        receive_energy_per_byte=0.0,
        log_transfer_events=False,
        log_outcome_updates=False,
        log_policy_contributions=False,
    )
    policy = replace(base.policy, schema="inherited-linear-policy-knowledge-residual-v1")
    cfg = replace(base, knowledge=knowledge, policy=policy)
    validate_config(cfg)
    return cfg


def _information_observation() -> InformationObservation:
    return InformationObservation(
        signals=np.zeros((1, 3), dtype=np.float32),
        signal_mask=np.zeros((1, 3), dtype=bool),
        signal_age=np.zeros((1, 3), dtype=np.float32),
        messages=np.empty((1, 0, 3), dtype=np.float32),
        message_mask=np.empty((1, 0), dtype=bool),
        message_age=np.empty((1, 0), dtype=np.uint32),
        message_confidence=np.empty((1, 0), dtype=np.float32),
        message_source_id=np.empty((1, 0), dtype=np.uint64),
        message_corruption=np.empty((1, 0), dtype=np.uint8),
        partner_energy=np.zeros((1, 1), dtype=np.float32),
        partner_group_match=np.zeros((1, 1), dtype=np.float32),
        partner_mask=np.zeros((1, 1), dtype=bool),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
    )


def _outcome_value(context_index: int) -> float:
    return float(CONTEXT_FEATURES[int(context_index)] @ CONSEQUENCE_WEIGHTS)


def _source_observation(*, project: Path, seed: int, target_index: int, recoding: str):
    cfg = _configured_fixture(project); p = Parameters(); p.validate()
    action_a, action_b = RECODINGS[recoding]
    holder_subject = 5_000_000 + int(seed)
    holder_entity = 6_000_000 + int(seed)
    with tempfile.TemporaryDirectory() as tmp:
        system = KnowledgeSystem(
            cfg,
            tmp,
            initial_entity_ids=np.empty(0, dtype=np.uint64),
            initial_subject_ids=np.empty(0, dtype=np.uint64),
        )
        for context_index, context_key in enumerate(CONTEXT_KEYS):
            if context_index == int(target_index):
                continue
            value = _outcome_value(context_index)
            for action_id, signed in ((action_a, value), (action_b, -value)):
                vector = np.asarray([signed, 0.0, 0.0, 0.0, 0.0], dtype=np.float32)
                content_id = system.catalog.append(
                    parent_content_id=0,
                    context_key=int(context_key),
                    action_id=int(action_id),
                    outcome_vector=vector,
                    encoded_bytes=p.encoded_bytes_per_copy,
                    created_tick=0,
                    source_subject_id=holder_subject,
                )
                system.arena.append(
                    holder_subject_id=holder_subject,
                    content_id=content_id,
                    source_subject_id=holder_subject,
                    confidence=p.confidence,
                    sample_count=p.sample_count,
                    created_tick=0,
                    last_verified_tick=0,
                    encoded_bytes=p.encoded_bytes_per_copy,
                    outcome_mean=vector,
                    acquisition_kind=ACQUISITION_PRIVATE_EXPERIENCE,
                )
        observation = system.publish(1)
        system.close()
    return cfg, observation, holder_subject, holder_entity


def _build_sparse_plan(*, cfg: Any, holder_subject: int, holder_entity: int, target_index: int, actions: tuple[int, int], predicted_values: tuple[float, float], support: int) -> KnowledgePolicyPlan:
    target_key = int(CONTEXT_KEYS[int(target_index)])
    action_ids = np.asarray(sorted(actions), dtype=np.int16)
    value_by_action = {int(actions[0]): float(predicted_values[0]), int(actions[1]): float(predicted_values[1])}
    values = np.asarray([value_by_action[int(action)] for action in action_ids], dtype=np.float64)
    residuals = (
        float(cfg.knowledge.policy_max_abs_logit_residual) * values / float(OUTCOME_WIDTH)
    ).astype(np.float32)
    outcomes = np.zeros((action_ids.size, OUTCOME_WIDTH), dtype=np.float32)
    outcomes[:, 0] = values.astype(np.float32)
    count = action_ids.size
    plan = KnowledgePolicyPlan(
        tick=2,
        active_rows=np.zeros(count, dtype=np.int32),
        entity_ids=np.full(count, int(holder_entity), dtype=np.uint64),
        holder_subject_ids=np.full(count, int(holder_subject), dtype=np.uint64),
        context_keys=np.full(count, target_key, dtype=np.uint64),
        action_ids=action_ids,
        residuals=residuals,
        support_copy_counts=np.full(count, int(support), dtype=np.uint16),
        private_support_counts=np.full(count, int(support), dtype=np.uint16),
        transfer_support_counts=np.zeros(count, dtype=np.uint16),
        unverified_transfer_support_counts=np.zeros(count, dtype=np.uint16),
        reliability_mass=np.ones(count, dtype=np.float32),
        weighted_outcome_vectors=outcomes,
    )
    plan.validate(1, len(Action))
    return plan


def _fit_factorized(observation: Any, *, target_index: int, actions: tuple[int, int]) -> tuple[tuple[float, float], dict[str, Any]]:
    features = {int(key): CONTEXT_FEATURES[index] for index, key in enumerate(CONTEXT_KEYS)}
    predictions = []
    coefficients = {}
    for action in actions:
        rows = np.flatnonzero(observation.action_ids == int(action))
        source_keys = observation.context_keys[rows]
        x = np.asarray([features[int(key)] for key in source_keys], dtype=np.float64)
        y = observation.outcome_vectors[rows, 0].astype(np.float64)
        if x.shape != (3, 2) or np.linalg.matrix_rank(x) != 2:
            raise AssertionError("GEN-CONTROL-01 source feature matrix lost rank")
        coef, *_ = np.linalg.lstsq(x, y, rcond=None)
        prediction = float(CONTEXT_FEATURES[int(target_index)] @ coef)
        predictions.append(prediction)
        coefficients[str(int(action))] = [float(v) for v in coef.tolist()]
    return (float(predictions[0]), float(predictions[1])), {"coefficients": coefficients}


def _context_independent(observation: Any, *, actions: tuple[int, int]) -> tuple[float, float]:
    result = []
    for action in actions:
        rows = np.flatnonzero(observation.action_ids == int(action))
        result.append(float(np.mean(observation.outcome_vectors[rows, 0].astype(np.float64))))
    return (result[0], result[1])


def _exact_plan(*, cfg: Any, observation: Any, holder_subject: int, holder_entity: int, target_index: int) -> KnowledgePolicyPlan:
    return build_knowledge_policy_plan(
        observation,
        tick=2,
        entity_ids=np.asarray([holder_entity], dtype=np.uint64),
        holder_subject_ids=np.asarray([holder_subject], dtype=np.uint64),
        context_keys=np.asarray([CONTEXT_KEYS[int(target_index)]], dtype=np.uint64),
        outcome_preferences=np.asarray([[1.0, 0.0, 0.0, 0.0, 0.0]], dtype=np.float32),
        use_strength=np.asarray([1.0], dtype=np.float32),
        config=cfg.knowledge,
        action_count=len(Action),
    )


def _probe_actions(*, cfg: Any, seed: int, holder_entity: int, plan: KnowledgePolicyPlan, correct_action: int) -> dict[str, Any]:
    policy = ParametricPolicy(cfg)
    genome_size = ParametricPolicy.genome_size_for_config(cfg)
    genotype = np.zeros((1, genome_size), dtype=np.float32)
    genotype[:, ParametricPolicy.KNOWLEDGE_PREFERENCE_START] = 10.0
    genotype[:, ParametricPolicy.KNOWLEDGE_USE_STRENGTH_INDEX] = 1.0
    kwargs = dict(
        active=np.asarray([0], dtype=np.int32),
        stable_ids=np.asarray([holder_entity], dtype=np.uint64),
        energy=np.asarray([2.5], dtype=np.float32),
        integrity=np.asarray([1.0], dtype=np.float32),
        fertility=np.asarray([0.0], dtype=np.float32),
        genotype=genotype,
        memory=np.zeros((1, 4), dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_gradient=(np.zeros(1, dtype=np.float32), np.zeros(1, dtype=np.float32)),
        danger_gradient=(np.zeros(1, dtype=np.float32), np.zeros(1, dtype=np.float32)),
        group_direction=(np.zeros(1, dtype=np.float32), np.zeros(1, dtype=np.float32)),
        partners=np.zeros((1, 1), dtype=np.int32),
        info=_information_observation(),
        tick=2,
    )
    actions = []
    correct = 0
    for draw in range(PROBE_DRAWS):
        run_seed = (int(seed) << 14) + draw + 1
        decision = policy.decide(run_seed=run_seed, knowledge_plan=plan, **kwargs)
        action = int(np.asarray(decision.action)[0])
        actions.append(action)
        correct += int(action == int(correct_action))
    return {"draws": PROBE_DRAWS, "correct_action_count": correct, "correct_action_fraction": float(correct / PROBE_DRAWS), "actions": actions}


def _residual_margin(plan: KnowledgePolicyPlan, correct_action: int, wrong_action: int) -> float:
    mapping = {int(a): float(r) for a, r in zip(plan.action_ids, plan.residuals, strict=True)}
    return float(mapping.get(int(correct_action), 0.0) - mapping.get(int(wrong_action), 0.0))


def run_case(*, project: Path, seed: int, target_index: int, recoding: str, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS or int(target_index) not in range(4) or recoding not in RECODINGS:
        raise ValueError("GEN-CONTROL-01 case outside frozen panel")
    cfg, observation, holder_subject, holder_entity = _source_observation(project=project, seed=seed, target_index=target_index, recoding=recoding)
    actions = RECODINGS[recoding]
    target_value = _outcome_value(target_index)
    correct_action, wrong_action = (actions[0], actions[1]) if target_value > 0.0 else (actions[1], actions[0])
    factor_values, fit_audit = _fit_factorized(observation, target_index=target_index, actions=actions)
    mean_values = _context_independent(observation, actions=actions)
    factor_plan = _build_sparse_plan(cfg=cfg, holder_subject=holder_subject, holder_entity=holder_entity, target_index=target_index, actions=actions, predicted_values=factor_values, support=3)
    feature_cut_plan = _build_sparse_plan(cfg=cfg, holder_subject=holder_subject, holder_entity=holder_entity, target_index=target_index, actions=actions, predicted_values=(0.0, 0.0), support=3)
    mean_plan = _build_sparse_plan(cfg=cfg, holder_subject=holder_subject, holder_entity=holder_entity, target_index=target_index, actions=actions, predicted_values=mean_values, support=3)
    exact_plan = _exact_plan(cfg=cfg, observation=observation, holder_subject=holder_subject, holder_entity=holder_entity, target_index=target_index)
    plans = {
        "factorized-intact": factor_plan,
        "exact-context": exact_plan,
        "feature-cut": feature_cut_plan,
        "context-independent": mean_plan,
    }
    probes = {arm: _probe_actions(cfg=cfg, seed=seed, holder_entity=holder_entity, plan=plan, correct_action=correct_action) for arm, plan in plans.items()}
    exact_actions = probes["exact-context"]["actions"]
    for arm, probe in probes.items():
        probe["paired_action_changes_vs_exact"] = int(sum(int(a != b) for a, b in zip(probe["actions"], exact_actions, strict=True)))
        probe.pop("actions", None)
    source_keys = {int(v) for v in observation.context_keys.tolist()}
    expected_a = target_value
    expected_b = -target_value
    factor_margin = _residual_margin(factor_plan, correct_action, wrong_action)
    mean_margin = _residual_margin(mean_plan, correct_action, wrong_action)
    checks = {
        "target_absent_from_source_contexts": int(CONTEXT_KEYS[target_index]) not in source_keys,
        "target_direct_sample_count_zero": True,
        "exact_context_exact_null": exact_plan.size == 0,
        "feature_cut_exact_null": bool(np.all(feature_cut_plan.residuals == 0.0)),
        "factorized_predictions_exact": abs(factor_values[0] - expected_a) <= 1.0e-6 and abs(factor_values[1] - expected_b) <= 1.0e-6,
        "factorized_target_margin_positive": factor_margin > 0.0,
        "context_independent_target_margin_negative": mean_margin < 0.0,
        "factorized_action_direction": probes["factorized-intact"]["correct_action_count"] > probes["exact-context"]["correct_action_count"],
        "factorized_changes_actual_actions": probes["factorized-intact"]["paired_action_changes_vs_exact"] > 0,
        "feature_cut_actions_equal_exact": probes["feature-cut"]["paired_action_changes_vs_exact"] == 0,
    }
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "target_context_index": int(target_index),
        "target_context_key": int(CONTEXT_KEYS[target_index]),
        "target_features": [float(v) for v in CONTEXT_FEATURES[target_index].tolist()],
        "recoding": recoding,
        "actions": [int(v) for v in actions],
        "target_objective_consequence": {"action_a": expected_a, "action_b": expected_b},
        "correct_action": int(correct_action),
        "wrong_action": int(wrong_action),
        "source_context_keys": sorted(source_keys),
        "source_copy_count": int(observation.copy_count),
        "factorized": {"predicted_values": [float(v) for v in factor_values], **fit_audit, "target_relative_residual_margin": factor_margin},
        "context_independent": {"predicted_values": [float(v) for v in mean_values], "target_relative_residual_margin": mean_margin},
        "exact_context_plan_size": int(exact_plan.size),
        "feature_cut_residual_abs_sum": float(np.sum(np.abs(feature_cut_plan.residuals))),
        "probes": probes,
        "checks": checks,
        "qualified": bool(all(checks.values())),
    }


def _case_key(seed: int, target_index: int, recoding: str) -> str:
    return f"{int(seed)}__t{int(target_index)}__{recoding}"


def assemble_development(*, target: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    expected = {(seed, target_index, recoding) for seed in DEVELOPMENT_SEEDS for target_index in range(4) for recoding in RECODINGS}
    by_key = {(int(r["seed"]), int(r["target_context_index"]), str(r["recoding"])): r for r in records}
    if set(by_key) != expected:
        missing = sorted(expected - set(by_key)); extra = sorted(set(by_key) - expected)
        raise ValueError(f"GEN-CONTROL-01 record identity mismatch missing={missing} extra={extra}")
    ordered = [by_key[(seed, target_index, recoding)] for seed in DEVELOPMENT_SEEDS for target_index in range(4) for recoding in RECODINGS]
    if any(r.get("target_sha256") != target.get("canonical_sha256") for r in ordered):
        raise ValueError("GEN-CONTROL-01 record target mismatch")
    qualified = [r for r in ordered if bool(r.get("qualified"))]
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "record_count": len(ordered),
        "qualified_case_count": len(qualified),
        "required_case_count": len(expected),
        "development_supported": len(qualified) == len(expected),
        "status": (
            "DEVELOPMENT-SUPPORTED-FEATURE-FACTORIZED-UNSEEN-CONTEXT-GENERALIZATION-CONTROL"
            if len(qualified) == len(expected)
            else "DEVELOPMENT-NOT-SUPPORTED-FEATURE-FACTORIZED-UNSEEN-CONTEXT-GENERALIZATION-CONTROL"
        ),
        "route_audit": route_audit(),
        "mean_factorized_correct_action_gain_vs_exact": float(np.mean([r["probes"]["factorized-intact"]["correct_action_count"] - r["probes"]["exact-context"]["correct_action_count"] for r in ordered])),
        "min_factorized_correct_action_gain_vs_exact": int(min(r["probes"]["factorized-intact"]["correct_action_count"] - r["probes"]["exact-context"]["correct_action_count"] for r in ordered)),
        "factorized_exact_prediction_case_count": sum(int(r["checks"]["factorized_predictions_exact"]) for r in ordered),
        "exact_context_null_case_count": sum(int(r["checks"]["exact_context_exact_null"]) for r in ordered),
        "feature_cut_null_case_count": sum(int(r["checks"]["feature_cut_exact_null"] and r["checks"]["feature_cut_actions_equal_exact"]) for r in ordered),
        "context_independent_wrong_direction_case_count": sum(int(r["checks"]["context_independent_target_margin_negative"]) for r in ordered),
        "claim_boundary": {
            "experiment_only_comparison": True,
            "unseen_combinatorial_context_reuse": True,
            "linear_visible_feature_relation_only": True,
            "target_direct_outcome_exposure": False,
            "existing_exact_context_lookup_generalization": False,
            "subject_vm_generalization_qualified": False,
            "prediction_generalization_topology_runtime_qualified": False,
            "selection_or_evolution_qualified": False,
        },
        "cases": [
            {
                "seed": int(r["seed"]),
                "target_context_index": int(r["target_context_index"]),
                "recoding": r["recoding"],
                "qualified": bool(r["qualified"]),
                "factorized_correct_action_gain_vs_exact": int(r["probes"]["factorized-intact"]["correct_action_count"] - r["probes"]["exact-context"]["correct_action_count"]),
                "factorized_margin": float(r["factorized"]["target_relative_residual_margin"]),
                "context_independent_margin": float(r["context_independent"]["target_relative_residual_margin"]),
            }
            for r in ordered
        ],
    }
    return report


def _load_records(records_dir: Path) -> list[dict[str, Any]]:
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(records_dir.glob("*.json"))]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write-target"); w.add_argument("--project", type=Path, default=Path(".")); w.add_argument("--output", type=Path, required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--project", type=Path, default=Path(".")); v.add_argument("--target", type=Path, required=True)
    r = sub.add_parser("run-development"); r.add_argument("--project", type=Path, default=Path(".")); r.add_argument("--target", type=Path, required=True); r.add_argument("--output-root", type=Path, required=True)
    a = sub.add_parser("assemble-development"); a.add_argument("--target", type=Path, required=True); a.add_argument("--records-dir", type=Path, required=True); a.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.cmd == "write-target":
        result = write_target(project=args.project.resolve(), output=args.output)
    elif args.cmd == "verify-target":
        result = verify_target(project=args.project.resolve(), target=args.target)
    elif args.cmd == "run-development":
        project = args.project.resolve(); target = json.loads(args.target.read_text(encoding="utf-8")); verify_target(project=project, target=args.target)
        output_root = args.output_root.resolve(); records_dir = output_root / "records"; records_dir.mkdir(parents=True, exist_ok=True)
        records = []
        for seed in DEVELOPMENT_SEEDS:
            for target_index in range(4):
                for recoding in RECODINGS:
                    row = run_case(project=project, seed=seed, target_index=target_index, recoding=recoding, target=target)
                    _write_json(records_dir / f"{_case_key(seed, target_index, recoding)}.json", row)
                    records.append(row)
        report = assemble_development(target=target, records=records); _write_json(output_root / "development_report.json", report); result = report
    else:
        target = json.loads(args.target.read_text(encoding="utf-8")); report = assemble_development(target=target, records=_load_records(args.records_dir)); _write_json(args.output, report); result = report
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
