"""Run one explicit repository validation profile."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from se.validation import (
    VALIDATION_PLAN_SCHEMA,
    VALIDATION_PROFILES,
    run_validation_plan,
    validation_plan,
)
from se.workspace import find_project_root


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Run a declared validation profile without silently escalating to full tests."
    )
    parser.add_argument("--profile", choices=VALIDATION_PROFILES, required=True)
    parser.add_argument("--project", default=".")
    parser.add_argument("--test", action="append", default=[])
    parser.add_argument("--allow-no-tests", action="store_true")
    parser.add_argument("--report", help="validation-plan report")
    parser.add_argument("--test-report", help="full-shard report used by full/release")
    parser.add_argument("--baseline-ref", default="main")
    parser.add_argument("--plan-only", action="store_true")
    args = parser.parse_args(argv)

    project = find_project_root(args.project)
    report = Path(args.report).resolve() if args.report else None
    try:
        steps = validation_plan(
            project,
            profile=args.profile,
            tests=args.test,
            allow_no_tests=args.allow_no_tests,
            baseline_ref=args.baseline_ref,
            test_report=Path(args.test_report) if args.test_report else None,
        )
    except ValueError as exc:
        parser.error(str(exc))

    payload: dict[str, object] = {
        "schema": VALIDATION_PLAN_SCHEMA,
        "profile": args.profile,
        "project": str(project),
        "steps": [
            {"name": step.name, "command": list(step.command)} for step in steps
        ],
        "plan_only": bool(args.plan_only),
    }
    if not args.plan_only:
        results = run_validation_plan(project, steps)
        payload["results"] = results
        payload["passed"] = bool(results) and all(
            int(item["returncode"]) == 0 for item in results
        )
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if report is not None:
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not args.plan_only and not payload["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
