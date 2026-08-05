import json
from pathlib import Path
import subprocess
import zipfile

from scripts.package_exploration_snapshot import build_snapshot


def _git(project: Path, *args: str) -> None:
    subprocess.run(("git", *args), cwd=project, check=True, capture_output=True)


def test_exploration_snapshot_embeds_branch_identity_without_release_contract(
    tmp_path: Path,
) -> None:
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
    _git(project, "switch", "-q", "-c", "param-exp/example")
    (project / "example.txt").write_text("branch-only\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "parameter point")

    output = tmp_path / "snapshot.zip"
    result = build_snapshot(project, output, baseline_ref="main")
    assert result["integration_disposition"] == "hold"
    assert result["mainline_release"] is False
    assert result["project_version"] == "1.2.3"
    with zipfile.ZipFile(output) as archive:
        manifest_name = next(
            name for name in archive.namelist() if name.endswith("/EXPLORATION_HANDOFF.json")
        )
        manifest = json.loads(archive.read(manifest_name))
    assert manifest["branch"] == "param-exp/example"
    assert manifest["baseline_ref"] == "main"
    assert manifest["version_bump_required"] is False
