"""FB-I5 fixed-scaffold action->consequence correspondence selection.

FB-I4 moved complete Action+Objective-Fact feedback events between holders.  That
preserved within-event action-to-consequence pairing and therefore tested a
narrow self-holder versus donor-event question.  FB-I5 keeps each holder's own
actual Action/event identity and deranges only the Objective-Fact source fields.

The preregistered structural readouts are restricted to consequence-coordinate
feedback paths (ports 8..28) and their inherited absolute gate mass.  Total
feedback path count and action-coordinate paths remain descriptive only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..runtime.sim import Simulation
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
)
from .subject_vm_feedback_ingress_fbi3_ecological_turnover import (
    Parameters as I3Parameters,
    _apply_branch_config,
    _base_config,
    _canonical_sha256,
    _prepare_source,
    _sha256_file,
    _write_json,
)
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

STUDY_SCHEMA = "se-subject-vm-feedback-ingress-fbi5-action-consequence-selection-study-v1"
RECORD_SCHEMA = "se-subject-vm-feedback-ingress-fbi5-action-consequence-selection-seed-record-v1"
TARGET_SCHEMA = "se-subject-vm-feedback-ingress-fbi5-action-consequence-selection-target-v1"
BUNDLE_SCHEMA = "se-subject-vm-feedback-ingress-fbi5-action-consequence-selection-result-bundle-v1"

FB_I4_STUDY_SHA = "a8a04d98d1413a11c420d8c9aa84517f300e9f76bebef6cab5696746c7e461e2"
TURNOVER_SOURCE_SHA = "8d22e5c5dab1298ace2af582c3710fc89098fc65a0dc914325de9634a6df4cff"
SUBJECT_BASE_SHA = "89bba7e45ab9d33390aa5e38f795282b2fcce60ec06c7d3b157b10b606e236a0"

SEEDS = (
    830856774,
    1413814063,
    1204287434,
    730774206,
    46875080,
    817298751,
    455263870,
    1168044096,
)
ARMS = (
    "intact-action-consequence-feedback",
    "shuffled-consequence-correspondence",
)


def _derived_seeds() -> tuple[int, ...]:
    values: list[int] = []
    for index in range(8):
        digest = hashlib.sha256(
            f"{FB_I4_STUDY_SHA}|FB-I5|action-consequence-selection-seed|{index}".encode(
                "utf-8"
            )
        ).digest()
        values.append(int.from_bytes(digest[:4], "big") & 0x7FFFFFFF)
    return tuple(values)


if SEEDS != _derived_seeds():
    raise RuntimeError("FB-I5 frozen seed list does not match registered derivation")


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    source_ticks: int = 1
    branch_ticks: int = 1920
    checkpoints: tuple[int, ...] = (480, 960, 1440, 1920)
    initial_population: int = 128
    minimum_alive: int = 64
    selection_required_sources: int = 7

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("FB-I5 frozen seed panel changed")
        if self.branch_ticks != 1920 or self.checkpoints != (480, 960, 1440, 1920):
            raise ValueError("FB-I5 frozen horizon changed")
        if self.initial_population != 128 or self.minimum_alive != 64:
            raise ValueError("FB-I5 frozen source-health gate changed")
        if self.selection_required_sources != 7:
            raise ValueError("FB-I5 frozen directional gate changed")


def _i3p() -> I3Parameters:
    return I3Parameters()


def _source(base: Any, seed: int, root: Path, p: Parameters) -> dict[str, Any]:
    source = _prepare_source(base, seed=int(seed), output=root, p=_i3p())
    if not all(bool(value) for value in source["source_neutrality"].values()):
        raise RuntimeError("FB-I5 inherited source-neutrality check failed")
    if int(source["scaffold"]["founder_feedback_paths_total"]) != 0:
        raise RuntimeError("FB-I5 source contains a founder feedback path")
    return source


def _structure_metrics(sim: Simulation) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("FB-I5 metrics require Subject VM storage")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if rows.size == 0:
        return {
            "subjects_with_any_feedback_path_fraction": 0.0,
            "subjects_with_action_feedback_path_fraction": 0.0,
            "subjects_with_fact_feedback_path_fraction": 0.0,
            "active_feedback_paths_total": 0,
            "active_action_feedback_paths_total": 0,
            "active_fact_feedback_paths_total": 0,
            "action_gate_abs_mass_per_subject": 0.0,
            "fact_gate_abs_mass_per_subject": 0.0,
            "action_port_counts": [0] * SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
            "fact_port_counts": [0]
            * (SUBJECT_VM_FEEDBACK_EVENT_WIDTH - SUBJECT_VM_FEEDBACK_ACTION_WIDTH),
        }

    expressed = storage.node_expressed[rows]
    ports = storage.node_feedback_port[rows]
    gates = storage.node_feedback_gate[rows].astype(np.float64)
    active = expressed & (ports >= 0)
    action_active = active & (ports < SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    fact_active = active & (ports >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH)

    any_per_subject = np.any(active, axis=1)
    action_per_subject = np.any(action_active, axis=1)
    fact_per_subject = np.any(fact_active, axis=1)

    action_counts = np.zeros(SUBJECT_VM_FEEDBACK_ACTION_WIDTH, dtype=np.int64)
    fact_width = SUBJECT_VM_FEEDBACK_EVENT_WIDTH - SUBJECT_VM_FEEDBACK_ACTION_WIDTH
    fact_counts = np.zeros(fact_width, dtype=np.int64)
    for port in range(SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
        action_counts[port] = int(np.count_nonzero(action_active & (ports == port)))
    for offset in range(fact_width):
        port = SUBJECT_VM_FEEDBACK_ACTION_WIDTH + offset
        fact_counts[offset] = int(np.count_nonzero(fact_active & (ports == port)))

    alive = int(rows.size)
    return {
        "subjects_with_any_feedback_path_fraction": float(np.mean(any_per_subject)),
        "subjects_with_action_feedback_path_fraction": float(np.mean(action_per_subject)),
        "subjects_with_fact_feedback_path_fraction": float(np.mean(fact_per_subject)),
        "active_feedback_paths_total": int(np.count_nonzero(active)),
        "active_action_feedback_paths_total": int(np.count_nonzero(action_active)),
        "active_fact_feedback_paths_total": int(np.count_nonzero(fact_active)),
        "action_gate_abs_mass_per_subject": float(
            np.sum(np.abs(gates[action_active]), dtype=np.float64) / max(alive, 1)
        ),
        "fact_gate_abs_mass_per_subject": float(
            np.sum(np.abs(gates[fact_active]), dtype=np.float64) / max(alive, 1)
        ),
        "action_port_counts": action_counts.astype(int).tolist(),
        "fact_port_counts": fact_counts.astype(int).tolist(),
    }


def _state(sim: Simulation) -> str:
    h = hashlib.sha256()
    h.update(sim.entities.alive.tobytes())
    h.update(sim.entities.entity_id.tobytes())
    h.update(sim.entities.energy.tobytes())
    assert sim.subject_vm.storage is not None
    h.update(sim.subject_vm.storage.node_feedback_port.tobytes())
    h.update(sim.subject_vm.storage.node_feedback_gate.tobytes())
    return h.hexdigest()


def _arm(checkpoint: str, arm: str, root: str, p: Parameters) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(
        Path(checkpoint),
        Path(root),
        backend="cpu",
        until_tick=p.source_ticks + p.branch_ticks,
    )
    _apply_branch_config(sim, physical=True, p=_i3p())
    if arm == ARMS[1]:
        sim.apply_intervention("shuffle-subject-vm-feedback-consequence-correspondence")

    records: list[dict[str, Any]] = []
    for _ in range(p.branch_ticks):
        sim.step()
        elapsed = int(sim.tick - p.source_ticks)
        if elapsed in p.checkpoints:
            alive = int(np.count_nonzero(sim.entities.alive))
            records.append(
                {
                    "tick": elapsed,
                    "alive": alive,
                    **_structure_metrics(sim),
                }
            )

    eligible = int(
        sim.subject_vm_feedback_consequence_correspondence_eligible_rows_total
    )
    permuted = int(
        sim.subject_vm_feedback_consequence_correspondence_permuted_rows_total
    )
    fixed = int(
        sim.subject_vm_feedback_consequence_correspondence_fixed_points_total
    )
    manipulation_exact = (
        arm == ARMS[0] and eligible == permuted == fixed == 0
    ) or (
        arm == ARMS[1] and eligible > 0 and permuted == eligible and fixed == 0
    )
    return {
        "arm": arm,
        "checkpoint_records": records,
        "minimum_alive_met": all(record["alive"] >= p.minimum_alive for record in records),
        "manipulation_exact": manipulation_exact,
        "shuffle_eligible_rows": eligible,
        "shuffle_permuted_rows": permuted,
        "shuffle_fixed_points": fixed,
        "state_sha256": _state(sim),
    }


def run_study(
    turnover_config: str | Path,
    subject_base_config: str | Path,
    *,
    output_dir: str | Path,
    overwrite: bool = False,
) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    root = Path(output_dir).resolve()
    _prepare_output(root, overwrite=overwrite)
    merged = root / "merged_source_config.json"
    base = _base_config(
        Path(turnover_config), Path(subject_base_config), merged, _i3p()
    )

    with ProcessPoolExecutor(max_workers=8) as executor:
        futures = {
            seed: executor.submit(_source, base, seed, root / f"seed_{seed}", p)
            for seed in p.seeds
        }
        sources = {seed: future.result() for seed, future in futures.items()}

    with ProcessPoolExecutor(max_workers=16) as executor:
        futures = {
            (seed, arm): executor.submit(
                _arm,
                sources[seed]["checkpoint"],
                arm,
                str(root / f"seed_{seed}" / arm),
                p,
            )
            for seed in p.seeds
            for arm in ARMS
        }
        results = {key: future.result() for key, future in futures.items()}

    records: list[dict[str, Any]] = []
    valid = 0
    final_fact_positive = 0
    repeated_fact_positive = 0
    final_fact_gate_positive = 0
    for seed in p.seeds:
        intact = results[(seed, ARMS[0])]
        shuffled = results[(seed, ARMS[1])]
        fact_prevalence_shifts: list[float] = []
        fact_gate_mass_shifts: list[float] = []
        action_prevalence_shifts: list[float] = []
        action_gate_mass_shifts: list[float] = []
        for left, right in zip(
            intact["checkpoint_records"], shuffled["checkpoint_records"], strict=True
        ):
            fact_prevalence_shifts.append(
                float(left["subjects_with_fact_feedback_path_fraction"])
                - float(right["subjects_with_fact_feedback_path_fraction"])
            )
            fact_gate_mass_shifts.append(
                float(left["fact_gate_abs_mass_per_subject"])
                - float(right["fact_gate_abs_mass_per_subject"])
            )
            action_prevalence_shifts.append(
                float(left["subjects_with_action_feedback_path_fraction"])
                - float(right["subjects_with_action_feedback_path_fraction"])
            )
            action_gate_mass_shifts.append(
                float(left["action_gate_abs_mass_per_subject"])
                - float(right["action_gate_abs_mass_per_subject"])
            )
        seed_valid = bool(
            intact["minimum_alive_met"]
            and shuffled["minimum_alive_met"]
            and intact["manipulation_exact"]
            and shuffled["manipulation_exact"]
        )
        valid += int(seed_valid)
        final_fact_positive += int(seed_valid and fact_prevalence_shifts[-1] > 0.0)
        repeated_fact_positive += int(
            seed_valid and sum(value > 0.0 for value in fact_prevalence_shifts) >= 2
        )
        final_fact_gate_positive += int(
            seed_valid and fact_gate_mass_shifts[-1] > 0.0
        )
        record = {
            "schema": RECORD_SCHEMA,
            "seed": int(seed),
            "source": sources[seed],
            "arms": {ARMS[0]: intact, ARMS[1]: shuffled},
            "fact_path_prevalence_shifts": fact_prevalence_shifts,
            "fact_gate_abs_mass_shifts": fact_gate_mass_shifts,
            "action_path_prevalence_shifts_descriptive": action_prevalence_shifts,
            "action_gate_abs_mass_shifts_descriptive": action_gate_mass_shifts,
            "seed_valid": seed_valid,
        }
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(root / f"seed_{seed}" / "seed_record.json", record)
        records.append(record)

    qualified = bool(
        valid == 8
        and final_fact_positive >= p.selection_required_sources
        and repeated_fact_positive >= p.selection_required_sources
        and final_fact_gate_positive >= p.selection_required_sources
    )
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "parameters": asdict(p),
        "arms": list(ARMS),
        "fb_i4_negative_study_sha256": FB_I4_STUDY_SHA,
        "seed_records": records,
        "valid_seed_count": valid,
        "final_fact_path_positive_seed_count": final_fact_positive,
        "repeated_fact_path_positive_seed_count": repeated_fact_positive,
        "final_fact_gate_mass_positive_seed_count": final_fact_gate_positive,
        "qualified": qualified,
        "fixed_scaffold_consequence_feedback_selection_claim_authorized": qualified,
        "reinforcement_learning_claim_authorized": False,
        "general_graph_topology_evolution_authorized": False,
        "action_coordinate_readouts_are_descriptive_only": True,
        "next_boundary_if_qualified": (
            "structure-only common-garden plus acute consequence-correspondence shuffle"
        ),
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def verify_target(path: str | Path) -> dict[str, Any]:
    target = json.loads(Path(path).read_text())
    p = Parameters()
    p.validate()
    turnover = Path(target["turnover_source_config"])
    subject_base = Path(target["subject_base_config"])
    gate = target.get("selection_gate", {})
    checks = {
        "schema": target.get("schema") == TARGET_SCHEMA,
        "status": target.get("status") == "PREREGISTERED",
        "seeds": tuple(target.get("seeds", ())) == p.seeds == _derived_seeds(),
        "seed_index_origin": target.get("seed_derivation_index_range") == "0..7",
        "arms": tuple(target.get("arms", ())) == ARMS,
        "horizon": target.get("branch_ticks") == p.branch_ticks
        and tuple(target.get("checkpoints", ())) == p.checkpoints,
        "fbi4_negative_identity": target.get("fb_i4_negative_study_sha256")
        == FB_I4_STUDY_SHA,
        "turnover_source": target.get("turnover_source_config_sha256")
        == TURNOVER_SOURCE_SHA
        == _sha256_file(turnover),
        "subject_base": target.get("subject_base_config_sha256")
        == SUBJECT_BASE_SHA
        == _sha256_file(subject_base),
        "selection_gate": gate.get(
            "minimum_sources_with_positive_final_fact_path_prevalence_shift"
        )
        == p.selection_required_sources
        and gate.get(
            "minimum_sources_with_positive_fact_path_prevalence_shift_at_two_or_more_checkpoints"
        )
        == p.selection_required_sources
        and gate.get(
            "minimum_sources_with_positive_final_fact_gate_abs_mass_shift"
        )
        == p.selection_required_sources
        and gate.get("positive_shift_epsilon") == 0.0,
        "readout_scope": target.get("primary_selection_readout")
        == "living-subject consequence-coordinate feedback-path prevalence: intact minus shuffled"
        and target.get("secondary_required_readout")
        == "living-subject absolute gate mass on consequence-coordinate feedback paths: intact minus shuffled",
        "fbi4_total_path_gate_not_reused": bool(
            target.get("fbi4_total_path_and_contribution_unit_gates_reused") is False
        ),
    }
    return {"passed": all(checks.values()), "checks": checks}


def pack_results(target: str | Path, output_root: str | Path, output: str | Path) -> Path:
    root = Path(output_root)
    report = json.loads((root / "study_report.json").read_text())
    files: list[tuple[Path, str]] = [
        (Path(target), Path(target).name),
        (root / "study_report.json", "study_report.json"),
    ]
    for seed in SEEDS:
        files.append(
            (root / f"seed_{seed}" / "seed_record.json", f"seed_{seed}/seed_record.json")
        )
    manifest = {
        "schema": BUNDLE_SCHEMA,
        "study_sha256": report["study_sha256"],
        "qualified": report["qualified"],
        "files": {arc: _sha256_file(path) for path, arc in files},
    }
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, arc in files:
            archive.write(path, arcname=arc)
        archive.writestr(
            "RESULT_BUNDLE_MANIFEST.json",
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        )
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("verify-target", "run", "status", "pack-results"):
        command = sub.add_parser(name)
        command.add_argument("--target", required=True)
        if name != "verify-target":
            command.add_argument("--output-root", required=True)
        if name == "run":
            command.add_argument("--overwrite", action="store_true")
        if name == "pack-results":
            command.add_argument("--output", required=True)
    args = parser.parse_args()
    target = json.loads(Path(args.target).read_text())
    if args.cmd == "verify-target":
        result = verify_target(args.target)
        print(json.dumps(result))
        raise SystemExit(0 if result["passed"] else 2)
    if args.cmd == "run":
        report = run_study(
            target["turnover_source_config"],
            target["subject_base_config"],
            output_dir=args.output_root,
            overwrite=args.overwrite,
        )
        print(
            json.dumps(
                {
                    "study_sha256": report["study_sha256"],
                    "qualified": report["qualified"],
                }
            )
        )
        return
    if args.cmd == "status":
        report_path = Path(args.output_root) / "study_report.json"
        payload = (
            {"complete": False}
            if not report_path.exists()
            else {"complete": True, **json.loads(report_path.read_text())}
        )
        print(json.dumps(payload, default=str))
        return
    print(pack_results(args.target, args.output_root, args.output))


if __name__ == "__main__":
    main()
