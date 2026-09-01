from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("v0440_contract_test_owner", HERE / "contract.py")
assert SPEC and SPEC.loader
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def test_frozen_budget_and_identity_mapping_are_unchanged():
    assert C.BASE.PANEL_SEEDS["P1"] == tuple(range(170101, 170133))
    assert C.BASE.PANEL_SEEDS["P2"] == tuple(range(170133, 170165))
    assert C.BASE.FOUNDER_ROWS == 24 and C.BASE.LINEAGES == 1536
    ids = C.expected_generation_identities(170101, 0)
    assert ids == {"g1": (170200001, 170300001), "g2": (170200002, 170300002)}


def test_hybrid_parent_restores_founder_structure_but_uses_formal_g1_identity_without_170_supply():
    runtime = C.BASE.V2.candidate_runtime(146124)
    source = runtime.storage
    assert source is not None
    ids = C.expected_generation_identities(170101, 0)
    hybrid = C.materialize_structural_reset_parent(
        source,
        founder_row=0,
        formal_generation1_entity_id=ids["g1"][0],
        formal_generation1_subject_id=ids["g1"][1],
    )
    assert int(hybrid.owner_entity_id[0]) == ids["g1"][0]
    assert int(hybrid.owner_subject_id[0]) == ids["g1"][1]
    assert C.BASE.structural_hash(hybrid, 0) == C.BASE.structural_hash(source, 0)


def test_historical_mechanics_preserve_exact_generation2_identity_seed():
    runtime = C.BASE.V2.candidate_runtime(146124)
    source = runtime.storage
    assert source is not None
    formal = C.BASE.evolve_lineage(source, source_row=0, seed=170101, founder_row=0)
    reset = C.structural_reset_generation2(
        source,
        founder_source_row=0,
        seed=170101,
        founder_row=0,
        formal_lineage=formal,
    )
    formal_seed = C.formal_generation2_seed(formal)
    assert reset["identity_seed"] == formal_seed
    assert reset["identity_seed_matches_formal_generation2"] is True
    assert C.raw_owner_gate_draws(reset["identity_seed"]) == C.raw_owner_gate_draws(formal_seed)


def test_target_build_remains_supply_free_after_formal_execution():
    assert C.RESULT_ROOT.exists() and (C.RESULT_ROOT / "result.json").is_file()
    original = C.BASE.V2.candidate_runtime
    try:
        C.BASE.V2.candidate_runtime = lambda *a, **k: (_ for _ in ()).throw(
            AssertionError("target build executed frozen 170xxx supply")
        )
        target = C.build_target()
    finally:
        C.BASE.V2.candidate_runtime = original
    assert target["lineage_count"] == target["counterfactual_reset_births"] == 1536
    assert target["eligible_founder_lineage_count"] == 376
    intervention = target["intervention_contract"]
    assert intervention["founder_structural_arrays_restored"] is True
    assert intervention["formal_generation1_parent_entity_subject_identity_preserved"] is True
    assert intervention["formal_generation2_child_entity_subject_identity_preserved"] is True
    assert intervention["identity_seed_equality_required_all_lineages"] is True
    assert target["primary_estimand"]["new_prevalence_claim"] is False
    assert target["selection_qualification"] is target["V7_authorized"] is False
