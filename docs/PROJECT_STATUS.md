# SubjectEvolution 当前项目状态
版本：**0.280.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。

## 1. 当前主任务

active experiment：`REPAIR_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_INTENT_PROPAGATION_ENGINEERING`，状态为 **FULL validated / repair accepted**。

v0.525 source-first review 发现 v0.524 pure mediator 的 modified intents 没有进入真实 world movement。v0.526 只修这一条 integration seam：wrapper 返回 `(mediated_intents, mediated_resolutions)`，`Simulation.step()` 在 resolver 后重新绑定两者，后续 residual/objective/world movement 共享同一 mediated intents。

真实 CPU `Simulation.step()` regression 故意设置 ordinary `MOVE_SOCIAL=+Y`、current target bearing=`+X`，并同时断言 mediated `last_intents`、`vx/vy` 与 world position 全部走 +X。相关 focused chain **41/41 PASS**。

mandatory bounded FULL 最终为 **291 core files / 63/63 batches / 5 shards / 0 failure / 0 timeout / complete=true / passed=true**，source/test fingerprint=`ce300314…eb99d`，durable report SHA=`4f6336b2…f8dc7d9`。版本 0.279.0→0.280.0。

## 2. 修复没有扩张模型语义

仍保持 ordinary sampled Action authority、candidate-route Action equality、current-detected/live stable identity、`INVALID_TARGET` no-fallback、minimum-image bearing、ordinary movement/terrain/load/functional cost、SUBJ-OM1互斥、default-off config identity、checkpoint/GPU边界。没有 hidden genotype/lineage/fitness/mate selector、retained-ID GPS、nonlocal search，也没有修改 movement/locality/reproduction参数。

## 3. 科学 claim boundary 与下一 P0

本次 acceptance 只关闭 **valid target bearing 没有进入物理 movement** 的工程缺口；它不证明 natural target-bearing supply 足够、contact persistence、heterotypic contact、reproduction candidacy、cross-structural birth或 fitness 改善。工程测试中的一次 `Simulation.step()` 是 test-owned regression，不是 scientific run。

下一唯一 P0：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCIENTIFIC_ACTIVATION_ESTIMAND_V2_SOURCE_FIRST`。只允许 zero-Simulation source-first review，重新冻结 natural candidate supply、sampled Action compatibility、same-tick current detection、steering exposure、contact persistence、heterotypic contact与 reproduction downstream observer/estimand；fresh panel仍需后续独立 prereg。Selection/V7继续 HOLD。

## 4. 行数治理

中央 `scripts/line_budget_policy.json` + G016 + `.agents/skills/subjectevolution-size-governance/SKILL.md` 继续生效；working budget 与 historical hard limit 分层并保留 headroom，本轮没有回退到贴线治理。

历史稳定索引 `SG-11G4` 与 commit `12b18282` 仅作为文档治理回归锚点；冻结结果仍由 canonical ledgers/results owner 维护。

## 5. 类型化任务进度树

- **[ENGINEERING] accepted**：0.280.0 current-observed entity-targeted movement intent propagation repair，FULL complete/passed。
- **[EVOLVE-SUBJECT] historical substrate**：v0.524 default-off entity-targeted movement语义保留；v0.525记录其端到端缺口，v0.526已修复。
- **[DOC-GOV] active**：G016 line-budget headroom治理继续全局生效。
- **[MAIN-EXP] next**：V2 zero-Simulation scientific activation/observer estimand review。
- **[BRANCH-EXP] none active**；**[PARAM-EXP] none active**；**[EVOLVE-ENV] none active**；Selection/V7 HOLD。

## 6. Git 收口

本单元固定标题：`[ENGINEERING] cognition: repair entity-targeted movement intent propagation`。最终 acceptance state 与 committed bytes 复验通过后，只允许 `ff-only` 推进 canonical `main`。
