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
