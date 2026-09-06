from __future__ import annotations

import contextlib
from pathlib import Path
from typing import Any, Iterator

import numpy as np

from se.differentiation.physiology import physiology_phenotype, spatial_processing_enabled
from se.env.niches import resource_affinity_float
from se.policy import Action
from se.runtime import sim as sim_module
from se.runtime.sim import Simulation
from se.runtime.state import EntityState
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1 import core as cap_core
from studies.knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1.core import load_source
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1 import core as retention_core

TOL=3e-6


def _row(entities:EntityState,source:int)->int|None:
    rows=np.flatnonzero(entities.alive & (entities.entity_id==np.uint64(source)))
    if rows.size>1: raise RuntimeError('source identity duplicated')
    return None if rows.size==0 else int(rows[0])


def _store(entities:EntityState,source:int)->np.ndarray|None:
    row=_row(entities,source)
    return None if row is None else np.asarray(entities.resource_store[row],dtype=np.float64).copy()


@contextlib.contextmanager
def replenishment_observer(source:int)->Iterator[list[dict[str,Any]]]:
    original_harvest=sim_module.commit_harvest_resolution
    original_shares=sim_module.commit_shares
    original_object=Simulation._settle_endogenous_subject_object_intents
    original_death=EntityState.commit_deaths
    original_branch=cap_core.run_branch_step
    current:dict[str,Any]|None=None
    records:list[dict[str,Any]]=[]
    relative=0

    def object_wrapper(simulation,*,info,active):
        before=_store(simulation.entities,source) if current is not None else None
        out=original_object(simulation,info=info,active=active)
        after=_store(simulation.entities,source) if current is not None else None
        if current is not None and before is not None and after is not None:
            current['object_store_delta']+=after-before
        return out

    def harvest_wrapper(simulation,intents,resolution_plan,effective_resource_affinity_q,stats):
        before=_store(simulation.entities,source) if current is not None else None
        if current is not None:
            ids=np.asarray(intents.carrier_id,dtype=np.uint64)
            where=np.flatnonzero(ids==np.uint64(source))
            if where.size>1: raise RuntimeError('source duplicated at harvest boundary')
            if where.size==1:
                i=int(where[0]); action=int(np.asarray(intents.action,dtype=np.int16)[i])
                if action==int(Action.HARVEST):
                    res=resolution_plan.resolutions
                    current['harvest_selected']=True
                    current['harvest_resolution_success']=bool(np.asarray(res.success,dtype=bool)[i])
                    current['harvest_resolution_failure_reason']=int(np.asarray(res.failure_reason,dtype=np.int16)[i])
                    current['harvest_raw_resource_delta']=np.asarray(res.resource_delta,dtype=np.float64)[i].copy()
        out=original_harvest(simulation,intents,resolution_plan,effective_resource_affinity_q,stats)
        after=_store(simulation.entities,source) if current is not None else None
        if current is not None and before is not None and after is not None:
            current['harvest_store_delta']+=after-before
        return out

    def shares_wrapper(*,entities,social,social_connections_enabled,share):
        before_store=_store(entities,source) if current is not None else None
        row=_row(entities,source) if current is not None else None
        before_shared=float(entities.shared_energy_received_total[row]) if row is not None else None
        out=original_shares(entities=entities,social=social,social_connections_enabled=social_connections_enabled,share=share)
        after_store=_store(entities,source) if current is not None else None
        row_after=_row(entities,source) if current is not None else None
        if current is not None and before_store is not None and after_store is not None:
            current['raw_share_store_delta']+=after_store-before_store
        if current is not None and before_shared is not None and row_after is not None:
            current['direct_energy_share_received']+=max(float(entities.shared_energy_received_total[row_after])-before_shared,0.0)
        return out

    def death_wrapper(self:EntityState,plan):
        if current is not None:
            ids=np.asarray(plan.entity_ids,dtype=np.uint64); where=np.flatnonzero(ids==np.uint64(source))
            if where.size>1: raise RuntimeError('source duplicated in death plan')
            if where.size==1:
                i=int(where[0]); row=int(np.asarray(plan.entity_indices,dtype=np.int32)[i])
                before=np.asarray(self.resource_store[row],dtype=np.float64).copy(); current['store_pre_death']=before.copy()
                out=original_death(self,plan)
                after=np.asarray(self.resource_store[row],dtype=np.float64).copy()
                current['death_store_delta']+=after-before; current['source_died_this_tick']=True
                return out
        return original_death(self,plan)

    def branch_wrapper(simulation,*,source_entity_id,treatment):
        nonlocal current,relative
        if current is not None: raise RuntimeError('observer current record leaked across steps')
        row_before=_row(simulation.entities,source)
        if row_before is None:
            out=original_branch(simulation,source_entity_id=source_entity_id,treatment=treatment)
            relative+=1
            records.append({
                'relative_step':relative,'source_alive_at_step_start':False,
                'store_pre_metabolism':None,'store_post_metabolism':None,'store_end':None,
                'energy_pre_metabolism':0.0,'metabolism_converted':[0.0,0.0,0.0,0.0],
                'metabolism_decayed':[0.0,0.0,0.0,0.0],'processing_support':[1.0,1.0,1.0,1.0],
                'realized_resource_energy':0.0,'object_store_delta':[0.0,0.0,0.0,0.0],
                'harvest_store_delta':[0.0,0.0,0.0,0.0],'raw_share_store_delta':[0.0,0.0,0.0,0.0],
                'death_store_delta':[0.0,0.0,0.0,0.0],'harvest_selected':False,
                'harvest_resolution_success':False,'harvest_resolution_failure_reason':None,
                'harvest_raw_resource_delta':[0.0,0.0,0.0,0.0],'direct_energy_share_received':0.0,
                'source_died_this_tick':False,'store_pre_death':None,
                'metabolism_store_max_abs_error':0.0,'whole_tick_store_max_abs_error':0.0,
                'realized_vs_converted0_abs_error':0.0,
            })
            return out
        if spatial_processing_enabled(simulation.cfg):
            raise RuntimeError('observer preflight expects exact F1 spatial processing disabled')
        pre_store=np.asarray(simulation.entities.resource_store[row_before],dtype=np.float64).copy()
        pre_energy=float(simulation.entities.energy[row_before])
        pre_harvested=float(simulation.entities.harvested_energy_total[row_before])
        current={
            'store_pre_metabolism':pre_store,'energy_pre_metabolism':pre_energy,
            'object_store_delta':np.zeros(4,dtype=np.float64),'harvest_store_delta':np.zeros(4,dtype=np.float64),
            'raw_share_store_delta':np.zeros(4,dtype=np.float64),'death_store_delta':np.zeros(4,dtype=np.float64),
            'harvest_selected':False,'harvest_resolution_success':False,'harvest_resolution_failure_reason':None,
            'harvest_raw_resource_delta':np.zeros(4,dtype=np.float64),'direct_energy_share_received':0.0,
            'source_died_this_tick':False,'store_pre_death':None,'processing_support':[1.0,1.0,1.0,1.0],
        }
        out=original_branch(simulation,source_entity_id=source_entity_id,treatment=treatment)
        relative+=1
        step=simulation.last_resource_metabolism_step
        where=np.flatnonzero(np.asarray(step.entity_indices,dtype=np.int32)==row_before)
        if where.size!=1: raise RuntimeError('source missing/duplicated in last ResourceMetabolismStep')
        local=int(where[0])
        converted=np.asarray(step.converted_by_entity[local],dtype=np.float64).copy()
        decayed=np.asarray(step.decayed_by_entity[local],dtype=np.float64).copy()
        post_metabolism=np.maximum(pre_store-converted-decayed,0.0)
        row_after=_row(simulation.entities,source)
        if row_after is not None:
            store_end=np.asarray(simulation.entities.resource_store[row_after],dtype=np.float64).copy()
            post_harvested=float(simulation.entities.harvested_energy_total[row_after])
        elif current['source_died_this_tick']:
            store_end=np.zeros(4,dtype=np.float64)
            post_harvested=pre_harvested+float(converted[0])
        else: raise RuntimeError('source disappeared without observed death')
        current['metabolism_converted']=converted; current['metabolism_decayed']=decayed
        current['store_post_metabolism']=post_metabolism
        current['realized_resource_energy']=float(post_harvested-pre_harvested)
        predicted=post_metabolism+np.asarray(current['object_store_delta'])+np.asarray(current['harvest_store_delta'])+np.asarray(current['raw_share_store_delta'])+np.asarray(current['death_store_delta'])
        current['relative_step']=relative; current['store_end']=store_end
        current['metabolism_store_max_abs_error']=0.0
        current['whole_tick_store_max_abs_error']=float(np.max(np.abs(predicted-store_end)))
        current['realized_vs_converted0_abs_error']=abs(float(current['realized_resource_energy'])-float(converted[0]))
        records.append({k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in current.items()})
        current=None
        return out

    sim_module.commit_harvest_resolution=harvest_wrapper
    sim_module.commit_shares=shares_wrapper
    Simulation._settle_endogenous_subject_object_intents=object_wrapper
    EntityState.commit_deaths=death_wrapper
    cap_core.run_branch_step=branch_wrapper
    try: yield records
    finally:
        cap_core.run_branch_step=original_branch; EntityState.commit_deaths=original_death
        Simulation._settle_endogenous_subject_object_intents=original_object
        sim_module.commit_shares=original_shares; sim_module.commit_harvest_resolution=original_harvest


