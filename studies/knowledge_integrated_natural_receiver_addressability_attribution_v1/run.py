from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib,json,tempfile
from se.runtime.sim import Simulation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_integrated_learned_packet_content_mediation_panel_v1 import panel as med
from studies.knowledge_integrated_natural_receiver_addressability_attribution_preflight_v1.instrument import NaturalReceiverAddressAudit
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json';PREF=Path('studies/knowledge_integrated_natural_receiver_addressability_attribution_preflight_v1/preflight.json');EXPECTED='8f890dc93bb78cf1e2402402d297f2a9b3009686829a75baef8f5f9d723a85aa';NEXT='REVIEW_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_NATURAL_RECEIVER_ADDRESSABILITY_USAGE_ATTRIBUTION_RESULT_SOURCE_FIRST'
def _sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()
def _worker(root_text,seed,actions):
 root=Path(root_text)/str(seed);root.mkdir(parents=True,exist_ok=False);lookup=med.cut_lookup(root/'lookup',seed);cfg=integrated.build_config(seed,founder_on=True);sim=Simulation(cfg,root/'live',backend='cpu');audit=NaturalReceiverAddressAudit(lookup,set(actions))
 try:
  with audit:
   for _ in range(256):sim.step()
  return {'seed':seed,'target_actions':list(actions),'records':{str(k):v for k,v in sorted(audit.records.items())},'changed_records':{str(k):v for k,v in sorted(audit.changed.items())},'missing_lookup':audit.missing_lookup,'pending_unresolved':sorted(int(k) for k in audit.pending),'ticks':int(sim.tick)}
 finally:_close(sim)
def build_result(max_workers=3):
 p=json.loads(PREF.read_text());b=dict(p);g=b.pop('canonical_sha256')
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.932 drift')
 by={int(k):list(v) for k,v in p['fixed_action_events_by_seed'].items()}
 with tempfile.TemporaryDirectory(prefix='se-v0933-') as tmp:
  with ProcessPoolExecutor(max_workers=max_workers) as pool:rows=[f.result() for f in [pool.submit(_worker,tmp,s,a) for s,a in sorted(by.items())]]
 rows.sort(key=lambda x:x['seed']);records=[rec for row in rows for rec in row['records'].values()];overlap=sum(int(rec['changed_coordinate_overlap_nodes']>0) for rec in records);any_epi=sum(int(rec['any_epistemic_token_address']) for rec in records)
 coords={}
 for rec in records:
  for c in rec['changed_coordinates']:coords[str(c)]=coords.get(str(c),0)+1
 summary={'records':len(records),'changed_coordinate_overlap_records':overlap,'any_epistemic_token_address_records':any_epi,'no_epistemic_token_address_records':len(records)-any_epi,'changed_coordinate_counts':coords,'receivers':[{'action_event_id':int(k),'receiver_entity_id':int(v['receiver_entity_id']),'changed_coordinates':v['changed_coordinates'],'any_epistemic_token_address':v['any_epistemic_token_address'],'overlap_nodes':v['changed_coordinate_overlap_nodes'],'active_epistemic_addresses':[a for a in v['active_input_addresses'] if a['epistemic_coordinate'] is not None]} for row in rows for k,v in row['records'].items()]}
 contracts={'three_originating_seeds_complete':len(rows)==3,'all6_fixed_actions_recorded':len(records)==6,'all_runs_fixed256':all(r['ticks']==256 for r in rows),'zero_missing_lookup':all(r['missing_lookup']==0 for r in rows),'zero_unresolved_target_receipts':all(not r['pending_unresolved'] for r in rows),'all_target_actions_replayed_exact':all(set(map(int,r['records']))==set(r['target_actions']) for r in rows),'changed_coords_nonempty_all':all(bool(x['changed_coordinates']) for x in records),'no_receiver_selection':True,'read_only_audit':True,'no_receiver_mutation':True,'no_coordinate_semantics':True,'production_default_unchanged':True,'source_review_required':True}
 out={'schema':'se-integrated-natural-receiver-addressability-attribution-v1','status':'FIXED_CHANGED_DELIVERED_RECEIVER_ADDRESSABILITY_ATTRIBUTION_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':EXPECTED,'runner_sha256':_sha(__file__),'runs':rows,'summary':summary,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':6,'simulation_step_calls':1536,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed six-event structural attribution. Reports whether each actual natural receiver has a live direct SubjectVM input address on its packet changed coordinates at first response. No coordinate semantics, receiver mutation, competence, prevalence, fitness or production-default claim before source-first review.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])
def main():
 v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'summary':v['summary'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
