"""Formal record runner for the frozen v0.405 intrinsic-alignment discriminator.

Preregistration never calls this runner.  Formal execution is legal only after a
clean preregistration commit and produces eight single-use shared-world records.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))

import bank  # noqa: E402
from contract import (  # noqa: E402
    ECOLOGY_SEEDS,
    PANEL_ECOLOGY,
    RECORD_SCHEMA,
    STANDING_SEEDS,
    STUDY_ID,
    TARGET,
    VARIANT_BANK,
    Parameters,
    canonical_sha256,
    record_filename,
    record_identities,
    verify_bank,
    verify_target,
)
from se.experiments import catalytic_feedback_network_incubation_f1 as f1  # noqa: E402
from se.experiments import catalytic_feedback_network_incubation_f1_within_world_selection as shared  # noqa: E402
from se.cfg import validate_config  # noqa: E402

STRUCTURE_ARMS = ("matched-preintrinsic-template", "intrinsic-period-bias")


def _f1_parameters(p: Parameters) -> f1.Parameters:
    fp = replace(
        f1.Parameters(),
        founders=p.founders,
        max_entities=p.max_entities,
        cycles=p.cycles,
        objects_per_cycle=p.objects_per_cycle,
        material_per_channel_per_object=p.material_per_channel_per_object,
        experience_density_multiplier=p.experience_density_multiplier,
    )
    fp.validate()
    return fp


def _ecology_cfg(*, seed: int, p: f1.Parameters):
    cfg = f1._formal_cfg(seed=int(seed), p=p)
    subject_vm = f1._subject_vm_config(p, plasticity_enabled=True, mutation_profile="none")
    cfg = replace(
        cfg,
        policy=replace(cfg.policy, mutation_probability=0.0, mutation_std=0.0),
        subject_vm=subject_vm,
    )
    validate_config(cfg)
    return cfg


def _config_audit(*, seed: int, p: f1.Parameters) -> dict[str, Any]:
    cfg = _ecology_cfg(seed=seed, p=p)
    topo = cfg.subject_vm.topology_evolution
    feedback = cfg.subject_vm.feedback_ingress.evolution
    plasticity = cfg.subject_vm.feedback_plasticity.evolution
    topology_fields = (
        topo.node_expression_probability,
        topo.node_operator_probability,
        topo.node_phase_probability,
        topo.node_period_probability,
        topo.node_bias_probability,
        topo.node_input_probability,
        topo.node_output_probability,
        topo.node_modulation_probability,
        topo.node_retention_probability,
        topo.edge_expression_probability,
        topo.edge_routing_probability,
        topo.edge_parameter_probability,
    )
    return {
        "topology_mutation_probability_zero": float(topo.mutation_probability) == 0.0,
        "all_topology_field_probabilities_zero": all(float(v) == 0.0 for v in topology_fields),
        "feedback_mutation_probability_zero": float(feedback.mutation_probability) == 0.0,
        "feedback_field_probabilities_zero": bool(
            float(feedback.port_mutation_probability) == 0.0
            and float(feedback.gate_mutation_probability) == 0.0
        ),
        "plasticity_evolution_disabled_or_zero": bool(
            not plasticity.enabled or float(plasticity.mutation_probability) == 0.0
        ),
        "inherited_linear_policy_mutation_zero": bool(
            float(cfg.policy.mutation_probability) == 0.0 and float(cfg.policy.mutation_std) == 0.0
        ),
    }


def placement_labels(*, panel_index: int, ecology_seed: int, count: int = 32) -> tuple[int, ...]:
    labels = list(range(int(count)))
    labels.sort(
        key=lambda label: hashlib.sha256(
            f"{STUDY_ID}|placement|{int(panel_index)}|{int(ecology_seed)}|{int(label)}".encode()
        ).digest()
    )
    return tuple(labels)


def _load_panel(panel_index: int) -> tuple[dict[str, Any], dict[int, dict[str, Any]]]:
    verify_bank(bank_path=VARIANT_BANK)
    data = json.loads(VARIANT_BANK.read_text(encoding="utf-8"))
    panel = data["panels"][int(panel_index)]
    if int(panel["panel_index"]) != int(panel_index):
        raise ValueError("variant bank panel identity drift")
    variants = {int(row["label"]): row for row in panel["variants"]}
    if set(variants) != set(range(32)):
        raise ValueError("variant bank label set drift")
    return panel, variants


def _global_accounting_snapshot(original: Any):
    def wrapped(sim: Any, lineage_to_cohort: dict[int, str]) -> dict[str, Any]:
        payload = original(sim, lineage_to_cohort)
        topo = asdict(sim.subject_vm.topology_evolution_accounting)
        feedback = asdict(sim.subject_vm.feedback_ingress_accounting)
        plasticity = asdict(sim.subject_vm.feedback_plasticity_accounting)
        for cohort in shared.COHORTS:
            payload[cohort]["global_topology_evolution_accounting"] = topo
            payload[cohort]["global_feedback_evolution_accounting"] = feedback
            payload[cohort]["global_plasticity_evolution_accounting"] = plasticity
        return payload
    return wrapped


def _evolution_mutation_zero(final_cohorts: dict[str, Any]) -> dict[str, Any]:
    intact = final_cohorts[shared.COHORTS[0]]
    topo = intact["global_topology_evolution_accounting"]
    feedback = intact["global_feedback_evolution_accounting"]
    plasticity = intact["global_plasticity_evolution_accounting"]
    return {
        "topology_mutated_births_zero": int(topo["mutated_births"]) == 0,
        "topology_period_mutations_zero": int(topo["node_period_mutations"]) == 0,
        "topology_bias_mutations_zero": int(topo["node_bias_mutations"]) == 0,
        "feedback_mutated_births_zero": int(feedback["mutated_births"]) == 0,
        "plasticity_mutated_births_zero": int(plasticity["mutated_births"]) == 0,
        "topology_accounting": topo,
        "feedback_accounting": feedback,
        "plasticity_accounting": plasticity,
    }


def run_record(
    *,
    target: Path,
    output_root: Path,
    panel_index: int,
    ecology_seed: int,
    structure_arm: str,
) -> dict[str, Any]:
    verification = verify_target(target=target)
    p = Parameters(); p.validate()
    if structure_arm not in STRUCTURE_ARMS:
        raise ValueError("unknown alignment structure arm")
    if not 0 <= int(panel_index) < 2:
        raise ValueError("alignment panel index outside target")
    if int(ecology_seed) not in PANEL_ECOLOGY[int(panel_index)]:
        raise ValueError("alignment ecology seed outside panel target")
    output_root.mkdir(parents=True, exist_ok=True)
    records_dir = output_root / "records"
    records_dir.mkdir(parents=True, exist_ok=True)
    record_path = records_dir / record_filename(panel_index, ecology_seed, structure_arm)
    if record_path.exists():
        raise FileExistsError(f"single-use alignment record already exists: {record_path}")

    panel, variants = _load_panel(int(panel_index))
    labels = placement_labels(panel_index=int(panel_index), ecology_seed=int(ecology_seed), count=p.pairs)
    selected_field = "base" if structure_arm == STRUCTURE_ARMS[0] else "intrinsic"
    expected_hash_field = (
        "base_structure_sha256" if structure_arm == STRUCTURE_ARMS[0] else "intrinsic_structure_sha256"
    )
    fp = _f1_parameters(p)
    config_audit = _config_audit(seed=int(ecology_seed), p=fp)
    if not all(config_audit.values()):
        raise RuntimeError("alignment ecological mutation-off config gate failed")

    originals = {
        "cfg": shared._formal_cfg,
        "prime": shared._prime_learning_standing_variation,
        "pair_founders": shared._pair_founders,
        "pair_outcomes": shared._pair_outcomes,
        "snapshot": shared._cohort_snapshot,
    }
    standing_install: dict[str, Any] = {}
    donor_entity_to_label: dict[int, int] = {}
    founder_lineage_to_label: dict[int, int] = {}

    def cfg_wrapper(*, seed: int, p: Any):
        return _ecology_cfg(seed=int(seed), p=p)

    def prime_wrapper(sim: Any, rows: np.ndarray, *, seed: int, p: Any):
        rows = np.asarray(rows, dtype=np.int32)
        if int(rows.size) != Parameters().pairs:
            raise RuntimeError("alignment prime donor count drift")
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("alignment requires SubjectVM storage")
        install_rows: list[dict[str, Any]] = []
        for position, row in enumerate(rows.tolist()):
            label = int(labels[position])
            variant = variants[label]
            bank.install_structure(storage, int(row), variant[selected_field])
            entity_id = int(sim.entities.entity_id[int(row)])
            donor_entity_to_label[entity_id] = label
            install_rows.append(
                {
                    "position": int(position),
                    "row": int(row),
                    "donor_entity_id": entity_id,
                    "label": label,
                    "structure_sha256": str(variant[expected_hash_field]),
                }
            )
        storage.validate_internal()
        fingerprint = canonical_sha256(
            [{k: r[k] for k in ("position", "donor_entity_id", "label", "structure_sha256")} for r in install_rows]
        )
        audit = {
            "schema": "se-subject-vm-intrinsic-alignment-standing-install-v1",
            "panel_index": int(panel_index),
            "standing_seed": int(STANDING_SEEDS[int(panel_index)]),
            "ecology_seed": int(ecology_seed),
            "structure_arm": structure_arm,
            "label_permutation": list(labels),
            "placement_fingerprint": fingerprint,
            "installed_count": int(len(install_rows)),
            "uses_world_state": False,
            "uses_outcome": False,
            "uses_fitness_or_survival": False,
            "structure_selected_by_result": False,
            "rows": install_rows,
        }
        standing_install.update(audit)
        return audit

    def pair_founders_wrapper(sim: Any, rows: np.ndarray, *, seed: int, p: Any):
        audit, lineage_to_cohort, pair_records = originals["pair_founders"](
            sim, rows, seed=int(seed), p=p
        )
        labels_seen: set[int] = set()
        augmented: list[dict[str, Any]] = []
        for pair in pair_records:
            donor_entity = int(pair["donor_entity_id"])
            label = donor_entity_to_label.get(donor_entity)
            if label is None:
                raise RuntimeError("alignment donor label missing after pairing")
            labels_seen.add(int(label))
            founder_lineage_to_label[int(pair["donor_lineage_subject_id"])] = int(label)
            founder_lineage_to_label[int(pair["mate_lineage_subject_id"])] = int(label)
            augmented.append({**pair, "variant_label": int(label)})
        if labels_seen != set(range(Parameters().pairs)):
            raise RuntimeError("alignment pair label coverage drift")
        audit = {
            **audit,
            "variant_label_set_exact": True,
            "variant_label_to_pair_fingerprint": canonical_sha256(
                [
                    {
                        "pair_index": int(row["pair_index"]),
                        "donor_entity_id": int(row["donor_entity_id"]),
                        "mate_entity_id": int(row["mate_entity_id"]),
                        "donor_cohort": str(row["donor_cohort"]),
                        "mate_cohort": str(row["mate_cohort"]),
                        "variant_label": int(row["variant_label"]),
                    }
                    for row in augmented
                ]
            ),
        }
        return audit, lineage_to_cohort, augmented

    def pair_outcomes_wrapper(sim: Any, *, pair_records: list[dict[str, Any]], births_by_lineage: dict[int, int]):
        result = originals["pair_outcomes"](
            sim, pair_records=pair_records, births_by_lineage=births_by_lineage
        )
        living = np.asarray(
            sim.entities.lineage_subject_id[np.flatnonzero(sim.entities.alive)], dtype=np.uint64
        )
        ids, counts = np.unique(living, return_counts=True)
        alive_by_lineage = {
            int(k): int(v) for k, v in zip(ids.tolist(), counts.tolist(), strict=True)
        }
        observations: list[dict[str, Any]] = []
        for pair in pair_records:
            label = int(pair["variant_label"])
            donor_lineage = int(pair["donor_lineage_subject_id"])
            mate_lineage = int(pair["mate_lineage_subject_id"])
            donor_cohort = str(pair["donor_cohort"])
            mate_cohort = str(pair["mate_cohort"])
            intact_lineage = donor_lineage if donor_cohort == shared.COHORTS[0] else mate_lineage
            cut_lineage = donor_lineage if donor_cohort == shared.COHORTS[1] else mate_lineage
            intact_alive = int(alive_by_lineage.get(intact_lineage, 0))
            cut_alive = int(alive_by_lineage.get(cut_lineage, 0))
            intact_births = int(births_by_lineage.get(intact_lineage, 0))
            cut_births = int(births_by_lineage.get(cut_lineage, 0))
            observations.append(
                {
                    "pair_index": int(pair["pair_index"]),
                    "variant_label": label,
                    "donor_entity_id": int(pair["donor_entity_id"]),
                    "mate_entity_id": int(pair["mate_entity_id"]),
                    "donor_cohort": donor_cohort,
                    "mate_cohort": mate_cohort,
                    "intact_lineage_subject_id": int(intact_lineage),
                    "write_cut_lineage_subject_id": int(cut_lineage),
                    "intact_cumulative_births": intact_births,
                    "write_cut_cumulative_births": cut_births,
                    "intact_minus_cut_cumulative_births": int(intact_births - cut_births),
                    "intact_final_alive": intact_alive,
                    "write_cut_final_alive": cut_alive,
                    "intact_minus_cut_final_alive": int(intact_alive - cut_alive),
                    "base_structure_sha256": str(variants[label]["base_structure_sha256"]),
                    "intrinsic_structure_sha256": str(variants[label]["intrinsic_structure_sha256"]),
                    "intrinsic_delta_signature_sha256": str(variants[label]["intrinsic_delta_signature_sha256"]),
                    "base_learning_capable_structural": bool(variants[label]["base_learning_capable_structural"]),
                }
            )
        observations.sort(key=lambda row: int(row["variant_label"]))
        if [int(row["variant_label"]) for row in observations] != list(range(Parameters().pairs)):
            raise RuntimeError("alignment pair observation label set drift")
        result["pair_observations"] = observations
        return result

    shared._formal_cfg = cfg_wrapper
    shared._prime_learning_standing_variation = prime_wrapper
    shared._pair_founders = pair_founders_wrapper
    shared._pair_outcomes = pair_outcomes_wrapper
    shared._cohort_snapshot = _global_accounting_snapshot(originals["snapshot"])
    try:
        runtime_dir = output_root / "runtime" / record_filename(panel_index, ecology_seed, structure_arm).removesuffix(".json")
        world = shared._run_world(
            seed=int(ecology_seed),
            output_root=runtime_dir,
            p=fp,
        )
    finally:
        shared._formal_cfg = originals["cfg"]
        shared._prime_learning_standing_variation = originals["prime"]
        shared._pair_founders = originals["pair_founders"]
        shared._pair_outcomes = originals["pair_outcomes"]
        shared._cohort_snapshot = originals["snapshot"]

    pair_observations = world["pair_outcomes"].get("pair_observations", [])
    evolution = _evolution_mutation_zero(world["final_cohorts"])
    hard_shared = world["hard_mechanism_gate"]
    hard = {
        "all_shared_f1_hard_gates": bool(all(bool(v) for v in hard_shared.values())),
        "ecology_config_all_mutation_off": bool(all(config_audit.values())),
        "ecology_topology_mutation_zero": bool(
            evolution["topology_mutated_births_zero"]
            and evolution["topology_period_mutations_zero"]
            and evolution["topology_bias_mutations_zero"]
        ),
        "ecology_feedback_mutation_zero": bool(evolution["feedback_mutated_births_zero"]),
        "ecology_plasticity_structure_mutation_zero": bool(evolution["plasticity_mutated_births_zero"]),
        "standing_install_count_exact": int(standing_install.get("installed_count", -1)) == p.pairs,
        "pair_observation_count_exact": len(pair_observations) == p.pairs,
        "pair_label_set_exact": [int(row["variant_label"]) for row in pair_observations] == list(range(p.pairs)),
        "pairing_structure_exact": bool(world["hard_mechanism_gate"]["pairing_exact"]),
        "write_cut_intervention_nonzero": float(world["treatment_audit"]["cut_clear_reverted_l1"]) > 0.0,
        "write_cut_final_acquired_zero": float(world["treatment_audit"]["cut_final_acquired_l1"]) == 0.0,
        "both_cohorts_pay_plasticity_cost": bool(world["hard_mechanism_gate"]["both_cohorts_pay_plasticity_cost"]),
        "both_cohorts_receive_plasticity_updates": bool(world["hard_mechanism_gate"]["both_cohorts_receive_plasticity_updates"]),
        "all_eight_actions_observed": bool(world["hard_mechanism_gate"]["all_eight_actions_observed"]),
    }
    mechanically_valid = bool(all(hard.values()))
    record = {
        "schema": RECORD_SCHEMA,
        "study_id": STUDY_ID,
        "target_canonical_sha256": verification["canonical_sha256"],
        "target_file_sha256": verification["file_sha256"],
        "variant_bank_file_sha256": verification["bank_file_sha256"],
        "panel_index": int(panel_index),
        "standing_seed": int(STANDING_SEEDS[int(panel_index)]),
        "ecology_seed": int(ecology_seed),
        "structure_arm": structure_arm,
        "parameters": {key: getattr(p, key) for key in p.__dataclass_fields__},
        "requested_backend": world["requested_backend"],
        "execution_backend": world["execution_backend"],
        "config_audit": config_audit,
        "standing_install": standing_install,
        "pairing_audit": world["pairing_audit"],
        "treatment_audit": world["treatment_audit"],
        "hard_shared_f1_gate": hard_shared,
        "hard_record_gate": hard,
        "mechanically_valid": mechanically_valid,
        "evolution_accounting": evolution,
        "pair_observations": pair_observations,
        "pair_outcomes_summary": {
            key: value for key, value in world["pair_outcomes"].items() if key != "pair_observations"
        },
        "selection_contrast_descriptive_only": world["selection_contrast"],
        "cohort_accounting": world["cohort_accounting"],
        "initial_cohorts": world["initial_cohorts"],
        "final_cohorts": world["final_cohorts"],
        "action_counts": world["action_counts"],
        "actions_observed": world["actions_observed"],
        "trajectory": world["trajectory"],
        "role_schedule_fingerprint_descriptive": world["role_schedule_fingerprint"],
        "world_ticks": world["world_ticks"],
        "claim_boundary": (
            "One frozen shared-world record only. Pair treatment is lifetime-write intact versus post-step acquired-"
            "delta clear. Standing structure was frozen before world execution. Record-level birth/alive directions "
            "are descriptive and cannot qualify Selection or choose later variants/seeds."
        ),
    }
    record["record_sha256"] = canonical_sha256(record)
    record_path.write_text(json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return {
        "record": str(record_path),
        "record_sha256": record["record_sha256"],
        "mechanically_valid": mechanically_valid,
        "panel_index": int(panel_index),
        "ecology_seed": int(ecology_seed),
        "structure_arm": structure_arm,
    }


def _worker(job: tuple[str, str, int, int, str]) -> dict[str, Any]:
    target, output_root, panel_index, ecology_seed, structure_arm = job
    return run_record(
        target=Path(target),
        output_root=Path(output_root),
        panel_index=int(panel_index),
        ecology_seed=int(ecology_seed),
        structure_arm=str(structure_arm),
    )


def run_all(*, target: Path, output_root: Path, max_workers: int) -> dict[str, Any]:
    verification = verify_target(target=target)
    if max_workers < 1:
        raise ValueError("alignment max_workers must be positive")
    if output_root.exists() and any(output_root.iterdir()):
        raise FileExistsError(f"single-use alignment output root is not empty: {output_root}")
    output_root.mkdir(parents=True, exist_ok=True)
    jobs = [
        (str(target), str(output_root), panel, seed, arm)
        for panel, seed, arm in record_identities()
    ]
    if max_workers == 1:
        rows = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers), len(jobs))) as pool:
            rows = list(pool.map(_worker, jobs))
    rows.sort(key=lambda row: (int(row["panel_index"]), int(row["ecology_seed"]), str(row["structure_arm"])))
    summary = {
        "schema": "se-subject-vm-node-intrinsic-plasticity-selection-alignment-execution-summary-v1",
        "target_canonical_sha256": verification["canonical_sha256"],
        "record_count": len(rows),
        "mechanically_valid_record_count": sum(bool(row["mechanically_valid"]) for row in rows),
        "assessment_executed": False,
        "records": rows,
    }
    (output_root / "execution_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, default=TARGET)
    one = sub.add_parser("run-record")
    one.add_argument("--target", type=Path, default=TARGET)
    one.add_argument("--output-root", type=Path, required=True)
    one.add_argument("--panel-index", type=int, required=True)
    one.add_argument("--ecology-seed", type=int, required=True)
    one.add_argument("--structure-arm", choices=STRUCTURE_ARMS, required=True)
    allp = sub.add_parser("run-all")
    allp.add_argument("--target", type=Path, default=TARGET)
    allp.add_argument("--output-root", type=Path, required=True)
    allp.add_argument("--max-workers", type=int, default=16)
    args = parser.parse_args()
    if args.command == "verify-target":
        out = verify_target(target=args.target)
    elif args.command == "run-record":
        out = run_record(
            target=args.target,
            output_root=args.output_root,
            panel_index=args.panel_index,
            ecology_seed=args.ecology_seed,
            structure_arm=args.structure_arm,
        )
    else:
        out = run_all(target=args.target, output_root=args.output_root, max_workers=args.max_workers)
    print(json.dumps(out, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
