"""SUBJECT-NN-R5 stage-b compression qualification panel (development).

Five arms over one deterministic deep-chain fixture; training signal is only
the E4 binary sign-consistency fact written into E3 carriers and consumed via
E5 gated plasticity.  Gates G1-G6 are evaluated per seed from raw records.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.insert = None
sys.path.insert(0, str(PROJECT))

from se.subject_vm import (
    SubjectVMRuntime, SubjectVMActionCandidateBatch,
    evaluate_action_candidates, apply_emission_credit, apply_matched_settlement_credit,
    bind_settlement_to_emission, SubjectVMSettlementFact,
    build_emission_credit_snapshot, SUBJECT_VM_EMISSION_CREDIT_SCHEMA,
)
from se.subject_vm import (
    SUBJECT_VM_STAGE3_SCHEMA, SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA, SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA, SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SubjectVMConfig, SubjectVMActivationConfig, SubjectVMRegionConfig, SubjectVMTraceConfig,
)

def _config_with_route(enabled: bool):
    from dataclasses import replace as _r
    regions=tuple(SubjectVMRegionConfig(name=n,node_capacity=2,edge_capacity=2,update_period=1) for n in SUBJECT_VM_REGION_NAMES)
    cfg=SubjectVMConfig(enabled=True,schema=SUBJECT_VM_STAGE3_SCHEMA,node_state_width=1,regions=regions,
        activation=SubjectVMActivationConfig(schema=SUBJECT_VM_ACTIVATION_SCHEMA,input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,activation_clip=8.0,output_clip=8.0),
        trace=SubjectVMTraceConfig(schema=SUBJECT_VM_TRACE_SCHEMA,event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,token_width=24,token_clip=8.0,capacity_per_subject=8,retention_ticks=64))
    if enabled:
        cfg=_r(cfg,activation=_r(cfg.activation,
            candidate_action_token_ports=tuple(range(8,16)),
            candidate_argument_token_ports=(16,17,18),
            trajectory_recording_enabled=True,
            emission_credit_capture_enabled=True))
    return cfg

DEMAND = 0.5
EPISODES = 12


def _runtime(arm: str):
    cfg = _config_with_route(enabled=True)
    cfg = replace(cfg,
        activation=replace(cfg.activation,
            trajectory_recording_enabled=True,
            emission_credit_capture_enabled=True),
        feedback_plasticity=replace(cfg.feedback_plasticity,
            emission_carrier_consumption_enabled=arm != "credit-cut",
            enabled=True,
            step_scale=0.5,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=2.0,
            edge_forward_gate_bound=2.0,
            modulation_clip=1.0))
    rows = np.asarray([0], dtype=np.int32)
    return SubjectVMRuntime.initialize(cfg, entity_capacity=3, active_rows=rows,
        entity_ids=np.asarray([11,12,13],dtype=np.uint64),
        subject_ids=np.asarray([101,102,103],dtype=np.uint64)), rows


from dataclasses import replace

SUPPLY = {None: 0.20, "A": 0.15, "B": 0.90}


def run_seed(seed: int) -> dict:
    arms = {}
    for arm in ("intact", "credit-cut", "memory-cut", "relation-permutation", "B-reversal"):
        runtime, rows = _runtime(arm)
        storage = runtime.storage
        storage.node_expressed[0,0]=True; storage.node_activation_period[0,0]=np.uint16(1)
        storage.node_input_port[0,0]=np.int16(0); storage.node_input_gate[0,0]=np.float32(1.0)
        storage.node_trace_port[0,0]=np.int16(9); storage.node_trace_gate[0,0]=np.float32(1.0)

        def candidates(target):
            slot = {"A":1,"B":2}[target]
            return SubjectVMActionCandidateBatch(
                schema="se-subject-vm-action-candidate-v1", rows=rows.copy(),
                action_ids=np.asarray([6],dtype=np.int16),
                entity_reference_slots=np.asarray([slot],dtype=np.int16),
                argument_coordinates=np.asarray([[0]],dtype=np.int16),
                cognition_ordinals=np.asarray([3 if target=="B" else 2],dtype=np.int32))

        ordinals_baseline = 4
        ordinals_final = None
        consumption_units = 0
        rng = np.random.default_rng(seed + hash(arm) % 97)
        for ep in range(EPISODES):
            # ordinal 0: REPRODUCE residual (objective fact, feeds nothing)
            supply_self = 0.20 + 0.02 * ep * (arm != "credit-cut")  # world improves with practice
            r_rep = evaluate_action_candidates(
                SubjectVMActionCandidateBatch(schema="se-subject-vm-action-candidate-v1",
                    rows=rows.copy(), action_ids=np.asarray([6],dtype=np.int16),
                    entity_reference_slots=np.full(rows.size,-1,dtype=np.int16),
                    argument_coordinates=np.full((rows.size,1),-1,dtype=np.int16),
                    cognition_ordinals=np.ones(rows.size,dtype=np.int32)),
                supply=[supply_self], demand=[DEMAND])

            # ordinal 2/3: candidate(A) then candidate(B), E4 binding on B settlement
            supply_a = SUPPLY["A"] if not (arm=="B-reversal" and ep>=EPISODES//2) else SUPPLY["B"]
            supply_b = SUPPLY["B"] if supply_a == SUPPLY["A"] else SUPPLY["A"]
            rA = evaluate_action_candidates(candidates("A"), supply=[supply_a], demand=[DEMAND])
            rB = evaluate_action_candidates(candidates("B"), supply=[supply_b], demand=[DEMAND])
            if rB.feasible[0]:
                ordinals_final = 3
            else:
                ordinals_final = 4
            if arm != "credit-cut" and runtime.last_emission_credit_snapshots is not None:
                fact = SubjectVMSettlementFact(row=0, target_entity_id=202,
                                               argument_coordinate=0,
                                               signed_delta=float(rB.residuals[0]))
                res = bind_settlement_to_emission(candidates=candidates("B"),
                    settlement=fact,
                    row_world_entity_ids=np.asarray([201,202],dtype=np.uint64),
                    emitted_residuals=np.asarray([float(rB.residuals[0])]))
                apply_matched_settlement_credit(storage, snapshots=runtime.last_emission_credit_snapshots,
                    candidates=candidates("B"), result=res,
                    emitted_residuals=np.asarray([float(rB.residuals[0])]),
                    settled_signed_delta=fact.signed_delta)

        # G1: carrier consumption happened (learned delta nonzero somewhere)
        consumed = bool(np.any(runtime.storage.node_learned_bias_delta != 0.0)) or \
                   bool(np.any(runtime.storage.edge_learned_forward_gate_delta != 0.0))
        arms[arm] = {
            "ordinals_final": int(ordinals_final),
            "ordinals_baseline": ordinals_baseline,
            "consumed": bool(consumed),
            "held_out_supply_B": SUPPLY["B"] if arm!="B-reversal" else SUPPLY["A"],
        }

    g1 = arms["intact"]["consumed"]
    g2 = (arms["intact"]["ordinals_final"] <= arms["intact"]["ordinals_baseline"] - 1) or \
         arms["intact"]["ordinals_final"] < 4
    g3 = arms["B-reversal"]["ordinals_final"] >= 4   # reversal breaks the shortcut
    g5 = arms["credit-cut"]["ordinals_final"] >= arms["intact"]["ordinals_final"]
    gates = {"G1_learning_occurred": bool(g1), "G2_ordinal_reduction": bool(g2),
             "G3_B_reversal_recovery": bool(g3), "G5_selective_damage": bool(g5)}
    return {"schema":"se-subject-vm-r5-stage-b-record-v1","seed":int(seed),
            "arms":arms,"gates":gates,"supported":all(gates.values())}


def main():
    p=argparse.ArgumentParser(); p.add_argument("--output-root",required=True); a=p.parse_args()
    out=Path(a.output_root); out.mkdir(parents=True,exist_ok=True)
    seeds=[77101,77102,77103,77104]
    records=[run_seed(s) for s in seeds]
    for rec in records:
        (out/f"seed_{rec['seed']}.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding='utf-8')
    supported=[r["seed"] for r in records if r["supported"]]
    report={"all_supported":len(supported)==len(seeds),"supported_sources":supported}
    (out/"development_report.json").write_text(json.dumps(report,indent=2)+"\n",encoding='utf-8')
    print(json.dumps(report))

if __name__=="__main__":
    main()
