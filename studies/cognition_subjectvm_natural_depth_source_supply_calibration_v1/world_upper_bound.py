from __future__ import annotations

import json
import tempfile
from pathlib import Path

from studies.cognition_subjectvm_natural_depth_source_supply_calibration_v1.world_probe import _pair
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent
OUT=HERE/'world_upper_bound.json'

def build():
    with tempfile.TemporaryDirectory(prefix='se-natural-depth-world-upper-') as tmp:
        rec=_pair(str(Path(tmp)/'UNIFORM_64X_DIAGNOSTIC'),'UNIFORM_64X_DIAGNOSTIC',0.64)
    out={'schema':'se-subjectvm-natural-depth-world-upper-diagnostic-v1','status':'EXISTING_64X_UPPER_DIAGNOSTIC_COMPLETE','record':rec,'existing_calibration_arm':True,'new_arm_added':False,'promotion_candidate':False,'simulation_runs':2,'claim_boundary':'Upper diagnostic using the already-fixed uniform64x calibration arm on the same nonfresh development identity. It tests mechanical reachability only and is explicitly not a production-rate candidate.'}
    out['canonical_sha256']=canonical_sha256(out); return out

def main():
    v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');o=v['record']['observed'];print(json.dumps({'parity':v['record']['checkpoint_exact_parity'],'births':o['births'],'max_generation':o['living_max_generation'],'mutations':{'topology':o['topology_mutated_births'],'ingress':o['feedback_ingress_mutated_births'],'plasticity':o['feedback_plasticity_mutated_births']},'learned_l1':{'node':o['learned_node_l1'],'edge':o['learned_edge_l1']},'stages':o['observer']['stage_counts'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
