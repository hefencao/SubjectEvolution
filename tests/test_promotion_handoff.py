import json
from pathlib import Path
import subprocess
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
    assert set(manifest["artifacts"]) == {
        "promotion_patch",
        "promotion_bundle",
        "exploration_snapshot",
    }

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
