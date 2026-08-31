from __future__ import annotations

import ast
import json
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
import pytest

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
import contract as C
import run_panel as RP
import run_probe as PROBE

P1_SHA = "a7334ee47eb9f98f4c75646e2b884c5ba2e533453a69150f3b16f842482f27fd"
P2_SHA = "286b8eb51cfee8520271e858edfce416a9871b1ca742aa403ac316478487e71f"


def _funcs(path: Path):
    return {n.name: n for n in ast.parse(path.read_text()).body if isinstance(n, ast.FunctionDef)}


def _ast_eq(a: ast.AST, b: ast.AST) -> bool:
    return ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)


def _report(block: dict, assignment: str, cell: str, *, primary: bool = True, write: bool = True, valid: bool = True) -> dict:
    if primary:
        counts = {"0": 2, "1": 0} if cell == "H1" else {"0": 1, "1": 1}
    else:
        counts = {"0": 1, "1": 1}
    write_counts = {"0": 1} if write else {}
    birth_count = 1
    return {
        "schema": C.ARM_SCHEMA,
        "block_id": block["id"],
        "panel": block["panel"],
        "cohort": block["cohort"],
        "world_seed": block["world_seed"],
        "assignment_seed": block["assignment_seed"],
        "replacement_seed": block["replacement_seed"],
        "assignment": assignment,
        "cell": cell,
        "ticks_recorded": C.PANEL_TICKS,
        "world_identity_sha256": f"world-{block['world_seed']}",
        "structure_panel_sha256": f"panel-{block['panel']}",
        "structure_panel_descriptor_sha256": P1_SHA if block["panel"] == "P1" else P2_SHA,
        "treatment_structure_index_by_lineage": {"1": 0},
        "reciprocal_assignment_integrity": valid,
        "initial_static_policy_learning_affordance_all": valid,
        "descendant_parent_births_by_treatment_structure_index": counts,
        "generation1_first_persistent_write_owner_count_by_treatment_structure_index": write_counts,
        "policy_decision_eligibility_schema": C.POLICY_DECISION_ELIGIBILITY_SCHEMA,
        "feedback_plasticity_eligibility_source_schema": C.FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,
        "E6_binding_or_consumption_enabled": False,
        "persistent_write_capture_integrity_all": valid,
        "parent_child_identity_all": valid,
        "newborn_acquired_delta_zero_all": valid,
        "inherit_structure_on_birth": True,
        "mutation_evolution_enabled": False,
        "observer_lineage_or_structure_feedback": False,
        "designer_fitness_or_reward": False,
        "parent_copy_pre_replacement_all": valid,
        "generation1_H1_first_write_structure_identity_exact_all": True,
        "neutral_replacement_count": 0 if cell == "H1" else birth_count,
        "birth_count": birth_count,
        "neutral_replacement_parent_identity_different_all": True,
        "neutral_replacement_source_panel_all": True,
        "neutral_replacement_static_positive_all": True,
        "neutral_replacement_nonstructural_unchanged_all": True,
        "neutral_replacement_before_next_activation_all": True,
    }


def _synthetic_blocks(*, primary: bool = True, write: bool = True, invalid: bool = False) -> list[dict]:
    out = []
    for block in C.BLOCKS:
        reports = {
            (a, cell): _report(block, a, cell, primary=primary, write=write, valid=not invalid)
            for a in C.ASSIGNMENTS for cell in C.CELLS
        }
        out.append(C.assess_block(reports, block["id"]))
    return out


def test_fresh_seed_geometry_and_uniqueness():
    vals = [*range(344101, 344149), *range(344201, 344209), *range(344301, 344309), *range(344401, 344409)]
    assert len(vals) == 72 and len(set(vals)) == 72
    audit = json.loads((STUDY / "fresh_seed_audit.json").read_text())
    assert audit["candidate_seeds"] == vals
    assert audit["collisions"] == [] and audit["all_candidate_seeds_unused"] is True
    assert audit["git_exact_token_hits"] == audit["external_result_text_exact_token_hits"] == 0
    assert audit["world_simulation_runs_during_audit"] == 0


