from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ("git", *args), cwd=ROOT, text=True, capture_output=True, check=check
    )


def test_active_architecture_is_current_contract_not_version_diary() -> None:
    text = _text("docs/ARCHITECTURE.md")
    assert "implemented in v0." not in text
    assert not re.search(r"^#{2,4}\s+(?:v0\.\d+|Stage 3C-\d+)", text, re.MULTILINE)
    assert "## 10. 文档边界" in text


def test_project_charter_is_durable_and_not_current_status() -> None:
    text = _text("docs/PROJECT_CHARTER.md")
    assert "## 1. 项目使命" in text
    assert "## 12. 文档权威" in text
    assert "当前项目状态" not in text
    assert not re.search(r"^##\s+(?:v0\.\d+|Stage 3C-\d+)", text, re.MULTILINE)


def test_governance_owns_scientific_rules_and_document_authority_not_commands() -> None:
    text = _text("docs/PROJECT_GOVERNANCE.md")
    assert "## 1. 每轮治理检查" in text
    assert "## 9. 文档权威" in text
    assert "探针可以验证能力之后的链路" in text
    assert "Objective-Fact 是客观事实，不是价值" in text
    assert "一个事实只有一个活动文档 owner" in text
    assert "se-workspace patch replay --project" not in text
    assert "--max-new-batches" not in text


def test_agents_is_entrypoint_not_second_governance_or_workflow_manual() -> None:
    text = _text("AGENTS.md")
    for tag in (
        "[MAIN-EXP]",
        "[BRANCH-EXP]",
        "[PARAM-EXP]",
        "[EVOLVE-ENV]",
        "[EVOLVE-SUBJECT]",
        "[ENGINEERING]",
        "[DOC-GOV]",
    ):
        assert tag in text
    assert "`[BRANCH-EXP]` 必须使用额外 Git 分支" in text
    assert "docs/PROJECT_GOVERNANCE.md" in text
    assert "docs/WORKFLOW_PROFILES.md" in text
    assert "docs/TESTING.md" in text
    assert "日常本地源码同步的操作员入口固定为 `se-workspace patch replay`" in text
    # Detailed commands/parameters have one owner elsewhere.
    assert "git cherry-pick -n" not in text
    assert "git am -k --3way" not in text
    assert "--max-new-batches" not in text


def test_workflow_profiles_is_unique_operator_workflow_owner() -> None:
    text = _text("docs/WORKFLOW_PROFILES.md")
    for level in ("DOCS", "PARAMETER", "SCOPED", "INTEGRATION", "FULL", "RELEASE"):
        assert level in text
    for disposition in ("HOLD", "PROMOTE", "ARCHIVE"):
        assert disposition in text
    assert "git cherry-pick -n" in text
    assert "git merge --ff-only" in text
    assert "se-workspace exploration-record" in text
    assert "se-workspace patch replay --project . --dry-run" in text
    assert "subject_evolution_patch_replay_report.json" in text
    assert "操作员唯一日常入口" in text
    assert "不再维护第二份" not in text  # workflow itself is the owner, not a redirect page
    assert "--max-new-batches" not in text  # testing owns batch mechanics


def test_accepted_work_branch_lineage_drift_is_bounded() -> None:
    branch = _git("branch", "--show-current").stdout.strip()
    accepted_prefixes = ("main-exp/", "evolve-subject/", "evolve-env/", "engineering/", "docs/")
    if branch == "main":
        assert int(_git("rev-list", "--count", "main..HEAD").stdout.strip()) == 0
        return
    if branch and not branch.startswith(accepted_prefixes):
        return

    ancestor = _git("merge-base", "--is-ancestor", "main", "HEAD", check=False)
    assert ancestor.returncode == 0, "accepted work branch must not diverge from main"
    ahead = int(_git("rev-list", "--count", "main..HEAD").stdout.strip())
    assert ahead <= 12, f"accepted-lineage drift {ahead} exceeds hard budget 12; checkpoint main first"
    assert int(_git("rev-list", "--merges", "--count", "main..HEAD").stdout.strip()) == 0
    subjects = _git("log", "--format=%s", "main..HEAD").stdout.splitlines()
    assert not any(subject.startswith(("[BRANCH-EXP]", "[PARAM-EXP]")) for subject in subjects)


