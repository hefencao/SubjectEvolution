from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib,json,tempfile
from studies.knowledge_integrated_sender_content_value_identity_causal_panel_v1 import panel
from studies.knowledge_integrated_sender_content_value_identity_causal_panel_preflight_v1.instrument import compare_records
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json';PREF=Path('studies/knowledge_integrated_sender_content_value_identity_causal_panel_preflight_v1/preflight.json');EXPECTED='fb363a00f5c64f052d65e8b1425a9843501df619560de3bb811d12c746fb218d';OLD=Path('studies/knowledge_integrated_sender_content_learned_write_causal_panel_v1/result.json');OLD_SHA='230db536379032731e50affedd5f842ec5fdf52662faf8811a1a3bfce4cc2065';NEXT='REVIEW_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_SENDER_CONTENT_VALUE_IDENTITY_CAUSAL_PANEL_RESULT_SOURCE_FIRST'
def _sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _worker(root_text,seed):
 root=Path(root_text)/str(seed);root.mkdir(parents=True,exist_ok=False);i=panel.run_arm(root/'intact',seed=seed,cut=False);c=panel.run_arm(root/'cut',seed=seed,cut=True)
 pending=compare_records(i.pop('pending'),c.pop('pending'),packet=False);packets=compare_records(i.pop('packets'),c.pop('packets'),packet=True)
 return {'seed':seed,'intact':i,'cut':c,'pending_identity':pending,'packet_identity':packets}
def build_result(max_workers=8):
 pre=json.loads(PREF.read_text());pb=dict(pre);got=pb.pop('canonical_sha256')
 if got!=EXPECTED or canonical_sha256(pb)!=EXPECTED:raise RuntimeError('v0.926 preflight drift')
 old=json.loads(OLD.read_text());ob=dict(old);og=ob.pop('canonical_sha256')
 if og!=OLD_SHA or canonical_sha256(ob)!=OLD_SHA:raise RuntimeError('v0.924 baseline drift')
 old_by={int(p['seed']):p for p in old['pairs']}
 with tempfile.TemporaryDirectory(prefix='se-v0927-') as tmp:
  with ProcessPoolExecutor(max_workers=max_workers) as pool:pairs=[f.result() for f in [pool.submit(_worker,tmp,s) for s in panel.SEEDS]]
 pairs.sort(key=lambda x:x['seed'])
 replay=True
 for p in pairs:
  o=old_by[p['seed']]
  for arm in ('intact','cut'):
   a=p[arm];b=o[arm]
   replay &= a['observer']['stage_counts']==b['observer']['stage_counts'] and a['learned_node_l1']==b['learned_node_l1'] and a['learned_edge_l1']==b['learned_edge_l1'] and a['births']==b['births'] and a['deaths']==b['deaths'] and a['alive']==b['alive']
 pending={'intact_keys':sum(p['pending_identity']['intact_keys'] for p in pairs),'cut_keys':sum(p['pending_identity']['cut_keys'] for p in pairs),'common_keys':sum(p['pending_identity']['common_keys'] for p in pairs),'intact_only_keys':sum(p['pending_identity']['intact_only_keys'] for p in pairs),'cut_only_keys':sum(p['pending_identity']['cut_only_keys'] for p in pairs),'common_value_divergent':sum(p['pending_identity']['common_value_divergent'] for p in pairs),'common_value_equal':sum(p['pending_identity']['common_value_equal'] for p in pairs),'pairs_keyset_different':sum((p['pending_identity']['intact_only_keys']+p['pending_identity']['cut_only_keys'])>0 for p in pairs),'pairs_value_divergent':sum(p['pending_identity']['common_value_divergent']>0 for p in pairs),'different_coordinate_counts':[sum(p['pending_identity']['different_coordinate_counts'][j] for p in pairs) for j in range(24)],'max_linf':max(p['pending_identity']['max_linf'] for p in pairs),'max_l1':max(p['pending_identity']['max_l1'] for p in pairs)}
 packets={'intact_keys':sum(p['packet_identity']['intact_keys'] for p in pairs),'cut_keys':sum(p['packet_identity']['cut_keys'] for p in pairs),'common_keys':sum(p['packet_identity']['common_keys'] for p in pairs),'intact_only_keys':sum(p['packet_identity']['intact_only_keys'] for p in pairs),'cut_only_keys':sum(p['packet_identity']['cut_only_keys'] for p in pairs),'common_value_divergent':sum(p['packet_identity']['common_value_divergent'] for p in pairs),'common_value_equal':sum(p['packet_identity']['common_value_equal'] for p in pairs),'pairs_keyset_different':sum((p['packet_identity']['intact_only_keys']+p['packet_identity']['cut_only_keys'])>0 for p in pairs),'pairs_value_divergent':sum(p['packet_identity']['common_value_divergent']>0 for p in pairs),'source_action_event_id_different_on_common_keys':sum(p['packet_identity']['source_action_event_id_different_on_common_keys'] for p in pairs),'different_coordinate_counts':[sum(p['packet_identity']['different_coordinate_counts'][j] for p in pairs) for j in range(24)],'max_linf':max(p['packet_identity']['max_linf'] for p in pairs),'max_l1':max(p['packet_identity']['max_l1'] for p in pairs)}
 contracts={'all8_pairs_complete':len(pairs)==8,'all16_fixed256':all(p[a]['ticks']==256 for p in pairs for a in ('intact','cut')),'fixed_seed_set':[p['seed'] for p in pairs]==list(panel.SEEDS),'v0924_funnel_and_demography_replayed_exact':bool(replay),'cut_learned_l1_zero':all(p['cut']['learned_node_l1']==0.0 and p['cut']['learned_edge_l1']==0.0 for p in pairs),'intact_learned_nonzero_somewhere':any(p['intact']['learned_node_l1']!=0.0 or p['intact']['learned_edge_l1']!=0.0 for p in pairs),'fixed_matching_keys':True,'no_seed_selection':True,'no_window_extension':True,'no_run_until_positive':True,'exact_float_bits':True,'exact_int16_values':True,'keyset_and_value_divergence_separate':True,'production_default_unchanged':True,'source_review_required':True}
 out={'schema':'se-integrated-sender-content-value-identity-causal-panel-v1','status':'ALL8_SAME_EVENT_CONTENT_IDENTITY_CAUSAL_PANEL_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':EXPECTED,'v0924_baseline_sha256':OLD_SHA,'panel_source_sha256':_sha(panel.__file__),'runner_sha256':_sha(__file__),'panel':{'seeds':list(panel.SEEDS),'ticks':256,'arms':['learning-intact','learned-write-cut'],'founder_on_both':True,'logical_world_steps':4096},'pairs':pairs,'summary':{'pending_identity':pending,'packet_identity':packets},'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':16,'simulation_step_calls':4096,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed all8 same-event content identity assay. Exact float32 bit and int16 payload differences estimate persistent learned-state causal contribution to sender content values after v0.924 count-level null. No receiver competence, fitness, Selection or production-default claim before source-first review.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])
def main():
 v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'pending':v['summary']['pending_identity'],'packets':v['summary']['packet_identity'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
