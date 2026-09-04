from __future__ import annotations
import hashlib,json,os,tempfile
from pathlib import Path
import numpy as np
import contract
from se.subject_vm.activation import execute_activation
from se.subject_vm.ports import subject_vm_input_port_names

def atomic(path,data):
 fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.partial',dir=path.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def trajectory(arrays,slot):
 rt=contract.PIPE.restore(arrays);s=rt.storage;assert s is not None;n=len(s.owner_entity_id);names=subject_vm_input_port_names(s.cfg.activation);out=[]
 for tick in range(8):
  x=np.zeros((n,len(names)),np.float32)
  if tick==0 and slot is not None:x[:,contract.PIPE.input_port(slot)]=1.0
  res=execute_activation(s,rows=np.arange(n,dtype=np.int32),input_values=x,tick=tick,output_width=8,enable_learning_writes=False)
  if res.thought_tokens is None:raise RuntimeError('missing tokens')
  out.append(np.asarray(res.thought_tokens.tokens[:,[1,2,3,4]],np.float32))
 return np.stack(out,axis=1)
def matrices(arrays):
 c=trajectory(arrays,None);m=np.zeros((24,4,4),np.float32)
 for i,slot in enumerate((1,2,3,4)):m[:,i,:]=np.max(np.abs(trajectory(arrays,slot)-c),axis=1)
 return m
def structural_supply(arrays):
 inp=np.asarray(arrays['node_input_port']);tr=np.asarray(arrays['node_trace_port']);ext=[contract.PIPE.input_port(s) for s in (1,2,3,4)];tps=[1,2,3,4];ep_i=ep_t=ep_b=ep_m=0
 for r in range(inp.shape[0]):
  ip=set(int(x) for x in inp[r].tolist() if int(x)>=0);tp=set(int(x) for x in tr[r].tolist() if int(x)>=0);hi=any(x in ip for x in ext);ht=any(x in tp for x in tps);hm=any(ext[i] in ip and tps[i] in tp for i in range(4));ep_i+=hi;ep_t+=ht;ep_b+=hi and ht;ep_m+=hm
 return {'external_current_input_endpoint_count':ep_i,'entity_reference_trace_endpoint_count':ep_t,'both_endpoint_count':ep_b,'matching_coordinate_endpoint_count':ep_m}
def main():
 target=contract.STUDY/'target.json';contract.verify_target(target);root=contract.RESULT_ROOT;ap=root/'assessment.json'
 if ap.exists():raise RuntimeError('assessment exists')
 raw=json.loads((root/'raw.json').read_text());target_id=json.loads(target.read_text())['canonical_sha256']
 if raw['target_identity']!=target_id or raw['total_mutation_births']!=contract.TOTAL_BIRTHS or not raw['all_sources_executed']:raise RuntimeError('raw drift')
 rows=[];digest=hashlib.sha256();ss=eps=diag_n=off_n=0;global_supply={k:0 for k in ('external_current_input_endpoint_count','entity_reference_trace_endpoint_count','both_endpoint_count','matching_coordinate_endpoint_count')};supply_sources={k:0 for k in global_supply};maxd=maxo=0.0
 for src in raw['sources']:
  blob=(root/src['snapshot_file']).read_bytes()
  if hashlib.sha256(blob).hexdigest()!=src['snapshot_sha256']:raise RuntimeError('snapshot sha')
  arr=contract.PIPE.load_npz(blob);m=matrices(arr);digest.update(m.tobytes());di=np.diagonal(m,axis1=1,axis2=2);dn=di!=0;off=m.copy();off[:,np.arange(4),np.arange(4)]=0;ep=np.any(dn,axis=1);support=bool(np.any(ep));sup=structural_supply(arr)
  ss+=support;eps+=int(np.count_nonzero(ep));diag_n+=int(np.count_nonzero(dn));off_n+=int(np.count_nonzero(off));maxd=max(maxd,float(np.max(di)));maxo=max(maxo,float(np.max(off)))
  for k,v in sup.items():global_supply[k]+=v;supply_sources[k]+=int(v>0)
  rows.append({'source_seed':src['source_seed'],'source_support':support,'endpoint_support_count':int(np.count_nonzero(ep)),'diagonal_nonzero_entries':int(np.count_nonzero(dn)),'off_diagonal_nonzero_entries':int(np.count_nonzero(off)),'max_diagonal_effect':float(np.max(di)),'max_off_diagonal_effect':float(np.max(off)),'structural_supply':sup,'matrix_sha256':hashlib.sha256(m.tobytes()).hexdigest(),'matrices':m.tolist()})
 cls='FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_OBSERVED_IN_FULL_STANDING_ECOLOGICAL_FIXED_BUDGET' if ss else 'FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_NOT_OBSERVED_IN_FULL_STANDING_ECOLOGICAL_FIXED_BUDGET'
 unsigned={'schema':contract.ASSESSMENT_SCHEMA,'study_id':contract.STUDY_ID,'target_identity':target_id,'raw_identity':raw['canonical_sha256'],'classification':cls,'primary':{'source_support_count':ss,'source_count':32,'endpoint_support_count':eps,'endpoint_count':768,'minimum_positive_required':0},'secondary':{'diagonal_nonzero_entries':diag_n,'off_diagonal_nonzero_entries':off_n,'max_diagonal_effect':maxd,'max_off_diagonal_effect':maxo,'matrix_digest':digest.hexdigest(),'structural_supply_endpoint_totals':global_supply,'structural_supply_source_support':supply_sources,'sources':rows},'simulation_runs':0,'simulation_step_calls':0,'selection_qualification':False,'V7_authorized':False,'claim_boundary':'Fresh full standing+ecological neutral structural functional potential only. Different-family ecological-only fresh424 is background, not a causal control; no natural use, fitness, Selection or V7.'};a={**unsigned,'canonical_sha256':contract.canonical_sha256(unsigned)};atomic(ap,a)
if __name__=='__main__':main()
