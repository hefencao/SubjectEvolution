"""Discover and replay compatible Exact Patch Replay archives from a workspace.

The selector is identity-driven rather than timestamp-driven.  Candidate ZIPs
are inspected in-place, their embedded manifests and patch payload checksums are
validated, and only a unique linear chain beginning at the current main HEAD is
authorized for replay.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile
from typing import Any

from .exact_patch_replay import SCHEMA as EXACT_REPLAY_SCHEMA
from .workspace import configured_path

PLAN_SCHEMA = "se-workspace-exact-patch-replay-plan-v1"
REPORT_SCHEMA = "se-workspace-exact-patch-replay-report-v1"
_DUPLICATE_SUFFIX = re.compile(r"\((\d+)\)(?=\.zip$)", re.IGNORECASE)
_HEX40 = re.compile(r"^[0-9a-f]{40}$")


@dataclass(frozen=True)
class Candidate:
    path: Path
    archive_sha256: str
    canonical_name: str
    manifest: dict[str, Any]
    manifest_sha256: str

    @property
    def baseline(self) -> str:
        return str(self.manifest["baseline"]["commit"])

    @property
    def promotion(self) -> str:
        return str(self.manifest["promotion"]["head"])


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _canonical_sha256(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _git(project: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ("git", *args), cwd=project, text=True, capture_output=True, check=False
    )
    if check and result.returncode != 0:
        raise ValueError(result.stderr.strip() or result.stdout.strip() or f"git {' '.join(args)} failed")
    return result


def _git_text(project: Path, *args: str) -> str:
    return _git(project, *args).stdout.strip()


def _assert_clean(project: Path) -> None:
    dirty = [
        line
        for line in _git_text(project, "status", "--porcelain", "--untracked-files=all").splitlines()
        if not line.endswith(" .se-workspace.toml")
        and not line.endswith("/.se-workspace.toml")
    ]
    if dirty:
        raise ValueError("patch replay requires a clean worktree")


def _canonical_archive_name(name: str) -> str:
    return _DUPLICATE_SUFFIX.sub("", name)


def _validate_commit_id(value: object, label: str) -> str:
    text = str(value)
    if not _HEX40.fullmatch(text):
        raise ValueError(f"invalid {label} commit identity: {text!r}")
    return text


def _load_candidate(path: Path) -> Candidate:
    archive_sha = _sha256_file(path)
    try:
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
            if "REPLAY_MANIFEST.json" not in names:
                raise ValueError("missing REPLAY_MANIFEST.json")
            try:
                manifest = json.loads(archive.read("REPLAY_MANIFEST.json"))
            except Exception as exc:  # JSON/type detail belongs in the error report.
                raise ValueError(f"invalid REPLAY_MANIFEST.json: {exc}") from exc
            if not isinstance(manifest, dict):
                raise ValueError("REPLAY_MANIFEST.json must be an object")
            if manifest.get("schema") != EXACT_REPLAY_SCHEMA:
                raise ValueError(f"unsupported replay schema: {manifest.get('schema')!r}")
            unsigned = dict(manifest)
            recorded_manifest_sha = str(unsigned.pop("manifest_sha256", ""))
            calculated_manifest_sha = _canonical_sha256(unsigned)
            if recorded_manifest_sha != calculated_manifest_sha:
                raise ValueError("manifest canonical identity mismatch")
            baseline = manifest.get("baseline")
            exploration = manifest.get("exploration")
            promotion = manifest.get("promotion")
            integration = manifest.get("main_integration")
            contract = manifest.get("replay_contract")
            if not all(isinstance(x, dict) for x in (baseline, exploration, promotion, integration, contract)):
                raise ValueError("replay manifest sections are incomplete")
            _validate_commit_id(baseline.get("commit"), "baseline")
            _validate_commit_id(exploration.get("head"), "exploration head")
            _validate_commit_id(promotion.get("head"), "promotion head")
            _validate_commit_id(integration.get("promotion_head"), "main integration promotion head")
            if integration.get("promotion_head") != promotion.get("head"):
                raise ValueError("main integration promotion identity mismatch")
            if integration.get("mode") != "fast-forward":
                raise ValueError("exact patch replay discovery requires fast-forward integration")
            if contract.get("direct_update_ref_restore_forbidden") is not True:
                raise ValueError("replay contract does not forbid direct update-ref restore")
            if contract.get("failed_replay_branch_deletion_forbidden") is not True:
                raise ValueError("replay contract does not preserve failed replay branches")
            for label in ("exploration", "promotion"):
                section = manifest[label]
                commits = section.get("commits")
                if not isinstance(commits, list) or not commits:
                    raise ValueError(f"{label} replay series is empty")
                previous = str(baseline["commit"])
                for index, item in enumerate(commits, start=1):
                    if not isinstance(item, dict):
                        raise ValueError(f"{label} commit {index} is malformed")
                    commit = _validate_commit_id(item.get("commit"), f"{label} commit")
                    parent = _validate_commit_id(item.get("parent"), f"{label} parent")
                    if parent != previous:
                        raise ValueError(f"{label} parent chain mismatch at {commit}")
                    patch_name = str(item.get("patch", ""))
                    if not patch_name or patch_name not in names:
                        raise ValueError(f"{label} patch payload missing: {patch_name!r}")
                    patch_sha = _sha256_bytes(archive.read(patch_name))
                    if patch_sha != str(item.get("patch_sha256", "")):
                        raise ValueError(f"{label} patch checksum mismatch: {patch_name}")
                    previous = commit
                if previous != str(section["head"]):
                    raise ValueError(f"{label} series head mismatch")
            if "replay.py" not in names:
                raise ValueError("missing replay.py")
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError(f"corrupt replay archive: {exc}") from exc
    return Candidate(
        path=path.resolve(),
        archive_sha256=archive_sha,
        canonical_name=_canonical_archive_name(path.name),
        manifest=manifest,
        manifest_sha256=recorded_manifest_sha,
    )


def _is_ancestor(project: Path, ancestor: str, descendant: str) -> bool:
    result = _git(project, "merge-base", "--is-ancestor", ancestor, descendant, check=False)
    return result.returncode == 0


def _has_commit(project: Path, commit: str) -> bool:
    return _git(project, "cat-file", "-e", f"{commit}^{{commit}}", check=False).returncode == 0


def discover_patch_replay_plan(project_root: str | Path) -> dict[str, Any]:
    project = Path(project_root).resolve()
    _assert_clean(project)
    main_branch = "main"
    main_head = _git_text(project, "rev-parse", f"refs/heads/{main_branch}^{{commit}}")
    main_tree = _git_text(project, "rev-parse", f"{main_head}^{{tree}}")
    patch_dir = configured_path(project, "patch")
    if not patch_dir.is_dir():
        raise ValueError(f"configured patch directory does not exist: {patch_dir}")

    raw_paths = sorted(
        path for path in patch_dir.iterdir()
        if path.is_file()
        and path.suffix.lower() == ".zip"
        and "subjectevolution" in path.name.lower()
        and "patch" in path.name.lower()
    )
    if not raw_paths:
        raise ValueError(f"no SubjectEvolution Exact Patch Replay candidates in {patch_dir}")

    valid: list[Candidate] = []
    invalid: list[dict[str, str]] = []
    for path in raw_paths:
        try:
            valid.append(_load_candidate(path))
        except Exception as exc:
            invalid.append({"path": str(path), "error": str(exc)})
    if invalid:
        details = "; ".join(f"{Path(x['path']).name}: {x['error']}" for x in invalid)
        raise ValueError(f"invalid or corrupted patch archive candidate(s): {details}")

    families: dict[str, list[Candidate]] = {}
    for candidate in valid:
        families.setdefault(candidate.canonical_name, []).append(candidate)
    selected: list[Candidate] = []
    duplicates: list[dict[str, Any]] = []
    for canonical_name, members in sorted(families.items()):
        identities = {(item.archive_sha256, item.manifest_sha256) for item in members}
        if len(identities) != 1:
            names = ", ".join(sorted(item.path.name for item in members))
            raise ValueError(
                f"authority ambiguity: duplicate-name family {canonical_name!r} has different content: {names}"
            )
        canonical_members = [item for item in members if item.path.name == canonical_name]
        if len(members) > 1 and not canonical_members:
            names = ", ".join(sorted(item.path.name for item in members))
            raise ValueError(
                f"authority ambiguity: identical duplicate files lack canonical {canonical_name!r}: {names}"
            )
        chosen = canonical_members[0] if canonical_members else members[0]
        selected.append(chosen)
        for item in members:
            if item.path != chosen.path:
                duplicates.append(
                    {
                        "canonical": str(chosen.path),
                        "duplicate": str(item.path),
                        "archive_sha256": item.archive_sha256,
                        "manifest_sha256": item.manifest_sha256,
                    }
                )

    by_baseline: dict[str, list[Candidate]] = {}
    for candidate in selected:
        by_baseline.setdefault(candidate.baseline, []).append(candidate)

    applied: list[Candidate] = []
    stale: list[Candidate] = []
    for candidate in selected:
        if _has_commit(project, candidate.promotion) and _is_ancestor(project, candidate.promotion, main_head):
            applied.append(candidate)
        elif _has_commit(project, candidate.baseline) and _is_ancestor(project, candidate.baseline, main_head):
            stale.append(candidate)

    chain: list[Candidate] = []
    planned_head = main_head
    visited: set[tuple[str, str]] = set()
    while True:
        choices = [
            item for item in by_baseline.get(planned_head, [])
            if (item.baseline, item.promotion) not in visited
            and item not in applied
        ]
        promotions = {item.promotion for item in choices}
        if len(promotions) > 1:
            names = ", ".join(sorted(item.path.name for item in choices))
            raise ValueError(f"fork ambiguity at {planned_head}: {names}")
        if not choices:
            break
        # Duplicate manifest identities have already been collapsed by filename family.
        # Different filenames carrying the same edge are still an authority ambiguity:
        # there is no canonical reason to prefer one package over the other.
        if len(choices) > 1:
            names = ", ".join(sorted(item.path.name for item in choices))
            raise ValueError(f"multiple replay archives describe the same applicable edge: {names}")
        chosen = choices[0]
        chain.append(chosen)
        visited.add((chosen.baseline, chosen.promotion))
        planned_head = chosen.promotion

    if not chain and not applied:
        names = ", ".join(sorted(item.path.name for item in selected))
        raise ValueError(
            f"no compatible replay chain starts at current main {main_head}; candidates: {names}"
        )

    # If the current/planned head is a baseline for multiple known promotions, the loop
    # above already stops.  Historical forks behind main are reported but do not block
    # daily forward replay because they cannot be applied from the current main state.
    plan = {
        "schema": PLAN_SCHEMA,
        "project": str(project),
        "patch_dir": str(patch_dir),
        "main_branch": main_branch,
        "current_main_head": main_head,
        "current_main_tree": main_tree,
        "planned_final_head": planned_head,
        "steps": [
            {
                "index": index,
                "archive": str(item.path),
                "archive_sha256": item.archive_sha256,
                "manifest_sha256": item.manifest_sha256,
                "baseline": item.baseline,
                "promotion_head": item.promotion,
                "exploration_branch": item.manifest["exploration"]["branch"],
                "promotion_branch": item.manifest["promotion"]["branch"],
            }
            for index, item in enumerate(chain, start=1)
        ],
        "already_applied": [
            {
                "archive": str(item.path),
                "baseline": item.baseline,
                "promotion_head": item.promotion,
            }
            for item in sorted(applied, key=lambda x: x.path.name)
        ],
        "duplicates": duplicates,
        "historical_incompatible": [
            {
                "archive": str(item.path),
                "baseline": item.baseline,
                "promotion_head": item.promotion,
            }
            for item in sorted(stale, key=lambda x: x.path.name)
            if item not in applied and item not in chain
        ],
    }
    return plan


def replay_patch_chain(
    project_root: str | Path,
    *,
    dry_run: bool = False,
    report_path: str | Path | None = None,
) -> dict[str, Any]:
    project = Path(project_root).resolve()
    plan = discover_patch_replay_plan(project)
    if dry_run:
        result = {**plan, "dry_run": True, "passed": True}
        if report_path is not None:
            path = Path(report_path).expanduser().resolve()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return result

    step_reports: list[dict[str, Any]] = []
    for step in plan["steps"]:
        archive_path = Path(str(step["archive"]))
        with tempfile.TemporaryDirectory(prefix="se-workspace-patch-replay-") as td:
            root = Path(td)
            with zipfile.ZipFile(archive_path) as archive:
                archive.extractall(root)
            step_report_path = root / "step_report.json"
            result = subprocess.run(
                (
                    sys.executable,
                    str(root / "replay.py"),
                    "--project",
                    str(project),
                    "--report",
                    str(step_report_path),
                ),
                cwd=project,
                text=True,
                capture_output=True,
                check=False,
            )
            if result.returncode != 0:
                raise RuntimeError(
                    result.stderr.strip()
                    or result.stdout.strip()
                    or f"replay failed for {archive_path.name}"
                )
            payload = json.loads(step_report_path.read_text(encoding="utf-8"))
            if payload.get("passed") is not True:
                raise RuntimeError(f"replay did not pass for {archive_path.name}")
            actual = _git_text(project, "rev-parse", "main^{commit}")
            if actual != step["promotion_head"]:
                raise RuntimeError(
                    f"replay head mismatch after {archive_path.name}: {actual} != {step['promotion_head']}"
                )
            step_reports.append(
                {
                    "archive": str(archive_path),
                    "archive_sha256": step["archive_sha256"],
                    "manifest_sha256": step["manifest_sha256"],
                    "replay_report": payload,
                }
            )
    final_head = _git_text(project, "rev-parse", "main^{commit}")
    if final_head != plan["planned_final_head"]:
        raise RuntimeError(f"final main mismatch: {final_head} != {plan['planned_final_head']}")
    result = {
        "schema": REPORT_SCHEMA,
        "passed": True,
        "dry_run": False,
        "project": str(project),
        "initial_main_head": plan["current_main_head"],
        "final_main_head": final_head,
        "steps": step_reports,
        "already_applied": plan["already_applied"],
        "duplicates": plan["duplicates"],
        "historical_incompatible": plan["historical_incompatible"],
    }
    if report_path is not None:
        path = Path(report_path).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result
