"""SG-47 formal selection bridge for qualified ThoughtEvent attribution.

This module keeps the already-frozen F1-v16 shared-world matched-lineage owner
and its formal selection scale/gate.  The only integrated capability is SG-44's
already-existing ThoughtEvent trace/recall substrate on the existing F1 eight-
node scaffold.  No node/layer, prediction/generalization/topology substrate,
probe fitness, causal selector, reward/value input or F1 ecology parameter is
added.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from . import catalytic_feedback_network_incubation_f1 as f1
from . import catalytic_feedback_network_incubation_f1_within_world_selection as f1_shared
from . import subject_vm_thought_attribution_catalytic_selection_bridge_sg47 as sg47
from .subject_vm_short_paired_study import _write_json

STAGE="SG-47-FORMAL"
TARGET_SCHEMA="se-subject-vm-thought-attribution-catalytic-selection-bridge-sg47-formal-target-v1"
REPORT_SCHEMA="se-subject-vm-thought-attribution-catalytic-selection-bridge-sg47-formal-report-v1"
ASSESSMENT_SCHEMA="se-subject-vm-thought-attribution-catalytic-selection-bridge-sg47-formal-assessment-v1"
EXECUTION_SCHEMA="se-subject-vm-thought-attribution-catalytic-selection-bridge-sg47-formal-execution-v1"
THOUGHT_MODES=sg47.THOUGHT_MODES

@dataclass(frozen=True)
class FormalScale:
    founders:int=512
    max_entities:int=1536
    cycles:int=1024
    objects_per_cycle:int=256
    experience_density_multiplier:int=2
    material_per_channel_per_object:float=0.0125
    thought_capacity:int=16
    thought_retention_ticks:int=8
    token_port:int=0

    def validate(self)->None:
        if (self.founders,self.max_entities,self.cycles)!=(512,1536,1024):
            raise ValueError("SG-47 formal must reuse F1-v16 512-founder/1024-cycle scale")
        if (self.objects_per_cycle,self.experience_density_multiplier,self.material_per_channel_per_object)!=(256,2,0.0125):
            raise ValueError("SG-47 formal must reuse F1-v16 experience-density-2 material flux")
        if (self.thought_capacity,self.thought_retention_ticks,self.token_port)!=(16,8,0):
            raise ValueError("SG-47 ThoughtEvent structure changed")

    def f1(self)->f1.Parameters:
        p=replace(
            f1.Parameters(),
            founders=self.founders,max_entities=self.max_entities,cycles=self.cycles,
            objects_per_cycle=self.objects_per_cycle,
            experience_density_multiplier=self.experience_density_multiplier,
            material_per_channel_per_object=self.material_per_channel_per_object,
        )
        p.validate();return p

@dataclass(frozen=True)
class FormalCriteria:
    minimum_positive_final_alive_sources:int=6
    minimum_positive_cumulative_birth_sources:int=6
    minimum_positive_birth_pair_win_sources:int=6
    require_positive_final_alive_median:bool=True
    require_positive_cumulative_birth_median:bool=True
    require_positive_birth_pair_win_median:bool=True
    content_uplift_minimum_positive_final_alive_sources:int=6
    content_uplift_minimum_positive_cumulative_birth_sources:int=6
    content_uplift_minimum_positive_birth_pair_win_sources:int=6
    content_uplift_require_positive_final_alive_median:bool=True
    content_uplift_require_positive_cumulative_birth_median:bool=True
    content_uplift_require_positive_birth_pair_win_median:bool=True

    def validate(self)->None:
        expected=(6,6,6,True,True,True,6,6,6,True,True,True)
        got=(
            self.minimum_positive_final_alive_sources,self.minimum_positive_cumulative_birth_sources,self.minimum_positive_birth_pair_win_sources,
            self.require_positive_final_alive_median,self.require_positive_cumulative_birth_median,self.require_positive_birth_pair_win_median,
            self.content_uplift_minimum_positive_final_alive_sources,self.content_uplift_minimum_positive_cumulative_birth_sources,self.content_uplift_minimum_positive_birth_pair_win_sources,
            self.content_uplift_require_positive_final_alive_median,self.content_uplift_require_positive_cumulative_birth_median,self.content_uplift_require_positive_birth_pair_win_median,
        )
        if got!=expected: raise ValueError("SG-47 formal criteria must reuse F1-v16 6/8 directional gate for identity and content uplift")


def _sha256_file(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as fh:
        for block in iter(lambda:fh.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def _thought_parameters(scale:FormalScale)->sg47.Parameters:
    # SG47 Parameters.validate intentionally describes the small development
    # panel, so only the ThoughtEvent structure fields are consumed here.
    return replace(
        sg47.Parameters(), founders=scale.founders,max_entities=scale.max_entities,cycles=scale.cycles,
        thought_capacity=scale.thought_capacity,thought_retention_ticks=scale.thought_retention_ticks,token_port=scale.token_port,
    )


def run_world_with_parameters(*,seed:int,thought_mode:str,output_root:Path,f1_p:f1.Parameters,thought_p:sg47.Parameters)->dict[str,Any]:
    """Reuse the exact F1-v16 shared-world owner with SG47 Thought substrate."""
    f1_p.validate()
    original_cfg=f1_shared._formal_cfg
    original_prime=f1_shared._prime_learning_standing_variation
    original_snapshot=f1_shared._cohort_snapshot
    install_audit:dict[str,Any]={}
    thought_observer:dict[str,Any]={}

    def cfg_wrapper(*,seed:int,p):
        return sg47._cfg_from_base(original_cfg,seed=seed,f1_p=p,sg47_p=thought_p,mode=thought_mode)

    def prime_wrapper(sim,rows,*,seed:int,p):
        result=original_prime(sim,rows,seed=seed,p=p)
        install_audit.update(sg47._install_role_free_thought_path(sim,rows,seed=seed,p=thought_p))
        return result

    def snapshot_wrapper(sim,lineage_to_cohort):
        out=original_snapshot(sim,lineage_to_cohort)
        thought_observer['thought_event_accounting']=asdict(sim.subject_vm.thought_event_accounting)
        thought_observer['thought_recall_accounting']=asdict(sim.subject_vm.thought_event_recall_accounting)
        arena=sim.subject_vm.thought_event_arena
        thought_observer['living_thought_events']=0 if arena is None else int(np.sum(arena.event_count[np.flatnonzero(sim.entities.alive)]))
        return out

    f1_shared._formal_cfg=cfg_wrapper
    f1_shared._prime_learning_standing_variation=prime_wrapper
    f1_shared._cohort_snapshot=snapshot_wrapper
    try:
        result=f1_shared._run_world(seed=seed,output_root=output_root,p=f1_p)
    finally:
        f1_shared._formal_cfg=original_cfg
        f1_shared._prime_learning_standing_variation=original_prime
        f1_shared._cohort_snapshot=original_snapshot
    result['sg47']={
        'thought_mode':thought_mode,
        'thought_path_installation':install_audit,
        'final_thought_event_accounting':thought_observer.get('thought_event_accounting',{}),
        'final_thought_recall_accounting':thought_observer.get('thought_recall_accounting',{}),
        'final_living_thought_events':int(thought_observer.get('living_thought_events',0)),
        'shared_world_matched_lineage_owner':True,
        'adds_network_nodes_or_layers':False,
        'uses_probe_fitness':False,
        'uses_causal_selector':False,
        'changes_f1_seed_density_horizon_or_threshold':False,
    }
    return result


def run_formal_world(*,seed:int,thought_mode:str,output_root:Path,scale:FormalScale=FormalScale())->dict[str,Any]:
    scale.validate()
    return run_world_with_parameters(seed=seed,thought_mode=thought_mode,output_root=output_root,f1_p=scale.f1(),thought_p=_thought_parameters(scale))


def _mechanism_healthy(record:dict[str,Any])->bool:
    hard=record['hard_mechanism_gate']
    thought=record['sg47']
    return bool(
        all(bool(v) for v in hard.values())
        and int(thought['final_thought_event_accounting'].get('emitted_events',0))>0
        and int(thought['final_thought_recall_accounting'].get('selected_events',0))>0
        and thought['thought_path_installation'].get('one_path_per_subject') is True
        and thought['shared_world_matched_lineage_owner'] is True
    )


def _selection_summary(values:list[dict[str,int]])->dict[str,Any]:
    alive=np.asarray([int(v['final_alive']) for v in values],dtype=np.float64)
    births=np.asarray([int(v['births']) for v in values],dtype=np.float64)
    pair=np.asarray([int(v['birth_pair_wins']) for v in values],dtype=np.float64)
    return {
        'positive_final_alive_sources':int(np.count_nonzero(alive>0)),
        'positive_cumulative_birth_sources':int(np.count_nonzero(births>0)),
        'positive_birth_pair_win_sources':int(np.count_nonzero(pair>0)),
        'final_alive_median':float(np.median(alive)),
        'cumulative_birth_median':float(np.median(births)),
        'birth_pair_win_median':float(np.median(pair)),
        'final_alive_sum':int(np.sum(alive)),
        'cumulative_birth_sum':int(np.sum(births)),
        'birth_pair_win_sum':int(np.sum(pair)),
    }


def verify_target(*,target_path:Path,project_root:Path=Path('.'))->dict[str,Any]:
    target=json.loads(target_path.read_text(encoding='utf-8'))
    if target.get('schema')!=TARGET_SCHEMA: raise ValueError('SG-47 formal target schema mismatch')
    seeds=tuple(int(v) for v in target['formal_seeds'])
    if len(seeds)!=8 or len(set(seeds))!=8 or any(v in sg47.DEVELOPMENT_SEEDS for v in seeds):
        raise ValueError('SG-47 formal requires eight unique development-disjoint seeds')
    scale=FormalScale(**target['scale']);scale.validate()
    criteria=FormalCriteria(**target['criteria']);criteria.validate()
    paths={
      'formal_source_sha256':project_root/'src/se/experiments/subject_vm_thought_attribution_catalytic_selection_bridge_formal_sg47.py',
      'sg47_development_source_sha256':project_root/'src/se/experiments/subject_vm_thought_attribution_catalytic_selection_bridge_sg47.py',
      'sg47_development_v2_sha256':project_root/'studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/development_v2_shared_world_report.json',
      'sg47_route_audit_sha256':project_root/'studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/route_audit.json',
      'f1_v16_target_sha256':project_root/'studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V16_SHARED_WORLD_SELECTION_TARGET.json',
      'f1_v16_assessment_sha256':project_root/'studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V16_SHARED_WORLD_SELECTION_ASSESSMENT.json',
      'sg44_assessment_sha256':project_root/'studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/formal/formal_assessment.json',
      'sg46_development_sha256':project_root/'studies/d1z_subject_vm_heritable_attribution_capacity_variation_sg46_v1/development/development_report.json',
    }
    checked={}
    for key,path in paths.items():
        actual=_sha256_file(path)
        if target['bindings'].get(key)!=actual: raise ValueError(f'SG-47 formal target binding mismatch: {key}')
        checked[key]=actual
    return {'passed':True,'target_sha256':_sha256_file(target_path),'formal_seed_count':8,'expected_worlds':16,'bindings':checked}


def _load_records(*,record_dir:Path,seeds:tuple[int,...])->dict[tuple[int,str],dict[str,Any]]:
    records={}; expected=set()
    for seed in seeds:
        for mode in THOUGHT_MODES:
            key=(seed,mode);expected.add(f'{seed}__{mode}')
            path=record_dir/f'{seed}__{mode}.json'
            if not path.is_file(): raise RuntimeError(f'missing SG-47 formal record {path.name}')
            d=json.loads(path.read_text(encoding='utf-8'))
            if int(d['seed'])!=seed or d['sg47']['thought_mode']!=mode: raise RuntimeError(f'SG-47 formal record identity mismatch {path.name}')
            records[key]=d
    extra={p.stem for p in record_dir.glob('*.json')}-expected
    if extra: raise RuntimeError(f'unexpected SG-47 formal records: {sorted(extra)[:4]}')
    return records


def assemble_formal(*,target_path:Path,record_dir:Path,output_root:Path,project_root:Path=Path('.'))->tuple[dict[str,Any],dict[str,Any],dict[str,Any]]:
    verification=verify_target(target_path=target_path,project_root=project_root)
    target=json.loads(target_path.read_text(encoding='utf-8'))
    seeds=tuple(int(v) for v in target['formal_seeds']);criteria=FormalCriteria(**target['criteria'])
    records=_load_records(record_dir=record_dir,seeds=seeds)
    sources=[];identity_values=[];zero_values=[];uplift_values=[]
    for seed in seeds:
        identity=records[(seed,'identity')]; zero=records[(seed,'zero-content-control')]
        ic=identity['selection_contrast'];zc=zero['selection_contrast']
        iv={'final_alive':int(ic['intact_minus_cut_final_alive']),'births':int(ic['intact_minus_cut_cumulative_births']),'birth_pair_wins':int(ic['intact_minus_cut_birth_pair_wins'])}
        zv={'final_alive':int(zc['intact_minus_cut_final_alive']),'births':int(zc['intact_minus_cut_cumulative_births']),'birth_pair_wins':int(zc['intact_minus_cut_birth_pair_wins'])}
        uv={k:int(iv[k]-zv[k]) for k in iv}
        identity_values.append(iv);zero_values.append(zv);uplift_values.append(uv)
        sources.append({'seed':seed,'mechanism_healthy':_mechanism_healthy(identity) and _mechanism_healthy(zero),'identity_selection':iv,'zero_content_selection':zv,'content_uplift':uv})
    identity_summary=_selection_summary(identity_values);zero_summary=_selection_summary(zero_values);uplift_summary=_selection_summary(uplift_values)
    identity_pass=bool(
        identity_summary['positive_final_alive_sources']>=criteria.minimum_positive_final_alive_sources
        and identity_summary['positive_cumulative_birth_sources']>=criteria.minimum_positive_cumulative_birth_sources
        and identity_summary['positive_birth_pair_win_sources']>=criteria.minimum_positive_birth_pair_win_sources
        and identity_summary['final_alive_median']>0 and identity_summary['cumulative_birth_median']>0 and identity_summary['birth_pair_win_median']>0
    )
    uplift_pass=bool(
        uplift_summary['positive_final_alive_sources']>=criteria.content_uplift_minimum_positive_final_alive_sources
        and uplift_summary['positive_cumulative_birth_sources']>=criteria.content_uplift_minimum_positive_cumulative_birth_sources
        and uplift_summary['positive_birth_pair_win_sources']>=criteria.content_uplift_minimum_positive_birth_pair_win_sources
        and uplift_summary['final_alive_median']>0 and uplift_summary['cumulative_birth_median']>0 and uplift_summary['birth_pair_win_median']>0
    )
    mechanism_pass=all(s['mechanism_healthy'] for s in sources)
    qualified=mechanism_pass and identity_pass and uplift_pass
    if not mechanism_pass: status='NOT-QUALIFIED-THOUGHT-ATTRIBUTION-CATALYTIC-BRIDGE-MECHANISM'
    elif not identity_pass: status='NOT-QUALIFIED-THOUGHT-ATTRIBUTION-SHARED-WORLD-SELECTION-DIRECTION'
    elif not uplift_pass: status='NOT-QUALIFIED-THOUGHT-CONTENT-SPECIFIC-SELECTION-UPLIFT'
    else: status='QUALIFIED-THOUGHT-ATTRIBUTION-CATALYTIC-SELECTION-BRIDGE'
    report={
      'schema':REPORT_SCHEMA,'status':'FORMAL-COMPLETE','target_sha256':verification['target_sha256'],'source_count':8,'world_count':16,
      'mechanism_healthy_sources':sum(int(s['mechanism_healthy']) for s in sources),'identity_selection_summary':identity_summary,'zero_content_selection_summary':zero_summary,'content_uplift_summary':uplift_summary,'sources':sources,
      'claim_boundary':target['claim_boundary'],
    }
    assessment={'schema':ASSESSMENT_SCHEMA,'status':status,'qualified':qualified,'mechanism_pass':mechanism_pass,'identity_selection_pass':identity_pass,'content_uplift_pass':uplift_pass,'target_sha256':verification['target_sha256'],'claim_boundary':target['claim_boundary']}
    execution={'schema':EXECUTION_SCHEMA,'status':'COMPLETE','target_sha256':verification['target_sha256'],'expected_worlds':16,'completed_worlds':len(records),'record_keys':[f'{s}__{m}' for s in seeds for m in THOUGHT_MODES]}
    output_root.mkdir(parents=True,exist_ok=True);_write_json(output_root/'formal_report.json',report);_write_json(output_root/'formal_assessment.json',assessment);_write_json(output_root/'execution.json',execution)
    return report,assessment,execution


def main()->None:
    import argparse
    ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest='cmd',required=True)
    v=sp.add_parser('verify-target');v.add_argument('--target',type=Path,required=True);v.add_argument('--project',type=Path,default=Path('.'))
    r=sp.add_parser('run-world');r.add_argument('--target',type=Path,required=True);r.add_argument('--project',type=Path,default=Path('.'));r.add_argument('--seed',type=int,required=True);r.add_argument('--thought-mode',choices=THOUGHT_MODES,required=True);r.add_argument('--output',type=Path,required=True);r.add_argument('--runtime-root',type=Path,required=True)
    a=sp.add_parser('assemble');a.add_argument('--target',type=Path,required=True);a.add_argument('--project',type=Path,default=Path('.'));a.add_argument('--record-dir',type=Path,required=True);a.add_argument('--output-root',type=Path,required=True)
    args=ap.parse_args()
    if args.cmd=='verify-target': print(json.dumps(verify_target(target_path=args.target,project_root=args.project),ensure_ascii=False,indent=2));return
    if args.cmd=='run-world':
        verification=verify_target(target_path=args.target,project_root=args.project); target=json.loads(args.target.read_text(encoding='utf-8')); seeds=tuple(int(v) for v in target['formal_seeds'])
        if args.seed not in seeds: raise ValueError('seed outside SG-47 frozen formal target')
        scale=FormalScale(**target['scale']);d=run_formal_world(seed=args.seed,thought_mode=args.thought_mode,output_root=args.runtime_root,scale=scale)
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'target_sha256':verification['target_sha256'],'seed':args.seed,'thought_mode':args.thought_mode}))
        return
    report,assessment,execution=assemble_formal(target_path=args.target,record_dir=args.record_dir,output_root=args.output_root,project_root=args.project);print(json.dumps({'report':report,'assessment':assessment,'execution':execution},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
