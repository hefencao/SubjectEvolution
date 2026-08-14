# SG-13A：G4 retained-state cut task-identifiability diagnostic

## 问题

SG-13 已补齐 `node_retention` 的 generic birth evolvability owner，但这并不意味着 G4 reversal 已经测试过 retained-state temporal computation。G4 继承 G0 的 `_run_tick()`；该 helper 在每个 ordinary activation 前显式把 `storage.node_state` 清零，terminal decision 前也清零，而 G4 自身配置的 expressed graph 又没有 retained operator / nonzero retention。

本诊断只问：**历史 G4 fixture 是否从实验条件上切断了 retained node state，因此其 reversal negative 不能外推为 retained-state reversal failure？**

同时必须避免另一个过度解释：`_reset_episode_transients()` 并不清除 latest objective feedback carrier；最近 settled Action + Objective-Fact 仍留在 FB-I1 storage 中。因此这里不能声称“上一 episode 的所有反馈都不可见”。

## 对照

构造一个 output-disconnected、non-feedback、`node_modulation_gate=0` 的 `OP_RETAINED_LINEAR` probe，retention 固定为 `0.5`，只用于 component identifiability：

- historical-cut：使用 G0/G4 `_run_tick()`；tick1 输入 `1`，tick2 zero input；
- continuity-counterfactual：完全相同 policy/eligibility/objective-event transaction，只省略 `_run_tick()` 开头的 `node_state=0`；
- frozen-G4 graph audit：检查原 G4 graph 是否实际表达 retained operator / nonzero retention；
- feedback reset audit：验证 `_reset_episode_transients()` 前后 latest objective feedback carrier 是否保持 exact-match。

probe 不接 Action output，不参与 value/modulation owner，不用于证明 reversal 能力。

## 冻结门

只有同时满足以下条件才资格化 task-identifiability boundary：

1. historical-cut tick1 state=`1`，tick2 zero-input state=`0`；
2. continuity-counterfactual tick1 state=`1`，tick2 zero-input state=`0.5`；
3. frozen G4 graph 没有 expressed retained operator / nonzero retention；
4. episode transient reset 前后 latest objective feedback carrier exact-match。

资格只允许结论：**G4 negative 没有测试 retained-state temporal computation**。不允许结论：retained state 会解决 reversal，或 G4 清除了所有跨 episode feedback。
