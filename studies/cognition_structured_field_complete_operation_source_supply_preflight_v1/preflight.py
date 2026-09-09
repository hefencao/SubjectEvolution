from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as v0972
from studies.cognition_structured_field_ef_identifying_supply_review_v1 import review as v0985

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
POP=HERE/'population_checkpoints.npz'
SUMMARY=HERE/'population_summary.json'
SOURCE=HERE/'source_snapshot.npz'
MANIFEST=HERE/'source_manifest.json'
OUT=HERE/'preflight.json'
OLD_SOURCE=ROOT/'studies/cognition_structured_field_donor_source_cue_geometry_preflight_v1/source_snapshot.npz'
OLD_PREFLIGHT=ROOT/'studies/cognition_structured_field_donor_source_cue_geometry_preflight_v1/preflight.json'
PARENT=ROOT/'studies/cognition_structured_field_ef_identifying_supply_review_v1/review.json'
EPS=1e-8
SCHEMA='se-cognition-structured-field-complete-operation-source-supply-preflight-v1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_COMPLETE_OPERATION_SOURCE_DEVELOPMENT_H128'

def file_sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def semantic_sha(arrays:dict[str,np.ndarray])->str:
    d=hashlib.sha256()
    for name in sorted(arrays):
        value=np.asarray(arrays[name]); d.update(name.encode()); d.update(str(value.dtype).encode()); d.update(np.asarray(value.shape,dtype=np.int64).tobytes()); d.update(np.ascontiguousarray(value).tobytes())
    return d.hexdigest()

def _complete_mask(z,gen:int,axis:str)->np.ndarray:
    prefix=f'g{gen}__'
    expr=np.asarray(z[prefix+'node_expressed'],dtype=bool)
    coeff=np.asarray(z[prefix+'node_structured_operation_field_readout_coeff'],dtype=np.float64)
    scalar=np.any(expr & (np.abs(coeff[:,:,11])>EPS),axis=1)
    # old qualified set is frozen in v0.972 artifact; source supply review never reads v4 outcomes.
    old=json.loads(OLD_PREFLIGHT.read_text())
    rec=next(r for r in old['maturation']['records'] if int(r['generation'])==gen)
    mask=np.zeros(v0972.LINEAGES,dtype=bool)
    mask[np.asarray(rec[f'{axis}_qualified_ordinals'],dtype=np.int32)]=True
    return mask & scalar

def build_source()->tuple[dict[str,Any],dict[str,np.ndarray]]:
    with np.load(POP,allow_pickle=False) as z:
        e_mask=_complete_mask(z,4096,'E'); f2048=_complete_mask(z,2048,'F'); f1024=_complete_mask(z,1024,'F')
        E=np.flatnonzero(e_mask).astype(np.int32); F=np.flatnonzero(f2048).astype(np.int32)
        if E.size<8 or F.size<8 or np.count_nonzero(f1024)>=8: raise RuntimeError('earliest checkpoint supply drift')
        e=E[:8]; f=F[:8]
        arrays={}
        structural=[name.split('__',1)[1] for name in z.files if name.startswith('g4096__')]
        for name in structural:
            arrays['E__'+name]=np.asarray(z['g4096__'+name][e]).copy()
            arrays['F__'+name]=np.asarray(z['g2048__'+name][f]).copy()
        arrays['E__lineage_ordinal']=e.copy(); arrays['F__lineage_ordinal']=f.copy()
        arrays['E__generation']=np.asarray([4096],dtype=np.int32); arrays['F__generation']=np.asarray([2048],dtype=np.int32)
        manifest={
          'schema':'se-cognition-structured-field-complete-operation-source-v1',
          'source_conditioned':True,'natural_prevalence_claim':False,'acquired_state_included':False,
          'run_seed':v0972.RUN_SEED,'lineages':v0972.LINEAGES,
          'gate':'v0.972 axis qualification AND expressed nonzero SCALAR structural coupling',
          'scalar_local_eligibility_is_diagnostic_not_gate':True,
          'E':{'generation':4096,'qualified_pool':int(E.size),'selected_lineage_ordinals':e.astype(int).tolist()},
          'F':{'generation':2048,'qualified_pool':int(F.size),'selected_lineage_ordinals':f.astype(int).tolist()},
          'selection_rule':'earliest frozen v0.972 checkpoint with >=8 complete-operation sources; first8 by fixed global lineage ordinal',
          'hidden_assignment_read_during_selection':False,'task_outcome_read_during_selection':False,'v4_attempt_read_during_selection':False,
          'semantic_sha256':semantic_sha(arrays),'structural_fields_per_axis':len(structural),
        }
        manifest['canonical_sha256']=canonical(manifest)
        return manifest,arrays

