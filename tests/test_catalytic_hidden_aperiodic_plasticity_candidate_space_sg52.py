from pathlib import Path

import numpy as np

from se.experiments import catalytic_hidden_aperiodic_plasticity_candidate_space_sg52 as sg52d


def test_sg52d_contract_is_result_blind_and_selection_free():
    p = sg52d.Parameters(); p.validate()
    audit = sg52d.route_audit()
    assert p.variant_count == 8 and p.cycles == 512
    assert audit["variant_selection"] == "first-N-by-stable-entity-identity"
    assert audit["variant_selection_reads_outcome"] is False
    assert audit["common_garden_trait_is_fitness"] is False
    assert audit["structural_mutation_during_assay"] is False
    assert audit["correct_action_or_hidden_regime_enters_subject_path"] is False


def test_sg52d_evaluation_cfg_disables_new_structural_mutation():
    p=sg52d.Parameters(); f1p=sg52d._f1_parameters(p)
    from se.experiments import catalytic_feedback_network_incubation_f1_within_world_selection as shared
    cfg=sg52d._evaluation_cfg(shared._formal_cfg,seed=p.sources[0][1],f1p=f1p)
    assert cfg.subject_vm.feedback_plasticity.evolution.enabled is False
    assert cfg.subject_vm.topology_evolution.enabled is False
    assert cfg.subject_vm.feedback_ingress.evolution.enabled is False
    assert cfg.subject_vm.feedback_plasticity.enabled is True


def test_sg52d_assembler_requires_unfiltered_complete_panel(tmp_path: Path):
    p=sg52d.Parameters()
    rd=tmp_path/"records";rd.mkdir()
    import json
    for source,evaluation in p.sources:
        for variant in range(p.variant_count):
            record={
                "source_seed":source,"evaluation_seed":evaluation,"variant":variant,
                "source_entity_id":source*100+variant,"structure_sha256":f"sha-{source}-{variant}",
                "mechanism_healthy": variant < 2,
                "beneficial_retained_plasticity": variant == 0,
                "retained_plasticity_context_adaptation_contrast": 0.1 if variant==0 else (-0.1 if variant==1 else None),
            }
            (rd/f"{source}__v{variant}.json").write_text(json.dumps(record))
    out=tmp_path/"report.json"
    report=sg52d.assemble_development(record_dir=rd,output=out,p=p)
    assert report["authorization_gate"]["beneficial_mechanism_healthy_candidate_reachable_in_each_source"] is True
    assert report["authorization_gate"]["standing_panel_contains_nonbeneficial_or_inactive_comparison_in_each_source"] is True
    assert report["authorization_gate"]["panel_average_positive_not_required"] is True
    assert report["status"].startswith("DEVELOPMENT-BENEFICIAL")


def test_sg52d_fresh_operator_requires_full_panel_and_no_resume_contract():
    script = Path("studies/d1z_catalytic_hidden_aperiodic_plasticity_candidate_space_sg52_v1/run_development_fresh_processes.py").read_text()
    assert "range(8)" in script
    assert "expected 16 completed records" in script
    assert "output-root must be empty" in script
    assert "assemble-development" in script
