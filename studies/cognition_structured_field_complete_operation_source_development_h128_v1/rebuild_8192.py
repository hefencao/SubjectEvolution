from concurrent.futures import ProcessPoolExecutor
import numpy as np, json, time
from se.subject_vm import SubjectVMRuntime
from studies.cognition_structured_field_donor_reacquisition_review_v1.review import _field_enabled_founder_config
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p
from studies.cognition_structured_field_lifecycle_initialization_review_v1 import review as l
GLOBAL=p.LINEAGES; GEN=8192; SHARD=16; WORKERS=16

def worker(ords):
 _,cfg=_field_enabled_founder_config(); ords=np.asarray(ords,dtype=np.int64); n=len(ords); a=np.arange(n,dtype=np.int32); b=np.arange(n,2*n,dtype=np.int32); e=np.zeros(2*n,dtype=np.uint64); s=np.zeros(2*n,dtype=np.uint64); e[a]=np.uint64(p.ENTITY_BASE)+ords.astype(np.uint64); s[a]=np.uint64(p.SUBJECT_BASE)+ords.astype(np.uint64); rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=a,entity_ids=e,subject_ids=s,run_seed=p.RUN_SEED); st=rt.storage; assert st is not None; cur,dst=a,b
 for g in range(1,GEN+1):
  e[dst]=np.uint64(p.ENTITY_BASE+(g+1)*GLOBAL)+ords.astype(np.uint64); s[dst]=np.uint64(p.SUBJECT_BASE+(g+1)*GLOBAL)+ords.astype(np.uint64); rt.inherit_births(cur,dst,e,s); cur,dst=dst,cur
 m=p._source_metrics(st,cur,l.TICK0_DESCRIPTORS); coeff=np.asarray(st.node_structured_operation_field_readout_coeff[cur],dtype=np.float64); expr=np.asarray(st.node_expressed[cur],dtype=bool); scalar=np.any(expr&(np.abs(coeff[:,:,11])>p.EPS),axis=1); E=np.zeros(n,bool);F=np.zeros(n,bool);E[np.asarray(m['E_qualified_ordinals'],dtype=np.int32)]=1;F[np.asarray(m['F_qualified_ordinals'],dtype=np.int32)]=1; local=np.any(expr&(np.abs(coeff[:,:,11])>p.EPS)&((np.asarray(st.node_plasticity_flags[cur])&1)!=0)&(np.abs(np.asarray(st.node_eligibility_gate[cur],dtype=np.float64))>p.EPS),axis=1); arrays={name:np.asarray(getattr(st,name)[cur]).copy() for name in st.structural_array_names()}; return ords.astype(np.int32),E,F,scalar,local,arrays

def main():
 t=time.perf_counter(); specs=[list(range(i,i+SHARD)) for i in range(0,GLOBAL,SHARD)]
 with ProcessPoolExecutor(max_workers=WORKERS) as ex: parts=list(ex.map(worker,specs))
 parts.sort(key=lambda x:int(x[0][0])); ords=np.concatenate([x[0] for x in parts]); assert np.array_equal(ords,np.arange(GLOBAL,dtype=np.int32)); E=np.concatenate([x[1] for x in parts]);F=np.concatenate([x[2] for x in parts]);S=np.concatenate([x[3] for x in parts]);L=np.concatenate([x[4] for x in parts]); joint=E&F&S; names=tuple(parts[0][5]); bundle={f'g8192__{name}':np.concatenate([x[5][name] for x in parts],axis=0) for name in names}; np.savez_compressed('/tmp/v0987_joint8192.npz',**bundle); out={'generation':GEN,'E':int(E.sum()),'F_tick0':int(F.sum()),'scalar':int(S.sum()),'joint':int(joint.sum()),'joint_ordinals':np.flatnonzero(joint).astype(int).tolist(),'joint_local':int(np.count_nonzero(joint&L)),'elapsed_s':time.perf_counter()-t}; open('/tmp/v0987_joint8192.json','w').write(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
if __name__=='__main__':main()
