import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

from scripts.package_exploration_snapshot import build_snapshot
from se.promotion_handoff import (
    package_promotion_handoff,
    restore_promotion_handoff,
    verify_promotion_handoff,
)


def _git(project: Path, *args: str) -> str:
    completed = subprocess.run(
        ("git", *args), cwd=project, check=True, capture_output=True, text=True
    )
    return completed.stdout.strip()


def _reflog_message(project: Path, ref: str) -> str:
    return _git(project, "reflog", "show", "-1", "--format=%gs", ref)


def _project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    (project / "src/se").mkdir(parents=True)
    (project / "pyproject.toml").write_text(
        '[project]\nname = "example"\nversion = "1.2.3"\n', encoding="utf-8"
    )
    (project / "src/se/__init__.py").write_text('__version__ = "1.2.3"\n')
    _git(project, "init", "-q")
    _git(project, "config", "user.name", "Test")
    _git(project, "config", "user.email", "test@example.com")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "baseline")
    _git(project, "branch", "-M", "main")
    return project


def _manifest(handoff: Path) -> dict[str, object]:
    with zipfile.ZipFile(handoff) as archive:
        member = next(
            name for name in archive.namelist() if name.endswith("/PROMOTION_HANDOFF.json")
        )
        return json.loads(archive.read(member))


def test_promotion_handoff_binds_patch_to_both_exact_histories(tmp_path: Path) -> None:
    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "tag", "-a", "v1.2.3", "-m", "annotated baseline", baseline)
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "first.txt").write_text("first\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "first exploration commit")
    first = _git(project, "rev-parse", "HEAD")
    (project / "second.txt").write_text("second\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "second exploration commit")
    exploration_head = _git(project, "rev-parse", "HEAD")

    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")

    _git(project, "switch", "-q", "main")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "[PROMOTION] accept exploration")
    promotion_head = _git(project, "rev-parse", "HEAD")

    handoff = tmp_path / "promotion-handoff.zip"
    report = package_promotion_handoff(
        project,
        handoff,
        baseline_ref="v1.2.3",
        promotion_ref="main",
        exploration_snapshot=snapshot,
        selected_commits=[first, exploration_head],
        promotion_mode="squash-selected",
        tree_relation="exact",
        rationale="The accepted tree equals the reviewed exploration head.",
    )
    assert report["passed"] is True
    manifest = _manifest(handoff)
    assert manifest["patch_carries_commit_history"] is False
    assert manifest["patch_is_complete_handoff"] is False
    assert manifest["portable_history_is_required"] is True
    assert manifest["exploration"]["selected_commits"] == [first, exploration_head]
    assert manifest["promotion"]["commits"] == [promotion_head]
    assert manifest["tree_relation"] == "exact"
    assert {
        "promotion_patch",
        "promotion_bundle",
        "exploration_bundle",
        "exploration_snapshot",
        "promotion_format_patch_series",
        "exploration_format_patch_series",
    } <= set(manifest["artifacts"])

    verified = verify_promotion_handoff(handoff)
    assert verified["patch_reconstructs_promotion_tree"] is True
    assert verified["promotion_history_restorable"] is True
    assert verified["exploration_history_restorable"] is True

    promotion_restore = tmp_path / "promotion-restore"
    exploration_restore = tmp_path / "exploration-restore"
    restored = restore_promotion_handoff(
        handoff, promotion_restore, exploration_restore
    )
    assert restored["passed"] is True
    assert _git(promotion_restore, "rev-parse", "HEAD") == promotion_head
    assert _git(exploration_restore, "rev-parse", "HEAD") == exploration_head
    assert _git(promotion_restore, "rev-parse", "HEAD^{tree}") == _git(
        exploration_restore, "rev-parse", "HEAD^{tree}"
    )


def test_promotion_handoff_rejects_unselected_or_out_of_order_history(
    tmp_path: Path,
) -> None:
    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    for name in ("first", "second"):
        (project / f"{name}.txt").write_text(f"{name}\n")
        _git(project, "add", "-A")
        _git(project, "commit", "-q", "-m", name)
    commits = _git(project, "rev-list", "--reverse", "main..HEAD").splitlines()
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")
    _git(project, "switch", "-q", "main")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "promotion")

    with pytest.raises(ValueError, match="ordered subset"):
        package_promotion_handoff(
            project,
            tmp_path / "bad-order.zip",
            baseline_ref=baseline,
            promotion_ref="main",
            exploration_snapshot=snapshot,
            selected_commits=list(reversed(commits)),
            promotion_mode="squash-selected",
            tree_relation="exact",
            rationale="invalid order",
        )
    with pytest.raises(ValueError, match="absent or ambiguous"):
        package_promotion_handoff(
            project,
            tmp_path / "missing.zip",
            baseline_ref=baseline,
            promotion_ref="main",
            exploration_snapshot=snapshot,
            selected_commits=["deadbeef"],
            promotion_mode="squash-selected",
            tree_relation="exact",
            rationale="invalid commit",
        )



