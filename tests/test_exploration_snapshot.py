import json
from pathlib import Path
import subprocess
import zipfile

import pytest

from scripts.package_exploration_snapshot import build_snapshot
from scripts.restore_exploration_snapshot import restore


def _git(project: Path, *args: str) -> str:
    completed = subprocess.run(
        ("git", *args), cwd=project, check=True, capture_output=True, text=True
    )
    return completed.stdout.strip()


def _project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    (project / "studies").mkdir(parents=True)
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


def _read_manifest(output: Path) -> tuple[str, dict[str, object], list[str]]:
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        manifest_name = next(
            name for name in names if name.endswith("/EXPLORATION_HANDOFF.json")
        )
        return manifest_name.rsplit("/", 1)[0], json.loads(archive.read(manifest_name)), names


def test_exploration_snapshot_restores_multi_commit_branch_with_original_hashes(
    tmp_path: Path,
) -> None:
    project = _project(tmp_path)
    _git(project, "switch", "-q", "-c", "param-exp/example")
    (project / "first.txt").write_text("first\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "first parameter point")
    first = _git(project, "rev-parse", "HEAD")
    (project / "second.txt").write_text("second\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "second parameter point")
    head = _git(project, "rev-parse", "HEAD")

    output = tmp_path / "snapshot.zip"
    result = build_snapshot(project, output, baseline_ref="main")
    root, manifest, names = _read_manifest(output)
    assert result["integration_disposition"] == "hold"
    assert manifest["schema"] == "se-exploration-snapshot-v2"
    assert manifest["contains_git_directory"] is False
    assert manifest["git_history_restorable"] is True
    assert manifest["history_shape"] == "linear"
    assert manifest["branch_commits"] == [first, head]
    assert f"{root}/EXPLORATION_HISTORY/history.bundle" in names
    assert f"{root}/EXPLORATION_HISTORY/cumulative.patch" in names
    assert len([name for name in names if "/EXPLORATION_HISTORY/format-patch/" in name]) == 2
    assert not any("/.git/" in name for name in names)

    restored = tmp_path / "restored"
    report = restore(output, restored)
    assert report["passed"] is True
    assert _git(restored, "branch", "--show-current") == "param-exp/example"
    assert _git(restored, "rev-parse", "HEAD") == head
    assert _git(restored, "rev-list", "--reverse", "main..HEAD").splitlines() == [first, head]
    assert (restored / "first.txt").read_text() == "first\n"
    assert (restored / "second.txt").read_text() == "second\n"

    # Reconstruct the linear commit series on a synthetic baseline, as happens
    # when only a release source archive and this snapshot are available.
    synthetic = tmp_path / "synthetic"
    synthetic.mkdir()
    for source in ("pyproject.toml", "src"):
        path = project / source
        if path.is_dir():
            import shutil
            shutil.copytree(path, synthetic / source)
        else:
            (synthetic / source).write_bytes(path.read_bytes())
    # Remove branch-only files copied from the current worktree and recreate the baseline tree.
    for branch_file in (synthetic / "first.txt", synthetic / "second.txt"):
        if branch_file.exists():
            branch_file.unlink()
    _git(synthetic, "init", "-q")
    _git(synthetic, "config", "user.name", "Test")
    _git(synthetic, "config", "user.email", "test@example.com")
    _git(synthetic, "add", "-A")
    _git(synthetic, "commit", "-q", "-m", "synthetic baseline")
    patch_dir = tmp_path / "patches"
    patch_dir.mkdir()
    with zipfile.ZipFile(output) as archive:
        patch_members = sorted(
            name for name in archive.namelist()
            if "/EXPLORATION_HISTORY/format-patch/" in name
        )
        for member in patch_members:
            (patch_dir / Path(member).name).write_bytes(archive.read(member))
    subprocess.run(
        ("git", "am", *[str(path) for path in sorted(patch_dir.glob("*.patch"))]),
        cwd=synthetic,
        check=True,
        capture_output=True,
    )
    assert (synthetic / "first.txt").read_text() == "first\n"
    assert (synthetic / "second.txt").read_text() == "second\n"
    assert _git(synthetic, "rev-list", "--count", "HEAD") == "3"

    # A release-source checkout has a synthetic main commit, but it can still
    # import original exploration objects and cherry-pick selected commits.
    promotion = tmp_path / "promotion"
    promotion.mkdir()
    (promotion / "pyproject.toml").write_bytes((project / "pyproject.toml").read_bytes())
    import shutil
    shutil.copytree(project / "src", promotion / "src")
    _git(promotion, "init", "-q")
    _git(promotion, "config", "user.name", "Test")
    _git(promotion, "config", "user.email", "test@example.com")
    _git(promotion, "add", "-A")
    _git(promotion, "commit", "-q", "-m", "synthetic release baseline")
    _git(promotion, "branch", "-M", "main")
    with zipfile.ZipFile(output) as archive:
        bundle_member = next(
            name for name in archive.namelist()
            if name.endswith("/EXPLORATION_HISTORY/history.bundle")
        )
        bundle = tmp_path / "history.bundle"
        bundle.write_bytes(archive.read(bundle_member))
    _git(
        promotion,
        "fetch",
        str(bundle),
        "refs/heads/param-exp/example:refs/remotes/exploration/example",
    )
    _git(promotion, "switch", "-q", "-c", "promote/example", "main")
    _git(promotion, "cherry-pick", "-n", first, head)
    _git(promotion, "commit", "-q", "-m", "promote accepted parameter work")
    assert (promotion / "first.txt").read_text() == "first\n"
    assert (promotion / "second.txt").read_text() == "second\n"


def test_exploration_snapshot_marks_merge_history_and_restores_it(tmp_path: Path) -> None:
    project = _project(tmp_path)
    _git(project, "switch", "-q", "-c", "param-exp/merge")
    (project / "branch.txt").write_text("branch\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "branch work")
    _git(project, "switch", "-q", "-c", "side", "main")
    (project / "side.txt").write_text("side\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "side work")
    _git(project, "switch", "-q", "param-exp/merge")
    _git(project, "merge", "--no-ff", "-q", "side", "-m", "merge side")
    head = _git(project, "rev-parse", "HEAD")

    output = tmp_path / "merge-snapshot.zip"
    build_snapshot(project, output, baseline_ref="main")
    _, manifest, names = _read_manifest(output)
    assert manifest["history_shape"] == "contains-merges-or-side-history"
    assert manifest["merge_commits"] == [head]
    assert manifest["merge_history_promotion_policy"] == "reimplement-or-clean-history"
    assert not any("/EXPLORATION_HISTORY/format-patch/" in name for name in names)

    restored = tmp_path / "merge-restored"
    restore(output, restored)
    assert _git(restored, "rev-parse", "HEAD") == head
    assert len(_git(restored, "show", "-s", "--format=%P", "HEAD").split()) == 2


def test_exploration_snapshot_rejects_dirty_or_detached_checkout(tmp_path: Path) -> None:
    project = _project(tmp_path)
    _git(project, "switch", "-q", "-c", "param-exp/dirty")
    (project / "dirty.txt").write_text("dirty\n")
    with pytest.raises(RuntimeError, match="clean worktree"):
        build_snapshot(project, tmp_path / "dirty.zip", baseline_ref="main")
    (project / "dirty.txt").unlink()
    _git(project, "checkout", "-q", "--detach")
    with pytest.raises(RuntimeError, match="named Git branch"):
        build_snapshot(project, tmp_path / "detached.zip", baseline_ref="main")
