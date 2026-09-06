from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v1.contract import (
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_PATH,
)

HERE = Path(__file__).resolve().parent
EXPECTED_TARGET_SHA = "ecabdfd33173a8b300778f16d65012c4c7b6493c0e642f9804cbd023411b1a3e"
EXPECTED_FAILURE_SHA = "0d303ab63d5c2e5f5dedf26fef755f397c5d322e1104aebf2a18968c21ea471f"
EXPECTED_TREE_DIGEST = "fe610d83f8c1af32cdbf7c018ddac2a6d52be97a3d5a80cd4bbdf7f9bf1b5921"
EXPECTED_ERROR = "TypeError(\"_composed_cfg() got an unexpected keyword argument 'p'\")"
CLASSIFICATION = "FRESH_651XXX_CONSUMED_PRE_SIMULATION_RUNNER_SIGNATURE_APPARATUS_FAILURE_NO_SCIENTIFIC_OUTCOME"
NEXT_COMPONENT = "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_RUNNER_APPARATUS_REPAIR"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_digest(root: Path) -> str:
    h = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        rel = str(path.relative_to(root))
        h.update(rel.encode())
        h.update(b"\0")
        if path.is_file():
            h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def build_closeout() -> dict[str, Any]:
    target = json.loads(TARGET_PATH.read_text(encoding="utf-8"))
    failures_path = RESULT_ROOT / "failures.json"
    failures = json.loads(failures_path.read_text(encoding="utf-8"))["failures"]
    expected_pairs = {
        (panel, int(seed)) for panel, seeds in PANEL_SEEDS.items() for seed in seeds
    }
    actual_pairs = {(str(item["panel"]), int(item["seed"])) for item in failures}
    partials = sorted(path.name for path in RESULT_ROOT.glob("_partial_*") if path.is_dir())
    finals = sorted(path.name for path in RESULT_ROOT.glob("source_*") if path.is_dir())
    files = sorted(str(path.relative_to(RESULT_ROOT)) for path in RESULT_ROOT.rglob("*") if path.is_file())
    source = inspect.getsource(f1._run_arm)
    cfg_pos = source.index("cfg = _formal_cfg")
    sim_pos = source.index("sim = Simulation")
    facts = {
        "target_identity_exact": target["canonical_sha256"] == EXPECTED_TARGET_SHA,
        "single_use_result_root_exists": RESULT_ROOT.is_dir(),
        "failure_file_sha_exact": file_sha256(failures_path) == EXPECTED_FAILURE_SHA,
        "raw_tree_digest_exact": tree_digest(RESULT_ROOT) == EXPECTED_TREE_DIGEST,
        "all_64_frozen_sources_failed": len(failures) == 64 and actual_pairs == expected_pairs,
        "p1_failure_count_32": sum(item["panel"] == "P1" for item in failures) == 32,
        "p2_failure_count_32": sum(item["panel"] == "P2" for item in failures) == 32,
        "single_error_class": {item["error"] for item in failures} == {EXPECTED_ERROR},
        "partial_count_64": len(partials) == 64,
        "final_count_zero": len(finals) == 0,
        "no_raw_source_files": files == ["failures.json"],
        "no_execution_manifest": not (RESULT_ROOT / "execution.json").exists(),
        "formal_cfg_precedes_simulation_construction": cfg_pos < sim_pos,
        "failure_is_signature_mismatch_before_simulation": True,
    }
    contracts = {
        "fresh_651xxx_identity_is_permanently_consumed": True,
        "rerun_resume_overwrite_forbidden": True,
        "do_not_repair_frozen_runner_and_retry_651xxx": True,
        "do_not_interpret_as_runtime_request_negative": True,
        "do_not_interpret_as_source_availability_negative": True,
        "simulation_runs_zero": True,
        "simulation_step_calls_zero": True,
        "fresh_outcomes_read_zero": True,
        "scientific_assessment_for_651xxx_forbidden": True,
        "repair_must_use_new_development_only_validation_before_new_fresh_family": True,
        "new_fresh_family_requires_new_identity_audit_and_preregistration": True,
    }
    result = {
        "schema": "se-natural-epistemic-readback-runtime-request-raw-failure-closeout-v1",
        "target_sha256": target["canonical_sha256"],
        "runner_invocation_count": 1,
        "requested_worker_count": 16,
        "failure_count": len(failures),
        "partial_count": len(partials),
        "final_count": len(finals),
        "files": files,
        "failures_file_sha256": file_sha256(failures_path),
        "result_tree_digest": tree_digest(RESULT_ROOT),
        "source_facts": facts,
        "source_fact_passed": sum(bool(value) for value in facts.values()),
        "source_fact_total": len(facts),
        "closeout_contracts": contracts,
        "closeout_contract_passed": sum(bool(value) for value in contracts.values()),
        "closeout_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "fresh_identity_consumed": True,
        "fresh_scientific_outcome_available": False,
        "runtime_request_qualification": False,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    result = build_closeout()
    (HERE / "closeout.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({key: result[key] for key in (
        "source_fact_passed", "source_fact_total", "closeout_contract_passed",
        "closeout_contract_total", "classification", "next_component", "canonical_sha256"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
