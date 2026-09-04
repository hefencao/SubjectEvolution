from __future__ import annotations
import hashlib,json
from dataclasses import replace
from pathlib import Path
from typing import Any,Callable
import numpy as np
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config
from se.subject_vm import SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,SubjectVMRuntime,validate_subject_vm_config
from se.subject_vm.activation import ACTIVATION_PHASE_MASK,OP_LINEAR,execute_activation
from se.subject_vm.ports import subject_vm_input_port_names

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
SCHEMA='se-cognition-subject-vm-trace-basis-invariant-input-transfer-assay-preflight-v1'; H=8; SLOTS=(1,2,3,4)
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def cfg():
 b=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='ecological'); c=replace(b,topology_evolution=replace(b.topology_evolution,node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,node_input_disable_probability=0.0,node_input_presence_probability=0.65));validate_subject_vm_config(c);return c
def input_port(slot:int)->int:
 return subject_vm_input_port_names(cfg().activation).index(f'entity-reference-{slot}-observed-current')
def base_rt(entity:int)->SubjectVMRuntime:
 c=cfg();rt=SubjectVMRuntime.initialize(c,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=np.asarray([entity],np.uint64),subject_ids=np.asarray([entity+1000],np.uint64));s=rt.storage;assert s is not None;s.node_expressed[0,:]=False;s.edge_expressed[0,:]=False;s.node_input_port[0,:]=-1;s.node_input_gate[0,:]=0;s.node_trace_port[0,:]=-1;s.node_trace_gate[0,:]=0;s.node_output_port[0,:]=-1;s.node_output_gate[0,:]=0;s.node_state[0,:]=0
 return rt
def setup_same_node()->SubjectVMRuntime:
 rt=base_rt(5831001);s=rt.storage;assert s is not None;s.node_expressed[0,0]=True;s.node_operator_id[0,0]=OP_LINEAR;s.node_activation_period[0,0]=1;s.node_activation_phase[0,0]=0;s.node_input_port[0,0]=input_port(1);s.node_input_gate[0,0]=1;s.node_trace_port[0,0]=7;s.node_trace_gate[0,0]=1;s.validate_internal();return rt
def setup_rank2()->SubjectVMRuntime:
 rt=base_rt(5831002);s=rt.storage;assert s is not None
 for n,(slot,tp) in enumerate(((1,7),(2,13))):s.node_expressed[0,n]=True;s.node_operator_id[0,n]=OP_LINEAR;s.node_activation_period[0,n]=1;s.node_activation_phase[0,n]=0;s.node_input_port[0,n]=input_port(slot);s.node_input_gate[0,n]=1;s.node_trace_port[0,n]=tp;s.node_trace_gate[0,n]=1
 s.validate_internal();return rt
def setup_cross(delay:int)->SubjectVMRuntime:
 rt=base_rt(5831010+delay);s=rt.storage;assert s is not None
 for n in (0,1):s.node_expressed[0,n]=True;s.node_operator_id[0,n]=OP_LINEAR;s.node_activation_period[0,n]=1;s.node_activation_phase[0,n]=0
 s.node_input_port[0,0]=input_port(1);s.node_input_gate[0,0]=1;s.node_trace_port[0,1]=11;s.node_trace_gate[0,1]=1
 s.edge_expressed[0,0]=True;s.edge_source[0,0]=0;s.edge_target[0,0]=1;s.edge_delay[0,0]=delay;s.edge_forward_gate[0,0]=1;s.edge_bandwidth[0,0]=2;s.edge_phase_mask[0,0]=ACTIVATION_PHASE_MASK
 if delay==0:s.node_activation_phase[0,0]=0;s.node_activation_phase[0,1]=1
 s.validate_internal();return rt
def clone_structural(rt:SubjectVMRuntime)->SubjectVMRuntime:
 s=rt.storage;assert s is not None;c=SubjectVMRuntime.initialize(s.cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=s.owner_entity_id.copy(),subject_ids=s.owner_subject_id.copy());cs=c.storage;assert cs is not None
 for n in s.structural_array_names():getattr(cs,n)[:]=getattr(s,n)
 return c
