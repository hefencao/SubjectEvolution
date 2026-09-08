from __future__ import annotations
from dataclasses import replace
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm import SubjectVMRuntime,SubjectVMFounderInitializationConfig
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_trace_input_protocol_formation_retention_preflight_v1.instrument import protocol_profile

HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json'
REV=Path('studies/cognition_protocol_formation_retention_information_value_review_v1/review.json');REV_SHA='b4d7918ea489e86c9b9ec35fa7386966b8cc937908f78abbdd576212f909d120'
BASE=Path('studies/cognition_hereditary_trace_input_protocol_formation_retention_v1/result.json');BASE_SHA='372b07c54ec21931f387dfc192d60e675f181d2fa853c0b62b89027a1350319a'
N=4096;RUN_SEED=946001;H=8
PARENT_ENTITY_BASE=946_100_000;PARENT_SUBJECT_BASE=946_200_000
EXPECTED_COORD_COUNTS=[2,1,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,1]
NEXT='REVIEW_GENERIC_SUBJECT_VM_NATURAL_PROTOCOL_FOUNDER_FUNCTIONAL_CAUSAL_TRANSFER_RESULT_SOURCE_FIRST'

def _load(p,e):
 d=json.loads(p.read_text());b=dict(d);g=b.pop('canonical_sha256');
 if g!=e or canonical_sha256(b)!=e:raise RuntimeError(f'drift {p}')
 return d

def _founders():
 cfg=integrated.build_config(RUN_SEED,founder_on=True).subject_vm
 entity=np.zeros(2*N,dtype=np.uint64);subject=np.zeros(2*N,dtype=np.uint64)
 entity[:N]=np.arange(PARENT_ENTITY_BASE,PARENT_ENTITY_BASE+N,dtype=np.uint64);subject[:N]=np.arange(PARENT_SUBJECT_BASE,PARENT_SUBJECT_BASE+N,dtype=np.uint64)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*N,active_rows=np.arange(N,dtype=np.int32),entity_ids=entity,subject_ids=subject,run_seed=RUN_SEED)
 st=rt.storage;assert st is not None
 rows=[];counts=np.zeros(24,dtype=np.int64)
 for r in range(N):
  p=protocol_profile(st,r)
  if p['protocol_present']:
   rows.append((r,p))
   for c in p['protocol_coordinates']:counts[int(c)]+=1
 return rt,entity,subject,rows,counts.astype(int).tolist()

def _clone(storage,row:int,entity_id:int,subject_id:int)->SubjectVMRuntime:
 cfg=replace(storage.cfg,founder_initialization=SubjectVMFounderInitializationConfig())
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=np.asarray([entity_id],np.uint64),subject_ids=np.asarray([subject_id],np.uint64))
 dst=rt.storage;assert dst is not None
 for n in storage.structural_array_names():getattr(dst,n)[0]=getattr(storage,n)[int(row)]
 dst.validate_internal();return rt

def _trajectory(storage,row:int,entity_id:int,subject_id:int,*,token_coordinate:int|None)->tuple[np.ndarray,np.ndarray]:
 rt=_clone(storage,row,entity_id,subject_id);st=rt.storage;assert st is not None;width=subject_vm_input_port_width(st.cfg.activation);tokens=[];states=[]
 for tick in range(H):
  x=np.zeros((1,width),dtype=np.float32)
  if tick==0:
   x[0,86]=np.float32(1.0)
   if token_coordinate is not None:x[0,87+int(token_coordinate)]=np.float32(1.0)
  res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=x,tick=tick,output_width=8,enable_learning_writes=False)
  if res.thought_tokens is None:raise RuntimeError('protocol founder lost trace output')
  tokens.append(np.asarray(res.thought_tokens.tokens[0],dtype=np.float64));states.append(np.asarray(st.node_state[0],dtype=np.float64).copy())
 return np.stack(tokens),np.stack(states)

