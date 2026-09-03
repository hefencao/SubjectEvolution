# SubjectEvolution 当前项目状态
版本：**0.279.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与五个 canonical registry；本文件只给当前执行摘要，不维护冻结结果全文或历史迭代日志。

## 1. 当前主任务

active experiment：`ENGINEER_DEFAULT_OFF_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION`，状态为 **FULL validated / engineering accepted**。

v0.524 已接受 default-off `policy.subject_entity_targeted_movement_mediation_schema=disabled|current-observed-entity-targeted-move-social-v1`。只在 ordinary policy 已采样 `MOVE_SOCIAL`、candidate route有效且 stable target exact-match current detected partner + live world identity 时工作；invalid/self/dead/remapped/not-current → `INVALID_TARGET`，无 alternate/group fallback。valid target只改 direct/minimum-image bearing；co-located仍是 paid attempt；ordinary movement cost保持唯一 owner，v1 与 SUBJ-OM1互斥。

最终 bounded FULL fingerprint=`81e7379d…9e4c`：**291 core files / 63/63 batches / 5 shards / 0 failure / 0 timeout / complete=true / passed=true**；durable report SHA=`17030404…ddc8`。版本0.278.0→0.279.0，default-off config identity、genome width、checkpoint/persistent state与CPU/GPU common-host边界保持。

首轮 FULL 曾因 `runtime/sim.py` 超过 package hard gate fail-closed；本机制 commit 不提高阈值，而是把 step-support职责拆到 `SimulationStepSupportMixin` 后从新 fingerprint重新完成FULL。统一 line-budget/Skill治理作为紧随其后的独立 `[DOC-GOV]` commit收口。

## 2. 科学 claim boundary 与下一 P0

engineering acceptance不证明 contact duration、heterotypic contact、reproduction candidacy、cross-structural joint birth、fitness、mate preference/search、Selection 或 V7。

下一唯一 P0：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCIENTIFIC_ACTIVATION_ESTIMAND_SOURCE_FIRST`。只允许 zero-Simulation source-first activation/observer estimand review；不注入 hidden structure/genotype/lineage/fitness 或“正确 mate”答案，不调 movement/natal distance/cost、radius、density、population、mutation、joint economics或 effect gate；fresh panel须另立 prospective prereg。Selection/V7继续 HOLD。

## 3. 当前可复用能力与历史索引

R1/R2/R3、ObjectiveItem、ThoughtEvent、world-intent、two-parent heredity与natal-dispersal等准确边界只查 `state/capability_registry.json`、`docs/results/` 与机制 owner。SG-11G4 与历史 commit `12b18282` 仅作稳定索引锚点。

## 4. 类型化任务进度树

- **[EVOLVE-SUBJECT] accepted**：current-observed entity-targeted `MOVE_SOCIAL` substrate，0.279.0，FULL complete/passed。
- **[ENGINEERING] supporting accepted**：`SimulationStepSupportMixin` 只恢复模块拆分，不改变科学语义。
- **[DOC-GOV] next in same promotion unit**：统一 line-budget headroom与治理 Skill。
- **[MAIN-EXP] next**：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCIENTIFIC_ACTIVATION_ESTIMAND_SOURCE_FIRST`，zero-Simulation source-first only。
- **[BRANCH-EXP] none active**；**[PARAM-EXP] none active**；**[EVOLVE-ENV] none active**；Selection/V7 HOLD。

## 5. 交付边界

本 commit使用已冻结标题 `[EVOLVE-SUBJECT] cognition: add current-observed entity-targeted movement`；完成紧随其后的 `[DOC-GOV] governance: enforce line-budget headroom` 后，对最终 tip做 committed-byte/full-resume验证并只允许 `ff-only` 推进 canonical `main`。
