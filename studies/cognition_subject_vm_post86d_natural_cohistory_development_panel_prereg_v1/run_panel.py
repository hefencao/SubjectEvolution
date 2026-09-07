from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.cognition_subject_vm_post86d_natural_cohistory_panel_pipeline_preflight_v1.pipeline import canonical,run_panel
HERE=Path(__file__).resolve().parent
TARGET=HERE/'target.json'
EXTERNAL_PARENT=Path('/home/unkloser/projects/SubjectEvolution-RESULT')

def target_body()->dict[str,Any]:
 d=json.loads(TARGET.read_text()); frozen=d.pop('canonical_sha256')
 if canonical(d)!=frozen: raise RuntimeError('cohistory target canonical drift')
 return d

def execute()->dict[str,Any]:
 t=target_body(); root=EXTERNAL_PARENT/t['result_root_name']
 if root.exists(): raise RuntimeError('cohistory development result root already exists')
 EXTERNAL_PARENT.mkdir(parents=True,exist_ok=True)
 manifest=run_panel(root,t['seeds'],ticks=t['ticks_per_world'],max_workers=t['max_workers'])
 receipt={'schema':'se-post86d-natural-cohistory-development-execution-receipt-v1','target_canonical_sha256':json.loads(TARGET.read_text())['canonical_sha256'],'result_root_name':t['result_root_name'],'worlds':len(t['seeds']),'ticks_per_world':t['ticks_per_world'],'max_workers':t['max_workers'],'manifest_canonical_sha256':manifest['canonical_sha256'],'final_count':manifest['final_count'],'partial_count':manifest['partial_count'],'scientific_assessment_performed':False,'fresh':False}
 receipt['canonical_sha256']=canonical(receipt); (root/'execution_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2,sort_keys=True)+'\n'); return receipt

def main(): print(json.dumps(execute(),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
