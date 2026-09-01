from __future__ import annotations
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location('v0457_contract',HERE/'contract.py')
assert _spec is not None and _spec.loader is not None
C=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(C)


def test_v0457_zero_sim_production_config_identity_audit() -> None:
    a=C.audit_payload()
    assert a['simulation_runs']==a['simulation_step_calls']==a['fresh_supply_runs']==0
    assert a['runtime_or_birth_instantiated'] is False
    for name in ('standing','ecological'):
        r=a['profiles'][name]
        assert r['production_to_modern_diff_count']==42
        assert r['modern_to_NGLK_diff_count']==2
        assert set(r['modern_to_NGLK_diff'])=={
            'node_local_mutation_linkage.enabled','node_local_mutation_linkage.schema'
        }
        assert r['owner_probabilities_preserved_production_to_modern'] is True
        assert r['production']['node_expression_probability']==r['modern']['node_expression_probability']==0.0
        assert r['production']['trace_token_width']==3 and r['modern']['trace_token_width']==24
        assert r['production']['node_input_probability']==r['production']['node_trace_probability']==r['production']['node_modulation_probability']==0.0
        assert r['modern']['node_input_probability']==r['modern']['node_trace_probability']==r['modern']['node_modulation_probability']==0.65
    f=a['findings']; assert all(f.values())
    v=a['candidate_verdicts']
    assert v['production_owned_unified_subject_vm_mutation_profile_composition_consumed_by_standing_and_ecological']=='ADMIT_ENGINEERING'
    assert v['fresh_supply_or_Selection_before_production_config_integration']=='BLOCK'
    assert a['engineering_boundary']['new_neural_semantic_mechanism'] is False
    assert a['engineering_boundary']['engineering_version_to']=='0.272.0'
