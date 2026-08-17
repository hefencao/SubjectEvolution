"""PSR-01C sign-class exact-equivalent independent physical-seed audit.

This replaces the computationally redundant exhaustive PSR-01 execution before
any PSR-01 outcome was interpreted.  SG-57 frozen final populations and the two
fresh physical seeds per source are unchanged.  Because fresh SG-38 receives
only one hereditary resource0 modulation scalar and the graph-owned readout is
sum(gate*state)/sum(abs(gate)), every nonzero magnitude within one sign class is
exactly equivalent under a fixed physical seed.  One deterministic
representative per present sign class is therefore evaluated and the frozen
whole-population aggregate is reconstructed by exact class counts.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any

from . import subject_vm_sg14_evolved_value_physical_integration_sg54 as sg54
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE='SG57-PSR-01C'
TARGET_SCHEMA='se-sg57-sign-class-physical-seed-replication-target-v1'
RECORD_SCHEMA='se-sg57-sign-class-physical-seed-replication-record-v1'
MANIFEST=Path('studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/frozen/sg57_final_population_carriers.json')
OLD_TARGET=Path('studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/target.json')
WORLDS=sg54.PHYSICAL_WORLDS
RECODINGS=sg54.PHYSICAL_RECODINGS
REPLICATES=(0,1)
SIGN_CLASSES=('positive','zero','negative')
PRIMARY='evolved-intact'


def _sha256_file(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def sign_class(gate:float)->str:
    return 'positive' if float(gate)>0 else ('negative' if float(gate)<0 else 'zero')

def _manifest()->dict[str,Any]: return json.loads(MANIFEST.read_text(encoding='utf-8'))
def _old_target()->dict[str,Any]: return json.loads(OLD_TARGET.read_text(encoding='utf-8'))

def _classes(population:list[dict[str,Any]])->list[dict[str,Any]]:
    rows=[]
    for cls in SIGN_CLASSES:
        members=[x for x in population if sign_class(float(x['resource0_hereditary_modulation_gate']))==cls]
        if not members: continue
        rep=min(members,key=lambda x:int(x['population_index']))
        rows.append({'sign_class':cls,'count':len(members),'representative_population_index':int(rep['population_index']),'representative_gate':float(rep['resource0_hereditary_modulation_gate'])})
    return rows

def _source_paths()->tuple[str,...]:
    return (
      'src/se/experiments/subject_vm_sg57_physical_seed_replication_psr01c.py',
      'src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_sg54.py',
      'src/se/experiments/subject_vm_original_thought_attribution_sg38.py',
      'src/se/subject_vm/feedback_plasticity.py',
      'src/se/analysis/subject_vm_sg57_physical_seed_replication_assessor_psr01c.py',
      str(MANIFEST),str(OLD_TARGET),
      'studies/d1z_subject_vm_sg57_physical_seed_replication_psr01c_v1/run_replication_processes.py',
      'docs/迭代/v0.193_SG57_PSR01C_符号类等价物理种子复现.md',
    )

def target_payload()->dict[str,Any]:
    m=_manifest(); old=_old_target(); old_by={int(x['selection_seed']):x for x in old['sources']}; sources=[]
    for src in m['sources']:
        seed=int(src['selection_seed']); oldsrc=old_by[seed]; population=src['final_population']; classes=_classes(population)
        if sum(int(x['count']) for x in classes)!=len(population): raise ValueError('PSR-01C sign class count mismatch')
        sources.append({'selection_seed':seed,'original_physical_seed':int(src['original_physical_seed']),'fresh_physical_seeds':[int(v) for v in oldsrc['fresh_physical_seeds']],'population_size':len(population),'sign_classes':classes})
    return {
      'schema':TARGET_SCHEMA,'stage':STAGE,'supersedes_uninterpreted_target_sha256':old['canonical_sha256'],
      'source_sg57_target_sha256':m['source_sg57_target_sha256'],'source_population_manifest_sha256':_sha256_file(MANIFEST),
      'sources':sources,'replicates_per_selection_source':2,'worlds':list(WORLDS),'recodings':list(RECODINGS),'primary_arm':PRIMARY,
      'equivalence_contract':{
        'transferred_runtime_state':'one hereditary resource0 node_modulation_gate scalar only',
        'sg38_active_value_modulation_node_count':1,
        'graph_owned_formula':'sum(gate_i * state_i) / sum(abs(gate_i)) over active nonzero readout nodes',
        'consequence':'for one active readout node, nonzero gate magnitude cancels exactly; runtime effect depends only on sign, while zero is null',
        'primary_membership_reconstructed_from_frozen_counts':True,
        'sampling_or_sign_filtering':False,
      },
      'assessment_contract':{
        'data_only_independent_assessor':True,
        'positive_class_is_fixture_health_probe':True,
        'zero_class_is_null_probe':True,
        'negative_class_direction_checked_when_present':True,
        'healthy_cell_nonpositive_weighted_aggregate_stops_stage_closure':True,
        'at_least_one_healthy_fresh_seed_per_source_required_for_support':True,
      },
      'evidence_class':'POST_FORMAL_REPLICATION_AUDIT','old_partial_outcomes_read_before_redesign':False,
    }

def write_target(*,project:Path,output:Path)->dict[str,Any]:
    import os
    old=Path.cwd()
    try: os.chdir(project); core=target_payload()
    finally: os.chdir(old)
    identity=[]
    for rel in _source_paths():
        p=project/rel
        if not p.is_file(): raise FileNotFoundError(p)
        identity.append({'path':rel,'sha256':_sha256_file(p)})
    payload={**core,'source_identity':identity}; payload['canonical_sha256']=_canonical_sha256(payload); _write_json(output,payload); return payload

def verify_target(*,project:Path,target:Path)->dict[str,Any]:
    payload=json.loads(target.read_text(encoding='utf-8')); canon=str(payload.get('canonical_sha256',''))
    if _canonical_sha256({k:v for k,v in payload.items() if k!='canonical_sha256'})!=canon: raise ValueError('PSR-01C canonical SHA mismatch')
    import os
    old=Path.cwd()
    try: os.chdir(project); core=target_payload()
    finally: os.chdir(old)
    if {k:v for k,v in payload.items() if k not in {'canonical_sha256','source_identity'}}!=core: raise ValueError('PSR-01C target payload drift')
    for row in payload['source_identity']:
        if _sha256_file(project/row['path'])!=row['sha256']: raise ValueError(f"PSR-01C frozen source changed: {row['path']}")
    return {'status':'VERIFIED','target_sha256':canon,'source_count':len(payload['source_identity'])}

def _source(target:dict[str,Any],seed:int)->dict[str,Any]:
    for row in target['sources']:
        if int(row['selection_seed'])==int(seed): return row
    raise KeyError(seed)

def run_class_record(*,selection_seed:int,replicate:int,sign:str,world:str,recoding:str,runtime_dir:Path,target:dict[str,Any])->dict[str,Any]:
    src=_source(target,selection_seed)
    if replicate not in REPLICATES: raise ValueError('PSR-01C replicate outside target')
    cls=next((x for x in src['sign_classes'] if x['sign_class']==sign),None)
    if cls is None: raise ValueError('PSR-01C sign class absent')
    physical_seed=int(src['fresh_physical_seeds'][replicate]); gate=float(cls['representative_gate'])
    raw,injection=sg54._physical_base(physical_seed=physical_seed,world=world,recoding=recoding,integration_arm=PRIMARY,donor_gate=gate,runtime_dir=runtime_dir)
    return {'schema':RECORD_SCHEMA,'stage':STAGE,'target_sha256':target['canonical_sha256'],'selection_seed':int(selection_seed),'replicate':int(replicate),'physical_seed':physical_seed,'sign_class':sign,'class_count':int(cls['count']),'population_size':int(src['population_size']),'representative_population_index':int(cls['representative_population_index']),'representative_gate':gate,'world':world,'recoding':recoding,'integration_arm':PRIMARY,'injection_audit':injection,'sg38_record':raw}

def main():
    ap=argparse.ArgumentParser(description=__doc__); sub=ap.add_subparsers(dest='command',required=True)
    p=sub.add_parser('write-target'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('verify-target'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True)
    p=sub.add_parser('class-record'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--selection-seed',type=int,required=True); p.add_argument('--replicate',type=int,required=True); p.add_argument('--sign-class',choices=SIGN_CLASSES,required=True); p.add_argument('--world',choices=WORLDS,required=True); p.add_argument('--recoding',choices=RECODINGS,required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    a=ap.parse_args(); project=a.project.resolve()
    if a.command=='write-target': print(json.dumps({'target_sha256':write_target(project=project,output=a.output)['canonical_sha256']})); return
    target=json.loads(a.target.read_text(encoding='utf-8')); verify_target(project=project,target=a.target)
    if a.command=='verify-target': print(json.dumps(verify_target(project=project,target=a.target),indent=2)); return
    _write_json(a.output,run_class_record(selection_seed=a.selection_seed,replicate=a.replicate,sign=a.sign_class,world=a.world,recoding=a.recoding,runtime_dir=a.runtime_dir,target=target))
if __name__=='__main__': main()
