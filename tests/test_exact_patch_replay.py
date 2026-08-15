from __future__ import annotations

import json
from pathlib import Path
import subprocess
import zipfile

import pytest

from se.exact_patch_replay import package_exact_patch_replay


def run(cwd: Path, *args: str, env=None, check: bool = True):
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, env=env, check=False)
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    return result


def git(cwd: Path, *args: str) -> str:
    return run(cwd, "git", *args).stdout.strip()


def write_commit(repo: Path, name: str, content: str, message: str, date: str) -> str:
    (repo / name).write_text(content, encoding="utf-8")
    run(repo, "git", "add", name)
    env = {
        **__import__("os").environ,
        "GIT_AUTHOR_NAME": "Replay Author",
        "GIT_AUTHOR_EMAIL": "replay@example.test",
        "GIT_AUTHOR_DATE": date,
        "GIT_COMMITTER_NAME": "Replay Committer",
        "GIT_COMMITTER_EMAIL": "replay-committer@example.test",
        "GIT_COMMITTER_DATE": date,
    }
    run(repo, "git", "-c", "commit.gpgSign=false", "commit", "-m", message, env=env)
    return git(repo, "rev-parse", "HEAD")


def make_source(tmp_path: Path):
    repo = tmp_path / "source"
    repo.mkdir()
    run(repo, "git", "init", "-b", "main")
    run(repo, "git", "config", "user.name", "Local User")
    run(repo, "git", "config", "user.email", "local@example.test")
    baseline = write_commit(repo, "base.txt", "base\n", "[BASE] baseline", "2026-08-07T10:00:00+00:00")

    run(repo, "git", "switch", "-c", "main-exp/demo")
    exp1 = write_commit(repo, "design.txt", "design\n", "[MAIN-EXP] demo: preregister design", "2026-08-07T10:01:00+00:00")
    exp2 = write_commit(repo, "result.txt", "result\n", "[MAIN-EXP] demo: freeze result", "2026-08-07T10:02:00+00:00")

    run(repo, "git", "switch", "main")
    run(repo, "git", "switch", "-c", "promote/demo", baseline)
    pro1 = write_commit(repo, "design.txt", "design\n", "[MAIN-EXP] demo: preregister design", "2026-08-07T10:03:00+00:00")
    pro2 = write_commit(repo, "result.txt", "result\n", "[MAIN-EXP] demo: freeze result", "2026-08-07T10:04:00+00:00")
    run(repo, "git", "switch", "main")
    return repo, baseline, (exp1, exp2), (pro1, pro2)


def extract(package: Path, destination: Path) -> Path:
    with zipfile.ZipFile(package) as z:
        z.extractall(destination)
    return destination


def receiver_from_source(source: Path, tmp_path: Path, baseline: str) -> Path:
    receiver = tmp_path / "receiver"
    run(tmp_path, "git", "clone", "-q", str(source), str(receiver))
    run(receiver, "git", "config", "user.name", "Different Local User")
    run(receiver, "git", "config", "user.email", "different@example.test")
    run(receiver, "git", "switch", "main")
    run(receiver, "git", "reset", "--hard", baseline)
    for branch in git(receiver, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines():
        if branch != "main":
            run(receiver, "git", "branch", "-D", branch)
    return receiver


def test_exact_patch_replay_recreates_exact_commits_normal_reflogs_and_main_ff(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    report = package_exact_patch_replay(
        source,
        package,
        baseline_ref=baseline,
        exploration_ref=exploration[-1],
        exploration_branch="main-exp/demo",
        promotion_ref=promotion[-1],
        promotion_branch="promote/demo",
        historical_hold_branches=[("main-exp/demo-design-hold", exploration[0])],
    )
    assert report["promotion"] == promotion[-1]
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)

    dry = run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver), "--dry-run")
    assert json.loads(dry.stdout)["passed"] is True
    replay = run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver))
    payload = json.loads(replay.stdout)
    assert payload["passed"] is True
    assert git(receiver, "rev-parse", "main-exp/demo") == exploration[-1]
    assert git(receiver, "rev-parse", "promote/demo") == promotion[-1]
    assert git(receiver, "rev-parse", "main") == promotion[-1]
    assert git(receiver, "rev-parse", "main-exp/demo-design-hold") == exploration[0]
    assert git(receiver, "rev-list", "--reverse", f"{baseline}..main-exp/demo").splitlines() == list(exploration)
    assert git(receiver, "rev-list", "--reverse", f"{baseline}..promote/demo").splitlines() == list(promotion)
    exp_reflog = run(receiver, "git", "reflog", "show", "--format=%H%x09%gs", "main-exp/demo").stdout
    prom_reflog = run(receiver, "git", "reflog", "show", "--format=%H%x09%gs", "promote/demo").stdout
    assert all(commit in exp_reflog for commit in exploration)
    assert all(commit in prom_reflog for commit in promotion)
    assert "branch: Created from" in exp_reflog
    assert "am: [MAIN-EXP] demo: preregister design" in exp_reflog
    main_reflog = run(receiver, "git", "reflog", "show", "-1", "--format=%H%x09%gs", "main").stdout
    assert promotion[-1] in main_reflog
    assert "merge promote/demo: Fast-forward" in main_reflog


