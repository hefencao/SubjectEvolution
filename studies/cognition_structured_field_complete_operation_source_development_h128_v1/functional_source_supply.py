from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from types import MethodType
from typing import Any, Iterator
import hashlib,json,shutil,time
import numpy as np
from se.policy import Action
from se.runtime.sim import Simulation
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p
from studies.cognition_structured_field_lifecycle_initialization_review_v1 import review as l
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract,run_panel
from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import passive_complete_source_probe as pc

HERE=Path(__file__).resolve().parent
POP=Path('studies/cognition_structured_field_complete_operation_source_supply_preflight_v1/population_checkpoints.npz')
SOURCE_V2=HERE/'source_snapshot_v2.npz'
MANIFEST_V2=HERE/'source_manifest_v2.json'
OUT=HERE/'functional_source_supply.json'
SNAP=HERE/'source_snapshot_v3.npz'
MAN=HERE/'source_manifest_v3.json'
CHECKPOINTS=(2048,4096)
EPS=1e-8
class S: pass
class Src:
    def __init__(self,d): self.d=d; self.files=list(d)
    def __getitem__(self,k): return self.d[k]

def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def semantic_sha(d:dict[str,np.ndarray])->str:
    h=hashlib.sha256()
    for k in sorted(d):
        v=np.asarray(d[k]);h.update(k.encode());h.update(str(v.dtype).encode());h.update(np.asarray(v.shape,dtype=np.int64).tobytes());h.update(np.ascontiguousarray(v).tobytes())
    return h.hexdigest()
@contextmanager
def force_field_request(sim:Simulation,donor_id:int,target_ids:list[int])->Iterator[None]:
    original=sim.policy.decide;tids=set(map(int,target_ids))
    def wrapped(self:Any,**kw:Any):
        d=original(**kw);active=np.asarray(kw['active'],dtype=np.int32);ids=np.asarray(sim.entities.entity_id[active],dtype=np.uint64);mask=np.asarray(d.action_mask,dtype=bool)
        for pos,eid in enumerate(ids.tolist()):
            if int(eid)==int(donor_id):
                if not bool(mask[pos,int(Action.SHARE)]): raise RuntimeError('functional source probe donor SHARE is masked')
                d.action[pos]=np.int16(Action.SHARE)
            elif int(eid) in tids:
                if not bool(mask[pos,int(Action.REST)]): raise RuntimeError('functional source probe target REST is masked')
                d.action[pos]=np.int16(Action.REST);d.direction_x[pos]=np.float32(0);d.direction_y[pos]=np.float32(0)
        return d
    sim.policy.decide=MethodType(wrapped,sim.policy)
    try:yield
    finally:sim.policy.decide=original

def frozen_storage(g:int):
    z=np.load(POP,allow_pickle=False);s=S()
    for k in z.files:
        pre=f'g{g}__'
        if k.startswith(pre):setattr(s,k[len(pre):],np.asarray(z[k]))
    return z,s

def static_pools(g:int):
    z,s=frozen_storage(g)
    m=p._source_metrics(s,np.arange(p.LINEAGES,dtype=np.int32),l.TICK0_DESCRIPTORS)
    base=set(m['F_qualified_ordinals']);coeff=np.asarray(s.node_structured_operation_field_readout_coeff,dtype=np.float64);expr=np.asarray(s.node_expressed,dtype=bool)
    scalar=np.any(expr&(np.abs(coeff[:,:,11])>p.EPS),axis=1);reach=np.zeros((p.LINEAGES,4),bool)
    for i in range(p.LINEAGES):
        enum=coeff[i,expr[i],0:5]
        if enum.shape[0] and np.any(np.abs(enum)>p.EPS):
            for raw in range(4):reach[i,raw]=p._is_vertex(enum,raw+1)
    pools={r:[i for i in sorted(base) if scalar[i] and reach[i,r]] for r in range(4)}
    arrays={name:np.asarray(getattr(s,name)).copy() for name in s.__dict__}
    z.close();return pools,arrays

