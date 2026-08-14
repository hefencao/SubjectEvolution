import numpy as np
from se.experiments.subject_vm_rare_reproduction_sign_invasion_sg25 import (
    ARMS, FOCAL_COUNT, _focal_entities, _safe_log_ratio, assess_source, ARM_SCHEMA,
)

def _arm(seed, arm, sign, logratio, gap):
    # Construct counts whose exact raw ratio reproduces the requested logratio only approximately;
    # this helper is for sign/sham arithmetic, not numerical integration.
    return {
        'schema': ARM_SCHEMA, 'seed': seed, 'arm': arm,
        'schedule_exact': True, 'off_acquisition_attempts': 0, 'off_reproduction_attempts': 0,
        'gate_inheritance_mismatch': 0, 'acquisition_gate_mismatch': 0, 'reproduction_gate_mismatch': 0,
        'founders': {'focal':8,'resident':40},
        'final_edge_delta_mean': {'reproduction': {'focal': gap, 'resident': 0.0}},
        'final_log_focal_resident_expansion': logratio,
        'final_alive': {'focal': 20 if arm=='positive-focal' else 10 if arm=='negative-focal' else 10, 'resident': 10},
    }

def test_focal_assignment_is_bounded_deterministic_and_seeded():
    ids=np.arange(100,148,dtype=np.uint64)
    a=_focal_entities(ids,33101); b=_focal_entities(ids,33101); c=_focal_entities(ids,33102)
    assert a==b and a!=c and len(a)==FOCAL_COUNT and a.issubset(set(map(int,ids)))

def test_safe_log_ratio_is_finite_at_zero():
    assert np.isfinite(_safe_log_ratio(0,0))

def test_source_assessment_is_sign_symmetric_and_sham_corrected():
    seed=9
    arms={
        'positive-focal':_arm(seed,'positive-focal',1,0.7,0.3),
        'negative-focal':_arm(seed,'negative-focal',-1,-0.2,-0.4),
        'neutral-sham':_arm(seed,'neutral-sham',0,0.1,0.0),
    }
    r=assess_source(seed=seed,arms=arms)
    assert r['structural_health'] and r['pathway_health']
    assert np.isclose(r['positive_invasion_effect'],np.log(2.0))
    assert np.isclose(r['negative_invasion_effect'],0.0)
    assert np.isclose(r['positive_minus_negative_effect'],np.log(2.0))
    assert set(arms)==set(ARMS)


def test_frozen_target_is_sign_symmetric_and_not_development_fitted():
    import json
    from pathlib import Path
    t=json.loads(Path('protocols/targets/subject_vm_rare_reproduction_sign_invasion_sg25_v1.json').read_text())
    assert len(t['formal_seeds'])==8 and t['formal_seeds'] != [33101,33102]
    assert t['arms']==list(ARMS)
    assert t['qualification']['minimum_directional_sources']==6
    assert np.isclose(t['qualification']['minimum_mean_log_effect'],0.10)
    assert t['development_is_formal_evidence'] is False

def test_frozen_formal_negative_cannot_be_rewritten_as_near_miss():
    import json
    from pathlib import Path
    a=json.loads(Path('studies/d1z_subject_vm_rare_reproduction_sign_invasion_sg25_v1/formal/sg25_formal_assessment.json').read_text())
    assert a['qualified'] is False and a['stable_winner_sign'] is None
    assert a['winner_candidates']=={'positive':False,'negative':False,'neutral':False}
    assert a['structural_health_count']==8 and a['pathway_health_count']==8
    assert a['positive_directional_count']==3
    assert a['negative_negative_count']==7
    assert a['positive_minus_negative_directional_count']==6
    assert a['mean_positive_invasion_effect'] < 0.10
