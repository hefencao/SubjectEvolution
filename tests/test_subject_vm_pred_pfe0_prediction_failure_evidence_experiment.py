from pathlib import Path
import json
from se.experiments import subject_vm_prediction_failure_evidence as pfe

def test_pred_pfe0_target_is_stop_first_and_bounded():
 t=pfe.target_payload(); assert t['development_seeds']==[71001,71002,71003,71004]; assert t['diagnostic_seed_family_excluded']=='709xx'; assert t['formal_evidence'] is False; assert 'prediction-specific memory' in t['stop_conditions'][0]

def test_pred_pfe0_diagnostic_record_is_identifiable():
 r=pfe.run_record(project=Path('.'),seed=70909,target_sha256='diagnostic',output_root=Path('/tmp'))
 assert r['assessment']['supported']; assert all(r['assessment']['gates'].values())
 assert not any(r['evidence_cut']['available'])
