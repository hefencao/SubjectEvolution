---
name: subjectevolution-git
description: Git classification, commit-title, branch/disposition, worktree lifecycle, checkout cleanup, scope naming, and study-path naming workflow for the SubjectEvolution repository. Use whenever preparing, reviewing, or committing any SubjectEvolution change, especially when a title might default to EVOLVE-SUBJECT, subject-nn, d1z, SGxx, PRED-* or another historical label.
---

# SubjectEvolution Git Workflow

Use this skill for every substantive repository commit. It is an execution checklist; normative workflow authority remains `docs/WORKFLOW_PROFILES.md`, and `AGENTS.md` remains the non-bypassable entrypoint.

## 1. Read authority before choosing a title

Read `docs/WORKFLOW_PROFILES.md` section **分支与提交**. Do not infer the type from the current branch name, the previous commit, or the active experiment ID.

Choose the type from the **primary effect of this commit**:

- scientific review/preregistration/execution/result/qualification on the main research line -> `[MAIN-EXP]`;
- accepted implementation that changes Subject/genome/heredity/SubjectVM/evolution semantics -> `[EVOLVE-SUBJECT]`;
- accepted implementation that changes evolutionary environment/world semantics -> `[EVOLVE-ENV]`;
- implementation/repair/tooling that preserves the scientific model semantics -> `[ENGINEERING]`;
- parameter exploration -> `[PARAM-EXP]`;
- competing exploratory branch -> `[BRANCH-EXP]`;
- document/state/workflow governance itself -> `[DOC-GOV]`;
- release/distribution only -> `[RELEASE]`.

A zero-Simulation source-first review about a Subject mechanism is normally `[MAIN-EXP]`, not `[EVOLVE-SUBJECT]`. The later implementation of the admitted mechanism may be `[EVOLVE-SUBJECT]`.

## 2. Make the scope describe the current layer

Use a short stable subsystem/domain scope such as `heredity`, `knowledge`, `cognition`, `selection`, `environment`, `runtime`, `checkpoint`, `workspace`, `governance`, or `docs`.

Do not use `subject-nn` as the default catch-all. Do not keep historical research labels in the scope after the capability has become ordinary production substrate.

Good:

```text
[MAIN-EXP] heredity: review recombination ancestry contract
[EVOLVE-SUBJECT] heredity: add fixed-locus recombination
[MAIN-EXP] knowledge: qualify structured propagation cost
[ENGINEERING] checkpoint: preserve parentage provenance
[DOC-GOV] workflow: retire legacy study prefixes
```

Historical labels such as `D1-z`, `SG47`, `PRED-QE0`, or `E6` belong in a new title only when the commit actually modifies or records that historical frozen family.

## 3. Write a readable imperative summary

Keep the title in the repository shape:

```text
[TYPE] scope: imperative summary
```

Prefer the durable change/decision over the experiment's internal identifier. Put hashes, seed families, target IDs, version diaries, and long qualification clauses in the body/docs/state, not the title.

## 4. New study path cutover

Treat existing `d1[a-z]_*`, `d1z_*`, `SGxx`, and similar paths as historical compatibility identities. Do not rename frozen or referenced historical studies merely to make them prettier.

For a genuinely new study family, use:

```text
studies/<domain>_<descriptive_slug>_vN/
```

Examples:

```text
studies/heredity_fixed_locus_recombination_kernel_v1/
studies/knowledge_structured_propagation_cost_v1/
studies/selection_unassisted_gradient_stability_v1/
```

Do not add `d1z_` (or another exhausted stage token) to a new family. Reuse a legacy prefix only when extending the same already-existing historical family and preserving its path identity is part of the contract.

## 5. Do not let branch names become permanent stage labels

For a new work unit, choose a branch whose prefix matches the workflow type and whose slug describes the current durable domain/task. Do not keep extending a long-lived branch after its name has become unrelated to current work merely for continuity.

When an old branch already contains large accepted history, do not rename/delete/merge it opportunistically. Preserve it, audit the lineage, restore canonical `main` only through the workflow's LINEAGE CHECKPOINT contract, then start the next unit from that checkpoint.

## 6. Bound accepted-lineage commit drift

Before substantive work on `main-exp/`, `evolve-subject/`, `evolve-env/`, `engineering/`, or `docs/`:

1. confirm `main` is an ancestor of `HEAD`;
2. count `main..HEAD`; the hard maximum is **12 commits**;
3. checkpoint earlier when the current work unit closes instead of treating 12 as a target;
4. if the budget is exceeded or the branch diverged, stop new progress and repair lineage first;
5. never use this budget to force `branch-exp/` or `param-exp/` into main.

A LINEAGE CHECKPOINT must preserve accepted commit SHAs with `ff-only`. It requires a linear range, no exploratory commit types, clean worktree, current governance/validation, and an explicit `docs/history/` audit for any legacy exception. Do not squash, rebase, or mass-cherry-pick a long accepted lineage merely to make the graph look clean.

## 7. Preserve atomic progress

Before committing:

1. confirm the fixed title was declared before substantive edits;
2. for accepted-lineage progress, update `docs/PROJECT_STATUS.md` in the same commit; explicit HOLD `[BRANCH-EXP]` / `[PARAM-EXP]` instead keep canonical status/state untouched and use branch-local notes/exploration record;
3. do not create status-only catch-up commits;
4. apply HOLD/PROMOTE/ARCHIVE and branch rules from `docs/WORKFLOW_PROFILES.md`;
5. run the validation tier required by the changed paths;
6. run `git diff --check` and inspect `git status --short`;
7. commit exactly the declared title unless a new unit is explicitly started.

## 8. Keep checkout/worktree lifecycle bounded

A Git **branch is the default isolation mechanism**. Serial research, engineering, and exploration should switch/create branches in the existing persistent checkout; do not create one `SubjectEvolution-*` filesystem directory per branch or experiment.

Before substantive work, run a workspace census:

1. record the current physical checkout, branch, HEAD, and `git status --short`;
2. run `git worktree list --porcelain`;
3. identify which worktree, if any, currently owns `main`;
4. distinguish Git worktrees from result roots, ZIPs, backups, and independent repositories;
5. preserve unrelated staged/untracked WIP instead of resetting, cleaning, or silently overwriting it.

The normal steady state is one persistent source checkout at `~/projects/SubjectEvolution`; `~/projects/SubjectEvolution-results` may remain as the external result root required by study contracts.

Create an extra worktree only when there is a real simultaneous-checkout requirement: a long-running process must hold a fixed tree, a temporary clean `main` checkout is required for an exact `ff-only` operation while protected WIP occupies the persistent checkout, or an explicit recovery/audit procedure requires isolation. Prefer `/tmp/subjectevolution-*`, give it one named purpose, and never use a worktree merely to avoid normal branch switching.

Worktree cleanup is part of completing the work unit. When the exceptional reason ends:

1. disposition/preserve any remaining WIP;
2. verify the worktree is clean;
3. `git worktree remove <path>`;
4. `git worktree prune`;
5. rerun `git worktree list --porcelain` and confirm no unexplained stale/prunable checkout remains.

A clean worktree whose HEAD is already contained in `main` must not survive into an unrelated next work unit without an explicit simultaneous-checkout reason. A temporary worktree used only to hold `main` for `git merge --ff-only` must be removed immediately after the checkpoint is verified.

Never delete a directory merely because its name resembles a stale worktree: an independent backup repository or result root is a different object and requires its own explicit disposition.
