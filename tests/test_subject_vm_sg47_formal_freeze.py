import json
from pathlib import Path

def test_sg47_frozen_formal_negative_keeps_mechanism_boundary():
    root=Path('studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/formal')
    assessment=json.loads((root/'formal_assessment.json').read_text(encoding='utf-8'))
    report=json.loads((root/'formal_report.json').read_text(encoding='utf-8'))
    assert assessment['status']=='NOT-QUALIFIED-THOUGHT-ATTRIBUTION-SHARED-WORLD-SELECTION-DIRECTION'
    assert assessment['mechanism_pass'] is True
    assert assessment['identity_selection_pass'] is False
    assert assessment['content_uplift_pass'] is False
    assert report['mechanism_healthy_sources']==8
    assert report['identity_selection_summary']['positive_cumulative_birth_sources']==3
    assert report['zero_content_selection_summary']['cumulative_birth_median']==-38.0
