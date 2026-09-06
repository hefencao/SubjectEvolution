from __future__ import annotations

import argparse
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.pipeline import (
    SOURCE_TARGET_CANONICAL_SHA256,
    assert_source_identity,
    canon,
    execute_seed,
)

SCHEMA = "se-generic-first-newborn-channel0-harvest-observer-execution-v1"
HERE = Path(__file__).resolve().parent
DEFAULT_RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/generic_first_newborn_channel0_harvest_observer_panel_v1"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def worker(args: tuple[dict[str, Any], str]) -> dict[str, Any]:
    import se

    expected, partial_text = args
    partial = Path(partial_text)
    partial.mkdir(parents=False, exist_ok=False)
    raw = execute_seed(expected, partial / "world")
    write_json(partial / "raw.json", raw)
    return {
        "panel": str(expected["panel"]),
        "seed": int(expected["seed"]),
        "raw_canonical_sha256": raw["canonical_sha256"],
        "source_identity_exact": bool(raw["source_identity_exact"]),
        "T_frozen_exact": bool(raw["T_frozen_exact"]),
        "branch_record_count": int(raw["branch_record_count"]),
        "harvest_record_count": int(raw["harvest_record_count"]),
        "worker_run_panel_path": str(Path(__file__).resolve()),
        "worker_se_path": str(Path(se.__file__).resolve()),
    }


def run_sources(
    *,
    jobs: list[dict[str, Any]],
    result_root: Path,
    max_workers: int,
    target_sha256: str | None,
) -> dict[str, Any]:
    if result_root.exists():
        raise RuntimeError("result root already exists; rerun/resume/overwrite forbidden")
    if not jobs:
        raise ValueError("jobs empty")
    for item in jobs:
        assert_source_identity(item)
    result_root.mkdir(parents=True, exist_ok=False)
    manifests: dict[tuple[str, int], dict[str, Any]] = {}
    failures: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                worker,
                (item, str(result_root / f"_partial_{item['panel']}_{item['seed']}")),
            ): (str(item["panel"]), int(item["seed"]))
            for item in jobs
        }
        for future in as_completed(futures):
            panel, seed = futures[future]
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
        write_json(result_root / "failures.json", {"failures": failures})
        raise RuntimeError(f"{len(failures)} worker failures; rerun forbidden")
    ordered = [manifests[(str(item["panel"]), int(item["seed"]))] for item in jobs]
    out = {
        "schema": SCHEMA,
        "target_sha256": target_sha256,
        "source_count": len(ordered),
        "final_count": len(ordered),
        "partial_count": len(list(result_root.glob("_partial_*"))),
        "max_workers": int(max_workers),
        "single_cli_invocation": target_sha256 is not None,
        "automatic_resume_rerun_overwrite": False,
        "scientific_assessment_performed": False,
        "sources": ordered,
    }
    out["canonical_sha256"] = canon(out)
    write_json(result_root / "execution.json", out)
    return out


def load_target() -> dict[str, Any]:
    path = HERE / "target.json"
    if not path.exists():
        raise RuntimeError("target.json absent; scientific observer target not frozen")
    return json.loads(path.read_text())


def validate_target(target: dict[str, Any]) -> list[dict[str, Any]]:
    payload = {key: value for key, value in target.items() if key != "canonical_sha256"}
    if canon(payload) != target.get("canonical_sha256"):
        raise RuntimeError("target canonical mismatch")
    if target.get("source_target_canonical_sha256") != SOURCE_TARGET_CANONICAL_SHA256:
        raise RuntimeError("source target authority mismatch")
    apparatus = dict(target.get("apparatus", {}))
    expected_hashes = {
        "pipeline_sha256": sha256(HERE / "pipeline.py"),
        "runner_sha256": sha256(HERE / "run_panel.py"),
        "observer_core_sha256": sha256(
            HERE.parent / "generic_first_newborn_channel0_harvest_allocation_opportunity_observer_preflight_v1" / "core.py"
        ),
    }
    for key, actual in expected_hashes.items():
        if apparatus.get(key) != actual:
            raise RuntimeError(f"target apparatus drift: {key}")
    jobs = [dict(item) for item in target["sources"]]
    if len(jobs) != 32:
        raise RuntimeError("target must contain32 sources")
    if int(target.get("followup_steps", -1)) != 24:
        raise RuntimeError("target followup drift")
    for item in jobs:
        assert_source_identity(item)
    return jobs


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--validate-only", action="store_true")
    mode.add_argument("--run-panel", action="store_true")
    parser.add_argument("--max-workers", type=int, default=16)
    args = parser.parse_args(argv)
    target = load_target()
    jobs = validate_target(target)
    if args.validate_only:
        print(
            json.dumps(
                {
                    "valid": True,
                    "source_count": len(jobs),
                    "result_root_exists": DEFAULT_RESULT_ROOT.exists(),
                    "target_sha256": target["canonical_sha256"],
                },
                indent=2,
            )
        )
        return
    result = run_sources(
        jobs=jobs,
        result_root=DEFAULT_RESULT_ROOT,
        max_workers=int(args.max_workers),
        target_sha256=target["canonical_sha256"],
    )
    print(
        json.dumps(
            {
                "execution_canonical_sha256": result["canonical_sha256"],
                "source_count": result["source_count"],
                "final_count": result["final_count"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
