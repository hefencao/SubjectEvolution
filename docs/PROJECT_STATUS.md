# SubjectEvolution 当前项目状态
版本：**0.282.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。

## 1. 当前主任务

active experiment：`ENGINEER_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_MUTATION_SAMPLER_DEFAULT_OFF`，状态为 **default-off shared implementation accepted / mandatory FULL complete**。

固定标题：`[EVOLVE-SUBJECT] cognition: add schema-factorized input address mutation sampler`。

## 2. implementation scope

已实现准入的最小 default-off 机制：

- production-owned configured-ABI factorized input descriptor，最终 exact resolve 到现有 flat port；
- topology config 新增显式 `legacy-flat-v1` / `schema-factorized-tree-v1` proposal schema 与独立 disable probability；
- legacy flat 继续 default，并保持历史 stream `90/91/92/93`；
- factorized proposal 只在显式 schema 下使用 isolated deterministic `700+` streams；
- storage/checkpoint/recombination flat `node_input_port` genotype 不变；
- local-retarget / latent factorized genotype 未实现；production q 未选择。

## 3. engineering acceptance evidence

- new sampler + SG-06A/trace/NGLK：**24/24 PASS**；
- unified F1/recombination/two-parent ABI：**45/45 PASS**；
- legacy config identity/checkpoint：**6/6 PASS**；
- current unified descriptor：**462/462 exact bijection**；
- G016：**18 governed files PASS**；
- mandatory core FULL：**292 files / 63/63 batches / 5 shards / 0 failure / 0 timeout，complete=true，passed=true**；
- FULL source fingerprint：`15324ef6c6ad524aa95ebd65a690efadba3e049b49aabd6ffffe6bed5ceca550`；
- external FULL report SHA：`846bbe9cb34b5edfb2db186ced210f80cbf886342c5ca4f49bef17693c7d3cf2`。

治理单元 `4d430a49` 已先将工程 epoch 推进到 `0.281.0`；因此本实现相对新 canonical baseline `0.281.0` 推进到 **`0.282.0`**。

## 4. 当前唯一 P0

`REVIEW_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_MUTATION_PRODUCTION_ACTIVATION_SOURCE_FIRST`

zero-Simulation/source-first：先审 production activation 与独立 pruning/disable probability 的通用 authority。不得从 MOVE_SOCIAL/currentness/address-hit/contact/fitness 命中率反推 q；若没有 task-neutral authority，就保持 q 未选择并转 mechanical parameter-authority preflight。fresh ecological supply、Selection/V7 继续 HOLD。

## 5. 验证治理

workflow 已切换为 risk-based：accepted work unit 只跑一个最终 authority profile，不再机械叠加 focused + PARAMETER/DOCS + 全量 state tests；`tests/test_state_governance.py` 全量只在治理实现/schema/current-state contract 改变时触发。

明确 HOLD 的 `branch-exp/param-exp/` 可使用 branch-gated `EXPLORATION` profile，仅验证继续探索所需 surface；promotion 时重新按真实 impact 验收。G006 也已禁止把 `.validation/` 临时缓存登记为 durable evidence。

## 6. frozen science boundary

本轮 scientific Simulation/fresh supply=`0`。v0.531 contact negative、fresh422 fixed-profile formal、v0.552 low-identifiability、v0.553 width coupling、v0.554 sampler preflight 与 v0.555 mechanism admission均保持。factorized sampler尚未被 production science 激活；Selection/V7继续HOLD。

## 7. 类型化任务进度树

- **[EVOLVE-SUBJECT] complete**：default-off schema-factorized input-address mutation sampler，FULL accepted。
- **[MAIN-EXP] complete**：v0.553 width coupling、v0.554 candidate preflight、v0.555 mechanism admission。
- **[MAIN-EXP] next**：`REVIEW_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_MUTATION_PRODUCTION_ACTIVATION_SOURCE_FIRST`；仍是 zero-Simulation source-first，不是 fresh scientific execution。
- **[DOC-GOV] complete**：`4d430a49` risk-based validation workflow。
- **[ENGINEERING] no separate semantic-preserving unit**；**[EVOLVE-ENV] none**；**[BRANCH-EXP] none active**；**[PARAM-EXP] none active**。

## 8. 行数治理与稳定回归锚点

中央 `scripts/line_budget_policy.json` + G016 + `.agents/skills/subjectevolution-size-governance/SKILL.md` 持续生效；历史稳定索引 `SG-11G4` 与 commit `12b18282` 仅作文档治理回归锚点。

## 9. Git 收口

本单元 mandatory FULL 已 complete+passed；只补外部 report path/SHA 与 docs/state acceptance metadata，不重跑 FULL。governance check通过后按固定标题提交，并 ff-only 推进 canonical main。