def test_block_geometry_is_two_panels_disjoint_cohorts():
    assert len(C.BLOCKS) == 8 and len({b["world_seed"] for b in C.BLOCKS}) == 8
    assert [(b["panel"], b["cohort"]) for b in C.BLOCKS] == [
        ("P1", "A"), ("P1", "A"), ("P1", "B"), ("P1", "B"),
        ("P2", "A"), ("P2", "A"), ("P2", "B"), ("P2", "B"),
    ]


def test_p1_static_positive_supply_and_frozen_panel_sha():
    d, _, total = C.selected_panel_descriptors("P1")
    assert total == 32 and len(d) == 24 and len({x["structural_sha256"] for x in d}) == 24
    assert C.panel_descriptor_sha("P1") == P1_SHA


def test_p2_static_positive_supply_and_frozen_panel_sha():
    d, _, total = C.selected_panel_descriptors("P2")
    assert total == 40 and len(d) == 24 and len({x["structural_sha256"] for x in d}) == 24
    assert C.panel_descriptor_sha("P2") == P2_SHA


def test_v2_classifier_is_a_real_structural_refinement_on_fresh_344():
    p1 = C.STATIC.candidate_supply(tuple(range(344101, 344125)))
    p2 = C.STATIC.candidate_supply(tuple(range(344125, 344149)))
    assert (p1["v1_positive"], p1["v2_positive"]) == (45, 32)
    assert (p2["v1_positive"], p2["v2_positive"]) == (58, 40)
    assert p1["v2_positive"] < p1["v1_positive"] and p2["v2_positive"] < p2["v1_positive"]


def test_static_classifier_is_v2_structural_only_and_not_outcome_selected():
    assert C.STATIC.STATIC_AFFORDANCE_SCHEMA_V2 == C.STATIC_AFFORDANCE_SCHEMA
    for panel in ("P1", "P2"):
        descriptors, _, _ = C.selected_panel_descriptors(panel)
        for item in descriptors:
            storage = C.STATIC._candidate_runtime(item["candidate_seed"]).storage
            rec = C.STATIC.static_affordance_v2_record(storage, item["source_row"])
            assert rec["static_sampled_policy_causal_learning_affordance"] is True
            assert rec["structural_arrays_only"] is True and rec["world_or_fitness_outcome_used"] is False
            assert item["affordance_schema"] == C.STATIC_AFFORDANCE_SCHEMA


def test_v0345_primary_estimand_functions_are_ast_exact():
    new = _funcs(STUDY / "contract.py")
    old = _funcs(PROJECT / "studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/contract.py")
    for name in ("structure_pairs", "heredity_on", "sign", "D", "C", "I", "aligned_nonzero", "assignment_indices", "reciprocal_ok", "replacement_index"):
        assert _ast_eq(new[name], old[name]), name


def test_v0348_predeath_persistent_write_observer_functions_are_ast_exact():
    new = _funcs(STUDY / "run_probe.py")
    old = _funcs(PROJECT / "studies/d1z_subject_vm_selection_integrated_capability_qualified_v1/run_probe.py")
    for name in (
        "_owner_key", "_feedback_plasticity_accounting_snapshot", "_feedback_plasticity_accounting_delta",
        "_capture_activation_prestate", "_capture_persistent_writers_from_returned_batch",
        "batch_accounting_coverage_exact", "step_with_predeath_write_capture",
    ):
        assert _ast_eq(new[name], old[name]), name


def test_subject_config_switches_only_to_existing_sampled_policy_credit_owner():
    cfg = PROBE._subject_config()
    assert cfg.eligibility.policy_decision_schema == C.POLICY_DECISION_ELIGIBILITY_SCHEMA
    assert cfg.feedback_plasticity.eligibility_source_schema == C.FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA
    assert cfg.feedback_plasticity.enabled is True
    assert cfg.feedback_plasticity.emission_credit_binding_enabled is False
    assert cfg.feedback_plasticity.emission_carrier_consumption_enabled is False
    assert cfg.topology_evolution.enabled is False
    assert cfg.feedback_ingress.evolution.enabled is False
    assert cfg.feedback_plasticity.evolution.enabled is False


