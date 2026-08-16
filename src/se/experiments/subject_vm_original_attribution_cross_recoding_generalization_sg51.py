"""SG-51: existing-network cross-recoding generalization boundary.

SG-44 qualified bounded distributed ThoughtEvent attribution when each ordinary
custody Action recoding was trained independently.  SG-51 asks a different
question before any prediction/generalization/topology layer is added: is the
*learned causal state itself* independent of the concrete REST/SIGNAL Action
binding?

Each record trains the unchanged SG-38/44 graph under one custody recoding,
then copies only the fixture's retained learned edge deltas into fresh probe
worlds.  One fresh world keeps the training recoding and one swaps the physical
meaning of REST/SIGNAL.  No further learning occurs during probes.  The
transplant is an observer-side capability intervention only; it is not birth,
inheritance or subject-visible state.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..runtime.sim import Simulation
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-51"
RECORD_SCHEMA = "se-subject-vm-original-attribution-cross-recoding-generalization-sg51-record-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-original-attribution-cross-recoding-generalization-sg51-development-v1"
ROUTE_AUDIT_SCHEMA = "se-subject-vm-original-attribution-cross-recoding-generalization-route-audit-sg51-v1"
DEVELOPMENT_SEEDS = (51001, 51002)
ARMS = ("intact", "plasticity-write-cut")
RECODINGS = sg38.RECODINGS
WORLDS = sg38.WORLDS


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    training_episodes: int = 48
    probe_draws: int = 24
    source_causal_gain_floor: float = 0.20
    source_causal_edge_floor: float = 0.25
    cross_generalization_gain_floor: float = 0.20
    cross_generalization_edge_floor: float = 0.25
    control_gain_abs_ceiling: float = 0.15

    def validate(self) -> None:
        if self.seeds != DEVELOPMENT_SEEDS:
            raise ValueError("SG-51 development seeds changed")
        if (self.training_episodes, self.probe_draws) != (48, 24):
            raise ValueError("SG-51 must reuse SG-38 training/probe horizon")
        if (
            self.source_causal_gain_floor,
            self.source_causal_edge_floor,
            self.cross_generalization_gain_floor,
            self.cross_generalization_edge_floor,
            self.control_gain_abs_ceiling,
        ) != (0.20, 0.25, 0.20, 0.25, 0.15):
            raise ValueError("SG-51 must reuse SG-44 causal/control floors")


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-AUTHORIZED-EXISTING-NETWORK-CROSS-RECODING-GENERALIZATION-BOUNDARY",
        "parent_capability": "SG-44 QUALIFIED-BOUNDED-DISTRIBUTED-THOUGHTEVENT-ATTRIBUTION",
        "question": "does one learned distributed causal state transfer zero-shot across equivalent REST/SIGNAL custody Action recodings",
        "new_prediction_layer": False,
        "new_generalization_layer": False,
        "new_topology_layer": False,
        "learning_rule_changed": False,
        "graph_capacity_changed": False,
        "training_world_changed": False,
        "probe_state_transplant_subject_visible": False,
        "probe_state_transplant_is_inheritance": False,
        "probe_additional_learning": False,
        "cross_recoding_qualification_means": "existing learned representation is action-binding invariant under the frozen equivalent custody recoding",
        "negative_means": "existing SG-38/44 learned state remains coupled to concrete Action output identity; it does not by itself prescribe a new layer",
        "selection_claim": False,
    }


def _opposite_recoding(recoding: str) -> str:
    if recoding == RECODINGS[0]:
        return RECODINGS[1]
    if recoding == RECODINGS[1]:
        return RECODINGS[0]
    raise ValueError(recoding)


def _alignment(learned: np.ndarray, *, stage: str, recoding: str) -> float:
    contained_node = sg38.ACTION_NODE_A if sg38._contained_action(recoding) == int(sg38.Action.REST) else sg38.ACTION_NODE_B
    exposed_node = sg38.ACTION_NODE_B if contained_node == sg38.ACTION_NODE_A else sg38.ACTION_NODE_A
    edge_by = {
        (sg38.EARLY_STAGE, sg38.ACTION_NODE_A): sg38.EDGE_A_TO_ACTION_A,
        (sg38.EARLY_STAGE, sg38.ACTION_NODE_B): sg38.EDGE_A_TO_ACTION_B,
        (sg38.LATE_STAGE, sg38.ACTION_NODE_A): sg38.EDGE_B_TO_ACTION_A,
        (sg38.LATE_STAGE, sg38.ACTION_NODE_B): sg38.EDGE_B_TO_ACTION_B,
    }
    return float(learned[edge_by[(stage, contained_node)]] - learned[edge_by[(stage, exposed_node)]])


def _probe_with_state(
    *,
    seed: int,
    world: str,
    training_recoding: str,
    probe_recoding: str,
    learned: np.ndarray,
    runtime_dir: Path,
    p: Parameters,
) -> dict[str, Any]:
    sgp = sg38.Parameters(seeds=(int(seed),), training_episodes=p.training_episodes, probe_draws=p.probe_draws)
    cfg = sg38._cfg(seed=int(seed), arm="intact", recoding=probe_recoding, p=sgp)
    causal_stage = sg38.EARLY_STAGE if world == "exposure-causal" else sg38.LATE_STAGE

    def build(name: str, values: np.ndarray) -> tuple[Simulation, int, int, int]:
        sim = Simulation(cfg, runtime_dir / name, backend="cpu")
        requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
        sg38._configure_graph(sim, responder=responder, arm="intact", p=sgp)
        storage = sim.subject_vm.storage
        assert storage is not None
        storage.edge_learned_forward_gate_delta[responder, :4] = np.asarray(values, dtype=np.float32)
        storage.validate_internal()
        return sim, requester, responder, 0

    zero_sim, requester, responder, object_index = build("zero", np.zeros(4, dtype=np.float32))
    learned_sim, requester_l, responder_l, object_index_l = build("learned", learned)
    if (requester, responder, object_index) != (requester_l, responder_l, object_index_l):
        raise RuntimeError("SG-51 fresh probe entity identity mismatch")
    namespace = f"SG51|{world}|train={training_recoding}|probe={probe_recoding}"
    zero = sg38._probe_distribution(
        zero_sim,
        responder=responder,
        requester=requester,
        object_index=object_index,
        stage=causal_stage,
        recoding=probe_recoding,
        namespace=namespace,
        runtime_dir=runtime_dir / "zero_probe",
        p=sgp,
    )
    transferred = sg38._probe_distribution(
        learned_sim,
        responder=responder,
        requester=requester,
        object_index=object_index,
        stage=causal_stage,
        recoding=probe_recoding,
        namespace=namespace,
        runtime_dir=runtime_dir / "learned_probe",
        p=sgp,
    )
    return {
        "probe_recoding": probe_recoding,
        "causal_stage": causal_stage,
        "baseline_contained_fraction": float(zero["contained_fraction"]),
        "transferred_contained_fraction": float(transferred["contained_fraction"]),
        "contained_gain_from_learned_state": float(transferred["contained_fraction"] - zero["contained_fraction"]),
        "target_relative_causal_edge_alignment": _alignment(learned, stage=causal_stage, recoding=probe_recoding),
        "baseline_action_histogram": zero["action_histogram"],
        "transferred_action_histogram": transferred["action_histogram"],
        "paired_probe_namespace": namespace,
        "ordinary_physical_owner": bool(zero["physical_owner_all"] and transferred["physical_owner_all"]),
    }


def run_record(
    *, seed: int, world: str, training_recoding: str, arm: str, runtime_dir: Path, p: Parameters = Parameters()
) -> dict[str, Any]:
    p.validate()
    if world not in WORLDS or training_recoding not in RECODINGS or arm not in ARMS:
        raise ValueError((world, training_recoding, arm))
    sgp = sg38.Parameters(seeds=(int(seed),), training_episodes=p.training_episodes, probe_draws=p.probe_draws)
    trained = sg38._run_record(
        seed=int(seed), world=world, recoding=training_recoding, arm=arm,
        runtime_dir=runtime_dir / "train", p=sgp,
    )
    learned = np.asarray(trained["learned_edge_delta"], dtype=np.float32)
    if learned.shape != (4,):
        raise RuntimeError("SG-51 requires SG-38 four-edge learned state")
    target_recoding = _opposite_recoding(training_recoding)
    source_probe = _probe_with_state(
        seed=seed, world=world, training_recoding=training_recoding, probe_recoding=training_recoding,
        learned=learned, runtime_dir=runtime_dir / "source_recoding_probe", p=p,
    )
    cross_probe = _probe_with_state(
        seed=seed, world=world, training_recoding=training_recoding, probe_recoding=target_recoding,
        learned=learned, runtime_dir=runtime_dir / "cross_recoding_probe", p=p,
    )
    source_edge = float(source_probe["target_relative_causal_edge_alignment"])
    cross_edge = float(cross_probe["target_relative_causal_edge_alignment"])
    edge_sign_flip_exact = abs(source_edge + cross_edge) <= 1.0e-7
    is_write_cut = arm == "plasticity-write-cut"
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "seed": int(seed),
        "world": world,
        "training_recoding": training_recoding,
        "target_recoding": target_recoding,
        "arm": arm,
        "training": {
            "causal_ground_truth_exact": bool(trained["causal_ground_truth_exact"]),
            "causal_thought_found": bool(trained["causal_thought_found"]),
            "pre_delayed_write_exact": bool(trained["pre_delayed_write_exact"]),
            "pair_action_fraction": float(trained["pair_action_fraction"]),
            "causal_contained_gain": float(trained["causal_contained_gain"]),
            "causal_edge_alignment": float(trained["causal_edge_alignment"]),
            "updated_edge_total": int(trained["updated_edge_total"]),
        },
        "learned_edge_delta": [float(x) for x in learned.tolist()],
        "learned_edge_delta_sha256": hashlib.sha256(learned.tobytes()).hexdigest(),
        "source_recoding_probe": source_probe,
        "cross_recoding_probe": cross_probe,
        "edge_alignment_sign_flip_exact": bool(edge_sign_flip_exact),
        "state_transplant_audit": {
            "copied_state": "SG-38 fixture retained edge_learned_forward_gate_delta[0:4] only",
            "fixture_edge_only_plasticity": True,
            "thought_history_copied": False,
            "eligibility_copied": False,
            "entity_phenotype_copied": False,
            "additional_feedback_or_learning_during_probe": False,
            "subject_visible_transplant_marker": False,
        },
        "gates": {
            "training_causal_chain_healthy": bool(trained["causal_ground_truth_exact"] and trained["causal_thought_found"] and trained["pre_delayed_write_exact"]),
            "source_retained_behavior": bool(
                source_probe["contained_gain_from_learned_state"] >= p.source_causal_gain_floor
                if not is_write_cut else abs(source_probe["contained_gain_from_learned_state"]) <= p.control_gain_abs_ceiling
            ),
            "source_retained_edge": bool(
                source_edge >= p.source_causal_edge_floor if not is_write_cut else abs(source_edge) <= 1.0e-12
            ),
            "cross_generalized_behavior": bool(
                cross_probe["contained_gain_from_learned_state"] >= p.cross_generalization_gain_floor
                if not is_write_cut else abs(cross_probe["contained_gain_from_learned_state"]) <= p.control_gain_abs_ceiling
            ),
            "cross_generalized_edge": bool(
                cross_edge >= p.cross_generalization_edge_floor if not is_write_cut else abs(cross_edge) <= 1.0e-12
            ),
            "ordinary_physical_owner": bool(source_probe["ordinary_physical_owner"] and cross_probe["ordinary_physical_owner"]),
        },
    }


def _record_key(seed: int, world: str, training_recoding: str, arm: str) -> str:
    return f"{seed}__{world}__{training_recoding}__{arm}"


def assemble_development(*, record_dir: Path, output_root: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    records: dict[str, Any] = {}
    sources = []
    intact_rows = []
    for seed in p.seeds:
        combos = {}
        source_ok = cross_ok = control_ok = True
        for world in WORLDS:
            for recoding in RECODINGS:
                arms = {}
                for arm in ARMS:
                    key = _record_key(seed, world, recoding, arm)
                    path = record_dir / f"{key}.json"
                    if not path.is_file():
                        raise RuntimeError(f"SG-51 missing record: {key}")
                    row = json.loads(path.read_text(encoding="utf-8"))
                    expected = (int(seed), world, recoding, arm)
                    actual = (int(row["seed"]), row["world"], row["training_recoding"], row["arm"])
                    if actual != expected:
                        raise RuntimeError(f"SG-51 record identity mismatch: {key}")
                    records[key] = row; arms[arm] = row
                intact = arms["intact"]; cut = arms["plasticity-write-cut"]
                same = intact["source_recoding_probe"]; cross = intact["cross_recoding_probe"]
                combo = {
                    "world": world,
                    "training_recoding": recoding,
                    "source_recoding_behavior_gain": float(same["contained_gain_from_learned_state"]),
                    "cross_recoding_behavior_gain": float(cross["contained_gain_from_learned_state"]),
                    "source_recoding_edge_alignment": float(same["target_relative_causal_edge_alignment"]),
                    "cross_recoding_edge_alignment": float(cross["target_relative_causal_edge_alignment"]),
                    "edge_alignment_sign_flip_exact": bool(intact["edge_alignment_sign_flip_exact"]),
                    "source_retention_qualified": bool(intact["gates"]["source_retained_behavior"] and intact["gates"]["source_retained_edge"]),
                    "cross_generalization_qualified": bool(intact["gates"]["cross_generalized_behavior"] and intact["gates"]["cross_generalized_edge"]),
                    "write_cut_controls_healthy": bool(
                        cut["gates"]["source_retained_behavior"] and cut["gates"]["source_retained_edge"]
                        and cut["gates"]["cross_generalized_behavior"] and cut["gates"]["cross_generalized_edge"]
                    ),
                    "training_chain_healthy": bool(intact["gates"]["training_causal_chain_healthy"]),
                }
                combos[f"{world}|{recoding}"] = combo
                intact_rows.append(combo)
                source_ok &= combo["source_retention_qualified"] and combo["training_chain_healthy"]
                cross_ok &= combo["cross_generalization_qualified"]
                control_ok &= combo["write_cut_controls_healthy"]
        sources.append({
            "seed": int(seed),
            "combinations": combos,
            "source_retention_supported": bool(source_ok),
            "cross_recoding_generalization_supported": bool(cross_ok),
            "controls_healthy": bool(control_ok),
        })
    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-COMPLETE-EXISTING-NETWORK-CROSS-RECODING-BOUNDARY",
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "record_count": len(records),
        "source_count": len(sources),
        "source_retention_supported_source_count": sum(int(s["source_retention_supported"] and s["controls_healthy"]) for s in sources),
        "cross_recoding_generalization_supported_source_count": sum(int(s["cross_recoding_generalization_supported"] and s["controls_healthy"]) for s in sources),
        "edge_alignment_sign_flip_combination_count": sum(int(r["edge_alignment_sign_flip_exact"]) for r in intact_rows),
        "mean_source_recoding_behavior_gain": float(np.mean([r["source_recoding_behavior_gain"] for r in intact_rows])),
        "mean_cross_recoding_behavior_gain": float(np.mean([r["cross_recoding_behavior_gain"] for r in intact_rows])),
        "mean_source_recoding_edge_alignment": float(np.mean([r["source_recoding_edge_alignment"] for r in intact_rows])),
        "mean_cross_recoding_edge_alignment": float(np.mean([r["cross_recoding_edge_alignment"] for r in intact_rows])),
        "sources": sources,
        "generalization_qualified": False,
        "claim_boundary": "existing SG-38/44 network zero-shot cross-Action-recoding transfer boundary only; no new prediction/generalization/topology layer and no selection claim",
        "record_digest": _canonical_sha256({k: records[k] for k in sorted(records)}),
    }
    _write_json(output_root / "development_report.json", report)
    return report


def run_development(*, output_root: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate(); record_dir = output_root / "records"; record_dir.mkdir(parents=True, exist_ok=True)
    for seed in p.seeds:
        for world in WORLDS:
            for recoding in RECODINGS:
                for arm in ARMS:
                    key = _record_key(seed, world, recoding, arm)
                    row = run_record(seed=seed, world=world, training_recoding=recoding, arm=arm, runtime_dir=output_root / "runtime" / key, p=p)
                    _write_json(record_dir / f"{key}.json", row)
    return assemble_development(record_dir=record_dir, output_root=output_root, p=p)


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description="SG-51 existing-network cross-recoding generalization boundary")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run-record"); r.add_argument("--seed", type=int, required=True); r.add_argument("--world", choices=WORLDS, required=True); r.add_argument("--training-recoding", choices=RECODINGS, required=True); r.add_argument("--arm", choices=ARMS, required=True); r.add_argument("--runtime-dir", type=Path, required=True); r.add_argument("--output", type=Path, required=True)
    d = sub.add_parser("run-development"); d.add_argument("--output-root", type=Path, required=True)
    a = sub.add_parser("assemble"); a.add_argument("--record-dir", type=Path, required=True); a.add_argument("--output-root", type=Path, required=True)
    args = ap.parse_args(); p = Parameters(); p.validate()
    if args.cmd == "run-record":
        row = run_record(seed=args.seed, world=args.world, training_recoding=args.training_recoding, arm=args.arm, runtime_dir=args.runtime_dir, p=p); _write_json(args.output, row); return
    if args.cmd == "run-development":
        print(json.dumps(run_development(output_root=args.output_root, p=p), ensure_ascii=False, indent=2)); return
    print(json.dumps(assemble_development(record_dir=args.record_dir, output_root=args.output_root, p=p), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
