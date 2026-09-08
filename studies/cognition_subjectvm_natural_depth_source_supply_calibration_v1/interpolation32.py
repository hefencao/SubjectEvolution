from __future__ import annotations
import json,tempfile
from pathlib import Path
from studies.cognition_subjectvm_natural_depth_source_supply_calibration_v1 import calibrate,stability
from studies.cognition_subjectvm_natural_depth_source_supply_calibration_v1.world_probe import _pair
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent; OUT=HERE/'interpolation32.json'
def build():
    p=0.32
    supply=calibrate._run_arm('UNIFORM_32X_INTERPOLATION',(p,p,p))
    stable=stability._run_arm('UNIFORM_32X_INTERPOLATION',(p,p,p))
    with tempfile.TemporaryDirectory(prefix='se-natural-depth-32x-') as tmp:
        world=_pair(str(Path(tmp)/'arm'),'UNIFORM_32X_INTERPOLATION',p)
    out={'schema':'se-subjectvm-natural-depth-32x-interpolation-v1','status':'SINGLE_BRACKET_INTERPOLATION_COMPLETE','outer_probability':p,'supply':supply,'stability':stable,'world':world,'simulation_runs':2,'adaptive_grid_search':False,'further_interpolation_forbidden_without_mainline_review':True,'claim_boundary':'Branch-local single midpoint between the pre-existing 16x and64x diagnostics. No production promotion or further parameter search is authorized by this artifact.'};out['canonical_sha256']=canonical_sha256(out);return out
def main():
    v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');o=v['world']['observed'];print(json.dumps({'depths':[{'g':r['generation'],'surface':r['surface']} for r in v['supply']['depth_records']],'stability':{'structural_change_fraction':v['stability']['structural_change_fraction'],'retention':v['stability']['aggregate_retention']},'world':{'parity':v['world']['checkpoint_exact_parity'],'births':o['births'],'max_generation':o['living_max_generation'],'mutations':{'topology':o['topology_mutated_births'],'ingress':o['feedback_ingress_mutated_births'],'plasticity':o['feedback_plasticity_mutated_births']},'learned_l1':{'node':o['learned_node_l1'],'edge':o['learned_edge_l1']},'stages':o['observer']['stage_counts']},'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
