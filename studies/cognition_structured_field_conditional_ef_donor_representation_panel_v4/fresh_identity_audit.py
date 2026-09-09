from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract

HERE = Path(__file__).resolve().parent
OUT = HERE / "fresh_identity_audit.json"
BASELINE_MAIN = "2e971594503500986d090b64fc159f92b66d6822"
RESULTS = Path("/home/unkloser/projects/SubjectEvolution-results")
CONSUMED_ROOTS = tuple(
    RESULTS / f"cognition_structured_field_conditional_ef_donor_representation_v{version}"
    for version in (1, 2, 3)
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _lines(command: list[str]) -> list[str]:
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if result.returncode not in (0, 1):
        raise RuntimeError({"command": command, "returncode": result.returncode, "stderr": result.stderr[-2000:]})
    return [line for line in result.stdout.splitlines() if line.strip()]


def build() -> dict[str, Any]:
    seeds = [*contract.E_TASK_SEEDS, *contract.F_TASK_SEEDS]
    seed_union = "|".join(str(seed) for seed in seeds)
    regex = rf"(?<![0-9])(?:{seed_union})(?![0-9])"
    repo_hits = _lines(["git", "grep", "-n", "-P", regex, BASELINE_MAIN, "--"])
    content_hits: list[str] = []
    filename_hits: list[str] = []
    if RESULTS.exists():
        content_hits = _lines([
            "rg", "--hidden", "--no-ignore", "--no-messages", "-P", "-l", "-e", regex, str(RESULTS)
        ])
        # Filename audit is separate because ripgrep searches contents only.
        for path in RESULTS.rglob("*"):
            if not path.is_file():
                continue
            name = path.name
            if any(str(seed) in name for seed in seeds):
                filename_hits.append(str(path))
    unsigned = {
        "schema": "se-cognition-structured-field-conditional-ef-fresh-identity-audit-v4",
        "baseline_main": BASELINE_MAIN[:8],
        "baseline_main_full": BASELINE_MAIN,
        "E_task_seeds": list(contract.E_TASK_SEEDS),
        "F_task_seeds": list(contract.F_TASK_SEEDS),
        "baseline_tracked_repo_exact_seed_hits": len(repo_hits),
        "baseline_tracked_repo_hit_records": repo_hits,
        "external_results_exact_seed_content_hits": len(content_hits),
        "external_results_exact_seed_content_records": content_hits,
        "external_results_exact_seed_filename_hits": len(filename_hits),
        "external_results_exact_seed_filename_records": filename_hits,
        "single_use_result_root": str(contract.RESULT_ROOT),
        "single_use_result_root_absent": not contract.RESULT_ROOT.exists(),
        "consumed_result_roots": [str(path) for path in CONSUMED_ROOTS],
        "consumed_result_roots_reused": any(contract.RESULT_ROOT == path for path in CONSUMED_ROOTS),
        "consumed_partial_raw_reused": False,
        "audit_before_formal_H128_execution": True,
        "seed_choice_read_no_task_outcomes": True,
        "source_choice_read_no_task_outcomes": True,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
    }
    value = {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}
    if (
        value["baseline_tracked_repo_exact_seed_hits"]
        or value["external_results_exact_seed_content_hits"]
        or value["external_results_exact_seed_filename_hits"]
        or not value["single_use_result_root_absent"]
        or value["consumed_result_roots_reused"]
        or value["consumed_partial_raw_reused"]
    ):
        raise RuntimeError("v4 formal identity is not fresh")
    return value


def main() -> None:
    value = build()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "repo_hits": value["baseline_tracked_repo_exact_seed_hits"],
        "content_hits": value["external_results_exact_seed_content_hits"],
        "filename_hits": value["external_results_exact_seed_filename_hits"],
        "root_absent": value["single_use_result_root_absent"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
