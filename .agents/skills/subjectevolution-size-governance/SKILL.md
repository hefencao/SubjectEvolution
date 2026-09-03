---
name: subjectevolution-size-governance
description: File/module line-budget headroom and split-before-growth workflow for SubjectEvolution. Use whenever a governed source, active document, entrypoint, or project-local Skill is near its working line budget, or when package/documentation architecture tests fail on file length.
---

# SubjectEvolution Size Governance

This Skill is an execution checklist. Normative governance lives in `docs/PROJECT_GOVERNANCE.md`; executable limits live only in `scripts/line_budget_policy.json`.

## 1. Check before substantive growth

Run `se-workspace governance check --project .` before extending a large governed file. G016 consumes the central policy and fails when a file enters its reserved hard-limit buffer.

For a compact report use:

```text
PYTHONPATH=src python scripts/check_line_budgets.py --project .
```

Do not copy numeric thresholds into ad-hoc tests, docs, or another Skill.

## 2. Working budget is the real acceptance gate

Every governed file has:

- a historical `hard_limit_exclusive`, retained as the final architectural backstop;
- a lower `working_limit_exclusive`, which accepted work must stay below;
- at least 10% of the hard limit reserved between those boundaries.

The reserve is deliberate maintenance capacity, not permission to keep growing until the hard limit.

## 3. When the working budget is reached

Do not raise either limit to make the current change pass. Instead:

1. identify a coherent owner already embedded in the large file;
2. move that owner to a dedicated module/document while preserving API and semantics;
3. remove stale history or duplicated prose from current-status/current-issue documents rather than compressing it into unreadable long lines;
4. keep frozen result/source documents byte-exact;
5. rerun focused tests for the moved owner and G016 before FULL.

Whitespace-only minification is not an acceptable source-code fix. Markdown may remove genuinely redundant spacing, but line-budget repair should primarily improve ownership and document responsibility.

## 4. Repeated threshold collisions are governance incidents

A module repeatedly arriving at `hard_limit - 1` means the working budget failed, even if the hard assertion still passes. Record recurring classes in `state/governance_incidents.json` and automate them through G016 instead of waiting for a late FULL batch.

## 5. Keep Git classification honest

A line-budget refactor that preserves scientific semantics is `[ENGINEERING]`; a change to the governance policy/Skill/authority is `[DOC-GOV]`. If both are needed around a scientific implementation, keep their commit primary effects separate even when the same final FULL validates the combined tree.
