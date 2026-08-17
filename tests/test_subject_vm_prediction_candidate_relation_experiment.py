from __future__ import annotations
from se.experiments import subject_vm_prediction_candidate_relation_pcr0 as pcr0

def test_pred_cr0_prereg_contract_is_study_only_and_stop_first() -> None:
    t=pcr0.target_payload()
    assert t['development_seeds']==list(range(68501,68509))
    assert t['formal_evidence'] is False
    assert 'no shared SubjectVM' in t['upstream_component']
    assert any('hard-coded subtraction/comparator' in x for x in t['stop_conditions'])
    assert 'no ranking, winner' in t['claim_boundary']

def test_pred_cr0_non_development_smoke_uses_existing_graph_relation_only() -> None:
    r=pcr0._build_record(seed=999,heldout_fold=0,target_sha256='SMOKE')
    assert all(r['gates'].values()), r['gates']
    assert r['supported']
    assert r['relation']['intact']['relation'] != 0.0
    assert r['relation']['readout_cut']['relation'] == 0.0
    assert r['relation']['graph_sign_flipped']['relation'] == -r['relation']['intact']['relation']
