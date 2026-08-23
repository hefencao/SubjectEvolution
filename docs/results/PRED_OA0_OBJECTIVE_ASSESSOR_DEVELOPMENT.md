# PRED-OA0：客观预测证据过程评价（development）

状态：**DEVELOPMENT-SUPPORTED（8/8，非 formal）**

## 1. 当前神经网络

实验复用 unified Subject Graph VM 的既有固定拓扑与 owner：graph activation 产生中性 prediction readout；P1 prediction owner 保存 commitment serial，并在下一 tick 的 ordinary ObjectiveEvent settlement 中保存 realized Objective-Fact、predicted/realized error 与 world event provenance；PRED-PC0 的 process carrier 保存 row、ThoughtEvent-style cognition identity、ordinal 与 step-local eligibility。study-local adapter 只在 row、保留的 `commitment_serial`、后续 tick、非零 world event provenance 全部一致时生成 `PROCESS_ASSESSOR_OBJECTIVE` 过程评价，再通过已有 `apply_direct_process_supervision` 写入局部可塑性。

网络没有新增 `GoalNetwork`、第二 memory、TeacherNetwork、critic/Q/planner/value、Desire、selector 或 topology owner。`write_enabled=false`，Action potentials 仅作隔离审计且要求 exact zero；Objective-Fact residual 只是事实误差，不是 reward/value。manual reference 只在训练 middleware 中作为对照，不进入 Subject Graph forward input。

## 2. 实验设计

冻结 target：`77b2404875e753999f37704a7437b478dd34ff0bf926d973b7b5e3cfe494915f`。

- fresh independent sources：`74501..74508`；diagnostic `74491..74500` 永久排除；
- 每个 source 使用 12 个正负 input training pairs、`target_magnitude=0.8`、两个 reciprocal recoding（`basis-a`/`basis-b`）；
- 四臂：`objective-assessment`、`manual-reference`、`shuffled-objective`、`settlement-cut`；
- `shuffled-objective` 保留 score multiset，仅交换 cognition identity；`settlement-cut` 仍执行 prediction/settlement，但不做 process-supervision write；
- 冻结门：objective/manual 等价、wrong-identity 非等价、settlement-cut learned delta exact zero、reciprocal route swap、serial/time/provenance/source guards、Action exact zero、native prediction write disabled；
- independent raw-only assessor 不调用 canonical `assess_record()`。

这不是自然 Goal 或实体 `X/Y→A→B` 求解实验；它只替换 PC1 的 prediction aspect manual scorer，验证 objective evidence 的身份绑定与过程信用运输。

## 3. 评估结果

fresh development 与独立 assessor 均为 **8/8 全门通过**：

| 指标 | 结果 |
|---|---:|
| objective 最大 MAE | `2.7823448181196753e-05` |
| objective 最小 reciprocal route margin | `0.7999721765518188` |
| shuffled 最小 MAE | `2.7998536109924315` |
| settlement-cut MAE | `0.8` |
| settlement-cut learned delta | exact zero |
| Action potentials / native prediction write | exact zero / disabled |

结果 bundle 位于项目外 `/tmp/pred_oa0_development_49ff7f6d`；development report SHA-256 为 `9e99f28067a05b2920556df7c9b37213d10cc1c92ed413eea0a876fe8c827`，independent assessment SHA-256 为 `834f3a44edbbb692d0c11cf9528bef2c4d676de12b11395c1dbf3bf0e75b0562`。

## 4. 结论边界

本结果支持：在该 bounded fixed-topology fixture 中，later realized Objective-Fact settlement 可以经 exact identity/serial/provenance/time join，替代 prediction aspect 的 manual process scorer，并保留 reciprocal、wrong-binding 与 settlement-cut 的可识别性。

本结果不支持：自主 assessor 真值、request/Goal usefulness、自然任务收益、实体间求解、完整 Goal persistence/completion、knowledge/social/self-teacher authority、value/reward、Q/planning、Desire、trajectory compression、selection 或 topology。已有窄能力保留为 fallback/control/对照；后续主体架构治理不应为了 OA0 门而新增实验专用网络。
