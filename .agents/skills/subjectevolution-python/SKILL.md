---
name: subjectevolution-python
description: Stable Python execution for SubjectEvolution across connector shells and multiple Git worktrees. Use for any repo-local Python, pytest, study, script, validation, or ad-hoc analysis command.
---

# SubjectEvolution Python execution

## 1. Single repo-source runner

For repository work, use:

```text
./scripts/se-python <python arguments>
```

Do not use bare `python`, `python3`, an ad-hoc absolute interpreter path, or hand-written `PYTHONPATH=...` for normal repo execution.

The runner owns two requirements that ordinary shells do not:

1. resolve the conda `se` interpreter even when the connector starts a fresh shell without `conda activate` state;
2. bind both the **current Git worktree** `src/` and repository root so `se`, `studies`, and `tests` cannot silently come from different worktrees.

This matters because a shared conda editable installation can point at another checkout/worktree.

## 2. Direct study/script execution

Path execution is supported and preferred over inventing local `PYTHONPATH` fixes:

```text
./scripts/se-python studies/<study>/preflight.py
./scripts/se-python scripts/<tool>.py ...
./scripts/se-python -m pytest -q <focused tests>
```

The runner intentionally makes repo-root `studies`/`tests` imports available even when `sys.path[0]` is a nested script directory.

## 3. Clean editable/distribution verification is different

Tests whose purpose is to prove the editable install or built artifact works **without source-path assistance** must not inherit source binding. Use the explicit clean mode:

```text
SE_SOURCE_RUNNER_CLEAN=1 ./scripts/se-python <verification command>
```

`make conda-sync` uses this mode for `verify_conda_editable.py`; distribution/release tools may also create their own empty-`PYTHONPATH` subprocesses.

Do not weaken those clean-environment checks just because normal research execution uses the source runner.

When Python code itself starts another Python subprocess, use `sys.executable` rather than literal `"python"` / `"python3"`. Declarative study workflows may retain historical generic tokens because `se.cmd.study.resolve_step()` normalizes the leading token to `sys.executable` at render/execution time.

## 4. Failure interpretation

- `se-python: cannot resolve ... conda 'se'` is an environment/bootstrap failure, not a science/test failure.
- If `se.__file__` resolves outside the active worktree under normal source-runner mode, treat it as a governance failure.
- If a direct study script fails after imports succeed, diagnose the study/runtime contract itself; do not reintroduce one-off `PYTHONPATH` prefixes.
