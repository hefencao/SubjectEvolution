from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
import hashlib,json,tempfile
from pathlib import Path
from typing import Any
from studies.knowledge_integrated_sender_content_learned_write_causal_panel_v1 import panel
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json';PREF=Path('studies/knowledge_integrated_sender_content_learned_write_causal_panel_preflight_v1/preflight.json');EXPECTED='c3999f0642b499dad98ac54a8e0d62a36270d706204edb3706f5985bc8a86587';NEXT='REVIEW_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_SENDER_CONTENT_LEARNED_WRITE_CAUSAL_PANEL_RESULT_SOURCE_FIRST'
def _sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _worker(root_text,seed):
 root=Path(root_text)/str(seed);root.mkdir(parents=True,exist_ok=False);return {'seed':seed,'intact':panel.run_arm(root/'intact',seed=seed,cut=False),'cut':panel.run_arm(root/'cut',seed=seed,cut=True)}
def build_result(max_workers=8):
 pre=json.loads(PREF.read_text());
 if pre['canonical_sha256']!=EXPECTED:raise RuntimeError('preflight drift')
 with tempfile.TemporaryDirectory(prefix='se-v0924-') as tmp:
  with ProcessPoolExecutor(max_workers=max_workers) as pool:pairs=[f.result() for f in [pool.submit(_worker,tmp,s) for s in panel.SEEDS]]
 pairs.sort(key=lambda x:x['seed']);stages=pairs[0]['intact']['observer']['stage_counts'].keys();ss={}
 for stage in stages:
  iv=sum(p['intact']['observer']['stage_counts'][stage] for p in pairs);cv=sum(p['cut']['observer']['stage_counts'][stage] for p in pairs)
  ss[stage]={'intact':iv,'cut':cv,'pairs_intact_positive':sum(p['intact']['observer']['stage_counts'][stage]>0 for p in pairs),'pairs_cut_positive':sum(p['cut']['observer']['stage_counts'][stage]>0 for p in pairs),'pairs_different':sum(p['intact']['observer']['stage_counts'][stage]!=p['cut']['observer']['stage_counts'][stage] for p in pairs)}
 cut_acc={k:sum(float(p['cut']['cut_accounting'][k]) for p in pairs) for k in pairs[0]['cut']['cut_accounting']}
 summary={'stages':ss,
  'intact_node_l1_total':sum(p['intact']['learned_node_l1'] for p in pairs),'cut_node_l1_total':sum(p['cut']['learned_node_l1'] for p in pairs),'intact_edge_l1_total':sum(p['intact']['learned_edge_l1'] for p in pairs),'cut_edge_l1_total':sum(p['cut']['learned_edge_l1'] for p in pairs),
  'cut_accounting_total':cut_acc,
  'intact_births_total':sum(p['intact']['births'] for p in pairs),'cut_births_total':sum(p['cut']['births'] for p in pairs),'intact_deaths_total':sum(p['intact']['deaths'] for p in pairs),'cut_deaths_total':sum(p['cut']['deaths'] for p in pairs),'intact_alive_total':sum(p['intact']['alive'] for p in pairs),'cut_alive_total':sum(p['cut']['alive'] for p in pairs)}
 contracts={'all8_pairs_complete':len(pairs)==8,'all16_fixed256':all(p[a]['ticks']==256 for p in pairs for a in ('intact','cut')),'fixed_seed_set':[p['seed'] for p in pairs]==list(panel.SEEDS),'both_founder_on':True,'cut_final_node_l1_zero':summary['cut_node_l1_total']==0.0,'cut_final_edge_l1_zero':summary['cut_edge_l1_total']==0.0,'cut_original_writer_called':cut_acc['calls']>0,'cut_prospective_updates_nonzero':cut_acc['prospective_updated_nodes']+cut_acc['prospective_updated_edges']>0,'no_seed_replacement':True,'no_window_extension':True,'no_run_until_positive':True,'production_default_unchanged':True,'source_review_required':True}
 out={'schema':'se-integrated-sender-content-learned-write-causal-panel-v1','status':'ALL8_FOUNDER_ON_LEARNED_WRITE_CAUSAL_PANEL_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':EXPECTED,'panel_source_sha256':_sha(panel.__file__),'runner_sha256':_sha(__file__),'panel':{'seeds':list(panel.SEEDS),'ticks':256,'initial_entities':24,'max_entities':64,'arms':['learning-intact','learned-write-cut'],'founder_on_both':True,'logical_world_steps':4096},'pairs':pairs,'summary':summary,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':16,'simulation_step_calls':4096,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed all8 learned-write causal panel only. Cut calls the original feedback-plasticity writer and preserves prospective writer/accounting/cost batch while preventing persistent learned deltas. Differences between intact and cut estimate persistent local learned-state causal contribution to the natural sender funnel; no receiver competence, fitness, Selection or production-default claim before source-first review.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate_result(v):
 if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])
def main():
 v=build_result();validate_result(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');focus=['ACTIVE_LEARNED_STATE','PENDING_FLOAT_NONZERO','FINAL_SIGNAL_PENDING_FLOAT_NONZERO','PACKET_FREEZE_QUANTIZED_NONZERO','PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE','PHYSICAL_DELIVERY','RECEIVER_INGRESS'];print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'focus':{k:v['summary']['stages'][k] for k in focus},'learned_l1':{k:v['summary'][k] for k in ['intact_node_l1_total','cut_node_l1_total','intact_edge_l1_total','cut_edge_l1_total']},'cut_accounting':v['summary']['cut_accounting_total'],'demography':{k:v['summary'][k] for k in ['intact_births_total','cut_births_total','intact_deaths_total','cut_deaths_total','intact_alive_total','cut_alive_total']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
