"""Exact linear Git history handoff via format-patch + guarded replay.

This module intentionally favors normal Git operations over direct ref import.
A replay package contains one exact format-patch per commit plus the original
committer metadata.  The embedded replay script creates local branches with
``git switch -c``, recreates each commit with ``git am -k``, verifies the exact
commit SHA/tree after every step, and integrates the promotion branch with
``git merge --ff-only``.  As a consequence the receiving repository gets
ordinary branch/main reflogs rather than synthetic ref-only audit entries.

The v1 contract is deliberately limited to linear histories.  Merge topology is
not reconstructed by patches; histories containing merge commits must be
linearized for promotion or kept as an archival Git bundle.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile

SCHEMA = "se-exact-patch-replay-v1"
REPORT_SCHEMA = "se-exact-patch-replay-pack-report-v1"
_FIXED_ZIP_TIME = (2020, 1, 1, 0, 0, 0)


def _run(cwd: Path, *args: str, check: bool = True, env: dict[str, str] | None = None):
    import os
    merged = os.environ.copy()
    if env:
        merged.update(env)
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=False, env=merged)
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "command failed: " + " ".join(args))
    return result


def _git(project: Path, *args: str) -> str:
    return _run(project, "git", *args).stdout.strip()


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _canonical_sha256(value: object) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _assert_clean(project: Path) -> None:
    dirty = [
        line for line in _git(project, "status", "--porcelain", "--untracked-files=all").splitlines()
        if not line.endswith(" .se-workspace.toml") and not line.endswith("/.se-workspace.toml")
    ]
    if dirty:
        raise RuntimeError("exact patch replay packaging requires a clean worktree")


def _linear_commits(project: Path, baseline: str, head: str) -> list[str]:
    commits = [x for x in _git(project, "rev-list", "--reverse", "--topo-order", f"{baseline}..{head}").splitlines() if x]
    if not commits:
        raise ValueError(f"history is empty: {baseline}..{head}")
    merges = [x for x in _git(project, "rev-list", "--merges", f"{baseline}..{head}").splitlines() if x]
    if merges:
        raise ValueError(f"exact patch replay v1 requires linear history; merge commits: {merges}")
    expected_parent = baseline
    for commit in commits:
        parents = _git(project, "show", "-s", "--format=%P", commit).split()
        if parents != [expected_parent]:
            raise ValueError(f"non-linear parent chain at {commit}: {parents} != {[expected_parent]}")
        expected_parent = commit
    return commits


def _raw_identity(project: Path, commit: str) -> dict[str, str]:
    raw = _git(project, "cat-file", "commit", commit).splitlines()
    author = next(line for line in raw if line.startswith("author "))[7:]
    committer = next(line for line in raw if line.startswith("committer "))[10:]
    if any(line.startswith("gpgsig ") for line in raw):
        raise ValueError(f"signed commit is unsupported by exact patch replay v1: {commit}")

    def parse(value: str) -> dict[str, str]:
        m = re.match(r"^(.*) <([^>]*)> (\d+) ([+-]\d{4})$", value)
        if not m:
            raise ValueError(f"cannot parse commit identity: {value}")
        return {"name": m.group(1), "email": m.group(2), "timestamp": m.group(3), "timezone": m.group(4)}

    a = parse(author)
    c = parse(committer)
    message = _run(project, "git", "show", "-s", "--format=%B", commit).stdout
    return {
        "author_name": a["name"], "author_email": a["email"],
        "author_date": f"@{a['timestamp']} {a['timezone']}",
        "committer_name": c["name"], "committer_email": c["email"],
        "committer_date": f"@{c['timestamp']} {c['timezone']}",
        "message_sha256": hashlib.sha256(message.encode()).hexdigest(),
    }


def _write_series(project: Path, root: Path, label: str, baseline: str, head: str) -> dict[str, object]:
    commits = _linear_commits(project, baseline, head)
    folder = root / "patches" / label
    folder.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, object]] = []
    for index, commit in enumerate(commits, start=1):
        subject = _git(project, "show", "-s", "--format=%s", commit)
        safe = re.sub(r"[^A-Za-z0-9._-]+", "-", subject).strip("-")[:72] or commit[:12]
        path = folder / f"{index:04d}-{commit[:12]}-{safe}.patch"
        result = _run(
            project, "git", "format-patch", "-k", "--binary", "--full-index", "--no-signature",
            "--stdout", "-1", commit,
        )
        path.write_text(result.stdout, encoding="utf-8")
        identity = _raw_identity(project, commit)
        items.append({
            "index": index,
            "commit": commit,
            "tree": _git(project, "rev-parse", f"{commit}^{{tree}}"),
            "parent": _git(project, "rev-parse", f"{commit}^"),
            "subject": subject,
            "patch": path.relative_to(root).as_posix(),
            "patch_sha256": _sha256(path),
            **identity,
        })
    return {"head": head, "commits": items}


def _embedded_replay_script() -> str:
    # Keep this script dependency-free so it can run against an older baseline.
    return r'''#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys
from pathlib import Path


def run(cwd: Path, *args: str, check: bool = True, env=None):
    merged = os.environ.copy()
    if env: merged.update(env)
    # Disaster-recovery archives deliberately preserve old reflog objects.
    # A repository with many loose objects can make ordinary `git am` trigger
    # auto-GC, which may prune those historical objects while reflog text still
    # references them.  Disable auto-GC for every replay Git command; explicit
    # repository maintenance remains an operator decision after recovery.
    if args and args[0] == "git":
        args = ("git", "-c", "gc.auto=0", *args[1:])
    r = subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=False, env=merged)
    if check and r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip() or "command failed: " + " ".join(args))
    return r


def git(project: Path, *args: str): return run(project, "git", *args).stdout.strip()
def ref(project: Path, name: str):
    r = run(project, "git", "show-ref", "--verify", "--hash", name, check=False)
    return r.stdout.strip() if r.returncode == 0 else None

def sha(path: Path): return hashlib.sha256(path.read_bytes()).hexdigest()
def clean_lines(project: Path):
    return [x for x in git(project, "status", "--porcelain", "--untracked-files=all").splitlines()
            if not x.endswith(" .se-workspace.toml") and not x.endswith("/.se-workspace.toml")]

def canonicalize_tracked_worktree(project: Path):
    # Exact commits/trees live in Git's canonical object database, but a receiver's
    # core.autocrlf setting may rewrite freshly checked-out protocol text to CRLF.
    # Re-materialize tracked files with conversion disabled after final integration.
    # A disaster ZIP may also carry an index stat cache from a CRLF materialization
    # while the archived worktree bytes are canonical LF.  `git status` can report
    # that stat-only mismatch as modified even when hashing the file yields the
    # exact index blob.  Because checkout-index has just overwritten every tracked
    # path from the index itself, `git add -u` under the same no-conversion setting
    # is safe only as an index-stat refresh.  The cached-diff guard below makes that
    # invariant explicit: any actual blob/mode change remains a hard failure.
    run(project,"git","-c","core.autocrlf=false","checkout-index","-a","-f")
    run(project,"git","-c","core.autocrlf=false","add","-u")
    staged=git(project,"diff","--cached","--name-only").splitlines()
    if staged: raise RuntimeError("canonical index refresh changed tracked content: "+json.dumps(staged))
    dirty=clean_lines(project)
    if dirty: raise RuntimeError("canonical worktree materialization is not clean: "+json.dumps(dirty))

def current_branch(project: Path):
    r=run(project,"git","symbolic-ref","--quiet","--short","HEAD",check=False)
    return r.stdout.strip() if r.returncode==0 else None

def am_in_progress(project: Path):
    gd=Path(git(project,"rev-parse","--git-dir"));
    if not gd.is_absolute(): gd=(project/gd).resolve()
    return any((gd/name).exists() for name in ("rebase-apply","rebase-merge","MERGE_HEAD","CHERRY_PICK_HEAD"))

def reflog_has_am_commit(project: Path, branch: str, commit: str):
    r=run(project,"git","reflog","show","--format=%H%x09%gs",branch,check=False)
    if r.returncode != 0: return False
    return any(line.startswith(commit+"\t") and "am:" in line.split("\t",1)[1] for line in r.stdout.splitlines())

def verify_series(project: Path, branch: str, baseline: str, series):
    got=git(project,"rev-list","--reverse",f"{baseline}..{branch}").splitlines()
    want=[x["commit"] for x in series]
    if got != want: raise RuntimeError(f"{branch} history mismatch: {got} != {want}")
    for item in series:
        if git(project,"rev-parse",f"{item['commit']}^{{tree}}") != item["tree"]:
            raise RuntimeError("tree mismatch: "+item["commit"])
        if not reflog_has_am_commit(project, branch, item["commit"]):
            raise RuntimeError("reflog missing replayed commit: "+item["commit"])

def verify_prefix(project: Path, branch: str, baseline: str, series):
    got=git(project,"rev-list","--reverse",f"{baseline}..{branch}").splitlines()
    want=[x["commit"] for x in series]
    if got != want[:len(got)]:
        raise RuntimeError(f"{branch} is not an exact replay prefix: {got}")
    if len(got) >= len(want):
        raise RuntimeError(f"{branch} prefix verification expected an incomplete history")
    for index, commit in enumerate(got):
        item=series[index]
        if commit != item["commit"] or git(project,"rev-parse",f"{commit}^{{tree}}") != item["tree"]:
            raise RuntimeError("partial replay tree mismatch: "+commit)
        if not reflog_has_am_commit(project, branch, commit):
            raise RuntimeError("partial replay reflog missing commit: "+commit)
    head=git(project,"rev-parse",branch)
    expected_head=baseline if not got else got[-1]
    if head != expected_head:
        raise RuntimeError(f"partial replay head mismatch: {head} != {expected_head}")
    return len(got)

def preserve_ref_only_branch(project: Path, branch: str, target: str):
    archive=f"{branch}.legacy-ref-only-{target[:12]}"
    if ref(project,"refs/heads/"+archive) is not None:
        raise RuntimeError(f"cannot preserve ref-only branch; archive already exists: {archive}")
    run(project,"git","branch","-m",branch,archive)
    return archive

def replay_branch(project: Path, root: Path, branch: str, baseline: str, series):
    target=series[-1]["commit"]
    existing=ref(project,"refs/heads/"+branch)
    start_index=0
    preserved=None
    if existing is not None:
        got=git(project,"rev-list","--reverse",f"{baseline}..{branch}").splitlines()
        want=[x["commit"] for x in series]
        if existing == target and got == want:
            if all(reflog_has_am_commit(project, branch, x["commit"]) for x in series):
                verify_series(project,branch,baseline,series); return {"action":"already-replayed","preserved_ref_only_branch":None}
            preserved=preserve_ref_only_branch(project,branch,target)
            existing=None
        elif got == want[:len(got)] and len(got) < len(want):
            start_index=verify_prefix(project,branch,baseline,series)
            run(project,"git","switch",branch)
        else:
            raise RuntimeError(f"branch conflict: {branch} -> {existing}; history is neither the exact target nor an exact replay prefix")
    if existing is None:
        run(project,"git","switch","-c",branch,baseline)
        start_index=0
    for item in series[start_index:]:
        patch=root/item["patch"]
        if sha(patch) != item["patch_sha256"]: raise RuntimeError("patch checksum mismatch: "+str(patch))
        env={
          "GIT_COMMITTER_NAME":item["committer_name"],
          "GIT_COMMITTER_EMAIL":item["committer_email"],
          "GIT_COMMITTER_DATE":item["committer_date"],
        }
        try:
            run(project,"git","-c","core.hooksPath=/dev/null","-c","commit.gpgSign=false","am","-k","--3way",str(patch),env=env)
        except Exception:
            run(project,"git","am","--abort",check=False)
            raise
        actual=git(project,"rev-parse","HEAD")
        if actual != item["commit"]:
            raise RuntimeError(f"exact commit reconstruction failed: {actual} != {item['commit']}")
        if git(project,"rev-parse","HEAD^{tree}") != item["tree"]:
            raise RuntimeError("tree mismatch after replay: "+item["commit"])
    verify_series(project,branch,baseline,series)
    return {"action":("resumed" if start_index else "replayed"),"preserved_ref_only_branch":preserved}

def main():
    p=argparse.ArgumentParser(description="Guarded exact patch replay handoff")
    p.add_argument("--project",default=".")
    p.add_argument("--dry-run",action="store_true")
    p.add_argument("--report")
    a=p.parse_args(); project=Path(a.project).resolve(); root=Path(__file__).resolve().parent
    manifest=json.loads((root/"REPLAY_MANIFEST.json").read_text())
    if manifest.get("schema") != "se-exact-patch-replay-v1": raise RuntimeError("unsupported replay schema")
    run(project,"git","rev-parse","--show-toplevel")
    if am_in_progress(project): raise RuntimeError("Git merge/rebase/am/cherry-pick operation is already in progress")
    dirty=clean_lines(project)
    if dirty: raise RuntimeError("worktree is not clean: "+json.dumps(dirty))
    if git(project,"rev-parse","--is-bare-repository") == "true": raise RuntimeError("replay requires a non-bare working repository")
    baseline=manifest["baseline"]["commit"]; final=manifest["promotion"]["head"]
    main_ref="refs/heads/"+manifest["main_integration"]["branch"]
    main_value=ref(project,main_ref)
    if main_value not in (baseline,final):
        raise RuntimeError(f"main baseline mismatch: {main_value}; expected {baseline} or already-integrated {final}")
    # Baseline tree remains a hard guard even if main is already final.
    if git(project,"rev-parse",f"{baseline}^{{tree}}") != manifest["baseline"]["tree"]:
        raise RuntimeError("baseline tree mismatch")
    for side in ("exploration","promotion"):
        for item in manifest[side]["commits"]:
            patch=root/item["patch"]
            if not patch.is_file() or sha(patch) != item["patch_sha256"]:
                raise RuntimeError("missing or corrupt patch: "+str(patch))
    plan={
      "baseline":baseline,"main_before":main_value,
      "exploration_branch":manifest["exploration"]["branch"],
      "exploration_head":manifest["exploration"]["head"],
      "promotion_branch":manifest["promotion"]["branch"],
      "promotion_head":final,
      "main_fast_forward_required":main_value==baseline,
      "promotion_commits":[{"commit":x["commit"],"subject":x["subject"],"accepted_into_main":True} for x in manifest["promotion"]["commits"]],
      "historical_hold_branches":manifest.get("historical_hold_branches",[]),
    }
    if a.dry_run:
        print(json.dumps({"passed":True,"dry_run":True,"plan":plan},ensure_ascii=False,indent=2)); return
    start_branch=current_branch(project)
    actions=[]
    replay_branch_names=[manifest["exploration"]["branch"], manifest["promotion"]["branch"]]
    try:
        # Always replay from baseline so branch reflogs record branch creation + each am.
        if current_branch(project) != manifest["main_integration"]["branch"]:
            run(project,"git","switch",manifest["main_integration"]["branch"])
        exp=manifest["exploration"]
        act=replay_branch(project,root,exp["branch"],baseline,exp["commits"]); actions.append({"branch":exp["branch"],**act})
        run(project,"git","switch",manifest["main_integration"]["branch"])
        pro=manifest["promotion"]
        act=replay_branch(project,root,pro["branch"],baseline,pro["commits"]); actions.append({"branch":pro["branch"],**act})
        run(project,"git","switch",manifest["main_integration"]["branch"])
        # Recreate optional historical HOLD branch as a normal branch ref when absent.
        for item in manifest.get("historical_hold_branches",[]):
            name=item["branch"]; target=item["commit"]; cur=ref(project,"refs/heads/"+name)
            if cur is None:
                run(project,"git","branch",name,target)
            elif cur != target:
                raise RuntimeError(f"historical HOLD branch conflict: {name} -> {cur}, expected {target}")
        if main_value == baseline:
            run(project,"git","merge","--ff-only",pro["branch"])
        elif git(project,"rev-parse",manifest["main_integration"]["branch"]) != final:
            raise RuntimeError("main changed unexpectedly before integration verification")
        if git(project,"rev-parse",manifest["main_integration"]["branch"]) != final:
            raise RuntimeError("main integration did not reach exact promotion head")
        if git(project,"rev-parse",f"{final}^{{tree}}") != manifest["promotion"]["tree"]:
            raise RuntimeError("final promotion tree mismatch")
        canonicalize_tracked_worktree(project)
        verify_series(project,exp["branch"],baseline,exp["commits"])
        verify_series(project,pro["branch"],baseline,pro["commits"])
        main_reflog=run(project,"git","reflog","show","-1","--format=%H%x09%gs",manifest["main_integration"]["branch"],check=False).stdout.strip()
        report={"schema":"se-exact-patch-replay-report-v1","passed":True,"plan":plan,"actions":actions,
                "main_after":git(project,"rev-parse",manifest["main_integration"]["branch"]),
                "main_reflog_latest":main_reflog,
                "branch_logs":{
                  exp["branch"]:git(project,"log","--reverse","--format=%H%x09%s",f"{baseline}..{exp['branch']}").splitlines(),
                  pro["branch"]:git(project,"log","--reverse","--format=%H%x09%s",f"{baseline}..{pro['branch']}").splitlines(),
                },
                "branch_reflogs":{
                  exp["branch"]:run(project,"git","reflog","show","--format=%H%x09%gs",exp["branch"]).stdout.splitlines(),
                  pro["branch"]:run(project,"git","reflog","show","--format=%H%x09%gs",pro["branch"]).stdout.splitlines(),
                }}
        text=json.dumps(report,ensure_ascii=False,indent=2)+"\n"
        if a.report: Path(a.report).write_text(text,encoding="utf-8")
        print(text,end="")
    except Exception:
        # Never delete replay branches on failure.  A successful git am prefix is
        # preserved with its ordinary reflog and a later run resumes only after
        # exact prefix verification.  Main is changed only after both full
        # histories have been reconstructed and verified.
        run(project,"git","am","--abort",check=False)
        try: run(project,"git","switch",manifest["main_integration"]["branch"],check=False)
        except Exception: pass
        raise

if __name__=="__main__": main()
'''


def _zip_tree(root: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in sorted(root.rglob("*"), key=lambda x: x.relative_to(root).as_posix()):
            if not path.is_file():
                continue
            info = zipfile.ZipInfo(path.relative_to(root).as_posix(), _FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if path.name in {"replay.py", "replay.sh"} else 0o644
            info.external_attr = ((stat.S_IFREG | mode) << 16)
            z.writestr(info, path.read_bytes())


def package_exact_patch_replay(
    project: Path,
    output: Path,
    *,
    baseline_ref: str,
    exploration_ref: str,
    exploration_branch: str,
    promotion_ref: str,
    promotion_branch: str,
    main_branch: str = "main",
    historical_hold_branches: list[tuple[str, str]] | None = None,
) -> dict[str, object]:
    project = project.resolve(); output = output.resolve(); _assert_clean(project)
    baseline = _git(project, "rev-parse", f"{baseline_ref}^{{commit}}")
    exploration = _git(project, "rev-parse", f"{exploration_ref}^{{commit}}")
    promotion = _git(project, "rev-parse", f"{promotion_ref}^{{commit}}")
    if _run(project, "git", "merge-base", "--is-ancestor", baseline, exploration, check=False).returncode != 0:
        raise ValueError("baseline is not an ancestor of exploration")
    if _run(project, "git", "merge-base", "--is-ancestor", baseline, promotion, check=False).returncode != 0:
        raise ValueError("baseline is not an ancestor of promotion")
    with tempfile.TemporaryDirectory(prefix="se-exact-patch-replay-") as td:
        root = Path(td) / "exact_patch_replay"
        root.mkdir()
        exp = _write_series(project, root, "exploration", baseline, exploration)
        pro = _write_series(project, root, "promotion", baseline, promotion)
        # Match accepted promotion commits to exploration commits by exact tree where possible.
        exp_by_tree = {str(item["tree"]): str(item["commit"]) for item in exp["commits"]}
        mappings = [
            {"promotion_commit": item["commit"], "exploration_commit": exp_by_tree.get(str(item["tree"])), "tree": item["tree"], "accepted_into_main": True}
            for item in pro["commits"]
        ]
        historical = []
        for name, commitish in historical_hold_branches or []:
            commit = _git(project, "rev-parse", f"{commitish}^{{commit}}")
            if commit not in [str(item["commit"]) for item in exp["commits"]]:
                raise ValueError(f"historical HOLD branch target is outside exploration series: {name}={commit}")
            historical.append({"branch": name, "commit": commit, "merge_separately": False})
        manifest: dict[str, object] = {
            "schema": SCHEMA,
            "baseline": {"ref": baseline_ref, "commit": baseline, "tree": _git(project, "rev-parse", f"{baseline}^{{tree}}")},
            "exploration": {"branch": exploration_branch, "head": exploration, "tree": _git(project, "rev-parse", f"{exploration}^{{tree}}"), "commits": exp["commits"]},
            "promotion": {"branch": promotion_branch, "head": promotion, "tree": _git(project, "rev-parse", f"{promotion}^{{tree}}"), "commits": pro["commits"], "exploration_tree_mappings": mappings},
            "main_integration": {"branch": main_branch, "mode": "fast-forward", "promotion_head": promotion, "automatic": True},
            "historical_hold_branches": historical,
            "replay_contract": {
                "linear_histories_only": True,
                "exact_commit_sha_required_after_every_patch": True,
                "normal_git_branch_creation_required": True,
                "normal_git_am_reflog_required": True,
                "normal_main_fast_forward_reflog_required_when_main_at_baseline": True,
                "direct_update_ref_restore_forbidden": True,
                "bundle_unbundle_as_primary_restore_forbidden": True,
                "dirty_worktree_forbidden": True,
                "wrong_or_intermediate_main_head_forbidden": True,
                "branch_conflicts_forbidden": True,
                "failed_replay_branch_deletion_forbidden": True,
                "partial_exact_prefix_resume_required": True,
                "ref_only_exact_branch_preserved_by_rename_before_replay": True,
                "branch_deletion_policy": "only-single-commit-and-already-ancestor-of-main; replay performs no automatic deletion",
                "canonical_tracked_text_worktree_after_replay": True,
                "git_auto_gc_disabled_during_replay": True,
            },
        }
        manifest["manifest_sha256"] = _canonical_sha256(manifest)
        (root / "REPLAY_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (root / "replay.py").write_text(_embedded_replay_script(), encoding="utf-8")
        (root / "replay.sh").write_text('#!/usr/bin/env sh\nset -eu\npython3 "$(dirname "$0")/replay.py" "$@"\n', encoding="utf-8")
        (root / "README.md").write_text(
            "# Exact Patch Replay v1\n\n"
            "This is the primary SubjectEvolution Git recovery artifact for linear exploration/promotion histories.\n\n"
            "Dry-run:\n\n```bash\npython3 replay.py --project /path/to/SubjectEvolution --dry-run\n```\n\n"
            "Replay:\n\n```bash\npython3 replay.py --project /path/to/SubjectEvolution --report replay_report.json\n```\n\n"
            "The script hard-fails on a dirty worktree, wrong main baseline, branch conflicts, patch checksum drift, or any reconstructed commit/tree SHA mismatch. It creates branches with normal Git commands and integrates main with `git merge --ff-only`, so branch/main reflogs are ordinary local Git reflogs.\n",
            encoding="utf-8",
        )
        _zip_tree(root, output)
        report = {"schema": REPORT_SCHEMA, "output": str(output), "sha256": _sha256(output), "manifest_sha256": manifest["manifest_sha256"], "baseline": baseline, "exploration": exploration, "promotion": promotion}
    return report


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="Package exact linear Git histories as patches + guarded replay script")
    p.add_argument("--project", default=".")
    p.add_argument("--output", required=True)
    p.add_argument("--baseline-ref", required=True)
    p.add_argument("--exploration-ref", required=True)
    p.add_argument("--exploration-branch", required=True)
    p.add_argument("--promotion-ref", required=True)
    p.add_argument("--promotion-branch", required=True)
    p.add_argument("--main-branch", default="main")
    p.add_argument("--historical-hold-branch", action="append", default=[], help="NAME=COMMITISH; recreated for audit only and never merged separately")
    a = p.parse_args(argv)
    historical = []
    for value in a.historical_hold_branch:
        if "=" not in value:
            raise SystemExit("--historical-hold-branch requires NAME=COMMITISH")
        historical.append(tuple(value.split("=", 1)))
    report = package_exact_patch_replay(
        Path(a.project), Path(a.output), baseline_ref=a.baseline_ref,
        exploration_ref=a.exploration_ref, exploration_branch=a.exploration_branch,
        promotion_ref=a.promotion_ref, promotion_branch=a.promotion_branch,
        main_branch=a.main_branch, historical_hold_branches=historical,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
