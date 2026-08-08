from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

import pytest

from se.exact_patch_replay import SCHEMA as REPLAY_SCHEMA, package_exact_patch_replay
from se.patch_replay import discover_patch_replay_plan, replay_patch_chain
from se.workspace import configure_patch_dir


def _run(cwd: Path, *args: str, check: bool = True, env=None):
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=False, env=env)
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    return result


def _git(cwd: Path, *args: str) -> str:
    return _run(cwd, "git", *args).stdout.strip()


def _init_repo(tmp_path: Path) -> tuple[Path, str]:
    repo = tmp_path / "repo"
    (repo / "studies").mkdir(parents=True)
    (repo / "pyproject.toml").write_text('[project]\nname="x"\nversion="0"\n', encoding="utf-8")
    _run(repo, "git", "init", "-q")
    _run(repo, "git", "config", "user.name", "Test")
    _run(repo, "git", "config", "user.email", "test@example.com")
    _run(repo, "git", "add", "-A")
    _run(repo, "git", "commit", "-q", "-m", "baseline")
    _run(repo, "git", "branch", "-M", "main")
    return repo, _git(repo, "rev-parse", "HEAD")


def _canonical(value: object) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _fake_archive(path: Path, baseline: str, promotion: str, *, tag: str = "a", patch_bytes: bytes = b"patch\n") -> None:
    exploration = hashlib.sha1((tag + "-exploration").encode()).hexdigest()
    patch_name = f"patches/exploration/0001-{tag}.patch"
    promotion_patch = f"patches/promotion/0001-{tag}.patch"
    patch_sha = hashlib.sha256(patch_bytes).hexdigest()
    contract = {
        "direct_update_ref_restore_forbidden": True,
        "failed_replay_branch_deletion_forbidden": True,
        "branch_deletion_policy": "only-single-commit-and-already-ancestor-of-main; replay performs no automatic deletion",
    }
    manifest = {
        "schema": REPLAY_SCHEMA,
        "baseline": {"ref": baseline, "commit": baseline, "tree": "0" * 40},
        "exploration": {
            "branch": f"main-exp/{tag}", "head": exploration, "tree": "1" * 40,
            "commits": [{"commit": exploration, "parent": baseline, "tree": "1" * 40, "patch": patch_name, "patch_sha256": patch_sha}],
        },
        "promotion": {
            "branch": f"promote/{tag}", "head": promotion, "tree": "2" * 40,
            "commits": [{"commit": promotion, "parent": baseline, "tree": "2" * 40, "patch": promotion_patch, "patch_sha256": patch_sha}],
        },
        "main_integration": {"branch": "main", "mode": "fast-forward", "promotion_head": promotion, "automatic": True},
        "historical_hold_branches": [],
        "replay_contract": contract,
    }
    manifest["manifest_sha256"] = _canonical(manifest)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("REPLAY_MANIFEST.json", json.dumps(manifest))
        z.writestr(patch_name, patch_bytes)
        z.writestr(promotion_patch, patch_bytes)
        z.writestr("replay.py", "print('fake')\n")


def _configure(repo: Path, patch_dir: Path) -> None:
    configure_patch_dir(repo, patch_dir)


def test_discovers_single_and_unique_multi_archive_chain(tmp_path: Path) -> None:
    repo, baseline = _init_repo(tmp_path)
    patches = tmp_path / "patches"
    _configure(repo, patches)
    first = "1" * 40
    second = "2" * 40
    _fake_archive(patches / "SubjectEvolution_a_to_b_exact_patch_replay_v1.zip", baseline, first, tag="one")
    _fake_archive(patches / "SubjectEvolution_b_to_c_exact_patch_replay_v1.zip", first, second, tag="two")
    plan = discover_patch_replay_plan(repo)
    assert [x["promotion_head"] for x in plan["steps"]] == [first, second]
    assert plan["planned_final_head"] == second


