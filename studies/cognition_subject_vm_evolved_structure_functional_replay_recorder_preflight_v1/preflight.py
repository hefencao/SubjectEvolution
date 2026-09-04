from __future__ import annotations
import hashlib,io,json,tempfile,zipfile
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config
from se.subject_vm import SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,SubjectVMRuntime,validate_subject_vm_config
from se.subject_vm.activation import ACTIVATION_PHASE_MASK,OP_LINEAR,execute_activation
from se.subject_vm.ports import subject_vm_input_port_names

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
SCHEMA='se-cognition-subject-vm-evolved-structure-functional-replay-recorder-preflight-v1'
ROWS=24
SLOTS=(1,2,3,4)
TRACE_PORTS=(1,2,3,4)
HORIZON=8

def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha256_bytes(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def file_sha256(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()

def _cfg():
 base=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='ecological')
 cfg=replace(base,topology_evolution=replace(base.topology_evolution,node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,node_input_disable_probability=0.0,node_input_presence_probability=0.65))
 validate_subject_vm_config(cfg);return cfg

def _input_port(slot:int)->int:
 names=subject_vm_input_port_names(_cfg().activation);name=f'entity-reference-{slot}-observed-current'
 return int(names.index(name))

def _fixture()->SubjectVMRuntime:
 cfg=_cfg();rows=np.arange(ROWS,dtype=np.int32)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=ROWS,active_rows=rows,entity_ids=np.arange(5711001,5711001+ROWS,dtype=np.uint64),subject_ids=np.arange(5712001,5712001+ROWS,dtype=np.uint64))
 s=rt.storage;assert s is not None
 for row in rows.tolist():
  s.node_expressed[row,:]=False;s.node_expressed[row,:8]=True
  s.node_operator_id[row,:8]=OP_LINEAR;s.node_activation_period[row,:8]=1;s.node_activation_phase[row,:8]=0
  s.node_input_port[row,:]=-1;s.node_input_gate[row,:]=0.0;s.node_trace_port[row,:]=-1;s.node_trace_gate[row,:]=0.0
  s.node_output_port[row,:]=-1;s.node_output_gate[row,:]=0.0
  for node in range(8): s.node_output_port[row,node]=np.int16(node);s.node_output_gate[row,node]=np.float32(1.0)
  s.edge_expressed[row,:]=False;s.edge_expressed[row,:8]=True
  for edge in range(8):
   s.edge_source[row,edge]=np.int32(edge);s.edge_target[row,edge]=np.int32((edge+1)%8);s.edge_delay[row,edge]=np.uint16(1);s.edge_forward_gate[row,edge]=np.float32(0.5);s.edge_bandwidth[row,edge]=np.float32(2.0);s.edge_phase_mask[row,edge]=np.uint8(ACTIVATION_PHASE_MASK)
 # Known assay fixtures.
 s.node_input_port[0,0]=np.int16(_input_port(1));s.node_input_gate[0,0]=1.0;s.node_trace_port[0,0]=1;s.node_trace_gate[0,0]=1.0
 s.node_input_port[1,0]=np.int16(_input_port(1));s.node_input_gate[1,0]=1.0;s.node_trace_port[1,1]=1;s.node_trace_gate[1,1]=1.0;s.node_activation_phase[1,0]=0;s.node_activation_phase[1,1]=1;s.edge_delay[1,0]=0
 s.node_input_port[2,0]=np.int16(_input_port(1));s.node_input_gate[2,0]=1.0;s.node_trace_port[2,1]=1;s.node_trace_gate[2,1]=1.0
 s.node_input_port[3,0]=np.int16(_input_port(2));s.node_input_gate[3,0]=1.0;s.node_trace_port[3,1]=2;s.node_trace_gate[3,1]=1.0;s.node_activation_phase[3,0]=0;s.node_activation_phase[3,1]=1;s.edge_delay[3,0]=0
 s.validate_internal();return rt

def snapshot_arrays(rt:SubjectVMRuntime)->dict[str,np.ndarray]:
 s=rt.storage;assert s is not None
 out={name:np.asarray(getattr(s,name)).copy() for name in s.structural_array_names()}
 out['__owner_entity_id']=s.owner_entity_id.copy();out['__owner_subject_id']=s.owner_subject_id.copy();return out