def test_promotion_handoff_normalizes_symbolic_head_to_named_branch(
    tmp_path: Path,
) -> None:
    project = _project(tmp_path)
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "change.txt").write_text("exploration\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "exploration")
    selected = _git(project, "rev-parse", "HEAD")
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")

    _git(project, "switch", "-q", "main")
    _git(project, "switch", "-q", "-c", "promote/example")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "promotion")
    promotion_head = _git(project, "rev-parse", "HEAD")

    handoff = tmp_path / "head-promotion.zip"
    package_promotion_handoff(
        project,
        handoff,
        baseline_ref="main~0",
        promotion_ref="HEAD",
        exploration_snapshot=snapshot,
        selected_commits=[selected],
        promotion_mode="squash-selected",
        tree_relation="exact",
        rationale="Symbolic HEAD must be stored as its named local branch.",
    )
    manifest = _manifest(handoff)
    assert manifest["promotion"]["ref"] == "promote/example"

    promotion_restore = tmp_path / "promotion-restore"
    exploration_restore = tmp_path / "exploration-restore"
    restored = restore_promotion_handoff(
        handoff, promotion_restore, exploration_restore
    )
    assert restored["passed"] is True
    assert _git(promotion_restore, "branch", "--show-current") == "promote/example"
    assert _git(promotion_restore, "rev-parse", "HEAD") == promotion_head