def test_reciprocal_assignment_integrity():
    for seed in range(344301, 344309):
        assert C.reciprocal_ok(C.assignment_indices(seed, "A"), C.assignment_indices(seed, "B"))


def test_replacement_always_excludes_parent_identity():
    for parent in range(24):
        for eid in (1, 17, 999999):
            x = C.replacement_index(child_entity_id=eid, replacement_seed=344401, parent_structure_index=parent)
            assert 0 <= x < 24 and x != parent


def test_materialized_panels_are_exact_and_static_positive():
    for panel in ("P1", "P2"):
        d, _, _ = C.selected_panel_descriptors(panel)
        arrays, hashes = C.materialize_panel_arrays(panel, d)
        assert len(hashes) == 24 and len(set(hashes)) == 24
        assert set(arrays) == set(C.STATIC._candidate_runtime(d[0]["candidate_seed"]).storage.structural_array_names())


def test_assess_block_accepts_valid_sampled_policy_capture_and_h0_replacement():
    b = C.BLOCKS[0]
    reps = {(a, cell): _report(b, a, cell) for a in C.ASSIGNMENTS for cell in C.CELLS}
    out = C.assess_block(reps, b["id"])
    assert out["integrity_ok"] and out["sampled_policy_credit_config_ok"] and out["persistent_write_capture_integrity_ok"]
    assert out["H0_static_positive_neutral_replacement_valid"]


def test_assess_block_fails_closed_on_credit_source_drift():
    b = C.BLOCKS[0]
    reps = {(a, cell): _report(b, a, cell) for a in C.ASSIGNMENTS for cell in C.CELLS}
    reps[("A", "H1")]["feedback_plasticity_eligibility_source_schema"] = "local-activity-v1"
    assert C.assess_block(reps, b["id"])["integrity_ok"] is False


def test_assess_block_fails_closed_on_persistent_write_capture_drift():
    b = C.BLOCKS[0]
    reps = {(a, cell): _report(b, a, cell) for a in C.ASSIGNMENTS for cell in C.CELLS}
    reps[("A", "H1")]["persistent_write_capture_integrity_all"] = False
    assert C.assess_block(reps, b["id"])["integrity_ok"] is False


def test_assess_block_fails_closed_on_h1_structure_identity_drift():
    b = C.BLOCKS[0]
    reps = {(a, cell): _report(b, a, cell) for a in C.ASSIGNMENTS for cell in C.CELLS}
    reps[("B", "H1")]["generation1_H1_first_write_structure_identity_exact_all"] = False
    assert C.assess_block(reps, b["id"])["integrity_ok"] is False


def test_zero_birth_integrity_is_vacuously_valid():
    b = C.BLOCKS[0]
    reps = {(a, cell): _report(b, a, cell, primary=False, write=False) for a in C.ASSIGNMENTS for cell in C.CELLS}
    for a in C.ASSIGNMENTS:
        reps[(a, "H0")]["birth_count"] = 0
        reps[(a, "H0")]["neutral_replacement_count"] = 0
    assert C.assess_block(reps, b["id"])["integrity_ok"] is True


def test_assemble_panel_support_requires_primary_heredity_and_write_recurrence_in_both_panels():
    r = C.assemble_panel(_synthetic_blocks(primary=True, write=True, invalid=False))
    assert r["status"] == "REPEATABLE_SAMPLED_POLICY_CAUSAL_ELIGIBILITY_WRITE_COLOCALIZATION"
    assert r["sampled_policy_write_colocalization_supported"] is True
    assert r["identified_pair_count"] == 2
    assert all(x["supported"] for x in r["structure_panels"].values())


