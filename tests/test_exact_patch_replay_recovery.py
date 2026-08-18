from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import zipfile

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
