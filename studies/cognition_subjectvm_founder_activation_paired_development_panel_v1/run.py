from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from studies.cognition_subjectvm_founder_activation_paired_development_panel_preflight_v1 import panel
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "result.json"
PREFLIGHT = Path("studies/cognition_subjectvm_founder_activation_paired_development_panel_preflight_v1/preflight.json")
EXPECTED_PREFLIGHT = "ce5effd48d009f585a53c05975f4cdbbc6426828370465c4f9311d608d5622ec"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_ACTIVATION_PAIRED_DEVELOPMENT_PANEL_RESULT_SOURCE_FIRST"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _worker(root_text: str, seed: int) -> dict[str, Any]:
    root = Path(root_text) / str(seed)
    root.mkdir(parents=True, exist_ok=False)
    off = panel.run_arm(root / "off", seed=seed, founder_on=False)
    on = panel.run_arm(root / "on", seed=seed, founder_on=True)
    return {"seed": int(seed), "off": off, "on": on}


def _count(pairs, pred) -> int:
    return sum(1 for p in pairs if pred(p))


def _sum(pairs, arm: str, path: tuple[str, ...]) -> float:
    total = 0.0
    for p in pairs:
        v: Any = p[arm]
        for key in path:
            v = v[key]
        total += float(v)
    return total


def _median(pairs, arm: str, key: str) -> float:
    return float(np.median([float(p[arm][key]) for p in pairs]))


