from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path
import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.execution import (
    ActionResolutionSnapshot,
    DeterministicActionConflictResolver,
    GpuActionConflictResolver,
    HarvestResolution,
)
from se.intents import ActionIntentBatch, FailureReason, empty_resolutions
from se.policy import Action, ParametricPolicy, PolicyDecision
from se.runtime.embodied import movement_cost_with_power
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
)
from se.runtime.entity_targeted_movement import (
    CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,
    mediate_current_observed_entity_targeted_move_social,
)

ROOT=Path(__file__).resolve().parents[1]
LEGACY_MVP_SMALL_CHECKPOINT_CONFIG_SHA256 = (
    "48b69bdc4969cda87359ca1f49d4127ddf5467c4b3b7a66047bb72c1984e922b"
)


def base_cfg():
    return load_config(ROOT/'configs/mvp_small.json')


def enabled_cfg():
    cfg=base_cfg()
    return replace(cfg,policy=replace(cfg.policy,subject_entity_targeted_movement_mediation_schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA))


def intents(*, target_id=202, target_row=1, route=True, action=Action.MOVE_SOCIAL):
    return ActionIntentBatch(
        intent_id=np.asarray([1001],dtype=np.uint64),
        carrier_index=np.asarray([0],dtype=np.int32),
        carrier_id=np.asarray([101],dtype=np.uint64),
        action=np.asarray([int(action)],dtype=np.int16),
        target_index=np.asarray([target_row],dtype=np.int32),
        direction_x=np.asarray([0.25],dtype=np.float32),
        direction_y=np.asarray([0.75],dtype=np.float32),
        sampled_probability=np.ones(1,dtype=np.float32),
        submit_tick=7,
        target_entity_id=np.asarray([target_id],dtype=np.uint64),
        candidate_route=np.asarray([route],dtype=bool),
    )


def world_kwargs(intent, *, visible=True, alive=True, target_id=202, x=(0.5,99.5), y=(10.0,10.0), periodic=True):
    return dict(
        active_indices=np.asarray([0,1],dtype=np.int32),
        partner_entity_ids=np.asarray([[target_id,0],[101,0]],dtype=np.uint64),
        partner_mask=np.asarray([[visible,False],[True,False]],dtype=bool),
        world_entity_ids=np.asarray([101,target_id],dtype=np.uint64),
        world_alive=np.asarray([True,alive],dtype=bool),
        world_x=np.asarray(x,dtype=np.float32),world_y=np.asarray(y,dtype=np.float32),
        intents=intent,resolutions=empty_resolutions(intent),
        world_width=100.0,world_height=100.0,periodic=periodic,
    )


def test_disabled_schema_is_inert_and_stripped_from_config_identity():
    cfg=base_cfg(); validate_config(cfg)
    assert cfg.policy.subject_entity_targeted_movement_mediation_schema=='disabled'
    assert config_sha256(cfg)==LEGACY_MVP_SMALL_CHECKPOINT_CONFIG_SHA256
    payload=strip_inactive_extensions(asdict(cfg))
    assert 'subject_entity_targeted_movement_mediation_schema' not in payload['policy']
    i=intents(); r=empty_resolutions(i)
    got_i,got_r,plan=mediate_current_observed_entity_targeted_move_social(
        schema='disabled', **{k:v for k,v in world_kwargs(i).items() if k not in {'intents','resolutions'}}, intents=i,resolutions=r
    )
    assert got_i is i and got_r is r and plan.requested_count==0



def test_enabled_schema_does_not_change_genome_width():
    base=base_cfg(); enabled=enabled_cfg()
    assert ParametricPolicy.genome_size_for_config(enabled)==ParametricPolicy.genome_size_for_config(base)
    assert config_sha256(enabled)!=config_sha256(base)


