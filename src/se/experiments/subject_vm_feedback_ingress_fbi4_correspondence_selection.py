"""FB-I4 fixed-scaffold intact-vs-shuffled feedback correspondence selection."""
from __future__ import annotations
import argparse, hashlib, json, zipfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import numpy as np
from .. import __version__
from ..cfg import load_config
from ..runtime.sim import Simulation
from .subject_vm_feedback_ingress_fbi3_ecological_turnover import (
    Parameters as I3Parameters, _base_config, _apply_branch_config,
    _prepare_source, _feedback_path_metrics,
    _sha256_file, _canonical_sha256, _write_json,
)
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

STUDY_SCHEMA='se-subject-vm-feedback-ingress-fbi4-correspondence-selection-study-v1'
RECORD_SCHEMA='se-subject-vm-feedback-ingress-fbi4-correspondence-selection-seed-record-v1'
SEEDS=(193791241,2664560,1474800146,1717902167,1619869633,704170868,763649203,2122242425)
ARMS=('intact-feedback-correspondence','shuffled-feedback-correspondence')
FB_I3_STUDY_SHA='c3de158487a4a4e358d1b5aef4061884626e80eeb9d6676d9849c517eed6a281'
TURNOVER_SOURCE_SHA='8d22e5c5dab1298ace2af582c3710fc89098fc65a0dc914325de9634a6df4cff'
SUBJECT_BASE_SHA='89bba7e45ab9d33390aa5e38f795282b2fcce60ec06c7d3b157b10b606e236a0'

def _derived_seeds()->tuple[int,...]:
    values=[]
    for index in range(8):
        digest=hashlib.sha256(f'{FB_I3_STUDY_SHA}|FB-I4|selection-seed|{index}'.encode('utf-8')).digest()
        values.append(int.from_bytes(digest[:4],'big') & 0x7fffffff)
    return tuple(values)

if SEEDS != _derived_seeds():
    raise RuntimeError('FB-I4 frozen seed list does not match its registered derivation')

def _contribution_rate(contribution_units:int, activated_rows:int)->float:
    return float(int(contribution_units)/max(int(activated_rows),1))

@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int,...]=SEEDS
    source_ticks:int=1
    branch_ticks:int=1920
    checkpoints:tuple[int,...]=(480,960,1440,1920)
    initial_population:int=128
    minimum_alive:int=64
    selection_required_sources:int=7
    def validate(self):
        if self.seeds!=SEEDS or self.branch_ticks!=1920 or self.checkpoints!=(480,960,1440,1920): raise ValueError('FB-I4 frozen panel changed')
        if self.initial_population!=128 or self.minimum_alive!=64 or self.selection_required_sources!=7: raise ValueError('FB-I4 frozen gate changed')

def _i3p()->I3Parameters: return I3Parameters()

def _source(base:Any,seed:int,root:Path,p:Parameters)->dict[str,Any]:
    # Reuse the already-qualified FB-I3 source constructor verbatim so FB-I4
    # retains the matched no-Subject-VM zero-path neutrality proof rather than
    # weakening source preparation merely because the chronic panel is larger.
    source = _prepare_source(base, seed=int(seed), output=root, p=_i3p())
    if not all(bool(value) for value in source["source_neutrality"].values()):
        raise RuntimeError('FB-I4 inherited source-neutrality check failed')
    return source