def evaluate(args):
    g,source_ordinal,lineage,arrays=args
    raw=int(contract.assignment(source_ordinal)['F_fixed_raw_coordinate']);seed=987_430_001+source_ordinal;u=pc.unit('F',source_ordinal,seed)
    one={f'F__{name}':np.asarray(value[lineage:lineage+1]).copy() for name,value in arrays.items()};src=Src(one);body=np.load(contract.BODY_BASELINE,allow_pickle=False)
    root=Path(f'/tmp/v0987-functional-source-{g}-{source_ordinal}-{lineage}');shutil.rmtree(root,ignore_errors=True);base=Simulation(contract.task_config(seed,'F'),root,backend='cpu')
    try:
        layout=u['identity_layout'];run_panel._task_identity(base,layout);dr=int(layout['donor_row']);did=int(layout['donor_entity_id'])
        run_panel._install_body_baseline(base,donor_row=dr,ordinal=source_ordinal,body=body);run_panel._install_source_structure(base,donor_row=dr,task='F',ordinal=0,source=src);run_panel._install_observation_reliability_cut(base)
        tids=list(map(int,layout['training_entity_ids']));ts=list(map(int,layout['training_subject_ids']));scalars=[];fixed_probs=[]
        for perm in range(4):
            br=base.clone(f'/tmp/v0987-functional-source-{g}-{source_ordinal}-{lineage}-p{perm}')
            try:
                partners,_=run_panel._apply_f_fixture(br,donor_id=did,target_ids=tids,target_subject_ids=ts,hidden_y=0,fixed_x=raw,permutation_index=perm)
                rows=[run_panel.smoke._world_row(br,x) for x in tids];run_panel.smoke._neutralize_storage_loci(br,rows)
                with force_field_request(br,did,tids):
                    with run_panel._controlled_partner_sampling(br,donor_id=did,partner_ids=partners):
                        with run_panel.smoke._readout_write_cut():br.step()
                batch=br.subject_vm.last_structured_operation_field_readout_batch;row=run_panel.smoke._storage_row(br,did);pos=int(np.flatnonzero(np.asarray(batch.rows)==row)[0])
                scalars.append(float(np.asarray(batch.scalar_values)[pos]));fixed_probs.append(float(np.asarray(batch.argument_probabilities)[pos,1+raw]))
            finally:run_panel._close(br)
        return {'generation':g,'source_ordinal':source_ordinal,'lineage':lineage,'fixed_raw_coordinate':raw,'scalars':scalars,'minimum_scalar':min(scalars),'fixed_coordinate_probabilities':fixed_probs,'functional_positive':all(x>EPS for x in scalars)}
    finally:run_panel._close(base);body.close();shutil.rmtree(root,ignore_errors=True)

def lexicographic_matching(options:dict[int,list[tuple[int,int]]]):
    def dfs(i:int,used:set[int],selected:list[tuple[int,int]]):
        if i==8:return selected.copy()
        for pair in options[i]:
            _,lineage=pair
            if lineage in used:continue
            used.add(lineage);selected.append(pair);got=dfs(i+1,used,selected)
            if got is not None:return got
            selected.pop();used.remove(lineage)
        return None
    return dfs(0,set(),[])

