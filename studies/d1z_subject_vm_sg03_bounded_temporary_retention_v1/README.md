# SG-03 bounded temporary-retention evidence qualification

本研究只补齐 SG-03 三态合同缺失的 matched-context、post-rollback 与 disjoint-context 证据。它不实现永久 retention，也不自动 keep/revert。

注册上下文由 `subject/current action/success/historical action/success/exact delay/edge target` 的离散字段构成，不量化 Objective-Fact，不使用标量 reward。

正式 panel 使用三个独立 source、24-tick 连续轨迹、6-tick temporary write。每个 observed branch 均有同配置 plain replay，最终 checkpoint state 必须精确一致。
