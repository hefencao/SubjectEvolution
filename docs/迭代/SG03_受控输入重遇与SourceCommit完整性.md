# SG-03：受控输入重遇与 source commit 完整性

自然轨迹无法稳定复现完整 categorical context，因此本轮使用独立预注册的可逆移动 schedule。它解决了 recurrence substrate，却暴露了 source-selection 合同的新缺口：`transaction_prepared` 不等于 ledger-backed temporary write。当同 target 已有 pending write 时，新 proposal 可以形成但不能成为新的 retention source。

正式结果不允许根据 ledger outcome 改选 source。seed 12401 的失败必须保留，从而把下一阶段边界冻结为独立的 target isolation / commit availability 设计，而不是后验筛选、延长 horizon 或放宽 context。
