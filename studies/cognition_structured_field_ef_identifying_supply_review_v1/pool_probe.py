import json
import numpy as np
from se.subject_vm import SubjectVMRuntime
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p
from studies.cognition_structured_field_donor_reacquisition_review_v1.review import _field_enabled_founder_config

_, cfg=_field_enabled_founder_config()
L=p.LINEAGES
ra=np.arange(L,dtype=np.int32); rb=np.arange(L,2*L,dtype=np.int32)
eids=np.zeros(2*L,dtype=np.uint64); sids=np.zeros(2*L,dtype=np.uint64)
eids[ra]=np.arange(p.ENTITY_BASE,p.ENTITY_BASE+L,dtype=np.uint64)
sids[ra]=np.arange(p.SUBJECT_BASE,p.SUBJECT_BASE+L,dtype=np.uint64)
rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*L,active_rows=ra,entity_ids=eids,subject_ids=sids,run_seed=p.RUN_SEED)
st=rt.storage; assert st is not None
fdesc=np.asarray(p._build_f_lifecycle_descriptors()['descriptors'],dtype=np.float64)
out={}
cur,dst=ra,rb
for gen in range(0,4097):
    if gen in (1024,4096):
        m=p._source_metrics(st,cur,fdesc)
        coeff=np.asarray(st.node_structured_operation_field_readout_coeff[cur],dtype=np.float64)
        expr=np.asarray(st.node_expressed[cur],dtype=bool)
        scalar_node=expr & (np.abs(coeff[:,:,11])>p.EPS)
        scalar_any=np.any(scalar_node,axis=1)
        scalar_local=np.any(scalar_node & ((st.node_plasticity_flags[cur]&1)!=0) & (np.abs(st.node_eligibility_gate[cur])>p.EPS),axis=1)
        rec={}
        for axis in ('E','F'):
            ords=np.asarray(m[f'{axis}_qualified_ordinals'],dtype=np.int32)
            rec[axis]={
                'old_qualified':int(len(ords)),
                'old_ordinals':ords.astype(int).tolist(),
                'scalar_any':int(np.count_nonzero(scalar_any[ords])),
                'scalar_any_ordinals':ords[scalar_any[ords]].astype(int).tolist(),
                'scalar_local':int(np.count_nonzero(scalar_local[ords])),
                'scalar_local_ordinals':ords[scalar_local[ords]].astype(int).tolist(),
            }
        out[str(gen)]=rec
    if gen==4096: break
    eids[dst]=np.arange(p.ENTITY_BASE+(gen+2)*L,p.ENTITY_BASE+(gen+3)*L,dtype=np.uint64)
    sids[dst]=np.arange(p.SUBJECT_BASE+(gen+2)*L,p.SUBJECT_BASE+(gen+3)*L,dtype=np.uint64)
    rt.inherit_births(cur,dst,eids,sids)
    cur,dst=dst,cur
print(json.dumps(out,indent=2))
