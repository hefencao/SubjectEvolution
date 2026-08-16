from pathlib import Path
import json
import tempfile

import numpy as np

from se.experiments import subject_vm_f1_local_functional_mechanism_supply_sg50 as sg50
from se.experiments import subject_vm_f1_local_thought_learning_capacity_sg48 as sg48


def test_sg50_contract_decomposes_supply_from_sorting_without_trait_fitness():
    p=sg50.Parameters();p.validate()
    assert p.variant_count == 8
    assert p.founders // p.variant_count == 8
    audit=sg50.route_audit()
    assert audit["sg49_functional_capable_variants"] == 5
    assert audit["sg49_total_variants"] == 32
    assert audit["sg49_sources_without_capable_variant"] == 4
    assert audit["trait_fitness_consumer"] is False
    assert audit["trait_mutation_consumer"] is False
    assert audit["development_selection_qualification"] is False
    assert audit["mutation_selection_integration_qualified"] is False


def test_sg50_widened_panel_preserves_frozen_sg48_first_four_exact():
    with tempfile.TemporaryDirectory(prefix="sg50_panel_") as a, tempfile.TemporaryDirectory(prefix="sg48_panel_") as b:
        wide=sg50._generate_f1_variants(source_seed=50001,runtime_dir=Path(a),p=sg50.Parameters())
        frozen=sg48._generate_f1_variants(source_seed=50001,runtime_dir=Path(b),p=sg48.Parameters())
    assert wide["selected_variant_count"] == 8
    assert wide["unique_selected_structure_count"] == 8
    assert wide["dynamic_zero"] is True
    assert [v["structure_sha256"] for v in wide["variants"][:4]] == [v["structure_sha256"] for v in frozen["variants"]]
    assert wide["authoritative_structural_arrays"] == frozen["authoritative_structural_arrays"]


def test_sg50_conditional_sorting_is_posthoc_and_handles_unidentifiable_supply():
    p=sg50.Parameters()
    base={
        "initial_variant_abundance":{"alive":[8]*8},
        "final_variant_abundance":{"alive":[8,8,8,8,8,8,8,8]},
        "trait_identity_world_consumer":False,
    }
    traits={"variants":[{"variant":i,"mechanism_capable":False} for i in range(8)]}
    out=sg50._conditional_sorting(identity=base,zero=base,traits=traits,p=p)
    assert out["interpretable"] is False
    assert out["identity_capable_minus_incapable_alive_change"] is None
    assert out["selection_qualification"] is False

    traits={"variants":[{"variant":i,"mechanism_capable":i<2} for i in range(8)]}
    identity={**base,"final_variant_abundance":{"alive":[10,10,7,7,7,7,7,7]}}
    zero={**base,"final_variant_abundance":{"alive":[8,8,8,8,8,8,8,8]}}
    out=sg50._conditional_sorting(identity=identity,zero=zero,traits=traits,p=p)
    assert out["interpretable"] is True
    assert out["identity_capable_minus_incapable_alive_change"] == 3.0
    assert out["zero_capable_minus_incapable_alive_change"] == 0.0
    assert out["thought_specific_sorting_uplift"] == 3.0


def test_sg50_route_audit_file_matches_code_boundary():
    frozen=json.loads(Path("studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/route_audit.json").read_text(encoding="utf-8"))
    live=sg50.route_audit()
    for key in (
        "status","observer_panel_variant_count","variant_selection","trait_fitness_consumer",
        "trait_mutation_consumer","structural_mutation_during_conditional_sorting",
        "development_selection_qualification","mutation_selection_integration_qualified",
        "prediction_generalization_topology_layer_added",
    ):
        assert frozen[key] == live[key]


def test_sg50_frozen_development_evidence_and_formal_boundary():
    report=json.loads(Path("studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/frozen/development_report.json").read_text(encoding="utf-8"))
    diagnosis=json.loads(Path("studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/frozen/development_diagnosis.json").read_text(encoding="utf-8"))
    assert report["record_count"] == 36
    assert report["functional_supply"]["mechanism_capable_variants"] == 5
    assert report["functional_supply"]["total_variants"] == 16
    assert report["functional_supply"]["sources_with_both_classes"] == 2
    assert diagnosis["status"] == "DEVELOPMENT-SUPPLY-IDENTIFIABLE-CONDITIONAL-SORTING-MIXED-ABSOLUTE-DIRECTION"
    assert sum(int(s["absolute_identity_direction_positive"]) for s in diagnosis["sources"]) == 1
    assert all(s["thought_specific_uplift_positive"] for s in diagnosis["sources"])
    assert diagnosis["interpretation"]["mutation_selection_integration_qualified"] is False
