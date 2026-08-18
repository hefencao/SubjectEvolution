# PRED-PFE0 historical prediction-failure evidence owner / source audit

## Observation

PRED-LRQ0 已证明 predictor / solver 可用部分 latent ThoughtEvent token 经同一 Shared Recall owner 选择 strict-prior 历史事件，但当前被选 event 只能返回历史 token；深预测仍无法读取“当时预测了什么、实际发生什么、误差是什么、物理执行为何失败”。如果另建 prediction memory，会复制已有 event identity 与 retention owner。

## Existing owners

1. `settle_predictions()` 已在 ordinary `ObjectiveEvent.event_id` 上产生 exact `prediction_values / realized_values / error_values / commitment_action_id / commitment_serial`；
2. `SubjectVMTraceStorage` 随同一个 event id 已保存 `success / failure_reason / objective_delta / resource delta / internal-resource delta / energy_cost`；
3. `SubjectVMThoughtEventArena` 与 trace 使用相同 action-event identity；PRED-LRQ0 已能选择该 ThoughtEvent；
4. realized 21D Objective-Fact 可由 trace 已有 raw physical fields exact 重建；无需重复存储；
5. prediction owner 只保留 latest settled error，因此缺少 historical prediction/error retention。

## Smallest missing route

不新增 memory owner。把 prediction settlement 作为 **existing trace event sidecar**：仅历史化 settlement identity、exact predicted 21D 与 clipped error 21D；realized/failure 继续由 existing trace fields 提供。Shared Recall 仍只负责 event selection；随后按同一 event id 只读 sidecar。

新 trace schema 必须向后兼容：旧 v10 checkpoint 恢复时 prediction sidecar 全零/invalid，不伪造历史 evidence。Prediction disabled 时不分配 sidecar arrays。

## Admission boundary

- mechanism kind: `route`
- unexplained observation: `EVID-PRED-LRQ0-DEVELOPMENT` 只资格 historical ThoughtEvent selection/read，不提供 historical prediction outcome evidence；
- existing mechanisms inadequate reason: settlement 数据存在但只有 latest dynamic owner，trace event 缺 prediction/error historical sidecar；
- 不准入 prediction-specific memory、semantic failure ontology、Goal/Q/value/planner、cognitive microsteps 或 branch-specific selector。
