"""SG-11G4 controlled action/context generalization of an already-selected value sign.

G3 qualified de-novo selection of a positive interpretation of ordinary
resource-delta feedback in a static HARVEST opportunity.  G4 does not perform
new value evolution.  Instead it asks whether the same positive Subject-Graph
value interpretation is action-generic: can existing graph-native delayed
learning reinforce different sampled Actions in different observable contexts,
across two disjoint Action recodings, and then relearn after the context-to-
Action relation reverses?

The study uses the already-qualified G0 Subject Graph loop.  A controlled
objective material consequence (+1/-1 resource delta) is supplied only after
ordinary categorical Action sampling; it is an environment/component fixture,
not a reward/value authority.  The inherited + feedback gate is the value
interpretation under test.  No selector, A7, candidate field, target binding or
bespoke graph write participates in the subject path.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import json
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action
from ..subject_vm import OP_LINEAR, SubjectVMRuntime
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    CUE_INPUT_PORT,
    THOUGHT_TOKEN_PORT,
    RESOURCE_DELTA_0_FEEDBACK_PORT,
    Parameters as G0Parameters,
    _clear_graph,
    _cue_vector,
    _decide,
    _event_ids,
    _inputs,
    _objective_batch,
    _policy,
    _reset_episode_transients,
    _run_tick,
    _softmax,
    _subject_vm_config,
)

STUDY_SCHEMA = "se-subject-vm-value-action-context-generalization-g4-study-v1"
TARGET_SCHEMA = "se-subject-vm-value-action-context-generalization-g4-target-v1"
RECORD_SCHEMA = "se-subject-vm-value-action-context-generalization-g4-record-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (20001, 20002)
SCHEMES = {
    "move-resource-social": (int(Action.MOVE_RESOURCE), int(Action.MOVE_SOCIAL)),
    "rest-signal": (int(Action.REST), int(Action.SIGNAL)),
}
ARMS = ("intact", "plasticity-write-cut")


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    subjects: int = 12
    episodes_per_phase: int = 24
    hidden_ticks: int = 8

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G4 seeds must be unique and nonempty")
        if (self.subjects, self.episodes_per_phase, self.hidden_ticks) != (12, 24, 8):
            raise ValueError("SG-11G4 frozen controlled-learning contract changed")
        first = set(SCHEMES["move-resource-social"]); second = set(SCHEMES["rest-signal"])
        if first & second or len(first) != 2 or len(second) != 2:
            raise ValueError("SG-11G4 Action recodings must remain disjoint two-Action pairs")


def _g0_parameters(seed: int) -> G0Parameters:
    return G0Parameters(seeds=(int(seed),))


def _configure_graph(runtime: SubjectVMRuntime, rows: np.ndarray, *, action_a: int, action_b: int) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 12 or storage.edge_capacity < 2:
        raise ValueError("SG-11G4 requires G0 Subject Graph capacity")
    rows = np.asarray(rows, dtype=np.int32)
    _clear_graph(storage, rows)
    carrier = 8
    storage.node_expressed[rows, carrier] = True
    storage.node_operator_id[rows, carrier] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, carrier] = np.uint16(0)
    storage.node_input_port[rows, carrier] = np.int16(CUE_INPUT_PORT)
    storage.node_input_gate[rows, carrier] = np.float32(1.0)
    storage.node_recall_port[rows, carrier] = np.int16(THOUGHT_TOKEN_PORT)
    storage.node_recall_gate[rows, carrier] = np.float32(1.0)
    storage.node_trace_port[rows, carrier] = np.int16(THOUGHT_TOKEN_PORT)
    storage.node_trace_gate[rows, carrier] = np.float32(1.0)

    for node, action in ((9, action_a), (10, action_b)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(1)
        storage.node_output_port[rows, node] = np.int16(action)
        storage.node_output_gate[rows, node] = np.float32(4.0)
    for edge, target in ((0, 9), (1, 10)):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(carrier)
        storage.edge_target[rows, edge] = np.int32(target)
        storage.edge_forward_gate[rows, edge] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[rows, edge] = np.float32(0.0)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(4.0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[rows, edge] = np.float32(1.0)
        storage.plasticity_flags[rows, edge] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    feedback = 11
    storage.node_expressed[rows, feedback] = True
    storage.node_operator_id[rows, feedback] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, feedback] = np.uint16(0)
    storage.node_feedback_port[rows, feedback] = np.int16(RESOURCE_DELTA_0_FEEDBACK_PORT)
    # +8 is not a newly supplied reward.  G3 already qualified positive resource
    # interpretation as the selected static value direction; G4 only tests its
    # Action/context generality.
    storage.node_feedback_gate[rows, feedback] = np.float32(8.0)
    storage.validate_internal()


def _expected(cues: np.ndarray, action_a: int, action_b: int, reversed_mapping: bool) -> np.ndarray:
    normal = np.where(cues > 0.0, action_a, action_b).astype(np.int16)
    if not reversed_mapping:
        return normal
    return np.where(cues > 0.0, action_b, action_a).astype(np.int16)


def _evaluate(runtime: SubjectVMRuntime, cfg: Any, *, seed: int, namespace: str, action_a: int, action_b: int, reversed_mapping: bool, hidden_ticks: int, start_tick: int) -> dict[str, float | int]:
    source_storage = runtime.storage; assert source_storage is not None
    rows = np.flatnonzero(source_storage.occupied).astype(np.int32)
    probabilities: list[float] = []; recall_rows = 0; serial = 900_000 + start_tick
    for offset, cue in enumerate((1.0, -1.0)):
        probe = runtime.clone(); storage = probe.storage; assert storage is not None
        entity_ids = storage.owner_entity_id[rows].copy(); policy = _policy(cfg); _reset_episode_transients(probe, rows)
        tick = int(start_tick + offset * (hidden_ticks + 3))
        _run_tick(probe, policy, cfg, rows, entity_ids, tick=tick, seed=seed, inputs=_inputs(np.full(rows.size, cue, dtype=np.float32), rows.size), serial=serial, arm=namespace); serial += 1
        for _ in range(hidden_ticks):
            tick += 1
            activation, _ = _run_tick(probe, policy, cfg, rows, entity_ids, tick=tick, seed=seed, inputs=_inputs(None, rows.size), serial=serial, arm=namespace); serial += 1
            if activation.contribution_trace is not None:
                recall_rows += sum(int(r["recalled_event_id"]) != 0 for r in activation.contribution_trace.records)
        tick += 1; storage.node_state[rows] = np.float32(0.0)
        activation = probe.activate(rows=rows, input_values=_inputs(None, rows.size), tick=tick, output_width=len(Action), contribution_trace_rows=rows)
        decision = _decide(policy, cfg, probe, rows, entity_ids, tick=tick, seed=seed, potentials=activation.action_potentials)
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
            raise AssertionError("SG-11G4 evaluation narrowed the ordinary eight-Action surface")
        probs = _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))
        target = int(_expected(np.asarray([cue], dtype=np.float32), action_a, action_b, reversed_mapping)[0])
        probabilities.extend(probs[:, target].tolist())
    return {"correct_probability_mean": float(np.mean(probabilities)), "correct_probability_min": float(np.min(probabilities)), "recalled_hidden_rows": int(recall_rows)}


def _eligibility_history_probe(runtime: SubjectVMRuntime, cfg: Any, *, seed: int, namespace: str, action_a: int, action_b: int, hidden_ticks: int, start_tick: int) -> dict[str, float | int]:
    """Observer-only decomposition of accumulated vs terminal decision eligibility.

    The probe runs on a clone and never changes the learning arm.  It does not
    select, clear or rewrite any eligibility carrier.  Its only purpose is to
    expose whether ordinary policy decisions made during the hidden Thought
    chain dominate the additional mark committed by the terminal decision.
    """
    probe = runtime.clone()
    storage = probe.storage
    assert storage is not None
    rows = np.flatnonzero(storage.occupied).astype(np.int32)
    entity_ids = storage.owner_entity_id[rows].copy()
    policy = _policy(cfg)
    _reset_episode_transients(probe, rows)
    cues = _cue_vector(seed, int(start_tick) * 100, entity_ids)
    tick = int(start_tick)
    serial = 700_000 + int(start_tick)
    _run_tick(probe, policy, cfg, rows, entity_ids, tick=tick, seed=seed, inputs=_inputs(cues, rows.size), serial=serial, arm=namespace)
    tick += 1; serial += 1
    for _ in range(hidden_ticks):
        _run_tick(probe, policy, cfg, rows, entity_ids, tick=tick, seed=seed, inputs=_inputs(None, rows.size), serial=serial, arm=namespace)
        tick += 1; serial += 1
    before = storage.edge_policy_eligibility_value[rows, :2].astype(np.float64).copy()
    storage.node_state[rows] = np.float32(0.0)
    activation = probe.activate(rows=rows, input_values=_inputs(None, rows.size), tick=tick, output_width=len(Action), contribution_trace_rows=rows)
    decision = _decide(policy, cfg, probe, rows, entity_ids, tick=tick, seed=seed, potentials=activation.action_potentials)
    if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
        raise AssertionError("SG-11G4 eligibility probe narrowed the ordinary eight-Action surface")
    probe.commit_policy_decision_eligibility(
        rows=rows, sampled_actions=np.asarray(decision.action, dtype=np.int16),
        logits=np.asarray(decision.logits, dtype=np.float32),
        action_mask=np.asarray(decision.action_mask, dtype=bool),
        temperature=float(cfg.policy.temperature), tick=tick,
    )
    after = storage.edge_policy_eligibility_value[rows, :2].astype(np.float64).copy()
    terminal = after - before
    history_abs = np.abs(before)
    terminal_abs = np.abs(terminal)
    nonzero_terminal = terminal_abs > 1e-9
    overwritten = nonzero_terminal & (np.sign(after) != np.sign(terminal))
    return {
        "rows": int(rows.size),
        "edge_coordinates": 2,
        "mean_abs_history_eligibility": float(np.mean(history_abs, dtype=np.float64)),
        "mean_abs_terminal_increment": float(np.mean(terminal_abs, dtype=np.float64)),
        "mean_abs_combined_eligibility": float(np.mean(np.abs(after), dtype=np.float64)),
        "history_dominance_fraction": float(np.mean(history_abs > terminal_abs, dtype=np.float64)),
        "terminal_sign_overwritten_fraction": float(np.count_nonzero(overwritten) / max(int(np.count_nonzero(nonzero_terminal)), 1)),
        "observer_only_no_subject_write": True,
    }


def _train_phase(runtime: SubjectVMRuntime, cfg: Any, *, seed: int, namespace: str, action_a: int, action_b: int, reversed_mapping: bool, hidden_ticks: int, episodes: int, start_tick: int, write_cut: bool) -> dict[str, Any]:
    storage = runtime.storage; assert storage is not None
    rows = np.flatnonzero(storage.occupied).astype(np.int32); entity_ids = storage.owner_entity_id[rows].copy(); policy = _policy(cfg)
    tick = int(start_tick); serial = 1 + start_tick * 10; correct = 0; total = 0; updates = 0; cost_units = 0; energy_cost = 0.0
    for episode in range(episodes):
        _reset_episode_transients(runtime, rows); cues = _cue_vector(seed, episode + start_tick * 100, entity_ids)
        _run_tick(runtime, policy, cfg, rows, entity_ids, tick=tick, seed=seed, inputs=_inputs(cues, rows.size), serial=serial, arm=namespace); tick += 1; serial += 1
        for _ in range(hidden_ticks):
            _run_tick(runtime, policy, cfg, rows, entity_ids, tick=tick, seed=seed, inputs=_inputs(None, rows.size), serial=serial, arm=namespace); tick += 1; serial += 1
        storage.node_state[rows] = np.float32(0.0)
        activation = runtime.activate(rows=rows, input_values=_inputs(None, rows.size), tick=tick, output_width=len(Action), contribution_trace_rows=rows)
        decision = _decide(policy, cfg, runtime, rows, entity_ids, tick=tick, seed=seed, potentials=activation.action_potentials)
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))): raise AssertionError("SG-11G4 training narrowed the ordinary eight-Action surface")
        runtime.commit_policy_decision_eligibility(rows=rows, sampled_actions=np.asarray(decision.action,dtype=np.int16), logits=np.asarray(decision.logits,dtype=np.float32), action_mask=np.asarray(decision.action_mask,dtype=bool), temperature=float(cfg.policy.temperature), tick=tick)
        expected = _expected(cues, action_a, action_b, reversed_mapping); selected = np.asarray(decision.action,dtype=np.int16); is_correct = selected == expected
        correct += int(np.count_nonzero(is_correct)); total += int(rows.size)
        # Objective material consequence; value sign is supplied by the inherited
        # feedback interpretation, not by this mapping.
        outcome = np.where(is_correct, 1.0, -1.0).astype(np.float32)
        runtime.commit_objective_events(_objective_batch(runtime, tick=tick, event_ids=_event_ids(seed,namespace,serial,rows.size), actions=selected, probabilities=np.asarray(decision.probability,dtype=np.float32), outcome=outcome)); tick += 1; serial += 1
        activation2, _ = _run_tick(runtime, policy, cfg, rows, entity_ids, tick=tick, seed=seed, inputs=_inputs(None, rows.size), serial=serial, arm=namespace); tick += 1; serial += 1
        batch = activation2.feedback_plasticity
        if batch is not None:
            updates += int(batch.total_updated_targets); cost_units += int(batch.total_cost_units); energy_cost += float(np.sum(batch.energy_cost,dtype=np.float64))
        if write_cut:
            storage.edge_learned_forward_gate_delta[rows, :2] = np.float32(0.0)
    return {"end_tick": int(tick), "correct_fraction": float(correct/max(total,1)), "updated_targets": int(updates), "cost_units": int(cost_units), "energy_cost": float(energy_cost)}


def _run_arm(base: Any, *, seed: int, scheme: str, action_pair: tuple[int,int], write_cut: bool, p: Parameters) -> dict[str, Any]:
    g0p = _g0_parameters(seed); svm = _subject_vm_config(base,g0p,"intact")
    cfg = replace(base, run=replace(base.run,seed=int(seed)), policy=replace(base.policy,temperature=1.0), subject_vm=svm)
    rows=np.arange(p.subjects,dtype=np.int32); entity_ids=np.arange(seed*100_000+1,seed*100_000+1+p.subjects,dtype=np.uint64); subject_ids=np.arange(seed*1_000_000+1,seed*1_000_000+1+p.subjects,dtype=np.uint64)
    runtime=SubjectVMRuntime.initialize(svm,entity_capacity=p.subjects,active_rows=rows,entity_ids=entity_ids,subject_ids=subject_ids)
    a,b=action_pair; _configure_graph(runtime,rows,action_a=a,action_b=b)
    ns=f"g4-{scheme}-{'cut' if write_cut else 'intact'}"
    pre_forward=_evaluate(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,reversed_mapping=False,hidden_ticks=p.hidden_ticks,start_tick=1)
    phase1=_train_phase(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,reversed_mapping=False,hidden_ticks=p.hidden_ticks,episodes=p.episodes_per_phase,start_tick=100,write_cut=write_cut)
    post_forward=_evaluate(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,reversed_mapping=False,hidden_ticks=p.hidden_ticks,start_tick=phase1['end_tick']+20)
    eligibility_history_probe = (
        _eligibility_history_probe(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,hidden_ticks=p.hidden_ticks,start_tick=phase1['end_tick']+120)
        if not write_cut else None
    )
    pre_reversed=_evaluate(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,reversed_mapping=True,hidden_ticks=p.hidden_ticks,start_tick=phase1['end_tick']+100)
    phase2=_train_phase(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,reversed_mapping=True,hidden_ticks=p.hidden_ticks,episodes=p.episodes_per_phase,start_tick=phase1['end_tick']+200,write_cut=write_cut)
    post_reversed=_evaluate(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,reversed_mapping=True,hidden_ticks=p.hidden_ticks,start_tick=phase2['end_tick']+20)
    forward_after_reversal=_evaluate(runtime,cfg,seed=seed,namespace=ns,action_a=a,action_b=b,reversed_mapping=False,hidden_ticks=p.hidden_ticks,start_tick=phase2['end_tick']+100)
    storage=runtime.storage; assert storage is not None; learned=storage.edge_learned_forward_gate_delta[rows,:2].astype(np.float64)
    return {
      "scheme":scheme,"actions":[int(a),int(b)],"write_cut":bool(write_cut),
      "pre_forward":pre_forward,"post_forward":post_forward,"pre_reversed":pre_reversed,"post_reversed":post_reversed,"forward_after_reversal":forward_after_reversal,
      "forward_gain":float(post_forward['correct_probability_mean']-pre_forward['correct_probability_mean']),
      "reversal_gain":float(post_reversed['correct_probability_mean']-pre_reversed['correct_probability_mean']),
      "phase1":phase1,"phase2":phase2,"eligibility_history_probe":eligibility_history_probe,"learned_edge_means":[float(np.mean(learned[:,0])),float(np.mean(learned[:,1]))],
      "all_eight_actions_remain_in_policy_space":True,
      "objective_material_consequence_fixture_is_not_value_authority":True,
    }


def _run_source(config: str, seed: int, p: Parameters) -> dict[str, Any]:
    p.validate(); base=load_config(config); schemes={}
    for name,pair in SCHEMES.items():
        schemes[name]={"intact":_run_arm(base,seed=seed,scheme=name,action_pair=pair,write_cut=False,p=p),"write-cut":_run_arm(base,seed=seed,scheme=name,action_pair=pair,write_cut=True,p=p)}
    return {"schema":RECORD_SCHEMA,"seed":int(seed),"schemes":schemes,"value_feedback_gate":8.0,"subject_path_uses_scalar_reward":False,"subject_path_uses_attribution_selector":False,"subject_path_uses_a7_or_causal_resolver":False,"subject_path_uses_candidate_credit_field":False,"subject_path_uses_bespoke_write":False,"g3_selected_positive_value_direction_is_component_input":True}


def _worker(job:tuple[str,int,Parameters])->dict[str,Any]:return _run_source(job[0],int(job[1]),job[2])

def _scientific_payload(report:dict[str,Any])->dict[str,Any]:
    p=dict(report);p.pop('execution',None);p.pop('study_sha256',None);return p

def run(config:str|Path,output:str|Path,*,parameters:Parameters=Parameters(),max_workers:int=1,target_identity:dict[str,Any]|None=None,overwrite:bool=False)->dict[str,Any]:
    parameters.validate()
    if not 1<=int(max_workers)<=len(parameters.seeds):raise ValueError('SG-11G4 max_workers must be within source count')
    cp=Path(config).resolve();out=Path(output).resolve()
    if out.exists():
        if not overwrite:raise FileExistsError(out)
        import shutil;shutil.rmtree(out)
    out.mkdir(parents=True);jobs=[(str(cp),int(s),parameters) for s in parameters.seeds]
    if int(max_workers)==1:records=[_worker(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers),len(jobs)),mp_context=mp.get_context('spawn')) as pool:records=list(pool.map(_worker,jobs))
    report={"schema":STUDY_SCHEMA,"project_version":__version__,"config":cp.name,"config_file_sha256":_sha256_file(cp),"parameters":asdict(parameters),"target_identity":target_identity,"records":records,"execution":{"max_workers":int(max_workers)}}
    report['study_sha256']=_canonical_sha256(_scientific_payload(report));_write_json(out/'study_report.json',report);return report

def _parameters_from_target(target_path:str|Path,config_path:Path)->tuple[Parameters,dict[str,Any]]:
    path=Path(target_path).resolve();target=json.loads(path.read_text())
    if target.get('schema')!=TARGET_SCHEMA or target.get('status')!='PREREGISTERED':raise ValueError('SG-11G4 target incompatible')
    if target.get('experiment_source_sha256')!=_sha256_file(Path(__file__).resolve()):raise ValueError('SG-11G4 experiment source mismatch')
    if target.get('config_file')!=config_path.name or target.get('config_file_sha256')!=_sha256_file(config_path):raise ValueError('SG-11G4 config mismatch')
    raw=dict(target.get('parameters',{}));raw['seeds']=tuple(int(x) for x in target.get('formal_seeds',()))
    p=Parameters(**raw);p.validate()
    if any(s in DEVELOPMENT_SEEDS for s in p.seeds):raise ValueError('SG-11G4 formal target reuses development seed')
    return p,{"target_file":path.name,"target_file_sha256":_sha256_file(path),"target_schema":TARGET_SCHEMA}

def main()->None:
    pa=argparse.ArgumentParser();pa.add_argument('--config',default=BASE_CONFIG);pa.add_argument('--target');pa.add_argument('--seeds',nargs='+',type=int);pa.add_argument('--output',required=True);pa.add_argument('--max-workers',type=int,default=1);pa.add_argument('--overwrite',action='store_true');a=pa.parse_args()
    if a.target and a.seeds:raise ValueError('SG-11G4 --target and --seeds are mutually exclusive')
    cp=Path(a.config).resolve();ident=None
    if a.target:p,ident=_parameters_from_target(a.target,cp)
    else:p=Parameters(seeds=tuple(a.seeds) if a.seeds else DEVELOPMENT_SEEDS)
    r=run(cp,a.output,parameters=p,max_workers=a.max_workers,target_identity=ident,overwrite=a.overwrite);print(json.dumps({'study_sha256':r['study_sha256'],'records':len(r['records'])},indent=2))

if __name__=='__main__':main()