def test_promotion_handoff_rejects_detached_symbolic_head(tmp_path: Path) -> None:
    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "change.txt").write_text("exploration\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "exploration")
    selected = _git(project, "rev-parse", "HEAD")
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")
    _git(project, "switch", "--detach", "-q", selected)

    with pytest.raises(ValueError, match="detached HEAD"):
        package_promotion_handoff(
            project,
            tmp_path / "detached.zip",
            baseline_ref=baseline,
            promotion_ref="HEAD",
            exploration_snapshot=snapshot,
            selected_commits=[selected],
            promotion_mode="preserve-selected",
            tree_relation="exact",
            rationale="Detached HEAD must not become a manifest branch name.",
        )


def test_promotion_handoff_imports_exact_refs_into_existing_repo_without_checkout(
    tmp_path: Path,
) -> None:
    from se.promotion_handoff import import_promotion_handoff_refs

    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "first.txt").write_text("first\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "first exploration")
    first = _git(project, "rev-parse", "HEAD")
    (project / "second.txt").write_text("second\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "second exploration")
    exploration_head = _git(project, "rev-parse", "HEAD")
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")

    _git(project, "switch", "-q", "main")
    _git(project, "switch", "-q", "-c", "promote/example")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "promotion")
    promotion_head = _git(project, "rev-parse", "HEAD")
    handoff = tmp_path / "handoff.zip"
    package_promotion_handoff(
        project,
        handoff,
        baseline_ref=baseline,
        promotion_ref="promote/example",
        exploration_snapshot=snapshot,
        selected_commits=[first, exploration_head],
        promotion_mode="squash-selected",
        tree_relation="exact",
        rationale="exact in-place restore",
    )

    # A receiver has only the baseline/current main history and no restored refs.
    receiver = tmp_path / "receiver"
    _git(tmp_path, "clone", "-q", str(project), str(receiver))
    _git(receiver, "switch", "-q", "--detach", baseline)
    _git(receiver, "branch", "-f", "main", baseline)
    for branch in ("promote/example", "branch-exp/example"):
        subprocess.run(
            ("git", "branch", "-D", branch),
            cwd=receiver,
            check=False,
            capture_output=True,
            text=True,
        )
    _git(receiver, "switch", "-q", "main")
    head_before = _git(receiver, "rev-parse", "HEAD")
    status_before = _git(receiver, "status", "--porcelain", "--untracked-files=all")

    dry = import_promotion_handoff_refs(handoff, receiver, dry_run=True)
    assert dry["passed"] is True
    assert dry["new_repositories_created"] is False
    assert not (tmp_path / "promotion-restore").exists()

    restored = import_promotion_handoff_refs(handoff, receiver)
    assert restored["passed"] is True
    assert restored["head_moved"] is False
    assert restored["worktree_changed"] is False
    assert restored["new_repositories_created"] is False
    assert _git(receiver, "rev-parse", "HEAD") == head_before
    assert _git(receiver, "branch", "--show-current") == "main"
    assert _git(receiver, "status", "--porcelain", "--untracked-files=all") == status_before
    assert _git(receiver, "rev-parse", "promote/example") == promotion_head
    assert _git(receiver, "rev-parse", "branch-exp/example") == exploration_head
    assert _git(receiver, "log", "--format=%H", "--reverse", f"{baseline}..branch-exp/example").splitlines() == [first, exploration_head]
    expected_message = f"SubjectEvolution handoff restore {restored['handoff_id']}"
    for ref in restored["refs"]:
        assert _git(receiver, "reflog", "exists", ref) == ""
        assert _reflog_message(receiver, ref) == expected_message
        assert restored["reflogs"][ref]["synthetic_restore_entry"] is True
    metadata = Path(restored["metadata_dir"])
    assert (metadata / "PROMOTION_HANDOFF.json").is_file()
    assert (metadata / "IMPORT_REPORT.json").is_file()


def test_promotion_handoff_repairs_legacy_empty_or_missing_reflogs(
    tmp_path: Path,
) -> None:
    from se.promotion_handoff import import_promotion_handoff_refs

    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "change.txt").write_text("exploration\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "exploration")
    selected = _git(project, "rev-parse", "HEAD")
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")
    _git(project, "switch", "-q", "main")
    _git(project, "switch", "-q", "-c", "promote/example")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "promotion")
    promotion = _git(project, "rev-parse", "HEAD")
    handoff = tmp_path / "handoff.zip"
    package_promotion_handoff(
        project,
        handoff,
        baseline_ref=baseline,
        promotion_ref="promote/example",
        exploration_snapshot=snapshot,
        selected_commits=[selected],
        promotion_mode="squash-selected",
        tree_relation="exact",
        rationale="legacy reflog repair",
    )

    receiver = _project(tmp_path / "receiver-root")
    first = import_promotion_handoff_refs(handoff, receiver)
    head_before = _git(receiver, "rev-parse", "HEAD")
    status_before = _git(receiver, "status", "--porcelain", "--untracked-files=all")
    git_dir = Path(_git(receiver, "rev-parse", "--absolute-git-dir"))
    branch_refs = [
        "refs/heads/promote/example",
        "refs/heads/branch-exp/example",
    ]
    for ref in branch_refs:
        log = git_dir / "logs" / ref
        line = log.read_text(encoding="utf-8").rstrip("\n")
        log.write_text(line.split("\t", 1)[0] + "\t\n", encoding="utf-8")
    audit_root = git_dir / "logs" / "refs" / "se"
    if audit_root.exists():
        import shutil
        shutil.rmtree(audit_root)

    repaired = import_promotion_handoff_refs(handoff, receiver)
    assert repaired["passed"] is True
    assert _git(receiver, "rev-parse", "HEAD") == head_before
    assert _git(receiver, "status", "--porcelain", "--untracked-files=all") == status_before
    assert _git(receiver, "rev-parse", "promote/example") == promotion
    assert _git(receiver, "rev-parse", "branch-exp/example") == selected
    expected_message = f"SubjectEvolution handoff restore {first['handoff_id']}"
    assert set(repaired["actions"].values()) == {"repair-legacy-reflog"}
    for ref in repaired["refs"]:
        assert _reflog_message(receiver, ref) == expected_message
        assert repaired["reflogs"][ref]["synthetic_restore_entry"] is True


