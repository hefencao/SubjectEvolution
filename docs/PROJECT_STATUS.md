# SubjectEvolution 当前项目状态
版本：**0.279.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与五个 canonical registry；本文件只给当前执行摘要，不维护冻结结果全文或历史迭代日志。

## 1. 当前主任务

active experiment：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCIENTIFIC_ACTIVATION_ESTIMAND_SOURCE_FIRST`，状态为 **zero-Simulation source review complete / integration repair required / science blocked**。

v0.525 对 v0.524 accepted substrate 做 source-first activation/estimand 审查时发现更早的 shared-runtime integration defect：pure mediator 已正确生成 valid target 的 direct/minimum-image `direction_x/y`，但 Simulation wrapper 丢弃 modified `ActionIntentBatch`，只传播 modified resolution；后续 world mover 继续读取原 `intents.direction_x/y`。因此 invalid target 的 `INVALID_TARGET` 与 step-local accounting会生效，但 valid target steering **尚未真正进入物理位移**。

v0.524 的 bounded FULL（fingerprint `81e7379d…9e4c`，291 files / 63/63 / 0 failure / 0 timeout，report SHA `17030404…ddc8`）不被删除或重写：它仍证明当时 tree 对当时测试合同全绿。修正的是 capability claim——旧合同缺少一个真实 `Simulation.step()` valid-target displacement regression，因此 engineering substrate 当前降级为 `REPAIR_REQUIRED`，不能进入 science。

下一唯一 P0：`REPAIR_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_INTENT_PROPAGATION_ENGINEERING`。repair 必须传播 mediator-modified intents 到 world movement，并新增真实 step-level target-bearing displacement regression；shared runtime 修改后重新跑 mandatory FULL。repair accepted 后还要重新立 zero-Simulation scientific activation/observer contract，不能直接启动 panel。Selection/V7继续 HOLD。

## 2. 行数治理已统一

首轮 FULL 曾在30/63触发 package architecture：`runtime/sim.py` 再次贴近 `<2500` hard limit。没有提高阈值或删空行凑门；该旧 FULL lineage已作废。

现在由中央 `scripts/line_budget_policy.json` + G016 + `.agents/skills/subjectevolution-size-governance/SKILL.md` 统一治理源码与活动文档：historical hard limit只作最终 fail-closed，working budget更低且两者至少保留10% reserve；当前 accepted tree不得贴着 working budget。`sim.py` 的 step-support owner与 `knowledge/system.py` 的 outcome owner已真实拆分，PROJECT_STATUS/SCIENTIFIC_ISSUES等活动文档也删除了越权历史日记。G016当前全绿。

## 3. 科学 claim boundary 与下一 P0

v0.524 的 FULL compatibility 证据仍保留，但最新 source-first review 已证明 end-to-end valid-target steering 尚未闭合，因此不能把该 component 视为 science-ready。当前只允许先修 integration seam；contact duration、heterotypic contact、reproduction candidacy、cross-structural joint birth、fitness、mate preference/search、Selection 与 V7 都没有资格。

下一唯一 P0：`REPAIR_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_INTENT_PROPAGATION_ENGINEERING`。该工程单元不得改变 target selection、locality、movement/reproduction 参数或 scientific gate；修复后必须重新完成 mandatory FULL，再另立 zero-Simulation activation/observer contract。

## 4. 当前可复用能力与历史索引

R1/R2/R3、ObjectiveItem、ThoughtEvent、world-intent、two-parent heredity与natal-dispersal等能力的准确边界只查 `state/capability_registry.json`、`docs/results/` 与当前机制 owner；本文件不复制逐版本日志。

SG-11G4 与历史 commit `12b18282` 仅作为文档治理回归所需稳定索引锚点；完整冻结结论在结果台账。

Git/docs/experiment/size-governance project-local Skills、alignment authority迁移与2026-09-02 accepted-lineage checkpoint均已生效；历史治理审计见 `docs/history/GIT_LINEAGE_CHECKPOINT_2026-09-02.md`。

## 5. 类型化任务进度树

- **[EVOLVE-SUBJECT] historical accepted tree / claim corrected**：0.279.0 与当时 FULL 仍成立，但 entity-targeted valid bearing 的 end-to-end world propagation 后续被 source review 发现缺口，当前 capability 为 `REPAIR_REQUIRED`。
- **[DOC-GOV] accepted**：central line-budget headroom、G016、size-governance Skill与 owner拆分治理继续有效。
- **[MAIN-EXP] complete**：v0.525 zero-Simulation activation/estimand review 已 fail-closed 定位 integration defect，没有运行 science。
- **[ENGINEERING] next**：`REPAIR_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_INTENT_PROPAGATION_ENGINEERING`，要求 real `Simulation.step()` valid-target displacement regression + mandatory FULL。
- **[BRANCH-EXP] none active**；**[PARAM-EXP] none active**；**[EVOLVE-ENV] none active**；Selection/V7 HOLD。

## 6. 交付边界

当前 review 使用已冻结标题 `[MAIN-EXP] cognition: review entity-targeted movement activation estimand`。本 commit 只记录 source-bound defect 与 machine-state reroute，不修 runtime。commit 后只允许 `ff-only` 推进 canonical `main`；随后新的 engineering repair 必须重新声明独立标题与 branch。
