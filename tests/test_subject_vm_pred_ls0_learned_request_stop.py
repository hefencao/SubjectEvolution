from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from se.experiments import subject_vm_prediction_learned_request_stop as ls0

def test_ls0_parameters_and_owner_contract() -> None:
    p=ls0.Parameters(); p.validate()
    payload=ls0.target_payload()
    assert payload['stage']=='PRED-LS0'
    assert payload['formal_evidence'] is False
    assert 'planner/Q' in payload['claim_boundary']
    assert payload['protocol']['scope'].startswith('request is not consumed')
    audit=json.loads(Path('studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/owner_audit.json').read_text())
    assert audit['new_shared_owner_required'] is False
    assert audit['new_controller_required'] is False

def test_ls0_diagnostic_learns_request_stop_and_exact_cuts() -> None:
    p=ls0.Parameters()
    rec={r:{a:ls0._train(seed=73891,recoding=r,arm=a,p=p) for a in ls0.ARMS} for r in ls0.RECODINGS}
    assessed=ls0.assess_record({'recodings':rec})
    assert assessed['supported'], [k for k,v in assessed['gates'].items() if not v]
    a=np.asarray(rec['benefit-a']['intact']['learned_request_edge_delta'])
    b=np.asarray(rec['benefit-b']['intact']['learned_request_edge_delta'])
    assert a[0] > 0 > a[1]
    assert b[1] > 0 > b[0]
    for r in ls0.RECODINGS:
        for arm in ('eligibility-cut','consequence-zero'):
            assert np.allclose(rec[r][arm]['learned_request_edge_delta'],0,rtol=0,atol=1e-8)

def test_ls0_fresh_seeds_are_not_diagnostic_family() -> None:
    assert set(ls0.DEVELOPMENT_SEEDS)==set(range(73901,73909))
    assert not set(ls0.DEVELOPMENT_SEEDS).intersection(range(73891,73901))
