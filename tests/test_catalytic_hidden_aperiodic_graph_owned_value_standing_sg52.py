from pathlib import Path
import json

import numpy as np

from se.experiments import catalytic_hidden_aperiodic_graph_owned_value_standing_sg52 as e
from se.experiments import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from se.runtime.sim import Simulation


def _panel(tmp_path: Path, *, seed: int, recoding: str, candidate_index: int):
    p = e.Parameters(); p.validate()
    cfg = e._configured(shared._formal_cfg, seed=seed, p=p, recoding=recoding)
    sim = Simulation(cfg, tmp_path / f"runtime-{seed}-{recoding}", backend="cpu")
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    ordered = alive[np.argsort(sim.entities.entity_id[alive], kind="stable")]
    panel = e._standing_panel(sim, ordered[0::2], candidate_index=candidate_index, p=p)
    return sim, ordered[0::2], panel


def test_sg52g_route_distinguishes_initializer_from_ordinary_runtime_owner():
    e.Parameters().validate()
    audit = e.route_audit()
    assert audit["candidate_generation_is_experiment_initializer"] is True
    assert audit["candidate_generation_is_lifecycle_birth_event"] is False
    assert audit["candidate_generation_mutation_cost_applied"] is False
    assert audit["candidate_outcome_filtering"] is False
    assert audit["candidate_mechanism_eligible_indices"] == list(e.ACTIVE_CANDIDATE_INDICES)
    assert audit["one_candidate_per_world_replicated_across_all_32_pairs"] is True
    assert audit["evaluation_structural_mutation"] is False
    assert audit["selection_authorized_by_development"] is False


def test_sg52g_frozen_panel_is_identical_across_worlds_and_installs_one_active_genotype(tmp_path):
    sim_a, donors_a, panel_a = _panel(
        tmp_path, seed=52501, recoding="rest-contained", candidate_index=3
    )
    sim_b, donors_b, panel_b = _panel(
        tmp_path, seed=52502, recoding="signal-contained", candidate_index=3
    )
    assert panel_a["candidate_panel_sha256"] == e.CANDIDATE_PANEL_SHA256
    assert panel_b["candidate_panel_sha256"] == e.CANDIDATE_PANEL_SHA256
    assert panel_a["candidates"] == panel_b["candidates"]
    assert panel_a["mechanism_eligible_candidate_indices"] == list(e.ACTIVE_CANDIDATE_INDICES)
    assert sum(bool(c["fact_gate_nonzero"]) for c in panel_a["candidates"]) == len(e.ACTIVE_CANDIDATE_INDICES)
    assert panel_a["selected_candidate"]["fact_gate_nonzero"] is True
    assert panel_a["only_node_modulation_fields_mutated"] is True

    for sim, donors in ((sim_a, donors_a), (sim_b, donors_b)):
        storage = sim.subject_vm.storage
        assert storage is not None
        fact = storage.node_modulation_gate[donors][:, e.sg52f.FACT_NODES]
        assert np.unique(fact, axis=0).shape[0] == 1
        assert np.any(np.abs(fact[0]) > 0.0)
        topo = storage.cfg.topology_evolution
        assert topo.enabled is True
        assert topo.mutation_probability == 0.0
        assert topo.node_modulation_probability == 0.0


def test_sg52g_mechanism_eligibility_is_pre_world_fact_causal_not_outcome_filter(tmp_path):
    _, _, panel = _panel(tmp_path, seed=52501, recoding="rest-contained", candidate_index=3)
    projected = tuple(
        int(c["candidate_index"]) for c in panel["candidates"] if bool(c["fact_gate_nonzero"])
    )
    assert projected == e.ACTIVE_CANDIDATE_INDICES
    for c in panel["candidates"]:
        if int(c["candidate_index"]) in e.ACTIVE_CANDIDATE_INDICES:
            assert c["mutated_node_is_objective_fact"] is True
        else:
            assert c["fact_gate_nonzero"] is False
    assert panel["uses_outcome"] is False
    assert panel["uses_hidden_regime"] is False
    assert panel["uses_reward_or_designer_value"] is False


def test_sg52g_assembler_requires_all_28_frozen_records_and_has_no_selection_gate(tmp_path):
    p = e.Parameters(); p.validate()
    record_dir = tmp_path / "records"; record_dir.mkdir()
    template_candidates = [
        {
            "candidate_index": i,
            "fact_gate_nonzero": i in e.ACTIVE_CANDIDATE_INDICES,
            "full_modulation_vector": [float(i)] + [0.0] * 28,
            "mutated_node": 8 + (i % 21) if i in e.ACTIVE_CANDIDATE_INDICES else None,
            "fact_gate_l1": 0.1 if i in e.ACTIVE_CANDIDATE_INDICES else 0.0,
        }
        for i in range(e.CANDIDATE_COUNT)
    ]
    for candidate_index in e.ACTIVE_CANDIDATE_INDICES:
        for seed in p.evaluation_seeds:
            for recoding in p.recodings:
                pair = {
                    "mechanism_evaluable": True,
                    "intact_minus_cut_context_adaptation": 0.01,
                    "intact_minus_cut_final_alive": 1,
                    "intact_minus_cut_cumulative_births": 2,
                }
                row = {
                    "schema": e.RECORD_SCHEMA,
                    "candidate_index": candidate_index,
                    "evaluation_seed": seed,
                    "recoding": recoding,
                    "candidate_panel_sha256": e.CANDIDATE_PANEL_SHA256,
                    "hard_mechanism_gate": {"all": True},
                    "standing_panel": {
                        "mechanism_eligible_candidate_indices": list(e.ACTIVE_CANDIDATE_INDICES),
                        "candidates": template_candidates,
                        "selected_candidate": template_candidates[candidate_index],
                    },
                    "pair_observations": [pair],
                    "pair_outcomes_summary": {
                        "final_alive_pair_wins": {"intact": 1, "write-cut": 0, "ties": 31},
                        "cumulative_birth_pair_wins": {"intact": 1, "write-cut": 0, "ties": 31},
                        "intact_minus_cut_final_alive_pair_wins": 1,
                        "intact_minus_cut_birth_pair_wins": 1,
                    },
                }
                e._record_path(record_dir, candidate_index, seed, recoding).write_text(
                    json.dumps(row), encoding="utf-8"
                )
    report = e.assemble_development(
        record_dir=record_dir, output=tmp_path / "development_report.json", p=p
    )
    assert report["record_count"] == 28
    assert report["expected_record_count"] == 28
    assert report["mechanism_eligible_candidate_indices"] == list(e.ACTIVE_CANDIDATE_INDICES)
    assert report["selection_authorized_by_this_report"] is False
    assert report["formal_evidence"] is False
