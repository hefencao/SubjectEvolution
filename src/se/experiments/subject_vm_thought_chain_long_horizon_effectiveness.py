"""Sharded 1920-tick ordered ThoughtEvent-chain effectiveness study.

The formal panel is intentionally split by ``seed × condition × arm``.  Each
branch resumes only from a formal 480-tick checkpoint and writes a canonical
branch record at completion.  Assembly refuses partial, stale or malformed
shards.

Task decisions reuse the qualified P3 ThoughtEvent-chain mechanism.  The task
runtime is study-local; its registered integrity consequence and thought-cost
debit are settled onto a deterministic living representative from each
pre-branch lineage reservoir in the ordinary ecological simulation.  No
resource is injected and no entity/lineage feedback changes the task schedule.
"""
from __future__ import annotations

import argparse
import copy
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any, Iterable
import zipfile

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..runtime.sim import Simulation
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import ARMS
from .subject_vm_thought_chain_temporal_contingency_prerequisite import (
    CONDITIONS,
    Parameters as P3Parameters,
    _run_arm as run_p3_arm,
)
from .subject_vm_thought_event_t14_turnover import _metrics, _state_sha

REGISTRY_SCHEMA = "se-subject-vm-thought-chain-long-horizon-effectiveness-registry-v2"
SUPPORT_SCALE_REGISTRY_SCHEMA = "se-subject-vm-thought-chain-support-scale-256-registry-v1"
INDEPENDENT_REPLICATION_REGISTRY_SCHEMA = (
    "se-subject-vm-thought-chain-independent-replication-256-registry-v1"
)
SUPPORTED_REGISTRY_SCHEMAS = (
    REGISTRY_SCHEMA,
    SUPPORT_SCALE_REGISTRY_SCHEMA,
    INDEPENDENT_REPLICATION_REGISTRY_SCHEMA,
)
SOURCE_SCHEMA = "se-subject-vm-thought-chain-long-horizon-source-v1"
BRANCH_SCHEMA = "se-subject-vm-thought-chain-long-horizon-branch-v1"
STUDY_SCHEMA = "se-subject-vm-thought-chain-long-horizon-effectiveness-study-v1"
PROGRESS_SCHEMA = "se-subject-vm-thought-chain-long-horizon-progress-v1"
PLAN_SCHEMA = "se-subject-vm-thought-chain-long-horizon-shard-plan-v1"


@dataclass(frozen=True)
class ShardKey:
    seed: int
    condition: str
    arm: str

    @property
    def slug(self) -> str:
        return f"seed_{self.seed}/{self.condition}/{self.arm}"


@dataclass(frozen=True)
class SourceContract:
    seed: int
    source_tick: int
    initial_alive: int
    initial_births: int
    initial_deaths: int
    initial_harvested_resources: tuple[float, ...]
    initial_requested_resources: tuple[float, ...]
    checkpoint: str
    checkpoint_file_sha256: str
    reservoirs: tuple[tuple[int, ...], ...]


