from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
OLD = PROJECT / "studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1"
MECHANICAL_SEED = 5330001
SCHEMA = "subjectevolution-entity-targeted-movement-natural-activation-funnel-recorder-preflight-v1"
for path in (PROJECT / "src", STUDY, OLD):
    sys.path.insert(0, str(path))

from recorder import FunnelAccumulator, bearing_expression_cut_with_funnel
from se.policy import Action
from se.runtime.sim import Simulation


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def pure_no_hit_contract(formal, preexec) -> dict[str, Any]:
    # Use the already-qualified pure mediator surface.  A candidate-routed MOVE_SOCIAL
    # whose target is not current-observed yields requested>0 but no valid/applied hit.
    from se.intents import ActionIntentBatch, empty_resolutions
    from se.runtime.entity_targeted_movement import CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA
    import se.runtime.entity_targeted_movement as movement_module

    intent = ActionIntentBatch(
        intent_id=np.asarray([1],dtype=np.uint64), carrier_index=np.asarray([0],dtype=np.int32),
        carrier_id=np.asarray([101],dtype=np.uint64), action=np.asarray([int(Action.MOVE_SOCIAL)],dtype=np.int16),
        target_index=np.asarray([1],dtype=np.int32), direction_x=np.asarray([0.0],dtype=np.float32),
        direction_y=np.asarray([1.0],dtype=np.float32), sampled_probability=np.ones(1,dtype=np.float32), submit_tick=0,
        target_entity_id=np.asarray([202],dtype=np.uint64), candidate_route=np.asarray([True],dtype=bool),
    )
    def kwargs(tick: int):
        local = replace(intent, submit_tick=tick)
        return local, dict(
            schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,
            active_indices=np.asarray([0,1],dtype=np.int32),
            partner_entity_ids=np.asarray([[0,0],[101,0]],dtype=np.uint64), partner_mask=np.asarray([[False,False],[True,False]],dtype=bool),
            world_entity_ids=np.asarray([101,202],dtype=np.uint64), world_alive=np.asarray([True,True],dtype=bool),
            world_x=np.asarray([10.0,11.0],dtype=np.float32), world_y=np.asarray([10.0,10.0],dtype=np.float32),
            intents=local, resolutions=empty_resolutions(local), world_width=100.0, world_height=100.0, periodic=True,
        )
    acc=FunnelAccumulator()
    with bearing_expression_cut_with_funnel(acc):
        for tick in range(formal.EXPOSURE_WINDOW_STEPS):
            _, call=kwargs(tick)
            movement_module.mediate_current_observed_entity_targeted_move_social(**call)
    payload=acc.payload()
    if payload["calls"] != 1024 or payload["stage_counts"] != {
        "requested":1024,"current_observed":0,"valid_target":0,"would_be_applied":0,"steering_changed":0,"invalid_target":1024,
    }:
        raise AssertionError(payload)
    if payload["first_hit_tick"]["requested"] != 0 or payload["first_hit_tick"]["steering_changed"] is not None:
        raise AssertionError("no-hit first-hit semantics drift")
    if payload["steering_effective"]:
        raise AssertionError("no-hit accumulator became steering effective")
    return payload