def test_promotion_handoff_import_rejects_conflicting_ref_atomically(
    tmp_path: Path,
) -> None:
    from se.promotion_handoff import import_promotion_handoff_refs

    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "change.txt").write_text("exploration\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "exploration")
    selected = _git(project, "rev-parse", "HEAD")
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")
    _git(project, "switch", "-q", "main")
    _git(project, "switch", "-q", "-c", "promote/example")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "promotion")
    handoff = tmp_path / "handoff.zip"
    package_promotion_handoff(
        project,
        handoff,
        baseline_ref=baseline,
        promotion_ref="promote/example",
        exploration_snapshot=snapshot,
        selected_commits=[selected],
        promotion_mode="squash-selected",
        tree_relation="exact",
        rationale="conflict test",
    )

    receiver = _project(tmp_path / "receiver-root")
    conflicting = _git(receiver, "rev-parse", "HEAD")
    _git(receiver, "branch", "promote/example", conflicting)
    with pytest.raises(RuntimeError, match="ref conflicts"):
        import_promotion_handoff_refs(handoff, receiver)
    assert _git(receiver, "rev-parse", "promote/example") == conflicting
    result = subprocess.run(
        ("git", "show-ref", "--verify", "--quiet", "refs/heads/branch-exp/example"),
        cwd=receiver,
        check=False,
    )
    assert result.returncode != 0


def test_promotion_handoff_v2_contains_direct_bundles_patches_and_scripts(
    tmp_path: Path,
) -> None:
    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "one.txt").write_text("one\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "one")
    selected = _git(project, "rev-parse", "HEAD")
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")
    _git(project, "switch", "-q", "main")
    _git(project, "switch", "-q", "-c", "promote/example")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "promotion")
    handoff = tmp_path / "handoff.zip"
    package_promotion_handoff(
        project,
        handoff,
        baseline_ref=baseline,
        promotion_ref="promote/example",
        exploration_snapshot=snapshot,
        selected_commits=[selected],
        promotion_mode="squash-selected",
        tree_relation="exact",
        rationale="v2 artifacts",
    )
    manifest = _manifest(handoff)
    assert manifest["schema"] == "se-promotion-handoff-v2"
    assert manifest["restore_contract"]["default_mode"] == "import-exact-refs-into-existing-repository"
    assert manifest["restore_contract"]["creates_new_repositories"] is False
    assert manifest["restore_contract"]["cross_version_restore_entrypoint"] == "commands/restore_refs.py"
    assert manifest["restore_contract"]["repository_cli_requires_compatible_restore_implementation"] is True
    assert "exploration_bundle" in manifest["artifacts"]
    assert manifest["artifacts"]["promotion_format_patch_series"]["available"] is True
    assert manifest["artifacts"]["exploration_format_patch_series"]["available"] is True
    with zipfile.ZipFile(handoff) as archive:
        names = archive.namelist()
        assert any(name.endswith("/artifacts/exploration.bundle") for name in names)
        assert any(name.endswith("/commands/restore_refs.py") for name in names)
        assert any(name.endswith("/commands/restore_refs.sh") for name in names)
        assert any(name.endswith("/commands/restore_refs.ps1") for name in names)
        import_plan_member = next(name for name in names if name.endswith("/commands/IMPORT_PLAN.json"))
        plan = json.loads(archive.read(import_plan_member))
        assert plan["cross_version_restore_entrypoint"] == "commands/restore_refs.py"
        assert plan["repository_cli_requires_compatible_restore_implementation"] is True
        commands_member = next(name for name in names if name.endswith("/commands/GIT_COMMANDS.md"))
        command_text = archive.read(commands_member).decode("utf-8")
        assert "canonical cross-version restore entrypoint" in command_text
        verify_member = next(name for name in names if name.endswith("/VERIFY.md"))
        verify_text = archive.read(verify_member).decode("utf-8")
        assert "canonical cross-version entrypoint" in verify_text
        assert any("/patches/promotion/" in name for name in names)
        assert any("/patches/exploration/" in name for name in names)
        assert any(name.endswith("/PATCH_REPLAY_LIMITATIONS.md") for name in names)


