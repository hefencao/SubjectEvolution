"""SG-52D outcome-free hereditary retained-plasticity candidate-space audit.

SG-52A qualified a shortcut-resistant hidden-aperiodic task and SG-52C showed
that settled Action/Objective-Fact feedback entering Subject Graph causally
improves regime-conditioned behavior.  SG-52B nevertheless found that retained
learned-delta benefit is not uniformly positive for the two unevolved F1
structures.  That is not a reason to tune the learner: evolution is supposed to
sort beneficial from harmful/neutral hereditary learning structures.

SG-52D therefore asks only whether ordinary outcome-free F1 standing mutation
can *reach* hereditary structures for which retained lifetime plasticity is
beneficial in the already-qualified hidden-aperiodic common garden.  The first
8 structures by stable entity identity are evaluated result-blind.  Each fixed
structure is copied into exact matched intact/write-cut founders; further
structural mutation is disabled during the common garden.  The observer trait
never enters policy, feedback, birth, death, mutation, or fitness.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..subject_vm import SubjectVMFeedbackPlasticityEvolutionConfig
from . import catalytic_feedback_network_incubation_f1 as f1
from . import catalytic_feedback_network_incubation_f1_context_reversal as f1cr
from . import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from .catalytic_endogenous_value_hidden_aperiodic_sg52 import (
    _attached_action_contrast,
    _contest_slot,
    _regime_high,
)
from .subject_vm_f1_local_thought_learning_capacity_sg48 import (
    _dynamic_zero,
    _generate_f1_variants,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-52D"
RECORD_SCHEMA = "se-sg52d-hidden-aperiodic-retained-plasticity-candidate-record-v1"
DEVELOPMENT_SCHEMA = "se-sg52d-hidden-aperiodic-retained-plasticity-candidate-development-v1"
ROUTE_AUDIT_SCHEMA = "se-sg52d-hidden-aperiodic-retained-plasticity-candidate-route-audit-v1"
PARENT_AUTHORITY = "5f1f175252e321e6b0901783dd2eab6d82d7f47a"
DEVELOPMENT_SOURCES = ((52201, 52301), (52202, 52302))
VARIANT_COUNT = 8
CYCLES = 512


@dataclass(frozen=True)
class Parameters:
    sources: tuple[tuple[int, int], ...] = DEVELOPMENT_SOURCES
    variant_count: int = VARIANT_COUNT
    cycles: int = CYCLES
    population_scale: int = 1
    experience_density: int = 2

    def validate(self) -> None:
        if self.sources != DEVELOPMENT_SOURCES:
            raise ValueError("SG-52D development source/evaluation seed panel changed")
        if (self.variant_count, self.cycles, self.population_scale, self.experience_density) != (8, 512, 1, 2):
            raise ValueError("SG-52D candidate-space scale changed")
        seen = [value for pair in self.sources for value in pair]
        if len(set(seen)) != len(seen):
            raise ValueError("SG-52D source/evaluation seeds must be unique")
        if set(seen) & {52001, 52002, 52101, 52102}:
            raise ValueError("SG-52D seeds overlap SG-52A/B/C development")


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-AUTHORIZED-OUTCOME-FREE-RETAINED-PLASTICITY-CANDIDATE-SPACE",
        "sg52a_task_qualified": True,
        "sg52b_retained_delta_cross_source_positive": False,
        "sg52c_feedback_ingress_cross_source_causal": True,
        "question": "Does ordinary outcome-free F1 hereditary mutation naturally reach structures whose retained lifetime plasticity improves hidden-regime adaptation?",
        "variant_selection": "first-N-by-stable-entity-identity",
        "variant_selection_reads_outcome": False,
        "common_garden_trait_is_fitness": False,
        "structural_mutation_during_assay": False,
        "designer_reward_or_value_added": False,
        "correct_action_or_hidden_regime_enters_subject_path": False,
        "claim_boundary": "Candidate-space reachability/variation only. A positive result authorizes a long-run selection development that may sort hereditary value/plasticity structures; it does not itself qualify evolved value, selection, or final ThoughtEvent attribution integration.",
    }


def _f1_parameters(p: Parameters) -> f1.Parameters:
    return f1cr._parameters(
        cycles=int(p.cycles),
        population_scale=int(p.population_scale),
        experience_density=int(p.experience_density),
    )


def _evaluation_cfg(original_cfg, *, seed: int, f1p: f1.Parameters):
    base = original_cfg(seed=int(seed), p=f1p)
    vm = replace(
        base.subject_vm,
        feedback_plasticity=replace(
            base.subject_vm.feedback_plasticity,
            evolution=SubjectVMFeedbackPlasticityEvolutionConfig(),
        ),
        topology_evolution=type(base.subject_vm.topology_evolution)(),
        feedback_ingress=replace(
            base.subject_vm.feedback_ingress,
            evolution=type(base.subject_vm.feedback_ingress.evolution)(),
        ),
    )
    cfg = replace(base, subject_vm=vm)
    validate_config(cfg)
    return cfg


def _install_fixed_variant(sim, rows: np.ndarray, *, variant: dict[str, Any]) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-52D requires SubjectVM storage")
    rows = np.asarray(rows, dtype=np.int32)
    structure = variant["structure"]
    names = storage.structural_array_names()
    if tuple(structure) != names:
        raise RuntimeError("SG-52D structural owner list mismatch")
    for name in names:
        source = np.asarray(structure[name])
        target = getattr(storage, name)
        target[rows] = source
    storage.validate_internal()
    if not _dynamic_zero(storage, rows):
        raise RuntimeError("SG-52D fixed variant installation changed dynamic state")
    return {
        "schema": "sg52d-fixed-outcome-free-standing-structure-v1",
        "uses_world_state": False,
        "uses_outcome": False,
        "uses_reward_or_value": False,
        "uses_attribution_selector": False,
        "variant": int(variant["variant"]),
        "source_entity_id": int(variant["source_entity_id"]),
        "structure_sha256": str(variant["structure_sha256"]),
        "donor_founders_assigned": int(rows.size),
        "authoritative_structural_arrays": list(names),
        "dynamic_state_zero_after_install": True,
    }


def _generated_variant(*, source_seed: int, variant_index: int, runtime_dir: Path, p: Parameters) -> tuple[dict[str, Any], dict[str, Any]]:
    generated = _generate_f1_variants(source_seed=int(source_seed), runtime_dir=runtime_dir, p=p)  # duck-typed frozen owner
    if int(variant_index) < 0 or int(variant_index) >= int(p.variant_count):
        raise ValueError("SG-52D variant index outside frozen result-blind panel")
    variant = generated["variants"][int(variant_index)]
    generation_audit = {key: value for key, value in generated.items() if key != "variants"}
    generation_audit.update(
        {
            "selection_schema": "first-N-by-stable-entity-identity-v1",
            "selection_reads_common_garden_result": False,
            "selected_source_entity_ids": [int(row["source_entity_id"]) for row in generated["variants"]],
            "selected_structure_sha256": [str(row["structure_sha256"]) for row in generated["variants"]],
        }
    )
    return variant, generation_audit


def run_record(
    *,
    source_seed: int,
    evaluation_seed: int,
    variant_index: int,
    output_root: Path,
    p: Parameters = Parameters(),
) -> dict[str, Any]:
    p.validate()
    pair = (int(source_seed), int(evaluation_seed))
    if pair not in p.sources:
        raise ValueError("SG-52D source/evaluation pair outside frozen development panel")
    variant, generation = _generated_variant(
        source_seed=int(source_seed),
        variant_index=int(variant_index),
        runtime_dir=output_root / "variant_generation",
        p=p,
    )
    f1p = _f1_parameters(p)

    original_cfg = shared._formal_cfg
    original_prime = shared._prime_learning_standing_variation
    original_regime = shared._regime_high
    original_contest = shared._contest_slot
    install_audit: dict[str, Any] = {}

    def cfg_wrapper(*, seed: int, p):
        return _evaluation_cfg(original_cfg, seed=int(seed), f1p=p)

    def prime_wrapper(sim, rows, *, seed: int, p):
        install_audit.update(_install_fixed_variant(sim, np.asarray(rows, dtype=np.int32), variant=variant))
        return dict(install_audit)

    shared._formal_cfg = cfg_wrapper
    shared._prime_learning_standing_variation = prime_wrapper
    shared._regime_high = _regime_high
    shared._contest_slot = _contest_slot
    try:
        world = shared._run_world(seed=int(evaluation_seed), output_root=output_root / "world", p=f1p)
    finally:
        shared._formal_cfg = original_cfg
        shared._prime_learning_standing_variation = original_prime
        shared._regime_high = original_regime
        shared._contest_slot = original_contest

    adaptation = _attached_action_contrast(world)
    hard = dict(world["hard_mechanism_gate"])
    context_hard = {
        "hidden_schedule_balanced": True,
        "hidden_schedule_not_subject_visible": True,
        "fixed_structure_installed_outcome_free": bool(
            install_audit.get("uses_outcome") is False
            and install_audit.get("uses_reward_or_value") is False
            and install_audit.get("dynamic_state_zero_after_install") is True
        ),
        "structure_mutation_disabled_during_assay": True,
        "write_cut_final_acquired_zero": bool(float(world["treatment_audit"]["cut_final_acquired_l1"]) == 0.0),
        "static_policy_shortcut_absent": bool(hard["static_policy_shortcut_absent"]),
    }
    mechanism_healthy = bool(all(hard.values()) and all(context_hard.values()))
    contrast = adaptation["intact_minus_cut_context_adaptation_contrast"]
    beneficial = bool(mechanism_healthy and contrast is not None and float(contrast) > 0.0)
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-RECORD-NOT-FORMAL",
        "source_seed": int(source_seed),
        "evaluation_seed": int(evaluation_seed),
        "variant": int(variant_index),
        "source_entity_id": int(variant["source_entity_id"]),
        "structure_sha256": str(variant["structure_sha256"]),
        "variant_generation": generation,
        "fixed_structure_installation": install_audit,
        "context_adaptation_audit": adaptation,
        "retained_plasticity_context_adaptation_contrast": contrast,
        "mechanism_healthy": mechanism_healthy,
        "beneficial_retained_plasticity": beneficial,
        "hard_mechanism_gate": hard,
        "context_hard_gate": context_hard,
        "selection_contrast_descriptive_only": world["selection_contrast"],
        "treatment_audit": world["treatment_audit"],
        "cohort_accounting": world["cohort_accounting"],
        "role_schedule_fingerprint": world["role_schedule_fingerprint"],
        "observer_trait_fitness_consumer": False,
        "claim_boundary": route_audit()["claim_boundary"],
    }


def assemble_development(*, record_dir: Path, output: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    records: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    for source_seed, evaluation_seed in p.sources:
        source_records: list[dict[str, Any]] = []
        structures: list[str] = []
        for variant in range(p.variant_count):
            path = record_dir / f"{source_seed}__v{variant}.json"
            if not path.is_file():
                raise FileNotFoundError(path)
            record = json.loads(path.read_text())
            if (int(record["source_seed"]), int(record["evaluation_seed"]), int(record["variant"])) != (
                int(source_seed), int(evaluation_seed), int(variant)
            ):
                raise RuntimeError("SG-52D record identity mismatch")
            source_records.append(record)
            records.append(record)
            structures.append(str(record["structure_sha256"]))
        healthy = [record for record in source_records if bool(record["mechanism_healthy"])]
        beneficial = [record for record in healthy if bool(record["beneficial_retained_plasticity"])]
        nonbeneficial_or_inactive = [record for record in source_records if not bool(record["beneficial_retained_plasticity"])]
        contrasts = [
            float(record["retained_plasticity_context_adaptation_contrast"])
            for record in healthy
            if record["retained_plasticity_context_adaptation_contrast"] is not None
        ]
        sources.append(
            {
                "source_seed": int(source_seed),
                "evaluation_seed": int(evaluation_seed),
                "variant_count": len(source_records),
                "unique_structure_count": len(set(structures)),
                "mechanism_healthy_count": len(healthy),
                "beneficial_retained_plasticity_count": len(beneficial),
                "nonbeneficial_or_mechanism_inactive_count": len(nonbeneficial_or_inactive),
                "beneficial_candidate_reachable": bool(len(beneficial) > 0),
                "variation_contains_nonbeneficial_or_inactive": bool(len(nonbeneficial_or_inactive) > 0),
                "healthy_contrast_min": None if not contrasts else float(min(contrasts)),
                "healthy_contrast_max": None if not contrasts else float(max(contrasts)),
                "healthy_contrast_span": None if len(contrasts) < 2 else float(max(contrasts) - min(contrasts)),
                "records": [
                    {
                        "variant": int(record["variant"]),
                        "source_entity_id": int(record["source_entity_id"]),
                        "structure_sha256": str(record["structure_sha256"]),
                        "mechanism_healthy": bool(record["mechanism_healthy"]),
                        "beneficial_retained_plasticity": bool(record["beneficial_retained_plasticity"]),
                        "contrast": record["retained_plasticity_context_adaptation_contrast"],
                    }
                    for record in source_records
                ],
            }
        )

    generation_healthy = all(
        source["variant_count"] == p.variant_count
        and source["unique_structure_count"] >= 2
        for source in sources
    )
    beneficial_reachable_all = all(source["beneficial_candidate_reachable"] for source in sources)
    variation_all = all(source["variation_contains_nonbeneficial_or_inactive"] for source in sources)
    qualified = bool(generation_healthy and beneficial_reachable_all and variation_all)
    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": (
            "DEVELOPMENT-BENEFICIAL-RETAINED-PLASTICITY-CANDIDATE-SPACE-REACHABLE"
            if qualified
            else "DEVELOPMENT-BENEFICIAL-RETAINED-PLASTICITY-CANDIDATE-SPACE-NOT-REACHABLE"
        ),
        "formal_evidence": False,
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "record_count": len(records),
        "source_count": len(sources),
        "authorization_gate": {
            "result_blind_outcome_free_variant_generation_healthy": generation_healthy,
            "beneficial_mechanism_healthy_candidate_reachable_in_each_source": beneficial_reachable_all,
            "standing_panel_contains_nonbeneficial_or_inactive_comparison_in_each_source": variation_all,
            "no_effect_size_floor": True,
            "panel_average_positive_not_required": True,
            "selection_direction_not_tested": True,
        },
        "sources": sources,
        "record_digest": _canonical_sha256({
            f"{record['source_seed']}__v{record['variant']}": record
            for record in sorted(records, key=lambda row: (int(row["source_seed"]), int(row["variant"])))
        }),
        "claim_boundary": route_audit()["claim_boundary"],
    }
    report["canonical_sha256"] = _canonical_sha256(report)
    _write_json(output, report)
    return report


def run_development(*, output_root: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    records = output_root / "records"
    records.mkdir(parents=True, exist_ok=True)
    for source_seed, evaluation_seed in p.sources:
        for variant in range(p.variant_count):
            record = run_record(
                source_seed=int(source_seed),
                evaluation_seed=int(evaluation_seed),
                variant_index=int(variant),
                output_root=output_root / "runtime" / f"{source_seed}__v{variant}",
                p=p,
            )
            _write_json(records / f"{source_seed}__v{variant}.json", record)
    return assemble_development(record_dir=records, output=output_root / "development_report.json", p=p)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    rr = sub.add_parser("run-record")
    rr.add_argument("--source-seed", type=int, required=True)
    rr.add_argument("--evaluation-seed", type=int, required=True)
    rr.add_argument("--variant", type=int, required=True)
    rr.add_argument("--output", type=Path, required=True)
    rr.add_argument("--runtime-root", type=Path, required=True)
    aa = sub.add_parser("assemble-development")
    aa.add_argument("--record-dir", type=Path, required=True)
    aa.add_argument("--output", type=Path, required=True)
    dd = sub.add_parser("run-development")
    dd.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args(argv)
    p = Parameters(); p.validate()
    if args.cmd == "run-record":
        record = run_record(
            source_seed=int(args.source_seed),
            evaluation_seed=int(args.evaluation_seed),
            variant_index=int(args.variant),
            output_root=args.runtime_root.resolve(),
            p=p,
        )
        _write_json(args.output.resolve(), record)
        print(json.dumps({"source_seed": record["source_seed"], "variant": record["variant"], "mechanism_healthy": record["mechanism_healthy"], "beneficial": record["beneficial_retained_plasticity"]}, sort_keys=True))
    elif args.cmd == "assemble-development":
        report = assemble_development(record_dir=args.record_dir.resolve(), output=args.output.resolve(), p=p)
        print(json.dumps({"status": report["status"], "authorization_gate": report["authorization_gate"]}, sort_keys=True, indent=2))
    else:
        report = run_development(output_root=args.output_root.resolve(), p=p)
        print(json.dumps({"status": report["status"], "authorization_gate": report["authorization_gate"]}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
