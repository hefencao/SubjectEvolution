from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import assessor, contract
from studies.knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1 import preflight as v0832


def test_frozen_source_snapshot_matches_v0832_authority() -> None:
    manifest = json.loads(contract.SOURCE_MANIFEST.read_text())
    z = np.load(contract.SOURCE_SNAPSHOT, allow_pickle=False)
    endpoints = np.asarray(z["endpoint_indices"])
    hits = np.asarray(z["owner_hits"])
    assert manifest["eligible_count"] == contract.SOURCE_COUNT == 136
    assert manifest["snapshot_file_sha256"] == contract.file_sha256(contract.SOURCE_SNAPSHOT)
    assert manifest["endpoint_indices_v0832_array_sha256"] == v0832._sha_array(endpoints) == "50344fd2ba2e3bca55d64704870784b7228e0752854abac01c7d02a2f6904588"
    assert manifest["selected_owner_hits_v0832_array_sha256"] == v0832._sha_array(hits) == "822db783b599aa5ff3479ead11041fda15590e42e1b1be40099e125919cf256d"
    assert np.all(hits >= 2)


def test_body_baseline_is_paired_zero_step_nonidentity_payload() -> None:
    manifest = json.loads(contract.BODY_MANIFEST.read_text())
    assert manifest["body_seed"] == contract.BODY_SEED == 834010001
    assert manifest["source_count"] == contract.SOURCE_COUNT
    assert manifest["Simulation_step_calls"] == 0
    assert manifest["fresh_task_outcomes_read"] is False
    assert manifest["body_file_sha256"] == contract.file_sha256(contract.BODY_BASELINE)
    assert "genotype" in manifest["paired_fields"]
    assert "energy" in manifest["paired_fields"]
    assert "physiology_sensor_multiplier" in manifest["paired_fields"]
    assert "entity_id" in manifest["excluded_identity_fields"]
    assert "primary_subject_id" in manifest["excluded_identity_fields"]


def test_fresh_namespace_audit_and_single_use_root() -> None:
    audit = json.loads(contract.FRESH_AUDIT.read_text())
    assert audit["body_baseline_seed"] == contract.BODY_SEED
    assert audit["E_task_seed_range"] == [834110001, 834110136]
    assert audit["F_task_seed_range"] == [834120001, 834120136]
    assert audit["candidate_integer_count"] == 273
    assert all(audit[k] == 0 for k in (
        "head_exact_token_hits", "all_history_exact_token_patch_hits", "worktree_exact_token_hits",
        "external_result_exact_token_content_hits", "external_result_exact_token_path_hits",
    ))
    assert audit["simulation_runs"] == audit["simulation_step_calls"] == audit["fresh_scientific_runs"] == 0
    assert audit["fresh_task_outcomes_read_during_audit"] is False
    assert audit["single_use_result_root_absent_at_audit"] is True
    assert not contract.RESULT_ROOT.exists()


def test_hidden_assignment_exact_balance_and_budgets() -> None:
    rows = [contract.task_assignment(i) for i in range(contract.SOURCE_COUNT)]
    for key in ("E_hidden_X", "F_hidden_Y", "F_fixed_raw_coordinate"):
        assert [sum(row[key] == i for row in rows) for i in range(4)] == [34, 34, 34, 34]
    assert contract.H == 128
    assert contract.H // 4 == 32
    assert contract.TRAINING_STEP_BUDGET == 34816
    assert contract.READOUT_STEP_BUDGET == 2856
    assert contract.TOTAL_STEP_BUDGET == 37672


def test_task_and_current_identity_namespaces_are_frozen_and_disjoint() -> None:
    units = contract.task_units()
    assert len(units) == 272
    assert len({u["task_seed"] for u in units}) == 272
    assert set(contract.E_TASK_SEEDS).isdisjoint(contract.F_TASK_SEEDS)
    e, f = contract.identity_layout("E"), contract.identity_layout("F")
    e_focal = {e["donor_entity_id"], *e["training_entity_ids"], *e["heldout_entity_ids"]}
    f_focal = {f["donor_entity_id"], *f["training_entity_ids"], *f["heldout_entity_ids"]}
    assert e_focal.isdisjoint(f_focal)
    assert set(e["training_entity_ids"]).isdisjoint(e["heldout_entity_ids"])
    assert set(f["training_entity_ids"]).isdisjoint(f["heldout_entity_ids"])
    assert sum(len(u["readout_keys"]) for u in units) == 2856
    assert len({key for u in units for key in u["readout_keys"]}) == 2856


def _arm(key: str, *, cut: bool, observation: dict, opportunity: bool = True, correct: bool = False, token: list[float] | None = None) -> dict:
    return {
        "readout_key": key,
        "cut": cut,
        "observation": observation,
        "opportunity": opportunity,
        "correct_world_outcome": correct,
        "token_capture": {"emitted": token is not None, "token": token or [0.0] * 24},
    }


def test_post_readout_requires_exact_intact_cut_observation_surface() -> None:
    obs = {"partner_entity_ids": [9, 10], "partner_mask": [True, True], "partner_energy": [0.2, 0.8]}
    drift = {"partner_entity_ids": [9, 10], "partner_mask": [True, False], "partner_energy": [0.2, 0.8]}
    arms = [
        _arm("k:intact", cut=False, observation=obs, opportunity=True, correct=True),
        _arm("k:cut", cut=True, observation=drift, opportunity=False, correct=False),
    ]
    summary = assessor.summarize_post(arms)
    assert summary["pair_keys_exact"] is True
    assert summary["pairs"][0]["observation_surface_exact"] is False
    assert summary["evaluable"] is False


def test_post_readout_learned_causal_and_carrier_rules_preserve_v0830_semantics() -> None:
    obs = {"partner_entity_ids": [9, 10], "partner_mask": [True, True], "partner_energy": [0.2, 0.8]}
    intact_token = [1.0] + [0.0] * 23
    cut_token = [0.0] * 24
    arms = [
        _arm("k:intact", cut=False, observation=obs, correct=True, token=intact_token),
        _arm("k:cut", cut=True, observation=obs, correct=False, token=cut_token),
    ]
    summary = assessor.summarize_post(arms)
    assert summary["evaluable"] is True
    assert summary["intact_competence"] is True
    assert summary["cut_competence"] is False
    assert summary["causal_competence"] is True
    assert summary["competence_linked_carrier"] is True


def test_target_is_frozen_and_self_consistent() -> None:
    assert contract.TARGET.is_file()
    verified = contract.verify_target(require_result_root_absent=True)
    assert verified["source_count"] == 136
    assert verified["task_units"] == 272
    assert verified["total_step_budget"] == 37672
    target = json.loads(contract.TARGET.read_text())
    assert target["readout"]["post_intact_cut_observation_surface_exact_match_required"] is True
    assert target["primary_estimand"]["D0R_retained_in_denominator"] is True
    assert target["primary_estimand"]["numeric_source_inclusion_support_floor"] is None
    assert target["execution_contract"]["raw_runner_performs_no_D_classification"] is True
    assert target["execution_contract"]["independent_raw_assessor_required"] is True
    runner = (contract.HERE / "run_panel.py").read_text()
    assert "classify_d(" not in runner
