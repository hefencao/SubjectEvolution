---
name: subjectevolution-experiments
description: Start, resume, run, validate, and report SubjectEvolution scientific/engineering units, including interrupted work, long panels, bounded FULL, source-first reviews, preregistration/execution separation, and result recovery. Use whenever the user says continue/resume/push the project or when running studies/tests/validation.
---

# SubjectEvolution Experiment and Execution Workflow

Use this skill together with `subjectevolution-git`. If docs/state change, also use `subjectevolution-docs`.

## 1. Resume from facts, not memory

At the beginning or after interruption:

1. activate the repository environment (`conda activate se`);
2. inspect `git status`, current HEAD, governance status/check, and the active machine task;
3. resolve manifest `experiment_tree_navigation`: read the active ancestor path, branch-specific `context_docs`, then the exact active source; inspect sibling `exploration_refs` only if they are decision-relevant;
4. inspect existing result/log/report files before starting a replacement run;
5. distinguish a running/resumable job from a failed, completed, or never-started job.

Never rerun a single-use/frozen experiment just because the tool session was interrupted.

## 2. Keep scientific units separated

Prefer separate units for:

- source-first/design review;
- mechanism admission;
- engineering implementation;
- preregistration/target freeze;
- single-use execution;
- assessment/result decision.

Do not let a negative result mutate the current unit into budget expansion, rate tuning, seed replacement, pool widening, or run-until-positive rescue.

## 3. Experiments diagnose the network

The purpose of an experiment is to distinguish mechanisms and adjust the general network/evolution architecture. Do not add a narrow source/query/task-specific capability merely to make the current experiment pass.

Probe/oracle/classifier output may be observer evidence or a frozen fixture where explicitly allowed; it must not become hidden training input, mutation guidance, parent choice, reward, or semantic repair.

After repeated same-class negative evidence, return to substrate/owner/identifiability/scale/gradient/mechanism review instead of stacking more audits.

## 4. Long-run execution should survive tool windows

For long panels or many sources:

- keep result roots outside the repository as required by the study contract;
- write detailed stdout/stderr/status to files rather than holding an interactive tool call open;
- launch bounded/resumable work and poll status at low frequency;
- preserve checkpoint/report identities and verify them before resume;
- use the study's explicit worker option; for ordinary local multi-source work prefer the established `--max-workers 16` or `--max-workers 0` modes rather than accidental single-core execution, unless the frozen contract requires otherwise.

Do not turn worker count into scientific identity.

## 5. Use one risk-appropriate repository validation tier

Read `docs/TESTING.md` and use `se-validate --baseline-ref` rather than replacing the validation system with an ever-growing hand-written pytest list. **Do not stack profiles mechanically.** One work unit has one final authority profile; focused pytest is a development aid and need not be rerun if the final profile already contains the same unchanged tests.

For ordinary source-first/review/prereg/result/mechanical-preflight units with no shared runtime impact, use `PARAMETER` (or `DOCS` when genuinely docs-only) plus one governance check when canonical state changed. Do not additionally run the whole `tests/test_state_governance.py` suite unless governance implementation/schema/current-state contract changed.

For explicit HOLD `branch-exp/` / `param-exp/`, use `EXPLORATION`: run only the focused tests needed to decide whether to continue; non-executable data-only exploration may use `--allow-no-tests`. Do not mutate canonical status/state/version merely to track the branch. If a result is promoted, validate the promoted accepted change again at its real impact tier.

For **accepted** shared runtime/config/checkpoint/random/identity/SubjectVM semantic changes, complete bounded FULL. One incomplete FULL slice (`complete=false`, `resumable=true`) is progress, not a failure and not a pass; resume the same report until `complete=true` and `passed=true`.

## 6. Report results in decision language

Progress reports should combine:

- the few decisive numbers/checks;
- what they mean mechanistically;
- what they do **not** prove;
- the next legal scientific/engineering action.

Do not dump raw logs as the report. Do not hide a meaningful negative or invalid result behind validation success.
