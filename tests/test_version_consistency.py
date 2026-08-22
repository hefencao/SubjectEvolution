from pathlib import Path
import subprocess

import pytest

from scripts.check_version_consistency import check

ROOT = Path(__file__).resolve().parents[1]


def test_version_sources_agree_without_inspecting_local_iteration_history() -> None:
    report = check(ROOT)
    assert report["passed"]
    assert report["version"] == "0.223.0"
    assert report["package_version"] == "0.223.0"
    assert report["status_version"] == "0.223.0"
    assert report["iteration_docs_checked"] is False


def test_status_version_accepts_chinese_and_legacy_english_labels(tmp_path: Path) -> None:
    from scripts.check_version_consistency import status_version

    chinese = tmp_path / "status-cn.md"
    chinese.write_text("版本：**1.2.3**\n", encoding="utf-8")
    assert status_version(chinese) == "1.2.3"

    english = tmp_path / "status-en.md"
    english.write_text("Version: **1.2.3**\n", encoding="utf-8")
    assert status_version(english) == "1.2.3"


def _git(project: Path, *args: str) -> None:
    subprocess.run(("git", *args), cwd=project, check=True, capture_output=True, text=True)


def _write_version_sources(project: Path, version: str) -> None:
    (project / "pyproject.toml").write_text(
        f'[project]\nname = "subject-evolution"\nversion = "{version}"\n', encoding="utf-8"
    )
    package = project / "src/se/__init__.py"
    package.parent.mkdir(parents=True, exist_ok=True)
    package.write_text(f'__version__ = "{version}"\n', encoding="utf-8")
    status = project / "docs/PROJECT_STATUS.md"
    status.parent.mkdir(parents=True, exist_ok=True)
    status.write_text(f"版本：**{version}**\n", encoding="utf-8")


def test_engineering_change_requires_one_version_advance_per_promotion_unit(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    _git(project, "init")
    _git(project, "config", "user.email", "test@example.invalid")
    _git(project, "config", "user.name", "Test")
    _write_version_sources(project, "0.193.0")
    script = project / "scripts/tool.py"
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text("VALUE = 1\n", encoding="utf-8")
    _git(project, "add", ".")
    _git(project, "commit", "-m", "baseline")
    baseline = subprocess.run(
        ("git", "rev-parse", "HEAD"), cwd=project, check=True, capture_output=True, text=True
    ).stdout.strip()

    script.write_text("VALUE = 2\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="engineering version did not advance"):
        check(project, baseline_ref=baseline)

    _write_version_sources(project, "0.194.0")
    report = check(project, baseline_ref=baseline)
    assert report["engineering_changed_paths"] == ["scripts/tool.py", "src/se/__init__.py"]
    assert report["baseline_version"] == "0.193.0"
    assert report["engineering_version_advanced"] is True
