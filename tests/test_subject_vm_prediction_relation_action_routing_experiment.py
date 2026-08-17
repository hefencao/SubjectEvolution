import json
from pathlib import Path
import numpy as np
from se.experiments import subject_vm_prediction_relation_action_routing_par0 as ar0

def test_ar0_smoke_mechanism_and_sampler_manifestation():
 r=ar0._build_record(seed=999,heldout_fold=3)
 assert all(r['gates'].values())
 assert r['sample_manifestation']
 assert r['arms']['intact']['policy']['random_key']==r['arms']['relation_sign_flip']['policy']['random_key']
 assert r['arms']['intact']['policy']['uniform_draw']==r['arms']['relation_sign_flip']['policy']['uniform_draw']

def test_ar0_cuts_and_port_swap_are_exact():
 r=ar0._build_record(seed=999,heldout_fold=3); a=r['arms']; A=ar0.ACTION_A;B=ar0.ACTION_B
 assert np.max(np.abs(a['output_gate_cut']['route']['action_potentials']))==0
 assert np.max(np.abs(a['output_port_disabled']['route']['action_potentials']))==0
 assert a['output_port_swapped']['route']['action_potentials'][B]==a['intact']['route']['action_potentials'][A]
 assert a['output_port_swapped']['route']['action_potentials'][A]==0

def test_ar0_target_roundtrip(tmp_path:Path):
 out=tmp_path/'target.json';w=ar0.write_target(project=Path('.').resolve(),output=out);v=ar0.verify_target(project=Path('.').resolve(),target=out);assert w['target_sha256']==v['target_sha256']
