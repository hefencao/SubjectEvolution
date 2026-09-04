# SubjectEvolution 当前项目状态
版本：**0.281.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。

## 1. 当前主任务

active experiment：`REVIEW_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_SAMPLER_MECHANISM_ADMISSION`，状态为 **tree-local maximum-entropy proposal mechanism admitted / default-off engineering next**。

v0.555严格 `Simulation=0 / world step=0 / fresh science=0`，没有shared runtime/config修改，也没有选择production disable q。

## 2. decisive architecture result

v0.554的schema-tree 682.67× leaf probability skew不能简单要求“修成leaf-uniform”：在固定归一化proposal mass下，新增positive leaf与所有旧leaf绝对概率完全不变本身不可兼得。

因此合法扩展不变量改为 **subtree-local mass preservation**：扩展一个schema subtree，只在该subtree自身mass内重分配，不能稀释无关siblings。

在canonical schema node内，不读取task/value/fitness时，siblings唯一role-neutral authority是permutation symmetry；equal-child因此是局部maximum-entropy measure。leaf skew解释为结构路径specificity prior，而非task importance。

## 3. mechanism admission

准入 default-off shared engineering：

- production-owned factorized input-address descriptor；
- descriptor与现有flat port exact bijection；
- tree-local sibling-symmetric global proposal；
- explicit width-independent disable/pruning probability；
- legacy flat保持default/exact compatibility。

不准入 local-retarget、latent factorized genotype、fixed family weights或task weighting。production q仍未选择。

## 4. tracked identity

`studies/cognition_subject_vm_schema_factorized_input_address_sampler_mechanism_review_v1/review.json`

- canonical=`5cec45d32e8be4c080f497202ca205908d07737a791174362dcbf94933b9f1b9`；
- file SHA=`89f7e0f196430b310c6a6c7bbbc04155d9d1f937a380ce213f8a5556aeb7fd3c`；
- focused=`4/4 PASS`。

## 5. 下一唯一 P0

`ENGINEER_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_MUTATION_SAMPLER_DEFAULT_OFF`

shared Subject/heredity implementation：new sampler必须default-off，旧random/flat behavior保持；descriptor必须config-derived/semantic-blind/bijective；shared change需version bump与bounded FULL。engineering本身不运行fresh science。

## 6. frozen science boundary

fresh422 fixed-profile formal、v0.531 contact negative、v0.551 genesis、v0.552 budget identifiability、v0.553 width coupling与v0.554 candidate-class preflight均保持。v0.555只准入generic mutation representation机制，不证明world/contact/fitness benefit，也不授权fresh supply、Selection或V7。

## 7. 类型化任务进度树

- **[MAIN-EXP] complete**：v0.553 general input-address geometry；v0.554 schema-tree mechanical preflight；v0.555 mechanism admission。
- **[EVOLVE-SUBJECT] next**：default-off schema-factorized input-address mutation sampler engineering。
- **[ENGINEERING] shared semantic implementation由EVOLVE-SUBJECT承担**；**[EVOLVE-ENV] none**；**[BRANCH-EXP] none active**；**[PARAM-EXP] none active**；**[DOC-GOV] active**：G016持续生效。

## 8. 验证治理与行数治理

验证流程已改为 risk-based：明确 HOLD 的 `branch-exp/param-exp/` 使用 branch-gated `EXPLORATION` profile，仅验证继续探索所需的 focused surface，禁止 canonical status/state/version churn；决定 PROMOTE 后重新按真实 impact 验收。accepted work unit 只跑一个最终 authority profile，不再机械叠加 focused + PARAMETER/DOCS + 全量 state tests；`tests/test_state_governance.py` 全量只在治理实现/schema/current-state contract 变化时触发。
同时清理了 9 条历史 evidence 对临时 `.validation/FULL_TEST_REPORT.json` 的 durable-artifact 引用；G006 以后禁止把 `.validation/` 缓存登记成永久证据。需要长期引用 FULL 时记录外部报告路径+SHA/identity，避免新 checkout/worktree 被旧缓存文件阻断。

中央 `scripts/line_budget_policy.json` + G016 + `.agents/skills/subjectevolution-size-governance/SKILL.md` 持续生效；历史稳定索引 `SG-11G4` 与 commit `12b18282` 仅作文档治理回归锚点。

## 9. Git 收口

当前治理单元固定标题：`[DOC-GOV] workflow: make validation risk-based for exploratory checkpoints`。它不改变v0.555科学结论或下一engineering职责；治理提交canonical后继续 `ENGINEER_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_MUTATION_SAMPLER_DEFAULT_OFF`。
