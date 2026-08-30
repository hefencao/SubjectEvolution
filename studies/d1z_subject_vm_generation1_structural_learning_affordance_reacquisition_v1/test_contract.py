from __future__ import annotations

import ast
import json
from pathlib import Path
import sys

import numpy as np
import pytest

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))

import contract
import run_panel
import run_probe


def _raw(task: dict, *, reacquired=(3,), valid=True) -> dict:
    return {
        "schema": contract.RAW_SCHEMA,
        "run_id": task["id"], "panel": task["panel"], "cohort": task["cohort"], "world_seed": task["world_seed"],
        "ticks_recorded": contract.PANEL_TICKS,
        "initial_static_policy_learning_affordance_all": valid,
        "structural_inheritance_all": True,
        "newborn_acquired_delta_zero_all": True,
        "parent_child_identity_all": True,
        "layered_capture_integrity_all": True,
        "mutation_evolution_enabled": False,
        "observer_feedback_to_subject": False,
        "designer_fitness_or_reward": False,
        "reacquired_structure_indices": list(reacquired),
        "generation1_persistent_writer_event_count": len(reacquired),
        "max_generation": 2,
    }


def _assessed_all(*, recurrent=(3,), invalid_run: str | None = None, disjoint_panel: str | None = None):
    rows=[]
    for task in contract.RUNS:
        reacquired = recurrent
        if disjoint_panel == task["panel"]:
            reacquired = (1,) if task["cohort"] == "A" else (2,)
        raw=_raw(task,reacquired=reacquired,valid=(task["id"] != invalid_run))
        rows.append(contract.assess_run(raw,task))
    return rows


def test_constants_and_run_count() -> None:
    assert contract.INITIAL_ENTITIES == 24 and contract.MAX_ENTITIES == 64
    assert contract.PANEL_TICKS == 256 and len(contract.RUNS) == 16 and len(contract.RUN_IDS) == 16
    assert contract.PREFREEZE_TEST_COUNT == 20


def test_world_cohorts_are_disjoint() -> None:
    seeds=[x["world_seed"] for x in contract.RUNS]
    assert len(seeds)==16 and len(set(seeds))==16
    assert seeds == list(range(130201,130217))


def test_structure_candidate_seed_families_are_disjoint() -> None:
    p1=contract.STRUCTURE_CANDIDATE_SEEDS["P1"]; p2=contract.STRUCTURE_CANDIDATE_SEEDS["P2"]
    assert p1 == tuple(range(130101,130117)) and p2 == tuple(range(130117,130133))
    assert not set(p1)&set(p2)


def test_fresh_seed_audit_is_clean() -> None:
    audit=json.loads((STUDY/"fresh_seed_audit.json").read_text(encoding="utf-8"))
    assert audit["audit_head"] == "561897980de314b73366f1db7e8314c063780951"
    assert audit["collisions"] == [] and audit["all_candidate_seeds_unused"] is True
    assert tuple(audit["candidate_seeds"]) == contract.FRESH_SEEDS and len(contract.FRESH_SEEDS)==48


def test_p1_static_supply_and_selected_identity() -> None:
    selected,_,total=contract.selected_panel_descriptors("P1")
    assert total == 37 and len(selected)==24 and len({x["structural_sha256"] for x in selected})==24
    assert contract.canonical_sha256(selected)=="d36dee2a6dc5c776fd1726071b08506f1636dbf288e4deeee902c70530b2a4b9"


def test_p2_static_supply_and_selected_identity() -> None:
    selected,_,total=contract.selected_panel_descriptors("P2")
    assert total == 39 and len(selected)==24 and len({x["structural_sha256"] for x in selected})==24
    assert contract.canonical_sha256(selected)=="f902c7957fca4a55c47436c71a2a3793ccb1664ef358de90b37efe63a484cb82"


def test_materialized_selected_panels_remain_static_positive() -> None:
    for panel in ("P1","P2"):
        selected,_,_=contract.selected_panel_descriptors(panel)
        arrays,hashes=contract.materialize_panel_arrays(panel,selected)
        assert len(hashes)==24 and len(set(hashes))==24
        assert set(arrays)==set(contract._candidate_runtime(selected[0]["candidate_seed"]).storage.structural_array_names())


def test_static_affordance_has_no_fitness_semantics() -> None:
    runtime=contract._candidate_runtime(130101); storage=runtime.storage
    rec=contract.static_affordance_record(storage,2)
    assert rec["schema"]==contract.STATIC_AFFORDANCE_SCHEMA
    assert set(rec)=={"schema","policy_output_potential","fact_causal_modulation_potential","local_eligibility_potential","static_write_affordance","static_policy_learning_affordance"}
    assert rec["static_policy_learning_affordance"] is True


def test_target_source_paths_exist_after_authority_creation() -> None:
    paths=contract.target_source_paths()
    assert len(paths)==27 and len(set(paths))==27
    assert all((PROJECT/p).is_file() for p in paths)


