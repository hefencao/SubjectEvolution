"""Single-use raw-only assessor for sampled-policy write co-localization prerequisite."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import sys
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
from contract import ASSIGNMENTS,BLOCKS,CELLS,RESULT_SUBDIR,STUDY_ID,assemble_panel,assess_block,canonical_sha256,file_sha256,verify_target

def assess(*,target:Path,result_root:Path):
    info=verify_target(project=PROJECT,target=target)
    if result_root.name!=RESULT_SUBDIR: raise ValueError('wrong result root')
    if list(result_root.glob('_partial_*')): raise RuntimeError('partials present; assessment forbidden')
    panel_path=result_root/'panel_report.json'; manifest_path=result_root/'artifact_manifest.json'
    if panel_path.exists() or manifest_path.exists(): raise FileExistsError('assessment artifacts already exist; no reassessment')
    artifacts=[]; blocks=[]
    for block in BLOCKS:
        reports={}
        for a in ASSIGNMENTS:
            for c in CELLS:
                arm=result_root/f"{block['id']}__{a}__{c}"; report_path=arm/'observation_report.json'; man_path=arm/'arm_manifest.json'
                if not report_path.is_file() or not man_path.is_file(): raise FileNotFoundError(arm)
                man=json.loads(man_path.read_text()); payload=json.loads(report_path.read_text())
                if man.get('scientific_assessment_performed') is not False or man.get('raw_report_sha256')!=file_sha256(report_path): raise RuntimeError('arm manifest/raw integrity mismatch')
                reports[(a,c)]=payload
                artifacts.extend([{'block_id':block['id'],'assignment':a,'cell':c,'kind':'observation_report','path':str(report_path.relative_to(result_root)),'sha256':file_sha256(report_path)},{'block_id':block['id'],'assignment':a,'cell':c,'kind':'arm_manifest','path':str(man_path.relative_to(result_root)),'sha256':file_sha256(man_path)}])
        blocks.append(assess_block(reports,block['id']))
    manifest={'schema':'se-subject-vm-v2-capability-sampled-policy-b0-colocalization-artifact-manifest-v3','study_id':STUDY_ID,'target_sha256':info['target_sha256'],'artifacts':artifacts}; manifest['manifest_sha256']=canonical_sha256(manifest); manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    panel=assemble_panel(blocks); panel['target_sha256']=info['target_sha256']; panel['artifact_manifest_sha256']=manifest['manifest_sha256']; panel['raw_only_assessment']=True; panel['requested_or_resolved_worker_count_used_in_assessment']=False; unsigned=dict(panel); unsigned.pop('panel_report_sha256',None); panel['panel_report_sha256']=canonical_sha256(unsigned); panel_path.write_text(json.dumps(panel,ensure_ascii=False,indent=2)+'\n'); return panel
def main():
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--result-root',required=True,type=Path); a=p.parse_args(); r=assess(target=a.target.resolve(),result_root=a.result_root.resolve()); print(json.dumps({k:r[k] for k in ('status','repeatable_across_fresh_structure_panels','sampled_policy_write_colocalization_supported','selection_qualification','identified_pair_count','primary_and_heredity_pair_count','invalid_block_count','panel_report_sha256')},ensure_ascii=False))
if __name__=='__main__': main()