def test_upgrade_v1_handoff_to_v2_and_run_extracted_restore_script(
    tmp_path: Path,
) -> None:
    from se.promotion_handoff import upgrade_promotion_handoff

    project = _project(tmp_path)
    baseline = _git(project, "rev-parse", "main")
    _git(project, "switch", "-q", "-c", "branch-exp/example")
    (project / "one.txt").write_text("one\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "one")
    selected = _git(project, "rev-parse", "HEAD")
    snapshot = tmp_path / "exploration.zip"
    build_snapshot(project, snapshot, baseline_ref="main")
    _git(project, "switch", "-q", "main")
    _git(project, "switch", "-q", "-c", "promote/example")
    _git(project, "merge", "--squash", "branch-exp/example")
    _git(project, "commit", "-q", "-m", "promotion")
    promotion = _git(project, "rev-parse", "HEAD")
    v2 = tmp_path / "v2.zip"
    package_promotion_handoff(
        project,
        v2,
        baseline_ref=baseline,
        promotion_ref="promote/example",
        exploration_snapshot=snapshot,
        selected_commits=[selected],
        promotion_mode="squash-selected",
        tree_relation="exact",
        rationale="create v2",
    )
    # Downgrade the manifest/artifact layout to the legacy shape for upgrade testing.
    legacy = tmp_path / "legacy.zip"
    with zipfile.ZipFile(v2) as src, zipfile.ZipFile(legacy, "w", zipfile.ZIP_DEFLATED) as dst:
        manifest_member = next(name for name in src.namelist() if name.endswith("/PROMOTION_HANDOFF.json"))
        root = manifest_member.rsplit("/", 1)[0]
        manifest = json.loads(src.read(manifest_member))
        manifest["schema"] = "se-promotion-handoff-v1"
        manifest.pop("handoff_id", None)
        manifest.pop("restore_contract", None)
        manifest.pop("generated_commands", None)
        manifest["artifacts"].pop("exploration_bundle", None)
        manifest["artifacts"].pop("promotion_format_patch_series", None)
        manifest["artifacts"].pop("exploration_format_patch_series", None)
        for name in src.namelist():
            if name == manifest_member:
                dst.writestr(name, json.dumps(manifest, indent=2))
            elif "/commands/" in name or "/patches/" in name or name.endswith("/PATCH_REPLAY_LIMITATIONS.md"):
                continue
            elif name.endswith("/artifacts/exploration.bundle"):
                continue
            else:
                dst.writestr(name, src.read(name))

    upgraded = tmp_path / "upgraded.zip"
    report = upgrade_promotion_handoff(legacy, upgraded)
    assert report["passed"] is True
    assert _manifest(upgraded)["schema"] == "se-promotion-handoff-v2"

    extracted = tmp_path / "extracted"
    with zipfile.ZipFile(upgraded) as archive:
        archive.extractall(extracted)
    root = next(path for path in extracted.iterdir() if path.is_dir())
    receiver = _project(tmp_path / "receiver-root")
    subprocess.run(
        (
            sys.executable,
            str(root / "commands" / "restore_refs.py"),
            "--project",
            str(receiver),
        ),
        check=True,
        capture_output=True,
        text=True,
    )
    assert _git(receiver, "rev-parse", "promote/example") == promotion
    assert _git(receiver, "rev-parse", "branch-exp/example") == selected
    handoff_id = _manifest(upgraded)["handoff_id"]
    expected_message = f"SubjectEvolution handoff restore {handoff_id}"
    assert _reflog_message(receiver, "refs/heads/promote/example") == expected_message
    assert _reflog_message(receiver, "refs/heads/branch-exp/example") == expected_message
    for role in ("baseline", "promotion", "exploration"):
        assert _reflog_message(
            receiver, f"refs/se/handoffs/{handoff_id}/{role}"
        ) == expected_message
