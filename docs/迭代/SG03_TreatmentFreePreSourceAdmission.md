# SG-03：Treatment-free pre-source admission

本轮不再让 guarded-live 与 control 从 source checkpoint 起就分叉。先运行单一 read-only admission probe，按统一规则发现首个 target-free、ledger-backed candidate；随后从候选事件前一步的 checkpoint 分裂两臂。这样 source 前的历史完全相同，且 source 是第一次允许 treatment 不同的位置。

正式结果证明该方法消除了 3/3 source 的 source proposal contamination，但固定 32-tick recurrence support 只在 12401 完整通过。12307/12308 的完整性通过、支持不足，因此为 `UNRESOLVED` 而不是 `REVERT_REQUIRED`。不得根据结果延长窗口或复制 source tick。
