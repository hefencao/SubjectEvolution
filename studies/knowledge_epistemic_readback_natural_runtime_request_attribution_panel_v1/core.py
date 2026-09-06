"""Shared execution core for the birth-normalized natural readback attribution panel."""
from __future__ import annotations
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any
import heapq
import numpy as np
import se.runtime.subject_vm_activation as activation_module
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.knowledge.epistemic_packet import quantize_thought_token
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import ACTIVATION_PHASE_MASK
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

ARM='intact-lifetime-plasticity';SEARCH_PHASE_STEPS=191;TOTAL_PHASE_HORIZON=192;FOLLOWUP_WORLD_STEPS=3;LATEST_FULL_FOLLOWUP_SOURCE_PHASE=189

class FollowupComplete(RuntimeError):pass

def composed_cfg(*,seed:int,p:f1.Parameters):
 c=compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability));return replace(c,run=replace(c.run,seed=int(seed)))
def _pair(sim,row:int)->tuple[int,int]:return int(sim.entities.entity_id[row]),int(sim.entities.primary_subject_id[row])
def _alive_pairs(sim)->set[tuple[int,int]]:return {_pair(sim,int(r)) for r in np.flatnonzero(sim.entities.alive)}
def _row_for_pair(sim,pair):
 for r in np.flatnonzero(sim.entities.alive).tolist():
  if _pair(sim,int(r))==pair:return int(r)
 return None
def _joint(sim,row:int)->bool:
 s=sim.subject_vm.storage;return bool(np.any(s.node_expressed[row]&(s.node_epistemic_query_port[row]>=0))) and bool(np.any(s.node_expressed[row]&(s.node_epistemic_request_gate[row]!=0.0)))
def functional_censor(*,source_phase:int,source_alive:bool=True)->dict[str,Any]:
 requested=int(source_phase)+FOLLOWUP_WORLD_STEPS; horizon=requested>TOTAL_PHASE_HORIZON
 lost=not bool(source_alive)
 return {'source_phase':int(source_phase),'source_incidence_positive':True,'requested_followup_end':requested,'observed_followup_end':min(requested,TOTAL_PHASE_HORIZON),'functional_complete':not horizon and not lost,'functional_right_censored':horizon or lost,'functional_right_censor_reason':'SOURCE_LOST' if lost else ('F1_HORIZON' if horizon else None)}
def _accounting(sim)->dict[str,int]:
 d=asdict(sim.subject_vm.epistemic_readback_accounting);return {k:int(d[k]) for k in ('inherited_births','mutated_births','port_mutations','query_gate_mutations','request_gate_mutations')}
def _delta(a,b):return {k:int(b[k]-a[k]) for k in a}
def _drive_nodes(s,row:int)->set[int]:
 out=set()
 for n in np.flatnonzero(s.node_expressed[row]).tolist():
  if abs(float(s.node_bias[row,n]+s.node_learned_bias_delta[row,n]))>0:out.add(int(n));continue
  if int(s.node_input_port[row,n])>=0 and float(s.node_input_gate[row,n])!=0:out.add(int(n));continue
  if int(s.node_recall_port[row,n])>=0 and float(s.node_recall_gate[row,n])!=0:out.add(int(n));continue
  if int(s.node_feedback_port[row,n])>=0 and float(s.node_feedback_gate[row,n])!=0:out.add(int(n));continue
 return out
def _delay_depths(s,row:int)->dict[int,int]:
 dist={n:0 for n in _drive_nodes(s,row)};q=[(0,n) for n in dist];heapq.heapify(q)
 while q:
  d,n=heapq.heappop(q)
  if d!=dist.get(n):continue
  for e in np.flatnonzero(s.edge_expressed[row]&(s.edge_source[row]==n)).tolist():
   dst=int(s.edge_target[row,e]);nd=d+int(s.edge_delay[row,e])
   if dst not in dist or nd<dist[dst]:dist[dst]=nd;heapq.heappush(q,(nd,dst))
 return dist
