from __future__ import annotations

import json
from pathlib import Path
import subprocess
import zipfile

from scripts.package_disaster_recovery_archive import _version_archive_slug, build_archive


def _run(cwd: Path, *args: str) -> str:
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=True)
    return result.stdout.strip()


def _git(cwd: Path, *args: str) -> str:
    return _run(cwd, "git", *args)


def test_full_git_disaster_archive_restores_exact_checkout_refs_and_reflogs(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    _git(project, "init", "-b", "main")
    _git(project, "config", "user.name", "Archive Test")
    _git(project, "config", "user.email", "archive@example.invalid")
    (project / "pyproject.toml").write_text('[project]\nname="demo"\nversion="0.195.0"\n')
    (project / "tracked.txt").write_text("one\n")
    _git(project, "add", ".")
    _git(project, "commit", "-m", "base")
    _git(project, "switch", "-c", "audit/example")
    (project / "tracked.txt").write_text("two\n")
    _git(project, "commit", "-am", "audit")
    audit_head = _git(project, "rev-parse", "HEAD")
    _git(project, "switch", "main")
    main_head = _git(project, "rev-parse", "HEAD")

    output = tmp_path / "full.zip"
    report = build_archive(project, output)
    assert report["head"] == main_head
    assert report["branch"] == "main"
    assert report["validation"]["status_clean"] is True
    assert report["validation"]["fsck_full_no_dangling"] is True

    with zipfile.ZipFile(output) as archive:
        names = set(archive.namelist())
        root = report["archive_root"]
        assert f"{root}/.git/HEAD" in names
        assert f"{root}/.git/logs/HEAD" in names
        assert f"{root}/tracked.txt" in names
        handoff_name = f"{root}__DISASTER_RECOVERY_HANDOFF.json"
        handoff = json.loads(archive.read(handoff_name))
        assert handoff["contains_git_directory"] is True
        assert handoff["restores_original_commit_hashes"] is True
        assert handoff["head"] == main_head

    extracted = tmp_path / "extracted"
    extracted.mkdir()
    # The test fixture contains no tracked executable/symlink, so Python extraction is
    # sufficient here; production ZIP mode metadata is preserved for normal unzip tools.
    with zipfile.ZipFile(output) as archive:
        archive.extractall(extracted)
    recovered = extracted / report["archive_root"]
    assert _git(recovered, "rev-parse", "HEAD") == main_head
    assert _git(recovered, "rev-parse", "audit/example") == audit_head
    assert _git(recovered, "status", "--porcelain", "--untracked-files=all") == ""
    _git(recovered, "fsck", "--full", "--no-dangling")
    assert "audit/example" in _git(recovered, "reflog", "list")


def test_disaster_archive_version_slug_does_not_duplicate_zero_patch() -> None:
    assert _version_archive_slug("0.197.0") == "0197"
    assert _version_archive_slug("0.197.1") == "0197p1"
    assert _version_archive_slug("1.2.0") == "12"


def test_full_git_archive_uses_canonical_release_root(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    _git(project, "init", "-b", "main")
    _git(project, "config", "user.name", "Archive Test")
    _git(project, "config", "user.email", "archive@example.invalid")
    (project / "pyproject.toml").write_text('[project]\nname="demo"\nversion="0.197.0"\n')
    (project / "tracked.txt").write_text("one\n")
    _git(project, "add", ".")
    _git(project, "commit", "-m", "base")
    report = build_archive(project, tmp_path / "full.zip")
    assert report["archive_root"] == "SubjectEvolution_v0197_full_git"
