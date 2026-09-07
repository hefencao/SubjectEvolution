# SubjectEvolution 当前项目状态
版本：**0.290.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留会改变当前决策的紧凑摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
v0.825 已完成 compositional Knowledge 的 **D donor source-health runner readiness source-first审查**：**26/26 source facts、8/8 focused tests PASS，0 Simulation、0 `Simulation.step()`、0 fresh science、0 shared-runtime change**，canonical `810a0359…`。

review纠正了一个假阻断并找到一个真实可识别性缺口：24-tick entity-reference retention在旧target真实world remap后不会阻塞heldout，新4个identity下一refresh即可占槽；真正的问题是production `partner_samples=4`为普通随机local draws，单activation可能重复/漏target，且之后还有channel loss/noisy partner energy。固定机械counterexample `seed=1,tick=0` 的4次draw为`[101,101,102,101]`，因此one-action heldout不能假定4-way role surface天然可评估。

## 2. 当前接受边界
future D顶层typing从v0.824的六类扩展为 **D0R + D0P/D0A/D0B/D0C/D1/D2**。`D0R_HELDOUT_READOUT_NOT_EVALUABLE`专门承接pre/post/cut heldout observation/working-set support不足；source仍留在prospective denominator，禁止replacement、extension或forced reference。正确internal candidate但未经ordinary policy→world形成正确one-shot outcome，仍不算D competence。

v0.304可复用real `Simulation.step()`、raw intent/resolution与feedback-write-cut runner mechanics，但它显式`randomize_graph_structure()`，所以不能成为v0.823 empty-graph U0 source authority。future F raw还必须保存实际`partner_entity_id/mask/noisy energy-ratio`，不得把设计cue值当作主体实际观察。

## 3. 下一动作
下一唯一P0：`PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_WORLD_TRAINING_RUNNER_PIPELINE`。

只做nonfresh development runner/pipeline：U0 empty graph→ordinary p=.01 topology；real `Simulation.step()`；不force Action/candidate；training仅以实际candidate-route SHARE settlement形成Learning history；四个training target identity持续、episode只轮换role-neutral cue/private capacity；heldout换全新identity；pre/post/cut one-action readout保存actual ordinary observation surface并加入D0R。若one-shot heldout support本身太稀疏，停止并返回readout/fixture design，不选fresh family/H/support floor，也不通过partner-sample/capacity/seed rescue。

## 4. 类型化任务进度树
- `[MAIN-EXP]`：v0.825 runner readiness审查完成；下一步nonfresh real-world D runner/pipeline preflight。
- `[ENGINEERING]`：无shared runtime修改；版本仍0.290.0。
- `[EVOLVE-SUBJECT]`：无新认知机制准入；U0 source与assisted instrument继续严格分离。
- `[EVOLVE-ENV]`：无shared环境语义变更；E/F hidden fixture仍是controlled study physics。
- `[BRANCH-EXP]` / `[PARAM-EXP]`：无新竞争探索。
- `[DOC-GOV]`：无治理规则变更。
