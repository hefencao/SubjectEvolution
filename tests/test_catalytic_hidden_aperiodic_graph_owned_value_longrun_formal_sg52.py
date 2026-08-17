from pathlib import Path
import hashlib
import json

from se.experiments import catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52 as e
from se.experiments import catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52 as dev


def _synthetic_record(seed: int, recoding: str, target_sha: str, *, good: bool = True, context: float = 0.1):
    sign = 1 if good else -1
    hard = {"mechanism": True}
    trajectory = [
        {"cycle": 0, "cohorts": {
            "intact": {"graph_owned_value_locus": {"subjects_with_nonzero_fact_gate": 0}},
            "write-cut": {"graph_owned_value_locus": {"subjects_with_nonzero_fact_gate": 0}},
        }},
        {"cycle": 8, "cohorts": {
            "intact": {"graph_owned_value_locus": {"subjects_with_nonzero_fact_gate": 2}},
            "write-cut": {"graph_owned_value_locus": {"subjects_with_nonzero_fact_gate": 2}},
        }},
    ]
    selection = {field: sign for field in e.PRIMARY_LIFECYCLE_FIELDS}
    selection["intact_minus_cut_birth_pair_wins"] = -99
    return {
        "schema": e.RECORD_SCHEMA,
        "stage": e.STAGE,
        "status": "FORMAL-RECORD",
        "seed": seed,
        "recoding": recoding,
        "target_sha256": target_sha,
        "formal_evidence": True,
        "hard_mechanism_gate": hard,
        "trajectory": trajectory,
        "final_intact_value_locus": {"lineages_with_nonzero_fact_gate": 1},
        "selection_contrast": selection,
        "context_adaptation_audit": {"intact_minus_cut_context_adaptation_contrast": context},
        "final_cohorts": {"write-cut": {"alive": 12}},
    }


def test_sg52i_formal_reuses_sg52h_scientific_scale_and_fresh_sources():
    p = e.Parameters(); p.validate()
    assert len(p.seeds) == 8 and len(set(p.seeds)) == 8
    assert not (set(p.seeds) & set(dev.DEVELOPMENT_SEEDS))
    assert (p.cycles, p.population_scale, p.experience_density) == (1024, 8, 2)
    assert e._f1p(p).founders == 512
    assert e._f1p(p).max_entities == 1536
    assert (p.mutation_probability, p.node_modulation_probability, p.gate_mutation_std) == (0.75, 0.65, 0.25)
    assert (p.gate_min, p.gate_max) == (-1.5, 1.5)
    assert len(e.FACT_COORDINATES) == 21


def test_sg52i_target_has_no_result_baked_winner_or_effect_floor_and_keeps_hidden_schedule():
    target = e.target_payload()
    assert target["formal_evidence"] is True
    assert len(target["expected_records"]) == 16
    assert target["write_cut_extinction_required"] is False
    assert target["birth_pair_wins_required"] is False
    assert target["result_baked_candidates"] == []
    assert target["result_baked_coordinate_filter"] == []
    assert target["result_baked_sign_or_effect_threshold"] is None
    assert target["criteria"]["required_source_count"] == 7
    for seed in e.FORMAL_SEEDS:
        context = e._context_schedule(seed, e.Parameters())
        assert context["balanced_high_low"] is True
        assert context["dwell_lengths_nonconstant"] is True
        assert context["subject_visible"] is False
        assert context["policy_consumer"] is False
        assert context["subject_graph_consumer"] is False
        assert context["feedback_consumer"] is False
        assert context["best_tick_periodic_accuracy_max_p96"] < 0.80


def test_sg52i_formal_gate_does_not_require_control_extinction_or_birth_pair_wins(tmp_path):
    target = {"canonical_sha256": "formal-target", "criteria": e.target_payload()["criteria"]}
    record_dir = tmp_path / "records"; record_dir.mkdir()
    for seed in e.FORMAL_SEEDS:
        for recoding in e.RECODINGS:
            row = _synthetic_record(seed, recoding, "formal-target")
            (record_dir / f"{seed}__{recoding}.json").write_text(json.dumps(row), encoding="utf-8")
    report, assessment, execution = e.assemble_formal(record_dir=record_dir, output_root=tmp_path / "out", target=target)
    assert assessment["qualified"] is True
    assert assessment["qualified_source_count"] == 8
    assert report["write_cut_extinction_required"] is False
    assert report["birth_pair_wins_required"] is False
    assert execution["completed_records"] == 16


def test_sg52i_requires_seven_of_eight_sources_and_positive_source_mean_context(tmp_path):
    target = {"canonical_sha256": "formal-target", "criteria": e.target_payload()["criteria"]}
    record_dir = tmp_path / "records"; record_dir.mkdir()
    failing = e.FORMAL_SEEDS[-1]
    for seed in e.FORMAL_SEEDS:
        for recoding in e.RECODINGS:
            context = -0.2 if seed == failing else 0.1
            row = _synthetic_record(seed, recoding, "formal-target", context=context)
            (record_dir / f"{seed}__{recoding}.json").write_text(json.dumps(row), encoding="utf-8")
    _, assessment, _ = e.assemble_formal(record_dir=record_dir, output_root=tmp_path / "out", target=target)
    assert assessment["qualified"] is True
    assert assessment["qualified_source_count"] == 7

    # A second failing source drops the preregistered 7/8 formal gate.
    second = e.FORMAL_SEEDS[-2]
    for recoding in e.RECODINGS:
        row = _synthetic_record(second, recoding, "formal-target", good=False, context=0.1)
        (record_dir / f"{second}__{recoding}.json").write_text(json.dumps(row), encoding="utf-8")
    _, assessment2, _ = e.assemble_formal(record_dir=record_dir, output_root=tmp_path / "out2", target=target)
    assert assessment2["qualified"] is False
    assert assessment2["qualified_source_count"] == 6


def test_sg52i_checked_in_target_keeps_frozen_sources_while_sg52h_result_doc_may_evolve():
    project = Path(__file__).resolve().parents[1]
    target_path = project / "studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_v1/target.json"
    payload = json.loads(target_path.read_text(encoding="utf-8"))
    source_identity = payload["source_identity"]
    core = {key: value for key, value in payload.items() if key not in {"canonical_sha256", "source_identity"}}
    assert core == e.target_payload()
    assert payload["canonical_sha256"] == e._canonical_sha256({**core, "source_identity": source_identity})
    live_result_doc = "docs/results/SG52H_LONGRUN_ENDOGENOUS_VALUE_SELECTION_DEVELOPMENT.md"
    for item in source_identity:
        if item["path"] == live_result_doc:
            continue
        path = project / item["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"], item["path"]
    result_text = (project / live_result_doc).read_text(encoding="utf-8")
    assert "4/4 records" in result_text
    assert "intact/write-cut" in result_text
    assert "ordinary hereditary value mutation" in result_text
    assert payload["stage"] == "SG-52I"
    assert payload["formal_evidence"] is True
    assert len(payload["expected_records"]) == 16