def test_runtime_seam_is_after_resolution_and_before_world_movers():
    source=(ROOT/'src/se/runtime/sim.py').read_text(encoding='utf-8')
    resolution=source.index('resolution_plan = self.conflict_resolver.resolve')
    mediation=source.index('mediate_simulation_current_observed_entity_targeted_move_social(', resolution)
    movers=source.index('movable_rows = np.flatnonzero', mediation)
    assert resolution < mediation < movers


def test_enabled_runtime_without_parameterized_candidate_is_inert(tmp_path):
    cfg=enabled_cfg()
    cfg=replace(
        cfg,
        run=replace(
            cfg.run,
            ticks=1,
            metrics_period=100,
            checkpoint_period=100,
            full_checkpoint_enabled=False,
        ),
        world=replace(cfg.world,initial_entities=16,max_entities=32),
    )
    validate_config(cfg)
    sim=Simulation(cfg,tmp_path/'runtime',backend='cpu')
    stats=sim.step()
    assert stats.entity_targeted_move_social_requested==0
    assert stats.entity_targeted_move_social_applied==0
    assert stats.entity_targeted_move_social_invalid_target==0
    assert stats.entity_targeted_move_social_colocated==0


def test_enabled_runtime_valid_current_target_bearing_reaches_world_displacement(tmp_path, monkeypatch):
    cfg=enabled_cfg()
    cfg=replace(
        cfg,
        run=replace(
            cfg.run, ticks=1, metrics_period=100, checkpoint_period=100,
            full_checkpoint_enabled=False,
        ),
        world=replace(cfg.world,initial_entities=2,max_entities=4),
    )
    validate_config(cfg)
    sim=Simulation(cfg,tmp_path/'runtime-targeted',backend='cpu')
    active=np.flatnonzero(sim.entities.alive).astype(np.int32)
    assert active.size==2
    carrier,target=(int(active[0]),int(active[1]))
    sim.entities.x[carrier]=np.float32(10.0); sim.entities.y[carrier]=np.float32(10.0)
    sim.entities.x[target]=np.float32(11.0); sim.entities.y[target]=np.float32(10.0)
    carrier_id=int(sim.entities.entity_id[carrier]); target_id=int(sim.entities.entity_id[target])

    original_observe=sim.information.observe
    def observe_current_target(**kwargs):
        info=original_observe(**kwargs)
        mask=np.zeros_like(info.partner_mask,dtype=bool)
        ids=np.zeros_like(info.partner_entity_id,dtype=np.uint64)
        assert mask.shape[1]>=1
        mask[0,0]=True; ids[0,0]=np.uint64(target_id)
        return replace(info,partner_mask=mask,partner_entity_id=ids)
    monkeypatch.setattr(sim.information,'observe',observe_current_target)

    def emit_target_candidate(simulation, active_rows, owner_energy, local_resources, information):
        del owner_energy, local_resources, information
        simulation.subject_vm.last_emitted_action_candidates=SubjectVMActionCandidateBatch(
            schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
            rows=np.asarray([active_rows[0]],dtype=np.int32),
            action_ids=np.asarray([int(Action.MOVE_SOCIAL)],dtype=np.int16),
            entity_reference_slots=np.asarray([0],dtype=np.int16),
            argument_coordinates=np.asarray([[-1]],dtype=np.int16),
            cognition_ordinals=np.asarray([1],dtype=np.int32),
            entity_reference_entity_ids=np.asarray([target_id],dtype=np.uint64),
        )
        return None
    monkeypatch.setattr(sim_module,'subject_vm_action_potentials',emit_target_candidate)

    def decide_move_social(**kwargs):
        active_rows=np.asarray(kwargs['active'],dtype=np.int32); n=int(active_rows.size)
        action=np.full(n,int(Action.REST),dtype=np.int16); action[0]=int(Action.MOVE_SOCIAL)
        direction_x=np.zeros(n,dtype=np.float32)
        direction_y=np.zeros(n,dtype=np.float32); direction_y[0]=np.float32(1.0)
        selected_partner=np.full(n,-1,dtype=np.int32); selected_partner[0]=target
        logits=np.zeros((n,len(Action)),dtype=np.float32)
        mask=np.ones_like(logits,dtype=bool)
        return PolicyDecision(
            action=action,probability=np.ones(n,dtype=np.float32),
            entropy=np.zeros(n,dtype=np.float32),direction_x=direction_x,
            direction_y=direction_y,selected_partner=selected_partner,logits=logits,
            features=np.zeros((n,ParametricPolicy.STRATEGY_FEATURES),dtype=np.float32),
            action_mask=mask,genetic_logits=logits.copy(),knowledge_logits=logits.copy(),
        )
    monkeypatch.setattr(sim.policy,'decide',decide_move_social)

    before_x=float(sim.entities.x[carrier]); before_y=float(sim.entities.y[carrier])
    stats=sim.step()
    assert stats.entity_targeted_move_social_requested==1
    assert stats.entity_targeted_move_social_applied==1
    assert stats.entity_targeted_move_social_invalid_target==0
    assert sim.last_intents is not None
    route=np.asarray(sim.last_intents.candidate_route,dtype=bool)
    row=int(np.flatnonzero(np.asarray(sim.last_intents.carrier_index)==carrier)[0])
    assert route[row]
    assert int(sim.last_intents.carrier_id[row])==carrier_id
    assert int(sim.last_intents.target_entity_id[row])==target_id
    assert float(sim.last_intents.direction_x[row])==pytest.approx(1.0)
    assert float(sim.last_intents.direction_y[row])==pytest.approx(0.0)
    assert float(sim.entities.x[carrier])>before_x
    assert float(sim.entities.y[carrier])==pytest.approx(before_y,abs=1e-6)
    assert float(sim.entities.vx[carrier])>0.0
    assert float(sim.entities.vy[carrier])==pytest.approx(0.0,abs=1e-6)


