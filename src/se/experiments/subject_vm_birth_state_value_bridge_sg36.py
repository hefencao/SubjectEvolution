"""SG-36: controlled birth-state rare value selection bridge.

SG-34 qualified a long-run rare-lineage gradient when the diagnostic value
phenotype is present on one *founder*.  SG-35 ordinary value mutations, by
contrast, first appear on ordinary newborns and most such newborn mutants never
reach reproduction eligibility.  SG-36 changes no lifecycle physics.  It waits
for a real ordinary birth in an otherwise SG-34-matched neutral-reproduction
world, clones that exact post-birth world state, and only then installs a
controlled static+/neutral/static- reproduction-value scaffold on that newborn.

The three arms therefore share parent, child identity, birth tick, newborn
energy, resources, population, history, and counter-based random identity up to
the intervention.  The helper does not change energy/fertility or provide any
selection score.  Lineage identity is observer-only parent->child accounting.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import OP_LINEAR
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from .subject_vm_context_conditioned_joint_opportunity_sg18 import (
    ACQ_READOUT_NODE,
    REP_READOUT_NODE,
    _apply_opportunities,
)
from .subject_vm_context_value_selection_identifiability_sg32 import (
    BODY_ENERGY_RATIO_PORT,
    VALUE_CONTEXT_EDGE,
    VALUE_CONTEXT_NODE,
    VALUE_FACT_EDGE,
    VALUE_FACT_NODE,
    _candidate_contract,
)
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_denovo_context_joint_value_formation_sg19 import EPS, Parameters, _configure_graph, _configured
from .subject_vm_multiopportunity_value_system_sg15 import REPRODUCTION_PORT
from .subject_vm_rare_reproduction_sign_invasion_sg25 import _safe_log_ratio

STUDY_SCHEMA = "se-subject-vm-birth-state-value-bridge-sg36-study-v1"
ARM_SCHEMA = "se-subject-vm-birth-state-value-bridge-sg36-arm-v1"
BUNDLE_SCHEMA = "se-subject-vm-birth-state-value-bridge-sg36-bundle-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-birth-state-value-bridge-sg36-development-v1"
TARGET_SCHEMA = "se-subject-vm-birth-state-value-bridge-sg36-target-v1"
FORMAL_REPORT_SCHEMA = "se-subject-vm-birth-state-value-bridge-sg36-formal-report-v1"
FORMAL_ASSESSMENT_SCHEMA = "se-subject-vm-birth-state-value-bridge-sg36-formal-assessment-v1"
FORMAL_MIN_EXPOSED_PLACEMENTS = 3
FORMAL_MIN_ATTEMPTED_PLACEMENTS = 2
FORMAL_REQUIRED_EXPOSURE_SOURCES = 7
FORMAL_DIRECTIONAL_SOURCE_COUNT = 6
FORMAL_MEAN_EFFECT_MIN = 0.10
DEVELOPMENT_SEEDS = (36001, 36002)
BIRTH_PLACEMENTS = tuple(range(8))
ARMS = ("static-positive-newborn", "neutral-newborn-sham", "static-negative-newborn")
FOLLOWUP_TICKS = 300
MAX_PREINJECTION_TICKS = 160


@dataclass(frozen=True)
class DevelopmentParameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    placements: tuple[int, ...] = BIRTH_PLACEMENTS
    followup_ticks: int = FOLLOWUP_TICKS
    max_preinjection_ticks: int = MAX_PREINJECTION_TICKS

    def validate(self) -> None:
        if self.seeds != DEVELOPMENT_SEEDS:
            raise ValueError("SG-36 development seeds changed")
        if self.placements != BIRTH_PLACEMENTS:
            raise ValueError("SG-36 birth placements changed")
        if self.followup_ticks != 300 or self.max_preinjection_ticks != 160:
            raise ValueError("SG-36 horizon contract changed")


def _arm_contract(arm: str) -> tuple[str, bool]:
    if arm == "static-positive-newborn": return "static-positive", False
    if arm == "static-negative-newborn": return "static-negative", False
    if arm == "neutral-newborn-sham": return "static-positive", True
    raise ValueError(f"unknown SG-36 arm {arm!r}")


def _state_projection_sha256(sim: Simulation) -> str:
    storage = sim.subject_vm.storage
    assert storage is not None
    h = hashlib.sha256()
    h.update(np.asarray([sim.tick, sim.total_births, sim.total_deaths], dtype=np.int64).tobytes())
    for arr in (
        sim.entities.alive,
        sim.entities.entity_id,
        sim.entities.energy,
        sim.entities.integrity,
        sim.entities.fertility,
        sim.entities.x,
        sim.entities.y,
        sim.entities.genotype,
        sim.environment.resources,
        storage.node_expressed,
        storage.node_feedback_port,
        storage.node_feedback_gate,
        storage.node_modulation_gate,
        storage.node_learned_bias_delta,
        storage.edge_expressed,
        storage.edge_source,
        storage.edge_target,
        storage.edge_forward_gate,
        storage.edge_learned_forward_gate_delta,
    ):
        a = np.ascontiguousarray(np.asarray(arr))
        h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()


def _configure_base(seed: int) -> tuple[Simulation, Parameters]:
    p = Parameters(seeds=(int(seed),)); p.validate()
    cfg = _configured(int(seed), p, evolve_readout=False)
    sim = Simulation(cfg, Path("/tmp") / f"sg36-base-{seed}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(0.0)
    sim.entities.x[initial] = np.float32(0.5); sim.entities.y[initial] = np.float32(0.5)
    _configure_graph(sim, initial, p, controlled_value=True)
    storage = sim.subject_vm.storage; assert storage is not None
    # Keep SG-34's acquisition-positive diagnostic background while making
    # reproduction interpretation exact-neutral until the real birth occurs.
    storage.node_modulation_gate[initial, REP_READOUT_NODE] = np.float32(0.0)
    storage.validate_internal()
    return sim, p


def _advance_to_birth(*, seed: int, placement_index: int) -> tuple[Simulation, Parameters, dict[str, Any]]:
    if int(placement_index) not in BIRTH_PLACEMENTS:
        raise ValueError(f"SG-36 placement must be one of {BIRTH_PLACEMENTS}")
    sim, p = _configure_base(int(seed))
    birth_ordinal = -1
    chosen: dict[str, Any] | None = None
    schedule_exact = True
    for tick in range(MAX_PREINJECTION_TICKS):
        sim.tick = int(tick)
        _, _, exact = _apply_opportunities(sim, p, tick); schedule_exact &= bool(exact)
        sim.step()
        after = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            birth_ordinal += 1
            if birth_ordinal != int(placement_index): continue
            row = after.get(int(child_id))
            if row is None: raise RuntimeError("SG-36 selected newborn disappeared in its birth tick")
            chosen = {
                "birth_tick": int(tick), "birth_ordinal": int(birth_ordinal),
                "parent_entity_id": int(parent_id), "child_entity_id": int(child_id),
                "newborn_energy": float(sim.entities.energy[row]),
                "newborn_integrity": float(sim.entities.integrity[row]),
                "newborn_fertility": float(sim.entities.fertility[row]),
                "alive_at_injection": int(_alive_rows(sim).size),
                "total_births_at_injection": int(sim.total_births),
                "total_deaths_at_injection": int(sim.total_deaths),
            }
            break
        if chosen is not None: break
    if chosen is None:
        raise RuntimeError("SG-36 failed to observe requested ordinary birth placement")
    chosen["schedule_exact_before_injection"] = bool(schedule_exact)
    chosen["pre_injection_projection_sha256"] = _state_projection_sha256(sim)
    return sim, p, chosen


def _inject_newborn_value(sim: Simulation, *, child_entity_id: int, p: Parameters, arm: str) -> dict[str, float]:
    candidate, modulation_cut = _arm_contract(arm)
    row = _row_by_entity_id(sim).get(int(child_entity_id))
    if row is None: raise RuntimeError("SG-36 focal newborn missing before intervention")
    storage = sim.subject_vm.storage; assert storage is not None
    rows = np.asarray([int(row)], dtype=np.int32)
    context_gate, fact_gate, modulation_gate = _candidate_contract(candidate, p)

    # Replace only the newborn's direct neutral reproduction readout with the
    # already-qualified SG-32/34 graph-owned value scaffold.  Acquisition owner
    # and every body/world field remain untouched.
    storage.node_feedback_port[rows, REP_READOUT_NODE] = np.int16(-1)
    storage.node_feedback_gate[rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_input_port[rows, REP_READOUT_NODE] = np.int16(-1)
    storage.node_input_gate[rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_bias[rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_learned_bias_delta[rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_activation_phase[rows, REP_READOUT_NODE] = np.uint16(1)

    storage.node_expressed[rows, VALUE_CONTEXT_NODE] = True
    storage.node_operator_id[rows, VALUE_CONTEXT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, VALUE_CONTEXT_NODE] = np.uint16(0)
    storage.node_input_port[rows, VALUE_CONTEXT_NODE] = np.int16(BODY_ENERGY_RATIO_PORT)
    storage.node_input_gate[rows, VALUE_CONTEXT_NODE] = np.float32(1.0)

    storage.node_expressed[rows, VALUE_FACT_NODE] = True
    storage.node_operator_id[rows, VALUE_FACT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, VALUE_FACT_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, VALUE_FACT_NODE] = np.int16(REPRODUCTION_PORT)
    storage.node_feedback_gate[rows, VALUE_FACT_NODE] = np.float32(1.0)
    storage.node_modulation_gate[rows, VALUE_FACT_NODE] = np.float32(0.0)

    for edge, source, gate in (
        (VALUE_CONTEXT_EDGE, VALUE_CONTEXT_NODE, context_gate),
        (VALUE_FACT_EDGE, VALUE_FACT_NODE, fact_gate),
    ):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(REP_READOUT_NODE)
        storage.edge_forward_gate[rows, edge] = np.float32(gate)
        storage.edge_learned_forward_gate_delta[rows, edge] = np.float32(0.0)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(p.edge_bandwidth)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[rows, edge] = np.float32(0.0)
        storage.plasticity_flags[rows, edge] = np.uint8(0)
    storage.node_modulation_gate[rows, REP_READOUT_NODE] = np.float32(0.0 if modulation_cut else modulation_gate)
    storage.validate_internal()
    return {"context_gate": float(context_gate), "fact_gate": float(fact_gate), "modulation_gate": float(0.0 if modulation_cut else modulation_gate)}


def _run_branch(*, base: Simulation, p: Parameters, injection: dict[str, Any], arm: str, output_dir: Path) -> dict[str, Any]:
    sim = base.clone(output_dir)
    pre_clone_sha = _state_projection_sha256(sim)
    if pre_clone_sha != injection["pre_injection_projection_sha256"]:
        raise AssertionError("SG-36 clone changed pre-injection state")
    child_id = int(injection["child_entity_id"])
    row = _row_by_entity_id(sim).get(child_id)
    if row is None: raise RuntimeError("SG-36 focal newborn missing in branch")
    before_body = (float(sim.entities.energy[row]), float(sim.entities.integrity[row]), float(sim.entities.fertility[row]))
    contract = _inject_newborn_value(sim, child_entity_id=child_id, p=p, arm=arm)
    row = _row_by_entity_id(sim).get(child_id); assert row is not None
    after_body = (float(sim.entities.energy[row]), float(sim.entities.integrity[row]), float(sim.entities.fertility[row]))
    if before_body != after_body:
        raise AssertionError("SG-36 value injection must not change newborn body state")

    focal_ids = {child_id}
    focal_births = 0
    focal_feedback = focal_modulation = focal_updates = 0
    focal_rep_eligible = focal_rep_attempts = focal_rep_successes = 0
    value_inheritance_mismatch = 0
    acquisition_gate_mismatch = 0
    schedule_exact = True
    storage = sim.subject_vm.storage; assert storage is not None
    candidate, modulation_cut = _arm_contract(arm)
    context_gate, fact_gate, modulation_gate = _candidate_contract(candidate, p)
    expected_mod = 0.0 if modulation_cut else modulation_gate

    start_tick = int(injection["birth_tick"]) + 1
    for offset in range(FOLLOWUP_TICKS):
        tick = start_tick + offset
        sim.tick = int(tick)
        _, _, exact = _apply_opportunities(sim, p, tick); schedule_exact &= bool(exact)
        pre_rows = _alive_rows(sim)
        pre_entity_by_row = {int(r): int(sim.entities.entity_id[r]) for r in pre_rows.tolist()}
        sim.step()

        decision = sim.last_policy_decision
        if decision is not None and decision.action_mask is not None:
            rows = np.asarray(sim.last_active, dtype=np.int32)
            mask = np.asarray(decision.action_mask, dtype=bool)
            for i, r in enumerate(rows.tolist()):
                if pre_entity_by_row.get(int(r)) in focal_ids and bool(mask[i, int(Action.REPRODUCE)]):
                    focal_rep_eligible += 1

        intents, resolutions = sim.last_intents, sim.last_resolutions
        if intents is not None and resolutions is not None:
            actor_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
            actions = np.asarray(intents.action, dtype=np.int16)
            success = np.asarray(resolutions.success, dtype=bool)
            for eid, action, ok in zip(actor_ids.tolist(), actions.tolist(), success.tolist(), strict=True):
                if int(eid) not in focal_ids or int(action) != int(Action.REPRODUCE): continue
                focal_rep_attempts += 1; focal_rep_successes += int(bool(ok))

        batch = sim.subject_vm.last_feedback_plasticity_batch
        if batch is not None:
            rows = np.asarray(batch.rows, dtype=np.int32)
            for i, r in enumerate(rows.tolist()):
                if pre_entity_by_row.get(int(r)) not in focal_ids: continue
                focal_feedback += int(bool(batch.feedback_routed[i]))
                focal_modulation += int(abs(float(batch.modulation[i])) > EPS)
                focal_updates += int(int(batch.updated_nodes[i]) + int(batch.updated_edges[i]) > 0 or float(batch.applied_l1_delta[i]) > EPS)

        after = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, descendant_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            if int(parent_id) not in focal_ids: continue
            focal_ids.add(int(descendant_id)); focal_births += 1
            drow = after.get(int(descendant_id))
            if drow is None: continue
            if not np.isclose(float(storage.node_modulation_gate[drow, REP_READOUT_NODE]), expected_mod, atol=EPS): value_inheritance_mismatch += 1
            if not np.isclose(float(storage.edge_forward_gate[drow, VALUE_CONTEXT_EDGE]), context_gate, atol=EPS): value_inheritance_mismatch += 1
            if not np.isclose(float(storage.edge_forward_gate[drow, VALUE_FACT_EDGE]), fact_gate, atol=EPS): value_inheritance_mismatch += 1
            if not np.isclose(float(storage.node_modulation_gate[drow, ACQ_READOUT_NODE]), p.controlled_readout_gate, atol=EPS): acquisition_gate_mismatch += 1

    alive = _alive_rows(sim)
    final_focal = sum(int(sim.entities.entity_id[r]) in focal_ids for r in alive.tolist())
    final_resident = int(alive.size) - int(final_focal)
    resident_at_injection = int(injection["alive_at_injection"]) - 1
    return {
        "arm": arm,
        "candidate": "neutral" if modulation_cut else candidate,
        "scaffold_candidate": candidate,
        "modulation_cut": bool(modulation_cut),
        "pre_injection_projection_sha256": pre_clone_sha,
        "newborn_body_state_unchanged": before_body == after_body,
        "candidate_contract": contract,
        "schedule_exact_followup": bool(schedule_exact),
        "focal_births": int(focal_births),
        "focal_unique_lineage_entities": int(len(focal_ids)),
        "focal_reproduction_eligible_decisions": int(focal_rep_eligible),
        "focal_reproduction_attempts": int(focal_rep_attempts),
        "focal_reproduction_successes": int(focal_rep_successes),
        "focal_feedback_routed_events": int(focal_feedback),
        "focal_nonzero_modulation_events": int(focal_modulation),
        "focal_plasticity_update_events": int(focal_updates),
        "value_inheritance_mismatch": int(value_inheritance_mismatch),
        "acquisition_gate_mismatch": int(acquisition_gate_mismatch),
        "final_alive": {"focal": int(final_focal), "resident": int(final_resident)},
        "final_log_focal_resident_ratio": _safe_log_ratio(final_focal, final_resident),
        "initial_log_focal_resident_ratio": _safe_log_ratio(1, resident_at_injection),
        "final_log_expansion_from_injection": float(_safe_log_ratio(final_focal, final_resident) - _safe_log_ratio(1, resident_at_injection)),
        "correct_sign_used": False,
        "correct_action_used": False,
        "observer_output_enters_subject_path": False,
        "fitness_selector_used": False,
        "shared_runtime_changed": False,
    }


def run_arm(*, seed: int, placement_index: int, arm: str, output_dir: str | Path) -> dict[str, Any]:
    if arm not in ARMS: raise ValueError(f"unknown SG-36 arm {arm!r}")
    base, p, injection = _advance_to_birth(seed=int(seed), placement_index=int(placement_index))
    payload = _run_branch(base=base, p=p, injection=injection, arm=arm, output_dir=Path(output_dir))
    return {
        "schema": ARM_SCHEMA, "study_schema": STUDY_SCHEMA,
        "seed": int(seed), "placement_index": int(placement_index), "arm": arm,
        "parameters": asdict(p), "followup_ticks": FOLLOWUP_TICKS,
        "injection": injection,
        "payload": payload,
        "controlled_value_is_diagnostic_only": True,
    }


def _bundle_from_arms(*, seed: int, placement_index: int, arms: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if set(arms) != set(ARMS): raise ValueError("SG-36 bundle requires all three arms")
    injections=[arms[arm]["injection"] for arm in ARMS]
    reference=injections[0]
    identity_fields=("birth_tick","birth_ordinal","parent_entity_id","child_entity_id","newborn_energy","newborn_integrity","newborn_fertility","alive_at_injection","total_births_at_injection","total_deaths_at_injection","pre_injection_projection_sha256")
    matched=all(all(item[field]==reference[field] for field in identity_fields) for item in injections[1:])
    if not matched: raise AssertionError("SG-36 arm pre-injection birth state mismatch")
    payloads={arm:arms[arm]["payload"] for arm in ARMS}
    if {p["pre_injection_projection_sha256"] for p in payloads.values()} != {reference["pre_injection_projection_sha256"]}:
        raise AssertionError("SG-36 arms do not share exact pre-injection projection")
    for payload in payloads.values():
        if not payload["newborn_body_state_unchanged"] or payload["value_inheritance_mismatch"] or payload["acquisition_gate_mismatch"]:
            raise AssertionError("SG-36 structural bridge audit failed")
    return {
        "schema": BUNDLE_SCHEMA, "study_schema": STUDY_SCHEMA,
        "seed": int(seed), "placement_index": int(placement_index),
        "parameters": arms[ARMS[0]]["parameters"], "followup_ticks": FOLLOWUP_TICKS,
        "injection": reference, "arms": payloads,
        "pre_injection_exact_across_arms": True,
        "newborn_state_matched_across_arms": True,
        "controlled_value_is_diagnostic_only": True,
    }


def assemble_development(*, arm_dir: str | Path, output: str | Path) -> dict[str, Any]:
    p = DevelopmentParameters(); p.validate(); root = Path(arm_dir); sources=[]
    for seed in p.seeds:
        bundles=[]
        for placement in p.placements:
            arms={}
            for arm in ARMS:
                path=root/f"seed_{seed}__placement_{placement}__{arm}.json"
                d=json.loads(path.read_text(encoding="utf-8"))
                if d.get("schema")!=ARM_SCHEMA or int(d.get("seed",-1))!=seed or int(d.get("placement_index",-1))!=placement or d.get("arm")!=arm:
                    raise ValueError("SG-36 arm identity mismatch")
                arms[arm]=d
            bundles.append(_bundle_from_arms(seed=seed,placement_index=placement,arms=arms))
        sources.append({"seed":int(seed),"bundles":bundles})
    report={
        "schema":DEVELOPMENT_SCHEMA,"formal":False,"parameters":asdict(p),"sources":sources,
        "claim_boundary":"development only; controlled diagnostic phenotype introduced only after a real ordinary birth; tests founder-state to newborn-state lifecycle bridge without changing newborn body/lifecycle physics",
    }
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8"); return report


def _sha256_file(path: str | Path) -> str:
    h=hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda:fh.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()


def _source_summary(*, seed: int, bundles: list[dict[str, Any]]) -> dict[str, Any]:
    if len(bundles) != len(BIRTH_PLACEMENTS): raise ValueError("SG-36 formal source requires eight placements")
    pos_neutral=[]; neutral_neg=[]; pos_neg=[]
    neutral_eligible=[]; neutral_attempted=[]
    structural=True
    for bundle in bundles:
        if not bundle["pre_injection_exact_across_arms"] or not bundle["newborn_state_matched_across_arms"]:
            structural=False
        arms=bundle["arms"]
        for payload in arms.values():
            structural &= bool(
                payload["newborn_body_state_unchanged"]
                and payload["schedule_exact_followup"]
                and int(payload["value_inheritance_mismatch"])==0
                and int(payload["acquisition_gate_mismatch"])==0
                and not payload["correct_sign_used"]
                and not payload["correct_action_used"]
                and not payload["observer_output_enters_subject_path"]
                and not payload["fitness_selector_used"]
            )
        positive=float(arms["static-positive-newborn"]["final_log_expansion_from_injection"])
        neutral=float(arms["neutral-newborn-sham"]["final_log_expansion_from_injection"])
        negative=float(arms["static-negative-newborn"]["final_log_expansion_from_injection"])
        pos_neutral.append(positive-neutral)
        neutral_neg.append(neutral-negative)
        pos_neg.append(positive-negative)
        neutral_eligible.append(int(arms["neutral-newborn-sham"]["focal_reproduction_eligible_decisions"]))
        neutral_attempted.append(int(arms["neutral-newborn-sham"]["focal_reproduction_attempts"]))
    exposed_count=sum(v>0 for v in neutral_eligible)
    attempted_count=sum(v>0 for v in neutral_attempted)
    return {
        "seed":int(seed),"structural_health":bool(structural),
        "neutral_exposed_placement_count":int(exposed_count),
        "neutral_attempted_placement_count":int(attempted_count),
        "neutral_eligible_decisions_total":int(sum(neutral_eligible)),
        "neutral_reproduction_attempts_total":int(sum(neutral_attempted)),
        "exposure_qualified":bool(exposed_count>=FORMAL_MIN_EXPOSED_PLACEMENTS and attempted_count>=FORMAL_MIN_ATTEMPTED_PLACEMENTS),
        "placement_effects":{
            "static_positive_vs_neutral":[float(v) for v in pos_neutral],
            "neutral_vs_static_negative":[float(v) for v in neutral_neg],
            "static_positive_vs_static_negative":[float(v) for v in pos_neg],
        },
        "mean_effects":{
            "static_positive_vs_neutral":float(np.mean(pos_neutral)),
            "neutral_vs_static_negative":float(np.mean(neutral_neg)),
            "static_positive_vs_static_negative":float(np.mean(pos_neg)),
        },
    }


def _contrast_gate(sources: list[dict[str, Any]], name: str) -> dict[str, Any]:
    vals=[float(s["mean_effects"][name]) for s in sources]
    positive=sum(v>0.0 for v in vals)
    mean=float(np.mean(vals)) if vals else 0.0
    return {
        "source_effects":vals,"positive_source_count":int(positive),"mean_effect":mean,
        "passes":bool(positive>=FORMAL_DIRECTIONAL_SOURCE_COUNT and mean>=FORMAL_MEAN_EFFECT_MIN),
    }


def assess_formal_report(report: dict[str, Any]) -> dict[str, Any]:
    sources=list(report["sources"])
    structural_count=sum(bool(s["structural_health"]) for s in sources)
    exposure_count=sum(bool(s["exposure_qualified"]) for s in sources)
    contrasts={name:_contrast_gate(sources,name) for name in (
        "static_positive_vs_neutral","neutral_vs_static_negative","static_positive_vs_static_negative"
    )}
    if structural_count != len(sources):
        status="NOT-QUALIFIED-NEWBORN-STATE-STRUCTURAL-HEALTH"
    elif exposure_count < FORMAL_REQUIRED_EXPOSURE_SOURCES:
        status="NOT-QUALIFIED-NEWBORN-STATE-EXPOSURE"
    elif all(v["passes"] for v in contrasts.values()):
        status="QUALIFIED-FOUNDER-TO-NEWBORN-RARE-LINEAGE-GRADIENT-BRIDGE"
    else:
        status="NOT-QUALIFIED-NEWBORN-STATE-SELECTION-GRADIENT"
    return {
        "schema":FORMAL_ASSESSMENT_SCHEMA,"status":status,
        "source_count":len(sources),"structural_health_count":int(structural_count),
        "exposure_qualified_source_count":int(exposure_count),
        "required_exposure_sources":FORMAL_REQUIRED_EXPOSURE_SOURCES,
        "minimum_exposed_placements_per_source":FORMAL_MIN_EXPOSED_PLACEMENTS,
        "minimum_attempted_placements_per_source":FORMAL_MIN_ATTEMPTED_PLACEMENTS,
        "directional_source_requirement":FORMAL_DIRECTIONAL_SOURCE_COUNT,
        "mean_effect_requirement":FORMAL_MEAN_EFFECT_MIN,
        "contrasts":contrasts,
        "claim_boundary":"controlled diagnostic founder-state to newborn-state bridge only; does not qualify evolved value formation or declare a world-correct sign",
        "evolved_context_value_qualified":False,
    }


def verify_target(target_path: str | Path) -> dict[str, Any]:
    path=Path(target_path); target=json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA: raise ValueError("SG-36 target schema mismatch")
    expected_sha=target.get("target_sha256")
    unsigned=dict(target); unsigned.pop("target_sha256",None)
    calculated=hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    if expected_sha != calculated: raise ValueError("SG-36 target self-hash mismatch")
    source_path=Path(target["experiment_source_path"])
    if _sha256_file(source_path) != target["experiment_source_sha256"]: raise ValueError("SG-36 experiment source SHA mismatch")
    if _sha256_file(target["development_report_path"]) != target["development_report_sha256"]: raise ValueError("SG-36 development report SHA mismatch")
    if _sha256_file(target["sg34_formal_assessment_path"]) != target["sg34_formal_assessment_sha256"]: raise ValueError("SG-36 SG-34 assessment SHA mismatch")
    if _sha256_file(target["base_config_path"]) != target["base_config_sha256"]: raise ValueError("SG-36 base config SHA mismatch")
    formal_seeds=tuple(int(v) for v in target["formal_seeds"])
    if len(formal_seeds)!=8 or len(set(formal_seeds))!=8 or set(formal_seeds)&set(DEVELOPMENT_SEEDS): raise ValueError("SG-36 formal seed contract invalid")
    if tuple(int(v) for v in target["placements"]) != BIRTH_PLACEMENTS: raise ValueError("SG-36 target placements changed")
    if tuple(target["arms"]) != ARMS: raise ValueError("SG-36 target arms changed")
    q=target["qualification"]
    expected_q={
        "minimum_exposed_placements_per_source":FORMAL_MIN_EXPOSED_PLACEMENTS,
        "minimum_attempted_placements_per_source":FORMAL_MIN_ATTEMPTED_PLACEMENTS,
        "required_exposure_sources":FORMAL_REQUIRED_EXPOSURE_SOURCES,
        "directional_source_requirement":FORMAL_DIRECTIONAL_SOURCE_COUNT,
        "mean_effect_requirement":FORMAL_MEAN_EFFECT_MIN,
    }
    if q != expected_q: raise ValueError("SG-36 target qualification changed")
    return target


def assemble_formal(*, target_path: str | Path, arm_dir: str | Path, report_output: str | Path, assessment_output: str | Path) -> tuple[dict[str, Any],dict[str, Any]]:
    target=verify_target(target_path); root=Path(arm_dir); sources=[]
    for seed in [int(v) for v in target["formal_seeds"]]:
        bundles=[]
        for placement in BIRTH_PLACEMENTS:
            arms={}
            for arm in ARMS:
                path=root/f"seed_{seed}__placement_{placement}__{arm}.json"
                d=json.loads(path.read_text(encoding="utf-8"))
                if d.get("schema")!=ARM_SCHEMA or int(d.get("seed",-1))!=seed or int(d.get("placement_index",-1))!=placement or d.get("arm")!=arm:
                    raise ValueError("SG-36 formal arm identity mismatch")
                arms[arm]=d
            bundles.append(_bundle_from_arms(seed=seed,placement_index=placement,arms=arms))
        sources.append(_source_summary(seed=seed,bundles=bundles))
    report={
        "schema":FORMAL_REPORT_SCHEMA,"formal":True,
        "target_sha256":target["target_sha256"],"formal_seeds":[int(v) for v in target["formal_seeds"]],
        "parameters":{"placements":list(BIRTH_PLACEMENTS),"arms":list(ARMS),"followup_ticks":FOLLOWUP_TICKS},
        "sources":sources,
        "claim_boundary":"controlled matched newborn-state bridge; static+/neutral/static- ordering is inherited from frozen SG-34 founder-state diagnostic evidence, not a designer reward",
    }
    assessment=assess_formal_report(report)
    ro=Path(report_output); ao=Path(assessment_output); ro.parent.mkdir(parents=True,exist_ok=True); ao.parent.mkdir(parents=True,exist_ok=True)
    ro.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    ao.write_text(json.dumps(assessment,ensure_ascii=False,indent=2),encoding="utf-8")
    return report,assessment


def _cli() -> None:
    parser=argparse.ArgumentParser(description="SG-36 birth-state value bridge")
    sub=parser.add_subparsers(dest="command",required=True)
    run=sub.add_parser("run-arm"); run.add_argument("--seed",type=int,required=True); run.add_argument("--placement",type=int,required=True); run.add_argument("--arm",choices=ARMS,required=True); run.add_argument("--output",required=True)
    verify=sub.add_parser("verify-target"); verify.add_argument("--target",required=True)
    assemble=sub.add_parser("assemble-formal"); assemble.add_argument("--target",required=True); assemble.add_argument("--arm-dir",required=True); assemble.add_argument("--report",required=True); assemble.add_argument("--assessment",required=True)
    args=parser.parse_args()
    if args.command=="run-arm":
        out=Path(args.output); runtime_dir=out.parent/f".runtime_{args.seed}_{args.placement}_{args.arm}"
        if runtime_dir.exists(): shutil.rmtree(runtime_dir)
        payload=run_arm(seed=args.seed,placement_index=args.placement,arm=args.arm,output_dir=runtime_dir)
        out.parent.mkdir(parents=True,exist_ok=True); tmp=out.with_suffix(out.suffix+".tmp"); tmp.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8"); tmp.replace(out)
        print(json.dumps({"seed":args.seed,"placement":args.placement,"arm":args.arm,"output":str(out)},ensure_ascii=False),flush=True); os._exit(0)
    if args.command=="verify-target":
        target=verify_target(args.target); print(json.dumps({"passed":True,"target_sha256":target["target_sha256"]},ensure_ascii=False)); return
    report,assessment=assemble_formal(target_path=args.target,arm_dir=args.arm_dir,report_output=args.report,assessment_output=args.assessment)
    print(json.dumps({"sources":len(report["sources"]),"status":assessment["status"]},ensure_ascii=False))


if __name__ == "__main__": _cli()
