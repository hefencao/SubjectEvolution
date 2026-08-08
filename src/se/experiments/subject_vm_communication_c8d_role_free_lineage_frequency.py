"""COMM-C8d user-local role-free transport-mediated lineage-frequency audit."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any, Iterable
import zipfile

import numpy as np

from .. import __version__
from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_communication_c8b_standing_variation import BOOTSTRAP_NODE, prime_role_free_standing_variation
from .subject_vm_communication_c8c_short_ecological_exposure import _merged_config as _merged_ecological_config
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

TARGET_SCHEMA="se-subject-vm-communication-c8d-role-free-lineage-frequency-target-v1"
SOURCE_SCHEMA="se-subject-vm-communication-c8d-source-v1"
BRANCH_SCHEMA="se-subject-vm-communication-c8d-branch-v1"
STUDY_SCHEMA="se-subject-vm-communication-c8d-study-v1"
STATUS_SCHEMA="se-subject-vm-communication-c8d-status-v1"
PROGRESS_SCHEMA="se-subject-vm-communication-c8d-branch-progress-v1"
ARMS=("intact-role-free","transport-cut-equal-sender-cost")


def load_target(path:str|Path)->dict[str,Any]:
    target_path=Path(path).resolve(); x=json.loads(target_path.read_text(encoding='utf-8'))
    if x.get('schema')!=TARGET_SCHEMA: raise ValueError('unsupported C8d target schema')
    unsigned=dict(x); recorded=str(unsigned.pop('registry_sha256',''))
    if recorded!=_canonical_sha256(unsigned): raise ValueError('C8d target checksum mismatch')
    root=target_path.parent.parent.parent
    for key,item in x['dependencies'].items():
        dep=root/item['path']
        if _sha256_file(dep)!=item['file_sha256']: raise ValueError(f'C8d dependency file changed: {key}')
        payload=json.loads(dep.read_text(encoding='utf-8'))
        if str(payload.get(item['identity_key']))!=str(item['identity']): raise ValueError(f'C8d dependency identity changed: {key}')
    if bool(x['execution']['remote_formal_run_authorized']): raise ValueError('C8d formal run must remain user-local')
    if set(int(v) for v in x['seed_panel']) & {15521,15522,15523,15524,15525,15526,15541,15542,15543,15544,15545,15546}:
        raise ValueError('C8d seed panel overlaps prerequisite evidence')
    replication=x.get('replication_contract')
    if replication is not None:
        original_path=root/str(replication['original_target'])
        original=json.loads(original_path.read_text(encoding='utf-8'))
        unsigned_original=dict(original);recorded_original=str(unsigned_original.pop('registry_sha256',''))
        if recorded_original!=_canonical_sha256(unsigned_original):raise ValueError('C8d replication original target checksum mismatch')
        if recorded_original!=str(replication['original_target_registry_sha256']):raise ValueError('C8d replication original target identity drift')
        if set(int(v) for v in x['seed_panel']) & set(int(v) for v in original['seed_panel']):raise ValueError('C8d replication overlaps original C8d formal sources')
        for key in ('source_contract','merge_contract','transport_cut_contract','pre_registered_structural_axes','turnover_validity','lineage_response_gate'):
            if x[key]!=original[key]:raise ValueError(f'C8d replication changed frozen causal/assessment contract: {key}')
    selection=x.get('selection_contract')
    if selection is not None:
        replication_path=root/str(selection['independent_replication_target'])
        replicated=json.loads(replication_path.read_text(encoding='utf-8'))
        unsigned_replication=dict(replicated);recorded_replication=str(unsigned_replication.pop('registry_sha256',''))
        if recorded_replication!=_canonical_sha256(unsigned_replication):raise ValueError('C8e replication dependency target checksum mismatch')
        if recorded_replication!=str(selection['independent_replication_target_registry_sha256']):raise ValueError('C8e replication dependency target identity drift')
        original_path=root/str(replicated['replication_contract']['original_target'])
        original=json.loads(original_path.read_text(encoding='utf-8'))
        unsigned_original=dict(original);recorded_original=str(unsigned_original.pop('registry_sha256',''))
        if recorded_original!=_canonical_sha256(unsigned_original):raise ValueError('C8e original C8d target checksum mismatch')
        prior=set(int(v) for v in replicated['seed_panel'])|set(int(v) for v in original['seed_panel'])
        if set(int(v) for v in x['seed_panel']) & prior:raise ValueError('C8e selection panel overlaps prior C8d formal sources')
        for key in ('source_contract','merge_contract','transport_cut_contract','pre_registered_structural_axes','turnover_validity','lineage_response_gate'):
            if x[key]!=replicated[key]:raise ValueError(f'C8e changed frozen causal/turnover contract: {key}')
        score=selection['communication_capacity_score'];axes=list(score['axes'])
        registered_axes=[k for k in x['pre_registered_structural_axes'] if k!='axes_descriptive_not_response_selected']
        if axes!=registered_axes:raise ValueError('C8e capacity score must use every preregistered structural axis in registered order')
        if list(score['weights'])!=[1,1,1]:raise ValueError('C8e capacity score weights must remain equal and outcome-independent')
        if not bool(score['higher_is_more_communication_capable']):raise ValueError('C8e capacity score orientation changed')
    return x


def _source_dir(root:Path,seed:int)->Path:return root/'sources'/f'seed_{seed}'
def _branch_dir(root:Path,seed:int,arm:str)->Path:return root/'branches'/f'seed_{seed}'/arm

def _profile(sim:Simulation, founders:np.ndarray)->dict[str,Any]:
    s=sim.subject_vm.storage
    if s is None: raise ValueError('C8d requires Subject VM storage')
    mapping={}; axes={'emission_path_present':0,'signal_action_output_present':0,'signal_input_present':0}
    for row in founders.tolist():
        lineage=int(sim.entities.lineage_id[row]); signal=int(s.node_signal_port[row,BOOTSTRAP_NODE]); target=int(s.node_target_port[row,BOOTSTRAP_NODE]); output=int(s.node_output_port[row,BOOTSTRAP_NODE]); input_port=int(s.node_input_port[row,BOOTSTRAP_NODE])
        flags={'emission_path_present':signal>=0 and target>=0,'signal_action_output_present':output==int(Action.SIGNAL),'signal_input_present':8<=input_port<=10}
        for name,value in flags.items(): axes[name]+=int(value)
        mapping[str(lineage)]={'lineage_id':lineage,'input_port':input_port,'output_port':output,'signal_port':signal,'target_port':target,**flags}
    if len(mapping)!=founders.size: raise ValueError('C8d source founder lineages must be unique')
    return {'founder_lineage_to_structure':mapping,'axis_true_founder_counts':axes,'founder_count':int(founders.size)}


def prepare_source(target_path:str|Path, output_root:str|Path, seed:int, *, overwrite:bool=False)->dict[str,Any]:
    tp=Path(target_path).resolve(); target=load_target(tp); seed=int(seed)
    if seed not in {int(v) for v in target['seed_panel']}: raise ValueError('seed outside C8d formal panel')
    root=Path(output_root).resolve(); d=_source_dir(root,seed); record=d/'source_record.json'
    if record.exists() and not overwrite:return json.loads(record.read_text())
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    cfg=_merged_ecological_config(tp,target,seed)
    sim=Simulation(cfg,d/'runtime',backend='cpu'); founders=np.flatnonzero(sim.entities.alive).astype(np.int32)
    if founders.size!=int(target['initial_population']):raise ValueError('C8d source initial population mismatch')
    bootstrap=prime_role_free_standing_variation(sim.subject_vm,founders,seed=seed,schema=str(target['source_contract']['bootstrap_schema']))
    profile=_profile(sim,founders)
    checkpoint=sim.save_full_checkpoint(d/'shared_source.sechk')
    payload={'schema':SOURCE_SCHEMA,'project_version':__version__,'target_registry_sha256':target['registry_sha256'],'seed':seed,'source_tick':int(sim.tick),'initial_alive':int(founders.size),'checkpoint':checkpoint.relative_to(root).as_posix(),'checkpoint_file_sha256':_sha256_file(checkpoint),'bootstrap':bootstrap,'source_profile':profile,'sender_receiver_roles_assigned':False,'bootstrap_outcome_independent':True}
    payload['source_record_sha256']=_canonical_sha256(payload);_write_json(record,payload);return payload


def prepare_sources(target_path:str|Path,output_root:str|Path,*,overwrite:bool=False,max_workers:int=1)->list[dict[str,Any]]:
    t=load_target(target_path);seeds=[int(v) for v in t['seed_panel']]
    if max_workers<=1:return [prepare_source(target_path,output_root,s,overwrite=overwrite) for s in seeds]
    with ProcessPoolExecutor(max_workers=max_workers) as ex:return list(ex.map(_prepare_source_worker,[(str(Path(target_path).resolve()),str(Path(output_root).resolve()),s,overwrite) for s in seeds]))
def _prepare_source_worker(args:tuple[str,str,int,bool])->dict[str,Any]:return prepare_source(args[0],args[1],args[2],overwrite=args[3])


def _metrics(sim:Simulation, profile:dict[str,Any], received:int, cleared:int)->dict[str,Any]:
    active=np.flatnonzero(sim.entities.alive).astype(np.int32); total=int(active.size); initial=int(profile['founder_count']); generations=sim.entities.generation[active]; lineages=sim.entities.lineage_id[active]
    unique,counts=np.unique(lineages,return_counts=True); lineage_counts={str(int(k)):int(v) for k,v in zip(unique.tolist(),counts.tolist())}
    mapping=profile['founder_lineage_to_structure']; axis_counts={name:0 for name in ('emission_path_present','signal_action_output_present','signal_input_present')}
    for key,count in lineage_counts.items():
        if key not in mapping: raise ValueError(f'C8d living lineage missing source profile: {key}')
        for name in axis_counts: axis_counts[name]+=int(bool(mapping[key][name]))*count
    denom=max(total,1)
    return {'tick':int(sim.tick),'alive':total,'alive_fraction_to_initial':float(total/initial),'births':int(sim.total_births),'deaths':int(sim.total_deaths),'births_per_initial':float(sim.total_births/initial),'living_descendants':int(np.count_nonzero(generations>0)),'living_descendants_per_initial':float(np.count_nonzero(generations>0)/initial),'mean_generation':float(np.mean(generations)) if total else 0.0,'founder_fraction':float(np.count_nonzero(generations==0)/denom),'signal_actions':int(sim.action_counts[Action.SIGNAL]),'received_direct_events':int(received),'transport_cut_pending_messages_cleared':int(cleared),'signal_projection_energy':float(sim.subject_vm.signal_projection_accounting.physical_energy),'target_projection_energy':float(sim.subject_vm.signal_target_projection_accounting.physical_energy),'lineage_counts':lineage_counts,'axis_alive_counts':axis_counts,'axis_alive_frequencies':{k:float(v/denom) for k,v in axis_counts.items()}}


def _branch_progress_path(branch_dir:Path)->Path:
    return branch_dir/'branch_progress.json'


def _save_branch_progress(
    branch_dir:Path, root:Path, sim:Simulation, *, target:dict[str,Any],
    source:dict[str,Any], seed:int, arm:str, received:int, cleared:int,
    records:list[dict[str,Any]],
)->dict[str,Any]:
    checkpoint_dir=branch_dir/'checkpoints';checkpoint_dir.mkdir(parents=True,exist_ok=True)
    checkpoint=sim.save_full_checkpoint(checkpoint_dir/f'checkpoint_{int(sim.tick):08d}.sechk')
    payload={
        'schema':PROGRESS_SCHEMA,
        'project_version':__version__,
        'target_registry_sha256':target['registry_sha256'],
        'source_record_sha256':source['source_record_sha256'],
        'seed':int(seed),'arm':arm,'tick':int(sim.tick),
        'checkpoint':checkpoint.relative_to(root).as_posix(),
        'checkpoint_file_sha256':_sha256_file(checkpoint),
        'received_direct_events':int(received),
        'transport_cut_pending_messages_cleared':int(cleared),
        'checkpoint_records':records,
    }
    payload['progress_sha256']=_canonical_sha256(payload)
    _write_json(_branch_progress_path(branch_dir),payload)
    return payload


def _load_branch_progress(
    branch_dir:Path, root:Path, *, target:dict[str,Any], source:dict[str,Any],
    seed:int, arm:str,
)->dict[str,Any]|None:
    path=_branch_progress_path(branch_dir)
    if not path.is_file():return None
    payload=json.loads(path.read_text(encoding='utf-8'))
    if payload.get('schema')!=PROGRESS_SCHEMA:raise ValueError('unsupported C8d branch progress schema')
    unsigned=dict(payload);recorded=str(unsigned.pop('progress_sha256',''))
    if recorded!=_canonical_sha256(unsigned):raise ValueError('C8d branch progress checksum mismatch')
    if payload.get('target_registry_sha256')!=target['registry_sha256']:raise ValueError('C8d branch progress target drift')
    if payload.get('source_record_sha256')!=source['source_record_sha256']:raise ValueError('C8d branch progress source drift')
    if int(payload.get('seed',-1))!=int(seed) or payload.get('arm')!=arm:raise ValueError('C8d branch progress identity drift')
    tick=int(payload['tick']);registered={int(v) for v in target['checkpoints']}
    if tick not in registered or tick>=int(target['horizon_ticks']):raise ValueError('C8d branch progress is not a resumable registered checkpoint')
    checkpoint=root/str(payload['checkpoint'])
    if not checkpoint.is_file() or _sha256_file(checkpoint)!=payload['checkpoint_file_sha256']:raise ValueError('C8d branch progress checkpoint drift')
    ticks=[int(x['tick']) for x in payload['checkpoint_records']]
    expected=[int(v) for v in target['checkpoints'] if int(v)<=tick]
    if ticks!=expected:raise ValueError('C8d branch progress checkpoint record coverage drift')
    return payload


def run_branch(target_path:str|Path,output_root:str|Path,seed:int,arm:str,*,overwrite:bool=False)->dict[str,Any]:
    tp=Path(target_path).resolve();target=load_target(tp);root=Path(output_root).resolve();seed=int(seed)
    if arm not in ARMS:raise ValueError('unsupported C8d arm')
    source=prepare_source(tp,root,seed,overwrite=False);d=_branch_dir(root,seed,arm);rp=d/'branch_record.json'
    if rp.exists() and not overwrite:return json.loads(rp.read_text())
    if overwrite and d.exists():shutil.rmtree(d)
    d.mkdir(parents=True,exist_ok=True)
    source_checkpoint=root/source['checkpoint']
    if _sha256_file(source_checkpoint)!=source['checkpoint_file_sha256']:raise ValueError('C8d shared source checkpoint drift')

    progress=_load_branch_progress(d,root,target=target,source=source,seed=seed,arm=arm) if not overwrite else None
    if progress is None:
        # An interruption before the first registered checkpoint has no accepted
        # resumable state; restart deterministically from the immutable paired source.
        for child in list(d.iterdir()):
            if child.name!='branch_record.json':
                if child.is_dir():shutil.rmtree(child)
                else:child.unlink()
        sim=Simulation.from_checkpoint(source_checkpoint,d/'runtime',backend='cpu',until_tick=int(target['horizon_ticks']))
        received=0;cleared=0;records=[]
    else:
        resume_checkpoint=root/str(progress['checkpoint'])
        sim=Simulation.from_checkpoint(
            resume_checkpoint,d/f"runtime_resume_{int(progress['tick']):08d}",
            backend='cpu',until_tick=int(target['horizon_ticks'])
        )
        received=int(progress['received_direct_events'])
        cleared=int(progress['transport_cut_pending_messages_cleared'])
        records=list(progress['checkpoint_records'])

    checkpoints={int(v) for v in target['checkpoints']}
    def observer(runtime:Simulation,stats:Any|None)->None:
        nonlocal received,cleared,records
        if stats is None:return
        info=runtime.last_information
        if info is not None and info.received_signal_events is not None:received+=int(info.received_signal_events.size)
        if arm=='transport-cut-equal-sender-cost':
            cleared+=sum(int(batch.source_ids.size) for batch in runtime.information.pending_messages)
            runtime.information.pending_messages.clear()
        if int(runtime.tick) in checkpoints and (not records or int(records[-1]['tick'])<int(runtime.tick)):
            records.append(_metrics(runtime,source['source_profile'],received,cleared))
            if int(runtime.tick)<int(target['horizon_ticks']):
                _save_branch_progress(
                    d,root,runtime,target=target,source=source,seed=seed,arm=arm,
                    received=received,cleared=cleared,records=records,
                )
    sim.run(until_tick=int(target['horizon_ticks']),tick_observer=observer)
    if [int(x['tick']) for x in records]!=[int(v) for v in target['checkpoints']]:raise ValueError('C8d checkpoint coverage incomplete')
    payload={'schema':BRANCH_SCHEMA,'project_version':__version__,'target_registry_sha256':target['registry_sha256'],'seed':seed,'arm':arm,'source_record_sha256':source['source_record_sha256'],'checkpoint_records':records,'final_metrics':records[-1],'study_only_transport_cut':arm=='transport-cut-equal-sender-cost','sender_receiver_roles_assigned':False,'communication_reward_or_value_added':False,'random_stream_modified':False}
    payload['branch_record_sha256']=_canonical_sha256(payload);_write_json(rp,payload);return payload

def _run_branch_worker(args:tuple[str,str,int,str,bool])->dict[str,Any]:return run_branch(args[0],args[1],args[2],args[3],overwrite=args[4])
def run_all(target_path:str|Path,output_root:str|Path,*,max_workers:int=1,overwrite:bool=False)->list[dict[str,Any]]:
    t=load_target(target_path);jobs=[(str(Path(target_path).resolve()),str(Path(output_root).resolve()),int(s),a,overwrite) for s in t['seed_panel'] for a in ARMS]
    if max_workers<=1:return [_run_branch_worker(j) for j in jobs]
    with ProcessPoolExecutor(max_workers=max_workers) as ex:return list(ex.map(_run_branch_worker,jobs))


def _validate_record(path:Path,schema:str,sha_key:str,target_sha:str)->dict[str,Any]:
    x=json.loads(path.read_text());
    if x.get('schema')!=schema or x.get('target_registry_sha256')!=target_sha:raise ValueError(f'invalid C8d record: {path}')
    unsigned=dict(x);recorded=str(unsigned.pop(sha_key,''))
    if recorded!=_canonical_sha256(unsigned):raise ValueError(f'C8d record checksum mismatch: {path}')
    return x

def status(target_path:str|Path,output_root:str|Path)->dict[str,Any]:
    t=load_target(target_path);root=Path(output_root).resolve();missing=[];invalid=[];complete=0
    for seed in [int(v) for v in t['seed_panel']]:
        sp=_source_dir(root,seed)/'source_record.json'
        if not sp.exists():missing.append(sp.relative_to(root).as_posix())
        else:
            try:_validate_record(sp,SOURCE_SCHEMA,'source_record_sha256',t['registry_sha256'])
            except Exception as e:invalid.append({'path':sp.relative_to(root).as_posix(),'error':str(e)})
        for arm in ARMS:
            rp=_branch_dir(root,seed,arm)/'branch_record.json'
            if not rp.exists():missing.append(rp.relative_to(root).as_posix())
            else:
                try:_validate_record(rp,BRANCH_SCHEMA,'branch_record_sha256',t['registry_sha256']);complete+=1
                except Exception as e:invalid.append({'path':rp.relative_to(root).as_posix(),'error':str(e)})
    result={'schema':STATUS_SCHEMA,'target_registry_sha256':t['registry_sha256'],'expected_branches':len(t['seed_panel'])*len(ARMS),'complete_branches':complete,'missing':missing,'invalid':invalid,'ready_to_assemble':complete==len(t['seed_panel'])*len(ARMS) and not missing and not invalid};_write_json(root/'status.json',result);return result

def assemble(target_path:str|Path,output_root:str|Path,output:str|Path)->dict[str,Any]:
    t=load_target(target_path);root=Path(output_root).resolve();st=status(target_path,root)
    if not st['ready_to_assemble']:raise RuntimeError('C8d panel incomplete')
    sources=[_validate_record(_source_dir(root,int(s))/'source_record.json',SOURCE_SCHEMA,'source_record_sha256',t['registry_sha256']) for s in t['seed_panel']]
    branches=[_validate_record(_branch_dir(root,int(s),a)/'branch_record.json',BRANCH_SCHEMA,'branch_record_sha256',t['registry_sha256']) for s in t['seed_panel'] for a in ARMS]
    report={'schema':STUDY_SCHEMA,'project_version':__version__,'target_registry_sha256':t['registry_sha256'],'source_records':sources,'branch_records':branches,'sender_receiver_roles_assigned':False,'communication_reward_or_value_added':False,'response_conditioned_lineage_selection_used':False,'natural_selection_claim_authorized':False,'language_claim_authorized':False}
    report['study_sha256']=_canonical_sha256(report);_write_json(Path(output),report);return report

def pack_final(target_path:str|Path,result_root:str|Path,output:str|Path)->dict[str,Any]:
    t=load_target(target_path);root=Path(result_root).resolve();required=['status.json','study_report.json','summary.md','assessment.json'];missing=[n for n in required if not (root/n).is_file()]
    if missing:raise FileNotFoundError(f'C8d final package missing files: {missing}')
    st=json.loads((root/'status.json').read_text());study=json.loads((root/'study_report.json').read_text());assessment=json.loads((root/'assessment.json').read_text())
    if not st.get('ready_to_assemble'):raise ValueError('C8d status not ready')
    if study.get('target_registry_sha256')!=t['registry_sha256'] or assessment.get('target_registry_sha256')!=t['registry_sha256']:raise ValueError('C8d final target identity mismatch')
    manifest={'schema':'se-subject-vm-communication-c8e-final-bundle-v1' if t.get('selection_contract') else 'se-subject-vm-communication-c8d-final-bundle-v1','project_version':__version__,'target_registry_sha256':t['registry_sha256'],'study_sha256':study['study_sha256'],'assessment_sha256':assessment['assessment_sha256'],'assessment_passed':bool(assessment['passed']),'files':[]}
    for n in required:
        data=(root/n).read_bytes();manifest['files'].append({'path':n,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    manifest['manifest_sha256']=_canonical_sha256(manifest);dest=Path(output).resolve();dest.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n in required:z.write(root/n,arcname=n)
        z.writestr('RESULT_BUNDLE_MANIFEST.json',json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return {'output':str(dest),'output_sha256':_sha256_file(dest),'manifest_sha256':manifest['manifest_sha256'],'assessment_passed':manifest['assessment_passed']}

def smoke(target_path:str|Path,output_root:str|Path,*,overwrite:bool=False)->dict[str,Any]:
    tp=Path(target_path).resolve();t=load_target(tp);seed=int(t['execution']['smoke_seed']);root=Path(output_root).resolve()
    if root.exists():
        if not overwrite:raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True); cfg=_merged_ecological_config(tp,{**t,'horizon_ticks':32,'initial_population':256},seed);sim=Simulation(cfg,root/'runtime',backend='cpu');rows=np.flatnonzero(sim.entities.alive).astype(np.int32);prime_role_free_standing_variation(sim.subject_vm,rows,seed=seed,schema=str(t['source_contract']['bootstrap_schema']))
    received=0
    def observer(runtime:Simulation,stats:Any|None)->None:
        nonlocal received
        if stats is not None and runtime.last_information is not None and runtime.last_information.received_signal_events is not None:received+=int(runtime.last_information.received_signal_events.size)
    sim.run(until_tick=32,tick_observer=observer);r={'schema':'se-subject-vm-communication-c8d-smoke-v1','formal_evidence':False,'seed':seed,'tick':int(sim.tick),'alive':int(np.count_nonzero(sim.entities.alive)),'signal_actions':int(sim.action_counts[Action.SIGNAL]),'received_direct_events':received};_write_json(root/'smoke_report.json',r);return r

def main()->None:
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
    for name in ('verify-target','prepare-sources','run-all','status','assemble','pack-final','smoke'):
        q=sub.add_parser(name);q.add_argument('--target',required=True)
        if name not in ('verify-target',):q.add_argument('--output-root',required=True)
        if name in ('prepare-sources','run-all'):q.add_argument('--max-workers',type=int,default=1);q.add_argument('--overwrite',action='store_true')
        if name=='assemble':q.add_argument('--output',required=True)
        if name=='pack-final':q.add_argument('--output',required=True)
        if name=='smoke':q.add_argument('--overwrite',action='store_true')
    a=p.parse_args()
    if a.command=='verify-target':print(json.dumps({'passed':True,'registry_sha256':load_target(a.target)['registry_sha256']},ensure_ascii=False));return
    if a.command=='prepare-sources':r=prepare_sources(a.target,a.output_root,max_workers=a.max_workers,overwrite=a.overwrite)
    elif a.command=='run-all':r=run_all(a.target,a.output_root,max_workers=a.max_workers,overwrite=a.overwrite)
    elif a.command=='status':r=status(a.target,a.output_root)
    elif a.command=='assemble':r=assemble(a.target,a.output_root,a.output)
    elif a.command=='pack-final':r=pack_final(a.target,a.output_root,a.output)
    else:r=smoke(a.target,a.output_root,overwrite=a.overwrite)
    print(json.dumps(r if isinstance(r,dict) else {'count':len(r)},ensure_ascii=False))
if __name__=='__main__':main()
