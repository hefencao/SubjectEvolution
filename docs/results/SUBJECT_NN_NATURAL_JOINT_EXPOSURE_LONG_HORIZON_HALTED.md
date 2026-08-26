# SUBJECT-NN natural joint-exposure long horizon (halted)

状态：**EXECUTION_STOPPED_BEFORE_INTERPRETATION / RUNTIME VALIDATION DEFECT AND
ACCOUNTING AUDIT REQUIRED**。本单元按冻结停止条件中止于第 8 个 source；以下全部
内容是**中止前的边界记录**，不构成完整 panel 支持结果，不构成 Exposure 门关闭、
E6 学习、selection 或催化筛选资格。

## 冻结身份

- Git 标题：`[EVOLVE-SUBJECT] subject-nn: record long-horizon exposure probe stop`
- study：`SUBJECT-NN-NATURAL-JOINT-EXPOSURE-LONG-HORIZON`
- target canonical SHA-256：`a03d7dbec0ebc938c63884505fd827765621260d627935ed19301d8cc760a7fb`
- panel：seeds `91901..91908` × 1024 ticks；ThoughtEvent capacity=64、retention=48；
  E6 binding/consumption/per-match lifecycle 开启（v0.264 已治理配置）；recording-only

## 中止事实

source `91908` 在执行中途由共享运行时校验中止：
`storage.validate_internal()` → `_validate_local_eligibility()` 抛出
`subject_vm local eligibility exceeds configured clip`（`execute_activation` 内）。
这是长 horizon 自然运行暴露的共享运行时潜在缺陷（或过严守卫交互），按停止条件
"任一 source 执行失败"中止本 panel。该缺陷本身登记为新的 unexplained observation，
后续独立迭代 root-cause；在缺陷治理完成前不得解释任何本 panel 数字。

## 中止前边界记录（7/8 完成 source；非最终支持）

| seed | emitted rows | JOINT candidates | JOINT operations | first joint tick | halves (1st/2nd) |
|---|---:|---:|---:|---:|---|
| 91901 | 62,972 | 4,762 | 4,762 | 0 | 2202 / 2560 |
| 91902 | 62,025 | 0 | 0 | — | 0 / 0 |
| 91903 | 63,210 | 0 | 0 | — | 0 / 0 |
| 91904 | 61,885 | 3,333 | 3,333 | 175 | 1033 / 2300 |
| 91905 | 62,944 | 0 | 0 | — | 0 / 0 |
| 91906 | 63,437 | 3,813 | 3,813 | 54 | — / — |
| 91907 | 63,218 | 1,746 | 1,746 | 81 | — / — |
| 91908 | （中止） | — | — | — | — |

- 直方图核验：joint 计数来自精确桶 `entity=1,action=1,argument=1` 的同发射行结构
  共存；分类器与 v0.264 相同；全部 source candidate-key 回溯失败为 0——排除探针
  拼接伪影。
- 与 64-tick 前序面板（v0.262/v0.264 全零）相比，capacity=64/retention=48 与更长
  horizon 下部分 substrate 出现大量自然联合 co-exposure；这是边界观察，不构成门
  关闭，也不区分"记忆容量"与"时间窗口"哪个是必要条件。

## 必须先审计的记账异常（解释禁止）

1. **matched ≫ joint 且 staged/consumed = 0**：4 个有 joint 的 source 中 E4
   scheduling `matched` 达 96k–252k，但 carrier staged/consumed 全为 0；本探针未
   捕获 `emission_carrier_lifecycle_accounting`（拒绝原因不可见）。matched 的确切
   语义、匹配对象与 staging 路径必须先做代码级审计。
2. **ordinary feedback targets = 0**：全部完成 source 的
   `ordinary_feedback_updated_targets_total` 为 0，与既往自然面板中多数 source 存在
   可塑性更新的观察不一致，需审计该计数的本面板语义。
3. 在上述两项审计完成前，不得把任何 matched/staged/consumed 数字解释为自然学习、
   消费或 Exposure 门进展。

## 后续合法动作

1. 独立迭代 root-cause eligibility clip 违例（共享运行时缺陷；修复需走 admission +
   impact-required FULL），修复后才能重跑完整 panel。
2. 对 matched/staging/ordinary-feedback 三处记账做 observer-only 审计。
3. 本 panel 不重跑、不扩 seed；任何后续 qualification 方向另立合同。

## 更正附录（v0.280 审计后）

本文件早先登记的"三项记账异常"经 v0.280 观察者审计修正：matched 96k–252k 是累计计数器被当增量求和的积分假象（真实终值 559/0/0/343/0/401/127，均 ≤ 各自 joint 数）；staged/consumed=0 因 lifecycle 模式写在未捕获的 `emission_carrier_lifecycle_accounting`；ordinary_feedback 字段在 BASE 记录中不存在。核心边界观察（4/7 长窗 source 自然联合 co-exposure）与中止事实、缺陷登记均不变。详见 `docs/results/SUBJECT_NN_E6_NATURAL_JOINT_EXPOSURE_PROBE_ACCOUNTING_AUDIT.md`。
