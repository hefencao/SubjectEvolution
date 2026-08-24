# SUBJECT-NN E6 受控联合暴露与消费合同结果

## 冻结身份

- study：`SUBJECT-NN-E6-CONTROLLED-EXPOSURE-CONSUMPTION`
- target：`5ccd2fdd97044306831af264e856e53c2f771e0f6d695f1a8ac2a28ed5e41272`
- panel：`intact`、`target_cut`、`argument_cut`、`lifecycle_disabled`
- result root：project-external

## 结果

study test 通过（`1 passed`），冻结 target 校验通过，runner 通过。intact arm 的
真实 `SubjectVMRuntime.activate()` 产生 exactly-one `SHARE` 与 exactly-one argument；
fixture 只在 graph operation 之后提供 stable live target sidecar `1102`。

| 观测 | intact |
|---|---:|
| ordinary `SHARE` resolution | success |
| owner physical energy delta | `+0.5` |
| E4 exact scheduling `matched` | `1` |
| E6 staged rows | `1` |
| 下一 activation consumed rows | `1` |
| plasticity updated targets | `1` |
| captured support / changed node targets | `[0]` / `[0]` |
| second activation duplicate consumption | `0` |

`target_cut` 与 `argument_cut` 均为 `matched=0/staged=0/consumed=0`；
`lifecycle_disabled` 仍可完成 ordinary `SHARE`，但 `staged=0/consumed=0`。intact
消费后的 plasticity 只落在 captured support 内，pending carrier 被清空。

## 解释边界

该结果只支持 **controlled downstream E6 exposure/consumption contract**：
`graph operation → controlled target sidecar → ordinary consequence → E4 exact
bind → E6 next-activation consumption`。它不证明 natural producer、natural
joint exposure、natural lifetime learning、跨代 lifecycle selection、candidate
comparison 或 catalytic qualification；`observer_accounting_feed_back`、
`candidate_selection_or_ranking`、`natural_capability_qualification`、
`lifecycle_selection_qualification` 与 `catalytic_qualification` 均为 `false`。

因此，natural producer 前置门仍未闭合，催化筛选继续 `HOLD`。