def _arm(checkpoint:str,arm:str,root:str,p:Parameters)->dict[str,Any]:
    sim=Simulation.from_checkpoint(Path(checkpoint),Path(root),backend='cpu',until_tick=p.source_ticks+p.branch_ticks)
    _apply_branch_config(sim,physical=True,p=_i3p())
    if arm==ARMS[1]: sim.apply_intervention('shuffle-subject-vm-feedback-correspondence')
    start_contrib=int(sim.subject_vm.activation_accounting.feedback_ingress_contribution_units)
    start_activated_rows=int(sim.subject_vm.feedback_ingress_accounting.activated_rows)
    records=[]
    for _ in range(p.branch_ticks):
        sim.step(); elapsed=sim.tick-p.source_ticks
        if elapsed in p.checkpoints:
            active=np.flatnonzero(sim.entities.alive); fb=_feedback_path_metrics(sim)
            frac=float(fb['subjects_with_active_feedback_path']/max(active.size,1))
            contrib=int(sim.subject_vm.activation_accounting.feedback_ingress_contribution_units)-start_contrib
            activated_rows=int(sim.subject_vm.feedback_ingress_accounting.activated_rows)-start_activated_rows
            records.append({'tick':int(elapsed),'alive':int(active.size),'active_subject_fraction':frac,'active_paths_total':fb['active_feedback_paths_total'],'feedback_contribution_units':contrib,'feedback_activated_rows':activated_rows,'contribution_rate':_contribution_rate(contrib,activated_rows)})
    eligible=int(sim.subject_vm_feedback_correspondence_eligible_rows_total); perm=int(sim.subject_vm_feedback_correspondence_permuted_rows_total); fixed=int(sim.subject_vm_feedback_correspondence_fixed_points_total)
    manipulation=(arm==ARMS[0] and eligible==perm==fixed==0) or (arm==ARMS[1] and eligible>0 and perm==eligible and fixed==0)
    return {'arm':arm,'checkpoint_records':records,'minimum_alive_met':all(r['alive']>=p.minimum_alive for r in records),'manipulation_exact':manipulation,'shuffle_eligible_rows':eligible,'shuffle_permuted_rows':perm,'shuffle_fixed_points':fixed,'state_sha256':_state(sim)}

def _state(sim):
    import hashlib
    h=hashlib.sha256(); h.update(sim.entities.alive.tobytes()); h.update(sim.entities.entity_id.tobytes()); h.update(sim.entities.energy.tobytes()); h.update(sim.subject_vm.storage.node_feedback_port.tobytes()); h.update(sim.subject_vm.storage.node_feedback_gate.tobytes()); return h.hexdigest()

def run_study(turnover_config:str|Path,subject_base_config:str|Path,*,output_dir:str|Path,overwrite=False)->dict[str,Any]:
    p=Parameters(); p.validate(); root=Path(output_dir).resolve(); _prepare_output(root,overwrite=overwrite)
    merged=root/'merged_source_config.json'; base=_base_config(Path(turnover_config),Path(subject_base_config),merged,_i3p())
    sources={}
    with ProcessPoolExecutor(max_workers=8) as ex:
        fut={s:ex.submit(_source,base,s,root/f'seed_{s}',p) for s in p.seeds}; sources={s:f.result() for s,f in fut.items()}
    results={}
    with ProcessPoolExecutor(max_workers=16) as ex:
        fut={(s,a):ex.submit(_arm,sources[s]['checkpoint'],a,str(root/f'seed_{s}'/a),p) for s in p.seeds for a in ARMS}; results={k:f.result() for k,f in fut.items()}
    records=[]; final_pos=0; repeated_pos=0; contrib_pos=0; valid=0
    for s in p.seeds:
        ia,sa=results[(s,ARMS[0])],results[(s,ARMS[1])]
        shifts=[]; cshifts=[]
        for x,y in zip(ia['checkpoint_records'],sa['checkpoint_records'],strict=True): shifts.append(x['active_subject_fraction']-y['active_subject_fraction']); cshifts.append(x['contribution_rate']-y['contribution_rate'])
        seed_valid=ia['minimum_alive_met'] and sa['minimum_alive_met'] and ia['manipulation_exact'] and sa['manipulation_exact']
        valid+=int(seed_valid); final_pos+=int(seed_valid and shifts[-1]>0); repeated_pos+=int(seed_valid and sum(v>0 for v in shifts)>=2); contrib_pos+=int(seed_valid and cshifts[-1]>0)
        rec={'schema':RECORD_SCHEMA,'seed':s,'source':sources[s],'arms':{ARMS[0]:ia,ARMS[1]:sa},'active_subject_fraction_shifts':shifts,'contribution_rate_shifts':cshifts,'seed_valid':seed_valid}; rec['record_sha256']=_canonical_sha256(rec); _write_json(root/f'seed_{s}'/'seed_record.json',rec); records.append(rec)
    qualified=valid==8 and final_pos>=7 and repeated_pos>=7 and contrib_pos>=7
    report={'schema':STUDY_SCHEMA,'project_version':__version__,'parameters':asdict(p),'arms':list(ARMS),'fb_i3_prerequisite_study_sha256':FB_I3_STUDY_SHA,'seed_records':records,'valid_seed_count':valid,'final_positive_seed_count':final_pos,'repeated_positive_seed_count':repeated_pos,'final_contribution_positive_seed_count':contrib_pos,'qualified':qualified,'selection_claim_authorized':qualified,'reinforcement_learning_claim_authorized':False,'general_graph_topology_evolution_authorized':False,'next_boundary_if_qualified':'structure-only common-garden plus acute correspondence shuffle'}; report['study_sha256']=_canonical_sha256(report); _write_json(root/'study_report.json',report); return report

