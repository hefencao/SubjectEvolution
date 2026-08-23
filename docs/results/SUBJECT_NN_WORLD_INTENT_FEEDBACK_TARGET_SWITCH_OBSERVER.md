# Subject-NN World-Intent neutral feedback target-switch paired observer

状态：**RECORDING_ONLY_OBSERVER；无主体能力资格结论。**

## 冻结合同

- treatment study: `SUBJECT-NN-WORLD-INTENT-FEEDBACK-TARGET-SWITCH`
- control study: `SUBJECT-NN-WORLD-INTENT-OBJECTIVE-ITEM-EXPOSURE`
- paired seeds: `92001..92016`（16 个）；horizon 256 ticks；24 initial entities；max 64
- treatment input schema: `objective-entity-relation-objective-item-feedback-input-ports-v1`，width 86
- control input schema: `objective-entity-relation-objective-item-input-ports-v1`，width 74
- ObjectiveItem capacity 4；reference ports `(6,7,19,21)`；R4 `K=2`；ThoughtEvent capacity 64 / retention 48
- graph/world: existing seeded role-neutral Bernoulli graph and ordinary world owners；没有主体/世界答案注入
- observer: `studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_target_switch.py`

## 结果

| 量 | width-74 control | width-86 neutral feedback |
|---|---:|---:|
| identity-bound ordinary targeted candidates | 1172 | 786 |
| targeted candidates kept unjoinable | 1 | 0 |
| identity-bound targeted failures | 79 | 84 |
| same stable proposer → later different non-zero target | 0 | 0 |
| later target-switch success | 0 | 0 |

feedback treatment 的 ObjectiveItem parent provenance 计数为 375 candidate rows、316 residual rows；这些只是结构暴露计数，不是比较/winner/Goal。两组都保留空、静默、失败、stale、ambiguous、eviction、parent-drop 与无法 join 记录；observer 没有向 SubjectVM、world、policy、arbitration、settlement 或 learning 回流。

## 解释边界

把 v0.237 的 `present/success/age` 中性 feedback context 接入后，固定 panel 仍未出现可识别的 target-switch。这只能说明在当前有限 substrate 与现有 transport/owner 下，该迹象尚未暴露；不能证明反馈组件无效、Goal/selection/value 不存在，也不能授权 ASK/CONTEST/TRANSFER/REPRODUCE、selector、priority、semantic stop、planner、第二 memory/solver 或 A/B 专用路径。width-74 control 继续保留为对照。
