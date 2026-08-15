import numpy as np

from se.experiments.subject_vm_context_value_selection_identifiability_sg32 import (
    CANDIDATES,
    CROSSING_CONTEXT_CENTER,
    DEVELOPMENT_SEEDS,
    _candidate_contract,
    _expected_modulation,
)
from se.experiments.subject_vm_denovo_context_joint_value_formation_sg19 import Parameters


def test_sg32_candidate_panel_is_sign_symmetric_and_has_neutral_midpoint_crossings() -> None:
    p = Parameters(seeds=(DEVELOPMENT_SEEDS[0],))
    assert CANDIDATES == ("static-positive", "static-negative", "crossing-increasing", "crossing-decreasing")
    assert CROSSING_CONTEXT_CENTER == 0.5
    for positive, negative in (("static-positive", "static-negative"), ("crossing-increasing", "crossing-decreasing")):
        pc = _candidate_contract(positive, p)
        nc = _candidate_contract(negative, p)
        assert pc[:2] == nc[:2]
        assert pc[2] == -nc[2]
        for ratio in (0.25, 0.5, 0.75):
            assert np.isclose(_expected_modulation(positive, ratio, p), -_expected_modulation(negative, ratio, p), atol=1e-7)
    assert _expected_modulation("static-positive", 0.25, p) > 0
    assert _expected_modulation("static-negative", 0.75, p) < 0
    assert np.isclose(_expected_modulation("crossing-increasing", 0.5, p), 0.0, atol=1e-7)
    assert _expected_modulation("crossing-increasing", 0.25, p) < 0
    assert _expected_modulation("crossing-increasing", 0.75, p) > 0
    assert _expected_modulation("crossing-decreasing", 0.25, p) > 0
    assert _expected_modulation("crossing-decreasing", 0.75, p) < 0


def test_sg32_candidate_contract_contains_no_declared_correct_phenotype() -> None:
    # The fixture enumerates the symmetric panel; winner identity belongs only
    # to later cross-source fitness assessment.
    assert set(CANDIDATES) == {"static-positive", "static-negative", "crossing-increasing", "crossing-decreasing"}


def test_sg32_value_scaffold_is_focal_only_and_resident_reproduction_value_is_neutral(tmp_path) -> None:
    from se.runtime.sim import Simulation
    from se.experiments.subject_vm_context_value_selection_identifiability_sg32 import (
        REP_READOUT_NODE,
        VALUE_CONTEXT_EDGE,
        VALUE_CONTEXT_NODE,
        VALUE_FACT_EDGE,
        VALUE_FACT_NODE,
        _configure_value_scaffold,
    )
    from se.experiments.subject_vm_de_novo_static_value_selection_g3 import _alive_rows
    from se.experiments.subject_vm_denovo_context_joint_value_formation_sg19 import _configured
    from se.experiments.subject_vm_rare_reproduction_sign_invasion_sg25 import _focal_entities

    seed = DEVELOPMENT_SEEDS[0]
    p = Parameters(seeds=(seed,))
    sim = Simulation(_configured(seed, p, evolve_readout=False), tmp_path / "sg32-focal-scaffold", backend="cpu")
    initial = _alive_rows(sim)
    founder_ids = np.asarray(sim.entities.entity_id[initial], dtype=np.uint64)
    focal_ids = _focal_entities(founder_ids, seed)
    _configure_value_scaffold(
        sim,
        initial,
        p,
        candidate="crossing-increasing",
        focal_ids=focal_ids,
        modulation_cut=False,
    )
    storage = sim.subject_vm.storage
    assert storage is not None
    focal_rows = np.asarray([row for row in initial.tolist() if int(sim.entities.entity_id[row]) in focal_ids], dtype=np.int32)
    resident_rows = np.asarray([row for row in initial.tolist() if int(sim.entities.entity_id[row]) not in focal_ids], dtype=np.int32)
    assert focal_rows.size == 8
    assert resident_rows.size == int(p.founders) - 8
    for node in (VALUE_CONTEXT_NODE, VALUE_FACT_NODE):
        assert np.all(storage.node_expressed[focal_rows, node])
        assert not np.any(storage.node_expressed[resident_rows, node])
    for edge in (VALUE_CONTEXT_EDGE, VALUE_FACT_EDGE):
        assert np.all(storage.edge_expressed[focal_rows, edge])
        assert not np.any(storage.edge_expressed[resident_rows, edge])
    assert np.allclose(storage.node_modulation_gate[resident_rows, REP_READOUT_NODE], 0.0, atol=0.0)
    assert np.allclose(storage.node_modulation_gate[focal_rows, REP_READOUT_NODE], 1.0, atol=0.0)


