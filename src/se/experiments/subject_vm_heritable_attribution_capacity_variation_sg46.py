"""SG-46: outcome-free heritable variation in attribution-learning capacity.

This development asks whether the already-existing, role-neutral
feedback-plasticity birth mutation owner creates *selectable substrate* before
we run any multi-generation ecological selection.

No outcome is visible while variants are generated.  Only generic local
eligibility participation/gates mutate.  Learned deltas, dynamic eligibility
and ThoughtEvent history remain phenotype state and start at zero.  The final
structural variants are then evaluated in the unchanged SG-38/SG-44 robbery
attribution task using paired evaluation seeds.

This study does not add a prediction/generalization/topology layer and does not
select or feed back the best observed variant.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
    SubjectVMFeedbackPlasticityEvolutionConfig,
    SubjectVMRuntime,
    resolve_causal_action_thought_ancestry,
)
from .catalytic_feedback_network_incubation_f1 import Parameters as F1Parameters
from .subject_vm_attribution_learning_inheritance_sg45 import _set_pair_policy
from .subject_vm_original_thought_attribution_sg38 import (
    ACTION_NODE_A,
    ACTION_NODE_B,
    EDGE_A_TO_ACTION_A,
    EDGE_A_TO_ACTION_B,
    EDGE_B_TO_ACTION_A,
    EDGE_B_TO_ACTION_B,
    EARLY_STAGE,
    LATE_STAGE,
    Parameters as SG38Parameters,
    _attack,
    _cfg,
    _commit_existence_feedback,
    _configure_graph,
    _contained_action,
    _event_id,
    _feedback_step,
    _reset_episode,
    _setup_contact,
    _stage_action,
)

STAGE = "SG-46"
RECORD_SCHEMA = "se-subject-vm-heritable-attribution-capacity-variation-sg46-record-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-heritable-attribution-capacity-variation-sg46-development-v1"
DEVELOPMENT_SEEDS = (46001, 46002)
WORLDS = ("exposure-causal", "defense-causal")
RECODINGS = ("rest-contained", "signal-contained")
VARIANT_COUNT = 8
MUTATED_VARIANT_COUNT = 7


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    variant_count: int = VARIANT_COUNT
    standing_variation_generations: int = 3
    training_episodes: int = 48

    # Reuse the already-existing F1 role-neutral standing plasticity mutation.
    mutation_probability: float = 0.75
    node_eligibility_probability: float = 0.50
    edge_eligibility_probability: float = 0.50
    disable_probability: float = 0.05
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5

    def validate(self) -> None:
        f1 = F1Parameters()
        if self.seeds != DEVELOPMENT_SEEDS:
            raise ValueError("SG-46 development seeds changed")
        if (self.variant_count, self.standing_variation_generations, self.training_episodes) != (8, 3, 48):
            raise ValueError("SG-46 development scale changed")
        expected = (
            f1.standing_plasticity_mutation_probability,
            f1.node_eligibility_probability,
            f1.edge_eligibility_probability,
            f1.eligibility_disable_probability,
            f1.gate_mutation_std,
            f1.gate_min,
            f1.gate_max,
        )
        actual = (
            self.mutation_probability,
            self.node_eligibility_probability,
            self.edge_eligibility_probability,
            self.disable_probability,
            self.gate_mutation_std,
            self.gate_min,
            self.gate_max,
        )
        if actual != expected:
            raise ValueError("SG-46 must reuse F1 standing feedback-plasticity mutation constants")

    def sg38(self, seed: int) -> SG38Parameters:
        return SG38Parameters(seeds=(int(seed),), training_episodes=self.training_episodes, probe_draws=24)


def _full_structure_sha(storage, row: int) -> str:
    h = hashlib.sha256()
    for name in storage.structural_array_names():
        value = np.ascontiguousarray(np.asarray(getattr(storage, name)[row]))
        h.update(name.encode("utf-8"))
        h.update(str(value.dtype).encode("ascii"))
        h.update(str(value.shape).encode("ascii"))
        h.update(value.tobytes())
    return h.hexdigest()


def _copy_structure(source, source_row: int, destination, destination_row: int) -> None:
    if source.structural_array_names() != destination.structural_array_names():
        raise RuntimeError("SG-46 structural owner list mismatch")
    for name in destination.structural_array_names():
        getattr(destination, name)[destination_row] = getattr(source, name)[source_row]
    destination.validate_internal()


def _dynamic_zero(storage, row: int) -> bool:
    arrays = (
        "node_learned_bias_delta",
        "edge_learned_forward_gate_delta",
        "node_eligibility_value",
        "node_eligibility_fast_value",
        "node_eligibility_age",
        "edge_policy_eligibility_value",
        "edge_policy_eligibility_fast_value",
        "edge_policy_eligibility_age",
        "eligibility_value",
        "eligibility_fast_value",
        "eligibility_age",
    )
    return all(bool(np.all(np.asarray(getattr(storage, name)[row]) == 0)) for name in arrays)


def _evolution_subject_vm_cfg(seed: int, p: Parameters):
    sgp = p.sg38(seed)
    base = _cfg(seed=seed, arm="intact", recoding="rest-contained", p=sgp)
    evolution = SubjectVMFeedbackPlasticityEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=p.mutation_probability,
        node_eligibility_probability=p.node_eligibility_probability,
        edge_eligibility_probability=p.edge_eligibility_probability,
        disable_probability=p.disable_probability,
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
    )
    vm = replace(
        base.subject_vm,
        feedback_plasticity=replace(base.subject_vm.feedback_plasticity, evolution=evolution),
        topology_evolution=replace(base.subject_vm.topology_evolution, enabled=False),
        feedback_ingress=replace(base.subject_vm.feedback_ingress, evolution=replace(base.subject_vm.feedback_ingress.evolution, enabled=False)),
    )
    cfg = replace(base, subject_vm=vm)
    validate_config(cfg)
    return cfg


def _base_structure(seed: int, runtime_dir: Path, p: Parameters) -> tuple[Any, int]:
    sgp = p.sg38(seed)
    cfg = _cfg(seed=seed, arm="intact", recoding="rest-contained", p=sgp)
    sim = Simulation(cfg, runtime_dir, backend="cpu")
    _requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
    _configure_graph(sim, responder=responder, arm="intact", p=sgp)
    return sim.subject_vm.storage, responder


def _generate_variants(seed: int, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    """Generate base + seven mutated variants with no world/outcome/selection."""
    p.validate()
    source, source_row = _base_structure(seed, runtime_dir / "base", p)
    assert source is not None
    cfg = _evolution_subject_vm_cfg(seed, p).subject_vm

    lineage_count = MUTATED_VARIANT_COUNT
    capacity = lineage_count * 2
    parent = np.arange(lineage_count, dtype=np.int32)
    child = np.arange(lineage_count, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[parent] = np.uint64(seed * 1_000_000) + np.arange(1, lineage_count + 1, dtype=np.uint64)
    subject_ids[parent] = np.uint64(seed * 1_000_000 + 500_000) + np.arange(1, lineage_count + 1, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=parent,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    assert storage is not None
    for row in parent.tolist():
        _copy_structure(source, source_row, storage, int(row))

    generation_accounting: list[dict[str, Any]] = []
    for generation in range(1, p.standing_variation_generations + 1):
        before = asdict(runtime.feedback_plasticity_accounting)
        base_id = np.uint64((seed + generation) * 10_000_000)
        entity_ids[child] = base_id + np.arange(1, lineage_count + 1, dtype=np.uint64)
        subject_ids[child] = base_id + np.uint64(5_000_000) + np.arange(1, lineage_count + 1, dtype=np.uint64)
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        after = asdict(runtime.feedback_plasticity_accounting)
        generation_accounting.append(
            {
                "generation": generation,
                "accounting_delta": {key: int(after[key]) - int(before[key]) for key in after},
                "dynamic_zero_all": bool(all(_dynamic_zero(storage, int(row)) for row in child.tolist())),
                "thought_history_zero_all": bool(
                    runtime.thought_event_arena is None
                    or all(int(runtime.thought_event_arena.event_count[int(row)]) == 0 for row in child.tolist())
                ),
            }
        )
        runtime.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent] = 0
        subject_ids[parent] = 0
        parent, child = child, parent

    variants: list[dict[str, Any]] = [
        {
            "variant": 0,
            "kind": "base",
            "structure_sha256": _full_structure_sha(source, source_row),
            "structure": {name: np.asarray(getattr(source, name)[source_row]).copy() for name in source.structural_array_names()},
            "dynamic_zero": True,
            "thought_history_zero": True,
        }
    ]
    for index, row in enumerate(parent.tolist(), start=1):
        variants.append(
            {
                "variant": index,
                "kind": "mutated",
                "structure_sha256": _full_structure_sha(storage, int(row)),
                "structure": {name: np.asarray(getattr(storage, name)[int(row)]).copy() for name in storage.structural_array_names()},
                "dynamic_zero": _dynamic_zero(storage, int(row)),
                "thought_history_zero": bool(runtime.thought_event_arena is None or int(runtime.thought_event_arena.event_count[int(row)]) == 0),
            }
        )

    # Full authoritative no-mutation inheritance audit for every final variant.
    inheritance_exact: list[bool] = []
    mutation_disabled_cfg = replace(cfg, feedback_plasticity=replace(cfg.feedback_plasticity, evolution=SubjectVMFeedbackPlasticityEvolutionConfig()))
    for item in variants:
        ids = np.asarray([1, 2], dtype=np.uint64)
        subjects = np.asarray([101, 102], dtype=np.uint64)
        replica = SubjectVMRuntime.initialize(
            mutation_disabled_cfg,
            entity_capacity=2,
            active_rows=np.asarray([0], dtype=np.int32),
            entity_ids=ids,
            subject_ids=subjects,
        )
        rst = replica.storage
        assert rst is not None
        for name in rst.structural_array_names():
            getattr(rst, name)[0] = item["structure"][name]
        rst.validate_internal()
        before_sha = _full_structure_sha(rst, 0)
        replica.inherit_births(np.asarray([0], dtype=np.int32), np.asarray([1], dtype=np.int32), ids, subjects)
        inheritance_exact.append(before_sha == _full_structure_sha(rst, 1) and _dynamic_zero(rst, 1))

    return {
        "variants": variants,
        "generation_accounting": generation_accounting,
        "authoritative_structural_arrays": list(source.structural_array_names()),
        "unique_structure_count": len({item["structure_sha256"] for item in variants}),
        "mutated_from_base_count": sum(item["structure_sha256"] != variants[0]["structure_sha256"] for item in variants[1:]),
        "inheritance_replica_exact_count": sum(inheritance_exact),
    }


def _train_edge_only(
    sim: Simulation,
    *,
    responder: int,
    requester: int,
    object_index: int,
    world: str,
    recoding: str,
    namespace: str,
    p: SG38Parameters,
) -> dict[str, Any]:
    ground = True
    thought = True
    prewrite = True
    loss_count = 0
    for episode in range(p.training_episodes):
        _reset_episode(sim, responder=responder, requester=requester, object_index=object_index, p=p)
        start = sim.subject_vm.storage.edge_learned_forward_gate_delta[responder, :4].copy()
        _ea, early_action_event, early_thought = _stage_action(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=EARLY_STAGE,
            root_event_id=_event_id(int(sim.cfg.run.seed), recoding, namespace, world, episode, "early-root"),
            parent_event_id=0,
            recall_enabled=True,
            p=p,
        )
        attack = None
        if world == "exposure-causal":
            attack = _attack(sim, requester=requester, responder=responder, object_index=object_index, p=p)
        else:
            store = sim.environment.object_store
            sim.environment.object_custody_system.stage_release(store, object_id=int(store.object_id[object_index]))
            store.material_state[object_index, :] = np.float32(0.0)
            store.material_state[object_index, 0] = np.float32(p.material_amount)
            _setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
            sim.tick += 1
        _la, late_action_event, _late_thought = _stage_action(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=LATE_STAGE,
            root_event_id=_event_id(int(sim.cfg.run.seed), recoding, namespace, world, episode, "late-root"),
            parent_event_id=early_thought,
            recall_enabled=True,
            requester_contact=True,
            p=p,
        )
        if world == "defense-causal":
            attack = _attack(sim, requester=requester, responder=responder, object_index=object_index, p=p)
        assert attack is not None
        before = sim.subject_vm.storage.edge_learned_forward_gate_delta[responder, :4].copy()
        prewrite &= bool(np.array_equal(before, start))
        expected_event = early_action_event if world == "exposure-causal" else late_action_event
        ground &= int(attack["conditioning_event_id"]) == int(expected_event)
        ancestry = resolve_causal_action_thought_ancestry(
            sim.subject_vm.thought_event_arena,
            subject_id=int(sim.entities.primary_subject_id[responder]),
            source_action_event_id=int(expected_event),
            max_depth=16,
        )
        thought &= bool(ancestry.source_thought_event_found)
        loss = float(attack["settled_amount"]) > 0.0
        loss_count += int(loss)
        _commit_existence_feedback(
            sim,
            responder=responder,
            event_id=_event_id(int(sim.cfg.run.seed), recoding, namespace, world, episode, "existence"),
            loss=loss,
            settled_amount=float(attack["settled_amount"]),
            p=p,
        )
        _feedback_step(sim, responder=responder, arm="intact", p=p)

    st = sim.subject_vm.storage
    learned = st.edge_learned_forward_gate_delta[responder, :4].astype(np.float64)
    contained_node = ACTION_NODE_A if _contained_action(recoding) == int(Action.REST) else ACTION_NODE_B
    exposed_node = ACTION_NODE_B if contained_node == ACTION_NODE_A else ACTION_NODE_A
    edge_by = {
        (EARLY_STAGE, ACTION_NODE_A): EDGE_A_TO_ACTION_A,
        (EARLY_STAGE, ACTION_NODE_B): EDGE_A_TO_ACTION_B,
        (LATE_STAGE, ACTION_NODE_A): EDGE_B_TO_ACTION_A,
        (LATE_STAGE, ACTION_NODE_B): EDGE_B_TO_ACTION_B,
    }
    alignment = {
        stage: float(learned[edge_by[(stage, contained_node)]] - learned[edge_by[(stage, exposed_node)]])
        for stage in (EARLY_STAGE, LATE_STAGE)
    }
    causal = EARLY_STAGE if world == "exposure-causal" else LATE_STAGE
    return {
        "world": world,
        "recoding": recoding,
        "stage_edge_alignment": alignment,
        "causal_edge_alignment": float(alignment[causal]),
        "learned_edge_delta": [float(value) for value in learned.tolist()],
        "causal_ground_truth_exact": bool(ground),
        "causal_thought_found": bool(thought),
        "pre_delayed_write_exact": bool(prewrite),
        "loss_fraction": float(loss_count / p.training_episodes),
    }


def _evaluate_variant(
    *,
    source_seed: int,
    variant: dict[str, Any],
    runtime_root: Path,
    p: Parameters,
) -> dict[str, Any]:
    conditions: dict[str, Any] = {}
    for world_index, world in enumerate(WORLDS):
        for recoding_index, recoding in enumerate(RECODINGS):
            # Same evaluation seed for all variants in the same source/condition.
            evaluation_seed = int(source_seed * 100 + 1000 + world_index * 10 + recoding_index)
            sgp = p.sg38(evaluation_seed)
            cfg = _cfg(seed=evaluation_seed, arm="intact", recoding=recoding, p=sgp)
            sim = Simulation(cfg, runtime_root / f"{world}__{recoding}", backend="cpu")
            requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
            _configure_graph(sim, responder=responder, arm="intact", p=sgp)
            _set_pair_policy(sim, responder=responder)
            st = sim.subject_vm.storage
            assert st is not None
            if tuple(variant["structure"]) != st.structural_array_names():
                raise RuntimeError("SG-46 evaluation structural owner list mismatch")
            for name in st.structural_array_names():
                getattr(st, name)[responder] = variant["structure"][name]
            st.validate_internal()
            if not _dynamic_zero(st, responder):
                raise RuntimeError("SG-46 fresh evaluation started with nonzero dynamic learning state")
            sim.tick = 30_000 + (evaluation_seed % 1000)
            result = _train_edge_only(
                sim,
                responder=responder,
                requester=requester,
                object_index=0,
                world=world,
                recoding=recoding,
                namespace=f"sg46|{source_seed}|v{variant['variant']}",
                p=sgp,
            )
            conditions[f"{world}|{recoding}"] = result

    reweight: dict[str, float] = {}
    recoding_capacity: dict[str, float] = {}
    for recoding in RECODINGS:
        exposure = conditions[f"exposure-causal|{recoding}"]
        defense = conditions[f"defense-causal|{recoding}"]
        exposure_diff = float(exposure["stage_edge_alignment"][EARLY_STAGE] - exposure["stage_edge_alignment"][LATE_STAGE])
        defense_diff = float(defense["stage_edge_alignment"][EARLY_STAGE] - defense["stage_edge_alignment"][LATE_STAGE])
        reweight[recoding] = float(exposure_diff - defense_diff)
        recoding_capacity[recoding] = float((exposure["causal_edge_alignment"] + defense["causal_edge_alignment"]) / 2.0)
    causal_edges = [float(row["causal_edge_alignment"]) for row in conditions.values()]
    return {
        "variant": int(variant["variant"]),
        "kind": variant["kind"],
        "structure_sha256": variant["structure_sha256"],
        "conditions": conditions,
        "distributed_reweight": reweight,
        "recoding_mean_causal_edge": recoding_capacity,
        "mean_causal_edge": float(np.mean(causal_edges, dtype=np.float64)),
        "min_causal_edge": float(min(causal_edges)),
        "mean_distributed_reweight": float(np.mean(list(reweight.values()), dtype=np.float64)),
        "min_distributed_reweight": float(min(reweight.values())),
        "all_causal_ground_truth_exact": bool(all(row["causal_ground_truth_exact"] for row in conditions.values())),
        "all_causal_thought_found": bool(all(row["causal_thought_found"] for row in conditions.values())),
        "all_pre_delayed_write_exact": bool(all(row["pre_delayed_write_exact"] for row in conditions.values())),
    }


def run_source(*, seed: int, output_root: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    if seed not in p.seeds:
        raise ValueError("SG-46 source seed outside frozen development panel")
    generation = _generate_variants(seed, output_root / "variant_generation", p)
    variants_out: list[dict[str, Any]] = []
    for variant in generation["variants"]:
        variants_out.append(
            _evaluate_variant(
                source_seed=seed,
                variant=variant,
                runtime_root=output_root / "evaluation" / f"variant_{variant['variant']}",
                p=p,
            )
        )

    means = [row["mean_causal_edge"] for row in variants_out]
    minima = [row["min_causal_edge"] for row in variants_out]
    reweights = [row["mean_distributed_reweight"] for row in variants_out]
    rest = [row["recoding_mean_causal_edge"]["rest-contained"] for row in variants_out]
    signal = [row["recoding_mean_causal_edge"]["signal-contained"] for row in variants_out]
    corr = float(np.corrcoef(np.asarray(rest), np.asarray(signal))[0, 1]) if np.std(rest) > 0 and np.std(signal) > 0 else 0.0
    report = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "seed": int(seed),
        "parameters": asdict(p),
        "generation": {
            key: value for key, value in generation.items() if key != "variants"
        },
        "variants": variants_out,
        "source_health": {
            "unique_structure_count": int(generation["unique_structure_count"]),
            "mutated_from_base_count": int(generation["mutated_from_base_count"]),
            "inheritance_replica_exact_count": int(generation["inheritance_replica_exact_count"]),
            "dynamic_zero_variant_count": int(sum(bool(row["dynamic_zero"]) for row in generation["variants"])),
            "thought_history_zero_variant_count": int(sum(bool(row["thought_history_zero"]) for row in generation["variants"])),
            "mean_causal_edge_range": float(max(means) - min(means)),
            "min_causal_edge_range": float(max(minima) - min(minima)),
            "mean_distributed_reweight_range": float(max(reweights) - min(reweights)),
            "recoding_capacity_correlation": corr,
        },
        "claim_boundary": "outcome-free generic heritable plasticity-structure variation source health only; no ecological selection, no outcome-conditioned variant choice, no acquired-content inheritance, no prediction/generalization/topology layer",
    }
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / "source_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def assemble(*, source_root: Path, output: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    sources = []
    for seed in p.seeds:
        path = source_root / str(seed) / "source_report.json"
        if not path.is_file():
            raise RuntimeError(f"SG-46 missing source report: {seed}")
        row = json.loads(path.read_text(encoding="utf-8"))
        if row.get("schema") != RECORD_SCHEMA or int(row.get("seed", -1)) != int(seed):
            raise RuntimeError(f"SG-46 source identity mismatch: {seed}")
        sources.append(row)
    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-COMPLETE",
        "parameters": asdict(p),
        "source_count": len(sources),
        "sources": [
            {
                "seed": row["seed"],
                "source_health": row["source_health"],
                "variant_summaries": [
                    {
                        key: variant[key]
                        for key in (
                            "variant",
                            "kind",
                            "structure_sha256",
                            "mean_causal_edge",
                            "min_causal_edge",
                            "mean_distributed_reweight",
                            "min_distributed_reweight",
                            "recoding_mean_causal_edge",
                            "all_causal_ground_truth_exact",
                            "all_causal_thought_found",
                            "all_pre_delayed_write_exact",
                        )
                    }
                    for variant in row["variants"]
                ],
            }
            for row in sources
        ],
        "claim_boundary": "development describes whether role-neutral inherited plasticity mutation creates structurally heritable attribution-learning-capacity variation before any ecological selection; it does not qualify selection or a new network layer",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="SG-46 heritable attribution-learning-capacity variation")
    sub = parser.add_subparsers(dest="command", required=True)
    source = sub.add_parser("run-source")
    source.add_argument("--seed", type=int, required=True)
    source.add_argument("--output-root", type=Path, required=True)
    assembly = sub.add_parser("assemble")
    assembly.add_argument("--source-root", type=Path, required=True)
    assembly.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "run-source":
        result = run_source(seed=args.seed, output_root=args.output_root / str(args.seed))
        print(json.dumps({"seed": result["seed"], "source_health": result["source_health"]}, ensure_ascii=False))
    else:
        result = assemble(source_root=args.source_root, output=args.output)
        print(json.dumps({"status": result["status"], "source_count": result["source_count"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
