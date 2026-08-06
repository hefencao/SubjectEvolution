# SG-03 target-drain ledger-backed source 冻结结果

本研究独立预注册固定 `7` tick `SIGNAL` drain，随后执行 `32` tick `SIGNAL→MOVE` recurrence。source 必须在事件前同 target 无 pending write，并在事件后取得同 event-id 的 guarded-live commit / read-only reservation；不得使用上一轮 event ID、delta、效果或未来重遇数量选点。

正式 3-source、12-branch panel 中，plain/observed final state 与 matched/disjoint 物理日程全部精确。三个 source 都获得 target-free、ledger-backed source：seed `12307/12308` 在 tick `34`，seed `12401` 在 tick `10`，且没有复用上一轮 source event ID。

但 seed `12307/12308` 在 source 前已经历 earlier temporary-write treatment history。两臂虽在 source 时 target 空闲并选择同一 event/context，bounded delta 分别相差 `5.733966827392578e-05` 与 `2.5831162929534912e-05`；只有 seed `12401` 的 source proposal 在 guarded-live/control 间精确。12401 随后有 `3` 次 exact matched、`2` 次 post-rollback re-encounter 和 `1` 次 source-attributed 非零表达。

因此 target-drain 与 ledger-backed commit availability 在 `3/3` source 可行，但 target availability 不足以保证 treatment-free source provenance。panel 按现有完整性合同为 `REVERT_REQUIRED`，表示拒绝当前 retention 证据候选，不表示回滚项目代码。

下一步不得事后改选 tick 或 source。若继续 SG-03，必须独立建立真正 treatment-free 的 pre-source admission phase，或返回 SG-04 addressing/generalization。
