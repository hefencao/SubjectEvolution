from pathlib import Path
from se.experiments.catalytic_attribution_a9_signed_runtime_ingress import Parameters,_source

def test_cat_a9_development_cut_keeps_automatic_signed_ingress_low_semantic(tmp_path:Path):
    row=_source(source_index=0,seed=9991,tick_offset=9_909_991,runtime_root=tmp_path,p=Parameters())
    assert row['source_qualified']
    assert row['support']['transfer']==12
    assert row['support']['deposit']==12
    assert row['support']['contained']>=6
    assert row['support']['no_source']>=6
    assert all(row['gates'].values())
