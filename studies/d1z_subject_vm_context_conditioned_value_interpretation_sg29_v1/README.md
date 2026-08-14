# SG-29 context-conditioned graph-owned value interpretation

SG-29 直接服从 `docs/迭代/v0.193_主体图统一能力实验重新对齐.md`：它不是继续解释 `reproduction-positive` 为什么没赢，也不是另造 value/reward sidecar，而是验证 **同一 unified Subject Graph 是否能用 ordinary context/state 改变同一 Objective-Fact 的 graph-owned interpretation，并通过已有 eligibility/plasticity 改变未来 Action 分布**。

## 主体路径

- context：approved `body-energy-ratio` input port；formal 只用 `0.25 / 0.75` 两个对称测试点；
- fact：所有主体、所有 arm 都是同一 `resolution_energy_cost = +1` Objective-Fact；fact 不带 good/bad；
- graph：一个 fact root 与一个同时读取 `body-energy-ratio` 的 downstream fact-causal readout node。context→sign 关系由固定 graph 参数计算，experiment tick loop 不计算/写入 sign；
- Action：两个完全对称的 ordinary Action output，普通 categorical policy sample 决定本次 Action；所有 8 个 Action 始终可选；
- credit/update：只用 existing sampled-policy causal eligibility + existing feedback plasticity；无 A7、causal resolver、candidate ledger、current-field、correct Action、lifecycle outcome selector。

固定 graph 参数属于 **controlled-value middleware**：只证明 downstream expressivity，不是最终 value authority，不得把 positive result 写成“context value 已经演化”。

## Formal controls

- `intact`：context 与 fact 在 graph 内汇合；低/高 context 对同一 fact 应产生相反 modulation，并只改变与本次 context 对应的 policy feature；
- `context-input-cut`：policy decision 仍看到原 context，但 feedback activation 把 context 置于中点 `0.5`；不得产生 modulation/write；
- `fact-path-cut`：保留 context 和同一 Objective-Fact，但切断 fact root→readout graph edge；context-only readout 不属于 fact-causal readout，故不得产生 modulation/write；
- `plasticity-write-cut`：先执行与 intact 完全相同的 update，再只清除 acquired learned edge delta；update accounting 必须与 intact 一致，但未来行为不得改变。

Formal gate 不设置行为效应量阈值：8 个预登记 source 必须全部满足结构 exact、control silent、low/high modulation `-1/+1`、同 context 下 sampled pair Action 概率分别下降/上升、opposite context 不变。`pair_action_exposure >= 0.95` 只作为普通 categorical exposure 健康门，不定义 value 方向。

## Formal 结果

8 个预登记 source × 4 arms 已全部运行，正式状态：

`QUALIFIED-CONTEXT-CONDITIONED-GRAPH-OWNED-VALUE-INTERPRETATION-COMPONENT`

- source qualification=`8/8`；
- intact low/high modulation exact=`-1/+1`；
- `context-input-cut` 与 `fact-path-cut` modulation/write exact zero；
- `plasticity-write-cut` 的 raw update 与 intact exact，但 retained learned delta exact zero；
- ordinary categorical Action pair exposure=`0.984375～1.0`；
- intact 每 source `plasticity_updated_targets=256`；
- same-context sampled pair Action probability delta：low=`-0.2662833912`，high=`+0.2674456765`；
- opposite-context sampled pair probability delta exact=`0`。

该 formal **不资格化 evolved context value**。它只关闭重新对齐主线中的 downstream capability question：现有 unified Subject Graph 能让同一 value-neutral Objective-Fact 与 ordinary context 在 graph 内形成不同 modulation，并通过既有 sampled-policy eligibility / lifetime plasticity 留下 context-localized 行为变化。下一科学门必须把 context interpretation 的形成权交回 ordinary heritable graph variation + lifecycle selection，而不是把本实验固定 graph 参数晋升为 value authority。
