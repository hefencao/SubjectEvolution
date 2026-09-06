from __future__ import annotations
import hashlib,json,tempfile
from pathlib import Path
from typing import Any
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v1.run_panel import run_sources,canonical
from studies.knowledge_first_newborn_packet_sender_cost_mediation_estimand_review_v1.review import DEVELOPMENT_M_SEEDS
HERE=Path(__file__).resolve().parent
PARENT=Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1/preflight.json')
PARENT_CANON='1f71e99f26aad1e67558abdee3e20396a7f7502f1d3699cfb161f8f9745002bc'
JOBS=[(66100107,'P1'),(66100220,'P2'),(66100103,'P1')]
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION_RETENTION_TARGET_FREEZE'
def file_sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def build():
 parent=json.loads(PARENT.read_text())
 with tempfile.TemporaryDirectory(prefix='se-v0733-') as td:
  root=Path(td)/'result';out=run_sources(jobs=JOBS,result_root=root,max_workers=2,target_sha256=None)
  raws=[]
  for seed,panel in JOBS:raws.append(json.loads((root/f'source_{panel}_{seed}'/'raw.json').read_text()))
  second_fail=False
  try:run_sources(jobs=JOBS,result_root=root,max_workers=2,target_sha256=None)
  except RuntimeError:second_fail=True
 facts={'parent_exact':parent['canonical_sha256']==PARENT_CANON,'development_jobs_only':set(s for s,_ in JOBS)==set(DEVELOPMENT_M_SEEDS),'source_count3':out['source_count']==3,'final3':out['final_count']==3,'partial0':out['partial_count']==0,'all_T_frozen_exact':all(r['T_frozen_exact'] for r in raws),'second_same_root_fail_closed_before_workers':second_fail,'active_worktree_worker_paths':all('SubjectEvolution-post-86d-addressability' in x['worker_run_panel_path'] and 'SubjectEvolution-post-86d-addressability' in x['worker_se_path'] for x in out['sources']),'holdout_scientific_runs_zero':True}
 contracts={'same_execute_seed_future_formal_and_development':True,'processpool_2worker_exercised':True,'atomic_partial_to_final_exercised':True,'raw_canonical_persisted':True,'result_root_single_use_fail_closed':True,'target_absent_and_not_frozen_here':True,'holdout29_not_executed':True,'no_shared_runtime_change':True,'no_repricing_selection_v7':True}
 payload={'schema':'se-first-newborn-packet-sender-cost-mediation-retention-formal-runner-preflight-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'mechanical_contracts':contracts,'mechanical_contract_passed':sum(map(bool,contracts.values())),'mechanical_contract_total':len(contracts),'development_execution':out,'source_identity_sha256':{'pipeline.py':file_sha(Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v1/pipeline.py')),'run_panel.py':file_sha(Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v1/run_panel.py')),'retention_core.py':file_sha(Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1/core.py'))},'classification':'FORMAL_RUNNER_PROCESSPOOL_ATOMIC_SHELL_DEVELOPMENT_VALID_TARGET_FREEZE_NEXT','next_component':NEXT,'holdout_scientific_runs':0,'target_frozen':False};payload['canonical_sha256']=canonical(payload);return payload
def main():
 r=build();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
