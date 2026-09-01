from __future__ import annotations
import importlib.util
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('v0432_contract_test_owner',HERE/'contract.py')
assert SPEC and SPEC.loader
C=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(C)


def test_frozen_budget_profiles_and_identity_mapping():
    assert C.PANEL_SEEDS['P1']==tuple(range(169101,169133)) and C.PANEL_SEEDS['P2']==tuple(range(169133,169165))
    assert C.PAIRED_IDENTITIES==6144 and C.CHILDREN_PER_PARENT==4
    assert C.OWNER_BIRTH_PROBABILITY=={'ecological-full-support':0.01,'standing-full-support':0.75}
    assert C.child_identity(169101,0,0)==(169200001,169300001,0)
    assert C.child_identity(169164,23,3)==(169206144,169306144,6143)


def test_profile_values_are_existing_anchors_and_full_support():
    for name,p in C.OWNER_BIRTH_PROBABILITY.items():
        cfg=C.profile_subject_vm_config(name); t=cfg.topology_evolution; fi=cfg.feedback_ingress.evolution; fp=cfg.feedback_plasticity.evolution
        assert t.mutation_probability==fi.mutation_probability==fp.mutation_probability==p
        assert all(getattr(t,x)==0.65 for x in ('node_expression_probability','node_operator_probability','node_phase_probability','node_input_probability','node_output_probability','node_modulation_probability','edge_expression_probability','edge_routing_probability','edge_parameter_probability'))
        assert (fi.port_mutation_probability,fi.gate_mutation_probability)==(0.65,0.65)
        assert (fp.node_eligibility_probability,fp.edge_eligibility_probability,fp.disable_probability)==(0.5,0.5,0.05)
        assert (t.node_period_probability,t.node_bias_probability,t.node_retention_probability)==(0.0,0.0,0.0)


def test_historical_parent_paired_owner_gate_nesting_without_fresh_169_supply():
    rt=C.V2.candidate_runtime(146124); src=rt.storage; assert src is not None
    # exercise paired mechanics with the frozen identity mapper but an old, already-used parent structure
    eco=C.mutate_child(src,seed=169101,row=0,child_ordinal=0,profile='ecological-full-support')
    standing=C.mutate_child(src,seed=169101,row=0,child_ordinal=0,profile='standing-full-support')
    assert (eco['child_entity_id'],eco['child_subject_id'])==(standing['child_entity_id'],standing['child_subject_id'])==(169200001,169300001)
    for owner in ('topology','feedback_ingress','feedback_plasticity'):
        em=bool(eco[f'{owner}_accounting']['mutated_births']); sm=bool(standing[f'{owner}_accounting']['mutated_births'])
        assert not em or sm


def test_historical_parent_pair_is_deterministic():
    rt=C.V2.candidate_runtime(146124); src=rt.storage; assert src is not None
    a=C.mutate_child(src,seed=169101,row=1,child_ordinal=2,profile='standing-full-support')
    b=C.mutate_child(src,seed=169101,row=1,child_ordinal=2,profile='standing-full-support')
    assert a['child_structural_sha256']==b['child_structural_sha256']
    assert a['topology_accounting']==b['topology_accounting'] and a['feedback_ingress_accounting']==b['feedback_ingress_accounting'] and a['feedback_plasticity_accounting']==b['feedback_plasticity_accounting']


def test_frozen_target_preserves_prefreeze_contract_and_postexec_result_is_compatible():
    import json
    t=json.loads((HERE/'target.json').read_text(encoding='utf-8'))
    assert t['canonical_sha256']=='60303cb53c6fcc8bb6d424bf3ab778d2b276811eac0deab9e90b0751ceafa21e'
    assert t['paired_identity_count']==6144 and t['total_fixed_birth_evaluations']==12288
    assert t['paired_contract']['phenotype_or_joint_monotonicity_required'] is False
    assert t['execution_contract']['result_root_absent_at_freeze'] is True
    assert t['selection_qualification'] is t['V7_authorized'] is False
    if C.RESULT_ROOT.exists():
        result_path=C.RESULT_ROOT/'result.json'
        assert result_path.is_file()
        result=json.loads(result_path.read_text(encoding='utf-8'))
        assert result['target_identity']==t['canonical_sha256']
        assert result['paired_identity_count']==6144 and result['fixed_birth_evaluations']==12288
        assert result['simulation_runs']==result['simulation_step_calls']==0
        assert all(
            panel['profile_counts'][profile]['child_joint_positive']==0
            for panel in result['panels'].values()
            for profile in C.PROFILE_NAMES
        )