def test_same_content_numbered_duplicate_prefers_canonical(tmp_path: Path) -> None:
    repo, baseline = _init_repo(tmp_path)
    patches = tmp_path / "patches"
    _configure(repo, patches)
    canonical = patches / "SubjectEvolution_a_to_b_exact_patch_replay_v1.zip"
    duplicate = patches / "SubjectEvolution_a_to_b_exact_patch_replay_v1(1).zip"
    _fake_archive(canonical, baseline, "1" * 40)
    shutil.copy2(canonical, duplicate)
    plan = discover_patch_replay_plan(repo)
    assert len(plan["steps"]) == 1
    assert Path(plan["steps"][0]["archive"]).name == canonical.name
    assert len(plan["duplicates"]) == 1


def test_different_content_numbered_duplicate_is_authority_ambiguity(tmp_path: Path) -> None:
    repo, baseline = _init_repo(tmp_path)
    patches = tmp_path / "patches"
    _configure(repo, patches)
    _fake_archive(patches / "SubjectEvolution_a_to_b_exact_patch_replay_v1.zip", baseline, "1" * 40, tag="one")
    _fake_archive(patches / "SubjectEvolution_a_to_b_exact_patch_replay_v1(1).zip", baseline, "1" * 40, tag="two")
    with pytest.raises(ValueError, match="authority ambiguity"):
        discover_patch_replay_plan(repo)


def test_fork_ambiguity_hard_stops(tmp_path: Path) -> None:
    repo, baseline = _init_repo(tmp_path)
    patches = tmp_path / "patches"
    _configure(repo, patches)
    _fake_archive(patches / "SubjectEvolution_a_to_b_patch.zip", baseline, "1" * 40, tag="one")
    _fake_archive(patches / "SubjectEvolution_a_to_c_patch.zip", baseline, "2" * 40, tag="two")
    with pytest.raises(ValueError, match="fork ambiguity"):
        discover_patch_replay_plan(repo)


def test_corrupt_archive_patch_checksum_wrong_baseline_and_dirty_tree_stop(tmp_path: Path) -> None:
    repo, baseline = _init_repo(tmp_path)
    patches = tmp_path / "patches"
    _configure(repo, patches)
    corrupt = patches / "SubjectEvolution_corrupt_patch.zip"
    corrupt.parent.mkdir(parents=True, exist_ok=True)
    corrupt.write_bytes(b"not zip")
    with pytest.raises(ValueError, match="invalid or corrupted"):
        discover_patch_replay_plan(repo)
    corrupt.unlink()

    _fake_archive(patches / "SubjectEvolution_wrong_patch.zip", "a" * 40, "b" * 40)
    with pytest.raises(ValueError, match="no compatible replay chain"):
        discover_patch_replay_plan(repo)
    (patches / "SubjectEvolution_wrong_patch.zip").unlink()

    _fake_archive(patches / "SubjectEvolution_ok_patch.zip", baseline, "1" * 40)
    (repo / "dirty.txt").write_text("dirty\n")
    with pytest.raises(ValueError, match="clean worktree"):
        discover_patch_replay_plan(repo)



def _rewrite_zip_entry(path: Path, entry: str, replacement: bytes) -> None:
    with zipfile.ZipFile(path, "r") as source:
        items = [(info.filename, source.read(info.filename)) for info in source.infolist()]
    with zipfile.ZipFile(path, "w") as target:
        for name, data in items:
            target.writestr(name, replacement if name == entry else data)


