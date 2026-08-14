import json
from pathlib import Path
import numpy as np
from se.experiments.subject_vm_reproduction_sign_source_decomposition_sg26 import audit, SCHEMA, STATUS

ASSESS='studies/d1z_subject_vm_rare_reproduction_sign_invasion_sg25_v1/formal/sg25_formal_assessment.json'
ARMS='studies/d1z_subject_vm_rare_reproduction_sign_invasion_sg25_v1/formal/arms'

def test_sg26_frozen_decomposition_localizes_post_birth_loss(tmp_path):
    out=audit(formal_assessment_path=ASSESS,arm_dir=ARMS,output=tmp_path/'a.json')
    assert out['schema']==SCHEMA and out['status']==STATUS and out['observer_only']
    all_=out['all_sources']
    assert all_['birth_composition_effect']['positive_count']==7
    assert np.isclose(all_['birth_composition_effect']['mean'],0.20695960865463436)
    assert all_['post_birth_conversion_effect']['negative_count']==6
    assert np.isclose(all_['post_birth_conversion_effect']['mean'],-0.1118992242735056)
    grp=out['grouped_by_frozen_sg25_final_sign']
    assert grp['positive']['source_count']==3 and grp['nonpositive']['source_count']==5
    assert grp['nonpositive']['post_birth_conversion_effect']['negative_count']==5
    assert np.isclose(grp['nonpositive']['post_birth_conversion_effect']['mean'],-0.1917171892668247)
    assert out['qualified_capability_claim'] is False