def integration_contract(formal, preexec, observer) -> dict[str, Any]:
    if MECHANICAL_SEED in formal.SEEDS:
        raise AssertionError("mechanical seed collides with frozen panel")
    cfg=formal.build_config(MECHANICAL_SEED,ticks=1)
    with tempfile.TemporaryDirectory(prefix="se-funnel-recorder-preflight-") as td:
        root=Path(td)
        base=Simulation(cfg,root/"base",backend="cpu"); formal.RC.assert_builtin_resolver(base)
        carrier,target,carrier_id,target_id=preexec._set_geometry(base)
        checkpoint=root/"tick0.sechk"; base.save_full_checkpoint(checkpoint); close(base)
        old=Simulation.from_checkpoint(checkpoint,root/"old",backend="cpu",until_tick=1)
        new=Simulation.from_checkpoint(checkpoint,root/"new",backend="cpu",until_tick=1)
        try:
            formal.RC.assert_builtin_resolver(old); formal.RC.assert_builtin_resolver(new)
            old_cut=formal.CUT
            with preexec._fixture(old,target_row=target,target_id=target_id):
                with old_cut.bearing_expression_cut() as old_audit:
                    old.step()
            acc=FunnelAccumulator()
            with preexec._fixture(new,target_row=target,target_id=target_id):
                with bearing_expression_cut_with_funnel(
                    acc, structural_signature_provider=lambda: observer.structural_signature_by_entity(new)
                ):
                    new.step()
            exact=formal.RC.semantic_leaf_exact_report(old._full_checkpoint_state(),new._full_checkpoint_state())
            if exact.get("passed") is not True:
                raise AssertionError(f"recorder changed checkpoint-authoritative state: {exact}")
            if formal.RC.semantic_leaf_exact_report(old.last_intents,new.last_intents).get("passed") is not True:
                raise AssertionError("recorder changed intents")
            if formal.RC.semantic_leaf_exact_report(old.last_resolutions,new.last_resolutions).get("passed") is not True:
                raise AssertionError("recorder changed resolutions")
            payload=acc.payload()
            expected={"requested":1,"current_observed":1,"valid_target":1,"would_be_applied":1,"steering_changed":1,"invalid_target":0}
            if payload["stage_counts"] != expected or any(payload["first_hit_tick"][k] != 0 for k in expected if expected[k]):
                raise AssertionError(payload)
            if payload["unique_pairs"]["steering_changed"] != [[carrier_id,target_id]]:
                raise AssertionError("stable target identity recording drift")
            observed=payload["structural_observations"]["steering_changed"]
            if sum(observed.values()) != 1:
                raise AssertionError("structural observer accounting drift")
            if not (payload["restored_direction_rows"] == old_audit.restored_direction_rows == 1):
                raise AssertionError("bearing-cut parity drift")
            return {
                "checkpoint_authoritative_state_exact":True,
                "semantic_leaf_count":int(exact.get("semantic_leaf_count",0)),
                "intent_exact":True,"resolution_exact":True,"bearing_cut_restore_exact":True,
                "stable_target_pair_exact":True,"structural_stratum_observer_only":True,
                "recorder_payload":payload,
                "mechanical_simulation_instances":3,"mechanical_world_step_calls":2,
            }
        finally:
            close(old); close(new)


def build_report() -> dict[str, Any]:
    formal=load("formal_runner_for_recorder_preflight",OLD/"run_panel.py")
    preexec=load("formal_preexec_for_recorder_preflight",OLD/"preexec_integration.py")
    observer=load("formal_observer_for_recorder_preflight",OLD/"observer.py")
    no_hit=pure_no_hit_contract(formal,preexec)
    integration=integration_contract(formal,preexec,observer)
    unsigned={
        "schema":SCHEMA,"status":"PASS","mechanical_seed":MECHANICAL_SEED,
        "mechanical_seed_is_419_panel_seed":False,"fresh_scientific_runs":0,"fresh_scientific_world_steps":0,
        "frozen_419_source_rerun":False,"scientific_assessment_performed":False,
        "shared_runtime_or_config_change":False,"exposure_window_steps":int(formal.EXPOSURE_WINDOW_STEPS),
        "no_hit_1024_persists_full_stage_counts":True,"no_hit_first_hit_semantics_exact":True,
        "no_hit_payload":no_hit,"integration":integration,
        "future_primary_changed":False,"future_gate_changed":False,"future_seed_family_selected":False,
        "source_sha256":{
            "frozen_cut.py":sha(OLD/"cut.py"),"frozen_run_panel.py":sha(OLD/"run_panel.py"),
            "recorder.py":sha(STUDY/"recorder.py"),"run_preflight.py":sha(STUDY/"run_preflight.py"),
        },
        "claim_boundary":"Study-local mechanical recorder qualification only. It proves cumulative no-hit funnel persistence and observer neutrality against the frozen bearing cut on a nonfresh fixture. It does not measure natural 419/any fresh supply, change the 1024 window, qualify a movement/reproduction/mate mechanism, or authorize Selection/V7.",
    }
    return {**unsigned,"canonical_sha256":canonical(unsigned)}


def main() -> None:
    report=build_report(); out=STUDY/"preflight.json"; out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"status":report["status"],"canonical_sha256":report["canonical_sha256"],"mechanical_world_steps":report["integration"]["mechanical_world_step_calls"],"no_hit_calls":report["no_hit_payload"]["calls"]}))

if __name__=="__main__": main()
