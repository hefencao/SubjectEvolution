from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

_HELPER_PATH = Path(__file__).with_name("test_exact_patch_replay.py")
_SPEC = importlib.util.spec_from_file_location("se_exact_patch_replay_test_helpers", _HELPER_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_HELPER = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_HELPER)
run = _HELPER.run
git = _HELPER.git
write_commit = _HELPER.write_commit
make_source = _HELPER.make_source
extract = _HELPER.extract
receiver_from_source = _HELPER.receiver_from_source
package_exact_patch_replay = _HELPER.package_exact_patch_replay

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