def _load_json(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _validate_registry(payload: dict[str, Any]) -> None:
    schema = str(payload.get("schema", ""))
    if schema not in SUPPORTED_REGISTRY_SCHEMAS:
        raise ValueError("unsupported long-horizon registry schema")
    unsigned = dict(payload)
    recorded = str(unsigned.pop("registry_sha256", ""))
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("long-horizon registry checksum mismatch")
    panel = payload["formal_panel"]
    expected_seeds = (
        (14301, 14302, 14303, 14304, 14305, 14306)
        if schema == INDEPENDENT_REPLICATION_REGISTRY_SCHEMA
        else (14201, 14202, 14203, 14204, 14205, 14206)
    )
    if tuple(int(v) for v in payload["source_panel"]) != expected_seeds:
        raise ValueError("formal source panel changed")
    if int(panel["horizon_ticks"]) != 1920:
        raise ValueError("formal horizon changed")
    if tuple(int(v) for v in panel["checkpoint_ticks"]) != (480, 960, 1440, 1920):
        raise ValueError("formal checkpoint panel changed")
    if tuple(str(v) for v in panel["conditions"]) != CONDITIONS:
        raise ValueError("formal condition panel changed")
    if tuple(str(v) for v in panel["arms"]) != ARMS:
        raise ValueError("formal arm panel changed")
    if int(panel["branch_count"]) != len(expected_seeds) * len(CONDITIONS) * len(ARMS):
        raise ValueError("formal branch count changed")
    ticks = tuple(int(v) for v in panel["task_ticks"])
    delays = tuple(int(v) for v in panel["hidden_ticks"])
    if len(ticks) != 28 or len(delays) != 28 or len(set(ticks)) != 28:
        raise ValueError("formal task schedule changed")
    if any(delay not in {4, 6, 8} for delay in delays):
        raise ValueError("formal hidden-tick panel changed")
    if int(panel["minimum_common_support"]) != 8:
        raise ValueError("formal support floor changed")
    if float(panel["wrong_terminal_integrity_consequence"]) != 0.75:
        raise ValueError("formal integrity consequence changed")
    if float(panel["study_only_thought_compute_energy_scale"]) != 0.0000078125:
        raise ValueError("formal thought-energy scale changed")

    source = payload["shared_source_contract"]
    initial_population = int(source.get("initial_population", 128))
    reservoir_count = int(source["reservoir_count"])
    reservoir_width = int(source["lineages_per_reservoir"])
    if reservoir_count != 16 or reservoir_count * reservoir_width != initial_population:
        raise ValueError("source population/reservoir partition mismatch")

    auth = payload["authorization_source"]
    if schema == REGISTRY_SCHEMA:
        if initial_population != 128 or reservoir_width != 8:
            raise ValueError("historical 128-founder registry changed")
        if not bool(auth["formal_candidate_authorized"]):
            raise ValueError("P4c did not authorize the formal panel")
    elif schema == SUPPORT_SCALE_REGISTRY_SCHEMA:
        if initial_population != 256 or reservoir_width != 16:
            raise ValueError("support-scale candidate must use 256 founders and 16-lineage reservoirs")
        if not bool(auth["support_scale_candidate_authorized"]):
            raise ValueError("the failed 128-founder result did not authorize the scale repair")
        if bool(payload.get("long_horizon_effectiveness_claim_authorized_before_replication", True)):
            raise ValueError("support-scale registry cannot pre-authorize an effectiveness claim")
    else:
        if initial_population != 256 or reservoir_width != 16:
            raise ValueError("independent replication must use 256 founders and 16-lineage reservoirs")
        if not bool(auth["independent_replication_candidate_authorized"]):
            raise ValueError("the support-scale assessment did not authorize replication")
        if bool(payload.get("long_horizon_effectiveness_claim_authorized_before_replication", True)):
            raise ValueError("replication registry cannot pre-authorize an effectiveness claim")
        if bool(payload.get("scale_repair_panel_used_for_replication_pass_fail", True)):
            raise ValueError("scale-repair observations cannot enter replication pass/fail")


def load_registry(path: str | Path) -> dict[str, Any]:
    payload = _load_json(path)
    _validate_registry(payload)
    return payload


def _project_root_for_registry(path: str | Path) -> Path:
    registry_path = Path(path).expanduser().resolve()
    for candidate in (registry_path.parent, *registry_path.parents):
        if (candidate / "pyproject.toml").is_file() and (candidate / "src" / "se").is_dir():
            return candidate
    raise ValueError(
        f"cannot locate SubjectEvolution project root from registry: {registry_path}"
    )


def _registry_project_path(registry_path: str | Path, configured: str | Path) -> Path:
    value = Path(configured).expanduser()
    if value.is_absolute():
        return value.resolve()
    return (_project_root_for_registry(registry_path) / value).resolve()


def _apply_json_overrides(
    payload: dict[str, Any], overrides: dict[str, Any]
) -> dict[str, Any]:
    result = copy.deepcopy(payload)
    for dotted, value in sorted(overrides.items()):
        parts = [part for part in str(dotted).split(".") if part]
        if not parts:
            raise ValueError("empty JSON override path")
        current: Any = result
        for part in parts[:-1]:
            if not isinstance(current, dict) or part not in current:
                raise ValueError(f"JSON override path does not exist: {dotted}")
            current = current[part]
        leaf = parts[-1]
        if not isinstance(current, dict) or leaf not in current:
            raise ValueError(f"JSON override path does not exist: {dotted}")
        current[leaf] = copy.deepcopy(value)
    return result


def _json_differences(
    expected: Any,
    actual: Any,
    *,
    path: str = "$",
    limit: int = 24,
) -> list[dict[str, Any]]:
    differences: list[dict[str, Any]] = []

    def visit(left: Any, right: Any, current: str) -> None:
        if len(differences) >= limit:
            return
        if type(left) is not type(right):
            differences.append(
                {
                    "path": current,
                    "expected": left,
                    "actual": right,
                    "kind": "type-or-value",
                }
            )
            return
        if isinstance(left, dict):
            keys = sorted(set(left) | set(right))
            for key in keys:
                if len(differences) >= limit:
                    return
                child = f"{current}.{key}"
                if key not in left:
                    differences.append(
                        {"path": child, "expected": "<absent>", "actual": right[key], "kind": "unexpected"}
                    )
                elif key not in right:
                    differences.append(
                        {"path": child, "expected": left[key], "actual": "<absent>", "kind": "missing"}
                    )
                else:
                    visit(left[key], right[key], child)
            return
        if isinstance(left, list):
            if len(left) != len(right):
                differences.append(
                    {
                        "path": current,
                        "expected_length": len(left),
                        "actual_length": len(right),
                        "kind": "length",
                    }
                )
            for index, (lvalue, rvalue) in enumerate(zip(left, right)):
                if len(differences) >= limit:
                    return
                visit(lvalue, rvalue, f"{current}[{index}]")
            return
        if left != right:
            differences.append(
                {"path": current, "expected": left, "actual": right, "kind": "value"}
            )

    visit(expected, actual, path)
    return differences


def _verify_primary_json_input(
    registry_path: str | Path,
    contract: dict[str, Any],
    *,
    label: str,
    path_key: str,
    raw_sha_key: str,
    canonical_sha_key: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    path = _registry_project_path(registry_path, str(contract[path_key]))
    if not path.is_file():
        raise ValueError(f"{label} config is missing: {path}")
    payload = _load_json(path)
    actual_raw = _sha256_file(path)
    actual_canonical = _canonical_sha256(payload)
    expected_raw = str(contract[raw_sha_key])
    expected_canonical = str(contract.get(canonical_sha_key, ""))
    raw_exact = actual_raw == expected_raw
    canonical_exact = bool(expected_canonical) and actual_canonical == expected_canonical
    if expected_canonical:
        accepted = canonical_exact
    else:
        accepted = raw_exact
    if not accepted:
        raise ValueError(
            f"{label} config identity mismatch: path={path}; "
            f"expected_raw={expected_raw}; actual_raw={actual_raw}; "
            f"expected_canonical={expected_canonical or '<not-recorded>'}; "
            f"actual_canonical={actual_canonical}"
        )
    return payload, {
        "label": label,
        "path": str(path),
        "expected_raw_sha256": expected_raw,
        "actual_raw_sha256": actual_raw,
        "expected_canonical_sha256": expected_canonical or None,
        "actual_canonical_sha256": actual_canonical,
        "raw_exact": raw_exact,
        "canonical_exact": canonical_exact,
        "accepted_by": "raw" if raw_exact else "canonical-json",
    }


def _materialize_turnover_input(
    registry_path: str | Path,
    contract: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    recipe = contract.get("turnover_config_materialization")
    configured_path = _registry_project_path(
        registry_path, str(contract["turnover_config"])
    )
    if not isinstance(recipe, dict):
        return _verify_primary_json_input(
            registry_path,
            contract,
            label="turnover",
            path_key="turnover_config",
            raw_sha_key="turnover_config_file_sha256",
            canonical_sha_key="turnover_config_canonical_sha256",
        )
    if str(recipe.get("schema")) != "se-json-base-overrides-v1":
        raise ValueError("unsupported turnover config materialization schema")
    base_path = _registry_project_path(registry_path, str(recipe["base_config"]))
    if not base_path.is_file():
        raise ValueError(f"turnover materialization base is missing: {base_path}")
    base_payload = _load_json(base_path)
    base_raw = _sha256_file(base_path)
    base_canonical = _canonical_sha256(base_payload)
    expected_base_raw = str(recipe["base_config_file_sha256"])
    expected_base_canonical = str(recipe["base_config_canonical_sha256"])
    if base_canonical != expected_base_canonical:
        raise ValueError(
            "turnover materialization base identity mismatch: "
            f"path={base_path}; expected_raw={expected_base_raw}; actual_raw={base_raw}; "
            f"expected_canonical={expected_base_canonical}; actual_canonical={base_canonical}"
        )
    expected_payload = _apply_json_overrides(
        base_payload, dict(recipe.get("overrides", {}))
    )
    expected_canonical = str(recipe["materialized_canonical_sha256"])
    actual_expected_canonical = _canonical_sha256(expected_payload)
    if actual_expected_canonical != expected_canonical:
        raise ValueError(
            "turnover materialization recipe checksum mismatch: "
            f"expected={expected_canonical}; actual={actual_expected_canonical}"
        )
    expected_raw = str(contract["turnover_config_file_sha256"])
    local_exists = configured_path.is_file()
    local_payload = _load_json(configured_path) if local_exists else None
    local_raw = _sha256_file(configured_path) if local_exists else None
    local_canonical = _canonical_sha256(local_payload) if local_payload is not None else None
    local_semantic_match = local_canonical == expected_canonical
    differences = (
        []
        if local_payload is None or local_semantic_match
        else _json_differences(expected_payload, local_payload)
    )
    return expected_payload, {
        "label": "turnover",
        "path": str(configured_path),
        "derived": True,
        "materialization_schema": str(recipe["schema"]),
        "base_path": str(base_path),
        "base_expected_raw_sha256": expected_base_raw,
        "base_actual_raw_sha256": base_raw,
        "base_expected_canonical_sha256": expected_base_canonical,
        "base_actual_canonical_sha256": base_canonical,
        "overrides": dict(recipe.get("overrides", {})),
        "expected_raw_sha256": expected_raw,
        "expected_canonical_sha256": expected_canonical,
        "local_exists": local_exists,
        "local_raw_sha256": local_raw,
        "local_canonical_sha256": local_canonical,
        "local_raw_exact": local_raw == expected_raw if local_raw is not None else False,
        "local_semantic_match": local_semantic_match,
        "local_copy_used": False,
        "accepted_by": "materialized-canonical-json",
        "local_differences": differences,
        "local_difference_count_capped": len(differences),
    }


def _resolve_registry_inputs(
    registry_path: str | Path,
) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    registry_path = Path(registry_path).expanduser().resolve()
    registry = load_registry(registry_path)
    contract = registry["shared_source_contract"]
    turnover_payload, turnover_report = _materialize_turnover_input(
        registry_path, contract
    )
    subject_payload, subject_report = _verify_primary_json_input(
        registry_path,
        contract,
        label="subject-vm",
        path_key="subject_vm_config",
        raw_sha_key="subject_vm_config_file_sha256",
        canonical_sha_key="subject_vm_config_canonical_sha256",
    )
    task_payload, task_report = _verify_primary_json_input(
        registry_path,
        contract,
        label="task",
        path_key="task_config",
        raw_sha_key="task_config_file_sha256",
        canonical_sha_key="task_config_canonical_sha256",
    )
    report = {
        "schema": "se-subject-vm-thought-chain-registry-input-verification-v1",
        "passed": True,
        "project_version": __version__,
        "registry_path": str(registry_path),
        "registry_sha256": str(registry["registry_sha256"]),
        "project_root": str(_project_root_for_registry(registry_path)),
        "inputs": {
            "turnover": turnover_report,
            "subject_vm": subject_report,
            "task": task_report,
        },
    }
    report["verification_sha256"] = _canonical_sha256(report)
    return {
        "turnover": turnover_payload,
        "subject_vm": subject_payload,
        "task": task_payload,
    }, report


def verify_registry_inputs(registry_path: str | Path) -> dict[str, Any]:
    """Verify and explain every registry-bound config before long execution."""
    _, report = _resolve_registry_inputs(registry_path)
    return report


def expected_shards(registry: dict[str, Any]) -> tuple[ShardKey, ...]:
    panel = registry["formal_panel"]
    return tuple(
        ShardKey(int(seed), str(condition), str(arm))
        for seed in registry["source_panel"]
        for condition in panel["conditions"]
        for arm in panel["arms"]
    )


def _source_dir(root: Path, seed: int) -> Path:
    return root / "sources" / f"seed_{seed}"


def _branch_dir(root: Path, key: ShardKey) -> Path:
    return root / "branches" / key.slug


def _source_record_path(root: Path, seed: int) -> Path:
    return _source_dir(root, seed) / "source_record.json"


def _branch_record_path(root: Path, key: ShardKey) -> Path:
    return _branch_dir(root, key) / "branch_record.json"


def _progress_path(root: Path, key: ShardKey) -> Path:
    return _branch_dir(root, key) / "progress.json"


def _validate_canonical(payload: dict[str, Any], field: str, label: str) -> None:
    recorded = str(payload.get(field, ""))
    unsigned = dict(payload)
    unsigned.pop(field, None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _validate_source_record(payload: dict[str, Any], registry: dict[str, Any]) -> None:
    if payload.get("schema") != SOURCE_SCHEMA:
        raise ValueError("unsupported long-horizon source record")
    _validate_canonical(payload, "source_record_sha256", "source record")
    if str(payload["registry_sha256"]) != str(registry["registry_sha256"]):
        raise ValueError("source/registry identity mismatch")
    if int(payload["seed"]) not in {int(v) for v in registry["source_panel"]}:
        raise ValueError("source seed is outside the formal panel")
    contract = registry["shared_source_contract"]
    reservoirs = payload["reservoirs"]
    if len(reservoirs) != int(contract["reservoir_count"]):
        raise ValueError("source reservoir count mismatch")
    if [int(item["slot"]) for item in reservoirs] != list(range(len(reservoirs))):
        raise ValueError("source reservoir slot identity mismatch")
    if any(len(item["lineage_ids"]) != int(contract["lineages_per_reservoir"]) for item in reservoirs):
        raise ValueError("source reservoir width mismatch")
    if int(payload["initial_alive"]) != int(contract.get("initial_population", 128)):
        raise ValueError("source initial population record mismatch")
    flattened = [int(v) for item in reservoirs for v in item["lineage_ids"]]
    if len(flattened) != len(set(flattened)):
        raise ValueError("source reservoirs overlap")


def _load_source_record(
    root: Path,
    seed: int,
    registry: dict[str, Any],
    *,
    require_checkpoint: bool = False,
) -> dict[str, Any]:
    path = _source_record_path(root, seed)
    payload = _load_json(path)
    _validate_source_record(payload, registry)
    if require_checkpoint:
        checkpoint = root / str(payload["checkpoint"])
        if not checkpoint.is_file() or _sha256_file(checkpoint) != str(payload["checkpoint_file_sha256"]):
            raise ValueError(f"source checkpoint missing or changed: seed={seed}")
    return payload


def _validate_branch_record(
    payload: dict[str, Any], registry: dict[str, Any], source: dict[str, Any], key: ShardKey
) -> None:
    if payload.get("schema") != BRANCH_SCHEMA:
        raise ValueError("unsupported long-horizon branch record")
    _validate_canonical(payload, "branch_record_sha256", "branch record")
    if str(payload["registry_sha256"]) != str(registry["registry_sha256"]):
        raise ValueError("branch/registry identity mismatch")
    if str(payload["source_record_sha256"]) != str(source["source_record_sha256"]):
        raise ValueError("branch/source identity mismatch")
    if (int(payload["seed"]), str(payload["condition"]), str(payload["arm"])) != (
        key.seed,
        key.condition,
        key.arm,
    ):
        raise ValueError("branch key mismatch")
    panel = registry["formal_panel"]
    if int(payload["relative_horizon_ticks"]) != int(panel["horizon_ticks"]):
        raise ValueError("branch horizon mismatch")
    if [int(item["relative_tick"]) for item in payload["checkpoint_records"]] != [
        int(v) for v in panel["checkpoint_ticks"]
    ]:
        raise ValueError("branch checkpoint panel mismatch")
    episodes = payload["episodes"]
    if len(episodes) != len(panel["task_ticks"]):
        raise ValueError("branch episode count mismatch")
    expected_tasks = list(
        enumerate(zip(panel["task_ticks"], panel["hidden_ticks"], strict=True))
    )
    observed_indices: set[int] = set()
    reservoir_count = int(registry["shared_source_contract"]["reservoir_count"])
    for episode, (task_index, (task_tick, hidden_tick)) in zip(
        episodes, expected_tasks, strict=True
    ):
        observed = int(episode["task_index"])
        if observed in observed_indices:
            raise ValueError("branch contains duplicate task indices")
        observed_indices.add(observed)
        if observed != task_index:
            raise ValueError("branch task index order mismatch")
        if int(episode["relative_tick"]) != int(task_tick):
            raise ValueError("branch task tick mismatch")
        if int(episode["hidden_ticks"]) != int(hidden_tick):
            raise ValueError("branch hidden-tick schedule mismatch")
        if str(episode["condition"]) != key.condition or str(episode["arm"]) != key.arm:
            raise ValueError("branch episode condition/arm mismatch")
        completed = [int(v) for v in episode["completed_reservoir_slots"]]
        if len(completed) != len(set(completed)):
            raise ValueError("branch episode contains duplicate reservoir slots")
        if any(slot < 0 or slot >= reservoir_count for slot in completed):
            raise ValueError("branch episode reservoir slot is out of range")
        if int(episode["completed_count"]) != len(completed):
            raise ValueError("branch episode completed-count mismatch")
        outcome_slots = [int(item["slot"]) for item in episode["outcomes"]]
        if outcome_slots != completed:
            raise ValueError("branch episode outcomes do not match completed slots")


def _merged_config(
    registry_path: str | Path,
    registry: dict[str, Any],
    root: Path,
) -> Path:
    inputs, verification = _resolve_registry_inputs(registry_path)
    turnover = copy.deepcopy(inputs["turnover"])
    payload = copy.deepcopy(inputs["task"])
    _write_json(root / "registry_input_verification.json", verification)
    for section in (
        "run",
        "world",
        "environment",
        "entities",
        "information",
        "social",
        "control",
        "functional_modules",
        "physiology",
    ):
        payload[section] = turnover[section]
    payload["run"]["ticks"] = int(registry["formal_panel"]["horizon_ticks"]) + 1
    payload["run"]["full_checkpoint_enabled"] = False
    payload["run"]["checkpoint_ticks"] = []
    expected = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    output = root / "merged_source_config.json"
    if output.exists():
        if output.read_text(encoding="utf-8") != expected:
            raise ValueError("existing merged source config differs from the formal contract")
    else:
        output.write_text(expected, encoding="utf-8")
    return output


def _build_reservoirs(lineages: np.ndarray, *, count: int, width: int) -> list[dict[str, Any]]:
    values = sorted(int(v) for v in np.unique(np.asarray(lineages, dtype=np.uint64)).tolist())
    if len(values) != count * width:
        raise ValueError(
            f"source requires {count * width} unique founder lineages; observed {len(values)}"
        )
    return [
        {"slot": slot, "lineage_ids": values[slot * width : (slot + 1) * width]}
        for slot in range(count)
    ]


def prepare_source(
    registry_path: str | Path,
    output_root: str | Path,
    seed: int,
    *,
    overwrite: bool = False,
) -> dict[str, Any]:
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    seed = int(seed)
    if seed not in {int(v) for v in registry["source_panel"]}:
        raise ValueError(f"seed {seed} is outside the formal panel")
    target = _source_dir(root, seed)
    record_path = target / "source_record.json"
    if record_path.exists() and not overwrite:
        return _load_source_record(root, seed, registry, require_checkpoint=True)
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    merged = _merged_config(registry_path, registry, root)
    base = load_config(merged)
    cfg = replace(base, run=replace(base.run, seed=seed))
    sim = Simulation(cfg, target / "runtime", backend="cpu")
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    contract = registry["shared_source_contract"]
    if initial.size != int(contract.get("initial_population", 128)):
        raise ValueError("source initial population mismatch")
    reservoirs = _build_reservoirs(
        sim.entities.lineage_id[initial],
        count=int(contract["reservoir_count"]),
        width=int(contract["lineages_per_reservoir"]),
    )
    sim.step()
    checkpoint = sim.save_full_checkpoint(target / "shared_source.sechk")
    relative_checkpoint = checkpoint.relative_to(root).as_posix()
    input_verification = _load_json(root / "registry_input_verification.json")
    payload: dict[str, Any] = {
        "schema": SOURCE_SCHEMA,
        "project_version": __version__,
        "registry_sha256": registry["registry_sha256"],
        "registry_input_verification_sha256": input_verification["verification_sha256"],
        "seed": seed,
        "source_tick": int(sim.tick),
        "initial_alive": int(np.count_nonzero(sim.entities.alive)),
        "initial_births": int(sim.total_births),
        "initial_deaths": int(sim.total_deaths),
        "initial_harvested_resources": sim.total_harvested_resources.astype(float).tolist(),
        "initial_requested_resources": sim.total_requested_harvest_resources.astype(float).tolist(),
        "checkpoint": relative_checkpoint,
        "checkpoint_file_sha256": _sha256_file(checkpoint),
        "reservoirs": reservoirs,
        "reservoir_assignment_result_independent": True,
        "resource_or_lineage_feedback_used": False,
    }
    payload["source_record_sha256"] = _canonical_sha256(payload)
    _write_json(record_path, payload)
    return payload


def prepare_sources(
    registry_path: str | Path,
    output_root: str | Path,
    *,
    seeds: Iterable[int] | None = None,
    overwrite: bool = False,
    max_workers: int = 1,
) -> list[dict[str, Any]]:
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    _merged_config(registry_path, registry, root)
    selected = tuple(int(v) for v in (registry["source_panel"] if seeds is None else seeds))
    if max_workers <= 1:
        return [prepare_source(registry_path, output_root, seed, overwrite=overwrite) for seed in selected]
    records: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(prepare_source, registry_path, output_root, seed, overwrite=overwrite): seed
            for seed in selected
        }
        for future in as_completed(futures):
            records.append(future.result())
    return sorted(records, key=lambda item: int(item["seed"]))


def _select_representatives(sim: Simulation, source: dict[str, Any]) -> list[dict[str, int]]:
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    active_lineages = sim.entities.lineage_id[active]
    selected: list[dict[str, int]] = []
    for reservoir in source["reservoirs"]:
        lineages = np.asarray(reservoir["lineage_ids"], dtype=np.uint64)
        candidates = active[np.isin(active_lineages, lineages)]
        if candidates.size == 0:
            continue
        entity_ids = sim.entities.entity_id[candidates]
        row = int(candidates[int(np.argmin(entity_ids))])
        selected.append(
            {
                "slot": int(reservoir["slot"]),
                "row": row,
                "entity_id": int(sim.entities.entity_id[row]),
                "lineage_id": int(sim.entities.lineage_id[row]),
                "generation": int(sim.entities.generation[row]),
            }
        )
    return selected


def _thought_cost_units(record: dict[str, Any]) -> int:
    thought = record["thought_event_accounting"]
    recall = record["recall_accounting"]
    fields = (
        (thought, "counted_emission_cost_units"),
        (thought, "counted_parent_link_cost_units"),
        (thought, "counted_retention_cost_units"),
        (recall, "counted_search_cost_units"),
        (recall, "counted_read_cost_units"),
        (recall, "counted_ingress_cost_units"),
    )
    return sum(int(payload[name]) for payload, name in fields)


def _task_seed(seed: int, task_index: int) -> int:
    return int(seed) * 100 + int(task_index) + 1


def _apply_task(
    sim: Simulation,
    *,
    source: dict[str, Any],
    seed: int,
    task_index: int,
    relative_tick: int,
    hidden_ticks: int,
    condition: str,
    arm: str,
    integrity_consequence: float,
    energy_per_cost_unit: float,
    task_base: Any,
) -> dict[str, Any]:
    representatives = _select_representatives(sim, source)
    task = run_p3_arm(
        task_base,
        seed=_task_seed(seed, task_index),
        arm=arm,
        hidden_ticks=hidden_ticks,
        condition=condition,
        p=P3Parameters(),
    )
    total_cost_units = _thought_cost_units(task)
    subject_count = len(task["choices"])
    if subject_count != len(source["reservoirs"]):
        raise ValueError("task subject count does not match reservoir count")
    if total_cost_units % subject_count != 0:
        raise ValueError("task cost is not exactly divisible by reservoir count")
    cost_per_subject = total_cost_units // subject_count
    rows_by_slot = {item["slot"]: item for item in representatives}
    outcomes: list[dict[str, Any]] = []
    for slot in range(subject_count):
        representative = rows_by_slot.get(slot)
        if representative is None:
            continue
        row = int(representative["row"])
        correct = bool(task["consequences"][slot]["correct"])
        damage = 0.0 if correct else float(integrity_consequence)
        energy_debit = float(cost_per_subject) * float(energy_per_cost_unit)
        integrity_before = float(sim.entities.integrity[row])
        energy_before = float(sim.entities.energy[row])
        if damage:
            sim.entities.integrity[row] = np.float32(sim.entities.integrity[row] - damage)
        if energy_debit:
            sim.entities.energy[row] = np.float32(sim.entities.energy[row] - energy_debit)
        outcomes.append(
            {
                **representative,
                "choice": int(task["choices"][slot]),
                "correct": correct,
                "integrity_damage": damage,
                "thought_cost_units": int(cost_per_subject),
                "thought_energy_debit": energy_debit,
                "integrity_before": integrity_before,
                "integrity_after": float(sim.entities.integrity[row]),
                "energy_before": energy_before,
                "energy_after": float(sim.entities.energy[row]),
                "resource_exposure": [float(v) for v in task["consequences"][slot]["resource_exposure"]],
                "hazard_exposure": float(task["consequences"][slot]["hazard_exposure"]),
            }
        )
    return {
        "task_index": int(task_index),
        "relative_tick": int(relative_tick),
        "hidden_ticks": int(hidden_ticks),
        "condition": condition,
        "arm": arm,
        "task_seed": _task_seed(seed, task_index),
        "available_reservoir_slots": [int(item["slot"]) for item in representatives],
        "completed_reservoir_slots": [int(item["slot"]) for item in outcomes],
        "completed_count": len(outcomes),
        "correct_count": sum(int(item["correct"]) for item in outcomes),
        "thought_cost_units_per_subject": int(cost_per_subject),
        "thought_energy_per_subject": float(cost_per_subject * energy_per_cost_unit),
        "outcomes": outcomes,
        "task_accounting_sha256": _canonical_sha256(
            {
                "thought_event_accounting": task["thought_event_accounting"],
                "recall_accounting": task["recall_accounting"],
            }
        ),
        "ordinary_policy_memory_zero": bool(task["ordinary_policy_memory_zero"]),
        "node_state_cleared_before_every_activation": bool(
            task["node_state_cleared_before_every_activation"]
        ),
    }


def _outcome_metrics(
    sim: Simulation,
    *,
    source: dict[str, Any],
    episodes: list[dict[str, Any]],
    relative_tick: int,
) -> dict[str, Any]:
    metrics = _metrics(
        sim,
        start_births=int(source["initial_births"]),
        start_deaths=int(source["initial_deaths"]),
        initial_alive=int(source["initial_alive"]),
    )
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    integrity = sim.entities.integrity[active].astype(np.float64)
    energy = sim.entities.energy[active].astype(np.float64)
    initial_harvest = np.asarray(source["initial_harvested_resources"], dtype=np.float64)
    initial_requested = np.asarray(source["initial_requested_resources"], dtype=np.float64)
    completed = sum(int(item["completed_count"]) for item in episodes)
    correct = sum(int(item["correct_count"]) for item in episodes)
    task_damage = sum(
        float(outcome["integrity_damage"])
        for episode in episodes
        for outcome in episode["outcomes"]
    )
    thought_units = sum(
        int(outcome["thought_cost_units"])
        for episode in episodes
        for outcome in episode["outcomes"]
    )
    thought_energy = sum(
        float(outcome["thought_energy_debit"])
        for episode in episodes
        for outcome in episode["outcomes"]
    )
    metrics.update(
        {
            "relative_tick": int(relative_tick),
            "integrity_sum": float(np.sum(integrity)) if integrity.size else 0.0,
            "integrity_mean": float(np.mean(integrity)) if integrity.size else 0.0,
            "integrity_min": float(np.min(integrity)) if integrity.size else 0.0,
            "energy_sum": float(np.sum(energy)) if energy.size else 0.0,
            "energy_mean": float(np.mean(energy)) if energy.size else 0.0,
            "energy_min": float(np.min(energy)) if energy.size else 0.0,
            "harvested_resources": (
                sim.total_harvested_resources.astype(np.float64) - initial_harvest
            ).astype(float).tolist(),
            "requested_harvest_resources": (
                sim.total_requested_harvest_resources.astype(np.float64) - initial_requested
            ).astype(float).tolist(),
            "task_completed_total": int(completed),
            "task_correct_total": int(correct),
            "task_correct_fraction": float(correct / completed) if completed else 0.0,
            "task_integrity_damage_total": float(task_damage),
            "task_thought_cost_units_total": int(thought_units),
            "task_thought_energy_total": float(thought_energy),
        }
    )
    return metrics


def _write_progress(
    path: Path,
    *,
    registry: dict[str, Any],
    source: dict[str, Any],
    key: ShardKey,
    relative_tick: int,
    checkpoint: Path,
    checkpoint_records: list[dict[str, Any]],
    episodes: list[dict[str, Any]],
) -> None:
    payload: dict[str, Any] = {
        "schema": PROGRESS_SCHEMA,
        "project_version": __version__,
        "registry_sha256": registry["registry_sha256"],
        "source_record_sha256": source["source_record_sha256"],
        "seed": key.seed,
        "condition": key.condition,
        "arm": key.arm,
        "relative_tick": int(relative_tick),
        "checkpoint": checkpoint.name,
        "checkpoint_file_sha256": _sha256_file(checkpoint),
        "checkpoint_records": checkpoint_records,
        "episodes": episodes,
    }
    payload["progress_sha256"] = _canonical_sha256(payload)
    _write_json(path, payload)


def _load_progress(
    root: Path,
    key: ShardKey,
    registry: dict[str, Any],
    source: dict[str, Any],
) -> tuple[Path, list[dict[str, Any]], list[dict[str, Any]], int] | None:
    path = _progress_path(root, key)
    if not path.exists():
        return None
    payload = _load_json(path)
    if payload.get("schema") != PROGRESS_SCHEMA:
        raise ValueError("unsupported long-horizon progress record")
    _validate_canonical(payload, "progress_sha256", "progress record")
    if str(payload["registry_sha256"]) != str(registry["registry_sha256"]):
        raise ValueError("progress/registry identity mismatch")
    if str(payload["source_record_sha256"]) != str(source["source_record_sha256"]):
        raise ValueError("progress/source identity mismatch")
    if (int(payload["seed"]), str(payload["condition"]), str(payload["arm"])) != (
        key.seed,
        key.condition,
        key.arm,
    ):
        raise ValueError("progress key mismatch")
    checkpoint = _branch_dir(root, key) / str(payload["checkpoint"])
    if not checkpoint.is_file() or _sha256_file(checkpoint) != str(payload["checkpoint_file_sha256"]):
        raise ValueError("progress checkpoint missing or changed")
    return (
        checkpoint,
        list(payload["checkpoint_records"]),
        list(payload["episodes"]),
        int(payload["relative_tick"]),
    )


def run_shard(
    registry_path: str | Path,
    output_root: str | Path,
    *,
    seed: int,
    condition: str,
    arm: str,
    resume: bool = True,
    overwrite: bool = False,
) -> dict[str, Any]:
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    key = ShardKey(int(seed), str(condition), str(arm))
    if key not in set(expected_shards(registry)):
        raise ValueError(f"unexpected shard: {key}")
    source = _load_source_record(root, key.seed, registry, require_checkpoint=True)
    branch_dir = _branch_dir(root, key)
    record_path = branch_dir / "branch_record.json"
    if record_path.exists() and not overwrite:
        payload = _load_json(record_path)
        _validate_branch_record(payload, registry, source, key)
        return payload
    if overwrite and branch_dir.exists():
        shutil.rmtree(branch_dir)
    branch_dir.mkdir(parents=True, exist_ok=True)

    progress = None if not resume else _load_progress(root, key, registry, source)
    if progress is None:
        source_checkpoint = root / str(source["checkpoint"])
        sim = Simulation.from_checkpoint(
            source_checkpoint,
            branch_dir / "runtime",
            backend="cpu",
            until_tick=int(source["source_tick"]) + int(registry["formal_panel"]["horizon_ticks"]),
        )
        checkpoint_records: list[dict[str, Any]] = []
        episodes: list[dict[str, Any]] = []
        current_relative_tick = 0
    else:
        checkpoint, checkpoint_records, episodes, current_relative_tick = progress
        sim = Simulation.from_checkpoint(
            checkpoint,
            branch_dir / "runtime",
            backend="cpu",
            until_tick=int(source["source_tick"]) + int(registry["formal_panel"]["horizon_ticks"]),
        )
        observed = int(sim.tick) - int(source["source_tick"])
        if observed != current_relative_tick:
            raise ValueError("progress checkpoint tick mismatch")

    panel = registry["formal_panel"]
    task_ticks = [int(v) for v in panel["task_ticks"]]
    hidden_ticks = [int(v) for v in panel["hidden_ticks"]]
    task_by_tick = {tick: (index, hidden_ticks[index]) for index, tick in enumerate(task_ticks)}
    checkpoints = {int(v) for v in panel["checkpoint_ticks"]}
    horizon = int(panel["horizon_ticks"])
    task_config = Path(registry["shared_source_contract"]["task_config"]).resolve()
    task_base = load_config(task_config)
    integrity_consequence = float(panel["wrong_terminal_integrity_consequence"])
    energy_scale = float(panel["study_only_thought_compute_energy_scale"])

    while current_relative_tick < horizon:
        sim.step()
        current_relative_tick = int(sim.tick) - int(source["source_tick"])
        if current_relative_tick in task_by_tick:
            index, delay = task_by_tick[current_relative_tick]
            if any(int(item["task_index"]) == index for item in episodes):
                raise ValueError("task episode would be applied twice")
            episodes.append(
                _apply_task(
                    sim,
                    source=source,
                    seed=key.seed,
                    task_index=index,
                    relative_tick=current_relative_tick,
                    hidden_ticks=delay,
                    condition=key.condition,
                    arm=key.arm,
                    integrity_consequence=integrity_consequence,
                    energy_per_cost_unit=energy_scale,
                    task_base=task_base,
                )
            )
        if current_relative_tick in checkpoints:
            checkpoint_records.append(
                _outcome_metrics(
                    sim,
                    source=source,
                    episodes=episodes,
                    relative_tick=current_relative_tick,
                )
            )
            checkpoint = sim.save_full_checkpoint(
                branch_dir / f"checkpoint_{current_relative_tick:04d}.sechk"
            )
            _write_progress(
                _progress_path(root, key),
                registry=registry,
                source=source,
                key=key,
                relative_tick=current_relative_tick,
                checkpoint=checkpoint,
                checkpoint_records=checkpoint_records,
                episodes=episodes,
            )

    if len(checkpoint_records) != len(checkpoints):
        raise ValueError("branch did not emit all formal checkpoints")
    final_metrics = _outcome_metrics(
        sim, source=source, episodes=episodes, relative_tick=current_relative_tick
    )
    payload: dict[str, Any] = {
        "schema": BRANCH_SCHEMA,
        "project_version": __version__,
        "registry_sha256": registry["registry_sha256"],
        "source_record_sha256": source["source_record_sha256"],
        "seed": key.seed,
        "condition": key.condition,
        "arm": key.arm,
        "source_tick": int(source["source_tick"]),
        "relative_horizon_ticks": horizon,
        "checkpoint_records": checkpoint_records,
        "episodes": episodes,
        "final_metrics": final_metrics,
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "communication_enabled": False,
        "secondary_two_cue_environment_enabled": False,
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
    }
    payload["branch_record_sha256"] = _canonical_sha256(payload)
    _write_json(record_path, payload)
    return payload


def run_smoke(
    registry_path: str | Path,
    output_root: str | Path,
    *,
    seed: int = 14201,
    condition: str = "delayed-single-cue",
    arm: str = "intact-chain",
    overwrite: bool = False,
) -> dict[str, Any]:
    """Run a non-formal 96-tick integration smoke with two task episodes."""
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    source = prepare_source(registry_path, root, seed, overwrite=False)
    key = ShardKey(int(seed), str(condition), str(arm))
    if key not in set(expected_shards(registry)):
        raise ValueError(f"unexpected smoke key: {key}")
    target = root / "smoke" / key.slug
    if target.exists():
        if not overwrite:
            record = target / "smoke_record.json"
            if record.exists():
                return _load_json(record)
            raise FileExistsError(target)
        shutil.rmtree(target)
    target.mkdir(parents=True)
    sim = Simulation.from_checkpoint(
        root / str(source["checkpoint"]),
        target / "runtime",
        backend="cpu",
        until_tick=int(source["source_tick"]) + 96,
    )
    task_base = load_config(
        _registry_project_path(
            registry_path, registry["shared_source_contract"]["task_config"]
        )
    )
    episodes: list[dict[str, Any]] = []
    schedule = {32: (0, 4), 64: (1, 6)}
    while int(sim.tick) - int(source["source_tick"]) < 96:
        sim.step()
        relative_tick = int(sim.tick) - int(source["source_tick"])
        if relative_tick in schedule:
            index, delay = schedule[relative_tick]
            episodes.append(
                _apply_task(
                    sim,
                    source=source,
                    seed=int(seed),
                    task_index=index,
                    relative_tick=relative_tick,
                    hidden_ticks=delay,
                    condition=condition,
                    arm=arm,
                    integrity_consequence=float(
                        registry["formal_panel"]["wrong_terminal_integrity_consequence"]
                    ),
                    energy_per_cost_unit=float(
                        registry["formal_panel"]["study_only_thought_compute_energy_scale"]
                    ),
                    task_base=task_base,
                )
            )
    payload: dict[str, Any] = {
        "schema": "se-subject-vm-thought-chain-long-horizon-smoke-v1",
        "project_version": __version__,
        "registry_sha256": registry["registry_sha256"],
        "source_record_sha256": source["source_record_sha256"],
        "seed": int(seed),
        "condition": condition,
        "arm": arm,
        "relative_ticks": 96,
        "episodes": episodes,
        "final_metrics": _outcome_metrics(
            sim, source=source, episodes=episodes, relative_tick=96
        ),
        "formal_evidence": False,
    }
    payload["smoke_sha256"] = _canonical_sha256(payload)
    _write_json(target / "smoke_record.json", payload)
    return payload


def shard_status(registry_path: str | Path, output_root: str | Path) -> dict[str, Any]:
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    complete: list[str] = []
    missing: list[str] = []
    invalid: list[dict[str, str]] = []
    for key in expected_shards(registry):
        path = _branch_record_path(root, key)
        if not path.exists():
            missing.append(key.slug)
            continue
        try:
            source = _load_source_record(root, key.seed, registry)
            payload = _load_json(path)
            _validate_branch_record(payload, registry, source, key)
            complete.append(key.slug)
        except Exception as exc:  # status must report all broken shards
            invalid.append({"shard": key.slug, "error": str(exc)})
    return {
        "schema": "se-subject-vm-thought-chain-long-horizon-status-v1",
        "registry_sha256": registry["registry_sha256"],
        "expected": len(expected_shards(registry)),
        "complete": len(complete),
        "missing": missing,
        "invalid": invalid,
        "ready_to_assemble": not missing and not invalid,
    }


def assemble_study(
    registry_path: str | Path,
    output_root: str | Path,
    *,
    output: str | Path | None = None,
) -> dict[str, Any]:
    registry_path = Path(registry_path).resolve()
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    status = shard_status(registry_path, root)
    if not status["ready_to_assemble"]:
        raise ValueError(
            f"cannot assemble: missing={len(status['missing'])}, invalid={len(status['invalid'])}"
        )
    sources = [_load_source_record(root, int(seed), registry) for seed in registry["source_panel"]]
    branches = []
    for key in expected_shards(registry):
        source = next(item for item in sources if int(item["seed"]) == key.seed)
        payload = _load_json(_branch_record_path(root, key))
        _validate_branch_record(payload, registry, source, key)
        branches.append(payload)
    report: dict[str, Any] = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "registry": registry_path.name,
        "registry_file_sha256": _sha256_file(registry_path),
        "registry_sha256": registry["registry_sha256"],
        "authorization_source": registry["authorization_source"],
        "source_records": sources,
        "branches": branches,
        "source_count": len(sources),
        "branch_count": len(branches),
        "sharded_execution": True,
        "all_shards_canonical": True,
        "communication_enabled": False,
        "secondary_two_cue_environment_enabled": False,
        "no_scalar_composite_score": True,
    }
    report["study_sha256"] = _canonical_sha256(report)
    destination = Path(output).resolve() if output else root / "study_report.json"
    _write_json(destination, report)
    return report


def write_plan(registry_path: str | Path, output_root: str | Path, output: str | Path) -> dict[str, Any]:
    registry_path = Path(registry_path).resolve()
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    plan = {
        "schema": PLAN_SCHEMA,
        "project_version": __version__,
        "registry": str(registry_path),
        "registry_sha256": registry["registry_sha256"],
        "output_root": str(root),
        "prepare_commands": [
            f"PYTHONPATH=src python -m se.experiments.subject_vm_thought_chain_long_horizon_effectiveness prepare-source --registry {registry_path} --output-root {root} --seed {seed}"
            for seed in registry["source_panel"]
        ],
        "shards": [
            {
                "seed": key.seed,
                "condition": key.condition,
                "arm": key.arm,
                "slug": key.slug,
                "command": (
                    "PYTHONPATH=src python -m "
                    "se.experiments.subject_vm_thought_chain_long_horizon_effectiveness "
                    f"run-shard --registry {registry_path} --output-root {root} "
                    f"--seed {key.seed} --condition {key.condition} --arm {key.arm} --resume"
                ),
            }
            for key in expected_shards(registry)
        ],
    }
    plan["plan_sha256"] = _canonical_sha256(plan)
    _write_json(Path(output), plan)
    return plan


def run_all(
    registry_path: str | Path,
    output_root: str | Path,
    *,
    max_workers: int,
    resume: bool = True,
) -> list[dict[str, Any]]:
    registry = load_registry(registry_path)
    prepare_sources(registry_path, output_root, max_workers=min(max_workers, 6))
    keys = expected_shards(registry)
    if max_workers <= 1:
        return [
            run_shard(
                registry_path,
                output_root,
                seed=key.seed,
                condition=key.condition,
                arm=key.arm,
                resume=resume,
            )
            for key in keys
        ]
    results: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(
                run_shard,
                registry_path,
                output_root,
                seed=key.seed,
                condition=key.condition,
                arm=key.arm,
                resume=resume,
            ): key
            for key in keys
        }
        for future in as_completed(futures):
            results.append(future.result())
    return sorted(results, key=lambda item: (int(item["seed"]), str(item["condition"]), str(item["arm"])))


def pack_results(
    registry_path: str | Path,
    output_root: str | Path,
    destination: str | Path,
    *,
    assessment: str | Path | None = None,
) -> Path:
    registry_path = Path(registry_path).resolve()
    registry = load_registry(registry_path)
    root = Path(output_root).resolve()
    study_path = root / "study_report.json"
    if not study_path.exists():
        assemble_study(registry_path, root, output=study_path)
    status = shard_status(registry_path, root)
    if not status["ready_to_assemble"]:
        raise ValueError("cannot pack incomplete formal results")
    files: list[tuple[Path, str]] = [(registry_path, f"protocol/{registry_path.name}"), (study_path, "study/study_report.json")]
    for seed in registry["source_panel"]:
        files.append((_source_record_path(root, int(seed)), f"sources/seed_{seed}/source_record.json"))
    for key in expected_shards(registry):
        files.append((_branch_record_path(root, key), f"branches/{key.slug}/branch_record.json"))
    if assessment is not None:
        assessment_path = Path(assessment).resolve()
        files.append((assessment_path, "assessment/assessment.json"))
    manifest_files = [
        {"path": archive, "size": path.stat().st_size, "sha256": _sha256_file(path)}
        for path, archive in files
    ]
    manifest = {
        "schema": "se-subject-vm-thought-chain-long-horizon-result-bundle-v1",
        "project_version": __version__,
        "registry_sha256": registry["registry_sha256"],
        "files": manifest_files,
    }
    manifest["manifest_sha256"] = _canonical_sha256(manifest)
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        archive.writestr("RESULT_BUNDLE_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        for path, name in files:
            archive.write(path, name)
    return destination


def _parse_seeds(value: str | None) -> tuple[int, ...] | None:
    if value is None:
        return None
    return tuple(int(item.strip()) for item in value.split(",") if item.strip())


def main() -> None:
    parser = argparse.ArgumentParser(description="Sharded long-horizon thought-chain formal study")
    sub = parser.add_subparsers(dest="command", required=True)

    prepare = sub.add_parser("prepare-source")
    prepare.add_argument("--registry", required=True)
    prepare.add_argument("--output-root", required=True)
    prepare.add_argument("--seed", type=int, required=True)
    prepare.add_argument("--overwrite", action="store_true")

    prepare_all = sub.add_parser("prepare-sources")
    prepare_all.add_argument("--registry", required=True)
    prepare_all.add_argument("--output-root", required=True)
    prepare_all.add_argument("--seeds")
    prepare_all.add_argument("--max-workers", type=int, default=1)
    prepare_all.add_argument("--overwrite", action="store_true")

    shard = sub.add_parser("run-shard")
    shard.add_argument("--registry", required=True)
    shard.add_argument("--output-root", required=True)
    shard.add_argument("--seed", type=int, required=True)
    shard.add_argument("--condition", choices=CONDITIONS, required=True)
    shard.add_argument("--arm", choices=ARMS, required=True)
    shard.add_argument("--resume", action="store_true")
    shard.add_argument("--overwrite", action="store_true")

    all_parser = sub.add_parser("run-all")
    all_parser.add_argument("--registry", required=True)
    all_parser.add_argument("--output-root", required=True)
    all_parser.add_argument("--max-workers", type=int, default=4)
    all_parser.add_argument("--resume", action="store_true")

    verify_parser = sub.add_parser("verify-inputs")
    verify_parser.add_argument("--registry", required=True)

    smoke_parser = sub.add_parser("smoke")
    smoke_parser.add_argument("--registry", required=True)
    smoke_parser.add_argument("--output-root", required=True)
    smoke_parser.add_argument("--seed", type=int, default=14201)
    smoke_parser.add_argument("--condition", choices=CONDITIONS, default="delayed-single-cue")
    smoke_parser.add_argument("--arm", choices=ARMS, default="intact-chain")
    smoke_parser.add_argument("--overwrite", action="store_true")

    status_parser = sub.add_parser("status")
    status_parser.add_argument("--registry", required=True)
    status_parser.add_argument("--output-root", required=True)

    plan_parser = sub.add_parser("plan")
    plan_parser.add_argument("--registry", required=True)
    plan_parser.add_argument("--output-root", required=True)
    plan_parser.add_argument("--output", required=True)

    assemble_parser = sub.add_parser("assemble")
    assemble_parser.add_argument("--registry", required=True)
    assemble_parser.add_argument("--output-root", required=True)
    assemble_parser.add_argument("--output")

    pack_parser = sub.add_parser("pack-results")
    pack_parser.add_argument("--registry", required=True)
    pack_parser.add_argument("--output-root", required=True)
    pack_parser.add_argument("--assessment")
    pack_parser.add_argument("--output", required=True)

    args = parser.parse_args()
    if args.command == "prepare-source":
        result = prepare_source(args.registry, args.output_root, args.seed, overwrite=args.overwrite)
    elif args.command == "prepare-sources":
        result = prepare_sources(
            args.registry,
            args.output_root,
            seeds=_parse_seeds(args.seeds),
            overwrite=args.overwrite,
            max_workers=args.max_workers,
        )
    elif args.command == "run-shard":
        result = run_shard(
            args.registry,
            args.output_root,
            seed=args.seed,
            condition=args.condition,
            arm=args.arm,
            resume=args.resume,
            overwrite=args.overwrite,
        )
    elif args.command == "run-all":
        result = run_all(
            args.registry,
            args.output_root,
            max_workers=args.max_workers,
            resume=args.resume,
        )
    elif args.command == "verify-inputs":
        result = verify_registry_inputs(args.registry)
    elif args.command == "smoke":
        result = run_smoke(
            args.registry,
            args.output_root,
            seed=args.seed,
            condition=args.condition,
            arm=args.arm,
            overwrite=args.overwrite,
        )
    elif args.command == "status":
        result = shard_status(args.registry, args.output_root)
    elif args.command == "plan":
        result = write_plan(args.registry, args.output_root, args.output)
    elif args.command == "assemble":
        result = assemble_study(args.registry, args.output_root, output=args.output)
    elif args.command == "pack-results":
        path = pack_results(
            args.registry,
            args.output_root,
            args.output,
            assessment=args.assessment,
        )
        result = {"output": str(path), "sha256": _sha256_file(path)}
    else:  # pragma: no cover
        raise AssertionError(args.command)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
