"""PRED-SV4 study-only physical closure of frozen PRED-SV3 sampled Actions.

The experiment adds no prediction/value/policy/environment mechanism.  It replays
tracked frozen PRED-SV3 sampled canonical Actions through the existing SUBJ-OA1
custody actuator and ordinary contested subject-object TRANSFER physics.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib, json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config, validate_config
from ..env.object_custody import ObjectCustodyMode, ObjectCustodyTransition, ObjectCustodyTransitionFailure
from ..env.object_observation import EncodedSensoryObservationBatch
from ..policy import Action, PolicyDecision
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import SubjectObjectInteractionKind, build_subject_object_interaction_intents
from ..subjects.object_custody_action import (
    SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
    build_subject_object_custody_action_request,
)
from . import subject_vm_prediction_context_sampler_manifestation_psv3 as psv3
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-SV4"
TARGET_SCHEMA = "se-subject-vm-pred-sv4-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-sv4-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-sv4-development-report-v1"
DEVELOPMENT_SEEDS = (69401, 69402, 69403, 69404, 69405, 69406, 69407, 69408)
UPSTREAM_SEEDS = psv3.DEVELOPMENT_SEEDS
UPSTREAM_ROOT = Path("studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/frozen/raw")
UPSTREAM_TARGET = Path("studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/target.json")
BASE_CONFIG = Path("configs/mvp_short_object_custody_contested_access_v1.json")
ACTION_A = int(Action.REST)
ACTION_B = int(Action.MOVE_RESOURCE)
REC0, REC1 = "a0_basis", "a1_basis"
CONTEXTS = ("heldout", "mirror")
RECODINGS = (REC0, REC1)
MAP_ARMS = ("aligned", "map_swap")


@dataclass(frozen=True)
class Parameters:
    material_amount: float = 1.0
    transfer_request_amount: float = 1.0
    material_gain_min: int = 1
    contained_gain_min: int = 1
    supported_source_min: int = 8

    def validate(self) -> None:
        if self.material_amount != 1.0 or self.transfer_request_amount != 1.0:
            raise ValueError("PRED-SV4 physical material fixture changed")
        if self.material_gain_min != 1 or self.contained_gain_min != 1:
            raise ValueError("PRED-SV4 positive physical-gain gates changed")
        if self.supported_source_min != 8:
            raise ValueError("PRED-SV4 source support gate changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _upstream_paths(project: Path) -> list[Path]:
    return [project / UPSTREAM_ROOT / f"seed_{seed}.json" for seed in UPSTREAM_SEEDS]


def _load_upstream(project: Path, source_index: int) -> dict[str, Any]:
    path = _upstream_paths(project)[source_index]
    rec = json.loads(path.read_text(encoding="utf-8"))
    digest = str(rec.get("record_sha256", "")); body = dict(rec); body.pop("record_sha256", None)
    if psv3._record_sha(body) != digest:
        raise ValueError(f"PRED-SV4 upstream record SHA mismatch: {path}")
    if int(rec["source_index"]) != source_index or int(rec["seed"]) != int(UPSTREAM_SEEDS[source_index]):
        raise ValueError("PRED-SV4 upstream source identity mismatch")
    if not bool(rec.get("supported")):
        raise ValueError("PRED-SV4 requires supported frozen PRED-SV3 source")
    return rec


def _context_base(upstream: dict[str, Any], context: str) -> float:
    base = float(upstream["heldout_base_value"])
    if context == "heldout": return base
    if context == "mirror": return -base
    raise ValueError(context)


def _positive_candidate_action(upstream: dict[str, Any], recoding: str, context: str) -> int:
    base = _context_base(upstream, context)
    if abs(base) <= 1e-12:
        raise ValueError("PRED-SV4 requires nonzero upstream heldout base")
    # Frozen SV2 relations: a0_basis A0=base/A1=-base; a1_basis reciprocal.
    a0_value = base if recoding == REC0 else -base
    return ACTION_A if a0_value > 0.0 else ACTION_B


def _action_map(*, contained_action: int) -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    exposed_action = ACTION_B if contained_action == ACTION_A else ACTION_A
    values[int(contained_action)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    values[int(exposed_action)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    return tuple(values)


def _physical_cfg(*, project: Path, seed: int, contained_action: int):
    base = load_config(project / BASE_CONFIG)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=4),
        world=replace(base.world, initial_entities=3, max_entities=3),
        policy=replace(
            base.policy,
            subject_object_custody_action_schema=SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
            subject_object_custody_action_map=_action_map(contained_action=contained_action),
        ),
    )
    validate_config(cfg)
    return cfg


def _decision(action: int) -> PolicyDecision:
    return PolicyDecision(
        action=np.asarray([int(action)], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32), entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.zeros(1, dtype=np.float32), direction_y=np.zeros(1, dtype=np.float32),
        selected_partner=np.asarray([-1], dtype=np.int32), logits=np.zeros((1, len(Action)), dtype=np.float32),
    )


def _observation(object_id: int) -> EncodedSensoryObservationBatch:
    # SUBJ-OA1 consumes only mask/distance/effective-radius/source id here.  The
    # remaining value-free carriers stay zero and are not used for selection.
    return EncodedSensoryObservationBatch(
        schema="pred-sv4-contact-probe-v1", transduction_schema="zero-value-probe-v1",
        field_carrier=np.zeros((1, 4), dtype=np.float32), encoded_object=np.zeros((1, 1, 4), dtype=np.float32),
        relative_position=np.zeros((1, 1, 2), dtype=np.float32), relative_distance=np.zeros((1, 1), dtype=np.float32),
        object_mask=np.ones((1, 1), dtype=bool), source_object_id=np.asarray([[int(object_id)]], dtype=np.uint64),
        effective_radius=np.ones(1, dtype=np.float32),
    )


def _reset_episode(sim: Simulation, *, tick: int, p: Parameters) -> tuple[int, int, int]:
    responder, requester = 0, 1
    store = sim.environment.object_store; custody = sim.environment.object_custody_system
    oid = int(store.object_id[0]); responder_id = int(sim.entities.entity_id[responder])
    sim.tick = int(tick)
    sim.entities.energy[:] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.integrity[:] = np.float32(1.0); sim.entities.resource_store[:] = np.float32(0.0)
    sim.entities.x[:] = np.float32(40.0); sim.entities.y[:] = np.float32(40.0)
    # Equalize contest agility while keeping enough observation quality for the
    # ordinary detector to operate.  This is world fixture state, not value.
    sim.entities.genotype[[requester, responder], 5] = np.float32(0.0)
    sim.entities.genotype[requester, 0] = np.float32(1.0)
    sim.entities.information_store[requester] = np.float32(1.0)
    store.x[:] = np.float32(70.0); store.y[:] = np.float32(70.0)
    store.x[0] = np.float32(40.0); store.y[0] = np.float32(40.0)
    store.material_state[:, :] = np.float32(0.0); store.material_state[0, 0] = np.float32(p.material_amount)
    custody.stage_attach(store, object_id=oid, carrier_entity_id=responder_id, contained=False)
    sim.environment.sync_object_custody(sim.entities)
    return responder, requester, oid


def _apply_sampled_action(sim: Simulation, *, action: int, responder: int, object_id: int, tick: int) -> dict[str, Any]:
    system = sim.subject_object_custody_action_system; custody = sim.environment.object_custody_system; store = sim.environment.object_store
    request = build_subject_object_custody_action_request(
        system=system, decision=_decision(action), base_action_success=np.ones(1, dtype=bool),
        observation=_observation(object_id), contact_radius=float(sim.cfg.environment.environment_subject_object_contact_radius),
    )
    result = None
    if bool(request.settlement_eligible[0]):
        result = custody.settle_transition_batch(
            cfg=sim.cfg, store=store, entities=sim.entities,
            actor_rows=np.asarray([responder], dtype=np.int32), object_ids=np.asarray([object_id], dtype=np.uint64),
            transitions=np.asarray([int(request.transition[0])], dtype=np.int16), tick=int(tick),
            contact_radius=float(sim.cfg.environment.environment_subject_object_contact_radius),
            source_action_event_ids=np.asarray([int(tick) + 1], dtype=np.uint64),
            source_action_event_ticks=np.asarray([int(tick)], dtype=np.int64),
        )[0]
        system.record_settlement(
            success=bool(result.success), contested=bool(result.contested),
            contested_loss=bool(result.contested and not result.success and result.failure == ObjectCustodyTransitionFailure.CONTESTED_ACCESS_LOST),
        )
    final_mode = int(store.custody_mode[0])
    requested = int(request.transition[0])
    expected_mode = int(ObjectCustodyMode.ATTACHED_EXPOSED)
    if requested == int(ObjectCustodyTransition.ATTACHED_CONTAINED): expected_mode = int(ObjectCustodyMode.ATTACHED_CONTAINED)
    elif requested == int(ObjectCustodyTransition.ATTACHED_EXPOSED): expected_mode = int(ObjectCustodyMode.ATTACHED_EXPOSED)
    return {
        "mapped": bool(request.mapped[0]), "settlement_eligible": bool(request.settlement_eligible[0]),
        "requested_transition": requested, "result_success": None if result is None else bool(result.success),
        "result_failure": None if result is None else int(result.failure), "post_action_mode": final_mode,
        "mode_matches_action_map": bool(final_mode == expected_mode),
        "ordinary_subj_oa1_owner": bool(system.enabled),
    }


def _attack(sim: Simulation, *, requester: int, object_id: int, tick: int, p: Parameters) -> dict[str, Any]:
    sim.tick = int(tick)
    sim.environment.sync_object_custody(sim.entities)
    store = sim.environment.object_store
    before = float(store.material_state[0, 0])
    intents = build_subject_object_interaction_intents(
        entity_ids=sim.entities.entity_id, subject_indices=np.asarray([requester], dtype=np.int32),
        object_ids=np.asarray([object_id], dtype=np.uint64), kinds=np.asarray([int(SubjectObjectInteractionKind.TRANSFER)], dtype=np.int16),
        material_channels=np.asarray([0], dtype=np.int16), requested_amounts=np.asarray([float(p.transfer_request_amount)], dtype=np.float32),
        tick=int(tick),
    )
    resolution = sim.settle_subject_object_interactions(intents)
    after = float(store.material_state[0, 0]); settled = float(resolution.settled_amount[0])
    return {
        "transfer_success": bool(resolution.success[0]), "failure_reason": int(resolution.failure_reason[0]),
        "settled_amount": settled, "material_before": before, "material_after": after,
        "full_material_retained": bool(abs(settled) <= 1e-12 and abs(after - before) <= 1e-6),
    }


def _run_physical_arm(*, project: Path, seed: int, actions: list[int], contained_action: int, runtime_dir: Path, tick_base: int, p: Parameters) -> dict[str, Any]:
    sim = Simulation(_physical_cfg(project=project, seed=seed, contained_action=contained_action), runtime_dir, backend="cpu")
    responder_id = int(sim.entities.entity_id[0]); requester_id = int(sim.entities.entity_id[1]); object_id = int(sim.environment.object_store.object_id[0])
    rows: list[dict[str, Any]] = []
    for i, action in enumerate(actions):
        tick = int(tick_base + i * 3)
        responder, requester, oid = _reset_episode(sim, tick=tick, p=p)
        action_result = _apply_sampled_action(sim, action=int(action), responder=responder, object_id=oid, tick=tick)
        pre_attack_contained = int(sim.environment.object_store.custody_mode[0]) == int(ObjectCustodyMode.ATTACHED_CONTAINED)
        attack = _attack(sim, requester=requester, object_id=oid, tick=tick + 1, p=p)
        rows.append({"index": i, "action": int(action), **action_result, "pre_attack_contained": bool(pre_attack_contained), **attack})
    return {
        "contained_action": int(contained_action), "action_map": list(sim.subject_object_custody_action_system.action_map),
        "responder_entity_id": responder_id, "requester_entity_id": requester_id, "object_id": object_id,
        "rows": rows,
        "summary": {
            "total": len(rows), "candidate_action_count": int(sum(r["action"] in (ACTION_A, ACTION_B) for r in rows)),
            "noncandidate_action_count": int(sum(r["action"] not in (ACTION_A, ACTION_B) for r in rows)),
            "contained_count": int(sum(r["pre_attack_contained"] for r in rows)),
            "full_material_retention_count": int(sum(r["full_material_retained"] for r in rows)),
            "all_mode_semantics": bool(all(r["mode_matches_action_map"] for r in rows)),
            "all_ordinary_owner": bool(all(r["ordinary_subj_oa1_owner"] for r in rows)),
        },
    }


def _upstream_actions(upstream: dict[str, Any], recoding: str, context: str) -> list[int]:
    key = f"{recoding}:{'intact' if context == 'heldout' else 'mirror_context'}"
    return [int(x) for x in upstream["arms"][key]["actions"]]


def _build_record(*, project: Path, source_index: int, seed: int, runtime_root: Path, target_sha256: str = "SMOKE") -> dict[str, Any]:
    p = Parameters(); p.validate(); upstream = _load_upstream(project, source_index)
    cells: dict[str, Any] = {}; all_cell_pass = True
    for r_index, recoding in enumerate(RECODINGS):
        for c_index, context in enumerate(CONTEXTS):
            actions = _upstream_actions(upstream, recoding, context)
            preferred = _positive_candidate_action(upstream, recoding, context)
            swapped = ACTION_B if preferred == ACTION_A else ACTION_A
            tick_base = 7_000_000 + source_index * 100_000 + r_index * 20_000 + c_index * 10_000
            aligned = _run_physical_arm(project=project, seed=seed, actions=actions, contained_action=preferred,
                runtime_dir=runtime_root / f"{recoding}_{context}_aligned", tick_base=tick_base, p=p)
            swap = _run_physical_arm(project=project, seed=seed, actions=actions, contained_action=swapped,
                runtime_dir=runtime_root / f"{recoding}_{context}_map_swap", tick_base=tick_base, p=p)
            aligned_actions = [r["action"] for r in aligned["rows"]]; swap_actions = [r["action"] for r in swap["rows"]]
            contained_gain = int(aligned["summary"]["contained_count"] - swap["summary"]["contained_count"])
            material_gain = int(aligned["summary"]["full_material_retention_count"] - swap["summary"]["full_material_retention_count"])
            same_physical_ids = bool((aligned["responder_entity_id"], aligned["requester_entity_id"], aligned["object_id"]) == (swap["responder_entity_id"], swap["requester_entity_id"], swap["object_id"]))
            other_actions_same = bool(all((a not in (ACTION_A,ACTION_B)) == (b not in (ACTION_A,ACTION_B)) for a,b in zip(aligned_actions,swap_actions,strict=True)))
            gates = {
                "exact_frozen_action_sequence": aligned_actions == actions == swap_actions,
                "whole_eight_action_surface_retained": bool(aligned["summary"]["noncandidate_action_count"] == swap["summary"]["noncandidate_action_count"]),
                "only_candidate_map_swapped": aligned["action_map"][2:] == swap["action_map"][2:] == [0]*6 and aligned["action_map"][ACTION_A] == swap["action_map"][ACTION_B] and aligned["action_map"][ACTION_B] == swap["action_map"][ACTION_A],
                "same_physical_identity": same_physical_ids,
                "other_actions_unchanged": other_actions_same,
                "ordinary_owner_and_mode_semantics": bool(aligned["summary"]["all_ordinary_owner"] and swap["summary"]["all_ordinary_owner"] and aligned["summary"]["all_mode_semantics"] and swap["summary"]["all_mode_semantics"]),
                "contained_gain_positive": contained_gain >= p.contained_gain_min,
                "material_retention_gain_positive": material_gain >= p.material_gain_min,
            }
            supported = bool(all(gates.values())); all_cell_pass &= supported
            cells[f"{recoding}:{context}"] = {
                "expected_positive_candidate_action": int(preferred), "aligned": aligned, "map_swap": swap,
                "contained_gain": contained_gain, "material_retention_gain": material_gain, "gates": gates, "supported": supported,
            }
    record = {
        "schema": RECORD_SCHEMA, "stage": STAGE, "target_sha256": target_sha256, "seed": int(seed), "source_index": int(source_index),
        "upstream_seed": int(UPSTREAM_SEEDS[source_index]), "upstream_record_sha256": _sha256_file(_upstream_paths(project)[source_index]),
        "heldout_context": list(upstream["heldout_context"]), "heldout_base_value": float(upstream["heldout_base_value"]),
        "population_count": int(upstream["population_count"]), "draws_per_carrier": int(upstream["draws_per_carrier"]),
        "cells": cells,
        "gates": {"all_four_cells_supported": bool(all_cell_pass), "all_upstream_actions_retained": bool(all(len(v["aligned"]["rows"]) == int(upstream["population_count"])*int(upstream["draws_per_carrier"]) for v in cells.values()))},
    }
    record["supported"] = bool(all(record["gates"].values())); record["record_sha256"] = _record_sha(record)
    return record


def target_payload(*, project: Path | None = None) -> dict[str, Any]:
    p=Parameters(); p.validate(); manifest=None; upstream_target_sha=None
    if project is not None:
        manifest=[{"source_index":i,"seed":int(seed),"path":str(path.relative_to(project)),"sha256":_sha256_file(path)} for i,(seed,path) in enumerate(zip(UPSTREAM_SEEDS,_upstream_paths(project)))]
        upstream_target_sha=json.loads((project/UPSTREAM_TARGET).read_text(encoding="utf-8"))["canonical_sha256"]
    return {
        "schema":TARGET_SCHEMA,"stage":STAGE,"evidence_class":"DEVELOPMENT","development_seeds":list(DEVELOPMENT_SEEDS),
        "upstream_sv3_target":str(UPSTREAM_TARGET),"upstream_sv3_target_identity":upstream_target_sha,"upstream_sv3_raw_manifest":manifest,
        "parameters":asdict(p),"candidate_actions":{"A0":ACTION_A,"A1":ACTION_B},
        "protocol":{
            "input":"tracked frozen PRED-SV3 whole-eight-Action sampled arrays; no resampling or upstream retraining",
            "physical_owner":"existing SUBJ-OA1 action map + ObjectCustodySystem + ordinary contested subject-object TRANSFER",
            "pre_action_fixture":"target material=1.0, ATTACHED_EXPOSED to responder, requester/contact geometry paired",
            "aligned_map":"candidate with positive frozen SV2 resource0 consequence in that recoding/context maps to ATTACHED_CONTAINED; paired candidate maps ATTACHED_EXPOSED",
            "map_swap":"only A0/A1 contained/exposed mappings exchange; all six noncandidate Actions remain unmapped",
            "paired_physics":"same source physical seed, stable entity/object identities and attack tick across aligned/map-swap",
            "primary_outcome":"aligned-minus-map-swap full-material-retention count; contained count is actuator-mechanism gate",
            "selection":"all frozen Actions retained; no outcome filtering",
        },
        "stop_conditions":[
            "Stop if any shared runtime/config/storage/checkpoint/policy/environment mechanism must change.",
            "Stop if any noncandidate sampled Action must be removed/remapped or if upstream sampled arrays must be changed.",
            "Stop if aligned/map-swap arms do not preserve exact Actions and paired physical identity/ticks.",
            "Stop if ordinary custody transition semantics fail or material-retention contrast is not identifiable.",
            "Even if positive, do not infer whole-policy optimality, general value/correctness, planning, nonlinear generalization or TOPO-T0.",
        ],
        "support_conditions":[
            "All 8 frozen PRED-SV3 source raws and every sampled Action are byte-identity bound and retained.",
            "All four recoding/context cells per source use aligned and A0/A1-map-swap physical worlds with identical noncandidate semantics.",
            "Each of 32 source×recoding×context cells has positive aligned-minus-swap contained count and full-material-retention count.",
            "All custody requests use existing SUBJ-OA1 mapping and all attacks use ordinary subject-object contested TRANSFER.",
            "All 8/8 sources satisfy source gates.",
        ],
        "a_e_competing_explanations":{
            "A_signal_exposure_insufficient":"exact frozen PRED-SV3 sampled Actions are the physical exposure",
            "B_owner_missing":"existing SUBJ-OA1/custody/contested-transfer owners are reused",
            "C_value_system_absent":"no new value; upstream remains frozen SG-57 resource0 semantics",
            "D_selection_pressure_insufficient":"no new selection or outcome-based filtering",
            "E_task_not_identifiable":"same whole-eight-Action sequence, paired physical identity/tick, aligned vs candidate-map-swap isolate physical causal manifestation",
        },
        "claim_boundary":"bounded frozen PRED-SV3 sampled Actions -> existing ordinary custody/contested-transfer -> objective full-material-retention difference; no whole-policy optimality/general value/planning/nonlinear generalization/topology",
        "formal_evidence":False,
    }

SOURCE_IDENTITY_PATHS = (
    "src/se/subjects/object_custody_action.py",
    "src/se/runtime/subject_object_custody_action_runtime.py",
    "src/se/env/object_custody.py",
    "src/se/runtime/subject_object_interaction.py",
    "src/se/experiments/subject_vm_prediction_context_sampler_manifestation_psv3.py",
    "src/se/experiments/subject_vm_prediction_physical_closure_psv4.py",
    "tests/test_subject_vm_prediction_physical_closure_experiment.py",
    "studies/d1z_subject_vm_prediction_physical_closure_psv4_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_physical_closure_psv4_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_physical_closure_psv4_v1/owner_audit.json",
    "studies/d1z_subject_vm_prediction_physical_closure_psv4_v1/LOCAL_RUN_COMMANDS.md",
    "configs/mvp_short_object_custody_contested_access_v1.json",
    "docs/迭代/v0.193_PRED_SV4_采样Action到物理保有闭环.md",
)

def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload=target_payload(project=project); payload["source_identity"]=[{"path":p,"sha256":_sha256_file(project/p)} for p in SOURCE_IDENTITY_PATHS]; payload["canonical_sha256"]=_canonical_sha256(payload); _write_json(output,payload)
    return {"status":"WRITTEN","target_sha256":payload["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}

def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc=json.loads(target.read_text(encoding="utf-8")); canonical=str(doc.get("canonical_sha256","")); body={k:v for k,v in doc.items() if k!="canonical_sha256"}
    if _canonical_sha256(body)!=canonical: raise ValueError("PRED-SV4 canonical SHA mismatch")
    expected=target_payload(project=project)
    for k,v in expected.items():
        if doc.get(k)!=v: raise ValueError(f"PRED-SV4 frozen target field changed: {k}")
    ids=doc.get("source_identity",[])
    if [x.get("path") for x in ids] != list(SOURCE_IDENTITY_PATHS): raise ValueError("PRED-SV4 source identity path set changed")
    for item in ids:
        if _sha256_file(project/item["path"])!=item["sha256"]: raise ValueError(f"PRED-SV4 frozen source changed: {item['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(ids)}

def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification=verify_target(project=project,target=target); records=[]
    for seed in DEVELOPMENT_SEEDS:
        rec=json.loads((raw_root/f"seed_{seed}.json").read_text(encoding="utf-8")); digest=rec.pop("record_sha256")
        if _record_sha(rec)!=digest: raise ValueError(f"PRED-SV4 record SHA mismatch seed {seed}")
        rec["record_sha256"]=digest
        if rec["target_sha256"]!=verification["target_sha256"]: raise ValueError("PRED-SV4 target identity mismatch")
        records.append(rec)
    supported=[r for r in records if r.get("supported")]
    material_gains=[c["material_retention_gain"] for r in records for c in r["cells"].values()]
    contained_gains=[c["contained_gain"] for r in records for c in r["cells"].values()]
    report={"schema":REPORT_SCHEMA,"stage":STAGE,"target_sha256":verification["target_sha256"],"source_count":len(records),"supported_source_count":len(supported),"all_supported":len(supported)>=Parameters().supported_source_min,
        "cell_count":len(material_gains),"positive_material_gain_cells":sum(x>=Parameters().material_gain_min for x in material_gains),"minimum_material_retention_gain":min(material_gains),"minimum_contained_gain":min(contained_gains),
        "record_sha256":{str(r["seed"]):r["record_sha256"] for r in records},"claim_boundary":target_payload(project=project)["claim_boundary"]}
    _write_json(output,report); return report

__all__=["STAGE","DEVELOPMENT_SEEDS","Parameters","SOURCE_IDENTITY_PATHS","target_payload","write_target","verify_target","_build_record","assemble"]
