# SubjectEvolution 当前项目状态
版本：**0.289.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前engineering branch摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`REPAIR_SUBJECT_VM_OBJECTIVE_ITEM_DEAD_TARGET_LIFECYCLE` 已在engineering branch实现0.289.0：新增focused **2/2**、working-set file **15/15 PASS**；historical baseline exact F1 seed5201从修复前phase80 invariant恢复为 **192/192 COMPLETE**。

## 2. 当前接受边界
0.289.0 repair correctness已经bounded FULL验证并作为engineering unit accepted，但尚未进入canonical main。v0.651已经独立canonical了第二个shared blocker：catalog-empty epistemic local payload id被legacy cultural-root diagnostic误当KnowledgeCatalog id。

因此当前仍缺：第二repair、readback-composed F1完整replay、runtime-request pipeline re-preflight，以及0.290.0组合树自己的bounded FULL。

## 3. 下一动作
唯一P0：`REPAIR_EPISTEMIC_LEGACY_CULTURAL_ROOT_DIAGNOSTIC_NAMESPACE`。该repair保持独立commit，最终工程版本推进到0.290.0。两项repair的最终树全部验证通过后才ff-only进入main；fresh runtime-request family继续HOLD。

## 4. 类型化任务进度树
- `[MAIN-EXP]`：v0.651 namespace source-first review 已 canonical；fresh runtime-request panel仍HOLD。
- `[ENGINEERING]`：0.289.0 ObjectiveItem dead-target lifecycle repair自身FULL已63/63通过并engineering-accepted；main promotion延后，当前转入独立epistemic diagnostic repair。
- `[EVOLVE-SUBJECT]`：当前无独立活动机制变更；不得把本次correctness repair解释为新的认知能力。
- `[EVOLVE-ENV]`：当前无活动环境语义变更。
- `[BRANCH-EXP]`：当前无待promotion的竞争探索分支。
- `[PARAM-EXP]`：当前无参数探索分支。
- `[DOC-GOV]`：当前无独立治理改造；文档只随上述活动单元原子更新。
