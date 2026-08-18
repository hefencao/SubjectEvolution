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
make_source = _HELPER.make_source
extract = _HELPER.extract
package_exact_patch_replay = _HELPER.package_exact_patch_replay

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
