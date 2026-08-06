# SG-04：Fixed-bootstrap addressing 敏感性

本轮只读重放 SG-09 的四 source 与 20 个 aligned target events，对比仓库现有的 `latest/oldest × top-1/top-2` override。所有 profile 的 action/world trajectory 完全一致。

结果显示 tie-break 与 primary historical identity 稳健，但第二个历史候选的等权 Objective-Fact 聚合会改变 proposal 结构，甚至改变 transaction availability、target identity 或 bounded-delta sign。因此 SG-04 被收窄为 aggregation contract 问题，而不是 tie-break 问题；当前不授权 runtime top-2 或 multi-head。
