from __future__ import annotations
import numpy as np
from se.subject_vm import SubjectVMRuntime
from studies.cognition_structured_field_donor_reacquisition_review_v1.review import _field_enabled_founder_config
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p

GLOBAL_L=p.LINEAGES
GENS=64
ORDS=list(range(16))
_,cfg=_field_enabled_founder_config()

def run(ordinals):
    n=len(ordinals)
    a=np.arange(n,dtype=np.int32); b=np.arange(n,2*n,dtype=np.int32)
    e=np.zeros(2*n,dtype=np.uint64); s=np.zeros(2*n,dtype=np.uint64)
    o=np.asarray(ordinals,dtype=np.uint64)
    e[a]=np.uint64(p.ENTITY_BASE)+o
    s[a]=np.uint64(p.SUBJECT_BASE)+o
    rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=a,entity_ids=e,subject_ids=s,run_seed=p.RUN_SEED)
    cur,dst=a,b
    for gen in range(1,GENS+1):
        # Exact global identity schedule from v0.972, preserving GLOBAL_L=256.
        e[dst]=np.uint64(p.ENTITY_BASE+(gen+1)*GLOBAL_L)+o
        s[dst]=np.uint64(p.SUBJECT_BASE+(gen+1)*GLOBAL_L)+o
        rt.inherit_births(cur,dst,e,s)
        cur,dst=dst,cur
    st=rt.storage; assert st is not None
    return {name:np.asarray(getattr(st,name)[cur]).copy() for name in st.structural_array_names()}

serial=run(ORDS)
parts=[]
for lo in range(0,len(ORDS),4): parts.append((ORDS[lo:lo+4],run(ORDS[lo:lo+4])))
for name,ref in serial.items():
    pieces=[]
    for ords,d in parts: pieces.append(d[name])
    got=np.concatenate(pieces,axis=0)
    if not np.array_equal(ref,got):
        diff=np.argwhere(ref!=got)
        raise SystemExit(f'mismatch {name} count={len(diff)} first={diff[:5].tolist()}')
print({'status':'BYTE_EXACT','lineages':len(ORDS),'generations':GENS,'shards':len(parts),'structural_arrays':len(serial)})
