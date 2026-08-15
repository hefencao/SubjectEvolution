from pathlib import Path

from se.experiments.subject_vm_heritable_attribution_capacity_variation_sg46 import Parameters
from se.subject_vm.storage import SubjectVMStorage


def test_sg46_reuses_f1_standing_plasticity_mutation_without_topology_search():
    p = Parameters()
    p.validate()
    assert p.variant_count == 8
    assert p.standing_variation_generations == 3
    assert p.mutation_probability == 0.75
    assert p.node_eligibility_probability == 0.50
    assert p.edge_eligibility_probability == 0.50
    source = Path("src/se/experiments/subject_vm_heritable_attribution_capacity_variation_sg46.py").read_text(encoding="utf-8")
    assert "topology_evolution=replace" in source
    assert "enabled=False" in source
    assert "feedback_plasticity" in source
    assert "selection" in source


def test_sg46_uses_authoritative_full_structural_owner_list():
    names = SubjectVMStorage.structural_array_names()
    assert "node_eligibility_temporal_mix" in names
    assert "edge_eligibility_temporal_mix" in names
    source = Path("src/se/experiments/subject_vm_heritable_attribution_capacity_variation_sg46.py").read_text(encoding="utf-8")
    assert "structural_array_names()" in source
    assert "STRUCTURAL_ARRAYS" not in source


def test_sg46_contract_is_outcome_free_before_variant_evaluation():
    text = Path("studies/d1z_subject_vm_heritable_attribution_capacity_variation_sg46_v1/README.md").read_text(encoding="utf-8")
    assert "outcome-free" in text
    assert "不做 selection" in text
    assert "不启用 topology evolution" in text
    assert "不选择最好 variant" in text


def test_sg46_frozen_development_preserves_local_variation_boundary():
    import json
    report=json.loads(Path('studies/d1z_subject_vm_heritable_attribution_capacity_variation_sg46_v1/development/development_report.json').read_text(encoding='utf-8'))
    diagnosis=json.loads(Path('studies/d1z_subject_vm_heritable_attribution_capacity_variation_sg46_v1/development/diagnosis.json').read_text(encoding='utf-8'))
    assert report['source_count']==2
    assert diagnosis['status']=='DEVELOPMENT-HERITABLE-LOCAL-ATTRIBUTION-CAPACITY-VARIATION-OBSERVED'
    assert diagnosis['interpretation']['heritable_learning_structure_variation_exists'] is True
    assert diagnosis['interpretation']['variation_changes_attribution_learning_capacity'] is True
    assert diagnosis['interpretation']['generalization_qualified'] is False
    for source in report['sources']:
        health=source['source_health']
        assert health['inheritance_replica_exact_count']==8
        assert health['dynamic_zero_variant_count']==8
        assert health['thought_history_zero_variant_count']==8
        assert health['min_causal_edge_range']>0.05
        assert health['mean_distributed_reweight_range']>0.10
