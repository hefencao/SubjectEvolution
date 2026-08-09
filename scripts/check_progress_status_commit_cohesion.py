#!/usr/bin/env python3
"""Reject progress commits that detach PROJECT_STATUS from substantive work."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

from se.git_governance import inspect_progress_status_commits


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--baseline-ref", required=True)
    args = parser.parse_args()
    violations = inspect_progress_status_commits(Path(args.project), args.baseline_ref)
    if violations:
        for item in violations:
            print(f"{item.commit} {item.title}: {item.reason}", file=sys.stderr)
        raise SystemExit(1)
    print(f"progress/status commit cohesion: ok ({args.baseline_ref}..HEAD)")


if __name__ == "__main__":
    main()
