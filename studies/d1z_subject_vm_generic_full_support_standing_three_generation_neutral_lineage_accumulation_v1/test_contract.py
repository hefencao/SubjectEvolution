from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("v0435_contract_test_owner", HERE / "contract.py")
assert SPEC and SPEC.loader
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def test_frozen_budget_panels_generations_and_identity_mapping():
    assert C.PANEL_SEEDS["P1"] == tuple(range(170101, 170133))
    assert C.PANEL_SEEDS["P2"] == tuple(range(170133, 170165))
    assert C.FOUNDER_ROWS == 24 and C.REPLACEMENT_GENERATIONS == 3
    assert C.LINEAGES == 1536 and C.FIXED_BIRTHS == 4608
    assert C.descendant_identity(170101, 0, 1) == (170200001, 170300001, 0)
    assert C.descendant_identity(170101, 0, 3) == (170200003, 170300003, 2)
    assert C.descendant_identity(170164, 23, 3) == (170204608, 170304608, 4607)


def test_standing_profile_is_exact_v0432_profile_and_existing_anchors():
    cfg = C.standing_subject_vm_config()
    assert cfg == C.BASE.profile_subject_vm_config("standing-full-support")
    top = cfg.topology_evolution
    fi = cfg.feedback_ingress.evolution
    fp = cfg.feedback_plasticity.evolution
    assert top.mutation_probability == fi.mutation_probability == fp.mutation_probability == 0.75
    assert all(
        getattr(top, name) == 0.65
        for name in (
            "node_expression_probability", "node_operator_probability", "node_phase_probability",
            "node_input_probability", "node_output_probability", "node_modulation_probability",
            "edge_expression_probability", "edge_routing_probability", "edge_parameter_probability",
        )
    )
    assert (fi.port_mutation_probability, fi.gate_mutation_probability) == (0.65, 0.65)
    assert (fp.node_eligibility_probability, fp.edge_eligibility_probability, fp.disable_probability) == (0.5, 0.5, 0.05)


def test_historical_founder_three_generation_lineage_is_deterministic_without_fresh_170_supply():
    rt = C.V2.candidate_runtime(146124)
    src = rt.storage
    assert src is not None
    a = C.evolve_lineage(src, source_row=0, seed=170101, founder_row=0)
    b = C.evolve_lineage(src, source_row=0, seed=170101, founder_row=0)
    assert a["all_generations_executed"] is b["all_generations_executed"] is True
    assert len(a["generations"]) == len(b["generations"]) == 3
    assert [x["entity_id"] for x in a["generations"]] == [170200001, 170200002, 170200003]
    assert [x["structural_sha256"] for x in a["generations"]] == [x["structural_sha256"] for x in b["generations"]]
    assert [x["topology_accounting"] for x in a["generations"]] == [x["topology_accounting"] for x in b["generations"]]
    assert [x["feedback_ingress_accounting"] for x in a["generations"]] == [x["feedback_ingress_accounting"] for x in b["generations"]]
    assert [x["feedback_plasticity_accounting"] for x in a["generations"]] == [x["feedback_plasticity_accounting"] for x in b["generations"]]


def test_axis_summary_is_structural_and_joint_requires_query_plus_downstream():
    rt = C.V2.candidate_runtime(146124)
    src = rt.storage
    assert src is not None
    c = C.classifier(src, 0)
    axes = C.axis_summary(c)
    assert set(axes) == {"query", "reader", "locus", "fact", "future", "downstream", "joint"}
    assert axes["joint"] == bool(axes["query"] and axes["downstream"])
    assert c["world_or_fitness_outcome_used"] is False


def test_frozen_target_and_postexec_result_are_compatible():
    import json
    target=json.loads((HERE/"target.json").read_text(encoding="utf-8"))
    assert target["canonical_sha256"]=="fe358515a8667f13e73426ded471eea6f89a2352ad37b640cbd5367ead202a27"
    assert target["lineage_count"] == 1536 and target["total_fixed_births"] == 4608
    assert target["replacement_generations"] == 3
    assert target["standing_profile"]["exact_v0432_config_reuse"] is True
    assert target["horizon_authority"]["selected_from_v0433_or_v0434_outcome"] is False
    assert target["lineage_contract"]["fitness_or_selection_parent_choice"] is False
    assert target["estimands"]["no_horizon_extension"] is target["estimands"]["no_near_miss_branching"] is True
    assert target["execution_contract"]["result_root_absent_at_freeze"] is True
    assert target["selection_qualification"] is target["V7_authorized"] is False
    result_path=C.RESULT_ROOT/"result.json"
    assert result_path.is_file()
    result=json.loads(result_path.read_text(encoding="utf-8"))
    assert result["target_identity"]==target["canonical_sha256"]
    assert result["lineage_count"]==1536 and result["fixed_births"]==4608 and result["replacement_generations"]==3
    assert result["panels"]["P1"]["eligible_founder_first_joint_generation"]=={"1":0,"2":1,"3":0,"none":203}
    assert result["panels"]["P2"]["eligible_founder_first_joint_generation"]=={"1":0,"2":1,"3":0,"none":171}