def test_project_local_skills_exist_and_route_to_unique_authorities() -> None:
    agents = _text("AGENTS.md")
    workflow = _text("docs/WORKFLOW_PROFILES.md")
    governance = _text("docs/PROJECT_GOVERNANCE.md")
    skills = {
        "subjectevolution-git": _text(".agents/skills/subjectevolution-git/SKILL.md"),
        "subjectevolution-docs": _text(".agents/skills/subjectevolution-docs/SKILL.md"),
        "subjectevolution-experiments": _text(".agents/skills/subjectevolution-experiments/SKILL.md"),
        "subjectevolution-size-governance": _text(".agents/skills/subjectevolution-size-governance/SKILL.md"),
    }
    for name, text in skills.items():
        assert text.startswith("---\nname: " + name + "\ndescription:")
        assert f".agents/skills/{name}/SKILL.md" in agents
    assert "Skill 不是科学事实或 machine state 的第二 owner" in agents
    assert "primary effect" in workflow
    assert "`subject-nn` 不再作为默认 catch-all" in workflow
    assert "studies/<domain>_<descriptive_slug>_vN/" in workflow
    assert "新的独立 study family 不再继承已耗尽的阶段前缀" in workflow
    assert "不拥有科学事实、当前 machine state 或冻结结果" in governance
    assert "A zero-Simulation source-first review" in skills["subjectevolution-git"]
    assert "Do not add `d1z_`" in skills["subjectevolution-git"]
    assert "Do not let branch names become permanent stage labels" in skills["subjectevolution-git"]
    assert "Branch name lifecycle" in workflow
    assert "hard budget=12" in workflow
    assert "LINEAGE CHECKPOINT" in workflow
    assert "12 commits" in skills["subjectevolution-git"]
    assert "branch is the default isolation mechanism" in skills["subjectevolution-git"].lower()
    assert "git worktree list --porcelain" in skills["subjectevolution-git"]
    assert "git worktree remove" in skills["subjectevolution-git"]
    assert "git worktree prune" in skills["subjectevolution-git"]
    assert "`/tmp/subjectevolution-*`" in skills["subjectevolution-git"]
    assert "Git **branch 是默认隔离机制**" in workflow
    assert "已 clean 且 HEAD 已包含于 `main`" in workflow
    assert "docs/history/GIT_LINEAGE_CHECKPOINT_2026-09-02.md" in workflow
    assert "Keep PROJECT_STATUS current, not historical" in skills["subjectevolution-docs"]
    assert "Keep governance regressions iteration-neutral" in skills["subjectevolution-docs"]
    assert "do not maintain an ever-growing current-path drift whitelist" in skills["subjectevolution-docs"]
    assert "历史 state regression 只冻结其历史" in governance
    assert "Never rerun a single-use/frozen experiment" in skills["subjectevolution-experiments"]
    assert "working budget" in skills["subjectevolution-size-governance"]
    assert "scripts/line_budget_policy.json" in skills["subjectevolution-size-governance"]


def test_testing_is_unique_test_tier_and_bounded_full_owner() -> None:
    text = _text("docs/TESTING.md")
    for tier in ("core", "research", "hardware", "all"):
        assert tier in text
    assert "scripts/test_tiers.py" in text
    assert "每次最多执行 1 个新 core batch" in text
    assert "complete=false" in text and "complete=true" in text
    assert "90s" in text
    assert "se-workspace patch replay" not in text
    assert "git cherry-pick" not in text


def test_project_status_is_current_state_not_result_ledger() -> None:
    text = _text("docs/PROJECT_STATUS.md")
    for tag in (
        "[MAIN-EXP]",
        "[BRANCH-EXP]",
        "[PARAM-EXP]",
        "[EVOLVE-ENV]",
        "[EVOLVE-SUBJECT]",
        "[ENGINEERING]",
        "[DOC-GOV]",
    ):
        assert tag in text
    assert "SG-11G4" in text
    assert "12b18282" in text
    # Full numerical narratives belong only to result ledgers.
    assert "0.5227381660993966" not in text
    assert "4008b10a9e143570" not in text
    assert "d4006acd0688e987" not in text