def _path_snapshot(runtime:SubjectVMRuntime,row:int,trace_record:dict[str,Any]|None,batch,index:int)->dict[str,Any]:
 s=runtime.storage;depths=_delay_depths(s,row);node_trace={int(x['node_index']):x for x in ([] if trace_record is None else trace_record.get('node_activations',[]))};edges=[] if trace_record is None else trace_record.get('edge_transmissions',[])
 def record(n:int,query:bool):
  t=node_trace.get(n);incoming=[x for x in edges if int(x['target_node_index'])==n]
  base={'node':n,'state':float(s.node_state[row,n,0]),'activation_period':int(s.node_activation_period[row,n]),'activation_phase':int(s.node_activation_phase[row,n]),'structural_drive_delay_depth':depths.get(n),
        'bias':float(s.node_bias[row,n]+s.node_learned_bias_delta[row,n]),'input_port':int(s.node_input_port[row,n]),'input_gate':float(s.node_input_gate[row,n]),'recall_port':int(s.node_recall_port[row,n]),'recall_gate':float(s.node_recall_gate[row,n]),'feedback_port':int(s.node_feedback_port[row,n]),'feedback_gate':float(s.node_feedback_gate[row,n]),
        'activation_trace':None if t is None else {k:t.get(k) for k in ('previous_value','bias_value','input_port','input_value','input_gate','input_contribution','recall_token_port','recall_value','recall_gate','recall_contribution','feedback_port','feedback_value','feedback_gate','feedback_contribution','incoming_edge_contribution','node_value')},
        'incoming_edge_trace':[{k:x.get(k) for k in ('edge_index','source_node_index','delay','source_value','forward_gate','raw_contribution','bounded_contribution')} for x in incoming]}
  if query:base.update({'query_port':int(s.node_epistemic_query_port[row,n]),'query_gate':float(s.node_epistemic_query_gate[row,n]),'projection_contribution':float(s.node_state[row,n,0])*float(s.node_epistemic_query_gate[row,n])})
  else:base.update({'request_gate':float(s.node_epistemic_request_gate[row,n]),'projection_contribution':float(s.node_state[row,n,0])*float(s.node_epistemic_request_gate[row,n])})
  return base
 qnodes=np.flatnonzero(s.node_expressed[row]&(s.node_epistemic_query_port[row]>=0)).tolist();rnodes=np.flatnonzero(s.node_expressed[row]&(s.node_epistemic_request_gate[row]!=0.0)).tolist()
 return {'query_paths':[record(int(n),True) for n in qnodes],'request_paths':[record(int(n),False) for n in rnodes],
         'query_values':[float(x) for x in batch.query_values[index].tolist()],'request_value':float(batch.request_values[index]),'threshold_requested':bool(batch.requested[index]),'quantized_query_nonzero':bool(np.any(quantize_thought_token(batch.query_values[index])))}
def _install_controlled_chain(sim,row:int)->None:
 s=sim.subject_vm.storage;s.node_expressed[row]=False;s.node_expressed[row,:8]=True;s.node_state[row]=np.float32(0);s.node_operator_id[row,:8]=np.uint8(0);s.node_activation_period[row,:8]=np.uint16(1);s.node_activation_phase[row,:8]=np.uint8(0);s.node_bias[row,:8]=np.float32(0);s.node_bias[row,0]=np.float32(1);s.node_learned_bias_delta[row,:8]=np.float32(0);s.node_retention[row,:8]=np.float32(0)
 for port,gate in (('node_input_port','node_input_gate'),('node_recall_port','node_recall_gate'),('node_feedback_port','node_feedback_gate')):getattr(s,port)[row,:8]=np.int16(-1);getattr(s,gate)[row,:8]=np.float32(0)
 s.node_epistemic_query_port[row]=np.int16(-1);s.node_epistemic_query_gate[row]=np.float32(0);s.node_epistemic_request_gate[row]=np.float32(0);s.node_epistemic_query_port[row,7]=np.int16(0);s.node_epistemic_query_gate[row,7]=np.float32(1);s.node_epistemic_request_gate[row,7]=np.float32(1)
 s.edge_expressed[row]=False;s.edge_source[row]=np.int32(-1);s.edge_target[row]=np.int32(-1);s.edge_forward_gate[row]=np.float32(0);s.edge_learned_forward_gate_delta[row]=np.float32(0);s.edge_delay[row]=np.uint16(0);s.edge_bandwidth[row]=np.float32(0);s.edge_phase_mask[row]=np.uint8(0)
 for e in range(7):s.edge_expressed[row,e]=True;s.edge_source[row,e]=np.int32(e);s.edge_target[row,e]=np.int32(e+1);s.edge_forward_gate[row,e]=np.float32(1);s.edge_delay[row,e]=np.uint16(1);s.edge_bandwidth[row,e]=np.float32(8);s.edge_phase_mask[row,e]=ACTIVATION_PHASE_MASK

