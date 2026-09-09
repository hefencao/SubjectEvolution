from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
import hashlib,json,time
from pathlib import Path
import numpy as np
from se.subject_vm import SubjectVMRuntime
from studies.cognition_structured_field_donor_reacquisition_review_v1.review import _field_enabled_founder_config
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p

GLOBAL_L=p.LINEAGES
CHECKS=(1024,2048,4096)
WORKERS=16
SHARD=16
HERE=Path(__file__).resolve().parent
OUT=HERE/'population_checkpoints.npz'
SUMMARY=HERE/'population_summary.runtime.json'

def worker(ordinals):
    started=time.perf_counter()
    _,cfg=_field_enabled_founder_config()
    ords=np.asarray(ordinals,dtype=np.int64); n=len(ords)
    a=np.arange(n,dtype=np.int32); b=np.arange(n,2*n,dtype=np.int32)
    e=np.zeros(2*n,dtype=np.uint64); s=np.zeros(2*n,dtype=np.uint64)
    e[a]=np.uint64(p.ENTITY_BASE)+ords.astype(np.uint64)
    s[a]=np.uint64(p.SUBJECT_BASE)+ords.astype(np.uint64)
    rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=a,entity_ids=e,subject_ids=s,run_seed=p.RUN_SEED)
    st=rt.storage; assert st is not None
    fdesc=np.asarray(p._build_f_lifecycle_descriptors()['descriptors'],dtype=np.float64)
    cur,dst=a,b
    result={}
    for gen in range(1,max(CHECKS)+1):
        e[dst]=np.uint64(p.ENTITY_BASE+(gen+1)*GLOBAL_L)+ords.astype(np.uint64)
        s[dst]=np.uint64(p.SUBJECT_BASE+(gen+1)*GLOBAL_L)+ords.astype(np.uint64)
        rt.inherit_births(cur,dst,e,s)
        cur,dst=dst,cur
        if gen in CHECKS:
            m=p._source_metrics(st,cur,fdesc)
            coeff=np.asarray(st.node_structured_operation_field_readout_coeff[cur],dtype=np.float64)
            expr=np.asarray(st.node_expressed[cur],dtype=bool)
            scalar_node=expr & (np.abs(coeff[:,:,11])>p.EPS)
            scalar_any=np.any(scalar_node,axis=1)
            scalar_local=np.any(scalar_node & ((st.node_plasticity_flags[cur]&1)!=0) & (np.abs(st.node_eligibility_gate[cur])>p.EPS),axis=1)
            oldE=np.zeros(n,dtype=bool); oldF=np.zeros(n,dtype=bool)
            oldE[np.asarray(m['E_qualified_ordinals'],dtype=np.int32)]=True
            oldF[np.asarray(m['F_qualified_ordinals'],dtype=np.int32)]=True
            arrays={name:np.asarray(getattr(st,name)[cur]).copy() for name in st.structural_array_names()}
            result[str(gen)]={'oldE':oldE,'oldF':oldF,'scalar_any':scalar_any,'scalar_local':scalar_local,'arrays':arrays}
    return {'ordinals':ords.astype(np.int32),'result':result,'elapsed_s':time.perf_counter()-started}

def main():
    started=time.perf_counter()
    specs=[list(range(i,i+SHARD)) for i in range(0,GLOBAL_L,SHARD)]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        parts=list(ex.map(worker,specs))
    parts.sort(key=lambda x:int(x['ordinals'][0]))
    frozen=json.loads((p.OUT).read_text())
    frozen_by_gen={int(x['generation']):x for x in frozen['maturation']['records']}
    bundle={}
    summary={'schema':'v0986-parallel-rebuild-dev-v1','workers':WORKERS,'shards':len(parts),'lineages':GLOBAL_L,'run_seed':p.RUN_SEED,'checkpoints':{},'worker_elapsed_s':[x['elapsed_s'] for x in parts]}
    names=None
    for gen in CHECKS:
        key=str(gen)
        ords=np.concatenate([x['ordinals'] for x in parts])
        assert np.array_equal(ords,np.arange(GLOBAL_L,dtype=np.int32))
        oldE=np.concatenate([x['result'][key]['oldE'] for x in parts]); oldF=np.concatenate([x['result'][key]['oldF'] for x in parts])
        scalar=np.concatenate([x['result'][key]['scalar_any'] for x in parts]); local=np.concatenate([x['result'][key]['scalar_local'] for x in parts])
        expE=frozen_by_gen[gen]['E_qualified_ordinals']; expF=frozen_by_gen[gen]['F_qualified_ordinals']
        gotE=np.flatnonzero(oldE).astype(int).tolist(); gotF=np.flatnonzero(oldF).astype(int).tolist()
        if gotE!=expE or gotF!=expF: raise RuntimeError(f'old qualification parity drift gen{gen}')
        compE=oldE & scalar; compF=oldF & scalar
        summary['checkpoints'][key]={
          'old_E':len(gotE),'old_F':len(gotF),
          'scalar_E':int(np.count_nonzero(compE)),'scalar_F':int(np.count_nonzero(compF)),
          'scalar_local_E':int(np.count_nonzero(oldE&local)),'scalar_local_F':int(np.count_nonzero(oldF&local)),
          'complete_E_ordinals':np.flatnonzero(compE).astype(int).tolist(),
          'complete_F_ordinals':np.flatnonzero(compF).astype(int).tolist(),
          'old_qualification_exact_to_v0972':True,
        }
        names=tuple(parts[0]['result'][key]['arrays'])
        for name in names:
            bundle[f'g{gen}__{name}']=np.concatenate([x['result'][key]['arrays'][name] for x in parts],axis=0)
    # earliest frozen checkpoint with >=8 complete supply. F1024 was previously measured 6.
    E_gen=next(g for g in CHECKS if summary['checkpoints'][str(g)]['scalar_E']>=8)
    F_gen=next(g for g in CHECKS if summary['checkpoints'][str(g)]['scalar_F']>=8)
    summary['selection']={'E_generation':E_gen,'F_generation':F_gen,
      'E_first8':summary['checkpoints'][str(E_gen)]['complete_E_ordinals'][:8],
      'F_first8':summary['checkpoints'][str(F_gen)]['complete_F_ordinals'][:8],
      'rule':'first checkpoint with >=8 complete-operation qualified; first8 by fixed global lineage ordinal'}
    summary['elapsed_s']=time.perf_counter()-started
    np.savez_compressed(OUT,**bundle)
    summary['population_bundle_sha256']=hashlib.sha256(OUT.read_bytes()).hexdigest()
    SUMMARY.write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
