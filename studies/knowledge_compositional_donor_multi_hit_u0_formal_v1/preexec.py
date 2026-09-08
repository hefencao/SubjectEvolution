from __future__ import annotations

import json
import subprocess

from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import contract, run_panel


def _git(args: list[str]) -> str:
    return subprocess.check_output(["git", *args], cwd=contract.PROJECT, text=True).strip()


def validate_preexec() -> dict[str, object]:
    verified = run_panel.validate_only()
    status = _git(["status", "--porcelain"])
    head = _git(["rev-parse", "HEAD"])
    main = _git(["rev-parse", "main"])
    if status:
        raise RuntimeError("formal pre-exec requires a clean preregistration checkout")
    if head != main:
        raise RuntimeError("formal pre-exec requires canonical main to equal preregistration HEAD")
    registry = json.loads((contract.PROJECT / "state/experiment_registry.json").read_text())
    if registry.get("active_experiment_id") != contract.EXECUTE_EXPERIMENT_ID:
        raise RuntimeError("machine state does not authorize the frozen raw formal execution")
    if contract.RESULT_ROOT.exists():
        raise RuntimeError("single-use result root is already consumed")
    return {
        **verified,
        "git_head": head,
        "canonical_main": main,
        "worktree_clean": True,
        "active_experiment_id": contract.EXECUTE_EXPERIMENT_ID,
        "formal_cli": f"./scripts/se-python {contract.HERE.relative_to(contract.PROJECT)}/run_panel.py --max-workers {contract.MAX_WORKERS}",
        "fresh_task_simulations_constructed": 0,
        "Simulation_step_calls": 0,
        "ready_for_single_use_formal": True,
    }


def main() -> None:
    print(json.dumps(validate_preexec(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
