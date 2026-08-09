"""SG-11A executable prerequisite: objective attribution episode substrate smoke."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..env.object_custody import ObjectCustodyMode
from ..runtime.sim import Simulation
from ..subject_vm.attribution_episode import (
    ATTRIBUTION_CONTROL_MODES,
    SubjectVMAttributionEpisodeLedger,
)

SG11A_SMOKE_SCHEMA = "se-subject-vm-thought-event-sg11a-attribution-episode-smoke-v1"


def _separating_tick(custody: Any, *, actor_id: int, carrier_id: int, object_id: int, low: float, high: float) -> int:
    lo, hi = sorted((float(low), float(high)))
    if not hi > lo:
        raise ValueError("SG-11A requires a non-zero physical contrast")
    for tick in range(1, 10001):
        draw = custody._stable_draw(actor_id=actor_id, carrier_id=carrier_id, object_id=object_id, tick=tick)
        if lo <= draw < hi:
            return tick
    raise RuntimeError("SG-11A could not find a deterministic separating tick")


def run_smoke(*, output: Path) -> dict[str, Any]:
    root = Path(__file__).resolve().parents[3]
    cfg = load_config(root / "configs/mvp_short_object_custody_contested_access_v1.json")
    cfg = replace(cfg, world=replace(cfg.world, initial_entities=32, max_entities=64), run=replace(cfg.run, ticks=4))
    sim = Simulation(cfg, output / "world", backend="cpu")
    custody = sim.environment.object_custody_system
    oid = int(sim.environment.object_store.object_id[0])
    actor, carrier = 0, 1
    actor_id = int(sim.entities.entity_id[actor]); carrier_id = int(sim.entities.entity_id[carrier])
    sim.entities.genotype[actor, 0] = np.float32(1.0)
    sim.entities.information_store[actor] = np.float32(1.0)
    sim.entities.genotype[[actor, carrier], 5] = np.float32(0.0)
    sim.entities.energy[[actor, carrier]] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.integrity[[actor, carrier]] = np.float32(1.0)

    base_kwargs = dict(cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier, object_id=oid)
    exposed0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=1, **base_kwargs)
    contained0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), tick=1, **base_kwargs)
    exposure_tick = _separating_tick(custody, actor_id=actor_id, carrier_id=carrier_id, object_id=oid, low=contained0.probability, high=exposed0.probability)
    exposed = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=exposure_tick, **base_kwargs)
    contained = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), tick=exposure_tick, **base_kwargs)

    sim.entities.genotype[carrier, 5] = np.float32(1.0)
    sim.entities.energy[carrier] = np.float32(sim.cfg.entities.max_energy)
    high0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=1, **base_kwargs)
    sim.entities.genotype[carrier, 5] = np.float32(-1.0)
    sim.entities.energy[carrier] = np.float32(0.02 * sim.cfg.entities.max_energy)
    low0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=1, **base_kwargs)
    defense_tick = _separating_tick(custody, actor_id=actor_id, carrier_id=carrier_id, object_id=oid, low=high0.probability, high=low0.probability)
    sim.entities.genotype[carrier, 5] = np.float32(1.0); sim.entities.energy[carrier] = np.float32(sim.cfg.entities.max_energy)
    high_defense = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=defense_tick, **base_kwargs)
    sim.entities.genotype[carrier, 5] = np.float32(-1.0); sim.entities.energy[carrier] = np.float32(0.02 * sim.cfg.entities.max_energy)
    low_defense = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=defense_tick, **base_kwargs)

    ledger = SubjectVMAttributionEpisodeLedger(entity_capacity=2, capacity_per_subject=8, consequence_width=2)
    control_records = []
    for index, mode in enumerate(ATTRIBUTION_CONTROL_MODES, start=1):
        rec = ledger.register(
            row=0, episode_id=index, consequence_tick=9,
            early_event_id=101, late_event_id=202,
            objective_consequence=np.asarray([1.0, -0.25], dtype=np.float32),
            control_mode=mode,
        )
        control_records.append({
            "mode": mode,
            "early_event_id": rec.early_event_id,
            "late_event_id": rec.late_event_id,
            "early_eligible": rec.early_eligible,
            "late_eligible": rec.late_eligible,
            "plasticity_enabled": rec.plasticity_enabled,
        })

    report = {
        "schema": SG11A_SMOKE_SCHEMA,
        "formal_evidence": False,
        "stage": "SG-11A",
        "physical_double_dissociation": {
            "exposure_causal": {
                "separating_tick": exposure_tick,
                "same_draw": exposed.draw == contained.draw,
                "exposed_probability": exposed.probability,
                "contained_probability": contained.probability,
                "exposed_access": exposed.allowed,
                "contained_access": contained.allowed,
            },
            "defense_causal": {
                "separating_tick": defense_tick,
                "same_draw": high_defense.draw == low_defense.draw,
                "high_defense_probability": high_defense.probability,
                "low_defense_probability": low_defense.probability,
                "high_defense_access": high_defense.allowed,
                "low_defense_access": low_defense.allowed,
            },
        },
        "episode_ledger": ledger.audit_payload(),
        "control_records": control_records,
        "social_ownership_world_truth": False,
        "credit_assignment_executed": False,
        "live_write_executed": False,
        "claim_boundary": "episode/candidate substrate only; no attribution, learning, planning, or behavioral-rewrite qualification",
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "sg11a_smoke_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    smoke = sub.add_parser("smoke")
    smoke.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "smoke":
        report = run_smoke(output=Path(args.output))
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
