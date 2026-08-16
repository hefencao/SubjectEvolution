"""KNOW-CONTROL-01: existing-route knowledge propagation comparison control.

This is a bounded component-development assay, not a new cognition route and
not a SubjectVM migration.  It reuses the already implemented legacy
KnowledgeSystem/K3 knowledge-policy baseline to ask whether a recipient with no
direct outcome experience can receive a transferred local consequence copy and
show a matching ordinary Action-policy change.

The controlled donor knowledge fixture isolates propagation from acquisition.
SubjectVM is not enabled in this assay because policy explicitly rejects two
simultaneous optional action-residual owners.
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

from ..analysis.knowledge_control_owner_audit import audit_knowledge_control_owner
from ..cfg import load_config, validate_config
from ..information import InformationObservation
from ..knowledge import (
    ACQUISITION_PRIVATE_EXPERIENCE,
    KnowledgeSystem,
    KnowledgeTransferPlan,
)
from ..knowledge.policy import KnowledgePolicyPlan, build_knowledge_policy_plan
from ..policy import Action, ParametricPolicy
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "KNOW-CONTROL-01"
TARGET_SCHEMA = "se-knowledge-propagation-control-kc01-target-v1"
RECORD_SCHEMA = "se-knowledge-propagation-control-kc01-record-v1"
REPORT_SCHEMA = "se-knowledge-propagation-control-kc01-development-report-v1"
PARENT_AUTHORITY = "200042b55f39d63b9fba86e1bae9e083faa9195f"
BASE_CONFIG = Path("configs/mvp_small.json")
DEVELOPMENT_SEEDS = (61101, 61102, 61103, 61104, 61105, 61106, 61107, 61108)
ARMS = ("transfer-intact", "transfer-cut", "context-mismatch", "negative-transfer")
CONTEXT_KEY = 7
MISMATCH_CONTEXT_KEY = 8
DONOR_ACTION = int(Action.HARVEST)
PROBE_DRAWS = 512


@dataclass(frozen=True)
class Parameters:
    holder_capacity_bytes: int = 256
    encoded_bytes_per_copy: int = 64
    donor_confidence: float = 0.8
    donor_sample_count: int = 3
    policy_unverified_transfer_weight: float = 0.25
    transfer_base_energy_cost: float = 0.002
    transfer_energy_per_byte: float = 1.0e-5
    receive_energy_per_byte: float = 5.0e-6
    policy_max_abs_logit_residual: float = 1.0
    probe_draws: int = PROBE_DRAWS

    def validate(self) -> None:
        if self.holder_capacity_bytes != 256 or self.encoded_bytes_per_copy != 64:
            raise ValueError("KNOW-CONTROL-01 storage fixture changed")
        if (self.donor_confidence, self.donor_sample_count) != (0.8, 3):
            raise ValueError("KNOW-CONTROL-01 donor evidence fixture changed")
        if self.policy_unverified_transfer_weight != 0.25:
            raise ValueError("KNOW-CONTROL-01 transferred-copy discount changed")
        if (
            self.transfer_base_energy_cost,
            self.transfer_energy_per_byte,
            self.receive_energy_per_byte,
        ) != (0.002, 1.0e-5, 5.0e-6):
            raise ValueError("KNOW-CONTROL-01 transfer-cost fixture changed")
        if self.probe_draws != PROBE_DRAWS:
            raise ValueError("KNOW-CONTROL-01 paired probe count changed")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/knowledge_propagation_control_kc01.py",
        "src/se/analysis/knowledge_control_owner_audit.py",
        "src/se/knowledge/system.py",
        "src/se/knowledge/policy.py",
        "src/se/policy.py",
        "configs/mvp_small.json",
        "studies/d1z_knowledge_propagation_control_kc01_v1/run_development.py",
        "docs/迭代/v0.193_KNOW_CONTROL_01_知识传播对照.md",
    )


def route_audit() -> dict[str, Any]:
    owner = audit_knowledge_control_owner()
    return {
        "schema": "se-knowledge-propagation-control-kc01-route-audit-v1",
        "new_runtime_owner_added": False,
        "new_middleware_added": False,
        "existing_legacy_knowledge_route_reused": True,
        "subject_vm_enabled_in_control": False,
        "simultaneous_optional_action_residual_owners": False,
        "recipient_direct_feedback_before_probe": False,
        "controlled_donor_knowledge_fixture": True,
        "knowledge_acquisition_claim": False,
        "knowledge_propagation_claim_scope": "exact-context transferred-copy -> legacy knowledge-policy residual -> ordinary Action comparison",
        "generalization_claim": False,
        "selection_claim": False,
        "owner_audit": owner,
    }


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "arms": list(ARMS),
        "parameters": asdict(p),
        "stop_conditions": [
            "Stop new knowledge-route invention if the existing legacy route can commit a transferred copy and causally alter recipient Action without recipient direct outcome exposure.",
            "Stop/hold the propagation-control route if transfer-cut or context-mismatch produces the same nonzero residual as intact transfer, because transfer-specific identifiability would be absent.",
            "Stop/hold if the recipient has any direct outcome sample before the probe; that would confound propagation with private feedback learning.",
        ],
        "support_conditions": [
            "All 8 fresh identity/draw seeds commit exactly one intact transfer with positive sender and receiver energy cost.",
            "All intact recipients remain sample_count=0 before probe yet publish one unverified transferred support copy.",
            "Positive transferred content yields positive HARVEST residual and higher paired HARVEST selections than transfer-cut.",
            "Negative transferred content yields negative HARVEST residual and lower paired HARVEST selections than transfer-cut.",
            "Transfer-cut and context-mismatch remain exact-null and context-mismatch paired actions equal transfer-cut.",
        ],
        "discriminates_explanations": [
            "HYP-NEXT-A-EXPOSURE",
            "HYP-NEXT-B-OWNER",
            "HYP-NEXT-E-IDENTIFIABILITY",
        ],
        "neutralized_explanations": {
            "HYP-NEXT-C-VALUE": "controlled one-coordinate recipient preference fixture; no general value-system claim",
            "HYP-NEXT-D-SELECTION": "no evolution/selection is used in this component propagation assay",
        },
        "development_success_threshold": "all 8 seeds satisfy all exact/directional checks; no minimum effect-size threshold",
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
    if _canonical_sha256({k: v for k, v in payload.items() if k != "canonical_sha256"}) != canonical:
        raise ValueError("KNOW-CONTROL-01 target canonical SHA mismatch")
    core = target_payload()
    if {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}} != core:
        raise ValueError("KNOW-CONTROL-01 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"KNOW-CONTROL-01 frozen source changed: {row['path']}")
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
        experience_creation_requires_free_capacity=True,
        verification_energy_cost=0.0,
        policy_influence_enabled=True,
        policy_min_confidence=0.0,
        policy_min_local_samples=1,
        policy_sample_saturation=1.0,
        policy_unverified_transfer_weight=p.policy_unverified_transfer_weight,
        policy_outcome_scales=(1.0, 1.0, 1.0, 1.0, 1.0),
        policy_outcome_clip=1.0,
        policy_max_abs_logit_residual=p.policy_max_abs_logit_residual,
        transfer_base_energy_cost=p.transfer_base_energy_cost,
        transfer_energy_per_byte=p.transfer_energy_per_byte,
        receive_energy_per_byte=p.receive_energy_per_byte,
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


def _arm_plan(*, project: Path, seed: int, arm: str) -> tuple[KnowledgePolicyPlan, dict[str, Any]]:
    if arm not in ARMS:
        raise ValueError(f"unknown KNOW-CONTROL-01 arm: {arm}")
    cfg = _configured_fixture(project)
    p = Parameters(); p.validate()
    sender_subject = 1_000_000 + int(seed)
    receiver_subject = 2_000_000 + int(seed)
    sender_entity = 3_000_000 + int(seed)
    receiver_entity = 4_000_000 + int(seed)
    sign = -1.0 if arm == "negative-transfer" else 1.0
    transfer_enabled = arm != "transfer-cut"
    probe_context = MISMATCH_CONTEXT_KEY if arm == "context-mismatch" else CONTEXT_KEY

    with tempfile.TemporaryDirectory() as tmp:
        system = KnowledgeSystem(
            cfg,
            tmp,
            initial_entity_ids=np.empty(0, dtype=np.uint64),
            initial_subject_ids=np.empty(0, dtype=np.uint64),
        )
        content_id = system.catalog.append(
            parent_content_id=0,
            context_key=CONTEXT_KEY,
            action_id=DONOR_ACTION,
            outcome_vector=np.asarray([sign, 0.0, 0.0, 0.0, 0.0], dtype=np.float32),
            encoded_bytes=p.encoded_bytes_per_copy,
            created_tick=0,
            source_subject_id=sender_subject,
        )
        source_copy_id = system.arena.append(
            holder_subject_id=sender_subject,
            content_id=content_id,
            source_subject_id=sender_subject,
            confidence=p.donor_confidence,
            sample_count=p.donor_sample_count,
            created_tick=0,
            last_verified_tick=0,
            encoded_bytes=p.encoded_bytes_per_copy,
            outcome_mean=np.asarray([sign, 0.0, 0.0, 0.0, 0.0], dtype=np.float32),
            acquisition_kind=ACQUISITION_PRIVATE_EXPERIENCE,
        )
        energy = np.asarray([2.0, 2.0], dtype=np.float32)
        energy_before = energy.copy()
        transfer_committed = 0
        if transfer_enabled:
            transfer = KnowledgeTransferPlan(
                tick=1,
                sender_entity_indices=np.asarray([0], dtype=np.int32),
                receiver_entity_indices=np.asarray([1], dtype=np.int32),
                sender_subject_ids=np.asarray([sender_subject], dtype=np.uint64),
                receiver_subject_ids=np.asarray([receiver_subject], dtype=np.uint64),
                source_subject_ids=np.asarray([sender_subject], dtype=np.uint64),
                source_copy_ids=np.asarray([source_copy_id], dtype=np.uint64),
                content_ids=np.asarray([content_id], dtype=np.uint64),
                encoded_bytes=np.asarray([p.encoded_bytes_per_copy], dtype=np.uint32),
                delivered=np.asarray([True]),
                corrupted=np.asarray([False]),
                source_outcome_vectors=np.asarray([[sign, 0.0, 0.0, 0.0, 0.0]], dtype=np.float32),
                source_confidences=np.asarray([p.donor_confidence], dtype=np.float32),
                source_sample_counts=np.asarray([p.donor_sample_count], dtype=np.uint32),
            )
            stats = system.commit_transfers(
                transfer,
                energy=energy,
                alive=np.asarray([True, True]),
            )
            transfer_committed = int(stats.transfer_committed)
        observation = system.publish(2)
        plan = build_knowledge_policy_plan(
            observation,
            tick=2,
            entity_ids=np.asarray([receiver_entity], dtype=np.uint64),
            holder_subject_ids=np.asarray([receiver_subject], dtype=np.uint64),
            context_keys=np.asarray([probe_context], dtype=np.uint64),
            outcome_preferences=np.asarray([[1.0, 0.0, 0.0, 0.0, 0.0]], dtype=np.float32),
            use_strength=np.asarray([1.0], dtype=np.float32),
            config=cfg.knowledge,
            action_count=len(Action),
        )
        receiver_rows = np.asarray(system.arena.rows_for_holder(receiver_subject), dtype=np.int64)
        receiver_samples = int(np.sum(system.arena.sample_count[receiver_rows])) if receiver_rows.size else 0
        receiver_copy_count = int(receiver_rows.size)
        residual = 0.0
        transfer_support = 0
        unverified_support = 0
        if plan.size:
            matches = np.flatnonzero(plan.action_ids == DONOR_ACTION)
            if matches.size:
                idx = int(matches[0])
                residual = float(plan.residuals[idx])
                transfer_support = int(plan.transfer_support_counts[idx])
                unverified_support = int(plan.unverified_transfer_support_counts[idx])
        audit = {
            "sender_subject_id": sender_subject,
            "receiver_subject_id": receiver_subject,
            "sender_entity_id": sender_entity,
            "receiver_entity_id": receiver_entity,
            "donor_outcome_sign": sign,
            "probe_context": probe_context,
            "transfer_committed": transfer_committed,
            "receiver_copy_count": receiver_copy_count,
            "receiver_direct_sample_count": receiver_samples,
            "sender_energy_cost": float(energy_before[0] - energy[0]),
            "receiver_energy_cost": float(energy_before[1] - energy[1]),
            "plan_size": int(plan.size),
            "harvest_residual": residual,
            "transfer_support_count": transfer_support,
            "unverified_transfer_support_count": unverified_support,
        }
        system.close()
        return plan, audit


def _probe_actions(*, project: Path, seed: int, plan: KnowledgePolicyPlan) -> dict[str, Any]:
    cfg = _configured_fixture(project)
    policy = ParametricPolicy(cfg)
    genome_size = ParametricPolicy.genome_size_for_config(cfg)
    genotype = np.zeros((1, genome_size), dtype=np.float32)
    genotype[:, ParametricPolicy.KNOWLEDGE_PREFERENCE_START] = 10.0
    genotype[:, ParametricPolicy.KNOWLEDGE_USE_STRENGTH_INDEX] = 1.0
    receiver_entity = np.asarray([4_000_000 + int(seed)], dtype=np.uint64)
    active = np.asarray([0], dtype=np.int32)
    kwargs = dict(
        active=active,
        stable_ids=receiver_entity,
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
    actions: list[int] = []
    harvest_count = 0
    for draw in range(PROBE_DRAWS):
        run_seed = (int(seed) << 12) + draw + 1
        decision = policy.decide(run_seed=run_seed, knowledge_plan=plan, **kwargs)
        action = int(np.asarray(decision.action)[0])
        actions.append(action)
        harvest_count += int(action == DONOR_ACTION)
    return {
        "draws": PROBE_DRAWS,
        "harvest_count": harvest_count,
        "harvest_fraction": float(harvest_count / PROBE_DRAWS),
        "actions": actions,
    }


def run_record(*, project: Path, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS:
        raise ValueError("KNOW-CONTROL-01 seed outside frozen development panel")
    arms: dict[str, Any] = {}
    plans: dict[str, KnowledgePolicyPlan] = {}
    for arm in ARMS:
        plan, audit = _arm_plan(project=project, seed=int(seed), arm=arm)
        plans[arm] = plan
        arms[arm] = {**audit, "probe": _probe_actions(project=project, seed=int(seed), plan=plan)}
    cut_actions = arms["transfer-cut"]["probe"]["actions"]
    for arm in ("transfer-intact", "context-mismatch", "negative-transfer"):
        actions = arms[arm]["probe"]["actions"]
        arms[arm]["probe"]["paired_action_changes_vs_cut"] = int(
            sum(int(a != b) for a, b in zip(actions, cut_actions, strict=True))
        )
    checks = {
        "intact_transfer_committed": arms["transfer-intact"]["transfer_committed"] == 1,
        "intact_transfer_cost_positive": arms["transfer-intact"]["sender_energy_cost"] > 0.0 and arms["transfer-intact"]["receiver_energy_cost"] > 0.0,
        "intact_recipient_has_no_direct_feedback": arms["transfer-intact"]["receiver_direct_sample_count"] == 0,
        "intact_transferred_support_present": arms["transfer-intact"]["transfer_support_count"] == 1 and arms["transfer-intact"]["unverified_transfer_support_count"] == 1,
        "intact_positive_residual": arms["transfer-intact"]["harvest_residual"] > 0.0,
        "transfer_cut_exact_null": arms["transfer-cut"]["plan_size"] == 0 and arms["transfer-cut"]["harvest_residual"] == 0.0 and arms["transfer-cut"]["receiver_copy_count"] == 0,
        "context_mismatch_exact_null": arms["context-mismatch"]["plan_size"] == 0 and arms["context-mismatch"]["harvest_residual"] == 0.0,
        "context_mismatch_actions_equal_cut": arms["context-mismatch"]["probe"]["actions"] == cut_actions,
        "negative_transfer_negative_residual": arms["negative-transfer"]["harvest_residual"] < 0.0,
        "intact_action_direction": arms["transfer-intact"]["probe"]["harvest_count"] > arms["transfer-cut"]["probe"]["harvest_count"],
        "negative_action_direction": arms["negative-transfer"]["probe"]["harvest_count"] < arms["transfer-cut"]["probe"]["harvest_count"],
        "intact_changes_actual_actions": arms["transfer-intact"]["probe"]["paired_action_changes_vs_cut"] > 0,
        "negative_changes_actual_actions": arms["negative-transfer"]["probe"]["paired_action_changes_vs_cut"] > 0,
    }
    for arm in arms.values():
        arm["probe"].pop("actions", None)
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "arms": arms,
        "checks": checks,
        "qualified": bool(all(checks.values())),
    }


def assemble_development(*, target: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    by_seed = {int(row["seed"]): row for row in records}
    missing = sorted(set(DEVELOPMENT_SEEDS) - set(by_seed))
    if missing:
        raise ValueError(f"KNOW-CONTROL-01 missing records: {missing}")
    ordered = [by_seed[seed] for seed in DEVELOPMENT_SEEDS]
    if any(row.get("target_sha256") != target.get("canonical_sha256") for row in ordered):
        raise ValueError("KNOW-CONTROL-01 record target mismatch")
    qualified = [row for row in ordered if bool(row.get("qualified"))]
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "record_count": len(ordered),
        "qualified_seed_count": len(qualified),
        "required_seed_count": len(DEVELOPMENT_SEEDS),
        "development_supported": len(qualified) == len(DEVELOPMENT_SEEDS),
        "status": (
            "DEVELOPMENT-SUPPORTED-EXISTING-KNOWLEDGE-PROPAGATION-CONTROL"
            if len(qualified) == len(DEVELOPMENT_SEEDS)
            else "DEVELOPMENT-NOT-SUPPORTED-KNOWLEDGE-PROPAGATION-CONTROL"
        ),
        "claim_boundary": {
            "existing_legacy_route_only": True,
            "recipient_direct_feedback_before_probe": False,
            "exact_context_transfer_only": True,
            "knowledge_acquisition_qualified": False,
            "generalization_qualified": False,
            "subject_vm_and_knowledge_combined": False,
            "selection_or_evolution_qualified": False,
        },
        "seeds": [
            {
                "seed": int(row["seed"]),
                "qualified": bool(row["qualified"]),
                "checks": row["checks"],
                "positive_harvest_gain_count": int(row["arms"]["transfer-intact"]["probe"]["harvest_count"] - row["arms"]["transfer-cut"]["probe"]["harvest_count"]),
                "negative_harvest_gain_count": int(row["arms"]["negative-transfer"]["probe"]["harvest_count"] - row["arms"]["transfer-cut"]["probe"]["harvest_count"]),
                "positive_residual": float(row["arms"]["transfer-intact"]["harvest_residual"]),
                "negative_residual": float(row["arms"]["negative-transfer"]["harvest_residual"]),
            }
            for row in ordered
        ],
    }
    return report


def _load_records(records_dir: Path) -> list[dict[str, Any]]:
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(records_dir.glob("seed_*.json"))]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    write = sub.add_parser("write-target")
    write.add_argument("--project", type=Path, default=Path("."))
    write.add_argument("--output", type=Path, required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--project", type=Path, default=Path("."))
    verify.add_argument("--target", type=Path, required=True)
    run = sub.add_parser("run-development")
    run.add_argument("--project", type=Path, default=Path("."))
    run.add_argument("--target", type=Path, required=True)
    run.add_argument("--output-root", type=Path, required=True)
    assemble = sub.add_parser("assemble-development")
    assemble.add_argument("--target", type=Path, required=True)
    assemble.add_argument("--records-dir", type=Path, required=True)
    assemble.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    if args.cmd == "write-target":
        result = write_target(project=args.project.resolve(), output=args.output)
    elif args.cmd == "verify-target":
        result = verify_target(project=args.project.resolve(), target=args.target)
    elif args.cmd == "run-development":
        project = args.project.resolve()
        target = json.loads(args.target.read_text(encoding="utf-8"))
        verify_target(project=project, target=args.target)
        output_root = args.output_root.resolve()
        records_dir = output_root / "records"
        records_dir.mkdir(parents=True, exist_ok=True)
        records = []
        for seed in DEVELOPMENT_SEEDS:
            row = run_record(project=project, seed=seed, target=target)
            _write_json(records_dir / f"seed_{seed}.json", row)
            records.append(row)
        report = assemble_development(target=target, records=records)
        _write_json(output_root / "development_report.json", report)
        result = report
    else:
        target = json.loads(args.target.read_text(encoding="utf-8"))
        report = assemble_development(target=target, records=_load_records(args.records_dir))
        _write_json(args.output, report)
        result = report
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