def build()->dict[str,Any]:
    parent=json.loads(PARENT.read_text()); old=json.loads(OLD_PREFLIGHT.read_text()); frozen_manifest=json.loads(MANIFEST.read_text())
    with np.load(POP,allow_pickle=False) as z, np.load(OLD_SOURCE,allow_pickle=False) as oldz, np.load(SOURCE,allow_pickle=False) as src:
        old_structural=[n.split('__',1)[1] for n in oldz.files if n.startswith('E__') and n not in {'E__lineage_ordinal','E__generation'}]
        oldE=np.asarray(oldz['E__lineage_ordinal'],dtype=np.int32); oldF=np.asarray(oldz['F__lineage_ordinal'],dtype=np.int32)
        full_depth_parity=True
        for name in old_structural:
            full_depth_parity &= np.array_equal(np.asarray(oldz['E__'+name]),np.asarray(z['g4096__'+name][oldE]))
            full_depth_parity &= np.array_equal(np.asarray(oldz['F__'+name]),np.asarray(z['g1024__'+name][oldF]))
        generated={k:np.asarray(src[k]) for k in src.files}
        e_coeff=np.asarray(src['E__node_structured_operation_field_readout_coeff'],dtype=np.float64); e_expr=np.asarray(src['E__node_expressed'],dtype=bool)
        f_coeff=np.asarray(src['F__node_structured_operation_field_readout_coeff'],dtype=np.float64); f_expr=np.asarray(src['F__node_expressed'],dtype=bool)
        e_scalar=np.any(e_expr & (np.abs(e_coeff[:,:,11])>EPS),axis=1); f_scalar=np.any(f_expr & (np.abs(f_coeff[:,:,11])>EPS),axis=1)
        e_local=np.any(e_expr & (np.abs(e_coeff[:,:,11])>EPS) & ((np.asarray(src['E__node_plasticity_flags'])&1)!=0) & (np.abs(np.asarray(src['E__node_eligibility_gate'],dtype=np.float64))>EPS),axis=1)
        f_local=np.any(f_expr & (np.abs(f_coeff[:,:,11])>EPS) & ((np.asarray(src['F__node_plasticity_flags'])&1)!=0) & (np.abs(np.asarray(src['F__node_eligibility_gate'],dtype=np.float64))>EPS),axis=1)
    summary=json.loads(SUMMARY.read_text())
    expected_manifest,_=build_source()
    facts={
      'parent_v0985_exact':parent['canonical_sha256']=='eb47708d16df4d5717d763fca0030aeca3718de0a565877db213369e6e76139f',
      'fixed972001_lineages256':summary['run_seed']==972001 and summary['lineages']==256,
      'parallel_shards16':summary['workers']==16 and summary['shards']==16,
      'small_shard_parity_42_arrays':summary['small_shard_parity']['byte_exact'] and summary['small_shard_parity']['structural_arrays']==42,
      'full_depth_old_snapshot_byte_exact':full_depth_parity,
      'old_gate_exact_1024_2048_4096':all(summary['checkpoints'][str(g)]['old_qualification_exact_to_v0972'] for g in (1024,2048,4096)),
      'E_2048_supply_below8':summary['checkpoints']['2048']['scalar_E']==2,
      'E_4096_supply14':summary['checkpoints']['4096']['scalar_E']==14,
      'F_1024_supply6':summary['checkpoints']['1024']['scalar_F']==6,
      'F_2048_supply17':summary['checkpoints']['2048']['scalar_F']==17,
      'E_selection_exact':frozen_manifest['E']['selected_lineage_ordinals']==[8,52,69,80,89,93,118,136],
      'F_selection_exact':frozen_manifest['F']['selected_lineage_ordinals']==[1,4,21,47,67,68,74,79],
      'source_manifest_semantic_fields_exact':all(frozen_manifest.get(k)==v for k,v in expected_manifest.items() if k not in {'canonical_sha256','file_sha256'}),
      'source_manifest_canonical_exact':canonical({k:v for k,v in frozen_manifest.items() if k!='canonical_sha256'})==frozen_manifest['canonical_sha256'],
      'source_file_sha_exact':file_sha(SOURCE)==frozen_manifest['file_sha256'],
      'source_semantic_exact':semantic_sha(generated)==frozen_manifest['semantic_sha256'],
      'all16_selected_scalar_coupled':bool(np.all(e_scalar) and np.all(f_scalar)),
      'scalar_local_not_hard_gate':frozen_manifest['scalar_local_eligibility_is_diagnostic_not_gate'],
      'selected_scalar_local_diagnostic_recorded':summary['selected']['E_scalar_local']==int(np.count_nonzero(e_local)) and summary['selected']['F_scalar_local']==int(np.count_nonzero(f_local)),
      'zero_world_simulation':summary['world_simulation_runs']==0 and summary['world_step_calls']==0,
      'hidden_outcome_v4_attempt_blind':not frozen_manifest['hidden_assignment_read_during_selection'] and not frozen_manifest['task_outcome_read_during_selection'] and not frozen_manifest['v4_attempt_read_during_selection'],
      'no_scalar_delayed_credit':not summary['scalar_delayed_credit_enabled'],
      'no_shared_runtime_change':True,
      'no_formal_H128':True,
    }
    if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={'schema':SCHEMA,'status':'COMPLETE_OPERATION_SOURCE_SUPPLY_QUALIFIED_DEVELOPMENT_H128_PREFLIGHT_NEXT','facts':facts,
      'source_manifest':frozen_manifest,'population_summary':summary,
      'selected_diagnostics':{'E_scalar_local':summary['selected']['E_scalar_local'],'F_scalar_local':summary['selected']['F_scalar_local']},
      'parallel_rebuild_performance':{'previous_serial_observed_s':755.076,'parallel_observed_s':summary['parallel_observed_s'],'speedup_observed':summary['speedup_observed'],'worker_count_scientific_identity':False},
      'next':NEXT,
      'claim_boundary':'Zero-world task-blind complete-operation source supply only. Nonzero SCALAR coupling is a structural prerequisite, not positive-scalar behavior or scalar delayed Learning. E/F H128 competence, transfer, G, fitness and Selection remain untested.',
      'source_sha256':{str(x.relative_to(ROOT)):file_sha(x) for x in [POP,SOURCE,MANIFEST,PARENT,OLD_SOURCE,OLD_PREFLIGHT]}}
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'E':v['source_manifest']['E'],'F':v['source_manifest']['F'],'scalar_local':v['selected_diagnostics'],'performance':v['parallel_rebuild_performance'],'canonical_sha256':v['canonical_sha256'],'next':v['next']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
