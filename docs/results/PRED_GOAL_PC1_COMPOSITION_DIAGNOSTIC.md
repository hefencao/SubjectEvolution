# PRED-GOAL-PC1 组合诊断（冻结前）

## 目的

诊断只回答 fixture 是否可识别，不计入 fresh development evidence。重点排除两个伪问题：

1. 把局部 learned gate 的跨零死区误判成 Goal formation 失败；
2. 把“任意 request 都有奖励”重新伪装成 Goal 学习。

## 冻结前机制修正

最初 disposable prototype 让 reciprocal recoding 要求同一 Goal-forming edge 从正 gate 学成负 gate。实际运行发现负 recoding 会在有效 gate 接近零时失去 transmitted eligibility，因而渐近停在零附近。这个现象来自现有 reward-modulated local eligibility 的实际 carrier，不是 Goal 假设的证据。

在任何 fresh `743xx` 运行前，fixture 改为两个对称 signed basis route（`z` / `-z`）：两个 route 都从一开始可用，recoding 只决定哪一条在当前任务中产生正确 downstream consequence。这样测试的是 route selection 与 Goal re-entry，而不是要求一个局部 gate 穿过 eligibility 死区。

## 诊断要求

`74291..74300` 必须永久排除于 development。冻结 target 前只允许据此检查：

- `process-credit` 是否在两个 reciprocal recoding 中都学到 deferred request、reactive stop 与低 prediction error；
- Goal recall cut 是否在 deferred 中产生大幅误差；
- `terminal-only` 是否仍表现出 credit 混杂；
- `shuffled-process` 是否在相同 score multiset 下因 identity 错绑而失败；
- `process-cut` 是否保持未学习基线；
- query 是否在 newer distractor 存在时选择正确的早期 latent event，而不是由 assessor 直接指定 event id。

诊断通过只授权冻结 prereg target；不得直接晋升为能力结论。

## 对照门冻结前修正

formal study code 的 `74299` 诊断中，`process-credit` 的 Goal 重入、deferred/reactive prediction、reciprocal route 与 request learning 全部通过；唯一旧 gate 失败是 `terminal-only` 恰好以约 `0.051` 的 request learned delta 把 reactive token 推到 `0.5` threshold 以下，因此表现上偶然与正确 stop 相同。与此同时 process-credit 的 request learned delta 为 `1.95`。

因此在任何 fresh `743xx` 运行前，删除“terminal-only 必须逐 seed 行为失败”的过强 gate。terminal-only 继续作为 benchmark，并新增连续量硬门：process-credit 的 request-context learned delta 必须比 terminal-only 的绝对 learned delta 至少高 `0.5`。`shuffled-process` 与 `process-cut` 仍是必须失败的 hard controls。该修正避免再次用二值 threshold 附近的偶然 crossing 定义内部能力。
