from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"v2_{name}", HERE / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

C = _load("contract")
R = _load("run_panel")
from se.runtime.birth_ancestry import BirthAncestryEventBatch

def test_carry_forward_panel_is_exact_unexecuted_and_not_reselected() -> None:
    audit=json.loads((HERE/"carry_forward_seed_audit.json").read_text())
    assert C.SEEDS == tuple(range(406101,406133))
    assert audit["candidate_seeds"] == list(C.SEEDS) and audit["source_count"] == 32
    assert audit["v1_formal_execution_invocations"] == 0
    assert audit["fresh_406_scientific_sources_executed"] == 0
    assert audit["fresh_406_simulation_step_calls"] == 0
    assert audit["new_freshness_scan_performed"] is False
    assert audit["outcome_data_used_for_seed_selection"] is False
    assert audit["seed_replacement"] is False

def test_budget_direction_and_science_contract_are_unchanged() -> None:
    assert C.EXPOSURE_WINDOW_STEPS == C.POST_LANDMARK_FOLLOWUP_STEPS == 1024
    assert C.MAXIMUM_TOTAL_WORLD_STEPS == 98368
    assert C.MINIMUM_COMMON_EXPOSURE_SOURCES == 8
    assert C.POSITIVE_SOURCE_FRACTION_REQUIRED == 0.75
    assert {n:C.required_positive_sources(n) for n in (8,12,16,24,32)} == {8:6,12:9,16:12,24:18,32:24}
    insufficient=C.classify_primary_deltas([1.0]*7)
    positive=C.classify_primary_deltas([1.0]*6+[-1.0]*2)
    assert insufficient["direction_evaluated"] is False
    assert positive["development_grade_positive_effect"] is True
    assert positive["effect_size_floor"] is None
    assert positive["selection_qualification"] is positive["V7_authorized"] is False

def test_semantic_leaf_comparator_is_exact_and_uses_shared_surface() -> None:
    base={"tick":1,"f":np.asarray([1.0,np.nan],dtype=np.float32),"i":np.asarray([1,2],dtype=np.int32),"label":"x"}
    same=copy.deepcopy(base)
    ok=R._semantic_leaf_exact_report(base,same)
    assert ok["passed"] is True and ok["semantic_leaf_count"] > 0
    tiny=copy.deepcopy(base); tiny["f"][0]=np.float32(1.0+2e-6)
    bad=R._semantic_leaf_exact_report(base,tiny)
    assert bad["passed"] is False and bad["reason"] == "semantic-leaf-value-mismatch"
    dtype=copy.deepcopy(base); dtype["i"]=dtype["i"].astype(np.int64)
    bad_dtype=R._semantic_leaf_exact_report(base,dtype)
    assert bad_dtype["passed"] is False and bad_dtype["reason"] == "semantic-leaf-dtype-mismatch"
    text=(HERE/"run_panel.py").read_text()
    assert "from se.analysis.parity import _semantic_leaves" in text
    assert "pickle.dumps" not in text and "_full_semantic_sha" not in text
    assert "np.array_equal(left, right, equal_nan=True)" in text

def test_shared_surface_not_heredity_projection() -> None:
    class Box:
        pass
    a=Box(); b=Box(); a.cfg={"different":1}; b.cfg={"different":2}; a.value=b.value=3
    report=R._semantic_leaf_exact_report({"box":a},{"box":b})
    assert report["passed"] is True  # cfg exclusion belongs to shared parity owner, not this study
    b.value=4
    assert R._semantic_leaf_exact_report({"box":a},{"box":b})["passed"] is False

def test_study_local_ancestry_credit_remains_single_copy_two_parent_average() -> None:
    credits={1:1.0,2:0.0}
    events=BirthAncestryEventBatch(tick=4,child_entity_ids=np.asarray([3,4],dtype=np.uint64),child_subject_ids=np.asarray([30,40],dtype=np.uint64),genetic_parent_count=np.asarray([1,2],dtype=np.uint8),genetic_parent_entity_ids=np.asarray([[1,0],[1,2]],dtype=np.uint64),genetic_parent_subject_ids=np.asarray([[10,0],[10,20]],dtype=np.uint64))
    mass,pairs=R._apply_ancestry_events(credits,events)
    assert credits[3]==1.0 and credits[4]==0.5 and mass==1.5 and pairs==1

def test_runner_and_assessor_preserve_single_use_claim_boundary() -> None:
    runner=(HERE/"run_panel.py").read_text(); assessor=(HERE/"independent_assessment.py").read_text()
    for token in ("apply_reproduction_genetic_exchange","schema=PAIRING_ENABLED_SCHEMA","return requests","tick_start.sechk","source.save_full_checkpoint(rolling)","_semantic_leaf_exact_report","materialize_birth_ancestry_events","scientific_assessment_performed\": False"):
        assert token in runner
    assert "lineage_id[" not in runner and ".lineage_id" not in runner
    assert "independent assessment is single-use" in assessor
    assert "replay_identity_comparator" in assessor and "replay_semantic_leaf_count" in assessor
    assert '"selection_qualification": False' in assessor and '"V7_authorized": False' in assessor

def test_frozen_v2_target_verifies_and_preregistration_is_zero_world() -> None:
    target=HERE/"target.json"
    assert target.is_file()
    info=C.verify_target(target); payload=json.loads(target.read_text())
    assert info["source_count"] == 32
    mp=payload["mechanical_preflight"]
    assert mp["preregistration_simulation_runs"] == mp["preregistration_simulation_step_calls"] == 0
    assert mp["formal_result_root_absent"] is True and mp["shared_runtime_change"] is False
    assert mp["replay_identity_comparator_owner"] == "src/se/analysis/parity.py::_semantic_leaves"
    assert mp["replay_identity_exact_path_type_value"] is True
    assert mp["v1_raw_pickle_comparator_reused"] is False
    assert mp["unexecuted_406_panel_carried_forward"] is True
    assert payload["execution_contract"]["single_use_result_root"] is True
    assert payload["selection_qualification"] is payload["V7_authorized"] is False
