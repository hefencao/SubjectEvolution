# SG-03 target-drain ledger-backed source qualification

本研究以固定 7-tick `SIGNAL` drain 和 32-tick `SIGNAL→MOVE` recurrence 日程，审计预注册 source 是否在事件前 target 空闲，并在事件后取得同 event-id 的 ledger-backed commit/reservation。不得使用上一轮 source event ID、delta、效果或未来重遇数量选点。

即使三 source 全部达到 `KEEP_ELIGIBLE`，结果也只允许另立 bounded persistence qualification，不授权永久 retention、价值、适应度或自然生态记忆。
