# SubjectEvolution 当前项目状态
版本：**0.288.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`REVIEW_SUBJECT_VM_OBJECTIVE_ITEM_DEAD_TARGET_LIFECYCLE_REPAIR_SOURCE_FIRST` 已完成：**14/14 source facts + 25/25 contracts，4/4 focused PASS**。v0.649发现的same-step dead-target blocker已定位到shared SubjectVM death lifecycle，而不是readback/F1特例。

## 2. 选定修复
- owner：`SubjectVMEntityRelationWorkingSetOwner`；它已经唯一拥有ObjectiveItem tree、stable target sidecar与drop accounting。
- trigger：`SubjectVMRuntime.release_deaths()`已有本次death的stable `(entity_id, subject_id)`。
- 顺序：先清死亡owner自己的row，再在其余valid ObjectiveItems中删除exact dead-target root，并按既有parent-missing语义级联descendants。
- 不rebind；不运行retention expiry；普通retained entity-reference策略不变；`validate_owners()`继续fail-closed。

## 3. 工程边界
这是保持现有科学语义的runtime correctness repair，因此下一提交类型是 `[ENGINEERING]`，不是新Subject机制。checkpoint/storage schema不变；readback0.5/0.8、mutation/cost、selection/value均不变。

版本必须 **0.288.0 → 0.289.0**；accepted shared runtime最终需要bounded FULL complete=true/passed=true。

## 4. 下一动作
唯一P0：`REPAIR_SUBJECT_VM_OBJECTIVE_ITEM_DEAD_TARGET_LIFECYCLE`。focused先覆盖dead root、parent cascade、unrelated live target、stable pair与runtime release；再重跑v0.649 baseline/composed F1 development replay。FULL接受后回到同一runtime-request pipeline重新preflight，fresh family仍不授权。