def test_replay_canonicalizes_tracked_text_with_autocrlf_enabled(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    run(source, "git", "switch", "main-exp/demo")
    exp3 = write_commit(
        source, ".gitattributes", ".gitattributes text eol=lf\n*.txt text eol=lf\n",
        "[ENGINEERING] demo: freeze text EOL", "2026-08-07T10:05:00+00:00",
    )
    run(source, "git", "switch", "promote/demo")
    pro3 = write_commit(
        source, ".gitattributes", ".gitattributes text eol=lf\n*.txt text eol=lf\n",
        "[ENGINEERING] demo: freeze text EOL", "2026-08-07T10:06:00+00:00",
    )
    assert git(source, "rev-parse", f"{exp3}^{{tree}}") == git(source, "rev-parse", f"{pro3}^{{tree}}")
    run(source, "git", "switch", "main")
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(
        source, package,
        baseline_ref=baseline,
        exploration_ref=exp3, exploration_branch="main-exp/demo",
        promotion_ref=pro3, promotion_branch="promote/demo",
    )
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)
    run(receiver, "git", "config", "core.autocrlf", "true")

    payload = json.loads(run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver)).stdout)
    assert payload["passed"] is True
    for name in ("design.txt", "result.txt"):
        data = (receiver / name).read_bytes()
        assert b"\r\n" not in data
        assert data.endswith(b"\n")
    eol = git(receiver, "ls-files", "--eol", "result.txt")
    assert "w/lf" in eol


def test_replay_refreshes_stale_autocrlf_index_stat_without_changing_content(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(
        source, package,
        baseline_ref=baseline,
        exploration_ref=exploration[-1], exploration_branch="main-exp/demo",
        promotion_ref=promotion[-1], promotion_branch="promote/demo",
    )
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)
    run(receiver, "git", "config", "core.autocrlf", "true")

    # Simulate a disaster archive whose index stat cache came from a CRLF
    # checkout while its archived worktree bytes are canonical LF.  The file
    # hashes to the baseline blob but status may still report a stat-only M.
    run(receiver, "git", "checkout-index", "-a", "-f")
    (receiver / "base.txt").write_bytes(b"base\n")
    assert git(receiver, "hash-object", "--path=base.txt", "base.txt") == git(receiver, "rev-parse", "HEAD:base.txt")

    payload = json.loads(run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver)).stdout)
    assert payload["passed"] is True
    assert git(receiver, "rev-parse", "main") == promotion[-1]
    assert run(receiver, "git", "diff", "--cached", "--quiet", check=False).returncode == 0
    assert run(receiver, "git", "status", "--porcelain", "--untracked-files=all").stdout.strip() == ""


