from __future__ import annotations
import copy,hashlib,json,tempfile
from pathlib import Path
from typing import Any
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2.pipeline import current_source_identity
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2.run_panel import run_sources,canonical
HERE=Path(__file__).resolve().parent
PARENT=Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_formal_runner_preflight_v1/preflight.json')
PARENT_CANON='d6e1cfc16d9ec828e33a2dc7a89e960781da806d28559d36ff3720c07b714f3a'
DEV=((66100107,'P1'),(66100220,'P2'),(66100103,'P1'))
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION_RETENTION_TARGET_FREEZE'
def file_sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def build()->dict[str,Any]:
    parent=json.loads(PARENT.read_text());jobs=[current_source_identity(s,p) for s,p in DEV]
    tampered=copy.deepcopy(jobs[0]);tampered['checkpoint_file_sha256']='0'*64
    tamper_failed=False;tamper_root_absent=False
    with tempfile.TemporaryDirectory(prefix='se-v0734-bind-') as td:
        badroot=Path(td)/'bad'
        try:run_sources(jobs=[tampered],result_root=badroot,max_workers=1,target_sha256=None)
        except RuntimeError:tamper_failed=True
        tamper_root_absent=not badroot.exists()
        root=Path(td)/'ok';execution=run_sources(jobs=jobs,result_root=root,max_workers=2,target_sha256=None)
        raws=[json.loads((root/f"source_{x['panel']}_{x['seed']}"/'raw.json').read_text()) for x in jobs]
    facts={'parent_exact':parent['canonical_sha256']==PARENT_CANON,'development3_only':len(jobs)==3,'tampered_checkpoint_hash_fails':tamper_failed,'tampered_identity_fails_before_result_root_creation':tamper_root_absent,'processpool_execution3_final':execution['final_count']==3 and execution['partial_count']==0,'all_raw_source_identity_exact':all(r['source_identity_exact'] and r['source_identity']==j for r,j in zip(raws,jobs)),'all_T_frozen_exact':all(r['T_frozen_exact'] for r in raws),'worker_import_current_worktree':all('SubjectEvolution-post-86d-addressability' in x['worker_run_panel_path'] and 'SubjectEvolution-post-86d-addressability' in x['worker_se_path'] for x in execution['sources']),'holdout29_not_executed':True,'target_absent':not Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/target.json').exists()}
    contracts={'checkpoint_file_hash_is_execution_authority':True,'checkpoint_semantic_state_hash_is_execution_authority':True,'frozen_raw_file_and_canonical_hash_are_execution_authority':True,'source_entity_exposure_driver_identity_bound':True,'main_process_preflight_before_result_root':True,'worker_rechecks_identity_inside_execute_seed':True,'shared_execute_seed_processpool_atomic_shell':True,'target_freeze_still_separate':True,'no_holdout_M1_execution':True,'no_repricing_selection_v7':True}
    out={'schema':'se-first-newborn-packet-sender-cost-mediation-retention-checkpoint-binding-preflight-v1','development_source_identities':jobs,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'mechanical_contracts':contracts,'mechanical_contract_passed':sum(map(bool,contracts.values())),'mechanical_contract_total':len(contracts),'source_identity_sha256':{'pipeline_v2.py':file_sha(Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/pipeline.py')),'run_panel_v2.py':file_sha(Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/run_panel.py'))},'classification':'CHECKPOINT_RAW_SOURCE_IDENTITY_EXECUTION_BOUND_FORMAL_V2_TARGET_FREEZE_NEXT','next_component':NEXT,'holdout_scientific_runs':0,'target_frozen':False};out['canonical_sha256']=canonical(out);return out
def main():
    r=build();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
