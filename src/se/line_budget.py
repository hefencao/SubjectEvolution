"""Central file line-budget governance with explicit hard-limit reserve."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


POLICY_PATH = "scripts/line_budget_policy.json"
POLICY_SCHEMA = "se-line-budget-policy-v1"


def load_line_budget_policy(project_root: str | Path) -> dict[str, Any]:
    project = Path(project_root).resolve()
    path = project / POLICY_PATH
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"missing line-budget policy: {POLICY_PATH}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid line-budget policy JSON: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("schema") != POLICY_SCHEMA:
        raise ValueError(f"line-budget policy must use schema {POLICY_SCHEMA}")
    entries = payload.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("line-budget policy entries must be a non-empty list")
    minimum_fraction = float(payload.get("minimum_hard_reserve_fraction", 0.0))
    if not 0.0 < minimum_fraction < 1.0:
        raise ValueError("minimum_hard_reserve_fraction must be in (0, 1)")
    seen: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("line-budget entry must be an object")
        relative = str(entry.get("path", ""))
        if not relative or relative in seen:
            raise ValueError(f"line-budget path missing or duplicated: {relative!r}")
        seen.add(relative)
        hard = int(entry.get("hard_limit_exclusive", 0))
        working = int(entry.get("working_limit_exclusive", 0))
        if hard <= 1 or working <= 0 or working >= hard:
            raise ValueError(f"invalid line-budget limits for {relative}: working={working}, hard={hard}")
        minimum_reserve = int(math.ceil(hard * minimum_fraction))
        if hard - working < minimum_reserve:
            raise ValueError(
                f"line-budget reserve too small for {relative}: "
                f"working={working}, hard={hard}, required_reserve>={minimum_reserve}"
            )
    return payload


def evaluate_line_budgets(project_root: str | Path) -> dict[str, Any]:
    project = Path(project_root).resolve()
    policy = load_line_budget_policy(project)
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    for entry in policy["entries"]:
        relative = str(entry["path"])
        path = project / relative
        hard = int(entry["hard_limit_exclusive"])
        working = int(entry["working_limit_exclusive"])
        if not path.is_file():
            errors.append(f"missing governed file: {relative}")
            records.append(
                {
                    "path": relative,
                    "kind": entry.get("kind"),
                    "exists": False,
                    "working_limit_exclusive": working,
                    "hard_limit_exclusive": hard,
                }
            )
            continue
        count = len(path.read_text(encoding="utf-8").splitlines())
        hard_exceeded = count >= hard
        working_exceeded = count >= working
        record = {
            "path": relative,
            "kind": entry.get("kind"),
            "exists": True,
            "line_count": count,
            "working_limit_exclusive": working,
            "hard_limit_exclusive": hard,
            "working_headroom_lines": max(working - count - 1, 0),
            "hard_reserve_remaining_lines": max(hard - count - 1, 0),
            "working_exceeded": working_exceeded,
            "hard_exceeded": hard_exceeded,
        }
        records.append(record)
        if working_exceeded:
            boundary = "hard limit" if hard_exceeded else "working budget"
            errors.append(
                f"{relative}: {count} lines reaches {boundary}; "
                f"working<{working}, hard<{hard}. Split or retire duplicated content; do not raise the limit."
            )
    return {
        "schema": "se-line-budget-report-v1",
        "status": "ok" if not errors else "error",
        "policy_path": POLICY_PATH,
        "minimum_hard_reserve_fraction": policy["minimum_hard_reserve_fraction"],
        "records": records,
        "errors": errors,
    }


__all__ = ["POLICY_PATH", "evaluate_line_budgets", "load_line_budget_policy"]
