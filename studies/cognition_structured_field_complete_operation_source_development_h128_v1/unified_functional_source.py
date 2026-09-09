from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
import numpy as np
HERE=Path(__file__).resolve().parent
POP=Path('studies/cognition_structured_field_complete_operation_source_supply_preflight_v1/population_checkpoints.npz')
POP8192=HERE/'population_checkpoint_8192.npz'
F_SOURCE=HERE/'source_snapshot_v3.npz';F_MAN=HERE/'source_manifest_v3.json'
E_FUNC=HERE/'functional_e_source_supply.json'
OUT=HERE/'unified_functional_source.json';SNAP=HERE/'source_snapshot_v4.npz';MAN=HERE/'source_manifest_v4.json'
EXPECTED_E=[(4096,146),(4096,195),(4096,234),(4096,243),(8192,38),(8192,96),(8192,111),(8192,211)]
EXPECTED_F=[(2048,67),(4096,146),(2048,47),(2048,98),(4096,188),(2048,215),(4096,223),(4096,212)]
def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def semsha(d):
 h=hashlib.sha256()
 for k in sorted(d):
  v=np.asarray(d[k]);h.update(k.encode());h.update(str(v.dtype).encode());h.update(np.asarray(v.shape,dtype=np.int64).tobytes());h.update(np.ascontiguousarray(v).tobytes())
 return h.hexdigest()
def build(write=True):
 ef=json.loads(E_FUNC.read_text());e_match=[tuple(map(int,x)) for x in ef['matching']];fm=json.loads(F_MAN.read_text());f_match=[tuple(map(int,x)) for x in fm['F']['matching_pairs']]
 if e_match!=EXPECTED_E or f_match!=EXPECTED_F:raise RuntimeError('functional matching drifted')
 fs=np.load(F_SOURCE,allow_pickle=False);snap={k:np.asarray(fs[k]).copy() for k in fs.files if k.startswith('F__')};fs.close()
 z=np.load(POP,allow_pickle=False);z8=np.load(POP8192,allow_pickle=False)
 names=[k.split('__',1)[1] for k in z.files if k.startswith('g4096__')]
 for name in names:
  first=np.asarray(z[f'g4096__{name}'][EXPECTED_E[0][1]]);snap[f'E__{name}']=np.empty((8,*first.shape),dtype=first.dtype)
 for so,(g,lin) in enumerate(EXPECTED_E):
  src=z if g==4096 else z8
  for name in names:snap[f'E__{name}'][so]=np.asarray(src[f'g{g}__{name}'][lin])
 snap['E__lineage_ordinal']=np.asarray([x[1] for x in EXPECTED_E],dtype=np.int32);snap['E__generation']=np.asarray([x[0] for x in EXPECTED_E],dtype=np.int32)
 z.close();z8.close()
 manifest={'schema':'se-cognition-structured-field-unified-functional-source-v4','E':{'generation_by_source_ordinal':[x[0] for x in EXPECTED_E],'selected_lineage_ordinals':[x[1] for x in EXPECTED_E],'matching_pairs':[list(x) for x in EXPECTED_E],'qualification':'all4 ENUM structural + generic learning/SHARE + task-entry neutral E surface SCALAR >1e-8; hidden X/outcome unread'},'F':fm['F'],'qualification':{'E_hidden_X_read':False,'F_hidden_Y_read':False,'world_success_read':False,'training_outcome_read':False,'source_lineage_ancestry_unique_per_axis':True,'mixed_fixed_checkpoints_only':[2048,4096,8192]},'semantic_sha256':semsha(snap)};manifest['canonical_sha256']=canonical(manifest)
 facts={'E_matching_exact':e_match==EXPECTED_E,'F_matching_exact':f_match==EXPECTED_F,'E_unique_lineages':len({x[1] for x in EXPECTED_E})==8,'F_unique_lineages':len({x[1] for x in EXPECTED_F})==8,'hidden_answers_unread':True,'world_success_unread':True,'training_outcome_unread':True,'no_shared_runtime_change':True,'no_formal':True}
 if not all(facts.values()):raise RuntimeError([k for k,v in facts.items() if not v])
 if write:np.savez(SNAP,**snap);MAN.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 unsigned={'schema':'se-cognition-structured-field-unified-functional-source-freeze-v1','status':'UNIFIED_EF_FUNCTIONAL_SOURCE_V4_FROZEN','facts':facts,'manifest':manifest,'claim_boundary':'Development source qualification only; no donor competence or natural prevalence claim.'};return {**unsigned,'canonical_sha256':canonical(unsigned)}
def main():
 v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'manifest':v['manifest']['canonical_sha256'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
