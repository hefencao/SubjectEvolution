# SUBJECT-NN natural lifetime plasticity causal-cut replication (fresh seeds)

状态：**COMPLETE_FRESH_SEED_CAUSAL_CUT_DIVERGENCE_REPLICATED_IN_SUBSET**；只构成
v0.269 bounded ordinary-plasticity 因果轨迹信号在新鲜种子上的初步可重复性证据，
不构成 E6 causal learning、Learning 门关闭、fitness、lifecycle selection 或催化筛选
资格。

## 冻结身份

- Git 标题：`[EVOLVE-SUBJECT] subject-nn: replicate plasticity causal-cut divergence`
- study：`SUBJECT-NN-NATURAL-LIFETIME-PLASTICITY-CAUSAL-CUT-REPLICATION`
- target canonical SHA-256：`59d56a720e53a38bbcf02e8165d5fb28e8498805507435a6872e8b5fbbe7a306`
- panel report SHA-256：`863b2bd1f5451aeecb362c33f24e16b9e3266f665b337618a6379598f93355c6`
- 复现对象：v0.269 `SUBJECT-NN-NATURAL-LIFETIME-PLASTICITY-CAUSAL-CUT`
  （target `a7643845…`，identified 4/8、intact update 5/8）
- panel：seeds `91701..91708`（全新未用），每个 source `128` ticks，
  `intact` / `feedback_plasticity_cut`，CPU，执行路径与 v0.269 相同
  （base 自然观察器 + `record_tick` lifetime audit + 同 seed cut wrapper）

## 执行前合同修正

第一次尝试在 seed `91701` intact 臂早期触发既有
`ThoughtEvent capacity cannot preserve active causal ancestry` fail-closed：base 观察器
默认 `capacity_per_subject=12` 是 v0.232 记录的已知不足容量。该失败发生在任何 arm
report 或 pair assessment 之前；本合同在观察任何结果之前预注册 lifecycle-safe 前置
（`capacity=64`、`retention=48`，与 v0.273/v0.274 一致）后重新冻结 target。失败的
临时结果根目录保留在项目外作审计记录，未被读取为数据。

## 成对合同与审计

cut 臂只在既有 `execute_activation` 边界注入
`enable_feedback_plasticity_writes=false`；feedback ingress、shared config、graph
initializer 与 world seed 不变。两臂共享 initial graph、world seed、policy、settlement
与 observer-only accounting；逐 tick 比较活动 stable entity IDs 与 candidate emission
signature（含 proposer identity）。pair identified 条件沿用 v0.269：cut zero-write +
intact ordinary update + trajectory divergence；无新阈值。

8/8 source 完成 lifecycle-safe execution 与完整 128-tick 覆盖；所有 pair 保持相同
initial graph hash；cut 臂累计 writes/L1 delta 全部为零。intact ordinary update 出现在
7/8 source；trajectory divergence 出现在 6/8 pair，全部 identified。

| seed | first divergent tick | intact update | divergence | identified |
|---:|---:|:---:|:---:|:---:|
| 91701 | 89 | yes | yes | yes |
| 91702 | 36 | yes | yes | yes |
| 91703 | — | yes | no | no |
| 91704 | 47 | yes | yes | yes |
| 91705 | 19 | yes | yes | yes |
| 91706 | 12 | yes | yes | yes |
| 91707 | 2 | yes | yes | yes |
| 91708 | — | no | no | no |

## 结果与边界

正式 runner 与独立 raw-only assessment 对 core 报告字段逐字段一致。fresh-subset
计数 **identified 6/8**（v0.269 为 4/8）、divergence 6/8、intact update 7/8，与冻结
reference 并列保留为描述性 repeatability 证据：bounded 因果轨迹信号在独立新鲜样本上
再次出现，且两次 panel 均为 subset 级。

因此本结果只支持：**已有 ordinary feedback plasticity 的成对自然轨迹贡献在 fresh
subset 上可由同一合同再次识别**。它不关闭 Learning 门或 Selection 门，不证明 E6
causal learning、natural target+argument producer/co-exposure 关闭、general lifetime
learning、fitness、lifecycle selection 或催化筛选资格；催化筛选继续 `HOLD`。任何后续
qualification 方向必须另立合同，不得合并或挑选 v0.269 与本轮的子集。
