from pathlib import Path
import json
import numpy as np

from se.experiments.subject_vm_f1_local_capacity_lineage_sorting_sg49 import Parameters, _assignment, _load_traits, route_audit


def test_sg49_contract_and_route_are_trait_observer_only():
    Parameters().validate()
    audit=route_audit()
    assert audit["all_standing_variants_enter_ecology"] is True
    assert audit["filters_unhealthy_variants"] is False
    assert audit["trait_fitness_consumer"] is False
    assert audit["new_structural_mutation_during_sorting"] is False
    assert audit["selection_qualification_authorized"] is False


def test_sg49_balanced_assignment_does_not_need_trait_values():
    rows=np.arange(64,dtype=np.int32); entity=np.arange(1000,1064,dtype=np.uint64)
    mapping=_assignment(rows,entity,ecology_seed=49301,variant_count=4)
    assert [sum(v==i for v in mapping.values()) for i in range(4)] == [16,16,16,16]


def test_sg49_frozen_trait_stratification_preserves_unhealthy_variants():
    traits=_load_traits(Path("."))
    assert sum(int(v["mechanism_capable"]) for source in traits.values() for v in source.values()) == 4
    assert sum(int(not v["mechanism_capable"]) for source in traits.values() for v in source.values()) == 4
    for source in traits.values():
        for row in source.values():
            assert (row["thought_content_uplift"] is not None) == row["mechanism_capable"]


def test_sg49_reuses_frozen_f1_density_material_flux_owner():
    fp=Parameters().f1(); fp.validate()
    assert fp.founders == 64 and fp.max_entities == 192 and fp.cycles == 128
    assert fp.experience_density_multiplier == 2


def test_sg49_frozen_development_keeps_continuous_rank_descriptive():
    report=json.loads(Path("studies/d1z_subject_vm_f1_local_capacity_lineage_sorting_sg49_v1/frozen/development_report.json").read_text(encoding="utf-8"))
    assert report["record_count"] == 4
    assert report["selection_qualification"] is False
    uplifts=[row["mechanism_capability_sorting"]["thought_specific_capable_sorting_uplift"] for row in report["sources"]]
    assert all(value > 0 for value in uplifts)
    fine=[row["healthy_variant_uplift_order"]["signed_pair_concordance"] for row in report["sources"]]
    assert fine == [1.0,-1.0]
