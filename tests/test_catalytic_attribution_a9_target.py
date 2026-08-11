from pathlib import Path
from se.experiments.catalytic_attribution_a9_signed_runtime_ingress import verify_target
ROOT=Path(__file__).resolve().parents[1]

def test_cat_a9_target_is_frozen_and_valid():
    out=verify_target(ROOT/'protocols/targets/catalytic_attribution_a9_signed_runtime_ingress_v1.json')
    assert out['valid'], out
