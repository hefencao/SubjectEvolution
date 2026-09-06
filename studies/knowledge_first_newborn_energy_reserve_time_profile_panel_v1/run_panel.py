from __future__ import annotations

import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.core import execute_seed


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _write(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def _worker(args: tuple[int, str, str]) -> dict[str, Any]:
    seed, panel, partial_text = args
    partial = Path(partial_text)
    partial.mkdir(parents=False, exist_ok=False)
    raw = execute_seed(seed, partial / "f1")
    payload = {
        "schema": "se-first-newborn-energy-reserve-time-profile-raw-source-v1",
        "panel": panel,
        **raw,
    }
    payload["canonical_sha256"] = canonical_sha256(payload)
    _write(partial / "raw.json", payload)
    return {
        "panel": panel,
        "seed": seed,
        "source_available": bool(payload["source_available"]),
        "raw_canonical_sha256": payload["canonical_sha256"],
    }


def run_sources(
    *,
    jobs: list[tuple[int, str]],
    result_root: Path,
    max_workers: int,
    target_sha256: str | None,
) -> dict[str, Any]:
    if result_root.exists():
        raise RuntimeError("result root already exists; resume/rerun/overwrite forbidden")
    if not jobs:
        raise ValueError("at least one source job is required")
    if max_workers < 1:
        raise ValueError("max_workers must be positive")
    result_root.mkdir(parents=True, exist_ok=False)
    manifests: dict[tuple[str, int], dict[str, Any]] = {}
    failures: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                _worker,
                (seed, panel, str(result_root / f"_partial_{panel}_{seed}")),
            ): (seed, panel)
            for seed, panel in jobs
        }
        for future in as_completed(futures):
            seed, panel = futures[future]
            try:
                manifest = future.result()
                os.replace(
                    result_root / f"_partial_{panel}_{seed}",
                    result_root / f"source_{panel}_{seed}",
                )
                manifests[(panel, seed)] = manifest
            except BaseException as exc:
                failures.append({"panel": panel, "seed": seed, "error": repr(exc)})
    if failures:
        _write(result_root / "failures.json", {"failures": failures})
        raise RuntimeError(f"execution failed for {len(failures)} sources; rerun forbidden")
    ordered = [manifests[(panel, seed)] for seed, panel in jobs]
    execution = {
        "schema": "se-first-newborn-energy-reserve-time-profile-raw-execution-v1",
        "target_sha256": target_sha256,
        "source_count": len(ordered),
        "source_present_count": sum(int(item["source_available"]) for item in ordered),
        "final_count": len(ordered),
        "partial_count": len(list(result_root.glob("_partial_*"))),
        "max_workers": int(max_workers),
        "single_cli_invocation": target_sha256 is not None,
        "automatic_resume_rerun_overwrite": False,
        "scientific_assessment_performed": False,
        "sources": ordered,
    }
    execution["canonical_sha256"] = canonical_sha256(execution)
    _write(result_root / "execution.json", execution)
    return execution


__all__ = ["canonical_sha256", "run_sources"]
