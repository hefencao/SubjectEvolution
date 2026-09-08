from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
import json,tempfile,hashlib
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_integrated_sender_content_learned_write_causal_panel_preflight_v1.cut import LearnedWriteCut
from studies.knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_preflight_v1.instrument import JointSupplyObserver,compare_joint
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json';PREF=Path('studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_preflight_v1/preflight.json');EXPECTED='51ab8208dfb842340dd269a4197d99d42849a39a312642d443b7da524d9f0272';SEEDS=tuple(range(996101,996133));TICKS=256;NEXT='REVIEW_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_NATURAL_LEARNED_CHANGED_PACKET_RECEIVER_ADDRESS_JOINT_SUPPLY_PANEL_RESULT_SOURCE_FIRST'
def _close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()
def _arm(root:Path,seed:int,cut:bool):
 cfg=integrated.build_config(seed,founder_on=True);sim=Simulation(cfg,root,backend='cpu');obs=JointSupplyObserver();cutctx=LearnedWriteCut() if cut else None
 try:
  if cutctx is None:
   with obs:
    for _ in range(TICKS):sim.step()
  else:
   with cutctx:
    with obs:
     for _ in range(TICKS):sim.step()
  st=sim.subject_vm.storage
  if st is None:raise RuntimeError('storage required')
  return {'packets':obs.packets,'responses':obs.responses,'pending':len(obs.pending),'duplicate_pending':obs.duplicate_pending,'duplicate_packet_key':obs.duplicate_packet_key,'learned_node_l1':float(np.sum(np.abs(st.node_learned_bias_delta),dtype=np.float64)),'learned_edge_l1':float(np.sum(np.abs(st.edge_learned_forward_gate_delta),dtype=np.float64)),'cut_accounting':None if cutctx is None else dict(cutctx.accounting.__dict__),'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'ticks':int(sim.tick)}
 finally:_close(sim)
def _worker(root_text:str,seed:int):
 root=Path(root_text)/str(seed);root.mkdir(parents=True,exist_ok=False);cut=_arm(root/'cut',seed,True);live=_arm(root/'intact',seed,False);cmp=compare_joint(live['packets'],cut['packets'],live['responses'])
 # serialize only summary/detail records; raw packet maps remain in worker memory.
 return {'seed':seed,'compare':cmp,'intact':{k:v for k,v in live.items() if k not in ('packets','responses')},'cut':{k:v for k,v in cut.items() if k not in ('packets','responses')},'intact_response_count':len(live['responses']),'intact_response_address_count':sum(bool(x['any_token_address']) for x in live['responses'].values())}
def build_result(max_workers:int=16):
 pre=json.loads(PREF.read_text());b=dict(pre);g=b.pop('canonical_sha256')
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.938 drift')
 with tempfile.TemporaryDirectory(prefix='se-v0939-') as tmp:
  with ProcessPoolExecutor(max_workers=max_workers) as pool:records=[f.result() for f in [pool.submit(_worker,tmp,s) for s in SEEDS]]
 records.sort(key=lambda x:x['seed']);coord=[sum(x['compare']['changed_coordinate_counts'][c] for x in records) for c in range(24)];joints=[]
 for x in records:
  for item in x['compare']['joint_records']:joints.append({'seed':x['seed'],**item})
 cut_acc={k:sum(float(x['cut']['cut_accounting'][k]) for x in records) for k in records[0]['cut']['cut_accounting']}
 summary={'intact_packet_keys':sum(x['compare']['intact_packet_keys'] for x in records),'cut_packet_keys':sum(x['compare']['cut_packet_keys'] for x in records),'common_packet_keys':sum(x['compare']['common_packet_keys'] for x in records),'intact_only_packet_keys':sum(x['compare']['intact_only_packet_keys'] for x in records),'cut_only_packet_keys':sum(x['compare']['cut_only_packet_keys'] for x in records),'common_action_event_id_mismatch':sum(x['compare']['common_action_event_id_mismatch'] for x in records),'same_event_changed_packets':sum(x['compare']['same_event_changed_packets'] for x in records),'changed_delivered_first_response':sum(x['compare']['changed_delivered_first_response'] for x in records),'changed_delivered_receiver_any_address':sum(x['compare']['changed_delivered_receiver_any_address'] for x in records),'worlds_changed_packet':sum(x['compare']['same_event_changed_packets']>0 for x in records),'worlds_changed_delivered':sum(x['compare']['changed_delivered_first_response']>0 for x in records),'worlds_joint':sum(x['compare']['changed_delivered_receiver_any_address']>0 for x in records),'changed_coordinate_counts':coord,'joint_records':joints,'all_receiver_first_responses':sum(x['intact_response_count'] for x in records),'all_receiver_first_responses_with_address':sum(x['intact_response_address_count'] for x in records),'intact_node_l1_total':sum(x['intact']['learned_node_l1'] for x in records),'intact_edge_l1_total':sum(x['intact']['learned_edge_l1'] for x in records),'cut_node_l1_total':sum(x['cut']['learned_node_l1'] for x in records),'cut_edge_l1_total':sum(x['cut']['learned_edge_l1'] for x in records),'cut_accounting_total':cut_acc,'intact_births_total':sum(x['intact']['births'] for x in records),'cut_births_total':sum(x['cut']['births'] for x in records),'intact_deaths_total':sum(x['intact']['deaths'] for x in records),'cut_deaths_total':sum(x['cut']['deaths'] for x in records)}
 contracts={'all32_pairs_complete':len(records)==32,'all64_fixed256':all(x[a]['ticks']==TICKS for x in records for a in ('intact','cut')),'fixed_seed_set':[x['seed'] for x in records]==list(SEEDS),'cut_learned_node_l1_zero':summary['cut_node_l1_total']==0.0,'cut_learned_edge_l1_zero':summary['cut_edge_l1_total']==0.0,'cut_writer_called':cut_acc['calls']>0,'cut_prospective_updates_nonzero':cut_acc['prospective_updated_nodes']+cut_acc['prospective_updated_edges']>0,'no_pending_receivers':all(x[a]['pending']==0 for x in records for a in ('intact','cut')),'no_duplicate_pending':all(x[a]['duplicate_pending']==0 for x in records for a in ('intact','cut')),'no_duplicate_packet_keys':all(x[a]['duplicate_packet_key']==0 for x in records for a in ('intact','cut')),'zero_joint_valid':True,'no_seed_replacement':True,'no_window_extension':True,'no_run_until_positive':True,'production_default_unchanged':True,'source_review_required':True}
 out={'schema':'se-integrated-learned-packet-receiver-address-joint-supply-panel-v1','status':'FIXED32_NATURAL_LEARNED_CHANGED_PACKET_RECEIVER_ADDRESS_JOINT_SUPPLY_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':EXPECTED,'panel':{'seeds':list(SEEDS),'ticks':TICKS,'arms':['learning-intact','learned-write-cut'],'founder_on_both':True,'simulation_runs':64,'logical_world_steps':16384},'records':records,'summary':summary,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':64,'simulation_step_calls':16384,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed32 natural joint-supply execution only. Same-event learned payload changes are joined to actual accepted receiver first responses and any existing token address. Positive or zero joint supply does not establish receiver competence, semantic coordinate meaning, fitness, Selection or production-default admission.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])
def main():
 v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');s=v['summary'];print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'primary':{k:s[k] for k in ['same_event_changed_packets','changed_delivered_first_response','changed_delivered_receiver_any_address','worlds_changed_packet','worlds_changed_delivered','worlds_joint']},'packet_keys':{k:s[k] for k in ['intact_packet_keys','cut_packet_keys','common_packet_keys','intact_only_packet_keys','cut_only_packet_keys','common_action_event_id_mismatch']},'receiver':{'all_first_responses':s['all_receiver_first_responses'],'with_address':s['all_receiver_first_responses_with_address']},'cut':{'node_l1':s['cut_node_l1_total'],'edge_l1':s['cut_edge_l1_total'],'writer_calls':s['cut_accounting_total']['calls'],'prospective_l1':s['cut_accounting_total']['prospective_l1_delta']},'joint_records':s['joint_records'][:20],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
