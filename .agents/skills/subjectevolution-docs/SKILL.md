---
name: subjectevolution-docs
description: Document, registry, authority, frozen-source, PROJECT_STATUS, and governance-update workflow for SubjectEvolution. Use whenever editing docs/, state/, an active experiment source document, an alignment authority, result/evidence records, AGENTS.md, or project workflow rules.
---

# SubjectEvolution Documentation and State Workflow

This skill prevents documentation drift. It does not replace the machine registries or Markdown owners.

## 1. Reconstruct state from the machine first

Before changing scientific/project state, read in this order:

1. `state/governance_manifest.json`;
2. capability, experiment, hypothesis, decision, and evidence registries;
3. every path required by manifest `authority_order`, especially `alignment_authority.always_read + active_read`;
4. manifest `experiment_tree_navigation.active_path/context_docs` and the matching registry parent chain;
5. the current active experiment's exact `source_doc`; inspect `exploration_refs` only when a sibling/held branch affects the current choice.

Do not read every historical iteration document as if it were current authority. `docs/PROJECT_STATUS.md`, recent chat, handoff text, and Git log are summaries, not a substitute for this reconstruction.

## 2. Identify the one owner for each fact

Read the document-authority matrix in `docs/PROJECT_GOVERNANCE.md` before adding a durable rule or conclusion.

Use the existing ownership split:

- machine current cross-links/status -> `state/`;
- current compact project status/next action -> `docs/PROJECT_STATUS.md`;
- durable scientific/document governance -> `docs/PROJECT_GOVERNANCE.md`;
- execution workflow -> `docs/WORKFLOW_PROFILES.md`;
- test tiers/FULL semantics -> `docs/TESTING.md`;
- cross-iteration direction -> active `docs/alignment/*_AUTHORITY.md` owners;
- frozen verified result narrative -> `docs/results/`;
- current iteration design/work record -> `docs/迭代/`.

Do not duplicate a full rule or result into a second active owner just because it is convenient.

## 3. Keep PROJECT_STATUS current, not historical

`docs/PROJECT_STATUS.md` should answer: what is active, what changed recently, what is blocked, and what is next.

Avoid carrying old fixed Git titles, old stage labels, long result narratives, and obsolete implementation names forward after they no longer change the current decision. Historical commit titles belong in Git; frozen numerical narratives belong in `docs/results/` and ledgers.

## 4. Protect frozen and alignment identities

Before editing an old study/design/authority file, check whether it is part of a frozen target/source identity. If yes, preserve it byte-exact and create/update the active owner elsewhere.

Active alignment authority must remain iteration-neutral: no current version diary, seed/panel IDs, SHA payloads, or current experiment labels in long-term authority text.

## 5. Update machine state atomically when science changes

When a scientific decision/experiment state changes, update the relevant registry/ledger entries and manifest cross-links in the same unit. Do not change state merely because documentation wording improved.

Run one `se-workspace governance check --project .` when canonical state changes. Do not mechanically follow it with the full state-governance pytest suite: run that suite only when governance implementation, registry schema/current-state contract, or the tests themselves changed.

Explicit HOLD `[BRANCH-EXP]` / `[PARAM-EXP]` should not change canonical state merely to log exploration progress; use branch-local material and the exploration record until promotion.

## 6. Keep governance regressions iteration-neutral

Historical state tests own historical experiment/target/result/decision/evidence facts and their frozen next edge. They must not enumerate all future values of today's active issue status or require an old experiment to remain the current active experiment forever. Current manifest/registry/hypothesis cross-links belong in one current-state contract.

A historical source SHA pins the bytes used by that evidence, not the future working-tree version of the same path. If a source evolves, verify the pinned bytes remain reachable in Git history; do not maintain an ever-growing current-path drift whitelist. Living alignment authorities are additionally governed by the documentation/alignment tests.

## 7. Keep active normative Chinese complete

For active alignment owners and the current experiment `source_doc`, preserve a complete Chinese normative explanation. English identifiers remain unchanged, but they cannot be the only carrier of a critical constraint.
## 8. Keep the experiment tree navigable

For a new non-trivial node, preserve `parent_experiment_id`, one concrete `source_doc`, small `context_docs`, and optional `exploration_refs`. Global `authority_order` must stay small; do not solve missing branch context by appending historical iteration files forever. When a direction is paused/superseded, move it to `paused_nodes`/history links and select only the new active path. Competing HOLD branches keep their own branch-local docs/studies until promotion.
