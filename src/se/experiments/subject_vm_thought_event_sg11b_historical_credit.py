"""SG-11B audit-only historical credit selector qualification smoke."""
from __future__ import annotations

import argparse
from dataclasses import replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..env.object_custody import ObjectCustodyMode
from ..runtime.sim import Simulation
from ..subject_vm.attribution_credit import audit_payload, select_historical_credit_locus
from ..subject_vm.attribution_episode import ATTRIBUTION_CONTROL_MODES, SubjectVMAttributionEpisodeLedger
from ..subject_vm.thought_event import (
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventArena,
)

SG11B_SMOKE_SCHEMA = "se-subject-vm-thought-event-sg11b-historical-credit-smoke-v1"


def _separating_ticks(custody: Any, *, actor_id: int, carrier_id: int, object_id: int, low: float, high: float, count: int) -> list[int]:
    lo, hi = sorted((float(low), float(high)))
    result: list[int] = []
    for tick in range(1, 10001):
        draw = custody._stable_draw(actor_id=actor_id, carrier_id=carrier_id, object_id=object_id, tick=tick)
        if lo <= draw < hi:
            result.append(tick)
            if len(result) == count:
                return result
    raise RuntimeError("SG-11B could not find enough deterministic separating ticks")


def _append_event(
    arena: SubjectVMThoughtEventArena,
    *,
    accounting: SubjectVMThoughtEventAccounting,
    event_id: int,
    tick: int,
    token: np.ndarray,
    parent_event_id: int = 0,
) -> None:
    rows = np.asarray([0], dtype=np.int32)
    owner_entities = np.asarray([5001], dtype=np.uint64)
    owner_subjects = np.asarray([7001], dtype=np.uint64)
    parents = np.zeros((1, arena.max_parent_count), dtype=np.uint64)
    weights = np.zeros((1, arena.max_parent_count), dtype=np.float32)
    parent_count = np.asarray([0], dtype=np.uint8)
    if parent_event_id:
        parents[0, 0] = np.uint64(parent_event_id)
        weights[0, 0] = np.float32(1.0)
        parent_count[0] = np.uint8(1)
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=tick,
            rows=rows,
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([5001], dtype=np.uint64),
            subject_ids=np.asarray([7001], dtype=np.uint64),
            emitted=np.asarray([True]),
            tokens=np.asarray(token, dtype=np.float32).reshape(1, arena.token_width),
            parent_count=parent_count,
            parent_event_ids=parents,
            parent_weights=weights,
        ),
        owner_entity_ids=owner_entities,
        owner_subject_ids=owner_subjects,
        accounting=accounting,
    )


def _physical_episode_specs(*, root: Path, world: str, output: Path) -> list[dict[str, Any]]:
    cfg = load_config(root / "configs/mvp_short_object_custody_contested_access_v1.json")
    cfg = replace(cfg, world=replace(cfg.world, initial_entities=32, max_entities=64), run=replace(cfg.run, ticks=4))
    sim = Simulation(cfg, output, backend="cpu")
    custody = sim.environment.object_custody_system
    oid = int(sim.environment.object_store.object_id[0])
    actor, carrier = 0, 1
    actor_id = int(sim.entities.entity_id[actor]); carrier_id = int(sim.entities.entity_id[carrier])
    sim.entities.genotype[actor, 0] = np.float32(1.0)
    sim.entities.information_store[actor] = np.float32(1.0)
    sim.entities.integrity[[actor, carrier]] = np.float32(1.0)
    sim.entities.energy[[actor, carrier]] = np.float32(sim.cfg.entities.max_energy)
    base = dict(cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier, object_id=oid)

    specs: list[dict[str, Any]] = []
    if world == "exposure-causal":
        sim.entities.genotype[carrier, 5] = np.float32(0.0)
        exposed0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=1, **base)
        contained0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), tick=1, **base)
        ticks = _separating_ticks(custody, actor_id=actor_id, carrier_id=carrier_id, object_id=oid, low=contained0.probability, high=exposed0.probability, count=4)
        for tick in ticks:
            for mode, exposure_signal in ((ObjectCustodyMode.ATTACHED_EXPOSED, 1.0), (ObjectCustodyMode.ATTACHED_CONTAINED, -1.0)):
                access = custody.contested_access(mode=int(mode), tick=tick, **base)
                specs.append({
                    "physical_tick": tick,
                    "exposure_signal": exposure_signal,
                    "defense_signal": 1.0,
                    "allowed": bool(access.allowed),
                    "draw": float(access.draw),
                })
    elif world == "defense-causal":
        sim.entities.genotype[carrier, 5] = np.float32(1.0)
        sim.entities.energy[carrier] = np.float32(sim.cfg.entities.max_energy)
        high0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=1, **base)
        sim.entities.genotype[carrier, 5] = np.float32(-1.0)
        sim.entities.energy[carrier] = np.float32(0.02 * sim.cfg.entities.max_energy)
        low0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=1, **base)
        ticks = _separating_ticks(custody, actor_id=actor_id, carrier_id=carrier_id, object_id=oid, low=high0.probability, high=low0.probability, count=4)
        for tick in ticks:
            for genotype, energy_fraction, defense_signal in ((1.0, 1.0, 1.0), (-1.0, 0.02, -1.0)):
                sim.entities.genotype[carrier, 5] = np.float32(genotype)
                sim.entities.energy[carrier] = np.float32(energy_fraction * sim.cfg.entities.max_energy)
                access = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=tick, **base)
                specs.append({
                    "physical_tick": tick,
                    "exposure_signal": 1.0,
                    "defense_signal": defense_signal,
                    "allowed": bool(access.allowed),
                    "draw": float(access.draw),
                })
    else:
        raise ValueError("unsupported SG-11B causal world")
    return specs


