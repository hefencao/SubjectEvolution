# PRED-GOAL-PC1 Goal 重入 × 过程信用组合 development 结果

## 结论

replacement target `995d2d596bf3b91338fb22231b60ba20f0f3c882a72a210e7f4f5d91e118ce2e` 下，fresh `74301..74308` 为 **8/8 DEVELOPMENT-SUPPORTED**；independent raw-only assessor 同样 **8/8 all-gates**。

首个 target `a3b276c7666952a6e917c97bd2c489cbbdc3898d95def762099f94596e5c7622` 在任何 fresh record 开始前因 CLI dynamic-import wrapper 未把 contract 注册到 `sys.modules` 而失败；output root 未创建，0 个 `743xx` record。该 target 永久保留为 `SUPERSEDED_PRE_RUN_RUNNER_IMPORT_FIX`。replacement target 没有改变科学参数、gates 或 seed panel。

## Fresh 高信息量汇总

16 个 `seed × reciprocal recoding` cell 中：

- `process-credit` deferred request rate：全部 `1.0`；
- `process-credit` reactive request rate：全部 `0.0`；
- deferred prediction MAE：`0.0001940 .. 0.0002161`；
- reactive prediction MAE：全部 `0.0`；
- Goal recall cut 的 deferred MAE：全部 `1.0`；
- forced Goal re-entry 的 deferred error gain：`0.9997839 .. 0.9998060`；
- actual / forced query 选择当前 episode early Goal-like event、而非 newer distractor：全部 `1.0`；
- reciprocal Goal-forming route margin：`0.83733 .. 0.92784`；
- request-context learned delta：全部 `1.95`；
- prediction-recall learned delta：`0.37756 .. 0.49403`；
- process 相对 terminal-only 的 request-credit 连续优势：`1.89985 .. 1.94118`。

`shuffled-process` 保留每 episode 相同 score multiset、只错绑 cognition identity；其 deferred MAE 全部 `1.0`、reactive request rate 全部 `1.0`。`process-cut` 同样 deferred MAE 全部 `1.0`、reactive request rate 全部 `1.0`。因此结果不能由“有 assessor 分数即可”解释，正确 cognition identity binding 是必要条件。

`terminal-only` 作为 aggregate-credit benchmark 并非逐 seed 必败：fresh deferred MAE 约 `0.0748 .. 0.7375`，reactive request rate 在 seed 间为 `0..1`。这正是冻结前 74299 暴露并修正的边界：terminal aggregate credit 偶尔可以把某个 route 推过二值 threshold，但其 request-specific learned delta 始终远弱于 identity-bound process credit。因此 terminal-only 不是“必须失败”的 hard control；连续 request-credit advantage 才是冻结门。

## 当前可声称能力

可以声称：

> 在一个确定性 deferred-cue component task 中，已有 Subject Graph 能让 early graph-produced latent ThoughtEvent 充当 Goal-like 持久状态，经 generic Shared Recall request 在 cue 消失后重新进入 cognition；PRED-PC0 的 identity-bound process assessment 可分别训练 Goal formation、request 与 prediction，使网络同时学到“何时必须重新取得早期约束”和“何时 current fact 已足够、应避免无意义 re-entry”。

这比 PRED-LS0 的 request-bit 直接奖惩更强，因为：

- request 分数来自 `no-recall` vs `forced-recall` 的 task error 差，不来自 `request=true` 本身；
- Goal formation 分数绑定到早期 cognition identity；
- prediction 分数绑定到 prediction step；
- Goal memory cut 有明确反事实必要性；
- shuffled same-score wrong-identity 不能复制结果。

## 仍不能声称

- 自然/开放任务已经形成语义 Goal；
- manual deterministic teacher 的评分可以长期替代真实 assessor；
- other-entity / knowledge teacher 已有直接 plasticity authority；
- self-teacher 已解决 self-confirmation / reliability；
- General Solver 已具开放式规划、搜索或长程最优性；
- Desire 已实现；
- Q/planner/general value/topology owner 已有必要性证据。

## 下一合法 review

下一步优先级从“继续做 Goal 表示”转向 **endogenous assessor composition review**：先盘点 objective/world prediction settlement、knowledge verification/source reliability 与 time/path/evidence-separated self-assessment 中，哪一种可以在不引入中央 TeacherNetwork 的情况下替代 PC1 的 manual scorer。仍然 `next_experiment_ids=[]`，先 source-first review，不机械生成后继实验。
