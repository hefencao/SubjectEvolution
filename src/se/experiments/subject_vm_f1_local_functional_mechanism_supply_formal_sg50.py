"""SG-50 formal: F1-local functional mechanism supply + conditional sorting.

This formal changes no Subject Graph/runtime/ecology semantics.  It reuses the
frozen SG-50 widened, result-blind first-eight structure panel and asks two
separate replicated questions:

1. does ordinary outcome-free F1 standing mutation naturally supply both
   functional Thought-learning-capable and incapable structures often enough
   for the selection question to be identifiable?;
2. conditional on that natural coexistence, does ordinary meaningful-Thought
   ecology sort capable structures positively relative to incapable structures,
   and is that contrast positive relative to a cost-matched zero-content world?

The common-garden trait is observer-only and is never visible to policy,
feedback, birth, death, mutation, assignment, or fitness.  Structural mutation
remains disabled during the bounded sorting ecology, so a positive result still
does not qualify natural mutation-selection integration.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from . import subject_vm_f1_local_functional_mechanism_supply_sg50 as sg50
from .subject_vm_short_paired_study import _write_json

STAGE = "SG-50"
TARGET_SCHEMA = "se-subject-vm-f1-local-functional-mechanism-supply-target-sg50-v1"
REPORT_SCHEMA = "se-subject-vm-f1-local-functional-mechanism-supply-formal-report-sg50-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-f1-local-functional-mechanism-supply-formal-assessment-sg50-v1"
EXECUTION_SCHEMA = "se-subject-vm-f1-local-functional-mechanism-supply-formal-execution-sg50-v1"
EXPECTED_SOURCE_COUNT = 8
EXPECTED_RECORD_COUNT = 144


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass(frozen=True)
class Criteria:
    required_supply_interpretable_sources: int = 6
    required_sorting_qualified_sources: int = 6
    require_positive_median: bool = True

    def validate(self) -> None:
        if self.required_supply_interpretable_sources != 6:
            raise ValueError("SG-50 formal supply replication gate changed")
        if self.required_sorting_qualified_sources != 6:
            raise ValueError("SG-50 formal sorting replication gate changed")
        if self.require_positive_median is not True:
            raise ValueError("SG-50 formal positive-median gate changed")


def _binding_paths(project_root: Path) -> dict[str, Path]:
    return {
        "formal_source_sha256": project_root / "src/se/experiments/subject_vm_f1_local_functional_mechanism_supply_formal_sg50.py",
        "development_source_sha256": project_root / "src/se/experiments/subject_vm_f1_local_functional_mechanism_supply_sg50.py",
        "sg50_frozen_report_sha256": project_root / "studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/frozen/development_report.json",
        "sg50_frozen_diagnosis_sha256": project_root / "studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/frozen/development_diagnosis.json",
        "sg50_route_audit_sha256": project_root / "studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/route_audit.json",
        "sg49_formal_assessment_sha256": project_root / "studies/d1z_subject_vm_f1_local_capacity_lineage_sorting_sg49_v1/formal/formal_assessment.json",
        "formal_wrapper_equivalence_sha256": project_root / "studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/formal_wrapper_equivalence.json",
    }


def verify_target(*, target_path: Path, project_root: Path = Path(".")) -> dict[str, Any]:
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("stage") != STAGE:
        raise ValueError("SG-50 formal target schema/stage mismatch")
    sources = target.get("sources", [])
    if len(sources) != EXPECTED_SOURCE_COUNT:
        raise ValueError("SG-50 formal requires eight sources")
    flat: list[int] = []
    for row in sources:
        if set(row) != {"source_seed", "trait_seed", "ecology_seed"}:
            raise ValueError("SG-50 formal source identity changed")
        flat.extend(int(row[k]) for k in ("source_seed", "trait_seed", "ecology_seed"))
    if len(set(flat)) != len(flat):
        raise ValueError("SG-50 formal source/trait/ecology seeds must be globally unique")
    forbidden = {x for triple in sg50.DEVELOPMENT_SOURCES for x in triple}
    if set(flat) & forbidden:
        raise ValueError("SG-50 formal seeds overlap SG-50 development")
    criteria = Criteria(**target["criteria"])
    criteria.validate()
    parameters = target.get("parameters", {})
    expected_parameters = {
        "variant_count": 8,
        "trait_cycles": 128,
        "ecology_cycles": 128,
        "founders": 64,
        "max_entities": 192,
        "experience_density": 2,
        "thought_modes": ["identity", "zero-content-control"],
        "initial_founders_per_variant": 8,
        "structural_mutation_during_sorting": False,
    }
    if parameters != expected_parameters:
        raise ValueError("SG-50 formal parameters changed")
    if int(target.get("expected_record_count", -1)) != EXPECTED_RECORD_COUNT:
        raise ValueError("SG-50 formal expected record count changed")
    checked: dict[str, str] = {}
    paths = _binding_paths(project_root)
    bindings = target.get("bindings", {})
    if set(bindings) != set(paths):
        raise ValueError("SG-50 formal binding set changed")
    for key, path in paths.items():
        actual = _sha(path)
        if bindings.get(key) != actual:
            raise ValueError(f"SG-50 formal binding mismatch: {key}")
        checked[key] = actual
    claim = target.get("claim_boundary", {})
    if claim.get("probe_fitness_used") is not False:
        raise ValueError("SG-50 formal may not use probe fitness")
    if claim.get("mutation_selection_integration_qualified") is not False:
        raise ValueError("SG-50 formal cannot pre-qualify mutation-selection integration")
    if claim.get("prediction_generalization_topology_layer_added") is not False:
        raise ValueError("SG-50 formal cannot add prediction/generalization/topology layer")
    return {
        "passed": True,
        "target_sha256": _sha(target_path),
        "source_count": EXPECTED_SOURCE_COUNT,
        "expected_record_count": EXPECTED_RECORD_COUNT,
        "bindings": checked,
    }


def run_trait_record(*, source_seed: int, trait_seed: int, variant_index: int, mode: str, output_root: Path) -> dict[str, Any]:
    return sg50.run_trait_record(
        source_seed=int(source_seed),
        trait_seed=int(trait_seed),
        variant_index=int(variant_index),
        mode=mode,
        output_root=output_root,
    )


def run_ecology_record(*, source_seed: int, ecology_seed: int, mode: str, output_root: Path) -> dict[str, Any]:
    return sg50.run_ecology_record(
        source_seed=int(source_seed),
        ecology_seed=int(ecology_seed),
        mode=mode,
        output_root=output_root,
    )


def _ecology_health(*, identity: dict[str, Any], zero: dict[str, Any], traits: dict[str, Any]) -> dict[str, bool]:
    p = sg50.Parameters()
    expected = [p.founders // p.variant_count] * p.variant_count
    return {
        "trait_panel_eight_unique_structures": int(traits["unique_structure_count"]) == p.variant_count,
        "trait_identity_thought_paths_active": bool(traits["all_identity_thought_paths_active"]),
        "identity_initial_balance_exact": identity["initial_variant_abundance"]["alive"] == expected,
        "zero_initial_balance_exact": zero["initial_variant_abundance"]["alive"] == expected,
        "identity_assignment_balanced": bool(identity["assignment_audit"]["exactly_balanced"]),
        "zero_assignment_balanced": bool(zero["assignment_audit"]["exactly_balanced"]),
        "identity_assignment_result_blind": not bool(identity["assignment_audit"]["uses_world_outcome"] or identity["assignment_audit"]["uses_capacity_trait"] or identity["assignment_audit"]["uses_fitness"]),
        "zero_assignment_result_blind": not bool(zero["assignment_audit"]["uses_world_outcome"] or zero["assignment_audit"]["uses_capacity_trait"] or zero["assignment_audit"]["uses_fitness"]),
        "identity_thought_active": int(identity["thought_event_accounting"].get("emitted_events", 0)) > 0 and int(identity["thought_recall_accounting"].get("selected_events", 0)) > 0,
        "zero_thought_substrate_active": int(zero["thought_event_accounting"].get("emitted_events", 0)) > 0,
        "identity_all_actions": int(identity["actions_observed"]) == 8,
        "zero_all_actions": int(zero["actions_observed"]) == 8,
        "identity_lifetime_learning_present": float(identity["final_lifetime_acquired_delta_l1"]) > 0.0,
        "zero_lifetime_learning_present": float(zero["final_lifetime_acquired_delta_l1"]) > 0.0,
        "structural_mutation_disabled_identity": identity["structural_mutation_during_sorting"] is False,
        "structural_mutation_disabled_zero": zero["structural_mutation_during_sorting"] is False,
        "trait_not_world_consumer": identity["trait_identity_world_consumer"] is False and zero["trait_identity_world_consumer"] is False,
    }


def _source_projection(*, record_dir: Path, source_seed: int, trait_seed: int, ecology_seed: int) -> dict[str, Any]:
    p = sg50.Parameters()
    traits = sg50._trait_panel_from_records(
        record_dir=record_dir,
        source_seed=int(source_seed),
        trait_seed=int(trait_seed),
        p=p,
    )
    worlds: dict[str, dict[str, Any]] = {}
    for mode in sg50.THOUGHT_MODES:
        key = f"{source_seed}__ecology__{mode}"
        path = record_dir / f"{key}.json"
        if not path.is_file():
            raise RuntimeError(f"SG-50 formal missing ecology record: {key}")
        row = json.loads(path.read_text(encoding="utf-8"))
        expected = (int(source_seed), int(ecology_seed), mode)
        actual = (int(row["source_seed"]), int(row["ecology_seed"]), row["thought_mode"])
        if actual != expected:
            raise RuntimeError(f"SG-50 formal ecology identity mismatch: {key}")
        worlds[mode] = row
    identity = worlds["identity"]
    zero = worlds["zero-content-control"]
    sorting = sg50._conditional_sorting(identity=identity, zero=zero, traits=traits, p=p)
    health = _ecology_health(identity=identity, zero=zero, traits=traits)
    supply_interpretable = bool(traits["has_both_classes"] and all(health.values()))
    identity_contrast = sorting["identity_capable_minus_incapable_alive_change"]
    uplift = sorting["thought_specific_sorting_uplift"]
    sorting_qualified = bool(
        supply_interpretable
        and identity_contrast is not None
        and uplift is not None
        and float(identity_contrast) > 0.0
        and float(uplift) > 0.0
    )
    return {
        "source_seed": int(source_seed),
        "trait_seed": int(trait_seed),
        "ecology_seed": int(ecology_seed),
        "trait_panel": traits,
        "ecology_health": health,
        "supply_interpretable": supply_interpretable,
        "conditional_sorting": sorting,
        "sorting_qualified": sorting_qualified,
    }


def assemble_formal(*, target_path: Path, record_dir: Path, output_root: Path, project_root: Path = Path(".")) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    verify = verify_target(target_path=target_path, project_root=project_root)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    criteria = Criteria(**target["criteria"])
    criteria.validate()
    records = list(record_dir.glob("*.json"))
    if len(records) != EXPECTED_RECORD_COUNT:
        raise RuntimeError(f"SG-50 formal expected exactly {EXPECTED_RECORD_COUNT} records")
    sources: list[dict[str, Any]] = []
    identity_values: list[float] = []
    uplift_values: list[float] = []
    total_capable = 0
    for row in target["sources"]:
        source = _source_projection(
            record_dir=record_dir,
            source_seed=int(row["source_seed"]),
            trait_seed=int(row["trait_seed"]),
            ecology_seed=int(row["ecology_seed"]),
        )
        total_capable += int(source["trait_panel"]["mechanism_capable_count"])
        if source["supply_interpretable"]:
            identity_values.append(float(source["conditional_sorting"]["identity_capable_minus_incapable_alive_change"]))
            uplift_values.append(float(source["conditional_sorting"]["thought_specific_sorting_uplift"]))
        sources.append(source)
    supply_count = sum(int(s["supply_interpretable"]) for s in sources)
    sorting_count = sum(int(s["sorting_qualified"]) for s in sources)
    med_identity = None if not identity_values else float(np.median(np.asarray(identity_values, dtype=np.float64)))
    med_uplift = None if not uplift_values else float(np.median(np.asarray(uplift_values, dtype=np.float64)))
    qualified = bool(
        supply_count >= criteria.required_supply_interpretable_sources
        and sorting_count >= criteria.required_sorting_qualified_sources
        and med_identity is not None
        and med_uplift is not None
        and med_identity > 0.0
        and med_uplift > 0.0
    )
    status = (
        "QUALIFIED-F1-LOCAL-FUNCTIONAL-MECHANISM-SUPPLY-CONDITIONAL-SORTING"
        if qualified
        else "NOT-QUALIFIED-F1-LOCAL-FUNCTIONAL-MECHANISM-SUPPLY-CONDITIONAL-SORTING"
    )
    report = {
        "schema": REPORT_SCHEMA,
        "status": "FORMAL-COMPLETE",
        "target_sha256": verify["target_sha256"],
        "criteria": asdict(criteria),
        "source_count": EXPECTED_SOURCE_COUNT,
        "supply_interpretable_source_count": supply_count,
        "sorting_qualified_source_count": sorting_count,
        "mechanism_capable_variants": total_capable,
        "total_variants": EXPECTED_SOURCE_COUNT * sg50.Parameters().variant_count,
        "mechanism_capable_fraction": total_capable / (EXPECTED_SOURCE_COUNT * sg50.Parameters().variant_count),
        "median_identity_capable_minus_incapable_alive_change": med_identity,
        "median_thought_specific_sorting_uplift": med_uplift,
        "sources": sources,
        "claim_boundary": target["claim_boundary"],
    }
    assessment = {
        "schema": ASSESSMENT_SCHEMA,
        "status": status,
        "qualified": qualified,
        "supply_interpretable_source_count": supply_count,
        "required_supply_interpretable_sources": criteria.required_supply_interpretable_sources,
        "sorting_qualified_source_count": sorting_count,
        "required_sorting_qualified_sources": criteria.required_sorting_qualified_sources,
        "median_identity_capable_minus_incapable_alive_change": med_identity,
        "median_thought_specific_sorting_uplift": med_uplift,
        "target_sha256": verify["target_sha256"],
        "claim_boundary": target["claim_boundary"],
    }
    execution = {
        "schema": EXECUTION_SCHEMA,
        "status": "COMPLETE",
        "target_sha256": verify["target_sha256"],
        "expected_records": EXPECTED_RECORD_COUNT,
        "completed_records": len(records),
    }
    _write_json(output_root / "formal_report.json", report)
    _write_json(output_root / "formal_assessment.json", assessment)
    _write_json(output_root / "execution.json", execution)
    return report, assessment, execution


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify-target")
    v.add_argument("--project", type=Path, default=Path("."))
    v.add_argument("--target", type=Path, required=True)
    t = sub.add_parser("run-trait")
    t.add_argument("--source-seed", type=int, required=True)
    t.add_argument("--trait-seed", type=int, required=True)
    t.add_argument("--variant", type=int, required=True)
    t.add_argument("--thought-mode", choices=sg50.THOUGHT_MODES, required=True)
    t.add_argument("--runtime-root", type=Path, required=True)
    t.add_argument("--output", type=Path, required=True)
    e = sub.add_parser("run-ecology")
    e.add_argument("--source-seed", type=int, required=True)
    e.add_argument("--ecology-seed", type=int, required=True)
    e.add_argument("--thought-mode", choices=sg50.THOUGHT_MODES, required=True)
    e.add_argument("--runtime-root", type=Path, required=True)
    e.add_argument("--output", type=Path, required=True)
    a = sub.add_parser("assemble")
    a.add_argument("--project", type=Path, default=Path("."))
    a.add_argument("--target", type=Path, required=True)
    a.add_argument("--record-dir", type=Path, required=True)
    a.add_argument("--output-root", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "verify-target":
        print(json.dumps(verify_target(target_path=args.target, project_root=args.project), ensure_ascii=False, indent=2))
    elif args.cmd == "run-trait":
        _write_json(args.output, run_trait_record(source_seed=args.source_seed, trait_seed=args.trait_seed, variant_index=args.variant, mode=args.thought_mode, output_root=args.runtime_root))
    elif args.cmd == "run-ecology":
        _write_json(args.output, run_ecology_record(source_seed=args.source_seed, ecology_seed=args.ecology_seed, mode=args.thought_mode, output_root=args.runtime_root))
    else:
        print(json.dumps(assemble_formal(target_path=args.target, record_dir=args.record_dir, output_root=args.output_root, project_root=args.project)[1], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