def test_malformed_manifest_and_patch_checksum_hard_stop(tmp_path: Path) -> None:
    repo, baseline = _init_repo(tmp_path)
    patches = tmp_path / "patches"
    _configure(repo, patches)
    malformed = patches / "SubjectEvolution_bad_manifest_patch.zip"
    _fake_archive(malformed, baseline, "1" * 40, tag="manifest")
    _rewrite_zip_entry(malformed, "REPLAY_MANIFEST.json", b"{not-json")
    with pytest.raises(ValueError, match="invalid or corrupted"):
        discover_patch_replay_plan(repo)
    malformed.unlink()

    bad_patch = patches / "SubjectEvolution_bad_payload_patch.zip"
    _fake_archive(bad_patch, baseline, "1" * 40, tag="payload")
    with zipfile.ZipFile(bad_patch, "r") as archive:
        manifest = json.loads(archive.read("REPLAY_MANIFEST.json"))
        patch_name = manifest["exploration"]["commits"][0]["patch"]
    _rewrite_zip_entry(bad_patch, patch_name, b"tampered patch\n")
    with pytest.raises(ValueError, match="patch checksum mismatch"):
        discover_patch_replay_plan(repo)

def _commit(repo: Path, branch: str, base: str, filename: str, message: str, date: str) -> str:
    _run(repo, "git", "switch", "-q", "-C", branch, base)
    (repo / filename).write_text(message + "\n", encoding="utf-8")
    _run(repo, "git", "add", filename)
    env = {
        **__import__("os").environ,
        "GIT_AUTHOR_DATE": date,
        "GIT_COMMITTER_DATE": date,
    }
    _run(repo, "git", "commit", "-q", "-m", message, env=env)
    return _git(repo, "rev-parse", "HEAD")


def test_auto_replay_runs_embedded_replay_and_then_reports_already_applied(tmp_path: Path) -> None:
    source, baseline = _init_repo(tmp_path / "source")
    exploration = _commit(source, "main-exp/demo", baseline, "exp.txt", "[MAIN-EXP] demo", "2026-08-08T01:00:00+00:00")
    promotion = _commit(source, "promote/demo", baseline, "prom.txt", "[MAIN-EXP] promote demo", "2026-08-08T01:01:00+00:00")
    # Promotion must represent the same final tree for an accepted replay package.
    _run(source, "git", "switch", "-q", "main-exp/demo")
    exp_tree = _git(source, "rev-parse", "HEAD^{tree}")
    _run(source, "git", "switch", "-q", "promote/demo")
    # Rebuild promotion content to match exploration, keeping a distinct commit identity.
    (source / "prom.txt").unlink()
    (source / "exp.txt").write_text("[MAIN-EXP] demo\n", encoding="utf-8")
    _run(source, "git", "add", "-A")
    env = {**__import__("os").environ, "GIT_AUTHOR_DATE": "2026-08-08T01:02:00+00:00", "GIT_COMMITTER_DATE": "2026-08-08T01:02:00+00:00"}
    _run(source, "git", "commit", "-q", "--amend", "-m", "[MAIN-EXP] promote demo", env=env)
    promotion = _git(source, "rev-parse", "HEAD")
    assert _git(source, "rev-parse", "HEAD^{tree}") == exp_tree
    _run(source, "git", "switch", "-q", "main")

    package_dir = tmp_path / "patches"
    package = package_dir / "SubjectEvolution_demo_exact_patch_replay_v1.zip"
    package_exact_patch_replay(
        source, package,
        baseline_ref=baseline,
        exploration_ref=exploration,
        exploration_branch="main-exp/demo",
        promotion_ref=promotion,
        promotion_branch="promote/demo",
    )
    receiver = tmp_path / "receiver"
    _run(tmp_path, "git", "clone", "-q", str(source), str(receiver))
    _run(receiver, "git", "switch", "-q", "main")
    _run(receiver, "git", "reset", "--hard", baseline)
    _configure(receiver, package_dir)
    payload = replay_patch_chain(receiver)
    assert payload["passed"] is True
    assert _git(receiver, "rev-parse", "main") == promotion
    assert "am:" in _run(receiver, "git", "reflog", "show", "--format=%gs", "main-exp/demo").stdout
    assert "Fast-forward" in _run(receiver, "git", "reflog", "show", "-1", "--format=%gs", "main").stdout

    plan = discover_patch_replay_plan(receiver)
    assert plan["steps"] == []
    assert plan["already_applied"][0]["promotion_head"] == promotion