def execute_seed(seed:int,output_root:Path,*,controlled_fixture:bool=False)->dict[str,Any]:
 p=f1.Parameters();phase=0;source=None;birth_phase=0;source_lost=False;search=[];focus=[];pending=[];active_sim=None;latest_trace=None;project_calls=0;transition_calls=0
 orig_cfg=f1._formal_cfg;orig_step=f1.Simulation.step;orig_activate=SubjectVMRuntime.activate;orig_project=SubjectVMRuntime.project_epistemic_query;orig_transition=activation_module.prepare_epistemic_readback_transition
 def activate(self:SubjectVMRuntime,**kw):
  nonlocal latest_trace
  rows=np.asarray(kw['rows'],dtype=np.int32);pair=source;focus_row=None if pair is None or active_sim is None else _row_for_pair(active_sim,pair)
  if focus_row is not None and int(focus_row) in rows.tolist():
   current=kw.get('contribution_trace_rows');extra=np.asarray([focus_row],dtype=np.int32);kw['contribution_trace_rows']=extra if current is None else np.union1d(np.asarray(current,dtype=np.int32),extra).astype(np.int32)
  result=orig_activate(self,**kw);latest_trace=None
  if focus_row is not None and result.contribution_trace is not None:
   for r,rec in zip(result.contribution_trace.rows.tolist(),result.contribution_trace.records,strict=True):
    if int(r)==focus_row:latest_trace={'tick':int(result.contribution_trace.tick),'record':rec,'internal_microstep':bool(kw.get('internal_microstep',False)),'cognition_ordinal':int(kw.get('cognition_ordinal',1))};break
  return result
 def project(self,rows):
  nonlocal project_calls
  project_calls+=1;batch=orig_project(self,rows);ctx=None
  if source is not None and active_sim is not None:
   follow=phase-birth_phase+1
   if 1<=follow<=FOLLOWUP_WORLD_STEPS:
    pos=[i for i,r in enumerate(np.asarray(batch.rows,dtype=np.int32).tolist()) if _pair(active_sim,int(r))==source]
    if len(pos)==1:
     i=pos[0];row=int(batch.rows[i]);ctx={'followup_world_step':follow,'activation_trace_meta':latest_trace,'path':_path_snapshot(self,row,None if latest_trace is None else latest_trace['record'],batch,i)}
  pending.append((batch,ctx));return batch
 def transition(simulation,**kw):
  nonlocal transition_calls
  transition_calls+=1;before=len(pending);tr=orig_transition(simulation,**kw)
  if len(pending)!=before+1:raise RuntimeError('projection/transition observer mismatch')
  batch,ctx=pending.pop(before)
  if ctx is not None:
   pos=[i for i,r in enumerate(np.asarray(batch.rows,dtype=np.int32).tolist()) if _pair(simulation,int(r))==source]
   if len(pos)!=1:raise RuntimeError('focus source projection identity drift')
   i=pos[0];ctx.update({'observation_index':len(focus)+1,'projection_paid':bool(tr.projection_paid[i]),'eligible_copy_count':int(tr.eligible_copy_counts[i]),'search_paid':bool(tr.search_paid[i]),'selected':False if tr.selection is None else bool(tr.selection.selected[i]),'read_ingress_paid':bool(tr.read_ingress_paid[i]),'exposed':bool(tr.exposed[i])});focus.append(ctx)
  return tr
 def step(sim,*a,**kw):
  nonlocal phase,source,birth_phase,source_lost,active_sim
  before_pairs=_alive_pairs(sim);before_total=int(sim.total_births);before_acc=_accounting(sim);active_sim=sim
  try:out=orig_step(sim,*a,**kw)
  finally:active_sim=None
  phase+=1;after_total=int(sim.total_births);after_acc=_accounting(sim);newborn=[int(r) for r in np.flatnonzero(sim.entities.alive).tolist() if _pair(sim,int(r)) not in before_pairs]
  if source is None and phase<=SEARCH_PHASE_STEPS:
   if after_total-before_total!=len(newborn):raise RuntimeError('birth/newborn stable-pair mismatch')
   d=_delta(before_acc,after_acc)
   if d['inherited_births']!=len(newborn):raise RuntimeError('readback inherited-birth mismatch')
   s=sim.subject_vm.storage;q=req=j=0
   for r in newborn:
    qq=bool(np.any(s.node_expressed[r]&(s.node_epistemic_query_port[r]>=0)));rr=bool(np.any(s.node_expressed[r]&(s.node_epistemic_request_gate[r]!=0)));q+=qq;req+=rr;j+=qq and rr
   search.append({'phase_step':phase,'ordinary_births':len(newborn),'readback_accounting_delta':d,'query_bearing_newborns':int(q),'request_bearing_newborns':int(req),'joint_newborns':int(j)})
   candidates=[r for r in newborn if _joint(sim,r)]
   if controlled_fixture and newborn:
    r=min(newborn,key=lambda x:_pair(sim,x)[0]);_install_controlled_chain(sim,r);candidates=[r]
   if candidates:
    r=min(candidates,key=lambda x:_pair(sim,x)[0]);source=_pair(sim,r);birth_phase=phase
  if source is not None:
   alive=_row_for_pair(sim,source) is not None;end=min(birth_phase+FOLLOWUP_WORLD_STEPS,TOTAL_PHASE_HORIZON)
   if not alive and phase>birth_phase:source_lost=True;raise FollowupComplete
   if phase==end:raise FollowupComplete
  return out
 f1._formal_cfg=composed_cfg;f1.Simulation.step=step;SubjectVMRuntime.activate=activate;SubjectVMRuntime.project_epistemic_query=project;activation_module.prepare_epistemic_readback_transition=transition
 full=False
 try:
  try:f1._run_arm(seed=int(seed),arm=ARM,output_root=Path(output_root),p=p);full=True
  except FollowupComplete:pass
 finally:
  f1._formal_cfg=orig_cfg;f1.Simulation.step=orig_step;SubjectVMRuntime.activate=orig_activate;SubjectVMRuntime.project_epistemic_query=orig_project;activation_module.prepare_epistemic_readback_transition=orig_transition
 if pending:raise RuntimeError('unmatched projection batches')
 births=sum(x['ordinary_births'] for x in search);acc={k:sum(x['readback_accounting_delta'][k] for x in search) for k in _accounting_keys()}
 functional=None if source is None else functional_censor(source_phase=birth_phase,source_alive=not source_lost)
 if source is None:
  functional={'source_phase':0,'source_incidence_positive':False,'requested_followup_end':0,'observed_followup_end':TOTAL_PHASE_HORIZON,'functional_complete':False,'functional_right_censored':False,'functional_right_censor_reason':None}
 else:
  expected=min(FOLLOWUP_WORLD_STEPS,TOTAL_PHASE_HORIZON-birth_phase)*2
  if source_lost:
   functional=functional_censor(source_phase=birth_phase,source_alive=False)
  elif len(focus)!=expected:
   raise RuntimeError(f'functional observation count drift: expected {expected}, got {len(focus)}')
 return {'seed':int(seed),'phase_step_calls':phase,'full_horizon_complete':full,'source_available':source is not None,'source_pair':None if source is None else list(source),'source_birth_phase_step':birth_phase,'source_search_records':search,'ordinary_birth_opportunities':births,'readback_birth_accounting':acc,'query_bearing_newborn_count':sum(x['query_bearing_newborns'] for x in search),'request_bearing_newborn_count':sum(x['request_bearing_newborns'] for x in search),'joint_newborn_count':sum(x['joint_newborns'] for x in search),'functional_censor':functional,'focus_records':focus,'runtime_request_any':any(x['path']['threshold_requested'] and x['path']['quantized_query_nonzero'] and x['projection_paid'] for x in focus),'project_wrapper_calls':project_calls,'transition_wrapper_calls':transition_calls,'controlled_fixture':bool(controlled_fixture),'source_selection_uses_future_request':False,'source_selection_uses_future_hit':False,'source_selection_uses_fitness_or_action_success':False}

def _accounting_keys():return ('inherited_births','mutated_births','port_mutations','query_gate_mutations','request_gate_mutations')
