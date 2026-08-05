"""Pack, verify and restore complete promotion handoffs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from se.promotion_handoff import (
    package_promotion_handoff,
    restore_promotion_handoff,
    verify_promotion_handoff,
)
from se.workspace import find_project_root


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Bind a promotion patch to both promotion and exploration Git histories."
    )
    sub = parser.add_subparsers(dest="action", required=True)

    pack = sub.add_parser("pack")
    pack.add_argument("--project", default=".")
    pack.add_argument("--baseline-ref", required=True)
    pack.add_argument("--promotion-ref", default="main")
    pack.add_argument("--exploration-snapshot", required=True)
    pack.add_argument("--selected-commit", action="append", required=True)
    pack.add_argument(
        "--promotion-mode",
        choices=("preserve-selected", "squash-selected", "reimplemented"),
        required=True,
    )
    pack.add_argument(
        "--tree-relation",
        choices=("exact", "non-exact-reviewed"),
        required=True,
    )
    pack.add_argument("--rationale", required=True)
    pack.add_argument("--exploration-record")
    pack.add_argument("--output", required=True)

    verify = sub.add_parser("verify")
    verify.add_argument("--handoff", required=True)

    restore = sub.add_parser("restore")
    restore.add_argument("--handoff", required=True)
    restore.add_argument("--promotion-clone-to", required=True)
    restore.add_argument("--exploration-clone-to", required=True)

    args = parser.parse_args(argv)
    if args.action == "pack":
        report = package_promotion_handoff(
            find_project_root(args.project),
            Path(args.output),
            baseline_ref=args.baseline_ref,
            promotion_ref=args.promotion_ref,
            exploration_snapshot=Path(args.exploration_snapshot),
            selected_commits=list(args.selected_commit),
            promotion_mode=args.promotion_mode,
            tree_relation=args.tree_relation,
            rationale=args.rationale,
            exploration_record=(Path(args.exploration_record) if args.exploration_record else None),
        )
    elif args.action == "verify":
        report = verify_promotion_handoff(Path(args.handoff))
    else:
        report = restore_promotion_handoff(
            Path(args.handoff),
            Path(args.promotion_clone_to),
            Path(args.exploration_clone_to),
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
