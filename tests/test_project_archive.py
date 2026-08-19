from __future__ import annotations

from pathlib import Path
import json
import zipfile

from scripts.package_project_archive import build_archive


def test_project_archive_preserves_iteration_history_and_machine_state_in_copy(tmp_path: Path) -> None:
    project = tmp_path / "project"
    iteration = project / "docs" / "迭代"
    iteration.mkdir(parents=True)
    (project / "pyproject.toml").write_text(
        '[project]\nname = "subject-evolution"\nversion = "0.100.0"\n',
        encoding="utf-8",
    )
    current = iteration / "v0.100_current.md"
    legacy_file = iteration / "v0.99_legacy.md"
    legacy_dir = iteration / "v0.26"
    legacy_root_dir = project / "docs" / "v0.26"
    current.write_text("current\n", encoding="utf-8")
    legacy_file.write_text("legacy\n", encoding="utf-8")
    legacy_dir.mkdir()
    (legacy_dir / "README.md").write_text("legacy iteration directory\n", encoding="utf-8")
    legacy_root_dir.mkdir()
    (legacy_root_dir / "README.md").write_text("legacy root directory\n", encoding="utf-8")
    state = project / "state"
    state.mkdir()
    (state / "governance_manifest.json").write_text('{"format_version": 1}\n', encoding="utf-8")
    (state / "experiment_registry.json").write_text('{"format_version": 1}\n', encoding="utf-8")

    output = tmp_path / "project.zip"
    report = build_archive(project, output)
    assert report["version"] == "0.100.0"
    assert current.is_file()
    assert legacy_file.is_file()
    assert (legacy_dir / "README.md").is_file()
    assert (legacy_root_dir / "README.md").is_file()
    assert report["pruned_iteration_docs"] == []
    assert report["retained_machine_state_files"] == [
        "state/experiment_registry.json",
        "state/governance_manifest.json",
    ]

    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        assert "se_v0100_project/docs/迭代/v0.100_current.md" in names
        assert "se_v0100_project/docs/迭代/v0.99_legacy.md" in names
        assert "se_v0100_project/docs/迭代/v0.26/README.md" in names
        # Retired root-level version snapshots remain archive-pruned; this is
        # separate from active/frozen docs/迭代 source preservation.
        assert not any("/docs/v0.26/" in name for name in names)
        assert "se_v0100_project/state/governance_manifest.json" in names
        assert "se_v0100_project/state/experiment_registry.json" in names
        assert not any("/__pycache__/" in name for name in names)
        assert not any(name.endswith(".pyc") for name in names)
        assert not any(name.endswith("/.se-workspace.toml") for name in names)
        handoff_name = next(name for name in names if name.endswith("/PROJECT_ARCHIVE_HANDOFF.json"))
        handoff = json.loads(archive.read(handoff_name))
        assert handoff["artifact_role"] == "mainline-source-snapshot"
        assert handoff["contains_git_directory"] is False
        assert handoff["git_history_included"] is False
        assert handoff["supports_branch_continuation"] is False
        assert handoff["supports_build_test_and_patch_application"] is True
        assert handoff["machine_state_included"] is True
        assert handoff["iteration_docs_pruned_by_version"] is False
