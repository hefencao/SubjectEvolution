# Subject-NN World-Intent neutral target-switch observer

状态：**RECORDING_ONLY_OBSERVER；无主体能力资格结论。**

## 冻结合同

- panel: `SUBJECT-NN-WORLD-INTENT-OBJECTIVE-ITEM-EXPOSURE`
- seeds: `92001..92016`（16 个）
- horizon: 256 ticks；24 initial entities；max 64
- SubjectVM: ObjectiveItem input width 74，capacity 4，reference ports `(6,7,19,21)`，R4 `K=2`，ThoughtEvent capacity 64 / retention 48
- graph: seeded role-neutral Bernoulli expression 与 uniform bounded ports/edges
- observer: `studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_target_switch.py`

## 结果

| 量 | 数值 |
|---|---:|
| identity-bound ordinary targeted candidates | 1172 |
| targeted candidates kept unjoinable | 1 |
| identity-bound targeted failures | 79 |
| seeds with targeted failure | 3 (`92004`, `92005`, `92016`) |
| same stable proposer → later different non-zero target | 0 |
| later target-switch success | 0 |

原始 report 仍保留所有 candidate、empty/silent、failure、stale/ambiguous、eviction、parent-drop 与无法 join 记录；统计没有修改 SubjectVM/world，也没有把 observer 分类反馈给主体。稳定 proposer 只由唯一 `intent_id → ObjectiveEvent.entity_id` 关系获得，不能从 dense row 或 owner row 猜测。

## 解释边界

零 target-switch 是当前固定有限 substrate 的 exposure/owner/identifiability 观察，不是自然 `X/Y→A→B` 的失败资格，不是 Goal/value/selection/learning negative，也不是调参或加入专用 operator 的理由。既有窄实现继续作为 fallback/control/对照。
