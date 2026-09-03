# SubjectEvolution 当前项目状态
版本：**0.279.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与五个 canonical registry；本文件只给当前执行摘要，不维护冻结结果全文或历史迭代日志。

## 1. 当前主任务

active experiment：`ENGINEER_DEFAULT_OFF_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION`，状态为 **FULL validated / engineering accepted**。

v0.524 已接受 default-off `policy.subject_entity_targeted_movement_mediation_schema=disabled|current-observed-entity-targeted-move-social-v1`。它只在 ordinary policy 已采样 `MOVE_SOCIAL`、candidate route 有效且存在 stable target 时工作；target 必须同时 exact-match 当前 detected partner identity 与 live materialized world identity。missing/dead/remapped/self/not-current → `INVALID_TARGET`，不移动、不选 alternate、不 fallback 到 group direction。

valid target只把 movement bearing替换为 current direct/minimum-image bearing；co-located仍是 paid zero-translation attempt。ordinary movement/terrain/load/functional cost继续是唯一 debit owner。v1 与 `SUBJ-OM1` 互斥；没有 retained-ID GPS、nonlocal search、hidden genotype/lineage/fitness input、新 persistent/checkpoint state 或额外 GPU target search/host transfer。

最终 bounded FULL 在治理后新 fingerprint `81e7379d…9e4c` 上 **291 core files / 63/63 batches / 5 shards / 0 failure / 0 timeout / complete=true / passed=true**；durable report SHA=`17030404…ddc8`。版本 0.278.0→0.279.0，default-off `mvp_small` config identity与 genome width保持兼容。

## 2. 行数治理已统一

首轮 FULL 曾在30/63触发 package architecture：`runtime/sim.py` 再次贴近 `<2500` hard limit。没有提高阈值或删空行凑门；该旧 FULL lineage已作废。

现在由中央 `scripts/line_budget_policy.json` + G016 + `.agents/skills/subjectevolution-size-governance/SKILL.md` 统一治理源码与活动文档：historical hard limit只作最终 fail-closed，working budget更低且两者至少保留10% reserve；当前 accepted tree不得贴着 working budget。`sim.py` 的 step-support owner与 `knowledge/system.py` 的 outcome owner已真实拆分，PROJECT_STATUS/SCIENTIFIC_ISSUES等活动文档也删除了越权历史日记。G016当前全绿。

## 3. 科学 claim boundary 与下一 P0

engineering acceptance只证明通用 current-observed stable-address→locomotor-bearing substrate可安全存在。它**不证明**contact duration、heterotypic contact、reproduction candidacy、cross-structural joint birth、fitness、mate preference/search、Selection 或 V7。

下一唯一 P0：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCIENTIFIC_ACTIVATION_ESTIMAND_SOURCE_FIRST`。

该单元只允许 zero-Simulation source-first 审查 activation/observer estimand：分开 current detection、contact persistence、heterotypic local contact、reproduction eligibility/proposal/accepted intent 与 joint/cross-structural realization；不得用 hidden structure/genotype/lineage/fitness 或已知“正确 mate”选择 target，不调 movement/natal distance/cost、radius、density、population、mutation、joint economics或 effect gate。fresh panel须另行 prospective freeze；Selection/V7继续 HOLD。

## 4. 当前可复用能力与历史索引

R1/R2/R3、ObjectiveItem、ThoughtEvent、world-intent、two-parent heredity与natal-dispersal等能力的准确边界只查 `state/capability_registry.json`、`docs/results/` 与当前机制 owner；本文件不复制逐版本日志。

SG-11G4 与历史 commit `12b18282` 仅作为文档治理回归所需稳定索引锚点；完整冻结结论在结果台账。

Git/docs/experiment/size-governance project-local Skills、alignment authority迁移与2026-09-02 accepted-lineage checkpoint均已生效；历史治理审计见 `docs/history/GIT_LINEAGE_CHECKPOINT_2026-09-02.md`。

## 5. 类型化任务进度树

- **[EVOLVE-SUBJECT] accepted**：current-observed entity-targeted `MOVE_SOCIAL` shared-runtime substrate，0.279.0，FULL complete/passed。
- **[DOC-GOV] accepted**：central line-budget headroom、G016、size-governance Skill与 owner拆分治理；与机制在同一最终 tree 上通过 FULL。
- **[ENGINEERING] supporting accepted**：`SimulationStepSupportMixin` 与 `KnowledgeOutcomeMixin` 只恢复模块 ownership/headroom，不改变科学模型语义。
- **[MAIN-EXP] next**：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCIENTIFIC_ACTIVATION_ESTIMAND_SOURCE_FIRST`，zero-Simulation source-first only。
- **[BRANCH-EXP] none active**；**[PARAM-EXP] none active**；**[EVOLVE-ENV] none active**；Selection/V7 HOLD。

## 6. 交付边界

机制实现使用已冻结标题 `[EVOLVE-SUBJECT] cognition: add current-observed entity-targeted movement`；line-budget治理按已声明标题 `[DOC-GOV] governance: enforce line-budget headroom` 单独提交。最终 committed-byte validation后只允许 `ff-only` 推进 canonical `main`。