def test_scientific_issues_contains_only_active_questions() -> None:
    text = _text("docs/SCIENTIFIC_ISSUES.md")
    assert "## 2. 活动问题注册表" in text
    assert "SG-11" in text and "ENV-01" in text
    assert "G4 static recoding 已资格" in text
    assert "F1-v16～v17：selection identifiability" not in text
    assert "study SHA" not in text


def test_subject_vm_document_is_current_mechanism_not_stage_diary() -> None:
    text = _text("docs/PARTITIONED_SUBJECT_GRAPH_VM.md")
    assert "## 1. 架构决策" in text
    assert "## 13. 当前能力边界" in text
    assert "## 15. 文档边界" in text
    assert "docs/results/SUBJECT_VM_STAGE3C_RESULTS.md" in text
    assert "runtime score comparator 是 selection semantics 的唯一权威" in text
    assert "## T9 冻结" not in text
    assert "## T26" not in text


def test_thought_event_contract_keeps_research_design_without_result_diary() -> None:
    text = _text("docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md")
    for marker in (
        "统一 ThoughtEvent",
        "成本约束编码同态假设",
        "跨 seed/区域",
        "communication interface",
        "不增加独立 `RETHINK`",
        "统一 Subject Graph 能力实验合同",
    ):
        assert marker in text
    assert "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_ALIGNMENT.md" in text
    assert "## T15：真实周转物理成本尺度面板" not in text
    assert "## T29" not in text
    assert "8/8 source" not in text


def test_frozen_g0_g4_results_live_only_in_result_ledger() -> None:
    ledger = _text("docs/results/THOUGHT_EVENT_RESULTS.md")
    status = _text("docs/PROJECT_STATUS.md")
    thought = _text("docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md")
    for marker in ("## SG-11G0", "## SG-11G1", "## SG-11G2", "## SG-11G3", "## SG-11G4"):
        assert marker in ledger
    assert "0.5227381660993966" in ledger
    assert "0.5227381660993966" not in status
    assert "0.5227381660993966" not in thought


def test_replay_operator_commands_have_single_owner() -> None:
    docs = {
        "agents": _text("AGENTS.md"),
        "governance": _text("docs/PROJECT_GOVERNANCE.md"),
        "workflow": _text("docs/WORKFLOW_PROFILES.md"),
        "testing": _text("docs/TESTING.md"),
    }
    command = "se-workspace patch replay --project . --dry-run"
    owners = [name for name, text in docs.items() if command in text]
    assert owners == ["workflow"]
    assert "replay.py --dry-run" not in docs["agents"]
    assert "replay.py --dry-run" not in docs["governance"]


def test_bounded_full_parameters_have_single_owner() -> None:
    testing = _text("docs/TESTING.md")
    workflow = _text("docs/WORKFLOW_PROFILES.md")
    agents = _text("AGENTS.md")
    governance = _text("docs/PROJECT_GOVERNANCE.md")
    assert "每次最多执行 1 个新 core batch" in testing
    assert "每次最多执行 1 个新 core batch" not in workflow
    assert "每次最多执行 1 个新 core batch" not in agents
    assert "每次最多执行 1 个新 core batch" not in governance


