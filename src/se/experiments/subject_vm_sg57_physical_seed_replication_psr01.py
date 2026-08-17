"""PSR-01 independent physical-seed replication for frozen SG-57 populations.

The SG-57 selection outcomes are frozen inputs.  This study does not rerun or
reselect evolution.  Every final-alive intact entity from each of the eight
formal selection sources is replayed with its hereditary resource0 scalar under
two fresh result-blind physical seeds.  Zero and negative carriers remain in
the primary population aggregate.  Only the unchanged SG-38 physical fixture
is rerun.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from . import subject_vm_sg14_evolved_value_physical_integration_sg54 as sg54
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE='SG57-PSR-01'
TARGET_SCHEMA='se-sg57-independent-physical-seed-replication-target-v1'
RECORD_SCHEMA='se-sg57-independent-physical-seed-replication-record-v1'
MANIFEST=Path('studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/frozen/sg57_final_population_carriers.json')
WORLDS=sg54.PHYSICAL_WORLDS
RECODINGS=sg54.PHYSICAL_RECODINGS
PRIMARY='evolved-intact'
CONTROLS=('zero-value','controlled-intact')
REPLICATES=(0,1)


def _sha256_file(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()


def _fresh_seed(selection_seed:int, replicate:int)->int:
    raw=hashlib.sha256(f'SG57-PSR01|{int(selection_seed)}|{int(replicate)}'.encode()).digest()[:8]
    value=(int.from_bytes(raw,'big') % 2_000_000_000) + 1
    return int(value)


def _manifest()->dict[str,Any]:
    return json.loads(MANIFEST.read_text(encoding='utf-8'))


def _source_paths()->tuple[str,...]:
    return (
      'src/se/experiments/subject_vm_sg57_physical_seed_replication_psr01.py',
      'src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_sg54.py',
      'src/se/experiments/subject_vm_original_thought_attribution_sg38.py',
      'src/se/analysis/subject_vm_sg57_physical_seed_replication_assessor.py',
      str(MANIFEST),
      'protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json',
      'studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/run_replication_processes.py',
      'docs/迭代/v0.193_SG57_关闭前最小归因审计与物理种子复现.md',
    )


def target_payload()->dict[str,Any]:
    m=_manifest()
    sources=[]
    all_seeds=set()
    for src in m['sources']:
        selection_seed=int(src['selection_seed']); original=int(src['original_physical_seed'])
        fresh=[_fresh_seed(selection_seed,r) for r in REPLICATES]
        if original in fresh or len(set(fresh))!=len(fresh): raise ValueError('PSR-01 fresh physical seed collision')
        if all_seeds & set(fresh): raise ValueError('PSR-01 cross-source physical seed collision')
        all_seeds.update(fresh)
        sources.append({'selection_seed':selection_seed,'original_physical_seed':original,'fresh_physical_seeds':fresh,'population_size':len(src['final_population'])})
    return {
      'schema':TARGET_SCHEMA,'stage':STAGE,'source_sg57_target_sha256':m['source_sg57_target_sha256'],
      'source_population_manifest_sha256':_sha256_file(MANIFEST),'sources':sources,
      'replicates_per_selection_source':2,'worlds':list(WORLDS),'recodings':list(RECODINGS),
      'primary_arm':PRIMARY,'control_arms':list(CONTROLS),
      'physical_fixture':'unchanged SG-38/SG-44 physical attribution fixture',
      'population_contract':'every frozen SG-57 final-alive entity enters primary aggregate for every fresh physical seed; no sign/magnitude/fitness selection',
      'assessment_contract':{'data_only_independent_assessor':True,'healthy_cell_negative_aggregate_stops_stage_closure':True,'at_least_one_healthy_fresh_seed_per_source_required_for_support':True},
      'evidence_class':'POST_FORMAL_REPLICATION_AUDIT',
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
    if _canonical_sha256({k:v for k,v in payload.items() if k!='canonical_sha256'})!=canon: raise ValueError('PSR-01 canonical SHA mismatch')
    import os
    old=Path.cwd()
    try: os.chdir(project); core=target_payload()
    finally: os.chdir(old)
    if {k:v for k,v in payload.items() if k not in {'canonical_sha256','source_identity'}}!=core: raise ValueError('PSR-01 target payload drift')
    for row in payload['source_identity']:
        if _sha256_file(project/row['path'])!=row['sha256']: raise ValueError(f"PSR-01 frozen source changed: {row['path']}")
    return {'status':'VERIFIED','target_sha256':canon,'source_count':len(payload['source_identity'])}


def _source(selection_seed:int)->dict[str,Any]:
    for row in _manifest()['sources']:
        if int(row['selection_seed'])==int(selection_seed): return row
    raise KeyError(selection_seed)


def _physical_seed(selection_seed:int,replicate:int)->int:
    if int(replicate) not in REPLICATES: raise ValueError('PSR-01 replicate outside frozen panel')
    return _fresh_seed(selection_seed,replicate)


def run_population_record(*,selection_seed:int,replicate:int,population_index:int,world:str,recoding:str,runtime_dir:Path,target:dict[str,Any])->dict[str,Any]:
    src=_source(selection_seed); population=src['final_population']
    if not 0<=int(population_index)<len(population): raise ValueError('PSR-01 population index outside frozen source')
    donor=population[int(population_index)]
    if int(donor['population_index'])!=int(population_index): raise ValueError('PSR-01 population identity mismatch')
    seed=_physical_seed(selection_seed,replicate); gate=float(donor['resource0_hereditary_modulation_gate'])
    raw,injection=sg54._physical_base(physical_seed=seed,world=world,recoding=recoding,integration_arm=PRIMARY,donor_gate=gate,runtime_dir=runtime_dir)
    return {'schema':RECORD_SCHEMA,'stage':STAGE,'status':'POPULATION-REPLICATION-RECORD','target_sha256':target['canonical_sha256'],'record_role':'population','selection_seed':int(selection_seed),'replicate':int(replicate),'physical_seed':seed,'population_index':int(population_index),'donor_identity':donor,'world':world,'recoding':recoding,'integration_arm':PRIMARY,'injection_audit':injection,'sg38_record':raw}


def run_control_record(*,selection_seed:int,replicate:int,world:str,recoding:str,integration_arm:str,runtime_dir:Path,target:dict[str,Any])->dict[str,Any]:
    if integration_arm not in CONTROLS: raise ValueError('PSR-01 control outside frozen panel')
    _source(selection_seed); seed=_physical_seed(selection_seed,replicate)
    raw,injection=sg54._physical_base(physical_seed=seed,world=world,recoding=recoding,integration_arm=integration_arm,donor_gate=None,runtime_dir=runtime_dir)
    return {'schema':RECORD_SCHEMA,'stage':STAGE,'status':'CONTROL-REPLICATION-RECORD','target_sha256':target['canonical_sha256'],'record_role':'control','selection_seed':int(selection_seed),'replicate':int(replicate),'physical_seed':seed,'population_index':None,'donor_identity':None,'world':world,'recoding':recoding,'integration_arm':integration_arm,'injection_audit':injection,'sg38_record':raw}


def main():
    ap=argparse.ArgumentParser(description=__doc__); sub=ap.add_subparsers(dest='command',required=True)
    p=sub.add_parser('write-target'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('verify-target'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True)
    p=sub.add_parser('population-record'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--selection-seed',type=int,required=True); p.add_argument('--replicate',type=int,required=True); p.add_argument('--population-index',type=int,required=True); p.add_argument('--world',choices=WORLDS,required=True); p.add_argument('--recoding',choices=RECODINGS,required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('control-record'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--selection-seed',type=int,required=True); p.add_argument('--replicate',type=int,required=True); p.add_argument('--world',choices=WORLDS,required=True); p.add_argument('--recoding',choices=RECODINGS,required=True); p.add_argument('--arm',choices=CONTROLS,required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    a=ap.parse_args(); project=a.project.resolve()
    if a.command=='write-target': print(json.dumps({'target_sha256':write_target(project=project,output=a.output)['canonical_sha256']})); return
    target=json.loads(a.target.read_text(encoding='utf-8')); verify_target(project=project,target=a.target)
    if a.command=='verify-target': print(json.dumps(verify_target(project=project,target=a.target),indent=2)); return
    if a.command=='population-record': _write_json(a.output,run_population_record(selection_seed=a.selection_seed,replicate=a.replicate,population_index=a.population_index,world=a.world,recoding=a.recoding,runtime_dir=a.runtime_dir,target=target)); return
    _write_json(a.output,run_control_record(selection_seed=a.selection_seed,replicate=a.replicate,world=a.world,recoding=a.recoding,integration_arm=a.arm,runtime_dir=a.runtime_dir,target=target))
if __name__=='__main__': main()