def verify_target(path:str|Path)->dict[str,Any]:
    t=json.loads(Path(path).read_text()); p=Parameters(); p.validate()
    turnover=Path(t['turnover_source_config']); subject_base=Path(t['subject_base_config'])
    checks={
        'schema':t.get('schema')=='se-subject-vm-feedback-ingress-fbi4-correspondence-selection-target-v1',
        'status':t.get('status')=='PREREGISTERED',
        'seeds':tuple(t.get('seeds',()))==p.seeds==_derived_seeds(),
        'seed_index_origin':t.get('seed_derivation_index_range')=='0..7',
        'arms':tuple(t.get('arms',()))==ARMS,
        'horizon':t.get('branch_ticks')==p.branch_ticks and tuple(t.get('checkpoints',()))==p.checkpoints,
        'prerequisite':t.get('fb_i3_study_sha256')==FB_I3_STUDY_SHA,
        'turnover_source':t.get('turnover_source_config_sha256')==TURNOVER_SOURCE_SHA==_sha256_file(turnover),
        'subject_base':t.get('subject_base_config_sha256')==SUBJECT_BASE_SHA==_sha256_file(subject_base),
        'selection_gate':t.get('selection_gate',{}).get('minimum_sources_with_positive_final_path_prevalence_shift')==p.selection_required_sources
            and t.get('selection_gate',{}).get('minimum_sources_with_positive_path_prevalence_shift_at_two_or_more_checkpoints')==p.selection_required_sources
            and t.get('selection_gate',{}).get('minimum_sources_with_positive_final_contribution_rate_shift')==p.selection_required_sources
            and t.get('selection_gate',{}).get('positive_shift_epsilon')==0.0,
    }
    return {'passed':all(checks.values()),'checks':checks}

def pack_results(target,output_root,output):
    root=Path(output_root); report=json.loads((root/'study_report.json').read_text()); files=[(Path(target),Path(target).name),(root/'study_report.json','study_report.json')]
    for s in SEEDS: files.append((root/f'seed_{s}'/'seed_record.json',f'seed_{s}/seed_record.json'))
    manifest={'schema':'se-subject-vm-feedback-ingress-fbi4-result-bundle-v1','study_sha256':report['study_sha256'],'qualified':report['qualified'],'files':{arc:_sha256_file(p) for p,arc in files}}; out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for p,arc in files:z.write(p,arcname=arc)
        z.writestr('RESULT_BUNDLE_MANIFEST.json',json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return out

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    for name in ('verify-target','run','status','pack-results'):
        sp=sub.add_parser(name); sp.add_argument('--target',required=True)
        if name!='verify-target': sp.add_argument('--output-root',required=True)
        if name=='run': sp.add_argument('--overwrite',action='store_true')
        if name=='pack-results': sp.add_argument('--output',required=True)
    a=ap.parse_args(); target=json.loads(Path(a.target).read_text())
    if a.cmd=='verify-target': r=verify_target(a.target); print(json.dumps(r)); raise SystemExit(0 if r['passed'] else 2)
    if a.cmd=='run': r=run_study(target['turnover_source_config'],target['subject_base_config'],output_dir=a.output_root,overwrite=a.overwrite); print(json.dumps({'study_sha256':r['study_sha256'],'qualified':r['qualified']})); return
    if a.cmd=='status':
        p=Path(a.output_root)/'study_report.json'; print(json.dumps({'complete':p.exists(),**(json.loads(p.read_text()) if p.exists() else {})},default=str)); return
    print(pack_results(a.target,a.output_root,a.output))
if __name__=='__main__': main()
