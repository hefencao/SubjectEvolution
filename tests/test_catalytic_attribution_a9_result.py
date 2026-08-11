import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RESULT=ROOT/'studies/d1z_catalytic_attribution_a9_signed_runtime_ingress_v1/final/catalytic_attribution_a9_signed_runtime_ingress_result.json'
ASSESS=ROOT/'studies/d1z_catalytic_attribution_a9_signed_runtime_ingress_v1/final/cat_a9_assessment.json'

def test_cat_a9_formal_result_and_neutrality_interpretation_are_frozen():
    result=json.loads(RESULT.read_text())
    assessment=json.loads(ASSESS.read_text())
    assert result['qualified'] is True
    assert result['qualified_sources']==7
    assert result['source_independence_fingerprints_unique'] is True
    assert assessment['physical_world_neutrality_sources']==8
    assert assessment['neutrality_probe_zero_displacement_sources']==[2]
    source=result['sources'][2]
    assert source['neutrality']['physical_state_equal'] is True
    assert source['neutrality']['legacy_reception']==[[1.0,0.0]]
    assert source['neutrality']['signed_reception']==[[1.0,0.0]]
    assert source['support']['transfer']>=6 and source['support']['deposit']>=6
