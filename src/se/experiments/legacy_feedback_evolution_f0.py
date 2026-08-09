"""Legacy feedback-network evolution F0 prerequisite utilities.

F0 deliberately remains outside Subject VM ownership.  It verifies and runs a
qualified legacy feedback-learning substrate under intact versus within-tick
holder/consequence correspondence derangement.  Its output can authorize only
a later genotype-only common-garden reconstitution study.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

from se.cfg import load_config
from se.experiments.interventions import ExperimentMode, resolve_intervention

TARGET_SCHEMA = "se-legacy-feedback-evolution-f0-target-v1"
INTERVENTION = "shuffle-knowledge-feedback-correspondence"
DEFAULT_SMOKE_TICKS = 16


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _project_root(target_path: Path) -> Path:
    for candidate in (target_path.parent, *target_path.parents):
        if (candidate / "pyproject.toml").is_file() and (candidate / "src" / "se").is_dir():
            return candidate
    raise ValueError(f"cannot locate project root for target: {target_path}")


def _load_target(path: Path) -> tuple[dict[str, Any], Path]:
    resolved = path.resolve()
    target = json.loads(resolved.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError(f"unexpected target schema: {target.get('schema')!r}")
    return target, _project_root(resolved)


def _formal_seeds(target: dict[str, Any]) -> list[int]:
    return [int(seed) for seed in target["formal_panel"]["seeds"]]


def _expected_seed(source_sha: str, index: int) -> int:
    material = f"legacy-feedback-evolution-f0-v1:{source_sha}:formal:{index}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:4], "big")


def verify_target(target_path: Path) -> dict[str, Any]:
    target, root = _load_target(target_path)
    source = target["source_contract"]
    config_path = root / source["config"]
    lock_path = root / source["qualification_lock"]
    health_path = root / source["source_health_report"]
    cfg = load_config(config_path)
    health = json.loads(health_path.read_text(encoding="utf-8"))
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    intervention = resolve_intervention(INTERVENTION)
    intervention.require_mode(ExperimentMode.SCIENTIFIC)

    seeds = _formal_seeds(target)
    expected = [_expected_seed(source["config_file_sha256"], i) for i in range(1, 7)]
    checks = {
        "source_config_sha256": _sha256(config_path) == source["config_file_sha256"],
        "qualification_lock_sha256": _sha256(lock_path) == source["qualification_lock_file_sha256"],
        "source_health_sha256": _sha256(health_path) == source["source_health_report_file_sha256"],
        "source_qualified": bool(lock.get("qualified")),
        "paired_plan_authorized": bool(health.get("paired_plan_authorized")),
        "source_health_ready": bool(health.get("ready")),
        "formal_seed_derivation_exact": seeds == expected,
        "formal_seed_count_six": len(seeds) == 6 and len(set(seeds)) == 6,
        "subject_vm_disabled": not bool(cfg.subject_vm.enabled),
        "knowledge_enabled": bool(cfg.knowledge.enabled),
        "learning_enabled": bool(cfg.knowledge.learning_enabled),
        "policy_influence_enabled": bool(cfg.knowledge.policy_influence_enabled),
        "latent_policy_enabled": bool(cfg.knowledge.latent_policy_enabled),
        "working_memory_enabled": bool(cfg.knowledge.working_memory_enabled),
        "sparse_selection_enabled": bool(cfg.knowledge.sparse_selection_enabled),
        "knowledge_transfer_enabled": bool(cfg.knowledge.transfer_probability > 0.0),
        "knowledge_transfer_period_positive": int(cfg.knowledge.transfer_period) > 0,
        "policy_schema_inherited_latent_router": cfg.policy.schema == source["policy_schema"],
        "policy_mutation_enabled": bool(cfg.policy.mutation_probability > 0.0 and cfg.policy.mutation_std > 0.0),
        "intervention_scientific": bool(intervention.scientific_allowed),
        "intervention_rule_only": intervention.kind.value == "modify-rules",
        "formal_horizon_frozen": int(target["formal_panel"]["until_tick"]) == 1920,
        "formal_extension_disabled": target["formal_panel"].get("extension_after_results") is False,
    }
    return {
        "schema": "se-legacy-feedback-evolution-f0-target-verification-v1",
        "target": str(target_path),
        "source_config": str(source["config"]),
        "formal_seeds": seeds,
        "checks": checks,
        "passed": all(checks.values()),
        "authorization": {
            "f0_user_local_run": all(checks.values()),
            "selection_claim": False,
            "subject_vm_feedback_migration": False,
            "sg11_reopen": False,
        },
    }


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _arm_summary(run_root: Path, arm: str, *, final_tick: int) -> dict[str, Any]:
    arm_root = run_root / arm
    summary_path = arm_root / "summary.json"
    termination_path = arm_root / "run_termination.json"
    if not summary_path.is_file() or not termination_path.is_file():
        return {"complete": False, "arm": arm, "reason": "missing-summary-or-termination"}
    summary = _read_json(summary_path)
    termination = _read_json(termination_path)
    completed_tick = int(termination.get("completed_tick", -1))
    complete = (
        completed_tick == final_tick
        and not bool(termination.get("terminated_early"))
        and int(summary.get("tick", -1)) == final_tick
    )
    return {
        "complete": complete,
        "arm": arm,
        "completed_tick": completed_tick,
        "summary": summary,
        "termination": termination,
    }


def status(target_path: Path, output_root: Path) -> dict[str, Any]:
    target, _ = _load_target(target_path)
    final_tick = int(target["formal_panel"]["until_tick"])
    rows: list[dict[str, Any]] = []
    complete = 0
    for seed in _formal_seeds(target):
        run_root = output_root / f"seed_{seed}"
        baseline = _arm_summary(run_root, "baseline", final_tick=final_tick)
        intervention = _arm_summary(run_root, "intervention", final_tick=final_tick)
        pair_complete = bool(baseline["complete"] and intervention["complete"])
        complete += int(pair_complete)
        rows.append(
            {
                "seed": seed,
                "pair_complete": pair_complete,
                "baseline_completed_tick": baseline.get("completed_tick"),
                "intervention_completed_tick": intervention.get("completed_tick"),
            }
        )
    return {
        "schema": "se-legacy-feedback-evolution-f0-status-v1",
        "required_seed_count": len(rows),
        "complete_seed_count": complete,
        "ready_to_assemble": complete == len(rows),
        "seeds": rows,
    }


def _density(summary: dict[str, Any]) -> float:
    records = float(summary.get("knowledge_outcome_records_total", 0.0))
    opportunities = float(summary.get("knowledge_working_memory_requested_entities_total", 0.0))
    return records / opportunities if opportunities > 0 else 0.0


def _arm_gate(summary: dict[str, Any], gate: dict[str, Any], *, shuffled: bool) -> tuple[dict[str, bool], float]:
    density = _density(summary)
    checks = {
        "final_alive": int(summary.get("alive", 0)) >= int(gate["minimum_final_alive"]),
        "final_mean_generation": float(summary.get("mean_generation", 0.0)) >= float(gate["minimum_final_mean_generation"]),
        "final_founder_replacement": float(summary.get("founder_alive_fraction", 1.0)) <= float(gate["maximum_final_founder_alive_fraction"]),
        "final_max_generation": int(summary.get("max_generation", 0)) >= int(gate["minimum_final_max_generation"]),
        "feedback_density": density >= float(gate["minimum_feedback_records_per_entity_tick"]),
        "knowledge_policy_action_effect_nonzero": int(summary.get("knowledge_policy_changed_actions_total", 0)) > 0,
        "working_memory_action_effect_nonzero": int(summary.get("knowledge_working_memory_induced_action_changes_total", 0)) > 0,
    }
    if shuffled:
        eligible = int(summary.get("knowledge_feedback_correspondence_eligible_rows_total", 0))
        permuted = int(summary.get("knowledge_feedback_correspondence_permuted_rows_total", 0))
        fixed = int(summary.get("knowledge_feedback_correspondence_fixed_points_total", 0))
        coverage = float(permuted / eligible) if eligible > 0 else 0.0
        checks.update(
            {
                "shuffle_enabled": int(summary.get("knowledge_feedback_correspondence_ablation_enabled", 0)) == 1,
                "shuffle_has_eligible_rows": eligible > 1,
                "shuffle_fixed_points_zero": fixed == int(gate["shuffled_fixed_points_total"]),
                "shuffle_permutation_coverage": coverage >= float(gate["shuffled_permutation_coverage"]),
            }
        )
    else:
        checks["shuffle_disabled"] = int(summary.get("knowledge_feedback_correspondence_ablation_enabled", 0)) == 0
    return checks, density


def assemble(target_path: Path, output_root: Path) -> dict[str, Any]:
    target, _ = _load_target(target_path)
    final_tick = int(target["formal_panel"]["until_tick"])
    gate = target["f0_prerequisite_gate"]
    seed_rows: list[dict[str, Any]] = []
    all_complete = True
    all_gate = True
    for seed in _formal_seeds(target):
        run_root = output_root / f"seed_{seed}"
        baseline = _arm_summary(run_root, "baseline", final_tick=final_tick)
        intervention = _arm_summary(run_root, "intervention", final_tick=final_tick)
        pair_complete = bool(baseline["complete"] and intervention["complete"])
        all_complete &= pair_complete
        if not pair_complete:
            all_gate = False
            seed_rows.append({"seed": seed, "pair_complete": False, "pair_gate": False})
            continue
        bsum = baseline["summary"]
        isum = intervention["summary"]
        bchecks, bdensity = _arm_gate(bsum, gate, shuffled=False)
        ichecks, idensity = _arm_gate(isum, gate, shuffled=True)
        pair_gate = all(bchecks.values()) and all(ichecks.values())
        all_gate &= pair_gate
        seed_rows.append(
            {
                "seed": seed,
                "pair_complete": True,
                "pair_gate": pair_gate,
                "baseline": {
                    "checks": bchecks,
                    "feedback_density": bdensity,
                    "alive": int(bsum.get("alive", 0)),
                    "births_total": int(bsum.get("births_total", 0)),
                    "deaths_total": int(bsum.get("deaths_total", 0)),
                    "mean_generation": float(bsum.get("mean_generation", 0.0)),
                    "max_generation": int(bsum.get("max_generation", 0)),
                    "founder_alive_fraction": float(bsum.get("founder_alive_fraction", 1.0)),
                    "knowledge_outcome_records_total": int(bsum.get("knowledge_outcome_records_total", 0)),
                    "knowledge_policy_changed_actions_total": int(bsum.get("knowledge_policy_changed_actions_total", 0)),
                    "working_memory_induced_action_changes_total": int(bsum.get("knowledge_working_memory_induced_action_changes_total", 0)),
                    "knowledge_transfer_committed_total": int(bsum.get("knowledge_transfer_committed_total", 0)),
                },
                "shuffled": {
                    "checks": ichecks,
                    "feedback_density": idensity,
                    "alive": int(isum.get("alive", 0)),
                    "births_total": int(isum.get("births_total", 0)),
                    "deaths_total": int(isum.get("deaths_total", 0)),
                    "mean_generation": float(isum.get("mean_generation", 0.0)),
                    "max_generation": int(isum.get("max_generation", 0)),
                    "founder_alive_fraction": float(isum.get("founder_alive_fraction", 1.0)),
                    "knowledge_outcome_records_total": int(isum.get("knowledge_outcome_records_total", 0)),
                    "knowledge_policy_changed_actions_total": int(isum.get("knowledge_policy_changed_actions_total", 0)),
                    "working_memory_induced_action_changes_total": int(isum.get("knowledge_working_memory_induced_action_changes_total", 0)),
                    "knowledge_transfer_committed_total": int(isum.get("knowledge_transfer_committed_total", 0)),
                    "eligible_rows_total": int(isum.get("knowledge_feedback_correspondence_eligible_rows_total", 0)),
                    "permuted_rows_total": int(isum.get("knowledge_feedback_correspondence_permuted_rows_total", 0)),
                    "fixed_points_total": int(isum.get("knowledge_feedback_correspondence_fixed_points_total", 0)),
                },
            }
        )
    f0_ready = bool(all_complete and all_gate and len(seed_rows) == 6)
    return {
        "schema": "se-legacy-feedback-evolution-f0-report-v1",
        "formal_evidence": False,
        "f0_ready": f0_ready,
        "complete_seed_count": sum(int(row.get("pair_complete", False)) for row in seed_rows),
        "qualified_seed_count": sum(int(row.get("pair_gate", False)) for row in seed_rows),
        "seeds": seed_rows,
        "interpretation": (
            "F0 prerequisites passed; genotype-only common-garden F1 may be designed. No selection/adaptation or Subject VM migration claim is authorized."
            if f0_ready
            else "F0 prerequisite did not pass exactly as frozen. Do not extend the horizon, drop seeds, or tune the source from effect direction."
        ),
        "authorization": {
            "f1_common_garden_design": f0_ready,
            "genetic_feedback_selection_claim": False,
            "subject_vm_feedback_migration": False,
            "sg11_reopen": False,
        },
    }


def _write_json(data: dict[str, Any], output: Path | None) -> None:
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    if output is None:
        sys.stdout.write(text)
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")


def smoke(target_path: Path, output_root: Path, *, overwrite: bool) -> dict[str, Any]:
    target, root = _load_target(target_path)
    verification = verify_target(target_path)
    if not verification["passed"]:
        raise RuntimeError("target verification failed")
    if output_root.exists():
        if not overwrite:
            raise FileExistsError(f"smoke output already exists: {output_root}")
        shutil.rmtree(output_root)
    output_root.parent.mkdir(parents=True, exist_ok=True)
    source = root / target["source_contract"]["config"]
    seed = int(target["formal_panel"]["development_smoke_seed"])
    command = [
        sys.executable,
        "-m",
        "se.cmd.run",
        "--config",
        str(source),
        "--seed",
        str(seed),
        "--until-tick",
        str(DEFAULT_SMOKE_TICKS),
        "--checkpoint-ticks",
        "8,16",
        "--output",
        str(output_root),
        "--backend",
        "cpu",
        "--counterfactual",
        INTERVENTION,
        "--intervention-tick",
        "0",
    ]
    subprocess.run(command, cwd=root, check=True)
    baseline = _read_json(output_root / "baseline" / "summary.json")
    shuffled = _read_json(output_root / "intervention" / "summary.json")
    checks = {
        "both_reach_tick_16": int(baseline.get("tick", -1)) == 16 and int(shuffled.get("tick", -1)) == 16,
        "baseline_shuffle_disabled": int(baseline.get("knowledge_feedback_correspondence_ablation_enabled", 0)) == 0,
        "shuffled_enabled": int(shuffled.get("knowledge_feedback_correspondence_ablation_enabled", 0)) == 1,
        "shuffled_has_feedback": int(shuffled.get("knowledge_feedback_correspondence_eligible_rows_total", 0)) > 1,
        "all_eligible_rows_permuted": int(shuffled.get("knowledge_feedback_correspondence_permuted_rows_total", -1)) == int(shuffled.get("knowledge_feedback_correspondence_eligible_rows_total", -2)),
        "zero_fixed_points": int(shuffled.get("knowledge_feedback_correspondence_fixed_points_total", -1)) == 0,
        "baseline_policy_path_active": int(baseline.get("knowledge_policy_changed_actions_total", 0)) > 0,
        "shuffled_policy_path_active": int(shuffled.get("knowledge_policy_changed_actions_total", 0)) > 0,
        "baseline_wm_path_active": int(baseline.get("knowledge_working_memory_induced_action_changes_total", 0)) > 0,
        "shuffled_wm_path_active": int(shuffled.get("knowledge_working_memory_induced_action_changes_total", 0)) > 0,
    }
    report = {
        "schema": "se-legacy-feedback-evolution-f0-smoke-v1",
        "seed": seed,
        "qualification_evidence": False,
        "checks": checks,
        "passed": all(checks.values()),
        "baseline_feedback_records": int(baseline.get("knowledge_outcome_records_total", 0)),
        "shuffled_feedback_records": int(shuffled.get("knowledge_outcome_records_total", 0)),
        "shuffled_permuted_rows": int(shuffled.get("knowledge_feedback_correspondence_permuted_rows_total", 0)),
    }
    _write_json(report, output_root / "smoke_assessment.json")
    return report


def pack_results(target_path: Path, output_root: Path, report_path: Path, output: Path) -> dict[str, Any]:
    target, root = _load_target(target_path)
    report = _read_json(report_path)
    if report.get("schema") != "se-legacy-feedback-evolution-f0-report-v1":
        raise ValueError("unexpected F0 report schema")
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    required_rel = [
        Path("summary.json"),
        Path("run_manifest.json"),
        Path("run_metadata.json"),
        Path("run_plan.json"),
        Path("run_termination.json"),
        Path("scientific_validity.json"),
        Path("metrics.csv"),
        Path("checkpoint_00001920.sechk"),
    ]
    packed = 0
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for source_path, arcname in [
            (target_path.resolve(), "protocols/targets/legacy_feedback_evolution_f0_v1.json"),
            (root / "protocols/decisions/feedback_evolution_route_recovery_v1.json", "protocols/decisions/feedback_evolution_route_recovery_v1.json"),
            (root / "studies/d1z_legacy_feedback_evolution_f0_v1/study.json", "study/study.json"),
            (root / "studies/d1z_legacy_feedback_evolution_f0_v1/README.md", "study/README.md"),
            (report_path, "f0_report.json"),
        ]:
            zf.write(source_path, arcname)
            packed += 1
        status_path = output_root / "status.json"
        if status_path.is_file():
            zf.write(status_path, "status.json")
            packed += 1
        for seed in _formal_seeds(target):
            run_root = output_root / f"seed_{seed}"
            counterfactual = run_root / "counterfactual_summary.json"
            if counterfactual.is_file():
                zf.write(counterfactual, f"seed_{seed}/counterfactual_summary.json")
                packed += 1
            for arm in ("baseline", "intervention"):
                for rel in required_rel:
                    source_path = run_root / arm / rel
                    if not source_path.is_file():
                        raise FileNotFoundError(source_path)
                    zf.write(source_path, f"seed_{seed}/{arm}/{rel.as_posix()}")
                    packed += 1
    result = {
        "schema": "se-legacy-feedback-evolution-f0-result-bundle-v1",
        "output": str(output),
        "sha256": _sha256(output),
        "packed_file_count": packed,
        "includes_final_full_checkpoints": True,
        "includes_intermediate_checkpoints": False,
    }
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", required=True, type=Path)

    smoke_cmd = sub.add_parser("smoke")
    smoke_cmd.add_argument("--target", required=True, type=Path)
    smoke_cmd.add_argument("--output-root", required=True, type=Path)
    smoke_cmd.add_argument("--overwrite", action="store_true")

    status_cmd = sub.add_parser("status")
    status_cmd.add_argument("--target", required=True, type=Path)
    status_cmd.add_argument("--output-root", required=True, type=Path)

    assemble_cmd = sub.add_parser("assemble")
    assemble_cmd.add_argument("--target", required=True, type=Path)
    assemble_cmd.add_argument("--output-root", required=True, type=Path)
    assemble_cmd.add_argument("--output", required=True, type=Path)

    pack_cmd = sub.add_parser("pack-results")
    pack_cmd.add_argument("--target", required=True, type=Path)
    pack_cmd.add_argument("--output-root", required=True, type=Path)
    pack_cmd.add_argument("--report", required=True, type=Path)
    pack_cmd.add_argument("--output", required=True, type=Path)

    args = parser.parse_args(argv)
    if args.command == "verify-target":
        _write_json(verify_target(args.target), None)
    elif args.command == "smoke":
        _write_json(smoke(args.target, args.output_root, overwrite=args.overwrite), None)
    elif args.command == "status":
        _write_json(status(args.target, args.output_root), None)
    elif args.command == "assemble":
        report = assemble(args.target, args.output_root)
        _write_json(report, args.output)
        _write_json(report, None)
    elif args.command == "pack-results":
        _write_json(pack_results(args.target, args.output_root, args.report, args.output), None)
    else:  # pragma: no cover
        raise AssertionError(args.command)


if __name__ == "__main__":
    main()
