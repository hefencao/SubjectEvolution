# SUBJECT-NN E6 natural exposure probe accounting audit

状态：**COMPLETE_CONTRACT_AUDIT_OBSERVER_ONLY**。对 v0.277 中止探针的三项记账
现象完成逐项差分与源码核对；修正仪表错误后的边界判读以本文件为准。

## 冻结身份

- Git 标题：`[EVOLVE-SUBJECT] subject-nn: audit e6 exposure probe accounting`
- 审计对象：`SUBJECT-NN-NATURAL-JOINT-EXPOSURE-LONG-HORIZON`
  （target `a03d7dbe…`，7/8 完成 source 的 raw tick 记录）
- 方法：per-tick 累计计数器差分、字段存在性核对、runtime staging 路径源码审查；
  全程 observer-only，无 runtime/schema/target 改动

## 三项现象的定论

| 现象 | 定论 | 证据 |
|---|---|---|
| (A) matched 96k–252k ≫ joint 且 staged/consumed=0 | **仪表错误**：累计计数器被当增量求和（积分假象 ×~450）；staged/consumed 捕获的是 legacy 名字计数器，lifecycle 模式写在未捕获的 `emission_carrier_lifecycle_accounting` | 逐 tick 差分：matched 增量每 tick 0–3、437 个非零 tick；真实终值见下表 |
| (B) ordinary_feedback_updated_targets_total 全 0 | **仪表错误**：BASE 观察者 record 不含该键，`.get(key,0)` 恒 0 | grep 计数 = 0；raw 记录无该字段 |
| (C) eligibility clip 违例 | **真实共享运行时缺陷**（已由 v0.278/epoch 0.257.0 修复并 FULL 验证） | 现场诊断 max_abs=8.0309>8.0；根因 `apply_emission_credit` 写回缺 clamp |

## 修正后的关键数字（7/8 完成 source）

| seed | joint candidates | 真实 final matched | matched ≤ joints |
|---|---:|---:|:---:|
| 91901 | 4,762 | 559 | yes |
| 91902 | 0 | 0 | yes |
| 91903 | 0 | 0 | yes |
| 91904 | 3,333 | 343 | yes |
| 91905 | 0 | 0 | yes |
| 91906 | 3,813 | 401 | yes |
| 91907 | 1,746 | 127 | yes |

联合候选中只有小部分获得带 target provenance 且残差可比的结算回流——这是
producer→settlement 回流的正常稀疏性，不是异常；无绑定风暴。

## 仍未回答（需正确仪表的重跑合同）

- lifecycle 信封 `staged_batches/staged_rows/consumed_batches/consumed_rows`
  与各类 drop 原因计数（v0.277 探针未捕获）；
- 自然路径是否发生过任何 E5 carrier 消费。

Exposure 门状态不变（未关闭）；催化筛选继续 HOLD。本审计不授权能力资格。
