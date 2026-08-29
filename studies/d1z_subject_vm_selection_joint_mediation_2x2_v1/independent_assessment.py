"""Independent raw-only assessor for frozen 2x2 Selection joint mediation."""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
STUDY=Path(__file__).resolve().parent;PROJECT=STUDY.parents[1];sys.path.insert(0,str(STUDY))
from contract import ASSIGNMENTS,BLOCKS,CELLS,RESULT_SUBDIR,STUDY_ID,assemble_panel,assess_block,canonical_sha256,file_sha256,verify_target
def assess(*,target:Path,result_root:Path):
 info=verify_target(project=PROJECT,target=target)
 if result_root.name!=RESULT_SUBDIR:raise ValueError('wrong result root')
 if list(result_root.glob('_partial_*')):raise RuntimeError('partials present; assessment forbidden')
 pp=result_root/'panel_report.json';mp=result_root/'artifact_manifest.json'
 if pp.exists() or mp.exists():raise FileExistsError('assessment artifacts already exist; no reassessment')
 artifacts=[];blocks=[]
 for b in BLOCKS:
  rs={}
  for a in ASSIGNMENTS:
   for c in CELLS:
    p=result_root/f"{b['id']}__{a}__{c}"/'observation_report.json'
    if not p.is_file():raise FileNotFoundError(p)
    rs[(a,c)]=json.loads(p.read_text());artifacts.append({'block_id':b['id'],'assignment':a,'cell':c,'path':str(p.relative_to(result_root)),'sha256':file_sha256(p)})
  blocks.append(assess_block(rs,b['id']))
 manifest={'schema':'se-selection-joint-mediation-2x2-artifact-manifest-v1','study_id':STUDY_ID,'target_sha256':info['target_sha256'],'artifacts':artifacts};manifest['manifest_sha256']=canonical_sha256(manifest);mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 panel=assemble_panel(blocks);panel['target_sha256']=info['target_sha256'];panel['artifact_manifest_sha256']=manifest['manifest_sha256'];u=dict(panel);u.pop('panel_report_sha256',None);panel['panel_report_sha256']=canonical_sha256(u);pp.write_text(json.dumps(panel,ensure_ascii=False,indent=2)+'\n');return panel
def main():
 p=argparse.ArgumentParser();p.add_argument('--target',required=True,type=Path);p.add_argument('--result-root',required=True,type=Path);a=p.parse_args();r=assess(target=a.target.resolve(),result_root=a.result_root.resolve());print(json.dumps({k:r[k] for k in ('status','repeatable_across_fresh_structure_panels','identified_pair_count','invalid_block_count','panel_report_sha256')},ensure_ascii=False))
if __name__=='__main__':main()
