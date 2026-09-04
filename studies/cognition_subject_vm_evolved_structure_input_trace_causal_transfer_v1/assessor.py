from __future__ import annotations
import json,os,tempfile,hashlib
from pathlib import Path
import numpy as np
import contract
from se.subject_vm.activation import execute_activation
from se.subject_vm.ports import subject_vm_input_port_names

def atomic_json(path:Path,data:dict):
 fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.partial',dir=path.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def batch_trajectory(arrays:dict[str,np.ndarray],slot:int|None)->np.ndarray:
 rt=contract.REPLAY.restore(arrays);s=rt.storage;assert s is not None;n=int(s.owner_entity_id.size);names=subject_vm_input_port_names(s.cfg.activation);trace=[]
 for tick in range(8):
  inp=np.zeros((n,len(names)),np.float32)
  if tick==0 and slot is not None:inp[:,contract.REPLAY._input_port(slot)]=1.0
  res=execute_activation(s,rows=np.arange(n,dtype=np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False)
  if res.thought_tokens is None:raise RuntimeError('missing thought tokens')
  trace.append(np.asarray(res.thought_tokens.tokens[:,[1,2,3,4]],np.float32))
 return np.stack(trace,axis=1)
def source_matrices(arrays:dict[str,np.ndarray])->np.ndarray:
 control=batch_trajectory(arrays,None);m=np.zeros((24,4,4),np.float32)
 for i,slot in enumerate((1,2,3,4)):
  treated=batch_trajectory(arrays,slot);m[:,i,:]=np.max(np.abs(treated-control),axis=1)
 return m
def main():
 target=contract.STUDY/'target.json';contract.verify_target(target=target);root=contract.RESULT_ROOT;ap=root/'assessment.json'
 if ap.exists():raise RuntimeError('assessment already exists')
 raw=json.loads((root/'raw.json').read_text());target_id=json.loads(target.read_text())['canonical_sha256']
 if raw['target_identity']!=target_id or raw['total_fixed_births']!=contract.TOTAL_BIRTHS or not raw['all_sources_executed']:raise RuntimeError('raw identity/completeness drift')
 source_rows=[];all_digest=hashlib.sha256();source_support=0;endpoint_support=0;diag_entries=0;offdiag_entries=0
 for src in raw['sources']:
  p=root/src['snapshot_file'];blob=p.read_bytes()
  if hashlib.sha256(blob).hexdigest()!=src['snapshot_sha256']:raise RuntimeError('snapshot sha drift')
  arrays=contract.REPLAY.load_npz_bytes(blob);m=source_matrices(arrays);all_digest.update(m.tobytes());diag=np.diagonal(m,axis1=1,axis2=2);diag_nonzero=diag!=0.0;off=m.copy();off[:,np.arange(4),np.arange(4)]=0.0;ep=np.any(diag_nonzero,axis=1);ss=bool(np.any(ep));source_support+=int(ss);endpoint_support+=int(np.count_nonzero(ep));diag_entries+=int(np.count_nonzero(diag_nonzero));offdiag_entries+=int(np.count_nonzero(off));source_rows.append({'source_seed':src['source_seed'],'source_support':ss,'endpoint_support_count':int(np.count_nonzero(ep)),'diagonal_nonzero_entries':int(np.count_nonzero(diag_nonzero)),'off_diagonal_nonzero_entries':int(np.count_nonzero(off)),'max_diagonal_effect':float(np.max(diag)),'max_off_diagonal_effect':float(np.max(off)),'matrix_sha256':hashlib.sha256(m.tobytes()).hexdigest(),'matrices':m.tolist()})
 cls='FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_OBSERVED_IN_FIXED_REALISTIC_BUDGET' if source_support else 'FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_NOT_OBSERVED_IN_FIXED_REALISTIC_BUDGET'
 unsigned={'schema':contract.ASSESSMENT_SCHEMA,'study_id':contract.STUDY_ID,'target_identity':target_id,'raw_identity':raw['canonical_sha256'],'classification':cls,'primary':{'source_support_count':source_support,'source_count':contract.SOURCE_COUNT,'endpoint_support_count':endpoint_support,'endpoint_count':contract.ENDPOINT_COUNT,'minimum_positive_required':0},'secondary':{'diagonal_nonzero_entries':diag_entries,'off_diagonal_nonzero_entries':offdiag_entries,'matrix_digest':all_digest.hexdigest(),'sources':source_rows},'simulation_runs':0,'simulation_step_calls':0,'selection_qualification':False,'V7_authorized':False,'claim_boundary':'Fresh neutral evolved-structure functional potential from zero dynamic state only; not natural use, MOVE_SOCIAL/contact/fitness benefit, Selection or V7.'};assessment={**unsigned,'canonical_sha256':contract.canonical_sha256(unsigned)};atomic_json(ap,assessment)
if __name__=='__main__':main()