def test_build_target_has_no_simulation_and_frozen_design() -> None:
    target=contract.build_target(project=PROJECT)
    assert target["mechanical_preflight"]["preregistration_simulation_runs"]==0
    assert target["mechanical_preflight"]["synthetic_and_static_tests_passed"]==20
    assert target["panel_contract"]["historical_5_of_64_rate_used"] is False
    assert target["static_affordance"]["positive_fitness_trait"] is False
    assert len(target["source_identity"])==27


def test_build_target_panels_have_expected_supply() -> None:
    target=contract.build_target(project=PROJECT)
    assert target["structure_panels"]["P1"]["candidate_positive_total"]==37
    assert target["structure_panels"]["P2"]["candidate_positive_total"]==39
    assert len(target["structure_panels"]["P1"]["selected_descriptors"])==24
    assert len(target["structure_panels"]["P2"]["selected_descriptors"])==24


def test_assess_run_valid() -> None:
    task=contract.RUNS[0]; result=contract.assess_run(_raw(task,reacquired=()),task)
    assert result["valid"] is True and result["reacquired_structure_indices"]==[]
    assert result["generation1_persistent_writer_event_count"]==0
    probe=(STUDY/"run_probe.py").read_text(encoding="utf-8")
    assert '"structural_inheritance_all": all(structural_checks)' in probe
    assert '"newborn_acquired_delta_zero_all": all(reset_checks)' in probe
    assert '"parent_child_identity_all": all(identity_checks)' in probe


def test_assess_run_fails_closed_on_integrity() -> None:
    task=contract.RUNS[0]; result=contract.assess_run(_raw(task,valid=False),task)
    assert result["valid"] is False


def test_assemble_panel_success_requires_both_panels() -> None:
    panel=contract.assemble_panel(_assessed_all(recurrent=(3,)))
    assert panel["status"]==contract.SUCCESS_LABEL
    assert panel["repeatable_across_fresh_structure_panels"] is True
    assert panel["structure_panels"]["P1"]["recurrent_structure_indices"]==[3]
    assert panel["structure_panels"]["P2"]["recurrent_structure_indices"]==[3]


def test_assemble_panel_non_support_when_one_panel_has_no_cross_cohort_identity() -> None:
    panel=contract.assemble_panel(_assessed_all(disjoint_panel="P2"))
    assert panel["status"]=="NOT_SUPPORTED_OR_INCONCLUSIVE"
    assert panel["structure_panels"]["P1"]["supported"] is True
    assert panel["structure_panels"]["P2"]["supported"] is False


def test_assemble_panel_invalid_fail_closed() -> None:
    panel=contract.assemble_panel(_assessed_all(invalid_run=contract.RUN_IDS[0]))
    assert panel["status"]=="INVALID_FAIL_CLOSED" and panel["invalid_run_count"]==1
    assert panel["generation1_structural_learning_affordance_reacquisition_supported"] is False


def test_resolve_max_workers_zero_is_bounded() -> None:
    value=run_panel.resolve_max_workers(0,16)
    assert 1 <= value <= 16


def test_resolve_max_workers_sixteen_and_rejects_other() -> None:
    assert run_panel.resolve_max_workers(16,7)==7
    with pytest.raises(ValueError): run_panel.resolve_max_workers(8,16)


def test_close_before_rename_finalization(tmp_path: Path) -> None:
    class Owner:
        closed=False
        def close(self): self.closed=True
    class Sim:
        def __init__(self): self.knowledge=Owner(); self.evolution_progress=Owner(); self.metrics=Owner()
    partial=tmp_path/"partial"; final=tmp_path/"final"; partial.mkdir(); sim=Sim()
    run_probe.finalize_run_directory(partial=partial,final=final,simulation=sim)
    assert final.is_dir() and not partial.exists()
    assert sim.knowledge.closed and sim.evolution_progress.closed and sim.metrics.closed


def test_v3_layered_write_capture_functions_are_ast_exact() -> None:
    v3=ast.parse((PROJECT/"studies/d1z_subject_vm_selection_integrated_colocalization_v3/run_probe.py").read_text(encoding="utf-8"))
    new=ast.parse((STUDY/"run_probe.py").read_text(encoding="utf-8"))
    names={"_sha","_hash_row","_owner_key","_find_owner_row","_feedback_plasticity_accounting_snapshot","_feedback_plasticity_accounting_delta","_capture_activation_prestate","_capture_persistent_writers_from_returned_batch","batch_accounting_coverage_exact","step_with_predeath_write_capture"}
    vf={x.name:x for x in v3.body if isinstance(x,ast.FunctionDef) and x.name in names}
    nf={x.name:x for x in new.body if isinstance(x,ast.FunctionDef) and x.name in names}
    assert set(vf)==set(nf)==names
    assert all(ast.dump(vf[n],include_attributes=False)==ast.dump(nf[n],include_attributes=False) for n in names)
