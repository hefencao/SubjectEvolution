# SUBJECT-NN E6 support-mask structural mediation

状态：`COMPLETE_CONTROLLED_STRUCTURAL_MEDIATION_IDENTIFIED`；仅为
study-local controlled evidence，不构成 E6 causal learning、natural lifetime
learning、跨代 lifecycle selection 或催化筛选资格。

## 冻结身份与合同

- study：`SUBJECT-NN-E6-SUPPORT-CAUSAL-MEDIATION`
- target schema：`se-subject-vm-e6-support-causal-mediation-target-v1`
- target canonical SHA-256：
  `c1eeb6022a68fbeb9ef202e1eec92cce170a7596adf73a1c1d6124625cf857d9`
- base v0.267 target：
  `7e536ba8845ba170e057b893146383f716c85987e9f323cfbe116034bced609f`
- conditions：`intact`、`ordinary_feedback_cut`、
  `emission_support_cut`、`lifecycle_disabled`
- protocol：两轮 ordinary settlement（ticks `1,2`），下一 activation 消费
  （ticks `2,3`）；每轮 `cognition_ordinal=1`。
- shared runtime change：`false`；result root：project-external。

本轮只在 v0.267 study-local fixture 的 `execute_activation()` 调用边界增加
support capture/cut wrapper。`emission_support_cut` 将传给既有 plasticity
owner 的 node/edge support 置零；pending carrier、E4 exact binding、E6
runtime-owned staging/consumption、ordinary settlement 与 ordinary feedback
payload 均不改写。

## 结果

| 条件 | E4 matched（累计） | staged / consumed batches | staged / consumed rows | 最终 ordinary feedback | support cut |
|---|---:|---:|---:|---|---|
| `intact` | 2 | 2 / 2 | 2 / 2 | 2 targets、2 nodes；`total_delta_l1=0.3870000019669533` | 否 |
| `ordinary_feedback_cut` | 2 | 2 / 2 | 2 / 2 | 0 targets、0 nodes | 否 |
| `emission_support_cut` | 2 | 2 / 2 | 2 / 2 | routed row 1，但 0 targets、0 nodes；`total_delta_l1=0` | 是 |
| `lifecycle_disabled` | 2 | 0 / 0 | 0 / 0 | 2 targets、2 nodes；`total_delta_l1=0.3870000019669533` | 否 |

三个启用 lifecycle 的条件都保留两次 exact carrier consumption：serial
`1→2`，均在 `staged_tick+1` 消费，row、ordinal、matched index、source event
以及 owner entity/subject identity 精确一致；lifecycle drop counters 均为 `0`。
`emission_support_cut` 在两次 consumption 前都验证了原始 support 与 pending
carrier identity 一致，并向 plasticity owner 传入全零 node/edge support；E6
carrier 仍保持 `staged=2 / consumed=2`，没有被 support cut 删除或重复消费。

`ordinary_feedback_cut` 只去除 ordinary feedback content，保留 E6 lifecycle；
`emission_support_cut` 则保留 ordinary feedback 路由记录，但 support-mediated
plasticity update 为零。相同 supplied context 下 intact 与 support cut 的差异
因此被识别为 **controlled structural support mediation**。

## 证据边界

focused contract test 为 `1 passed`，冻结 target verification 与 controlled
runner 均通过。该结果只支持：在 supplied neutral context 下，既有 E6 support
mask 对既有 graph-owned plasticity route 存在可由 wrapper-only cut 识别的结构性
中介关系，且该 cut 不破坏 E6 carrier lifecycle。

它不支持：

- natural target+argument producer/co-exposure；
- E6 causal learning 或 natural lifetime learning；
- ordinary-consequence cross-generation lifecycle selection；
- candidate comparison/ranking/selection、value/reward、Goal 或 selector；
- natural X/Y→A→B、solver、generalization、topology 或催化筛选资格。

催化筛选前置条件仍未满足，继续 `HOLD`。下一步若研究 natural lifetime
learning，必须另立合同并独立提供主体路径学习变化、causal cut、identity/
permutation controls 与独立重复；本结果不写回长期 alignment owner。