def test_replay_refuses_dirty_worktree_without_creating_branches(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(source, package, baseline_ref=baseline, exploration_ref=exploration[-1], exploration_branch="main-exp/demo", promotion_ref=promotion[-1], promotion_branch="promote/demo")
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)
    (receiver / "dirty.txt").write_text("dirty\n")
    result = run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver), check=False)
    assert result.returncode != 0
    assert "worktree is not clean" in result.stderr
    assert run(receiver, "git", "show-ref", "--verify", "--quiet", "refs/heads/main-exp/demo", check=False).returncode != 0
    assert git(receiver, "rev-parse", "main") == baseline


def test_replay_refuses_wrong_main_and_branch_conflict(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(source, package, baseline_ref=baseline, exploration_ref=exploration[-1], exploration_branch="main-exp/demo", promotion_ref=promotion[-1], promotion_branch="promote/demo")
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)
    wrong = write_commit(receiver, "wrong.txt", "wrong\n", "[TEST] wrong main", "2026-08-07T10:20:00+00:00")
    result = run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver), check=False)
    assert result.returncode != 0
    assert "main baseline mismatch" in result.stderr
    assert git(receiver, "rev-parse", "main") == wrong

    run(receiver, "git", "reset", "--hard", baseline)
    run(receiver, "git", "switch", "-c", "main-exp/demo", baseline)
    divergent = write_commit(receiver, "divergent.txt", "divergent\n", "[TEST] divergent exploration", "2026-08-07T10:21:00+00:00")
    run(receiver, "git", "switch", "main")
    result = run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver), check=False)
    assert result.returncode != 0
    assert "branch conflict" in result.stderr
    assert git(receiver, "rev-parse", "main-exp/demo") == divergent
    assert git(receiver, "rev-parse", "main") == baseline


def test_pack_refuses_merge_history(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    run(source, "git", "switch", "main-exp/demo")
    run(source, "git", "switch", "-c", "side", exploration[0])
    side = write_commit(source, "side.txt", "side\n", "[TEST] side", "2026-08-07T10:30:00+00:00")
    run(source, "git", "switch", "main-exp/demo")
    run(source, "git", "merge", "--no-ff", "side", "-m", "[TEST] merge side")
    merge_head = git(source, "rev-parse", "HEAD")
    run(source, "git", "switch", "main")
    with pytest.raises(ValueError, match="requires linear history"):
        package_exact_patch_replay(source, tmp_path / "merge.zip", baseline_ref=baseline, exploration_ref=merge_head, exploration_branch="main-exp/demo", promotion_ref=promotion[-1], promotion_branch="promote/demo")

def test_ref_only_exact_branch_is_preserved_by_rename_then_normally_replayed(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(
        source, package,
        baseline_ref=baseline,
        exploration_ref=exploration[-1], exploration_branch="main-exp/demo",
        promotion_ref=promotion[-1], promotion_branch="promote/demo",
    )
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)
    # Simulate the old update-ref/bundle-style state: exact branch head but no
    # per-commit `git am` reflog entries on that branch.
    run(receiver, "git", "branch", "main-exp/demo", exploration[-1])
    before = run(receiver, "git", "reflog", "show", "--format=%H%x09%gs", "main-exp/demo").stdout
    assert "am:" not in before

    payload = json.loads(run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver)).stdout)
    assert payload["passed"] is True
    archived = f"main-exp/demo.legacy-ref-only-{exploration[-1][:12]}"
    assert git(receiver, "rev-parse", archived) == exploration[-1]
    assert git(receiver, "rev-parse", "main-exp/demo") == exploration[-1]
    replay_log = run(receiver, "git", "reflog", "show", "--format=%H%x09%gs", "main-exp/demo").stdout
    assert all(commit in replay_log for commit in exploration)
    assert replay_log.count("am:") >= len(exploration)


