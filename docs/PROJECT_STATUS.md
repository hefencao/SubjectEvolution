# SubjectEvolution 当前项目状态
版本：**0.288.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`PREFLIGHT_POST_86D_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_PANEL_PIPELINE` 已完成但**被shared lifecycle blocker截断**：12/12 source facts + 12/12 mechanical contracts，4/4 focused PASS；没有fresh execution。

## 2. blocker是什么
- fixed development seed5201的原始 exact F1 在phase-step **80**触发 `working-set objective-item target identity is stale`。
- 同seed叠加已接受packet+ingress+readback composition后在phase-step **66**触发同一类 invariant。
- 两次全部stale ObjectiveItem target都exact属于**同一world step刚死亡的stable `(entity_id, subject_id)`**；baseline也失败，因此不是readback导致。
- composed轨迹在阻断前尚未出现first joint readback newborn，所以不能把缺request解释为negative。

## 3. 根因
`_expire_objective_items()`已经会在working-set refresh时删除dead target并级联parent-missing descendants；但world death发生在step末端，`SubjectVMRuntime.release_deaths()`当前只清死亡owner自己的row。其他存活owner要到下一次refresh才会清dead target，而validation在本step结束立即运行，因此先捕获stale identity。

不能通过换seed、关闭validation或放宽invariant解决；那会允许死亡/slot复用身份污染后续实验。

## 4. 下一动作
唯一P0：`REVIEW_SUBJECT_VM_OBJECTIVE_ITEM_DEAD_TARGET_LIFECYCLE_REPAIR_SOURCE_FIRST`。先冻结通用stable-identity death invalidation修复边界；implementation必须独立 `[ENGINEERING]`、版本前进并做bounded FULL。修复后回到同一个v0.648 runtime-request pipeline重新preflight，fresh family仍后置。
