"""Single-use independent raw-only assessor for stable-owner Learning→fitness mediation."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(STUDY))
from contract import CONDITIONS,PANEL_SEEDS,RESULT_SUBDIR,STUDY_ID,assemble_panel,assess_pair,canonical_sha256,file_sha256,verify_target


def assess(*,target:Path,output_root:Path)->dict:
    info=verify_target(project=PROJECT,target=target)
    if output_root.name!=RESULT_SUBDIR: raise ValueError("wrong result root")
    partials=sorted(output_root.glob('_partial_seed_*'))
    if partials: raise RuntimeError("partials exist; assessment forbidden")
    panel_path=output_root/'panel_report.json'; manifest_path=output_root/'artifact_manifest.json'
    if panel_path.exists() or manifest_path.exists(): raise FileExistsError("assessment is single-use")
    pairs=[];artifacts=[]
    for seed in PANEL_SEEDS:
        pair_dir=output_root/f"seed_{seed}"; pm=pair_dir/'pair_manifest.json'
        if not pm.is_file(): raise FileNotFoundError(pm)
        meta=json.loads(pm.read_text())
        if meta.get('scientific_assessment_performed') is not False: raise RuntimeError("runner manifest contains science")
        arms={}
        for condition in CONDITIONS:
            path=pair_dir/condition/'observation_report.json'
            if not path.is_file(): raise FileNotFoundError(path)
            arms[condition]=json.loads(path.read_text())
            artifacts.append({'seed':int(seed),'condition':condition,'path':str(path.relative_to(output_root)),'sha256':file_sha256(path)})
        pairs.append(assess_pair(arms['intact'],arms['feedback_plasticity_write_cut']))
    manifest={'schema':'se-learning-fitness-owner-mediation-artifact-manifest-v1','study_id':STUDY_ID,'target_sha256':info['target_sha256'],'artifacts':artifacts}
    manifest['manifest_sha256']=canonical_sha256(manifest);manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    panel=assemble_panel(pairs);panel['target_sha256']=info['target_sha256'];panel['artifact_manifest_sha256']=manifest['manifest_sha256']
    panel.pop('panel_report_sha256',None);panel['panel_report_sha256']=canonical_sha256(panel)
    panel_path.write_text(json.dumps(panel,ensure_ascii=False,indent=2)+'\n')
    return panel


def main()->None:
    p=argparse.ArgumentParser();p.add_argument('--target',required=True,type=Path);p.add_argument('--output-root',required=True,type=Path);a=p.parse_args();r=assess(target=a.target.resolve(),output_root=a.output_root.resolve())
    print(json.dumps({k:r[k] for k in ('status','repeatable_across_fresh_cohorts','evaluable_pair_count','identified_pair_count','invalid_pair_count','panel_report_sha256')},ensure_ascii=False))
if __name__=='__main__':main()