def test_failure_preserves_multi_commit_replay_branch_and_main(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(
        source, package,
        baseline_ref=baseline,
        exploration_ref=exploration[-1], exploration_branch="main-exp/demo",
        promotion_ref=promotion[-1], promotion_branch="promote/demo",
    )
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)
    # Pre-create only the promotion branch as a conflicting divergent branch.
    run(receiver, "git", "switch", "-c", "promote/demo", baseline)
    divergent = write_commit(receiver, "conflict.txt", "conflict\\n", "[TEST] promotion conflict", "2026-08-07T10:22:00+00:00")
    run(receiver, "git", "switch", "main")

    result = run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver), check=False)
    assert result.returncode != 0
    assert "branch conflict" in result.stderr
    # Exploration was fully replayed before the promotion conflict and must be
    # preserved rather than deleted by rollback cleanup.
    assert git(receiver, "rev-list", "--reverse", f"{baseline}..main-exp/demo").splitlines() == list(exploration)
    assert git(receiver, "rev-parse", "promote/demo") == divergent
    assert git(receiver, "rev-parse", "main") == baseline
    exp_reflog = run(receiver, "git", "reflog", "show", "--format=%H%x09%gs", "main-exp/demo").stdout
    assert all(commit in exp_reflog for commit in exploration)


def test_exact_prefix_is_resumed_without_branch_deletion(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(
        source, package,
        baseline_ref=baseline,
        exploration_ref=exploration[-1], exploration_branch="main-exp/demo",
        promotion_ref=promotion[-1], promotion_branch="promote/demo",
    )
    root = extract(package, tmp_path / "package")
    receiver = receiver_from_source(source, tmp_path, baseline)
    manifest = json.loads((root / "REPLAY_MANIFEST.json").read_text())
    first = manifest["exploration"]["commits"][0]
    run(receiver, "git", "switch", "-c", "main-exp/demo", baseline)
    env = {
        **__import__("os").environ,
        "GIT_COMMITTER_NAME": first["committer_name"],
        "GIT_COMMITTER_EMAIL": first["committer_email"],
        "GIT_COMMITTER_DATE": first["committer_date"],
    }
    run(receiver, "git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgSign=false", "am", "-k", "--3way", str(root / first["patch"]), env=env)
    assert git(receiver, "rev-parse", "HEAD") == exploration[0]
    run(receiver, "git", "switch", "main")

    payload = json.loads(run(receiver, "python3", str(root / "replay.py"), "--project", str(receiver)).stdout)
    actions = {item["branch"]: item for item in payload["actions"]}
    assert actions["main-exp/demo"]["action"] == "resumed"
    assert git(receiver, "rev-list", "--reverse", f"{baseline}..main-exp/demo").splitlines() == list(exploration)
    assert git(receiver, "rev-parse", "main") == promotion[-1]


def test_embedded_replay_never_deletes_branches(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(
        source, package,
        baseline_ref=baseline,
        exploration_ref=exploration[-1], exploration_branch="main-exp/demo",
        promotion_ref=promotion[-1], promotion_branch="promote/demo",
    )
    root = extract(package, tmp_path / "package")
    script = (root / "replay.py").read_text()
    assert '"branch","-D"' not in script
    assert '"branch", "-D"' not in script
    manifest = json.loads((root / "REPLAY_MANIFEST.json").read_text())
    assert manifest["replay_contract"]["failed_replay_branch_deletion_forbidden"] is True
    assert manifest["replay_contract"]["canonical_tracked_text_worktree_after_replay"] is True
    assert "only-single-commit-and-already-ancestor-of-main" in manifest["replay_contract"]["branch_deletion_policy"]



def test_packaged_replay_disables_git_auto_gc_to_preserve_disaster_reflog_objects(tmp_path: Path) -> None:
    source, baseline, exploration, promotion = make_source(tmp_path)
    package = tmp_path / "handoff.zip"
    package_exact_patch_replay(
        source,
        package,
        baseline_ref=baseline,
        exploration_ref=exploration[-1],
        exploration_branch="main-exp/demo",
        promotion_ref=promotion[-1],
        promotion_branch="promote/demo",
    )
    with zipfile.ZipFile(package) as archive:
        replay = archive.read("replay.py").decode("utf-8")
        manifest = json.loads(archive.read("REPLAY_MANIFEST.json"))
    assert 'args = ("git", "-c", "gc.auto=0", *args[1:])' in replay
    assert manifest["replay_contract"]["git_auto_gc_disabled_during_replay"] is True
