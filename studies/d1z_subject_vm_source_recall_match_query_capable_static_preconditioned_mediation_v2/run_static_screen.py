"""Execute frozen V2 static screen once; no Simulation."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from contract import PANEL_SEEDS,RESULT_ROOT,SCREEN_SCHEMA,STUDY_ID,canonical_sha256,screen_panel,verify_target

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,required=True); ap.add_argument('--output-root',type=Path,default=RESULT_ROOT); a=ap.parse_args()
    verify_target(target=a.target.resolve())
    out=a.output_root.resolve()
    if out.exists(): raise FileExistsError('V2 single-use static screen root already exists')
    out.mkdir(parents=True)
    unsigned={'schema':SCREEN_SCHEMA,'study_id':STUDY_ID,'simulation_runs':0,'simulation_step_calls':0,'panels':{k:screen_panel(k) for k in PANEL_SEEDS},'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False}
    payload={**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
    (out/'result.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'result':str(out/'result.json'),'canonical_sha256':payload['canonical_sha256']},ensure_ascii=False))
if __name__=='__main__': main()