def test_enabled_schema_validates_and_v1_rejects_double_bearing_mediator():
    cfg=enabled_cfg(); validate_config(cfg)
    both=replace(cfg,policy=replace(cfg.policy,subject_object_movement_mediation_schema='inherited-linear-object-bearing-direction-v1'))
    with pytest.raises(ValueError,match='mutually exclusive'):
        validate_config(both)


def test_current_detected_target_uses_periodic_bearing_and_existing_paid_mover_cost():
    cfg=enabled_cfg(); i=intents()
    got_i,got_r,plan=mediate_current_observed_entity_targeted_move_social(
        schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,**world_kwargs(i)
    )
    assert plan.requested_count==plan.applied_count==1 and plan.invalid_target_count==0
    assert got_i.direction_x.tolist()==[-1.0] and got_i.direction_y.tolist()==[0.0]
    assert got_r.success.tolist()==[True]
    moved=np.asarray([True],dtype=bool)
    cost,_=movement_cost_with_power(moved,np.ones(1,dtype=np.float32),cfg.entities.movement_cost)
    assert float(cost[0])==pytest.approx(cfg.entities.movement_cost)


def test_not_current_dead_remapped_self_and_missing_targets_fail_invalid_and_do_not_pay_movement():
    cases=[]
    i=intents(); cases.append((i,world_kwargs(i,visible=False)))
    i=intents(); cases.append((i,world_kwargs(i,alive=False)))
    i=intents(target_id=999,target_row=1); kw=world_kwargs(i,target_id=202); cases.append((i,kw))
    i=intents(target_id=101,target_row=0); kw=world_kwargs(i,target_id=101); kw['partner_entity_ids'][0,0]=101; kw['world_entity_ids']=np.asarray([101,202],dtype=np.uint64); cases.append((i,kw))
    i=intents(target_row=-1); cases.append((i,world_kwargs(i)))
    cfg=enabled_cfg()
    for i,kw in cases:
        got_i,got_r,plan=mediate_current_observed_entity_targeted_move_social(schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,**kw)
        assert plan.requested_count==1 and plan.applied_count==0 and plan.invalid_target_count==1
        assert got_r.success.tolist()==[False]
        assert got_r.failure_reason.tolist()==[int(FailureReason.INVALID_TARGET)]
        moved=np.asarray([bool(got_r.success[0])],dtype=bool)
        cost,_=movement_cost_with_power(moved,np.ones(1,dtype=np.float32),cfg.entities.movement_cost)
        assert float(cost[0])==0.0
        assert np.array_equal(got_i.direction_x,i.direction_x) and np.array_equal(got_i.direction_y,i.direction_y)


