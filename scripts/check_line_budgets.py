#!/usr/bin/env python3
"""Fail fast when governed files consume their reserved line-count headroom."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from se.line_budget import evaluate_line_budgets


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = evaluate_line_budgets(Path(args.project))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    elif report["status"] == "ok":
        tightest = sorted(
            (item for item in report["records"] if item.get("exists")),
            key=lambda item: int(item["working_headroom_lines"]),
        )[:5]
        print(f"LINE BUDGET OK: {len(report['records'])} governed files")
        for item in tightest:
            print(
                f"  {item['path']}: {item['line_count']} "
                f"(<{item['working_limit_exclusive']} working, "
                f"<{item['hard_limit_exclusive']} hard)"
            )
    else:
        print(f"LINE BUDGET ERROR: {len(report['errors'])} issue(s)")
        for error in report["errors"]:
            print(f"  {error}")
    return 0 if report["status"] == "ok" else 2


if __name__ == "__main__":
    raise SystemExit(main())