def _synthetic_sg32_sources(score_rows: list[dict[str, float]]) -> list[dict]:
    return [
        {
            "seed": index,
            "candidates": {
                candidate: {
                    "lineage_score_vs_neutral": float(row[candidate]),
                }
                for candidate in CANDIDATES
            },
        }
        for index, row in enumerate(score_rows)
    ]


def test_sg32_formal_winner_rule_is_sign_agnostic_and_can_select_any_panel_member() -> None:
    from se.experiments.subject_vm_context_value_selection_identifiability_sg32 import (
        FORMAL_PHENOTYPES,
        _pairwise_winner_assessment,
    )

    assert FORMAL_PHENOTYPES == ("neutral", "static-positive", "static-negative", "crossing-increasing", "crossing-decreasing")
    for expected in FORMAL_PHENOTYPES:
        rows = []
        for _ in range(8):
            row = {candidate: -0.25 for candidate in CANDIDATES}
            if expected != "neutral":
                row[expected] = 0.30
            rows.append(row)
        _, winners = _pairwise_winner_assessment(
            _synthetic_sg32_sources(rows),
            minimum_directional_sources=6,
            minimum_mean_pairwise_log_effect=0.10,
        )
        assert winners == [expected]


def test_sg32_formal_winner_rule_rejects_nonunique_or_weak_landscape() -> None:
    from se.experiments.subject_vm_context_value_selection_identifiability_sg32 import _pairwise_winner_assessment

    rows = [
        {candidate: (0.05 if candidate in ("static-positive", "crossing-decreasing") else -0.02) for candidate in CANDIDATES}
        for _ in range(8)
    ]
    _, winners = _pairwise_winner_assessment(
        _synthetic_sg32_sources(rows),
        minimum_directional_sources=6,
        minimum_mean_pairwise_log_effect=0.10,
    )
    assert winners == []

def test_sg32_frozen_formal_negative_preserves_no_winner_boundary() -> None:
    import json
    from pathlib import Path

    assessment = json.loads(Path(
        "studies/d1z_subject_vm_context_value_selection_identifiability_sg32_v1/formal/sg32_formal_assessment.json"
    ).read_text(encoding="utf-8"))
    assert assessment["status"] == "NOT-QUALIFIED-SIGN-AGNOSTIC-CONTEXT-VALUE-SELECTION-IDENTIFIABILITY-COMPONENT"
    assert assessment["qualified"] is False
    assert assessment["source_count"] == 8
    assert assessment["structural_health_count"] == 8
    assert assessment["context_identifiable"] is True
    assert assessment["crossing_context_exposure_source_counts"] == {
        "crossing-increasing": 8,
        "crossing-decreasing": 8,
    }
    assert assessment["stable_winner_candidates"] == []
    assert assessment["stable_winner"] is None
    assert assessment["evolved_context_value_qualified"] is False
    sp = assessment["pairwise_winner_assessment"]["static-positive"]["rivals"]
    assert sp["neutral"]["positive_source_count"] == 5
    assert sp["neutral"]["passed"] is False
    assert sp["crossing-decreasing"]["positive_source_count"] == 5
    assert sp["crossing-decreasing"]["passed"] is False