def deterministic_npz_bytes(arrays:dict[str,np.ndarray])->bytes:
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for name in sorted(arrays):
   a=np.asarray(arrays[name]);buf=io.BytesIO();np.lib.format.write_array(buf,a,allow_pickle=False)
   info=zipfile.ZipInfo(filename=f'{name}.npy',date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=0o600<<16
   z.writestr(info,buf.getvalue(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return out.getvalue()

def load_npz_bytes(blob:bytes)->dict[str,np.ndarray]:
 with np.load(io.BytesIO(blob),allow_pickle=False) as z:return {k:np.asarray(z[k]).copy() for k in z.files}

def restore(arrays:dict[str,np.ndarray])->SubjectVMRuntime:
 entity=np.asarray(arrays['__owner_entity_id'],dtype=np.uint64);subject=np.asarray(arrays['__owner_subject_id'],dtype=np.uint64);n=int(entity.size)
 rt=SubjectVMRuntime.initialize(_cfg(),entity_capacity=n,active_rows=np.arange(n,dtype=np.int32),entity_ids=entity,subject_ids=subject)
 s=rt.storage;assert s is not None
 expected=set(s.structural_array_names());actual=set(arrays)-{'__owner_entity_id','__owner_subject_id'}
 if actual!=expected:raise RuntimeError('structural snapshot surface drift')
 for name in s.structural_array_names():getattr(s,name)[:]=np.asarray(arrays[name],dtype=getattr(s,name).dtype)
 s.validate_internal();return rt

def _single_endpoint(arrays:dict[str,np.ndarray],index:int)->dict[str,np.ndarray]:
 return {k:(np.asarray(v)[index:index+1].copy()) for k,v in arrays.items()}

def _trajectory(arrays:dict[str,np.ndarray],index:int,slot:int|None)->np.ndarray:
 rt=restore(_single_endpoint(arrays,index));s=rt.storage;assert s is not None
 names=subject_vm_input_port_names(s.cfg.activation);trace=[]
 for tick in range(HORIZON):
  inp=np.zeros((1,len(names)),dtype=np.float32)
  if tick==0 and slot is not None:inp[0,_input_port(slot)]=1.0
  res=execute_activation(s,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False)
  if res.thought_tokens is None:raise RuntimeError('missing thought tokens')
  trace.append(np.asarray(res.thought_tokens.tokens[0,list(TRACE_PORTS)],dtype=np.float32))
 return np.stack(trace)

def causal_matrix(arrays:dict[str,np.ndarray],index:int)->np.ndarray:
 control=_trajectory(arrays,index,None);m=np.zeros((4,4),dtype=np.float32)
 for i,slot in enumerate(SLOTS):
  treated=_trajectory(arrays,index,slot);m[i]=np.max(np.abs(treated-control),axis=0)
 return m

def _matrix_digest(mats:list[np.ndarray])->str:
 h=hashlib.sha256()
 for m in mats:h.update(np.asarray(m,dtype=np.float32).tobytes())
 return h.hexdigest()

def build_preflight()->dict[str,Any]:
 original=_fixture();arrays=snapshot_arrays(original);blob1=deterministic_npz_bytes(arrays);blob2=deterministic_npz_bytes(arrays)
 if blob1!=blob2:raise RuntimeError('snapshot bytes are not deterministic')
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'source.npz';p.write_bytes(blob1);decoded=load_npz_bytes(p.read_bytes())
 if set(decoded)!=set(arrays):raise RuntimeError('npz field set drift')
 for k in arrays:
  if not np.array_equal(arrays[k],decoded[k]):raise RuntimeError(f'npz roundtrip drift: {k}')
 restored=restore(decoded);rs=restored.storage;os=original.storage;assert rs is not None and os is not None
 structural_exact=all(np.array_equal(getattr(os,n),getattr(rs,n)) for n in os.structural_array_names())
 owner_exact=np.array_equal(os.owner_entity_id,rs.owner_entity_id) and np.array_equal(os.owner_subject_id,rs.owner_subject_id)
 dynamic_zero=bool(np.all(rs.node_state==0.0) and np.all(rs.node_learned_bias_delta==0.0) and np.all(rs.edge_learned_forward_gate_delta==0.0))
 pre=[causal_matrix(arrays,i) for i in range(ROWS)];post=[causal_matrix(decoded,i) for i in range(ROWS)]
 replay_exact=all(np.array_equal(a,b) for a,b in zip(pre,post,strict=True))
 expected={0:(0,0),1:(0,0),2:(0,0),3:(1,1)}
 fixture_ok=True
 for row,(i,j) in expected.items():
  fixture_ok &= float(post[row][i,j])>0.0
 for row in range(4,ROWS):fixture_ok &= bool(np.all(post[row]==0.0))
 if not (structural_exact and owner_exact and dynamic_zero and replay_exact and fixture_ok):raise RuntimeError('snapshot/replay contract failed')
 manifest={k:{'shape':list(np.asarray(v).shape),'dtype':str(np.asarray(v).dtype)} for k,v in sorted(arrays.items())}
 body={'schema':SCHEMA,'evidence_class':'MECHANICAL_ENDPOINT_SNAPSHOT_FUNCTIONAL_REPLAY_PREFLIGHT','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'mechanical_endpoint_count':ROWS,'snapshot':{'format':'deterministic-compressed-npz-v1','byte_length':len(blob1),'sha256':sha256_bytes(blob1),'byte_exact_repeat':True,'field_count':len(arrays),'structural_array_count':len(os.structural_array_names()),'manifest':manifest,'roundtrip_all_fields_exact':True,'owner_identity_exact':owner_exact,'restored_dynamic_state_zero':dynamic_zero},'functional_replay':{'horizon_ticks':HORIZON,'matrix_shape':[4,4],'all_24_pre_post_roundtrip_matrices_exact':replay_exact,'matrix_digest':_matrix_digest(post),'known_fixture_rows':{'same_node':0,'cross_node_zero_delay':1,'cross_node_delay_one':2,'slot_permuted':3},'known_fixtures_pass':fixture_ok,'neutral_rows_zero_matrix':True},'source_identity':{rel:file_sha256(PROJECT/rel) for rel in ('src/se/subject_vm/storage.py','src/se/subject_vm/activation.py','docs/迭代/v0.570_generic_subject_vm_evolved_structure_causal_transfer_audit_design_source-first审查.md')},'classification':'ENDPOINT_STRUCTURAL_SNAPSHOT_ROUNDTRIP_AND_FUNCTIONAL_REPLAY_RECORDER_MECHANICALLY_QUALIFIED_FRESH_PREREGISTRATION_NEXT','fresh_execution_authorized':False,'selection_qualification':False,'V7_authorized':False,'next_p0':'PREREGISTER_GENERIC_SUBJECT_VM_EVOLVED_STRUCTURE_INPUT_TO_TRACE_CAUSAL_TRANSFER_AUDIT'}
 body['canonical_sha256']=canonical_sha256(body);return body

def main():
 v=build_preflight();(STUDY/'preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'snapshot_bytes':v['snapshot']['byte_length'],'classification':v['classification']}))
if __name__=='__main__':main()