def test_no_write_recurrence_is_valid_non_support_not_primary_censor():
    r = C.assemble_panel(_synthetic_blocks(primary=True, write=False, invalid=False))
    assert r["status"] == "NOT_SUPPORTED_OR_INCONCLUSIVE"
    assert r["invalid_block_count"] == 0
    assert r["primary_and_heredity_pair_count"] == 2
    assert r["identified_pair_count"] == 0
    assert r["realized_write_opportunity_primary_censor"] is False


def test_no_primary_recurrence_is_valid_non_support_even_with_writes():
    r = C.assemble_panel(_synthetic_blocks(primary=False, write=True, invalid=False))
    assert r["status"] == "NOT_SUPPORTED_OR_INCONCLUSIVE"
    assert r["invalid_block_count"] == 0 and r["identified_pair_count"] == 0


def test_invalid_mechanics_fail_panel_closed():
    r = C.assemble_panel(_synthetic_blocks(primary=True, write=True, invalid=True))
    assert r["status"] == "INVALID_FAIL_CLOSED" and r["invalid_block_count"] == 8
    assert r["sampled_policy_write_colocalization_supported"] is False


def test_selection_qualification_is_never_granted_by_this_diagnostic():
    assert C.assemble_panel(_synthetic_blocks(primary=True, write=True))["selection_qualification"] is False


def test_runner_has_exactly_32_jobs_and_worker_contract():
    assert len(RP.jobs()) == 32 and len(set(RP.jobs())) == 32
    assert RP.resolve_max_workers(16, 32) == 16
    assert 1 <= RP.resolve_max_workers(0, 32) <= 16
    with pytest.raises(ValueError):
        RP.resolve_max_workers(8, 32)


def test_close_before_rename_finalization(tmp_path: Path):
    order: list[str] = []
    class Owner:
        def close(self): order.append("close")
    sim = SimpleNamespace(knowledge=Owner(), evolution_progress=None, metrics=None)
    partial = tmp_path / "p"; final = tmp_path / "f"; partial.mkdir()
    PROBE.finalize_arm_directory(partial=partial, final=final, simulation=sim)
    order.append("after")
    assert final.is_dir() and not partial.exists() and order == ["close", "after"]


def test_probe_contains_no_exact_branch_clone_or_neutralization_path():
    text = (STUDY / "run_probe.py").read_text()
    assert "mediation_branches" not in text and ".clone(" not in text
    assert "neutralize_treated_learned_state" not in text and "branch_records" not in text


def test_persistent_capture_distinguishes_actual_float32_write():
    storage = SimpleNamespace(
        occupied=np.asarray([True]), owner_entity_id=np.asarray([7], dtype=np.uint64), owner_subject_id=np.asarray([9], dtype=np.uint64),
        node_learned_bias_delta=np.asarray([[0.5, 0.0]], dtype=np.float32), edge_learned_forward_gate_delta=np.asarray([[0.0]], dtype=np.float32),
    )
    pre = {0: {"owner_key":"7:9","entity_id":7,"subject_id":9,"generation":1,"lineage_id":3,"treatment_structure_index":0,"current_structure_index":0,"current_structure_hash":"h","structure_identity_exact_at_write":True,"node":np.asarray([0.0,0.0],dtype=np.float32),"edge":np.asarray([0.0],dtype=np.float32)}}
    batch = SimpleNamespace(rows=np.asarray([0],dtype=np.int32), updated_nodes=np.asarray([1]), updated_edges=np.asarray([0]), applied_l1_delta=np.asarray([0.5]))
    writers, quantized, summary = PROBE._capture_persistent_writers_from_returned_batch(storage, pre, batch)
    assert len(writers) == 1 and quantized == [] and writers[0]["updated_nodes"] == 1 and summary["write_occurred"] is True


