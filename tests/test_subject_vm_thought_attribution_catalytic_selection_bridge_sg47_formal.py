from pathlib import Path
from se.experiments.subject_vm_thought_attribution_catalytic_selection_bridge_formal_sg47 import FormalCriteria,FormalScale

def test_sg47_formal_reuses_f1_v16_scale_and_direction_gate():
    s=FormalScale();s.validate();assert (s.founders,s.cycles,s.objects_per_cycle,s.experience_density_multiplier)==(512,1024,256,2)
    c=FormalCriteria();c.validate();assert c.minimum_positive_final_alive_sources==6 and c.content_uplift_minimum_positive_final_alive_sources==6

def test_sg47_formal_forbids_new_layer_and_probe_fitness_by_source_contract():
    text=Path('src/se/experiments/subject_vm_thought_attribution_catalytic_selection_bridge_formal_sg47.py').read_text(encoding='utf-8')
    assert "'adds_network_nodes_or_layers':False" in text
    assert "'uses_probe_fitness':False" in text
    assert 'run_world_with_parameters' in text


def test_sg47_formal_wrapper_equivalence_is_frozen_exact():
    import json
    d=json.loads(Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/formal_wrapper_equivalence.json').read_text(encoding='utf-8'))
    assert d['canonical_json_exact'] is True
    assert d['frozen_development_record_canonical_sha256']==d['formal_wrapper_rerun_canonical_sha256']
    assert d['scientific_identity_changed'] is False


def test_sg47_frozen_formal_target_verifies():
    from se.experiments.subject_vm_thought_attribution_catalytic_selection_bridge_formal_sg47 import verify_target
    result=verify_target(target_path=Path('protocols/targets/subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1.json'),project_root=Path('.'))
    assert result['passed'] is True
    assert result['formal_seed_count']==8 and result['expected_worlds']==16
