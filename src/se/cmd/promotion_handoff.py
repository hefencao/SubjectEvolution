"""Pack, verify, restore, clone and upgrade complete promotion handoffs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from se.promotion_handoff import (
    clone_promotion_handoff_histories,
    import_promotion_handoff_refs,
    package_promotion_handoff,
    upgrade_promotion_handoff,
    verify_promotion_handoff,
)
from se.workspace import find_project_root


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Bind promotion tree deltas to exact promotion/exploration histories. "
            "The default restore operation imports refs into an existing repository."
        )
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

    restore = sub.add_parser(
        "restore",
        help="import exact promotion/exploration refs into the current repository",
    )
    restore.add_argument("--handoff", required=True)
    restore.add_argument("--project", default=".")
    restore.add_argument("--dry-run", action="store_true")

    import_refs = sub.add_parser(
        "import-refs",
        help="alias of restore; import exact refs without checkout",
    )
    import_refs.add_argument("--handoff", required=True)
    import_refs.add_argument("--project", default=".")
    import_refs.add_argument("--dry-run", action="store_true")

    clone = sub.add_parser(
        "clone-histories",
        help="legacy review mode: clone two separate repositories",
    )
    clone.add_argument("--handoff", required=True)
    clone.add_argument("--promotion-clone-to", required=True)
    clone.add_argument("--exploration-clone-to", required=True)

    upgrade = sub.add_parser(
        "upgrade",
        help="upgrade a v1 handoff to v2 with direct bundles and restore scripts",
    )
    upgrade.add_argument("--handoff", required=True)
    upgrade.add_argument("--output", required=True)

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
            exploration_record=(
                Path(args.exploration_record) if args.exploration_record else None
            ),
        )
    elif args.action == "verify":
        report = verify_promotion_handoff(Path(args.handoff))
    elif args.action in {"restore", "import-refs"}:
        report = import_promotion_handoff_refs(
            Path(args.handoff),
            find_project_root(args.project),
            dry_run=bool(args.dry_run),
        )
    elif args.action == "clone-histories":
        report = clone_promotion_handoff_histories(
            Path(args.handoff),
            Path(args.promotion_clone_to),
            Path(args.exploration_clone_to),
        )
    else:
        report = upgrade_promotion_handoff(
            Path(args.handoff), Path(args.output)
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
