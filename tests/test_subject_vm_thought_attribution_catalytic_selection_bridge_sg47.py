from pathlib import Path
from se.experiments.subject_vm_thought_attribution_catalytic_selection_bridge_sg47 import Parameters,THOUGHT_MODES

def test_sg47_is_existing_thought_substrate_on_existing_f1_nodes():
    p=Parameters();p.validate();assert p.founders==64 and p.cycles==64
    assert THOUGHT_MODES==('identity','zero-content-control')
    s=Path('src/se/experiments/subject_vm_thought_attribution_catalytic_selection_bridge_sg47.py').read_text(encoding='utf-8')
    assert 'adds_network_nodes_or_layers' in s
    assert 'uses_probe_fitness' in s
    assert '_h64(STAGE,"thought-carrier"' in s

def test_sg47_docs_forbid_f1_parameter_rescue():
    s=Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/README.md').read_text(encoding='utf-8')
    assert 'not an F1 seed/horizon/threshold rescue' in s
    assert 'does **not** add nodes' in s
    assert 'probe-based selection' in s


def test_sg47_route_audit_integrates_new_capability_without_f1_rescue():
    import json
    d=json.loads(Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/route_audit.json').read_text(encoding='utf-8'))
    assert d['status']=='ROUTE-AUTHORIZED-INTEGRATE-QUALIFIED-ATTRIBUTION-INTO-F1-HALF-BRIDGE'
    assert d['evidence']['sg44']['qualified'] is True
    assert d['evidence']['f1_v15']['qualified'] is False
    assert d['evidence']['f1_v16']['qualified'] is False
    assert d['authorized_change']['changes_f1_seed_density_horizon_or_selection_threshold'] is False
    assert d['authorized_change']['uses_probe_capacity_as_fitness'] is False

def test_sg47_smoke_freezes_mechanism_only_not_selection_direction():
    import json
    d=json.loads(Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/mechanism_smoke.json').read_text(encoding='utf-8'))
    assert d['status']=='SMOKE-MECHANISM-IDENTIFIABLE'
    assert d['thought_events_emitted']>0 and d['thought_events_recalled']>0
    assert d['plasticity_updated_nodes']+d['plasticity_updated_edges']>0
    assert d['actions_observed']==8
    assert d['selection_direction_interpreted'] is False


def test_sg47_v1_freezes_independent_world_role_schedule_confound():
    import json
    d=json.loads(Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/development_v1_independent_world_diagnosis.json').read_text(encoding='utf-8'))
    assert d['status']=='DEVELOPMENT-INVALIDATED-INDEPENDENT-WORLD-ROLE-SCHEDULE-CONFOUND'
    assert d['all_non_role_schedule_mechanism_gates_healthy'] is True
    assert d['scientific_interpretation_allowed'] is False
    assert d['f1_seed_density_horizon_threshold_change_allowed'] is False


def test_sg47_v2_uses_existing_shared_world_owner_without_ecology_rescue():
    s=Path('src/se/experiments/subject_vm_thought_attribution_catalytic_selection_bridge_sg47.py').read_text(encoding='utf-8')
    assert 'catalytic_feedback_network_incubation_f1_within_world_selection' in s
    assert 'shared_world_matched_lineage_owner' in s
    assert 'changes_f1_seed_density_horizon_or_threshold' in s
    readme=Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/README.md').read_text(encoding='utf-8')
    assert '64 founders / 64 cycles / 16 objects per cycle' in readme
    assert 'descriptive only' in readme

def test_sg47_shared_world_assembler_does_not_require_cross_world_role_fingerprint_identity():
    s=Path('src/se/experiments/subject_vm_thought_attribution_catalytic_selection_bridge_sg47.py').read_text(encoding='utf-8')
    start=s.index('def assemble_shared_world')
    end=s.index('def assemble(', start)
    block=s[start:end]
    assert 'role_schedule_fingerprint' not in block
    assert 'selection_direction_qualified' in block


def test_sg47_v2_frozen_development_is_mechanically_healthy_but_selection_unresolved():
    import json
    d=json.loads(Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/development_v2_shared_world_report.json').read_text(encoding='utf-8'))
    assert d['source_count']==2 and d['mechanism_healthy_sources']==2
    assert d['selection_direction_qualified'] is False
    assert d['selection_threshold_preregistered'] is False
    for source in d['sources']:
        assert source['mechanism_healthy'] is True
