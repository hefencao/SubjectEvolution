from __future__ import annotations

from pathlib import Path

from se.analysis.knowledge_control_owner_audit import audit_knowledge_control_owner
from se.experiments import knowledge_propagation_control_kc01 as kc01

ROOT = Path(__file__).resolve().parents[1]


def test_owner_audit_reuses_existing_route_without_new_runtime_owner() -> None:
    audit = audit_knowledge_control_owner()
    assert audit["transfer_plan_owner_present"]
    assert audit["transfer_commit_owner_present"]
    assert audit["local_outcome_commit_owner_present"]
    assert audit["published_observation_owner_present"]
    assert audit["knowledge_policy_builder_present"]
    assert audit["subject_vm_and_legacy_knowledge_residual_mutually_exclusive"]
    assert audit["new_runtime_owner_required"] is False


def test_target_is_stop_first_existing_route_development() -> None:
    target = kc01.target_payload()
    assert target["evidence_class"] == "DEVELOPMENT"
    assert target["formal_evidence"] is False
    assert target["stop_conditions"]
    assert target["support_conditions"]
    assert target["discriminates_explanations"] == [
        "HYP-NEXT-A-EXPOSURE",
        "HYP-NEXT-B-OWNER",
        "HYP-NEXT-E-IDENTIFIABILITY",
    ]
    assert target["route_audit"]["existing_legacy_knowledge_route_reused"] is True
    assert target["route_audit"]["new_runtime_owner_added"] is False


def test_single_seed_propagation_control_has_exact_leakage_controls() -> None:
    target = {**kc01.target_payload(), "canonical_sha256": "test-target"}
    row = kc01.run_record(project=ROOT, seed=kc01.DEVELOPMENT_SEEDS[0], target=target)
    assert row["qualified"]
    assert all(row["checks"].values())
    assert row["arms"]["transfer-intact"]["receiver_direct_sample_count"] == 0
    assert row["arms"]["transfer-intact"]["harvest_residual"] > 0
    assert row["arms"]["negative-transfer"]["harvest_residual"] < 0
    assert row["arms"]["transfer-cut"]["plan_size"] == 0
    assert row["arms"]["context-mismatch"]["plan_size"] == 0
    assert row["arms"]["context-mismatch"]["probe"]["paired_action_changes_vs_cut"] == 0