def test_quantized_nonpersistent_batch_update_is_not_persistent_write():
    storage = SimpleNamespace(
        occupied=np.asarray([True]), owner_entity_id=np.asarray([7], dtype=np.uint64), owner_subject_id=np.asarray([9], dtype=np.uint64),
        node_learned_bias_delta=np.asarray([[0.0]], dtype=np.float32), edge_learned_forward_gate_delta=np.asarray([[0.0]], dtype=np.float32),
    )
    pre = {0: {"owner_key":"7:9","entity_id":7,"subject_id":9,"generation":1,"lineage_id":3,"treatment_structure_index":0,"current_structure_index":0,"current_structure_hash":"h","structure_identity_exact_at_write":True,"node":np.asarray([0.0],dtype=np.float32),"edge":np.asarray([0.0],dtype=np.float32)}}
    batch = SimpleNamespace(rows=np.asarray([0],dtype=np.int32), updated_nodes=np.asarray([1]), updated_edges=np.asarray([0]), applied_l1_delta=np.asarray([1e-12]))
    writers, quantized, _ = PROBE._capture_persistent_writers_from_returned_batch(storage, pre, batch)
    assert writers == [] and len(quantized) == 1 and quantized[0]["status"] == "QUANTIZED_NONPERSISTENT_UPDATE"


def test_v3_B0_science_contract_is_ast_exact_to_v2():
    new_contract = _funcs(STUDY / "contract.py")
    old_contract = _funcs(PROJECT / "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/contract.py")
    for name in ("structure_pairs", "block_by_id", "heredity_on", "sign", "D", "C", "I", "aligned_nonzero", "assignment_indices", "reciprocal_ok", "replacement_index", "_write_pair_present", "assess_block", "assemble_panel"):
        assert _ast_eq(new_contract[name], old_contract[name]), name
    new_probe = _funcs(STUDY / "run_probe.py")
    old_probe = _funcs(PROJECT / "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/run_probe.py")
    for name in ("_subject_config", "_owner_key", "_feedback_plasticity_accounting_snapshot", "_feedback_plasticity_accounting_delta", "_capture_activation_prestate", "_capture_persistent_writers_from_returned_batch", "batch_accounting_coverage_exact", "step_with_predeath_write_capture"):
        assert _ast_eq(new_probe[name], old_probe[name]), name


def test_target_source_paths_are_unique_exist_and_pin_v2_authority_and_B0_parent():
    paths = C.target_source_paths()
    assert len(paths) == len(set(paths))
    assert "docs/迭代/v0.382_static_sampled_policy_causal_affordance_v2资格结果与下一步.md" in paths
    assert "docs/迭代/v0.383_v2_capability_sampled_policy_B0_colocalization资格预注册.md" in paths
    assert "studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/target.json" in paths
    assert "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/target.json" in paths
    assert all((PROJECT / p).is_file() for p in paths)


def test_target_build_pre_freeze_has_zero_sim_and_no_selection_upgrade():
    t = C.build_target(project=PROJECT)
    assert t["mechanical_preflight"] == {"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":30,"shared_runtime_change":False}
    assert t["credit_source_contract"]["policy_decision_schema"] == C.POLICY_DECISION_ELIGIBILITY_SCHEMA
    assert t["credit_source_contract"]["feedback_plasticity_eligibility_source_schema"] == C.FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA
    assert t["persistent_write_observer_contract"]["neutral_branch_created"] is False
    assert t["structure_supply_contract"]["classifier"] == "static-sampled-policy-causal-learning-affordance-v2"
    assert t["structure_supply_contract"]["historical_classifier"] == "static-policy-learning-affordance-v1"
    assert t["structure_panels"]["P1"]["candidate_positive_count"] == 32
    assert t["structure_panels"]["P2"]["candidate_positive_count"] == 40
    assert t["fresh_seed_audit"]["selected_family"] == "344xxx"
    assert t["frozen_boundaries"]["selection_qualification_under_test"] is False
    assert t["frozen_boundaries"]["latent_ownership_mechanism_admitted"] is False
    assert t["execution_contract"]["arm_count"] == 32 and t["execution_contract"]["max_workers_allowed"] == [0,16]