def run_observed_T(seed:int,output_root:Path)->dict[str,Any]:
    directory,raw=load_source(seed); source=int(raw['source']['source_entity_id'])
    with replenishment_observer(source) as observer_records:
        result=retention_core.run_retention_arm(seed,refund_first=False,output_root=output_root)
    if retention_core.legacy_projection(result)!=raw['paired']['T']:
        raise RuntimeError('observed T does not exact rebuild frozen authority')
    if len(observer_records)!=24: raise RuntimeError('observer record count drift')
    checkpoint=directory/'world'/'exposure.sechk'; sim=Simulation.from_checkpoint(checkpoint,output_root/'static',backend='cpu')
    try:
        row=cap_core.row_for_source(sim,source)
        phenotype=physiology_phenotype(sim.entities.genotype[row:row+1],sim.cfg,gene_start=sim.policy.physiology_gene_start(sim.cfg))
        affinity=resource_affinity_float(sim.entities.genotype[row:row+1],sim.cfg)[0]
        static={'resource_affinity':[float(x) for x in affinity.tolist()],'resource_store_capacity':[float(x) for x in phenotype.resource_store_capacity[0].tolist()],'inherited_conversion_capacity':[float(x) for x in phenotype.resource_conversion_capacity[0].tolist()],'spatial_processing_enabled':bool(spatial_processing_enabled(sim.cfg))}
    finally: cap_core.close_sim(sim)
    return {'seed':seed,'T_frozen_exact':True,'records':observer_records,'static_source':static,'max_metabolism_store_error':max(float(r['metabolism_store_max_abs_error']) for r in observer_records),'max_whole_tick_store_error':max(float(r['whole_tick_store_max_abs_error']) for r in observer_records),'max_realized_vs_converted0_error':max(float(r['realized_vs_converted0_abs_error']) for r in observer_records)}
