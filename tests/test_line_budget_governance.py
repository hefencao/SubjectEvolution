from __future__ import annotations

from pathlib import Path

from se.line_budget import evaluate_line_budgets, load_line_budget_policy


ROOT = Path(__file__).resolve().parents[1]


def test_central_line_budget_policy_has_reserved_headroom_and_current_tree_passes() -> None:
    policy = load_line_budget_policy(ROOT)
    report = evaluate_line_budgets(ROOT)
    assert report["status"] == "ok", report["errors"]
    assert float(policy["minimum_hard_reserve_fraction"]) >= 0.10
    assert all(
        int(item["working_limit_exclusive"]) < int(item["hard_limit_exclusive"])
        for item in policy["entries"]
    )


def test_all_legacy_line_gate_owners_are_centralized() -> None:
    policy = load_line_budget_policy(ROOT)
    paths = {str(item["path"]) for item in policy["entries"]}
    assert {
        "src/se/runtime/sim.py",
        "src/se/knowledge/system.py",
        "src/se/__main__.py",
        "docs/ARCHITECTURE.md",
        "docs/PROJECT_CHARTER.md",
        "docs/PROJECT_GOVERNANCE.md",
        "AGENTS.md",
        "docs/WORKFLOW_PROFILES.md",
        ".agents/skills/subjectevolution-git/SKILL.md",
        ".agents/skills/subjectevolution-docs/SKILL.md",
        ".agents/skills/subjectevolution-experiments/SKILL.md",
        ".agents/skills/subjectevolution-size-governance/SKILL.md",
        "docs/TESTING.md",
        "docs/PROJECT_STATUS.md",
        "docs/SCIENTIFIC_ISSUES.md",
        "docs/PARTITIONED_SUBJECT_GRAPH_VM.md",
        "docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md",
        "docs/INTERVENTION_PROTOCOL.md",
    } <= paths
