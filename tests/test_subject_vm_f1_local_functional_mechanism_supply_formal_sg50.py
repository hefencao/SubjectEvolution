from pathlib import Path
import json

from se.experiments import subject_vm_f1_local_functional_mechanism_supply_formal_sg50 as formal
from se.experiments import subject_vm_f1_local_functional_mechanism_supply_sg50 as sg50


def test_sg50_formal_gate_is_supply_plus_absolute_and_content_specific_sorting():
    c=formal.Criteria(); c.validate()
    assert c.required_supply_interpretable_sources == 6
    assert c.required_sorting_qualified_sources == 6
    assert c.require_positive_median is True
    assert formal.EXPECTED_RECORD_COUNT == 144


def test_sg50_formal_wrapper_delegates_frozen_subject_paths(monkeypatch, tmp_path: Path):
    seen={}
    def trait(**kwargs): seen['trait']=kwargs; return {'x':1}
    def eco(**kwargs): seen['eco']=kwargs; return {'y':2}
    monkeypatch.setattr(sg50,'run_trait_record',trait)
    monkeypatch.setattr(sg50,'run_ecology_record',eco)
    assert formal.run_trait_record(source_seed=1,trait_seed=2,variant_index=3,mode='identity',output_root=tmp_path)=={'x':1}
    assert formal.run_ecology_record(source_seed=1,ecology_seed=4,mode='zero-content-control',output_root=tmp_path)=={'y':2}
    assert seen['trait']['source_seed']==1 and seen['trait']['trait_seed']==2 and seen['trait']['variant_index']==3
    assert seen['eco']['source_seed']==1 and seen['eco']['ecology_seed']==4


def test_sg50_formal_health_keeps_trait_out_of_world_and_requires_balanced_ecology():
    traits={'unique_structure_count':8,'all_identity_thought_paths_active':True}
    base={
      'initial_variant_abundance':{'alive':[8]*8},
      'assignment_audit':{'exactly_balanced':True,'uses_world_outcome':False,'uses_capacity_trait':False,'uses_fitness':False},
      'thought_event_accounting':{'emitted_events':1},'thought_recall_accounting':{'selected_events':1},
      'actions_observed':8,'final_lifetime_acquired_delta_l1':1.0,'structural_mutation_during_sorting':False,
      'trait_identity_world_consumer':False,
    }
    h=formal._ecology_health(identity=base,zero=base,traits=traits)
    assert all(h.values())
    contaminated={**base,'trait_identity_world_consumer':True}
    assert formal._ecology_health(identity=contaminated,zero=base,traits=traits)['trait_not_world_consumer'] is False


def test_sg50_formal_claim_boundary_requires_no_mutation_selection_prequalification():
    # Target is added only after wrapper-equivalence freeze; source-level invariant stays testable before target exists.
    source=Path('src/se/experiments/subject_vm_f1_local_functional_mechanism_supply_formal_sg50.py').read_text(encoding='utf-8')
    assert 'mutation-selection integration' in source
    assert 'probe fitness' in source


def test_sg50_formal_target_is_frozen_and_disjoint_from_development():
    target_path=Path('protocols/targets/subject_vm_f1_local_functional_mechanism_supply_sg50_v1.json')
    target=json.loads(target_path.read_text(encoding='utf-8'))
    checked=formal.verify_target(target_path=target_path,project_root=Path('.'))
    assert checked['passed'] is True
    assert checked['source_count'] == 8
    assert checked['expected_record_count'] == 144
    flat=[int(row[k]) for row in target['sources'] for k in ('source_seed','trait_seed','ecology_seed')]
    assert len(flat) == len(set(flat)) == 24
    development={x for triple in sg50.DEVELOPMENT_SOURCES for x in triple}
    assert not (set(flat) & development)
    assert target['claim_boundary']['development_prevalence_threshold_used'] is False
    assert target['claim_boundary']['development_effect_size_threshold_used'] is False
    assert target['claim_boundary']['mutation_selection_integration_qualified'] is False