def test_active_normative_documents_are_chinese_authoritative() -> None:
    required_markers = {
        "AGENTS.md": ("本文档适用于", "中文是活动规范文档的权威解释语言"),
        "docs/PROJECT_CHARTER.md": ("项目宪章", "项目使命"),
        "docs/PROJECT_GOVERNANCE.md": ("项目治理规则", "每轮治理检查"),
        "docs/ARCHITECTURE.md": ("当前架构", "职责与权威"),
        "docs/PARTITIONED_SUBJECT_GRAPH_VM.md": ("分区式 Subject Graph VM", "当前机制合同"),
        "docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md": ("ThoughtEvent、思维链与语言认知研究合同", "成本约束编码同态假设"),
        "docs/PROJECT_STATUS.md": ("当前项目状态", "类型化任务进度树"),
        "docs/SCIENTIFIC_ISSUES.md": ("当前科学问题", "活动问题注册表"),
        "docs/WORKFLOW_PROFILES.md": ("工作流档位", "验证等级"),
        "docs/TESTING.md": ("测试分层合同", "Bounded FULL"),
        "docs/results/SUBJECT_VM_STAGE3C_RESULTS.md": ("冻结结果台账", "当前冻结链"),
        "docs/results/THOUGHT_EVENT_RESULTS.md": ("ThoughtEvent 冻结结果台账", "T3：最小前向 ThoughtEvent recall"),
    }
    for relative, markers in required_markers.items():
        text = _text(relative)
        for marker in markers:
            assert marker in text, (relative, marker)


def test_alignment_directory_is_explicit_cross_iteration_direction_owner() -> None:
    readme = _text("docs/alignment/README.md")
    manifest = _text("state/governance_manifest.json")
    assert "跨迭代" in readme
    assert "docs/迭代" in readme
    assert "frozen" in readme.lower() or "冻结" in readme
    for relative in (
        "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md",
        "docs/alignment/THOUGHT_ATTRIBUTION_MAINLINE.md",
        "docs/alignment/ATTRIBUTION_PREDICTION_STAGE_BOUNDARY.md",
    ):
        assert relative in manifest
        assert (ROOT / relative).is_file()


def test_active_alignment_owners_are_iteration_neutral() -> None:
    manifest = json.loads(_text("state/governance_manifest.json"))
    alignment = manifest["alignment_authority"]
    paths = {
        *alignment["always_read"],
        *alignment["active_read"],
        *(path for rows in alignment["research_line_map"].values() for path in rows),
    }
    forbidden = (
        re.compile(r"\bv0\.\d+\b"),
        re.compile(r"(?i)\b(?:sha256|canonical_sha256|target_identity)\b"),
        re.compile(r"(?i)\b(?:fresh|formal|development)\s+(?:seed|panel|source|target)\b"),
        re.compile(r"\b\d+/\d+\b"),
        re.compile(r"\b[0-9a-f]{16,}\b"),
        re.compile(r"(?m)^#{2,4}\s+(?:SG-\d+|ATTR-[A-Z0-9]|PRED-[A-Z0-9]|Post-)"),
        # Current experiment/component labels are not durable alignment language.
        re.compile(r"(?i)\b(?:E6|ObjectiveItem|PRED-OA0|SUBJECT-NN)\b"),
        # Current phase labels and phase-specific plans are not durable alignment language.
        re.compile(r"(?i)\b(?:ATTR|PRED|SUBJECT)-[A-Z0-9-]*\d[A-Z0-9-]*\b"),
        re.compile(r"\b[PGT]\d+\b"),
        re.compile(r"(?m)^##\s+\d+\.\s+当前[^\n]*(?:阶段|任务|目标)"),
    )
    offenders = {}
    for relative in sorted(paths):
        text = _text(relative)
        hits = [pattern.pattern for pattern in forbidden if pattern.search(text)]
        if hits:
            offenders[relative] = hits
    assert offenders == {}


def test_historical_snapshots_remain_non_normative() -> None:
    for base, names in (
        ("docs/history/v0.153", ("PROJECT_CHARTER.md", "PROJECT_GOVERNANCE.md", "PARTITIONED_SUBJECT_GRAPH_VM.md")),
        ("docs/history/v0.147", ("ARCHITECTURE.md", "SCIENTIFIC_ISSUES.md", "PROJECT_STATUS.md")),
    ):
        for name in names:
            text = _text(f"{base}/{name}")
            assert text.startswith("# Historical")
            assert "non-normative" in text