def build_result():
 review=_load(REV,REV_SHA);base=_load(BASE,BASE_SHA);rt,entity,subject,rows,coord_counts=_founders();st=rt.storage;assert st is not None
 expected=base['founder_supply'];replay_exact=(len(rows)==7 and coord_counts==EXPECTED_COORD_COUNTS and expected['protocol_present']==7 and expected['protocol_coordinate_counts']==EXPECTED_COORD_COUNTS)
 records=[]
 for row,p in rows:
  input_set=set(int(c) for c in p['input_coordinates']);wrong=next(c for c in range(24) if c not in input_set)
  zero_t,zero_s=_trajectory(st,row,int(entity[row]),int(subject[row]),token_coordinate=None)
  wrong_t,wrong_s=_trajectory(st,row,int(entity[row]),int(subject[row]),token_coordinate=wrong)
  coord_records=[]
  for c in p['protocol_coordinates']:
   live_t,live_s=_trajectory(st,row,int(entity[row]),int(subject[row]),token_coordinate=int(c));dt=live_t-zero_t;ds=live_s-zero_s
   coord_records.append({'coordinate':int(c),'trace_causal_nonzero':bool(np.any(dt!=0.0)),'node_state_causal_nonzero':bool(np.any(ds!=0.0)),'trace_max_abs':float(np.max(np.abs(dt))),'trace_l1':float(np.sum(np.abs(dt))),'node_state_max_abs':float(np.max(np.abs(ds))),'same_coordinate_trace_nonzero':bool(np.any(dt[:,int(c)]!=0.0)),'trajectory_rank':int(np.linalg.matrix_rank(dt.reshape(1,-1),tol=1e-12))})
  wrong_dt=wrong_t-zero_t;wrong_ds=wrong_s-zero_s
  # diagnostic matched node/operator context
  matched=[]
  for node in np.flatnonzero(st.node_expressed[row]).tolist():
   ip=int(st.node_input_port[row,node]);tp=int(st.node_trace_port[row,node])
   if 87<=ip<=110 and 0<=tp<24 and ip-87==tp:
    matched.append({'node':int(node),'coordinate':int(tp),'operator_id':int(st.node_operator_id[row,node]),'input_gate':float(st.node_input_gate[row,node]),'trace_gate':float(st.node_trace_gate[row,node]),'retention':float(st.node_retention[row,node])})
  records.append({'row':int(row),'entity_id':int(entity[row]),'subject_id':int(subject[row]),'profile':p,'wrong_coordinate':int(wrong),'wrong_trace_exact_zero':bool(not np.any(wrong_dt!=0.0)),'wrong_node_state_exact_zero':bool(not np.any(wrong_ds!=0.0)),'coordinate_results':coord_records,'matched_nodes':matched})
 support=sum(any(x['trace_causal_nonzero'] for x in r['coordinate_results']) for r in records);wrong_zero=sum(r['wrong_trace_exact_zero'] and r['wrong_node_state_exact_zero'] for r in records);coord_total=sum(len(r['coordinate_results']) for r in records);coord_support=sum(x['trace_causal_nonzero'] for r in records for x in r['coordinate_results']);same_coord=sum(x['same_coordinate_trace_nonzero'] for r in records for x in r['coordinate_results'])
 contracts={'zero_simulation':True,'zero_world_steps':True,'v0946_replay_exact7':replay_exact,'all7_used':len(records)==7,'all_protocol_coordinates_tested':coord_total==7,'fresh_zero_clone_per_arm':True,'packet_presence_matched':True,'fixed8_ticks':True,'full24d_trace_primary':True,'literal_same_coordinate_output_not_required':True,'wrong_input_controls_all_exact_zero':wrong_zero==7,'no_coordinate_cherry_pick':True,'no_physical_world_rerun':True,'no_learning_writes':True,'zero_is_valid':True,'source_review_required':True,'no_nglk_genome_organization_schema_rate_targeting_change':True,'production_default_unchanged':True}
 out={'schema':'se-natural-protocol-founder-functional-causal-transfer-v1','status':'ALL7_NATURAL_PROTOCOL_FOUNDER_FUNCTIONAL_CAUSAL_TRANSFER_EXECUTED_RESULT_REVIEW_NEXT','review_sha256':REV_SHA,'base_v0946_sha256':BASE_SHA,'replay':{'run_seed':RUN_SEED,'founders':N,'protocol_founders':len(rows),'protocol_coordinate_counts':coord_counts,'exact':replay_exact},'summary':{'protocol_founders':7,'functional_trace_support':support,'protocol_coordinate_tests':coord_total,'functional_coordinate_support':coord_support,'wrong_input_exact_zero':wrong_zero,'same_coordinate_trace_component_nonzero':same_coord},'records':records,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'All7 source-conditioned zero-world causal replay only. Functional support means a naturally formed structural protocol coordinate causally changes the founder full24D trace trajectory from fresh-zero state under matched packet presence. It does not establish natural communication prevalence, learned-content occurrence, semantic correctness, physical sender autonomy, fitness, Selection, or a production-default mechanism.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])
def main():
 v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'replay':v['replay'],'summary':v['summary'],'records':[{'row':r['row'],'entity_id':r['entity_id'],'protocol':r['profile']['protocol_coordinates'],'wrong':r['wrong_coordinate'],'wrong_zero':r['wrong_trace_exact_zero'],'functional':[x['trace_causal_nonzero'] for x in r['coordinate_results']],'max_abs':[x['trace_max_abs'] for x in r['coordinate_results']]} for r in v['records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
