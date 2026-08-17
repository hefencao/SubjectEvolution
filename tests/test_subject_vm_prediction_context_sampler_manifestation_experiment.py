from pathlib import Path
import numpy as np
from se.experiments import subject_vm_prediction_context_sampler_manifestation_psv3 as exp

PROJECT=Path(__file__).resolve().parents[1]

def test_sv3_smoke_source_manifestation_and_cuts():
    target=exp.target_payload(project=PROJECT); target['canonical_sha256']='SMOKE'
    rec=exp._build_record(project=PROJECT,source_index=0,seed=99901,target_sha256='SMOKE')
    assert rec['supported']
    assert all(rec['gates'].values())
    assert rec['arms'][f'{exp.REC0}:action_feature_edge_cut']['actions']==rec['zero_reference']['actions']
    assert rec['arms'][f'{exp.REC1}:output_cut']['actions']==rec['zero_reference']['actions']

def test_sv3_context_and_reciprocal_sample_directions_across_signs():
    for source_index,seed in ((0,99902),(2,99903)):
        rec=exp._build_record(project=PROJECT,source_index=source_index,seed=seed,target_sha256='SMOKE')
        base=np.sign(rec['heldout_base_value'])
        m0=np.sign(rec['arms'][f'{exp.REC0}:intact']['summary']['normalized_pair_margin'])
        m1=np.sign(rec['arms'][f'{exp.REC1}:intact']['summary']['normalized_pair_margin'])
        assert m0==base and m1==-base
        assert rec['supported']

def test_sv3_target_payload_binds_all_upstream_raw():
    t=exp.target_payload(project=PROJECT)
    assert len(t['upstream_sv2_raw_manifest'])==8
    assert all(Path(PROJECT/x['path']).is_file() for x in t['upstream_sv2_raw_manifest'])
    assert t['parameters']['draws_per_carrier']==4
