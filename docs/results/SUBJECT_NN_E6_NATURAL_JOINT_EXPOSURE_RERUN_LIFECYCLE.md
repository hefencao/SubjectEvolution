# SUBJECT-NN E6 natural joint-exposure rerun (lifecycle accounting)

状态：**COMPLETE_INSTRUMENTED_RERUN_NATURAL_STAGED_WITHOUT_CONSUMPTION**。修复后
runtime 上的完整 8/8 重跑首次给出自然长窗下 E6 lifecycle 的全部计数；自然路径存在
真实的 binding→staging 流量，但**消费为零**，主导原因是冻结的 lifecycle 身份合同
与多实体自然世界结构不相容。不构成 Exposure 门关闭、E6 学习资格或催化准入。

## 冻结身份

- Git 标题：`[EVOLVE-SUBJECT] subject-nn: rerun joint exposure with lifecycle accounting`
- study：`SUBJECT-NN-NATURAL-JOINT-EXPOSURE-LONG-HORIZON-RERUN`
- target canonical SHA-256：`c67473abe44a32ebb16ada3127c4a22d0128cc882b4da3a1f6a0d435f9015a12`
- 复跑对象：v0.277 同窗口（seeds `91901..91908` × 1024 ticks，capacity=64/48，
  E6 binding/consumption/per-match lifecycle 开启）；runtime 含 epoch 0.257.0/0.258.0
  两个缺陷修复
- 仪表修正：三组累计计数器逐 tick 快照 + 差分直方图（绝不直加）；
  `emission_carrier_lifecycle_accounting` 全键捕获

## 结构联合 exposure（复现并扩展 v0.277）

| seed | joints | matched | lifecycle staged_rows | consumed | row_drift | remap |
|---|---:|---:|---:|---:|---:|---:|
| 91901 | 4,762 | 559 | 559 | 0 | 436 | 1 |
| 91902 | 0 | 0 | 0 | 0 | 0 | 0 |
| 91903 | 0 | 0 | 0 | 0 | 0 | 0 |
| 91904 | 3,333 | 343 | 343 | 0 | 229 | 0 |
| 91905 | 0 | 0 | 0 | 0 | 0 | 0 |
| 91906 | 3,813 | 401 | 401 | 0 | 337 | 3 |
| 91907 | 1,746 | 127 | 127 | 0 | 108 | 2 |
| 91908 | **8,404** | **1,945** | **1,945** | 0 | 846 | 3 |

- 自然联合 co-exposure 在 **5/8** source 出现（v0.277 因中止只见 4/7；91908 修复后
  成为最大 joint 源），candidate 级 = operation 级，回溯零失败。
- E4 exact binding 与 lifecycle staging 完全工作：`staged_rows == matched` 精确成立；
  clip 修复后无任何越界。

## 核心新边界：staged→consumed 被冻结身份合同结构性阻断

每个信封都在消费尝试处被 drop，主导原因 `row_drift`（合计 1,956/1,959 信封）：
消费要求下一 activation 的 active row 集合与 emission tick 快照**完全一致**
（外加 cognition_ordinal 与 owner identity）；而多实体自然世界的活体行集合几乎
每 tick 变化，信封在 staged_tick+1 的第一次激活即被判 row_drift 丢弃。
`same_tick/expired/overflow/invalid_serial` 全为 0——不是时序或容量问题，
是**行集一致性前提在自然世界中几乎不可满足**。

该合同对单主体 fixture 是正确设计（stage-b 面板在其上取得 formal 4/4）；其在
自然多实体世界的不可满足性是本轮发现的机制级边界。放宽它属于 owner 合同变更，
必须走独立 mechanism-admission/design review（与 v0.221 对参数化 intent 的处置
同级），不得在本单元内修改。

## 边界判读

- Exposure 门实质进展候选：普通随机探索现在被证明能自然产生"联合可审计的行为
  上下文"，且 E4 绑定与 lifecycle staging 在自然路径真实发生流量——但链条止于
  staging；门状态更新留待独立的 qualification 合同（需先裁决 lifecycle 消费
  合同的自然适配问题）。
- 无任何 E5 自然消费证据；无学习声明；催化筛选继续 HOLD。
