"""Independent raw-only Selection assessor. Must run only after 48-arm completeness."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
from contract import CONDITIONS,PANEL_SEEDS,RESULT_SUBDIR,assemble_panel,assess_seed,canonical_sha256,file_sha256,verify_target


def assess(*,target:Path,result_root:Path)->dict:
    info=verify_target(project=PROJECT,target=target)
    if result_root.name!=RESULT_SUBDIR: raise ValueError('wrong result root')
    if list(result_root.glob('_partial_seed_*')): raise RuntimeError('partial arms present; assessment forbidden')
    panel_path=result_root/'panel_report.json'; manifest_path=result_root/'artifact_manifest.json'
    if panel_path.exists() or manifest_path.exists(): raise FileExistsError('assessment artifacts already exist; no reassessment')
    artifacts=[]; seed_results=[]
    for seed in PANEL_SEEDS:
        reports={}
        for condition in CONDITIONS:
            p=result_root/f"seed_{seed}__{condition}"/'observation_report.json'
            if not p.is_file(): raise FileNotFoundError(p)
            d=json.loads(p.read_text()); reports[condition]=d
            artifacts.append({'seed':seed,'condition':condition,'path':str(p.relative_to(result_root)),'sha256':file_sha256(p)})
        seed_results.append(assess_seed(reports))
    manifest={'schema':'se-selection-artifact-manifest-v1','study_id':'SUBJECT-NN-SHARED-WORLD-SELECTION-QUALIFICATION','target_sha256':info['target_sha256'],'artifacts':artifacts}
    manifest['manifest_sha256']=canonical_sha256(manifest);manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    panel=assemble_panel(seed_results);panel['target_sha256']=info['target_sha256'];panel['artifact_manifest_sha256']=manifest['manifest_sha256']
    unsigned=dict(panel);unsigned.pop('panel_report_sha256',None);panel['panel_report_sha256']=canonical_sha256(unsigned)
    panel_path.write_text(json.dumps(panel,ensure_ascii=False,indent=2)+'\n')
    return panel

def main():
    p=argparse.ArgumentParser();p.add_argument('--target',required=True,type=Path);p.add_argument('--result-root',required=True,type=Path);a=p.parse_args();r=assess(target=a.target.resolve(),result_root=a.result_root.resolve())
    print(json.dumps({k:r[k] for k in ('status','repeatable_across_fresh_cohorts','evaluable_seed_count','identified_seed_count','identified_pair_count','panel_report_sha256')},ensure_ascii=False))
if __name__=='__main__':main()