def trajectory(factory:Callable[[],SubjectVMRuntime],slot:int|None)->np.ndarray:
 rt=factory();s=rt.storage;assert s is not None;names=subject_vm_input_port_names(s.cfg.activation);out=[]
 for tick in range(H):
  x=np.zeros((1,len(names)),np.float32)
  if tick==0 and slot is not None:x[0,input_port(slot)]=1
  res=execute_activation(s,rows=np.asarray([0],np.int32),input_values=x,tick=tick,output_width=8,enable_learning_writes=False);assert res.thought_tokens is not None;out.append(np.asarray(res.thought_tokens.tokens[0],np.float64))
 return np.stack(out)
def causal_trajectory_matrix(factory:Callable[[],SubjectVMRuntime])->np.ndarray:
 c=trajectory(factory,None);rows=[]
 for slot in SLOTS:rows.append((trajectory(factory,slot)-c).reshape(-1))
 return np.stack(rows)
def rank(m:np.ndarray)->int:return int(np.linalg.matrix_rank(m,tol=1e-10))
def output_basis_transform(m:np.ndarray,b:np.ndarray)->np.ndarray:
 x=m.reshape(4,H,24);return np.einsum('iht,ut->ihu',x,b).reshape(4,H*24)
def build_preflight()->dict[str,Any]:
 zero=lambda:base_rt(5831000);same=causal_trajectory_matrix(setup_same_node);r2=causal_trajectory_matrix(setup_rank2);d0=causal_trajectory_matrix(lambda:setup_cross(0));d1=causal_trajectory_matrix(lambda:setup_cross(1));z=causal_trajectory_matrix(zero)
 ranks={'zero':rank(z),'same_node':rank(same),'rank2':rank(r2),'cross_delay0':rank(d0),'cross_delay1':rank(d1)}
 if ranks!={'zero':0,'same_node':1,'rank2':2,'cross_delay0':1,'cross_delay1':1}:raise RuntimeError(ranks)
 # wrong-input rows in same-node fixture: only slot1 may be nonzero.
 if not np.any(same[0]) or np.any(same[1:]):raise RuntimeError('wrong-input control drift')
 # trace-coordinate permutation
 perm=np.roll(np.eye(24),3,axis=0);upper=np.eye(24);upper[0,7]=0.5;upper[3,13]=-0.25
 if abs(np.linalg.det(upper))<1e-12:raise RuntimeError('basis not invertible')
 invariance={}
 for name,m in [('same_node',same),('rank2',r2),('cross_delay0',d0),('cross_delay1',d1)]:
  base=rank(m);rp=rank(output_basis_transform(m,perm));ru=rank(output_basis_transform(m,upper));ri=rank(m[[2,0,3,1]])
  invariance[name]={'base_rank':base,'trace_permutation_rank':rp,'invertible_basis_rank':ru,'input_slot_permutation_rank':ri,'all_exact':base==rp==ru==ri}
 if not all(v['all_exact'] for v in invariance.values()):raise RuntimeError('rank invariance failed')
 body={'schema':SCHEMA,'evidence_class':'MECHANICAL_TRACE_BASIS_INVARIANT_CAUSAL_TRANSFER_ASSAY_PREFLIGHT','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'trace_token_width':24,'horizon_ticks':H,'input_slot_count':4,'causal_carrier_shape':[4,H*24],'estimand':{'primary_support':'rank(causal_trajectory_matrix)>=1','discriminable_dimension':'matrix_rank','literal_output_coordinate_matching_required':False,'full_trace_surface_observed':True},'fixture_ranks':ranks,'wrong_input_exact_zero':True,'invariance':invariance,'basis_transform_contract':'same invertible 24x24 transform applied independently at every tick','classification':'TRACE_BASIS_INVARIANT_CAUSAL_TRAJECTORY_SUPPORT_AND_RANK_ASSAY_MECHANICALLY_QUALIFIED_FRESH_DESIGN_REVIEW_NEXT','fresh_execution_authorized':False,'selection_qualification':False,'V7_authorized':False,'next_p0':'REVIEW_GENERIC_SUBJECT_VM_TRACE_BASIS_INVARIANT_TRANSFER_FRESH_AUDIT_DESIGN_SOURCE_FIRST','source_identity':{p:file_sha256(PROJECT/p) for p in ('src/se/subject_vm/config.py','src/se/subject_vm/activation.py','src/se/subject_vm/trace.py','docs/迭代/v0.582_generic_subject_vm_trace_basis_invariant_transfer_attribution_source-first审查.md')}};body['canonical_sha256']=canonical_sha256(body);return body
def main():
 v=build_preflight();(STUDY/'preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'fixture_ranks':v['fixture_ranks'],'classification':v['classification']}))
if __name__=='__main__':main()
