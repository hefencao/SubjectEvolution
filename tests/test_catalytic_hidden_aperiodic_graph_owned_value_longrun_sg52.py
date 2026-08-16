from pathlib import Path
import json

from se.experiments import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from se.experiments import catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52 as e


def test_sg52h_returns_to_longrun_selection_without_sg52g_winner():
    p = e.Parameters()
    p.validate()
    audit = e.route_audit()
    assert audit["fixed_candidate_assay_continues"] is False
    assert audit["sg52g_candidate_identity_enters_founder"] is False
    assert audit["sg52g_candidate_identity_enters_mutation"] is False
    assert audit["sg52g_candidate_identity_enters_fitness"] is False
    assert audit["task_exposure_filter_applied"] is False
    assert audit["objective_fact_coordinate_count"] == 21
    assert audit["generic_topology_mutation_families"] == ["node_modulation_gate"]
    assert p.cycles == 1024
    assert p.population_scale == 8
    assert e._f1p(p).founders == 512
    assert e._f1p(p).max_entities == 1536
    assert e._f1p(p).objects_per_cycle == 256


def test_sg52h_hidden_schedules_are_frozen_balanced_aperiodic_and_hidden():
    p = e.Parameters()
    payload = e.target_payload(p)
    assert payload["expected_records"] == [
        {"seed": 52721, "recoding": "rest-contained"},
        {"seed": 52721, "recoding": "signal-contained"},
        {"seed": 52722, "recoding": "rest-contained"},
        {"seed": 52722, "recoding": "signal-contained"},
    ]
    assert payload["result_baked_candidates"] == []
    assert payload["result_baked_coordinate_filter"] == []
    assert payload["result_baked_sign_or_effect_threshold"] is None
    for seed in p.seeds:
        context = e._context_schedule(seed, p)
        assert context["balanced_high_low"] is True
        assert context["dwell_lengths_nonconstant"] is True
        assert context["subject_visible"] is False
        assert context["policy_consumer"] is False
        assert context["subject_graph_consumer"] is False
        assert context["feedback_consumer"] is False
        assert context["dwell_palette"] == [32, 40, 48, 56, 72, 80, 88, 96]
        assert context["best_tick_periodic_accuracy_max_p96"] < 0.80


def test_sg52h_config_keeps_full_value_owner_and_only_modulation_mutation():
    p = e.Parameters()
    cfg = e._configured(shared._formal_cfg, seed=52721, p=p, recoding="rest-contained")
    topo = cfg.subject_vm.topology_evolution
    assert topo.enabled is True
    assert topo.mutation_probability == 0.75
    assert topo.node_modulation_probability == 0.65
    assert topo.gate_mutation_std == 0.25
    assert (topo.gate_min, topo.gate_max) == (-1.5, 1.5)
    for name in (
        "node_expression_probability", "node_operator_probability", "node_phase_probability",
        "node_input_probability", "node_output_probability", "node_retention_probability",
        "edge_expression_probability", "edge_routing_probability", "edge_parameter_probability",
    ):
        assert getattr(topo, name) == 0.0
    assert cfg.policy.mutation_probability == 0.0
    assert cfg.subject_vm.feedback_ingress.evolution.enabled is False
    assert cfg.subject_vm.feedback_plasticity.evolution.enabled is False
    assert cfg.subject_vm.feedback_ingress.max_ingress_paths == 21
    assert cfg.subject_vm.total_node_capacity == 32
    assert topo.max_expressed_nodes == 29
    assert topo.max_expressed_edges == 0
    assert len(e.FACT_COORDINATES) == 21
    assert e.FACT_COORDINATES[0] == "objective_delta.energy"
    assert e.FACT_COORDINATES[-1] == "resolution_energy_cost"
    assert "resolution_internal_resource_delta.0" in e.FACT_COORDINATES


def test_sg52h_assembler_is_descriptive_all_coordinates_no_winner(tmp_path):
    p = e.Parameters()
    target = {"canonical_sha256": "frozen-target"}
    record_dir = tmp_path / "records"
    record_dir.mkdir()
    coordinate_rows = [
        {
            "coordinate_index": i,
            "node_index": 8 + i,
            "coordinate": name,
            "intact_nonzero_subjects": 2,
            "write_cut_nonzero_subjects": 1,
            "intact_minus_write_cut_nonzero_subjects": 1,
            "intact_mean_gate": 0.1,
            "write_cut_mean_gate": 0.0,
            "intact_minus_write_cut_mean_gate": 0.1,
            "intact_mean_abs_gate": 0.1,
            "write_cut_mean_abs_gate": 0.0,
            "intact_minus_write_cut_mean_abs_gate": 0.1,
        }
        for i, name in enumerate(e.FACT_COORDINATES)
    ]
    for seed in p.seeds:
        for recoding in p.recodings:
            row = {
                "schema": e.RECORD_SCHEMA,
                "seed": seed,
                "recoding": recoding,
                "target_sha256": "frozen-target",
                "hard_mechanism_gate": {"mechanism": True},
                "selection_contrast": {
                    "intact_minus_cut_final_alive": 1,
                    "intact_minus_cut_living_lineages": 1,
                    "intact_minus_cut_cumulative_births": 1,
                    "intact_minus_cut_final_alive_pair_wins": 1,
                    "intact_minus_cut_birth_pair_wins": 1,
                },
                "context_adaptation_audit": {
                    "intact_minus_cut_context_adaptation_contrast": 0.01
                },
                "final_coordinate_contrasts": coordinate_rows,
            }
            (record_dir / f"{seed}__{recoding}.json").write_text(
                json.dumps(row), encoding="utf-8"
            )
    report = e.assemble_development(
        record_dir=record_dir,
        output=tmp_path / "development_report.json",
        target=target,
        p=p,
    )
    assert report["status"] == "DEVELOPMENT-LONGRUN-VALUE-SELECTION-PANEL-COMPLETE"
    assert report["formal_authorized_by_this_report"] is False
    assert report["winner_or_topk_selector"] is None
    assert len(report["coordinate_summaries_all_21_no_ranking"]) == 21
    assert report["record_count"] == 4


def test_sg52h_checked_in_target_is_exact_and_source_bound():
    project = Path(__file__).resolve().parents[1]
    target = project / "studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52_v1/target.json"
    payload = e.load_and_verify_target(project=project, target=target)
    assert payload["stage"] == "SG-52H"
    assert len(payload["source_identity"]) >= 5
    assert payload["canonical_sha256"]