def test_document_authority_matrix_is_only_in_governance() -> None:
    gov = _text("docs/PROJECT_GOVERNANCE.md")
    assert "| 内容 | 唯一权威位置 |" in gov
    assert "文档职责的唯一权威矩阵" in _text("AGENTS.md")
    # Other docs may carry small local reference tables, but must not declare a second global authority matrix.
    for relative in ("docs/WORKFLOW_PROFILES.md", "docs/TESTING.md", "docs/SCIENTIFIC_ISSUES.md"):
        assert "| 内容 | 唯一权威位置 |" not in _text(relative)


def test_retired_stage_documents_live_only_under_history() -> None:
    retired_roots = (
        "docs/GPU_FOUNDATION.md",
        "docs/IMPLEMENTATION_STATUS.md",
        "docs/NEXT_GPU_PHASE.md",
        "docs/CHECKPOINT_REPLAY_IMPLEMENTATION.md",
        "docs/CHECKPOINT_REPLAY_CONTROL_MATRIX_REPORT.md",
    )
    for relative in retired_roots:
        assert not (ROOT / relative).exists(), relative
    archived = (
        "docs/history/v0.4/GPU_FOUNDATION.md",
        "docs/history/v0.4/IMPLEMENTATION_STATUS.md",
        "docs/history/v0.4/NEXT_GPU_PHASE.md",
        "docs/history/v0.9/CHECKPOINT_REPLAY_IMPLEMENTATION.md",
        "docs/history/v0.9/CHECKPOINT_REPLAY_CONTROL_MATRIX_REPORT.md",
    )
    for relative in archived:
        text = _text(relative)
        assert text.startswith("# Historical")
        assert "non-normative" in text


def test_specialized_active_documents_do_not_claim_global_status_ownership() -> None:
    intervention = _text("docs/INTERVENTION_PROTOCOL.md")
    environment = _text("docs/ENVIRONMENT_OBJECT_PROCESS_OBSERVATION.md")
    knowledge = _text("docs/KNOWLEDGE_ARCHITECTURE.md")
    differentiation = _text("docs/DIFFERENTIATION_ARCHITECTURE_ASSESSMENT.md")
    assert "只定义 intervention taxonomy" in intervention
    assert "详细专项机制 owner" in environment
    assert "长期专项设计评估" in knowledge
    assert "长期专项架构评估" in differentiation
    for text in (intervention, environment, knowledge, differentiation):
        assert "| 内容 | 唯一权威位置 |" not in text
        assert "se-workspace patch replay --project . --dry-run" not in text
        assert "每次最多执行 1 个新 core batch" not in text


def test_intervention_protocol_does_not_recreate_global_experiment_governance() -> None:
    text = _text("docs/INTERVENTION_PROTOCOL.md")
    assert "类型化干预" in text
    assert "`scientific` 与 `entertainment`" in text
    assert "通用科学推断、probe 隔离" in text


def test_no_core_test_uses_non_normative_iteration_navigation_as_alignment_authority() -> None:
    legacy_paths = []
    for path in (ROOT / "docs" / "迭代").glob("*.md"):
        text = path.read_text(encoding="utf-8")
        if "LEGACY NAVIGATION / NON-NORMATIVE" in text:
            legacy_paths.append(path.relative_to(ROOT).as_posix())
    offenders = {}
    for test_path in (ROOT / "tests").glob("test_*.py"):
        text = test_path.read_text(encoding="utf-8")
        hits = [relative for relative in legacy_paths if relative in text]
        if hits:
            offenders[test_path.relative_to(ROOT).as_posix()] = hits
    assert offenders == {}


def test_workflow_validation_is_risk_based_and_hold_exploration_is_not_promotion() -> None:
    workflow = (ROOT / "docs/WORKFLOW_PROFILES.md").read_text(encoding="utf-8")
    testing = (ROOT / "docs/TESTING.md").read_text(encoding="utf-8")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    skill = (ROOT / ".agents/skills/subjectevolution-experiments/SKILL.md").read_text(encoding="utf-8")
    assert "EXPLORATION" in workflow and "branch-exp/" in workflow and "param-exp/" in workflow
    assert "一个 work unit 只选择**一个最终 authority profile**" in workflow
    assert "不产生 promotion 资格" in testing
    assert "不得为了记录分支进度而修改 canonical" in agents
    assert "Do not stack profiles mechanically" in skill
