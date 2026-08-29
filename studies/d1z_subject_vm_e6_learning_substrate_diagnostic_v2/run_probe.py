"""Execute or assess the repaired frozen fresh E6 learning-substrate diagnostic."""
from __future__ import annotations

import argparse
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.subject_vm import (
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
)
from contract import (
    CONDITIONS, MANIFEST_SCHEMA, PANEL_SCHEMA, PANEL_SEEDS, PANEL_TICKS,
    REPORT_SCHEMA, RESULT_SUBDIR, STUDY_ID, THOUGHT_EVENT_CAPACITY,
    THOUGHT_EVENT_RETENTION_TICKS, assess_pair, assess_panel, canonical_sha256,
    file_sha256, verify_target,
)

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
_SPEC = importlib.util.spec_from_file_location("subject_vm_natural_trajectory_for_substrate_diagnostic", BASE_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load frozen natural trajectory observer")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)
_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config
_BASE_RECORD_TICK = _BASE.record_tick


def subject_vm_config(*, binding_enabled: bool):
    base = _BASE_SUBJECT_VM_CONFIG()
    plasticity = replace(
        base.feedback_plasticity,
        emission_carrier_consumption_enabled=True,
        emission_credit_binding_enabled=binding_enabled,
        emission_carrier_lifecycle_schema=(
            SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA
            if binding_enabled else SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA
        ),
    )
    return replace(
        base,
        feedback_plasticity=plasticity,
        thought_event=replace(
            base.thought_event,
            capacity_per_subject=THOUGHT_EVENT_CAPACITY,
            retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
        ),
    )


def _operation_reconciliation(simulation: Any, candidates: list[dict[str, Any]]) -> dict[str, Any]:
    operation = simulation.subject_vm.last_emitted_cognition_operation
    if operation is None:
        return {"candidate_keys_reconciled": len(candidates) == 0, "operation_present": False}
    normalized = operation.normalized(
        row_count=int(np.asarray(operation.rows).size),
        token_width=int(np.asarray(operation.operation_tokens).shape[1]),
    )
    emitted = np.asarray(normalized.emitted, dtype=bool)
    operation_keys = {
        (int(row), int(ordinal))
        for row, ordinal, is_emitted in zip(
            np.asarray(normalized.rows, dtype=np.int32).tolist(),
            np.asarray(normalized.cognition_ordinals, dtype=np.int32).tolist(),
            emitted.tolist(),
        ) if bool(is_emitted)
    }
    candidate_keys = {(int(c["row"]), int(c["cognition_ordinal"])) for c in candidates}
    return {
        "candidate_keys_reconciled": candidate_keys.issubset(operation_keys),
        "operation_present": True,
    }


def record_tick(simulation: Any) -> dict[str, Any]:
    record = _BASE_RECORD_TICK(simulation)
    candidates = list(record.get("candidate_emissions", ()))
    record["producer_audit"] = _operation_reconciliation(simulation, candidates)
    runtime = simulation.subject_vm
    record["e6_scheduling_accounting_snapshot"] = {
        str(k): int(v) for k, v in dict(runtime.emission_credit_scheduling_accounting).items()
    }
    record["e6_carrier_accounting_snapshot"] = {
        str(k): int(v) for k, v in dict(runtime.emission_carrier_accounting).items()
    }
    record["e6_lifecycle_accounting_snapshot"] = {
        str(k): int(v) for k, v in dict(runtime.emission_carrier_lifecycle_accounting).items()
    }
    return record


def run_arm(*, output_root: Path, seed: int, condition: str, target: Path) -> dict[str, Any]:
    if seed not in PANEL_SEEDS or condition not in CONDITIONS:
        raise ValueError("seed/condition outside frozen diagnostic target")
    if output_root.exists():
        raise FileExistsError(f"refuse to overwrite arm output: {output_root}")
    target_info = verify_target(project=PROJECT, target=target)
    binding_enabled = condition == "intact"
    original_config, original_record = _BASE.subject_vm_config, _BASE.record_tick
    _BASE.subject_vm_config = lambda: subject_vm_config(binding_enabled=binding_enabled)
    _BASE.record_tick = record_tick
    try:
        report = _BASE.run_observation(output_root=output_root, seed=seed, ticks=PANEL_TICKS)
    finally:
        _BASE.subject_vm_config, _BASE.record_tick = original_config, original_record
    report["schema"] = REPORT_SCHEMA
    report["study_id"] = STUDY_ID
    report["seed"] = seed
    report["condition"] = condition
    report["target_sha256"] = target_info["target_sha256"]
    report["configuration_contract"] = {
        "emission_credit_binding_enabled": binding_enabled,
        "emission_carrier_consumption_enabled": True,
        "ordinary_feedback_enabled": True,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
    }
    report["claim_boundary"] = "recording-only fresh substrate diagnostic arm; no gate or selection claim"
    (output_root / "observation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def run_pair(*, result_root: Path, seed: int, target: Path) -> None:
    if result_root.name != RESULT_SUBDIR:
        raise ValueError(f"output root must end with frozen subdir {RESULT_SUBDIR}")
    result_root.mkdir(parents=True, exist_ok=True)
    final_root = result_root / f"seed_{seed}"
    partial_root = result_root / f"_partial_seed_{seed}"
    if final_root.exists() or partial_root.exists():
        raise FileExistsError(f"seed {seed} already has completed or partial output; no rerun/resume allowed")
    partial_root.mkdir()
    try:
        for condition in CONDITIONS:
            run_arm(output_root=partial_root / condition, seed=seed, condition=condition, target=target)
        partial_root.rename(final_root)
    except Exception:
        # Preserve partial artifacts for audit; fail closed and never auto-delete/retry.
        raise


def assess_existing_panel(*, result_root: Path, target: Path) -> dict[str, Any]:
    if result_root.name != RESULT_SUBDIR:
        raise ValueError(f"result root must end with {RESULT_SUBDIR}")
    if list(result_root.glob("_partial_seed_*")):
        raise RuntimeError("partial pair artifacts present; panel assessment is forbidden")
    target_info = verify_target(project=PROJECT, target=target)
    if (result_root / "panel_report.json").exists() or (result_root / "artifact_manifest.json").exists():
        raise FileExistsError("panel/manifest already exists; reassessment requires a new governed unit")
    pairs, artifacts = [], []
    for seed in PANEL_SEEDS:
        reports = {}
        for condition in CONDITIONS:
            path = result_root / f"seed_{seed}" / condition / "observation_report.json"
            if not path.is_file():
                raise FileNotFoundError(path)
            reports[condition] = json.loads(path.read_text(encoding="utf-8"))
            artifacts.append({"seed": seed, "condition": condition, "path": str(path.relative_to(result_root)), "sha256": file_sha256(path)})
        pairs.append(assess_pair(reports["intact"], reports["e6_binding_cut"], target_sha256=target_info["target_sha256"]))
    manifest = {
        "schema": MANIFEST_SCHEMA,
        "study_id": STUDY_ID,
        "target_sha256": target_info["target_sha256"],
        "artifacts": artifacts,
    }
    manifest["manifest_sha256"] = canonical_sha256(manifest)
    (result_root / "artifact_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assessment = assess_panel(pairs)
    panel = {
        "schema": PANEL_SCHEMA,
        "study_id": STUDY_ID,
        "target_sha256": target_info["target_sha256"],
        "artifact_manifest_sha256": manifest["manifest_sha256"],
        "assessment": assessment,
        "learning_gate_retry": False,
        "selection_qualification": False,
        "catalytic_qualification": False,
        "claim_boundary": "diagnostic discrimination only; no v0.287 threshold reuse or gate rescue",
    }
    panel["panel_sha256"] = canonical_sha256(panel)
    (result_root / "panel_report.json").write_text(json.dumps(panel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return panel


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--output-root", required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--seed", type=int)
    group.add_argument("--assess-panel", action="store_true")
    args = parser.parse_args()
    root = Path(args.output_root)
    target = Path(args.target)
    if args.assess_panel:
        panel = assess_existing_panel(result_root=root, target=target)
        print(json.dumps({"panel_sha256": panel["panel_sha256"], "assessment": panel["assessment"]}, ensure_ascii=False))
    else:
        run_pair(result_root=root, seed=int(args.seed), target=target)
        print(json.dumps({"seed": int(args.seed), "status": "pair_complete"}))


if __name__ == "__main__":
    main()
