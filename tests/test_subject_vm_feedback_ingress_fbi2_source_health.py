from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_feedback_ingress_fbi2_source_health import (
    Parameters,
    SEEDS,
    run_study,
)


def test_fbi2_source_health_contract_is_frozen() -> None:
    p = Parameters()
    p.validate()
    assert p.seeds == SEEDS == (17321, 17322, 17323)
    assert (p.lineages, p.replacement_generations) == (16, 4)
    assert (p.founder_active_paths, p.max_ingress_paths) == (2, 4)
    assert (p.mutation_probability, p.field_mutation_probability) == (0.55, 0.50)
    assert p.energy_per_cost_unit == 0.0000078125


def test_fbi2_source_health_smoke_qualifies_without_selection(tmp_path: Path) -> None:
    report = run_study(
        "configs/mvp_small.json",
        output_dir=tmp_path / "fbi2",
        overwrite=True,
    )
    assert report["panel_qualified"] is True
    assert report["qualified_seed_count"] == 3
    assert report["interpretation_boundary"]["fitness_or_selection_test"] is False
    for record in report["seed_records"]:
        assert record["seed_qualified"] is True
        assert all(record["qualification_gates"].values())
        control = record["arms"]["enabled-zero-mutation-control"]
        variation = record["arms"]["bounded-hereditary-variation"]
        assert control["final_founder_exact_fraction"] == 1.0
        assert variation["final_unique_structure_count"] > 1
        assert variation["max_observed_active_paths"] <= 4

    fixture = json.loads(
        Path("tests/fixtures/subject_vm_feedback_ingress_fbi2_source_health.json").read_text()
    )
    assert report["study_sha256"] == fixture["study_sha256"]
    assert fixture["passed"] is True
    assert all(fixture["qualification_gates"].values())
