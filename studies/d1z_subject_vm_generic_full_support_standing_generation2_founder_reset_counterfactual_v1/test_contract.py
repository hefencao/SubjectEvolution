from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('v0438_contract_test_owner',HERE/'contract.py'); assert SPEC and SPEC.loader
C=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(C)

def test_frozen_formal_identity_and_budget():
    d=C.formal_result()
    assert d['canonical_sha256']==C.FORMAL_RESULT_CANONICAL and C.file_sha256(C.FORMAL_RESULT)==C.FORMAL_RESULT_FILE_SHA256
    assert C.BASE.LINEAGES==1536 and C.BASE.REPLACEMENT_GENERATIONS==3
    assert C.BASE.descendant_identity(170101,0,2)==(170200002,170300002,1)
    assert C.BASE.descendant_identity(170164,23,2)==(170204607,170304607,4606)

def test_historical_parent_same_g2_identity_has_same_owner_mutation_gates():
    rt=C.BASE.V2.candidate_runtime(146124); src=rt.storage; assert src is not None
    # inherited historical arm: make g1 then g2; reset arm: founder directly to same g2 identity.
    g1st,g1row,_=C.BASE.mutate_once(src,source_row=0,seed=170101,founder_row=0,generation=1)
    _g2st,_g2row,inh=C.BASE.mutate_once(g1st,source_row=g1row,seed=170101,founder_row=0,generation=2)
    reset=C.reset_generation2(src,source_row=0,seed=170101,founder_row=0)
    assert (inh['entity_id'],inh['subject_id'])==(reset['entity_id'],reset['subject_id'])==(170200002,170300002)
    for owner in ('topology','feedback_ingress','feedback_plasticity'):
        assert C.owner_mutated(inh,owner)==C.owner_mutated(reset,owner)

def test_formal_lineage_map_covers_all_frozen_lineages_without_runtime_supply():
    m=C.formal_lineage_map(); assert len(m)==1536
    assert (170115,1) in m and m[(170115,1)]['first_descendant_joint_generation']==2
    assert (170141,14) in m and m[(170141,14)]['first_descendant_joint_generation']==2

def test_frozen_target_and_invalid_postexec_result_are_compatible():
    import json
    t=json.loads((HERE/'target.json').read_text(encoding='utf-8'))
    assert t['canonical_sha256']=='317420cd5a3d750b5fb6c1d1943c97128fd5b09514d78e920fdd78c4498b532a'
    assert t['lineage_count']==t['counterfactual_reset_births']==1536 and t['eligible_founder_lineage_count']==376
    assert t['execution_contract']['result_root_absent_at_freeze'] is True
    result_path=C.RESULT_ROOT/'result.json'; assert result_path.is_file()
    result=json.loads(result_path.read_text(encoding='utf-8'))
    assert result['target_identity']==t['canonical_sha256'] and result['counterfactual_reset_births']==1536
    assert result['panels']['P1']['owner_gate_match_violations']==1029
    assert result['panels']['P2']['owner_gate_match_violations']==1031
