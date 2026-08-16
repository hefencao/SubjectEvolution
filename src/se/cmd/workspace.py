"""Inspect and configure project-local external workspace directories."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from se.patch_replay import replay_patch_chain
from se.state_governance import governance_check, governance_status, write_report
from se.workspace import (
    configure_patch_dir,
    configure_result_bundle_dir,
    configured_path,
    find_project_root,
    list_exploration_records,
    load_workspace_settings,
    write_exploration_record,
)


def _print_settings(data: dict[str, object]) -> None:
    print(f"project root: {data['project_root']}")
    result = data["result_bundle_dir"] or "<not configured>"
    patch = data["patch_dir"] or "<not configured>"
    print(f"result bundle directory: {result}")
    print(f"patch directory: {patch}")
    print(f"settings file: {data['config_path']}")


def _short(commit: object) -> str:
    return str(commit)[:7]


def _print_patch_replay_summary(payload: dict[str, object]) -> None:
    dry_run = bool(payload.get("dry_run"))
    if dry_run:
        initial = str(payload["current_main_head"])
        final = str(payload["planned_final_head"])
        steps = list(payload.get("steps", []))
        print(f"DRY-RUN OK: {_short(initial)} -> {_short(final)} via {len(steps)} package(s)")
        for step in steps:
            item = dict(step)
            archive = Path(str(item["archive"])).name
            print(
                f"  {_short(item['baseline'])} -> {_short(item['promotion_head'])}  {archive}"
            )
        return

    initial = str(payload["initial_main_head"])
    final = str(payload["final_main_head"])
    steps = list(payload.get("steps", []))
    print(f"OK: exact replay {_short(initial)} -> {_short(final)} via {len(steps)} package(s)")




def _print_governance_status(payload: dict[str, object]) -> None:
    task = payload.get("active_task") or {}
    next_experiments = list(payload.get("next_experiments", []))
    next_ids = ", ".join(str(dict(item).get("id")) for item in next_experiments) or "<none>"
    task_text = f"{dict(task).get('id', '<none>')}:{dict(task).get('status', 'unknown')}" if isinstance(task, dict) else str(task)
    print(f"STATE: {payload.get('active_research_line')} | task {task_text} | next {next_ids}")
    issues = list(payload.get("unresolved_issues", []))
    for issue in issues:
        item = dict(issue)
        print(f"  {item.get('issue_id')}: {item.get('question')}")
        for hyp in item.get("competing_explanations", []):
            h = dict(hyp)
            print(f"    {h.get('class')}  {h.get('status')}  {h.get('id')}")


def _print_governance_check(payload: dict[str, object]) -> None:
    errors = list(payload.get("errors", []))
    if not errors:
        print(
            f"STATE CHECK OK: {len(dict(payload.get('checks', {})))} checks | "
            f"head {_short(payload.get('head'))}"
        )
        return
    print(f"STATE CHECK ERROR: {len(errors)} issue(s)")
    for error in errors:
        print(f"  {error}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Inspect or configure project-external workspace directories."
    )
    subparsers = parser.add_subparsers(dest="action", required=True)

    show = subparsers.add_parser("show", help="show current workspace settings")
    show.add_argument("--json", action="store_true")

    config = subparsers.add_parser("config", help="set workspace directories")
    config.add_argument("--set-result-dir")
    config.add_argument("--set-patch-dir")
    config.add_argument("--json", action="store_true")

    path = subparsers.add_parser("path", help="print one configured directory only")
    path.add_argument("kind", choices=("result", "patch"))

    patch = subparsers.add_parser("patch", help="discover or replay Exact Patch Replay archives")
    patch_subparsers = patch.add_subparsers(dest="patch_action", required=True)
    replay = patch_subparsers.add_parser("replay", help="apply the unique compatible replay chain")
    replay.add_argument("--project", default=".")
    replay.add_argument("--dry-run", action="store_true")
    replay.add_argument("--report")
    replay.add_argument(
        "--json",
        action="store_true",
        help="print the detailed machine payload instead of the concise operator summary",
    )

    governance = subparsers.add_parser(
        "governance", help="inspect or validate machine-readable project state governance"
    )
    governance_subparsers = governance.add_subparsers(
        dest="governance_action", required=True
    )
    governance_status_parser = governance_subparsers.add_parser(
        "status", help="show current state, next experiments, and explanation competition"
    )
    governance_status_parser.add_argument("--project", default=".")
    governance_status_parser.add_argument("--json", action="store_true")
    governance_check_parser = governance_subparsers.add_parser(
        "check", help="validate registries, cross-links, stop-first rules, and repeated-error automation"
    )
    governance_check_parser.add_argument("--project", default=".")
    governance_check_parser.add_argument("--delivery-path", action="append", default=[])
    governance_check_parser.add_argument("--handoff-path")
    governance_check_parser.add_argument("--report")
    governance_check_parser.add_argument("--json", action="store_true")

    record = subparsers.add_parser(
        "exploration-record",
        help="write an external HOLD/PROMOTE/ARCHIVE record for an exploration branch",
    )
    record.add_argument(
        "--task-type",
        choices=(
            "MAIN-EXP", "BRANCH-EXP", "PARAM-EXP", "EVOLVE-ENV",
            "EVOLVE-SUBJECT", "ENGINEERING", "DOC-GOV"
        ),
        required=True,
    )
    record.add_argument("--title", required=True)
    record.add_argument("--disposition", choices=("hold", "promote", "archive"), default="hold")
    record.add_argument(
        "--outcome",
        choices=(
            "no-new-evidence",
            "negative-no-status-change",
            "inconclusive",
            "candidate",
            "important-evidence",
            "reusable-tooling",
        ),
        required=True,
    )
    record.add_argument("--reason", required=True)
    record.add_argument("--baseline-ref", default="main")
    record.add_argument("--evidence", action="append", default=[])
    record.add_argument("--recommended-commit", action="append", default=[])
    record.add_argument(
        "--validation-profile",
        choices=("docs", "parameter", "scoped", "integration", "full", "release"),
    )

    listing = subparsers.add_parser(
        "exploration-list", help="list external exploration handoff records"
    )
    listing.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.action == "governance":
            root = find_project_root(args.project)
            if args.governance_action == "status":
                payload = governance_status(root)
                if args.json:
                    print(json.dumps(payload, ensure_ascii=False, indent=2))
                else:
                    _print_governance_status(payload)
                return
            payload = governance_check(
                root,
                delivery_paths=args.delivery_path,
                handoff_path=args.handoff_path,
            )
            write_report(args.report, payload)
            if args.json:
                print(json.dumps(payload, ensure_ascii=False, indent=2))
            else:
                _print_governance_check(payload)
            if payload["status"] != "ok":
                raise SystemExit(2)
            return
        if args.action == "patch":
            root = find_project_root(args.project)
            payload = replay_patch_chain(
                root, dry_run=args.dry_run, report_path=args.report
            )
            if args.json:
                print(json.dumps(payload, ensure_ascii=False, indent=2))
            else:
                _print_patch_replay_summary(payload)
            return
        root = find_project_root()
        if args.action == "path":
            print(configured_path(root, args.kind))
            return
        if args.action == "exploration-record":
            data = write_exploration_record(
                root,
                task_type=args.task_type,
                title=args.title,
                disposition=args.disposition,
                outcome=args.outcome,
                reason=args.reason,
                baseline_ref=args.baseline_ref,
                evidence=tuple(args.evidence),
                recommended_commits=tuple(args.recommended_commit),
                validation_profile=args.validation_profile,
            )
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return
        if args.action == "exploration-list":
            records = list_exploration_records(root)
            if args.json:
                print(json.dumps(records, ensure_ascii=False, indent=2))
            else:
                for item in records:
                    print(
                        f"{item['integration_disposition']:7} "
                        f"{item['branch']} {item['head_commit'][:12]} "
                        f"{item['outcome']}"
                    )
            return
        data = load_workspace_settings(root)
        if args.action == "config":
            if not args.set_result_dir and not args.set_patch_dir:
                parser.error("config requires --set-result-dir and/or --set-patch-dir")
            if args.set_result_dir:
                data = configure_result_bundle_dir(root, args.set_result_dir)
            if args.set_patch_dir:
                data = configure_patch_dir(root, args.set_patch_dir)
    except (ValueError, FileNotFoundError) as exc:
        parser.error(str(exc))

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        _print_settings(data)


if __name__ == "__main__":
    main()
