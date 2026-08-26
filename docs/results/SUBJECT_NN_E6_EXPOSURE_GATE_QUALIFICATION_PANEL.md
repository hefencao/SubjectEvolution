# SUBJECT-NN E6 Exposure-gate qualification panel

状态：**QUALIFICATION_PANEL_EXECUTED_Q1_PASS_Q3_Q4_PASS_Q2_ASSESSOR_FORMULA_INCOMPLETE**。
16 全新种子面板完整执行；实质判据 Q1 以 7/16 通过（阈值 4）；Q2 冻结公式因遗漏
"整封 remap 丢弃"与"终局 pending 信封"两项而在 3 个大 joint 源上误报不平衡——
修正后的两级恒等式已在其 raw 数据上逐源数值验证成立。Exposure 门关闭声明留待
v0.286 修正评估式微单元机械重算后由独立 DEC 作出。

## 冻结身份

- Git 标题：`[EVOLVE-SUBJECT] subject-nn: execute exposure gate qualification panel`
- study：`SUBJECT-NN-E6-EXPOSURE-GATE-QUALIFICATION`
- target canonical SHA-256：`1ebd27c9136e656a08699dbca36d0a87cb18d2ce52d171dd29e929bae6bf8067`
- panel report SHA-256：`b22e5e04ff5a44d08493a1d471de44fe31066813294e3ebb03c549175e6a6383`
- panel：seeds `93001..93016`（全新）× 1024 ticks；capacity=64/48；E6 lifecycle 配置
  不变；runtime 含 epoch ≤0.259.0 全部修复
- 预注册判据冻结于任何 fresh seed 运行之前（初版 target 在补入 run_panel 前作废，
  重冻发生在任何执行之前）

## 结果

| 判据 | 结果 |
|---|---|
| Q1 链条多源重现（≥4/16 source 同时 joint>0、matched>0、staged>0、consumed>0） | **PASS：7/16**（93001/93003/93007/93008/93010/93014/93016），另有 3 个大 joint 源全链亦成立但因 Q2 误报未计入 |
| Q2 记账自洽（冻结式） | **FAIL ×3**（93004/93006/93011）：`staged−consumed ≠ remap+absent+dead` |
| Q3 无答案注入 | PASS（结构保证 + configuration 字段） |
| Q4 回溯零失败 | PASS（全部 source reconciliation failures=0） |

## Q2 失败的根因（评估式缺陷，非数据问题）

serial 追踪与逐源核对给出精确的两级恒等式：

- 信封级：`staged_batches − consumed_batches − remap_env_drops −
  all_rows_absent_batches = 终局 pending ∈ {0,1}` ——16/16 成立；
- 行级残差：`staged_rows − consumed_rows − remap − absent − dead =
  终局 pending 信封的 matched 行数`（三个失败源分别为 4/2/4 行）——16/16 非负且
  与 bres=1 的源一一对应。

冻结的 Q2 公式未包含这两项。serial 日志实证（seed 93004）：serial 31/54 为整封
remap 丢弃、serial 573 为 tick 1023 staging 后无下一次激活的终局信封。

## 边界判读

- Q1 的 7/16 远超保守阈值且与既有独立发现率一致；Q3/Q4 干净。
- 按 v0.285 解释合同，本单元**不作出门关闭声明**；下一单元以修正后的 Q2' 恒等式
  对同一 raw 数据机械重算并由此作出 DEC。
- Learning/Selection 两门不变；催化筛选继续 HOLD。
