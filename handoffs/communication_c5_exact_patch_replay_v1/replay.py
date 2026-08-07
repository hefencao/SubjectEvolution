#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys
from pathlib import Path


def run(cwd: Path, *args: str, check: bool = True, env=None):
    merged = os.environ.copy()
    if env: merged.update(env)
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