def test_non_move_social_or_nonroute_or_zero_target_is_exactly_unmediated():
    for i in [intents(action=Action.MOVE_RESOURCE),intents(route=False),intents(target_id=0,target_row=-1)]:
        r=empty_resolutions(i)
        got_i,got_r,plan=mediate_current_observed_entity_targeted_move_social(schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,**{**world_kwargs(i),'resolutions':r})
        assert plan.requested_count==0 and got_i is i and got_r is r


def test_colocated_target_is_successful_zero_translation_paid_attempt():
    cfg=enabled_cfg(); i=intents(); kw=world_kwargs(i,x=(5.0,5.0),y=(7.0,7.0))
    got_i,got_r,plan=mediate_current_observed_entity_targeted_move_social(schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,**kw)
    assert plan.applied_count==1 and plan.colocated_count==1 and got_r.success[0]
    assert got_i.direction_x[0]==0 and got_i.direction_y[0]==0
    cost,_=movement_cost_with_power(np.asarray([True]),np.ones(1,dtype=np.float32),cfg.entities.movement_cost)
    assert float(cost[0])==pytest.approx(cfg.entities.movement_cost)


def test_reference_and_gpu_resolver_share_identical_common_host_movement_plan_without_harvest():
    cfg=enabled_cfg(); i=intents()
    snapshot=ActionResolutionSnapshot(
        active=np.asarray([0,1],dtype=np.int32),cells=np.asarray([0,0],dtype=np.int32),
        entity_id=np.asarray([101,202],dtype=np.uint64),alive=np.asarray([True,True]),
        energy=np.asarray([10.0,10.0],dtype=np.float32),fertility=np.asarray([1.0,1.0],dtype=np.float32),
        primary_subject_id=np.asarray([11,22],dtype=np.uint64),free_slot_count=0,
    )
    allocator=lambda cells,rates: np.zeros((len(cells),4),dtype=np.float32)
    ref=DeterministicActionConflictResolver(cfg).resolve(snapshot,i,allocator).resolutions

    class NoHarvestPlanner:
        def resolve_harvest_plan(self, snapshot, intents):
            del snapshot, intents
            empty=np.empty(0,dtype=np.int32)
            matrix=np.empty((0,4),dtype=np.float32)
            return HarvestResolution(empty,empty.copy(),matrix,matrix.copy(),matrix.copy(),matrix.copy())

    gpu_resolver=GpuActionConflictResolver(cfg)
    gpu_resolver.bind_harvest_planner(NoHarvestPlanner())
    gpu=gpu_resolver.resolve(snapshot,i,allocator).resolutions
    kw=world_kwargs(i); kw.pop('resolutions')
    ri,rr,rp=mediate_current_observed_entity_targeted_move_social(schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,resolutions=ref,**kw)
    gi,gr,gp=mediate_current_observed_entity_targeted_move_social(schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,resolutions=gpu,**kw)
    assert np.array_equal(ri.direction_x,gi.direction_x) and np.array_equal(ri.direction_y,gi.direction_y)
    assert np.array_equal(rr.success,gr.success) and np.array_equal(rr.failure_reason,gr.failure_reason)
    assert rp.requested_count==gp.requested_count==1 and rp.applied_count==gp.applied_count==1
