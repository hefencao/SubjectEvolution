# SUBJECT-NN E6 per-row consumption natural effect panel

状态：**COMPLETE_FIRST_NATURAL_STAGED_TO_CONSUMED_CLOSURE_IN_5_OF_8_SOURCES**。
在实施 C1 逐行 owner 子集消费（epoch 0.259.0）后的修复 runtime 上，普通随机探索
在 5/8 source（非 6）首次完成自然 E6 闭环：联合上下文发射 → E4 exact binding → lifecycle staging →
下一 activation 消费 → support 受限可塑性。不构成 Exposure 门正式关闭、E6 学习
资格或催化准入。

## 冻结身份

- Git 标题：`[EVOLVE-SUBJECT] subject-nn: measure per-row consumption effect naturally`
- study：`SUBJECT-NN-NATURAL-JOINT-EXPOSURE-PER-ROW-EFFECT`
- target canonical SHA-256：`7d7319a489ef6072031e293aae0f1ac0d745304c1ec4292e751e7e77eb2f1f09`
- 前置：v0.282 设计评审 / v0.283 实施（epoch 0.259.0）；同冻结窗口
  seeds `91901..91908` × 1024 ticks，capacity=64/48

## 结果

| seed | joints | matched | staged_rows | **consumed_rows** | 全部其它 drop |
|---|---:|---:|---:|---:|---:|
| 91901 | 4,528 | 502 | 502 | **502** | 0 |
| 91902 | 0 | 0 | 0 | 0 | — |
| 91903 | 0 | 0 | 0 | 0 | — |
| 91904 | 3,333 | 343 | 343 | **343** | 0 |
| 91905 | 0 | 0 | 0 | 0 | — |
| 91906 | 2,889 | 363 | 363 | **360** | remap=3 |
| 91907 | 1,746 | 127 | 127 | **125** | remap=2 |
| 91908 | 8,363 | 1,935 | 1,935 | **1,926** | remap=3 |

- `staged == matched`、`consumed ≤ staged` 且差值恰为 remap 计数——账目自洽；
- `same_tick/expired/overflow/invalid_serial/all_absent/absent_owner/dead_owner/
  ordinal_drift/row_drift` 全为 0；
- joint/matched 数与 v0.281 存在差异是**消费生效的必然结果**（support 注入改变
  后续轨迹），不是仪表不一致。

## 边界判读

- Exposure 门的存在性实质链条（联合上下文→绑定→staging→消费→受限可塑性入口）
  在自然路径上首次全部打通；这构成门状态更新的核心输入。
- 门正式关闭仍需独立预注册 qualification 合同：跨独立种子的可重复性、消费
  support 确实限定于 matched net-support、以及该受限输入产生可由 cut 隔离的
  行为/参数效果。催化筛选继续 HOLD。
- 无 Goal/value/reward 参与；无 selector；无新学习面。
