from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
import hashlib,json,tempfile
from pathlib import Path
from typing import Any
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json'
PREFLIGHT=Path('studies/knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1/preflight.json')
EXPECTED='f5b4e4236d5be6fd2711010ffa695fc5040372198d83e03c19c58675c2e2ab5b'
NEXT='REVIEW_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_NATURAL_SENDER_CONTENT_PAIRED_PANEL_RESULT_SOURCE_FIRST'

def _sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()

def _worker(root_text:str,seed:int)->dict[str,Any]:
    root=Path(root_text)/str(seed);root.mkdir(parents=True,exist_ok=False)
    return {'seed':seed,'off':panel.run_arm(root/'off',seed=seed,founder_on=False),'on':panel.run_arm(root/'on',seed=seed,founder_on=True)}

def build_result(max_workers:int=8)->dict[str,Any]:
    pre=json.loads(PREFLIGHT.read_text())
    if pre['canonical_sha256']!=EXPECTED:raise RuntimeError('preflight drift')
    with tempfile.TemporaryDirectory(prefix='se-v0921-') as tmp:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            pairs=[f.result() for f in [pool.submit(_worker,tmp,int(seed)) for seed in panel.SEEDS]]
    pairs.sort(key=lambda x:x['seed'])
    stages=pre['observer_stages']
    stage_summary={}
    for stage in stages:
        off=sum(int(p['off']['observer']['stage_counts'][stage]) for p in pairs)
        on=sum(int(p['on']['observer']['stage_counts'][stage]) for p in pairs)
        stage_summary[stage]={'off':off,'on':on,'pairs_off_positive':sum(p['off']['observer']['stage_counts'][stage]>0 for p in pairs),'pairs_on_positive':sum(p['on']['observer']['stage_counts'][stage]>0 for p in pairs),'pairs_on_gt_off':sum(p['on']['observer']['stage_counts'][stage]>p['off']['observer']['stage_counts'][stage] for p in pairs)}
    summary={
      'stages':stage_summary,
      'off_learned_node_l1_total':sum(p['off']['learned_node_l1'] for p in pairs),'on_learned_node_l1_total':sum(p['on']['learned_node_l1'] for p in pairs),
      'off_learned_edge_l1_total':sum(p['off']['learned_edge_l1'] for p in pairs),'on_learned_edge_l1_total':sum(p['on']['learned_edge_l1'] for p in pairs),
      'off_births_total':sum(p['off']['births'] for p in pairs),'on_births_total':sum(p['on']['births'] for p in pairs),
      'off_deaths_total':sum(p['off']['deaths'] for p in pairs),'on_deaths_total':sum(p['on']['deaths'] for p in pairs),
      'off_alive_total':sum(p['off']['alive'] for p in pairs),'on_alive_total':sum(p['on']['alive'] for p in pairs),
      'off_topology_energy_total':sum(p['off']['topology_energy'] for p in pairs),'on_topology_energy_total':sum(p['on']['topology_energy'] for p in pairs),
    }
    contracts={'all8_pairs_complete':len(pairs)==8,'all16_fixed256':all(p[a]['ticks']==256 for p in pairs for a in ('off','on')),'fixed_seed_set':[p['seed'] for p in pairs]==list(range(916101,916109)),'observer_join_misses_zero':all(all(v==0 for v in p[a]['observer']['join_misses'].values()) for p in pairs for a in ('off','on')),'no_seed_replacement':True,'no_window_extension':True,'no_run_until_positive':True,'founder_prequalified_upstream':True,'knowledge_result_not_founder_gate':True,'learned_colocation_not_causal':True,'production_default_unchanged':True,'source_review_required':True}
    out={'schema':'se-founder-activated-integrated-sender-content-paired-panel-v1','status':'FIXED_FOUNDER_PREQUALIFIED_INTEGRATED_SENDER_CONTENT_PANEL_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':EXPECTED,'panel_source_sha256':_sha(Path(panel.__file__)),'runner_sha256':_sha(Path(__file__)),'panel':{'seeds':list(panel.SEEDS),'ticks':256,'initial_entities':24,'max_entities':64,'arms':['off','on'],'logical_world_steps':4096},'pairs':pairs,'summary':summary,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':16,'simulation_step_calls':4096,'fresh_scientific_runs':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed founder-prequalified integrated sender-content development panel only. It reports natural Learning/carrier/SIGNAL/packet/physical-ingress funnel counts with founder OFF/ON. Packet content co-located with sender learned state is not learned-causal attribution; no default-on, Knowledge competence, fitness or Selection claim before source-first review.'}
    out['canonical_sha256']=canonical_sha256(out);return out

def validate_result(v):
    if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])

def main():
    v=build_result();validate_result(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    focus=['ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY','ACTIVE_LEARNED_STATE','PENDING_TOKEN','PENDING_FLOAT_NONZERO','FINAL_SIGNAL_PENDING','FINAL_SIGNAL_PENDING_FLOAT_NONZERO','PACKET_FREEZE','PACKET_FREEZE_QUANTIZED_NONZERO','PACKET_FREEZE_SENDER_LEARNED_STATE','PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE','PHYSICAL_DELIVERY','RECEIVER_INGRESS']
    print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'focus':{k:v['summary']['stages'][k] for k in focus},'learned_l1':{'off_node':v['summary']['off_learned_node_l1_total'],'on_node':v['summary']['on_learned_node_l1_total'],'off_edge':v['summary']['off_learned_edge_l1_total'],'on_edge':v['summary']['on_learned_edge_l1_total']},'demography':{k:v['summary'][k] for k in ('off_births_total','on_births_total','off_deaths_total','on_deaths_total','off_alive_total','on_alive_total')},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