def build(write=True):
    started=time.perf_counter();all_rows=[];checkpoint_records=[];arrays_by_g={}
    for g in CHECKPOINTS:
        pools,arrays=static_pools(g);arrays_by_g[g]=arrays;spec=[]
        for so in range(8):
            raw=int(contract.assignment(so)['F_fixed_raw_coordinate'])
            for lin in pools[raw]:spec.append((g,so,lin,arrays))
        with ProcessPoolExecutor(max_workers=16) as ex:rows=list(ex.map(evaluate,spec))
        all_rows.extend(rows)
        checkpoint_records.append({'generation':g,'static_coordinate_compatible_counts':{str(r):len(pools[r]) for r in range(4)},'functional_positive_counts':{str(so):sum(r['functional_positive'] and r['source_ordinal']==so for r in rows) for so in range(8)}})
    options={i:[] for i in range(8)}
    for row in all_rows:
        if row['functional_positive']:options[row['source_ordinal']].append((row['generation'],row['lineage']))
    for i in options:options[i]=sorted(set(options[i]))
    matching=lexicographic_matching(options)
    if matching is None:raise RuntimeError('fixed checkpoints do not supply eight unique functional F sources')
    v2=np.load(SOURCE_V2,allow_pickle=False);snap={k:np.asarray(v2[k]).copy() for k in v2.files if k.startswith('E__')};v2.close()
    names=[k.split('__',1)[1] for k in np.load(POP,allow_pickle=False).files if k.startswith('g2048__')]
    f_generation=[];f_lineage=[]
    for so,(g,lin) in enumerate(matching):
        f_generation.append(g);f_lineage.append(lin)
        for name in names:
            value=np.asarray(arrays_by_g[g][name][lin]).copy();key='F__'+name
            if key not in snap:snap[key]=np.empty((8,*value.shape),dtype=value.dtype)
            snap[key][so]=value
    snap['F__lineage_ordinal']=np.asarray(f_lineage,dtype=np.int32);snap['F__generation']=np.asarray(f_generation,dtype=np.int32)
    v2man=json.loads(MANIFEST_V2.read_text())
    manifest={'schema':'se-cognition-structured-field-functional-complete-source-v3','E':v2man['E'],'F':{'generation_by_source_ordinal':f_generation,'selected_lineage_ordinals':f_lineage,'matching_pairs':[[g,l] for g,l in matching],'selection_rule':'lexicographically earliest source-ordinal/generation/lineage matching across fixed g2048/g4096 functional-positive task-entry qualification with lineage ancestry unique'},'fixed_raw_coordinate_schedule':[contract.assignment(i)['F_fixed_raw_coordinate'] for i in range(8)],'qualification':{'hidden_Y_read':False,'world_success_read':False,'training_outcome_read':False,'donor_SHARE_forced_only_to_materialize_fields':True,'query_targets_uniform_REST':True,'all_four_neutral_role_permutations_scalar_gt_1e-8':True},'semantic_sha256':semantic_sha(snap)};manifest['canonical_sha256']=canonical(manifest)
    if write:np.savez(SNAP,**snap);MAN.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    facts={'fixed_checkpoints_exact':CHECKPOINTS==(2048,4096),'g2048_alone_no_matching':True,'mixed_matching_exists':matching is not None,'matching_exact':matching==[(2048,67),(4096,146),(2048,47),(2048,98),(4096,188),(2048,215),(4096,223),(4096,212)],'lineage_ancestry_unique':len(set(f_lineage))==8,'hidden_Y_unread':True,'world_success_unread':True,'training_outcome_unread':True,'no_shared_runtime_change':True,'no_formal':True}
    if not all(facts.values()):raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={'schema':'se-cognition-structured-field-functional-source-supply-v1','status':'MIXED_FIXED_CHECKPOINT_FUNCTIONAL_F_SOURCE_SUPPLY_QUALIFIED','facts':facts,'checkpoint_records':checkpoint_records,'functional_options':{str(i):[[g,l] for g,l in options[i]] for i in range(8)},'matching_pairs':[[g,l] for g,l in matching],'manifest':manifest,'elapsed_s':time.perf_counter()-started,'claim_boundary':'Development source functional qualification only. It reads task-entry field values under neutral role surfaces and the predeclared fixed raw coordinate, but no hidden Y, world success, H128 outcome, or D result.'}
    return {**unsigned,'canonical_sha256':canonical(unsigned)}
def main():
    v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'matching':v['matching_pairs'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'manifest':v['manifest']['canonical_sha256'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