def _build_panel(*, root: Path, world: str, output: Path, control_mode: str):
    thought_cfg = load_config(root / "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    arena = SubjectVMThoughtEventArena(thought_cfg.subject_vm, entity_capacity=1)
    accounting = SubjectVMThoughtEventAccounting()
    specs = _physical_episode_specs(root=root, world=world, output=output / f"physical-{world}")
    if len(specs) * 2 != arena.capacity:
        raise RuntimeError("SG-11B smoke expects exactly one full ThoughtEvent arena panel")
    ledger = SubjectVMAttributionEpisodeLedger(entity_capacity=1, capacity_per_subject=len(specs), consequence_width=2)
    records = []
    token_lookup: dict[int, np.ndarray] = {}
    for index, spec in enumerate(specs):
        early_id = 1001 + 2 * index
        late_id = early_id + 1
        early_token = np.zeros(arena.token_width, dtype=np.float32)
        late_token = np.zeros(arena.token_width, dtype=np.float32)
        # These are self-accessible episode facts, not hidden world labels:
        # early records the carrier's own exposure/containment action state;
        # late records the carrier's own defensive physical state.
        early_token[0] = np.float32(spec["exposure_signal"])
        late_token[1] = np.float32(spec["defense_signal"])
        early_token[2] = late_token[2] = np.float32(1.0)
        event_tick = 1 + 2 * index
        _append_event(arena, accounting=accounting, event_id=early_id, tick=event_tick, token=early_token)
        _append_event(arena, accounting=accounting, event_id=late_id, tick=event_tick + 1, token=late_token, parent_event_id=early_id)
        token_lookup[early_id] = early_token.copy()
        token_lookup[late_id] = late_token.copy()
        allowed = bool(spec["allowed"])
        records.append(ledger.register(
            row=0,
            episode_id=index + 1,
            consequence_tick=event_tick + 4,
            early_event_id=early_id,
            late_event_id=late_id,
            objective_consequence=np.asarray([float(allowed), float(not allowed)], dtype=np.float32),
            control_mode=control_mode,
        ))
    return records, token_lookup, specs, arena, ledger


def run_smoke(*, output: Path) -> dict[str, Any]:
    root = Path(__file__).resolve().parents[3]
    output.mkdir(parents=True, exist_ok=True)
    worlds: dict[str, Any] = {}
    for world in ("exposure-causal", "defense-causal"):
        mode_results: dict[str, Any] = {}
        reference_specs = None
        for mode in ATTRIBUTION_CONTROL_MODES:
            records, token_lookup, specs, arena, ledger = _build_panel(
                root=root, world=world, output=output, control_mode=mode
            )
            if reference_specs is None:
                reference_specs = specs
            result = select_historical_credit_locus(
                records,
                token_lookup=lambda event_id, mapping=token_lookup: mapping[event_id],
                min_score=0.50,
                min_margin=0.20,
                min_samples=4,
            )
            mode_results[mode] = {
                "selected": result.selected,
                "selected_locus": result.selected_locus,
                "early_score": result.early_score,
                "late_score": result.late_score,
                "early_sample_count": result.early_sample_count,
                "late_sample_count": result.late_sample_count,
                "reason": result.reason,
                "plasticity_enabled": result.plasticity_enabled,
                "live_write_authorized": result.live_write_authorized,
                "selected_event_count": len(result.selected_event_ids),
                "ledger": ledger.audit_payload(),
                "thought_event_parent_links": int(np.sum(arena.parent_count, dtype=np.uint64)),
            }
        worlds[world] = {
            "episodes": len(reference_specs or []),
            "matched_pair_count": len(reference_specs or []) // 2,
            "physical_specs": reference_specs,
            "controls": mode_results,
        }

    report = {
        "schema": SG11B_SMOKE_SCHEMA,
        "formal_evidence": False,
        "stage": "SG-11B",
        "selector": audit_payload(),
        "worlds": worlds,
        "credit_assignment_executed": True,
        "credit_assignment_scope": "audit-only historical locus selection across repeated matched episodes",
        "live_write_executed": False,
        "behavioral_rewrite_executed": False,
        "claim_boundary": "historical-locus selector mechanism only; no learning/planning/behavioral-rewrite qualification",
    }
    (output / "sg11b_smoke_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    smoke = sub.add_parser("smoke")
    smoke.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "smoke":
        print(json.dumps(run_smoke(output=Path(args.output)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