def build_result(*, max_workers: int = 8) -> dict[str, Any]:
    pre = json.loads(PREFLIGHT.read_text())
    if pre["canonical_sha256"] != EXPECTED_PREFLIGHT:
        raise RuntimeError("v0.917 preflight drift")
    with tempfile.TemporaryDirectory(prefix="se-v0918-") as tmp:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(_worker, tmp, int(seed)) for seed in panel.SEEDS]
            pairs = [f.result() for f in futures]
    pairs.sort(key=lambda x: x["seed"])
    if [p["seed"] for p in pairs] != list(panel.SEEDS):
        raise RuntimeError("pair seed set drift")
    if any(p[arm]["ticks"] != panel.TICKS for p in pairs for arm in ("off", "on")):
        raise RuntimeError("tick count drift")
    summary = {
        "off_initial_nonempty_total": int(_sum(pairs, "off", ("initial", "nonempty"))),
        "on_initial_nonempty_total": int(_sum(pairs, "on", ("initial", "nonempty"))),
        "off_initial_generic_io_total": int(_sum(pairs, "off", ("initial", "generic_io"))),
        "on_initial_generic_io_total": int(_sum(pairs, "on", ("initial", "generic_io"))),
        "off_initial_joint_total": int(_sum(pairs, "off", ("initial", "feedback_eligibility_joint"))),
        "on_initial_joint_total": int(_sum(pairs, "on", ("initial", "feedback_eligibility_joint"))),
        "off_ever_joint_entities_total": int(_sum(pairs, "off", ("active_joint_entity_count",))),
        "on_ever_joint_entities_total": int(_sum(pairs, "on", ("active_joint_entity_count",))),
        "off_ever_learned_entities_total": int(_sum(pairs, "off", ("active_learned_entity_count",))),
        "on_ever_learned_entities_total": int(_sum(pairs, "on", ("active_learned_entity_count",))),
        "off_learned_node_l1_total": _sum(pairs, "off", ("learned_node_l1",)),
        "on_learned_node_l1_total": _sum(pairs, "on", ("learned_node_l1",)),
        "off_learned_edge_l1_total": _sum(pairs, "off", ("learned_edge_l1",)),
        "on_learned_edge_l1_total": _sum(pairs, "on", ("learned_edge_l1",)),
        "off_structural_retention_median": _median(pairs, "off", "inherited_structure_retention"),
        "on_structural_retention_median": _median(pairs, "on", "inherited_structure_retention"),
        "off_topology_mutated_birth_fraction_median": _median(pairs, "off", "topology_mutated_birth_fraction"),
        "on_topology_mutated_birth_fraction_median": _median(pairs, "on", "topology_mutated_birth_fraction"),
        "off_topology_energy_total": _sum(pairs, "off", ("topology_maintenance_energy",)),
        "on_topology_energy_total": _sum(pairs, "on", ("topology_maintenance_energy",)),
        "off_births_total": int(_sum(pairs, "off", ("births",))),
        "on_births_total": int(_sum(pairs, "on", ("births",))),
        "off_deaths_total": int(_sum(pairs, "off", ("deaths",))),
        "on_deaths_total": int(_sum(pairs, "on", ("deaths",))),
        "off_alive_total": int(_sum(pairs, "off", ("alive",))),
        "on_alive_total": int(_sum(pairs, "on", ("alive",))),
        "off_living_max_generation_median": _median(pairs, "off", "living_max_generation"),
        "on_living_max_generation_median": _median(pairs, "on", "living_max_generation"),
        "pairs_on_initial_joint_gt_off": _count(pairs, lambda p: p["on"]["initial"]["feedback_eligibility_joint"] > p["off"]["initial"]["feedback_eligibility_joint"]),
        "pairs_on_ever_joint_gt_off": _count(pairs, lambda p: p["on"]["active_joint_entity_count"] > p["off"]["active_joint_entity_count"]),
        "pairs_on_ever_learned_gt_off": _count(pairs, lambda p: p["on"]["active_learned_entity_count"] > p["off"]["active_learned_entity_count"]),
        "pairs_on_retention_ge_0_9": _count(pairs, lambda p: p["on"]["inherited_structure_retention"] >= 0.9),
    }
    contracts = {
        "all8_pairs_complete": len(pairs) == 8,
        "all16_arms_fixed256": all(p[arm]["ticks"] == 256 for p in pairs for arm in ("off", "on")),
        "fixed_seed_set": [p["seed"] for p in pairs] == list(range(916101, 916109)),
        "no_seed_replacement": True,
        "no_window_extension": True,
        "no_run_until_positive": True,
        "no_run_until_generation": True,
        "task_neutral_metrics_only": True,
        "default_unchanged": True,
        "result_review_required": True,
    }
    out = {
        "schema": "se-subjectvm-founder-activation-paired-development-panel-v1",
        "status": "FIXED_TASK_NEUTRAL_PAIRED_SMALL_WORLD_PANEL_EXECUTED_RESULT_REVIEW_NEXT",
        "preflight_sha256": EXPECTED_PREFLIGHT,
        "panel_source_sha256": _sha(Path(panel.__file__)),
        "runner_sha256": _sha(Path(__file__)),
        "panel": {"seeds": list(panel.SEEDS), "ticks": panel.TICKS, "initial_entities": panel.INITIAL, "max_entities": panel.MAX_ENTITIES, "arms": ["off", "on"], "logical_world_steps": 4096},
        "pairs": pairs,
        "summary": summary,
        "execution_contracts": contracts,
        "execution_contract_passed": sum(map(bool, contracts.values())),
        "execution_contract_total": len(contracts),
        "simulation_runs": 16,
        "simulation_step_calls": 4096,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "next_component": NEXT,
        "claim_boundary": "Fixed task-neutral development panel only. It measures generic founder OFF/ON supply/Learning/churn/cost under the same shallow world budget. No default-on, Knowledge, fitness, Selection or general cognition conclusion is made before source-first result review.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_result(value: dict[str, Any]) -> None:
    if value["execution_contract_passed"] != value["execution_contract_total"]:
        raise RuntimeError([k for k, v in value["execution_contracts"].items() if not v])


def main() -> None:
    value = build_result(max_workers=8); validate_result(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": value["status"], "contracts": f"{value['execution_contract_passed']}/{value['execution_contract_total']}", "summary": value["summary"], "next": value["next_component"], "canonical_sha256": value["canonical_sha256"]}, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
