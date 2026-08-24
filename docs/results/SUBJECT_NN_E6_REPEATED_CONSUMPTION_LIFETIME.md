# SUBJECT-NN E6 repeated lifecycle consumption lifetime

状态：`COMPLETE_CONTROLLED_REPEATED_LIFECYCLE_CONTRACT`；仅为
study-local controlled evidence，不构成 E6 causal learning、natural producer、
natural lifetime learning、跨代 lifecycle selection 或催化筛选资格。

## 冻结身份与合同

- study：`SUBJECT-NN-E6-REPEATED-CONSUMPTION-LIFETIME`
- target schema：`se-subject-vm-e6-repeated-consumption-lifetime-target-v1`
- target canonical SHA-256：
  `7e536ba8845ba170e057b893146383f716c85987e9f323cfbe116034bced609f`
- conditions：`intact`、`ordinary_feedback_cut`、`lifecycle_disabled`
- protocol：两轮 ordinary settlement（ticks `1,2`），下一 activation 消费
  （ticks `2,3`）；每轮 `cognition_ordinal=1`。
- shared runtime change：`false`；result root：project-external。

每轮由真实 `SubjectVMRuntime.activate()` 产生 `SHARE`/argument，经 supplied
neutral target sidecar 进入 ordinary intent、materialization、physical
settlement、ObjectiveEvent 与 E4 exact binding。E6 carrier 的 serial、staged
tick、row、ordinal、matched index、source event 与 owner identity 在下一次
activation 逐字段核对；support 只作 observer capture。`ordinary_feedback_cut`
只切 ordinary feedback content，不切 E6 settlement/staging/consumption。

## 结果

| 条件 | E4 matched（累计） | staged batches/rows | consumed batches/rows | 结构 support | ordinary feedback cut |
|---|---:|---:|---:|---|---|
| `intact` | 2 | 2 / 2 | 2 / 2 | serial `1→2`，均在 `staged_tick+1` 精确消费 | 否 |
| `ordinary_feedback_cut` | 2 | 2 / 2 | 2 / 2 | serial `1→2`，row/ordinal/owner 与 intact 相同 | 是；E6 仍完整消费 |
| `lifecycle_disabled` | 2 | 0 / 0 | 0 / 0 | 无 carrier 暴露 | 否 |

intact 与 cut arm 的所有 lifecycle drop counters（overflow、same-tick、
expiry、out-of-order、row/ordinal/owner drift、duplicate、invalid serial、
remap）均为 `0`。两次消费的 owner identity 均为 entity `1101`、subject
`2101`、row `0`、ordinal `1`，两次 captured node/edge support 均通过 exact
comparison。`ordinary_feedback_cut` 的 ordinary plasticity updates 为零，
而 intact 的 ordinary path 仍独立记录了第二轮 `1` 个 target、`1` 个 node
更新；这两类量没有合并解释。

## 证据边界

focused contract test 为 `1 passed`，冻结 target verification 与 controlled
runner 均通过。该结果只支持：在 supplied neutral context 下，已有 E3/E4/E5/E6
owner 能连续保留并一次性消费两个结构 carrier，并能把 ordinary feedback
content 与 E6 structural support 分开记录。

它不支持：

- natural target+argument producer/co-exposure；
- E6 causal learning 或 natural lifetime learning；
- ordinary-consequence cross-generation lifecycle selection；
- candidate comparison/ranking、value/reward、Goal 或 selector；
- catalytic screening qualification。

催化筛选前置条件仍未满足，继续 `HOLD`。后续若推进 natural producer、lifetime
learning 或 lifecycle selection，必须分别另立合同，不得把本 controlled result
写回长期 alignment owner。
